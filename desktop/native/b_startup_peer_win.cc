// closed-startup/1 M peer. Source only; native/ABI/OS qualification is separate.
// Requested gpt-6.1-sol/xhigh; actual model unverified. No build/run evidence.
// The host build owner MUST generate this header AFTER signing/finalizing B.
// Both macros are string literals containing exactly 64 lowercase hex digits:
//   QA_B_IMAGE_SHA256: SHA256 of that final B executable
//   QA_B_PUBLISHER_SHA256: SHA256 of its Authenticode leaf certificate DER
// No command-line, environment, frame, JS argument, or fixture trust override.
#include "b_build_pins.h"
#ifndef QA_B_IMAGE_SHA256
#error "Final build-bound B image digest is required"
#endif
#ifndef QA_B_PUBLISHER_SHA256
#error "Final build-bound B publisher certificate digest is required"
#endif
#ifndef _WIN32
#error "qa_b_startup_peer requires Windows"
#endif

#include <node_api.h>
#include <windows.h>
#include <bcrypt.h>
#include <wincrypt.h>
#include <wintrust.h>
#include <softpub.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <limits>
#include <iterator>
#include <memory>
#include <mutex>
#include <new>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace qa {
constexpr bool IsDigest(const char* p, size_t n) {
  if (n != 65) return false;
  for (size_t i = 0; i != 64; ++i)
    if (!((p[i] >= '0' && p[i] <= '9') || (p[i] >= 'a' && p[i] <= 'f'))) return false;
  return p[64] == '\0';
}
static_assert(IsDigest(QA_B_IMAGE_SHA256, sizeof(QA_B_IMAGE_SHA256)), "Invalid B digest");
static_assert(IsDigest(QA_B_PUBLISHER_SHA256, sizeof(QA_B_PUBLISHER_SHA256)), "Invalid publisher pin");
constexpr DWORD kBAccess = SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION;
constexpr size_t kContextLimit = 65536;
constexpr size_t kAckLimit = 1024;
constexpr uint64_t kImageLimit = 512ull * 1024 * 1024;
constexpr napi_type_tag kDeliveryTag{0x71615f425f706565ull, 0x725f76315f4d5f31ull};

struct Failure final : std::exception {
  const char* code;
  explicit Failure(const char* value) : code(value) {}
  const char* what() const noexcept override { return code; }
};
[[noreturn]] void Fail(const char* code) { throw Failure(code); }
void N(napi_status status) { if (status != napi_ok) Fail("NAPI_FAILURE"); }

struct Handle {
  HANDLE h = INVALID_HANDLE_VALUE;
  Handle() = default;
  explicit Handle(HANDLE value) : h(value) {}
  ~Handle() { Reset(); }
  Handle(const Handle&) = delete;
  Handle& operator=(const Handle&) = delete;
  Handle(Handle&& other) noexcept : h(other.Release()) {}
  Handle& operator=(Handle&& other) noexcept { if (this != &other) Reset(other.Release()); return *this; }
  bool Valid() const { return h && h != INVALID_HANDLE_VALUE; }
  HANDLE Release() { HANDLE value = h; h = INVALID_HANDLE_VALUE; return value; }
  void Reset(HANDLE value = INVALID_HANDLE_VALUE) { if (Valid()) CloseHandle(h); h = value; }
};

std::string Hex(const BYTE* bytes, size_t count) {
  constexpr char digits[] = "0123456789abcdef";
  std::string result(count * 2, '\0');
  for (size_t i = 0; i < count; ++i) { result[i * 2] = digits[bytes[i] >> 4]; result[i * 2 + 1] = digits[bytes[i] & 15]; }
  return result;
}
std::string CreationId(HANDLE process) {
  FILETIME creation{}, exit{}, kernel{}, user{};
  if (!GetProcessTimes(process, &creation, &exit, &kernel, &user)) Fail("PROCESS_TIMES");
  const uint64_t bits = (uint64_t(creation.dwHighDateTime) << 32) | creation.dwLowDateTime;
  char out[40]{};
  std::snprintf(out, sizeof(out), "win32-filetime:%016llx", static_cast<unsigned long long>(bits));
  return out;
}
std::wstring ImagePath(HANDLE process) {
  std::wstring path(32768, L'\0'); DWORD size = static_cast<DWORD>(path.size());
  if (!QueryFullProcessImageNameW(process, 0, path.data(), &size) || !size) Fail("PROCESS_IMAGE");
  path.resize(size); return path;
}

// Pin canonical local volume paths and EVERY ancestor without write/delete
// sharing. These references supplement B's closure keeper; they own no root lock.
struct PinnedFile {
  Handle file;
  std::vector<Handle> ancestors;
  std::wstring path;
};
void CheckFile(HANDLE h, bool directory) {
  FILE_ATTRIBUTE_TAG_INFO info{};
  if (GetFileType(h) != FILE_TYPE_DISK ||
      !GetFileInformationByHandleEx(h, FileAttributeTagInfo, &info, sizeof(info)) ||
      (info.FileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) ||
      bool(info.FileAttributes & FILE_ATTRIBUTE_DIRECTORY) != directory) Fail("IMAGE_FILE_KIND");
}
std::wstring FinalPath(HANDLE h) {
  std::wstring path(32768, L'\0');
  DWORD n = GetFinalPathNameByHandleW(h, path.data(), static_cast<DWORD>(path.size()), FILE_NAME_NORMALIZED | VOLUME_NAME_GUID);
  if (!n || n >= path.size()) Fail("IMAGE_FINAL_PATH");
  path.resize(n); return path;
}
PinnedFile PinImage(const std::wstring& queried) {
  // First handle only discovers the canonical volume. Re-open through the
  // protected ancestors and require equal volume/file identity before using it.
  Handle probe(CreateFileW(queried.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr,
                           OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT, nullptr));
  if (!probe.Valid()) Fail("IMAGE_OPEN");
  CheckFile(probe.h, false);
  PinnedFile pin; pin.path = FinalPath(probe.h);
  constexpr wchar_t prefix[] = L"\\\\?\\Volume{";
  if (pin.path.compare(0, std::size(prefix) - 1, prefix) != 0) Fail("IMAGE_NOT_LOCAL_VOLUME");
  const size_t rootEnd = pin.path.find(L"}\\");
  if (rootEnd == std::wstring::npos) Fail("IMAGE_VOLUME_PATH");
  // Includes the volume root, then each parent directory, never an alias.
  for (size_t slash = rootEnd + 1; slash < pin.path.size(); slash = pin.path.find(L'\\', slash + 1)) {
    if (slash == std::wstring::npos) break;
    std::wstring parent = pin.path.substr(0, slash + (slash == rootEnd + 1 ? 1 : 0));
    Handle dir(CreateFileW(parent.c_str(), FILE_READ_ATTRIBUTES, FILE_SHARE_READ,
                          nullptr, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, nullptr));
    if (!dir.Valid()) Fail("IMAGE_ANCESTOR_OPEN");
    CheckFile(dir.h, true); pin.ancestors.push_back(std::move(dir));
  }
  pin.file.Reset(CreateFileW(pin.path.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr,
                            OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT | FILE_FLAG_SEQUENTIAL_SCAN, nullptr));
  if (!pin.file.Valid()) Fail("IMAGE_PIN_OPEN");
  CheckFile(pin.file.h, false);
  FILE_ID_INFO a{}, b{};
  if (!GetFileInformationByHandleEx(probe.h, FileIdInfo, &a, sizeof(a)) ||
      !GetFileInformationByHandleEx(pin.file.h, FileIdInfo, &b, sizeof(b)) ||
      a.VolumeSerialNumber != b.VolumeSerialNumber ||
      !std::equal(std::begin(a.FileId.Identifier), std::end(a.FileId.Identifier), std::begin(b.FileId.Identifier))) Fail("IMAGE_IDENTITY_CHANGED");
  return pin;
}

// Process-lifetime M self references: module unload/GC cannot invalidate an
// outstanding native callback. They are NOT B self closure or B root ownership.
struct SelfKeeper { std::mutex mutex; HMODULE module = nullptr; std::vector<PinnedFile> pins; };
SelfKeeper& Self() { static auto* keeper = new SelfKeeper; return *keeper; }
void EnsureSelfPinned() {
  auto& keeper = Self(); std::lock_guard<std::mutex> lock(keeper.mutex);
  if (!keeper.module) {
    HMODULE module = nullptr;
    if (!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS,
        reinterpret_cast<LPCWSTR>(&EnsureSelfPinned), &module)) Fail("SELF_MODULE_REFERENCE");
    // Intentionally never FreeLibrary: OS releases at actual M process exit.
    keeper.module = module;
  }
  if (!keeper.pins.empty()) return;
  std::wstring addon(32768, L'\0');
  DWORD n = GetModuleFileNameW(keeper.module, addon.data(), static_cast<DWORD>(addon.size()));
  if (!n || n >= addon.size()) Fail("SELF_MODULE_PATH");
  addon.resize(n);
  std::vector<PinnedFile> pins;
  pins.push_back(PinImage(ImagePath(GetCurrentProcess())));
  pins.push_back(PinImage(addon));
  keeper.pins = std::move(pins);
}

struct Subscription { uint64_t id; napi_ref callback; bool notified = false; };
struct Delivery : std::enable_shared_from_this<Delivery> {
  std::mutex mutex;
  Handle cancel{CreateEventW(nullptr, TRUE, FALSE, nullptr)};
  Handle progress{CreateEventW(nullptr, FALSE, FALSE, nullptr)};
  Handle b, pipe, monitor;
  std::unique_ptr<PinnedFile> bImage;
  std::atomic<bool> active{false}, revoked{false}, envClosing{false}, contextComplete{false}, ackComplete{false};
  std::atomic<unsigned> pending{0}; // counts execute AND main completion tails
  std::array<char, 81> reason{};
  std::shared_ptr<Delivery> unknownRetention; // deliberate process-lifetime cycle
  uint64_t deadline = 0;
  DWORD bPid = 0, selfPid = 0;
  std::string bCreation, selfCreation, bDigest;
  napi_threadsafe_function bridge = nullptr;
  bool bridgeOpen = false; // mutex protects all TSFN calls/release
  napi_deferred openDeferred = nullptr;
  napi_ref closePromise = nullptr;
  std::vector<Subscription> subscriptions; // N-API main thread only
  uint64_t nextSubscription = 1;
  bool readClaimed = false, readDelivered = false, ackClaimed = false;
  std::atomic<bool> drained{false};
  std::atomic<bool> drainUnknown{false}; // sticky; GC cannot reset this outcome
};
struct Notice { std::shared_ptr<Delivery> state; };
void QueueNoticeLocked(const std::shared_ptr<Delivery>& s) {
  if (!s->bridgeOpen || s->envClosing.load()) return;
  auto* event = new (std::nothrow) Notice{s};
  if (!event) return;
  if (napi_call_threadsafe_function(s->bridge, event, napi_tsfn_nonblocking) != napi_ok) delete event;
}
void Revoke(const std::shared_ptr<Delivery>& s, const char* reason) {
  std::lock_guard<std::mutex> lock(s->mutex);
  // Activation uses the SAME lock and can never follow a revocation.
  s->active.store(false);
  if (!s->revoked.exchange(true)) {
    // Revocation must not allocate: it remains safe even when creating a JS
    // inactive delivery fails. Keep only a bounded, safe diagnostic token.
    size_t n = 0;
    for (; reason[n] && n < s->reason.size() - 1; ++n) {
      unsigned char c = static_cast<unsigned char>(reason[n]);
      s->reason[n] = ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
                      (c >= '0' && c <= '9') || c == '_' || c == '-') ? char(c) : '_';
    }
    s->reason[n] = '\0';
    SetEvent(s->cancel.h);
    if (s->pipe.Valid()) CancelIoEx(s->pipe.h, nullptr);
    QueueNoticeLocked(s);
  }
}
DWORD Remaining(uint64_t deadline) {
  uint64_t now = GetTickCount64();
  return now >= deadline ? 0 : static_cast<DWORD>(std::min<uint64_t>(deadline - now, MAXDWORD - 1));
}
void CheckLive(const std::shared_ptr<Delivery>& s) {
  if (s->revoked.load()) Fail("REVOKED");
  if (!Remaining(s->deadline)) { Revoke(s, "HANDSHAKE_DEADLINE"); Fail("HANDSHAKE_DEADLINE"); }
  if (WaitForSingleObject(s->b.h, 0) != WAIT_TIMEOUT) { Revoke(s, "B_EXIT"); Fail("B_EXIT"); }
}
std::string HashImage(const std::shared_ptr<Delivery>& s, HANDLE file) {
  LARGE_INTEGER size{}, zero{};
  if (!GetFileSizeEx(file, &size) || size.QuadPart <= 0 || uint64_t(size.QuadPart) > kImageLimit ||
      !SetFilePointerEx(file, zero, nullptr, FILE_BEGIN)) Fail("IMAGE_SIZE");
  struct Hash {
    BCRYPT_ALG_HANDLE algorithm = nullptr; BCRYPT_HASH_HANDLE hash = nullptr;
    std::vector<BYTE> object; // Outlives the destructor body on return and unwind.
    ~Hash() { if (hash) BCryptDestroyHash(hash); if (algorithm) BCryptCloseAlgorithmProvider(algorithm, 0); }
  } hash;
  DWORD objectSize = 0, bytes = 0;
  if (BCryptOpenAlgorithmProvider(&hash.algorithm, BCRYPT_SHA256_ALGORITHM, nullptr, 0) < 0 ||
      BCryptGetProperty(hash.algorithm, BCRYPT_OBJECT_LENGTH, reinterpret_cast<PUCHAR>(&objectSize), sizeof(objectSize), &bytes, 0) < 0) Fail("SHA256_INIT");
  hash.object.resize(objectSize);
  if (BCryptCreateHash(hash.algorithm, &hash.hash, hash.object.data(), objectSize, nullptr, 0, 0) < 0) Fail("SHA256_INIT");
  std::array<BYTE, 65536> buffer{}; uint64_t total = 0;
  for (;;) {
    CheckLive(s); DWORD read = 0;
    if (!ReadFile(file, buffer.data(), static_cast<DWORD>(buffer.size()), &read, nullptr)) Fail("IMAGE_READ");
    if (!read) break;
    total += read;
    if (total > uint64_t(size.QuadPart) || BCryptHashData(hash.hash, buffer.data(), read, 0) < 0) Fail("SHA256_READ");
  }
  std::array<BYTE, 32> digest{};
  if (total != uint64_t(size.QuadPart) || BCryptFinishHash(hash.hash, digest.data(), static_cast<DWORD>(digest.size()), 0) < 0) Fail("SHA256_FINISH");
  return Hex(digest.data(), digest.size());
}
void VerifyPublisher(const PinnedFile& image) {
  WINTRUST_FILE_INFO file{}; file.cbStruct = sizeof(file);
  file.pcwszFilePath = image.path.c_str(); file.hFile = image.file.h;
  WINTRUST_DATA trust{}; trust.cbStruct = sizeof(trust);
  trust.dwUIChoice = WTD_UI_NONE; trust.fdwRevocationChecks = WTD_REVOKE_NONE;
  trust.dwUnionChoice = WTD_CHOICE_FILE; trust.pFile = &file;
  trust.dwStateAction = WTD_STATEACTION_VERIFY;
  // Offline startup: no HTTP, UI, or fresh revocation claim. Exact build pin is
  // additional to the OS Authenticode chain/policy, not a trusted=true seam.
  trust.dwProvFlags = WTD_CACHE_ONLY_URL_RETRIEVAL | WTD_REVOCATION_CHECK_NONE | WTD_DISABLE_MD2_MD4;
  GUID policy = WINTRUST_ACTION_GENERIC_VERIFY_V2;
  LONG status = WinVerifyTrust(reinterpret_cast<HWND>(INVALID_HANDLE_VALUE), &policy, &trust);
  struct CloseTrust {
    GUID* policy; WINTRUST_DATA* trust;
    ~CloseTrust() { trust->dwStateAction = WTD_STATEACTION_CLOSE; WinVerifyTrust(reinterpret_cast<HWND>(INVALID_HANDLE_VALUE), policy, trust); }
  } cleanup{&policy, &trust};
  if (status != ERROR_SUCCESS) Fail("PUBLISHER_SIGNATURE");
  auto* data = WTHelperProvDataFromStateData(trust.hWVTStateData);
  auto* signer = data ? WTHelperGetProvSignerFromChain(data, 0, FALSE, 0) : nullptr;
  if (!signer || !signer->csCertChain || !signer->pasCertChain || !signer->pasCertChain[0].pCert) Fail("PUBLISHER_SIGNER");
  PCCERT_CONTEXT cert = signer->pasCertChain[0].pCert;
  std::array<BYTE, 32> digest{}; DWORD count = static_cast<DWORD>(digest.size());
  if (!CryptHashCertificate2(BCRYPT_SHA256_ALGORITHM, 0, nullptr, cert->pbCertEncoded, cert->cbCertEncoded, digest.data(), &count) ||
      count != digest.size() || Hex(digest.data(), digest.size()) != QA_B_PUBLISHER_SHA256) Fail("PUBLISHER_PIN");
}

// Missing completion is never treated as cancellation success: this stack,
// OVERLAPPED, buffer, event, pipe and async-work state stay live until completion.
void Transfer(const std::shared_ptr<Delivery>& s, BYTE* buffer, size_t length, bool write) {
  size_t offset = 0;
  while (offset != length) {
    CheckLive(s);
    Handle event(CreateEventW(nullptr, TRUE, FALSE, nullptr));
    if (!event.Valid()) Fail("IO_EVENT");
    OVERLAPPED overlapped{}; overlapped.hEvent = event.h;
    DWORD done = 0, amount = static_cast<DWORD>(length - offset);
    BOOL ok; DWORD ioError = ERROR_SUCCESS;
    {
      // Serialize issuance with inactive-first revoke. In particular, no ACK
      // may START after revocation even in the check -> WriteFile race window.
      std::lock_guard<std::mutex> lock(s->mutex);
      if (s->revoked.load() || !Remaining(s->deadline)) Fail("REVOKED");
      ok = write ? WriteFile(s->pipe.h, buffer + offset, amount, &done, &overlapped)
                 : ReadFile(s->pipe.h, buffer + offset, amount, &done, &overlapped);
      if (!ok) ioError = GetLastError();
    }
    if (!ok && ioError != ERROR_IO_PENDING) Fail("PIPE_IO");
    if (!ok) {
      HANDLE waits[]{event.h, s->cancel.h, s->b.h};
      DWORD wait = WaitForMultipleObjects(3, waits, FALSE, Remaining(s->deadline));
      if (wait != WAIT_OBJECT_0) {
        Revoke(s, wait == WAIT_OBJECT_0 + 2 ? "B_EXIT" : wait == WAIT_TIMEOUT ? "HANDSHAKE_DEADLINE" : "IO_CANCELLED");
        CancelIoEx(s->pipe.h, &overlapped);
      }
      // May intentionally remain blocked. closeAndDrain has a SEPARATE ceiling
      // and returns UNKNOWN retaining this allocation, rather than freeing it.
      if (!GetOverlappedResult(s->pipe.h, &overlapped, &done, TRUE)) Fail("PIPE_COMPLETION");
    }
    if (!done || done > amount) Fail("PIPE_TRUNCATED");
    offset += done;
    CheckLive(s);
  }
}
uint32_t FrameLength(const BYTE* p) {
  return uint32_t(p[0]) | (uint32_t(p[1]) << 8) | (uint32_t(p[2]) << 16) | (uint32_t(p[3]) << 24);
}
void CheckFrame(const std::vector<BYTE>& frame, size_t limit) {
  if (frame.size() < 5 || frame.size() > limit || FrameLength(frame.data()) != frame.size() - 4) Fail("FRAME_LENGTH");
  if ((frame.size() >= 7 && frame[4] == 0xef && frame[5] == 0xbb && frame[6] == 0xbf) ||
      !MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, reinterpret_cast<const char*>(frame.data() + 4), static_cast<int>(frame.size() - 4), nullptr, 0)) Fail("FRAME_UTF8");
  // Strict JSON key/depth/schema checks belong to the actual M consumer. Never
  // reconstruct wire bytes with stringify or grant authority to this byte check.
}
void CheckNoExtra(const std::shared_ptr<Delivery>& s) {
  DWORD available = 0;
  if (!PeekNamedPipe(s->pipe.h, nullptr, 0, nullptr, &available, nullptr)) Fail("PIPE_EOF");
  if (available) Fail("EXTRA_CONTEXT_FRAME");
}
bool RefreshActive(const std::shared_ptr<Delivery>& s) {
  if (!s->active.load()) return false;
  const char* loss = nullptr;
  {
    std::lock_guard<std::mutex> lock(s->mutex);
    if (!s->active.load()) return false;
    if (!s->b.Valid() || WaitForSingleObject(s->b.h, 0) != WAIT_TIMEOUT) loss = "B_EXIT";
    else {
      bool rejectBytes = s->contextComplete.load(); DWORD bytes = 0;
      if (!s->pipe.Valid() || !PeekNamedPipe(s->pipe.h, nullptr, 0, nullptr, &bytes, nullptr)) loss = "PIPE_EOF";
      else if (rejectBytes && bytes) loss = "EXTRA_CONTEXT_FRAME";
    }
    if (!loss && !s->ackComplete.load() && !Remaining(s->deadline)) loss = "HANDSHAKE_DEADLINE";
  }
  if (loss) Revoke(s, loss);
  return s->active.load();
}

DWORD WINAPI Monitor(void* raw) noexcept {
  std::unique_ptr<std::shared_ptr<Delivery>> holder(static_cast<std::shared_ptr<Delivery>*>(raw));
  auto s = *holder;
  try {
    while (WaitForSingleObject(s->cancel.h, 10) == WAIT_TIMEOUT) {
      if (!s->ackComplete.load() && !Remaining(s->deadline)) { Revoke(s, "HANDSHAKE_DEADLINE"); break; }
      const char* loss = nullptr;
      {
        std::lock_guard<std::mutex> lock(s->mutex);
        if (s->b.Valid() && WaitForSingleObject(s->b.h, 0) != WAIT_TIMEOUT) loss = "B_EXIT";
        if (!loss && s->pipe.Valid()) {
          // Snapshot BEFORE Peek: the read worker may consume the first frame
          // and set contextComplete between Peek and this thread's next load.
          bool rejectBytes = s->contextComplete.load(); DWORD bytes = 0;
          if (!PeekNamedPipe(s->pipe.h, nullptr, 0, nullptr, &bytes, nullptr)) loss = "PIPE_EOF";
          else if (rejectBytes && bytes) loss = "EXTRA_CONTEXT_FRAME";
        }
      }
      if (loss) { Revoke(s, loss); break; }
    }
    if (!s->revoked.load()) Revoke(s, "PEER_LOSS");
  } catch (...) { Revoke(s, "MONITOR_FAILURE"); }
  return 0;
}

bool WorkersDrained(const std::shared_ptr<Delivery>& s) {
  return s->drained.load() || (!s->pending.load() && (!s->monitor.Valid() || WaitForSingleObject(s->monitor.h, 0) == WAIT_OBJECT_0));
}
void CloseNative(const std::shared_ptr<Delivery>& s) {
  std::lock_guard<std::mutex> lock(s->mutex);
  if (s->drainUnknown.load()) return; // retain through process exit, no GC retry
  s->pipe.Reset(); s->b.Reset(); s->bImage.reset(); s->monitor.Reset();
  s->cancel.Reset(); s->progress.Reset(); s->drained.store(true);
}
void RetainUnknown(const std::shared_ptr<Delivery>& s) {
  std::lock_guard<std::mutex> lock(s->mutex);
  s->unknownRetention = s; // shared_ptr assignment needs no allocation
  // Process-lifetime retention is deliberate. UNKNOWN has no retry/reset path.
}
void ReleaseBridge(const std::shared_ptr<Delivery>& s) {
  std::lock_guard<std::mutex> lock(s->mutex);
  if (s->bridgeOpen) { s->bridgeOpen = false; napi_release_threadsafe_function(s->bridge, napi_tsfn_abort); }
}

napi_value Undefined(napi_env env) { napi_value value; N(napi_get_undefined(env, &value)); return value; }
napi_value String(napi_env env, const std::string& text) {
  napi_value value; N(napi_create_string_utf8(env, text.c_str(), text.size(), &value)); return value;
}
napi_value Bool(napi_env env, bool flag) { napi_value value; N(napi_get_boolean(env, flag, &value)); return value; }
napi_value Object(napi_env env) { napi_value value; N(napi_create_object(env, &value)); return value; }
void Put(napi_env env, napi_value object, const char* key, napi_value value) { N(napi_set_named_property(env, object, key, value)); }
napi_value Frozen(napi_env env, napi_value object) { N(napi_object_freeze(env, object)); return object; }
napi_value Error(napi_env env, const char* code) {
  napi_value error; N(napi_create_error(env, String(env, code), String(env, code), &error)); return error;
}
template <typename F> napi_value Guard(napi_env env, F body) noexcept {
  try { return body(); }
  catch (const std::exception& error) {
    bool pending = false; napi_is_exception_pending(env, &pending);
    if (!pending) napi_throw_error(env, nullptr, error.what());
  } catch (...) { napi_throw_error(env, nullptr, "NATIVE_FAILURE"); }
  return nullptr;
}
std::string ReadString(napi_env env, napi_value value, size_t limit) {
  napi_valuetype type; N(napi_typeof(env, value, &type));
  if (type != napi_string) Fail("STRING_REQUIRED");
  size_t size = 0; N(napi_get_value_string_utf8(env, value, nullptr, 0, &size));
  if (!size || size > limit) Fail("STRING_LENGTH");
  std::string text(size + 1, '\0'); size_t written = 0;
  N(napi_get_value_string_utf8(env, value, text.data(), text.size(), &written));
  if (written != size) Fail("STRING_LENGTH");
  text.resize(size); return text;
}
DWORD ReadDeadline(napi_env env, napi_value value, DWORD ceiling) {
  napi_valuetype type; N(napi_typeof(env, value, &type));
  double number = 0;
  if (type != napi_number) Fail("DEADLINE_REQUIRED");
  N(napi_get_value_double(env, value, &number));
  if (!std::isfinite(number) || number < 1 || number > ceiling || std::floor(number) != number) Fail("DEADLINE_RANGE");
  return static_cast<DWORD>(number);
}
uintptr_t ParseHandle(const std::string& text) {
  if (text.empty() || text[0] < '1' || text[0] > '9' || text.size() > 20) Fail("B_HANDLE_FORMAT");
  uint64_t number = 0;
  for (char c : text) {
    if (c < '0' || c > '9' || number > (UINT64_MAX - uint64_t(c - '0')) / 10) Fail("B_HANDLE_FORMAT");
    number = number * 10 + uint64_t(c - '0');
  }
  if (!number || number > std::numeric_limits<uintptr_t>::max() ||
      number == std::numeric_limits<uintptr_t>::max() ||
      number == std::numeric_limits<uintptr_t>::max() - 1) Fail("B_HANDLE_RANGE");
  return static_cast<uintptr_t>(number);
}
std::wstring ParsePipe(const std::string& text) {
  constexpr char prefix[] = "\\\\.\\pipe\\qa-desktop-";
  constexpr size_t start = sizeof(prefix) - 1;
  if (text.size() != start + 32 + 2 || text.compare(0, start, prefix) || text.substr(start + 32) != "-M") Fail("PIPE_NAME");
  for (size_t i = start; i < start + 32; ++i)
    if (!((text[i] >= '0' && text[i] <= '9') || (text[i] >= 'a' && text[i] <= 'f'))) Fail("PIPE_NAME");
  return std::wstring(text.begin(), text.end());
}
std::string SafeReason(const std::string& reason) {
  for (unsigned char c : reason)
    if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_' || c == '-')) return "REVOKED";
  return reason;
}
void RejectOpen(napi_env env, const std::shared_ptr<Delivery>& s, const char* code) {
  if (!s->openDeferred) return;
  auto deferred = s->openDeferred;
  N(napi_reject_deferred(env, deferred, Error(env, code)));
  s->openDeferred = nullptr;
}
napi_value MakeDelivery(napi_env env, const std::shared_ptr<Delivery>& s);
void SettleFailedOpen(napi_env env, const std::shared_ptr<Delivery>& s, const char* code) noexcept {
  if (!s->openDeferred || s->envClosing.load()) return;
  try {
    Revoke(s, code);
    if (WorkersDrained(s)) {
      // The only runtime rejection path. No execute/overlapped worker remains,
      // and the monitor's actual thread has exited (or never started).
      CloseNative(s); ReleaseBridge(s); RejectOpen(env, s, code);
    } else {
      // Factory rejection would let M exit without receiving a drain owner.
      // Instead expose an INACTIVE opaque delivery with the still-owned state.
      // Its closeAndDrain may report DRAINED only after positive completion;
      // at its finite ceiling UNKNOWN keeps all native references alive.
      RetainUnknown(s);
      napi_value delivery = MakeDelivery(env, s);
      N(napi_resolve_deferred(env, s->openDeferred, delivery));
      s->openDeferred = nullptr;
    }
  } catch (...) {
    bool pending = false; napi_is_exception_pending(env, &pending);
    if (pending) { napi_value ignored; napi_get_and_clear_last_exception(env, &ignored); }
    // Allocation/N-API failure must NOT convert partial-open UNKNOWN into a
    // rejection. Leave the factory promise pending, retaining its native owner.
    try { RetainUnknown(s); } catch (...) { /* worker/TSFN/cleanup holders also retain */ }
  }
}
void DeliverLoss(napi_env env, const std::shared_ptr<Delivery>& s) {
  if (!s->revoked.load() || s->envClosing.load()) return;
  std::string reason;
  { std::lock_guard<std::mutex> lock(s->mutex); reason = s->reason.data(); }
  SettleFailedOpen(env, s, reason.c_str());
  // Materialize local handles BEFORE invoking user code: a callback may remove
  // any subscription, including another one, or trigger nested close/revoke.
  std::vector<napi_value> callbacks;
  for (auto& subscriber : s->subscriptions) {
    if (subscriber.notified) continue;
    napi_value callback; N(napi_get_reference_value(env, subscriber.callback, &callback));
    subscriber.notified = true; callbacks.push_back(callback);
  }
  napi_value argument = String(env, reason);
  for (napi_value callback : callbacks) {
    napi_value result;
    napi_status status = napi_call_function(env, Undefined(env), callback, 1, &argument, &result);
    if (status == napi_pending_exception) {
      napi_value exception; N(napi_get_and_clear_last_exception(env, &exception));
      N(napi_fatal_exception(env, exception));
    } else N(status);
  }
}
void CallNotice(napi_env env, napi_value, void*, void* raw) noexcept {
  std::unique_ptr<Notice> notice(static_cast<Notice*>(raw));
  if (!env || !notice || notice->state->envClosing.load()) return;
  try { DeliverLoss(env, notice->state); }
  catch (...) {
    bool pending = false;
    if (napi_is_exception_pending(env, &pending) == napi_ok && pending) {
      napi_value exception;
      if (napi_get_and_clear_last_exception(env, &exception) == napi_ok) napi_fatal_exception(env, exception);
    }
  }
}
void CleanupEnvironment(void* raw) noexcept {
  std::unique_ptr<std::shared_ptr<Delivery>> holder(static_cast<std::shared_ptr<Delivery>*>(raw));
  auto s = *holder; s->envClosing.store(true);
  try {
    Revoke(s, "ENVIRONMENT_CLOSING"); ReleaseBridge(s);
    if (WorkersDrained(s)) CloseNative(s); else RetainUnknown(s);
  } catch (...) {
    // Native workers own their shared state; module has its own process ref.
    // No attempt to unload/free code or pretend an unknown worker has exited.
  }
}
void FinalizeDelivery(napi_env env, void* raw, void*) noexcept {
  std::unique_ptr<std::shared_ptr<Delivery>> holder(static_cast<std::shared_ptr<Delivery>*>(raw));
  auto s = *holder;
  try {
    Revoke(s, "GC_REVOKED");
    for (auto& subscriber : s->subscriptions) napi_delete_reference(env, subscriber.callback);
    s->subscriptions.clear();
    if (s->closePromise) { napi_delete_reference(env, s->closePromise); s->closePromise = nullptr; }
    if (WorkersDrained(s)) { CloseNative(s); ReleaseBridge(s); } else RetainUnknown(s);
  } catch (...) { /* No GC/ACK interpretation as positive M exit. */ }
}

enum class Operation { Open, Read, Ack, Close };
struct Work {
  std::shared_ptr<Delivery> state;
  Operation operation;
  napi_async_work work = nullptr;
  napi_deferred deferred = nullptr;
  std::wstring pipeName;
  uintptr_t inheritedHandle = 0;
  std::vector<BYTE> bytes;
  const char* error = nullptr; // static bounded reason, never an exception's dangling what()
  uint64_t closeDeadline = 0;
  bool drainObserved = false;
};

void OpenPeer(Work& work) {
  auto s = work.state;
  EnsureSelfPinned();
  if (s->revoked.load() || !Remaining(s->deadline)) Fail("HANDSHAKE_DEADLINE");
  HANDLE inherited = reinterpret_cast<HANDLE>(work.inheritedHandle);
  DWORD flags = 0;
  if (!GetHandleInformation(inherited, &flags) || !(flags & HANDLE_FLAG_INHERIT)) Fail("B_HANDLE_NOT_INHERITED");
  DWORD pid = GetProcessId(inherited);
  if (!pid || pid == GetCurrentProcessId() || WaitForSingleObject(inherited, 0) != WAIT_TIMEOUT) Fail("B_HANDLE_NOT_LIVE_PROCESS");
  std::string creation = CreationId(inherited);
  Handle limited;
  if (!DuplicateHandle(GetCurrentProcess(), inherited, GetCurrentProcess(), &limited.h, kBAccess, FALSE, 0)) Fail("B_HANDLE_LIMITED_DUPLICATE");
  if (GetProcessId(limited.h) != pid || CreationId(limited.h) != creation ||
      WaitForSingleObject(limited.h, 0) != WAIT_TIMEOUT) Fail("B_HANDLE_ASSOCIATION");
  // This API CONSUMES the inherited transport handle. The retained duplicate
  // has exactly kBAccess and is non-inheritable. Public Win32 does not expose
  // the original granted mask; original least privilege is also a B spawn gate.
  if (!CloseHandle(inherited)) Fail("B_HANDLE_CONSUME");
  {
    std::lock_guard<std::mutex> lock(s->mutex);
    if (s->revoked.load()) Fail("REVOKED");
    s->b = std::move(limited); s->bPid = pid; s->bCreation = std::move(creation);
  }
  CheckLive(s);
  Handle pipe(CreateFileW(work.pipeName.c_str(), GENERIC_READ | GENERIC_WRITE, 0, nullptr, OPEN_EXISTING,
                         FILE_FLAG_OVERLAPPED | SECURITY_SQOS_PRESENT | SECURITY_IDENTIFICATION, nullptr));
  if (!pipe.Valid() || GetFileType(pipe.h) != FILE_TYPE_PIPE) Fail("PIPE_OPEN");
  DWORD pipeFlags = 0, serverPid = 0;
  if (!GetNamedPipeInfo(pipe.h, &pipeFlags, nullptr, nullptr, nullptr) || (pipeFlags & PIPE_SERVER_END) ||
      !GetNamedPipeServerProcessId(pipe.h, &serverPid) || serverPid != pid) Fail("PIPE_SERVER_ASSOCIATION");
  // The producer uses a byte stream. Reject message mode rather than silently
  // accepting ERROR_MORE_DATA as an incomplete or second protocol frame.
  if (pipeFlags & PIPE_TYPE_MESSAGE) Fail("PIPE_MODE");
  {
    std::lock_guard<std::mutex> lock(s->mutex);
    if (s->revoked.load()) Fail("REVOKED");
    s->pipe = std::move(pipe);
  }
  CheckLive(s);
  auto image = std::make_unique<PinnedFile>(PinImage(ImagePath(s->b.h)));
  std::string digest = HashImage(s, image->file.h);
  if (digest != QA_B_IMAGE_SHA256) Fail("B_IMAGE_PIN");
  VerifyPublisher(*image);
  CheckLive(s);
  DWORD finalPid = 0;
  if (!GetNamedPipeServerProcessId(s->pipe.h, &finalPid) || finalPid != pid ||
      GetProcessId(s->b.h) != pid || CreationId(s->b.h) != s->bCreation) Fail("B_IDENTITY_CHANGED");
  s->selfPid = GetCurrentProcessId(); s->selfCreation = CreationId(GetCurrentProcess());
  {
    std::lock_guard<std::mutex> lock(s->mutex);
    if (s->revoked.load() || !Remaining(s->deadline)) Fail("HANDSHAKE_DEADLINE");
    s->bImage = std::move(image); s->bDigest = std::move(digest);
    s->active.store(true);
  }
}
void Execute(napi_env, void* raw) noexcept {
  auto& work = *static_cast<Work*>(raw); auto s = work.state;
  try {
    switch (work.operation) {
      case Operation::Open: OpenPeer(work); break;
      case Operation::Read: {
        work.bytes.resize(4); Transfer(s, work.bytes.data(), 4, false);
        uint32_t size = FrameLength(work.bytes.data());
        if (!size || size > kContextLimit - 4) Fail("CONTEXT_LENGTH");
        work.bytes.resize(size_t(size) + 4);
        Transfer(s, work.bytes.data() + 4, size, false);
        CheckFrame(work.bytes, kContextLimit);
        CheckNoExtra(s); s->contextComplete.store(true); CheckLive(s);
        break;
      }
      case Operation::Ack:
        CheckNoExtra(s); Transfer(s, work.bytes.data(), work.bytes.size(), true);
        CheckNoExtra(s); CheckLive(s); s->ackComplete.store(true); break;
      case Operation::Close:
        // Pending includes native execution and main completion. The close work
        // itself is excluded; the monitor's actual thread handle must signal.
        while (Remaining(work.closeDeadline)) {
          if (WorkersDrained(s)) { work.drainObserved = true; break; }
          WaitForSingleObject(s->progress.h, std::min<DWORD>(Remaining(work.closeDeadline), 10));
        }
        if (WorkersDrained(s)) work.drainObserved = true;
        break;
    }
  } catch (const Failure& error) {
    work.error = error.what(); if (work.operation != Operation::Close) Revoke(s, work.error);
  } catch (...) {
    work.error = "NATIVE_FAILURE"; if (work.operation != Operation::Close) Revoke(s, "NATIVE_FAILURE");
  }
}

void Complete(napi_env env, napi_status status, void* raw) noexcept {
  std::unique_ptr<Work> work(static_cast<Work*>(raw)); auto s = work->state;
  napi_delete_async_work(env, work->work);
  if (work->operation != Operation::Close) { s->pending.fetch_sub(1); SetEvent(s->progress.h); }
  if (s->envClosing.load()) return;
  try {
    if (status != napi_ok && !work->error) work->error = "ASYNC_CANCELLED";
    if (work->operation == Operation::Close) {
      DeliverLoss(env, s);
      bool drained = !work->error && work->drainObserved && WorkersDrained(s);
      if (drained) { CloseNative(s); ReleaseBridge(s); }
      else { s->drainUnknown.store(true); RetainUnknown(s); }
      N(napi_resolve_deferred(env, work->deferred, String(env, drained ? "DRAINED" : "UNKNOWN")));
    } else if (work->operation == Operation::Open) {
      if (work->error || !s->active.load() || !s->openDeferred) {
        Revoke(s, "OPEN_FAILED");
        if (s->openDeferred) SettleFailedOpen(env, s, work->error ? work->error : "REVOKED");
      } else {
        CheckLive(s);
        napi_value delivery = MakeDelivery(env, s);
        N(napi_resolve_deferred(env, s->openDeferred, delivery)); s->openDeferred = nullptr;
      }
    } else if (work->error || !RefreshActive(s)) {
      N(napi_reject_deferred(env, work->deferred, Error(env, work->error ? work->error : "REVOKED")));
    } else if (work->operation == Operation::Read) {
      // Allocate/copy only after a final live check. Delayed callbacks cannot
      // return bytes, acknowledge or reactivate a revoked binding.
      CheckLive(s);
      void* data = nullptr; napi_value buffer, array;
      N(napi_create_arraybuffer(env, work->bytes.size(), &data, &buffer));
      std::copy(work->bytes.begin(), work->bytes.end(), static_cast<BYTE*>(data));
      N(napi_create_typedarray(env, napi_uint8_array, work->bytes.size(), buffer, 0, &array));
      s->readDelivered = true;
      N(napi_resolve_deferred(env, work->deferred, array));
    } else {
      N(napi_resolve_deferred(env, work->deferred, Undefined(env)));
    }
  } catch (const std::exception& error) {
    Revoke(s, "COMPLETION_FAILED");
    if (work->operation == Operation::Close) s->drainUnknown.store(true);
    // A JS allocation/check failure is rejection, never a successful drain.
    bool pending = false; napi_is_exception_pending(env, &pending);
    if (pending) { napi_value ignored; napi_get_and_clear_last_exception(env, &ignored); }
    try {
      if (work->operation == Operation::Open) SettleFailedOpen(env, s, error.what());
      else if (work->deferred) N(napi_reject_deferred(env, work->deferred, Error(env, "COMPLETION_FAILED")));
    } catch (...) { /* Environment will clean up; native state remains retained. */ }
    RetainUnknown(s);
  } catch (...) {
    if (work->operation == Operation::Close) s->drainUnknown.store(true);
    Revoke(s, "COMPLETION_FAILED"); RetainUnknown(s);
    if (work->operation == Operation::Open) SettleFailedOpen(env, s, "COMPLETION_FAILED");
  }
}
void QueueWork(napi_env env, std::unique_ptr<Work> work) {
  auto s = work->state; bool counted = work->operation != Operation::Close;
  N(napi_create_async_work(env, nullptr, String(env, "qa.closed-startup"), Execute, Complete, work.get(), &work->work));
  if (counted) s->pending.fetch_add(1);
  napi_status status = napi_queue_async_work(env, work->work);
  if (status != napi_ok) {
    if (counted) s->pending.fetch_sub(1);
    napi_delete_async_work(env, work->work); N(status);
  }
  work.release();
}
std::shared_ptr<Delivery> Receiver(napi_env env, napi_callback_info info, size_t* argc, napi_value* args) {
  napi_value self; N(napi_get_cb_info(env, info, argc, args, &self, nullptr));
  bool tagged = false; N(napi_check_object_type_tag(env, self, &kDeliveryTag, &tagged));
  if (!tagged) Fail("NATIVE_DELIVERY_RECEIVER");
  void* raw = nullptr; N(napi_unwrap(env, self, &raw));
  if (!raw) Fail("NATIVE_DELIVERY_RECEIVER");
  return *static_cast<std::shared_ptr<Delivery>*>(raw);
}
napi_value Expectation(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    size_t argc = 0; Receiver(env, info, &argc, nullptr);
    napi_value object = Object(env);
    Put(env, object, "profile", String(env, "closed-startup/1"));
    Put(env, object, "recipient", String(env, "M"));
    Put(env, object, "bImageSha256", String(env, QA_B_IMAGE_SHA256));
    Put(env, object, "allowedMainRelativePath", String(env, "dist/main/index.cjs"));
    return Frozen(env, object);
  });
}
napi_value Facts(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    size_t argc = 0; auto s = Receiver(env, info, &argc, nullptr);
    auto identity = [&](DWORD pid, const std::string& creation) {
      napi_value object = Object(env), number; N(napi_create_uint32(env, pid, &number));
      Put(env, object, "pid", number); Put(env, object, "creation_id", String(env, creation)); return object;
    };
    napi_value object = Object(env), server = identity(s->bPid, s->bCreation);
    Put(env, server, "image_sha256", String(env, s->bDigest)); Put(env, object, "server", Frozen(env, server));
    Put(env, object, "self", Frozen(env, identity(s->selfPid, s->selfCreation))); return Frozen(env, object);
  });
}
napi_value ReadContext(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    size_t argc = 0; auto s = Receiver(env, info, &argc, nullptr);
    if (!RefreshActive(s) || s->readClaimed) Fail("CONTEXT_NOT_AVAILABLE");
    s->readClaimed = true;
    auto work = std::make_unique<Work>(); work->state = s; work->operation = Operation::Read;
    napi_value promise; N(napi_create_promise(env, &work->deferred, &promise)); auto deferred = work->deferred;
    try { QueueWork(env, std::move(work)); }
    catch (...) { Revoke(s, "READ_QUEUE_FAILED"); N(napi_reject_deferred(env, deferred, Error(env, "READ_QUEUE_FAILED"))); }
    return promise;
  });
}
napi_value WriteAck(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    napi_value args[2]; size_t argc = 2; auto s = Receiver(env, info, &argc, args);
    if (argc != 1 || !RefreshActive(s) || !s->readDelivered || s->ackClaimed) Fail("ACK_NOT_AVAILABLE");
    s->ackClaimed = true;
    auto work = std::make_unique<Work>(); work->state = s; work->operation = Operation::Ack;
    try {
      bool typed = false; N(napi_is_typedarray(env, args[0], &typed)); if (!typed) Fail("ACK_UINT8ARRAY_REQUIRED");
      napi_typedarray_type type; size_t length = 0, offset = 0; void* data = nullptr; napi_value buffer;
      N(napi_get_typedarray_info(env, args[0], &type, &length, &data, &buffer, &offset));
      bool arrayBuffer = false, detached = false;
      N(napi_is_arraybuffer(env, buffer, &arrayBuffer));
      if (!arrayBuffer) Fail("ACK_SHARED_BUFFER_FORBIDDEN");
      N(napi_is_detached_arraybuffer(env, buffer, &detached));
      if (detached || type != napi_uint8_array || !data || length < 5 || length > kAckLimit) Fail("ACK_UINT8ARRAY_REQUIRED");
      work->bytes.assign(static_cast<const BYTE*>(data), static_cast<const BYTE*>(data) + length);
      CheckFrame(work->bytes, kAckLimit);
    } catch (...) { Revoke(s, "ACK_INVALID"); throw; }
    napi_value promise; N(napi_create_promise(env, &work->deferred, &promise)); auto deferred = work->deferred;
    try { QueueWork(env, std::move(work)); }
    catch (...) { Revoke(s, "ACK_QUEUE_FAILED"); N(napi_reject_deferred(env, deferred, Error(env, "ACK_QUEUE_FAILED"))); }
    return promise;
  });
}
struct Unsubscribe { std::shared_ptr<Delivery> state; uint64_t id; };
napi_value RemoveSubscription(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    void* raw = nullptr; size_t argc = 0; N(napi_get_cb_info(env, info, &argc, nullptr, nullptr, &raw));
    auto& subscription = *static_cast<Unsubscribe*>(raw); auto& list = subscription.state->subscriptions;
    auto found = std::find_if(list.begin(), list.end(), [&](const Subscription& item) { return item.id == subscription.id; });
    if (found != list.end()) { N(napi_delete_reference(env, found->callback)); list.erase(found); }
    return Undefined(env);
  });
}
napi_value OnLoss(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    napi_value args[2]; size_t argc = 2; auto s = Receiver(env, info, &argc, args);
    napi_valuetype type;
    if (argc != 1) Fail("LOSS_CALLBACK_REQUIRED"); N(napi_typeof(env, args[0], &type));
    if (type != napi_function || s->subscriptions.size() >= 32) Fail("LOSS_CALLBACK_REQUIRED");
    uint64_t id = s->nextSubscription++;
    napi_ref callback; N(napi_create_reference(env, args[0], 1, &callback));
    auto unsubscribe = std::make_unique<Unsubscribe>(Unsubscribe{s, id});
    napi_value function;
    N(napi_create_function(env, "unsubscribe", NAPI_AUTO_LENGTH, RemoveSubscription, unsubscribe.get(), &function));
    N(napi_add_finalizer(env, function, unsubscribe.get(), [](napi_env, void* raw, void*) {
      delete static_cast<Unsubscribe*>(raw);
    }, nullptr, nullptr));
    unsubscribe.release(); s->subscriptions.push_back(Subscription{id, callback, false});
    if (s->revoked.load()) DeliverLoss(env, s);
    return function;
  });
}
napi_value Active(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    size_t argc = 0; auto s = Receiver(env, info, &argc, nullptr); return Bool(env, RefreshActive(s));
  });
}
napi_value RevokeMethod(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    napi_value args[2]; size_t argc = 2; auto s = Receiver(env, info, &argc, args);
    if (argc != 1) Fail("REVOKE_REASON_REQUIRED");
    std::string reason = SafeReason(ReadString(env, args[0], 80)); Revoke(s, reason.c_str());
    return Undefined(env);
  });
}
napi_value CloseAndDrain(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    napi_value args[2]; size_t argc = 2; auto s = Receiver(env, info, &argc, args);
    if (argc != 1) Fail("CLOSE_DEADLINE_REQUIRED");
    DWORD timeout = ReadDeadline(env, args[0], 10000);
    Revoke(s, "CLOSED");
    if (s->closePromise) { napi_value promise; N(napi_get_reference_value(env, s->closePromise, &promise)); return promise; }
    auto work = std::make_unique<Work>(); work->state = s; work->operation = Operation::Close;
    work->closeDeadline = GetTickCount64() + timeout;
    napi_value promise; N(napi_create_promise(env, &work->deferred, &promise)); auto deferred = work->deferred;
    N(napi_create_reference(env, promise, 1, &s->closePromise));
    try { QueueWork(env, std::move(work)); }
    catch (...) { s->drainUnknown.store(true); RetainUnknown(s); N(napi_resolve_deferred(env, deferred, String(env, "UNKNOWN"))); }
    return promise;
  });
}
napi_value MakeDelivery(napi_env env, const std::shared_ptr<Delivery>& s) {
  napi_value object = Object(env);
  auto holder = std::make_unique<std::shared_ptr<Delivery>>(s);
  N(napi_wrap(env, object, holder.get(), FinalizeDelivery, nullptr, nullptr)); holder.release();
  N(napi_type_tag_object(env, object, &kDeliveryTag));
  napi_property_descriptor properties[] = {
    {"getStaticExpectation", nullptr, Expectation, nullptr, nullptr, nullptr, napi_default, nullptr},
    {"getObservedFacts", nullptr, Facts, nullptr, nullptr, nullptr, napi_default, nullptr},
    {"readContextFrame", nullptr, ReadContext, nullptr, nullptr, nullptr, napi_default, nullptr},
    {"writeAckFrame", nullptr, WriteAck, nullptr, nullptr, nullptr, napi_default, nullptr},
    {"onLoss", nullptr, OnLoss, nullptr, nullptr, nullptr, napi_default, nullptr},
    {"isActive", nullptr, Active, nullptr, nullptr, nullptr, napi_default, nullptr},
    {"revoke", nullptr, RevokeMethod, nullptr, nullptr, nullptr, napi_default, nullptr},
    {"closeAndDrain", nullptr, CloseAndDrain, nullptr, nullptr, nullptr, napi_default, nullptr}
  };
  N(napi_define_properties(env, object, std::size(properties), properties)); return Frozen(env, object);
}

struct Addon { bool openClaimed = false; };
napi_value Open(napi_env env, napi_callback_info info) {
  return Guard(env, [&] {
    napi_value args[2]; size_t argc = 2; void* raw = nullptr;
    N(napi_get_cb_info(env, info, &argc, args, nullptr, &raw)); auto* addon = static_cast<Addon*>(raw);
    if (argc != 1 || addon->openClaimed) Fail("ONE_STARTUP_ATTEMPT_REQUIRED");
    napi_valuetype type; N(napi_typeof(env, args[0], &type));
    if (type != napi_object) Fail("STARTUP_OPTIONS_REQUIRED");
    napi_value keys;
    N(napi_get_all_property_names(env, args[0], napi_key_own_only, napi_key_all_properties, napi_key_numbers_to_strings, &keys));
    uint32_t count = 0; N(napi_get_array_length(env, keys, &count)); if (count != 3) Fail("STARTUP_OPTION_KEYS");
    for (uint32_t i = 0; i < count; ++i) {
      napi_value key; N(napi_get_element(env, keys, i, &key)); std::string name = ReadString(env, key, 32);
      if (name != "pipeName" && name != "inheritedBHandle" && name != "deadlineMs") Fail("STARTUP_OPTION_KEYS");
    }
    napi_value pipeName, inherited, deadline;
    N(napi_get_named_property(env, args[0], "pipeName", &pipeName));
    N(napi_get_named_property(env, args[0], "inheritedBHandle", &inherited));
    N(napi_get_named_property(env, args[0], "deadlineMs", &deadline));
    auto work = std::make_unique<Work>(); work->operation = Operation::Open;
    work->pipeName = ParsePipe(ReadString(env, pipeName, 128));
    work->inheritedHandle = ParseHandle(ReadString(env, inherited, 20));
    DWORD timeout = ReadDeadline(env, deadline, 5000);
    auto s = std::make_shared<Delivery>(); work->state = s;
    if (!s->cancel.Valid() || !s->progress.Valid()) Fail("STARTUP_EVENT");
    s->deadline = GetTickCount64() + timeout;
    napi_value promise; N(napi_create_promise(env, &s->openDeferred, &promise));
    if (addon->openClaimed) Fail("ONE_STARTUP_ATTEMPT_REQUIRED"); // Reject getter reentrancy.
    addon->openClaimed = true; // One attempt, no replacement endpoint/retry.
    try {
      auto bridgeHolder = std::make_unique<std::shared_ptr<Delivery>>(s);
      N(napi_create_threadsafe_function(env, nullptr, nullptr, String(env, "qa.peer-loss"), 0, 1,
          bridgeHolder.get(), [](napi_env, void* raw, void*) { delete static_cast<std::shared_ptr<Delivery>*>(raw); },
          s.get(), CallNotice, &s->bridge));
      bridgeHolder.release(); s->bridgeOpen = true;
      // Native background monitoring alone must not prevent actual M exit.
      N(napi_unref_threadsafe_function(env, s->bridge));
      auto cleanupHolder = std::make_unique<std::shared_ptr<Delivery>>(s);
      N(napi_add_env_cleanup_hook(env, CleanupEnvironment, cleanupHolder.get())); cleanupHolder.release();
      auto monitorHolder = std::make_unique<std::shared_ptr<Delivery>>(s);
      s->monitor.Reset(CreateThread(nullptr, 0, Monitor, monitorHolder.get(), 0, nullptr));
      if (!s->monitor.Valid()) Fail("MONITOR_THREAD");
      monitorHolder.release(); QueueWork(env, std::move(work));
    } catch (const std::exception& error) {
      Revoke(s, "OPEN_QUEUE_FAILED"); SettleFailedOpen(env, s, error.what());
    } catch (...) {
      Revoke(s, "OPEN_QUEUE_FAILED"); SettleFailedOpen(env, s, "OPEN_QUEUE_FAILED");
    }
    return promise;
  });
}
napi_value Init(napi_env env, napi_value exports) {
  return Guard(env, [&] {
    // Hold our DLL before any worker can outlive its JS environment.
    auto& keeper = Self();
    {
      std::lock_guard<std::mutex> lock(keeper.mutex);
      if (!keeper.module && !GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS,
          reinterpret_cast<LPCWSTR>(&Init), &keeper.module)) Fail("SELF_MODULE_REFERENCE");
    }
    auto addon = std::make_unique<Addon>();
    napi_property_descriptor property{"openBStartupDelivery", nullptr, Open, nullptr, nullptr, nullptr, napi_enumerable, addon.get()};
    N(napi_define_properties(env, exports, 1, &property));
    N(napi_add_env_cleanup_hook(env, [](void* raw) { delete static_cast<Addon*>(raw); }, addon.get()));
    addon.release(); return Frozen(env, exports);
  });
}
} // namespace qa

NAPI_MODULE(NODE_GYP_MODULE_NAME, qa::Init)
