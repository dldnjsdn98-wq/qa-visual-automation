// closed-startup/1 sealed Windows x64 CPython 3.12 host.
// /MT and delayed python312.dll are mandatory: no Python DLL code runs until
// the signed host, embedded resources, and the entire runtime closure are held
// open and verified. generated/ is produced by build_bootstrap.py, never hand-edited.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <wintrust.h>
#include <softpub.h>
#include <wincrypt.h>
#include <bcrypt.h>
#include <delayimp.h>
#include <shlobj.h>
#include <sddl.h>
#include <winternl.h>
#include <cwctype>
#include <cctype>
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <limits>
#include <map>
#include <iterator>
#include <mutex>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#if defined(QA_B_COMPILE_ONLY)
#if QA_B_COMPILE_ONLY != 1
#error QA_B_COMPILE_ONLY_must_equal_1
#endif
#include <qa_b_compile_contract.hpp>
// A real qa_sealed namespace cannot coexist with this diagnostic alias.
namespace qa_sealed = qa_b_compile_only;
extern "C" void qa_b_compile_only_unresolved_link_sentinel();
// This reference resides in the OBJ; no linker is invoked by this profile.
#pragma comment(linker, "/include:qa_b_compile_only_unresolved_link_sentinel")
#else
#include "generated/qa_bootstrap_manifest.h"
#endif
static_assert(sizeof(void*) == 8, "closed-startup requires Windows x64");
static_assert(PY_MAJOR_VERSION == 3 && PY_MINOR_VERSION == 12, "CPython 3.12 headers required");

#pragma comment(lib, "bcrypt.lib")
#pragma comment(lib, "crypt32.lib")
#pragma comment(lib, "wintrust.lib")
#pragma comment(lib, "delayimp.lib")
#pragma comment(lib, "shell32.lib")
#pragma comment(lib, "ole32.lib")
#pragma comment(lib, "uuid.lib")
#pragma comment(lib, "advapi32.lib")
#pragma comment(linker, "/DELAYLOAD:python312.dll")
#pragma comment(linker, "/DEPENDENTLOADFLAG:0x800")

namespace {
constexpr char kEvidenceName[] = "qa.closed-startup.evidence/1";
constexpr char kKeeperName[] = "qa.closed-startup.keeper/1";
constexpr char kWorkName[] = "qa.closed-startup.native-work/1";
constexpr DWORD kSharing = FILE_SHARE_READ; // deny write/delete, including directories
struct Failure : std::runtime_error { using std::runtime_error::runtime_error; };
void require(bool ok, const char* code) { if (!ok) throw Failure(code); }
bool valid(HANDLE h) { return h && h != INVALID_HANDLE_VALUE; }

// Deliberately heap allocated and NEVER deleted, including on normal wmain
// return. The OS, rather than Py_FinalizeEx/C++ static destructors, closes
// self/recovery handles when this process actually exits. Shared ancestors have
// one retained handle; no Python capsule destructor can release it.
struct Keeper {
  std::mutex mutex;
  std::vector<HANDLE> self;
  std::vector<HANDLE> recovery;
  std::set<std::wstring> paths;
  std::set<void*> work;
  bool quiescing = false;
  bool python_finalized = false;
  bool recovery_hold = false;
  bool tail_releasing = false;
  bool root_release_phase = false;
  struct Lease { HANDLE handle; DWORD kind; };
  std::map<uint64_t, Lease> leases;
  uint64_t next_token = 1;
};
Keeper* const keeper = new Keeper;
HMODULE verified_python = nullptr;
std::wstring host_path, installed_dir;
std::string host_sha256;
std::vector<DLL_DIRECTORY_COOKIE> dll_cookies;
struct Evidence {
  bool issued = false, consumed = false;
  std::string role;
  std::wstring pipe;
  HANDLE inherited_b = nullptr;
};
Evidence evidence;
PyObject* issued_dict = nullptr; // owned until interpreter finalization
bool python_started = false;
std::wstring validated_root_path;
std::string validated_root_uuid;

struct Handle {
  HANDLE h = INVALID_HANDLE_VALUE;
  explicit Handle(HANDLE v) : h(v) {}
  ~Handle() { if (valid(h)) CloseHandle(h); }
  HANDLE release() { auto v = h; h = INVALID_HANDLE_VALUE; return v; }
};
std::wstring wide(const std::string& v) {
  if (v.empty()) return {};
  int n = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, v.data(),
                            static_cast<int>(v.size()), nullptr, 0);
  require(n > 0, "UTF8");
  std::wstring out(n, L'\0');
  require(MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, v.data(),
          static_cast<int>(v.size()), out.data(), n) == n, "UTF8");
  return out;
}
std::string hex(const BYTE* data, size_t size) {
  const char* digits = "0123456789abcdef";
  std::string out(size * 2, '0');
  for (size_t i = 0; i != size; ++i) {
    out[i * 2] = digits[data[i] >> 4]; out[i * 2 + 1] = digits[data[i] & 15];
  }
  return out;
}
struct Hash {
  BCRYPT_ALG_HANDLE algorithm = nullptr;
  BCRYPT_HASH_HANDLE value = nullptr;
  std::vector<BYTE> state;
  Hash() {
    require(BCryptOpenAlgorithmProvider(&algorithm, BCRYPT_SHA256_ALGORITHM,
                                       nullptr, 0) == 0, "SHA256_PROVIDER");
    DWORD size = 0, written = 0;
    require(BCryptGetProperty(algorithm, BCRYPT_OBJECT_LENGTH,
           reinterpret_cast<BYTE*>(&size), sizeof(size), &written, 0) == 0,
            "SHA256_STATE");
    state.resize(size);
    require(BCryptCreateHash(algorithm, &value, state.data(), size, nullptr, 0, 0)
            == 0, "SHA256_CREATE");
  }
  void add(const BYTE* data, size_t size) {
    while (size) {
      ULONG n = static_cast<ULONG>((std::min)(size, size_t(1 << 20)));
      require(BCryptHashData(value, const_cast<BYTE*>(data), n, 0) == 0,
              "SHA256_UPDATE");
      data += n; size -= n;
    }
  }
  std::string finish() {
    std::array<BYTE, 32> bytes{};
    require(BCryptFinishHash(value, bytes.data(), DWORD(bytes.size()), 0) == 0,
            "SHA256_FINISH");
    return hex(bytes.data(), bytes.size());
  }
  ~Hash() {
    if (value) BCryptDestroyHash(value);
    if (algorithm) BCryptCloseAlgorithmProvider(algorithm, 0);
  }
};
std::string hash_file(HANDLE file, uint64_t* length = nullptr) {
  LARGE_INTEGER zero{}, size{};
  require(GetFileSizeEx(file, &size) && size.QuadPart >= 0 &&
          SetFilePointerEx(file, zero, nullptr, FILE_BEGIN), "HASH_SEEK");
  Hash hash;
  std::array<BYTE, 65536> buffer{};
  uint64_t total = 0;
  DWORD n = 0;
  do {
    require(ReadFile(file, buffer.data(), DWORD(buffer.size()), &n, nullptr),
            "HASH_READ");
    hash.add(buffer.data(), n); total += n;
  } while (n);
  require(total == uint64_t(size.QuadPart), "HASH_LENGTH_CHANGED");
  if (length) *length = total;
  require(SetFilePointerEx(file, zero, nullptr, FILE_BEGIN), "HASH_REWIND");
  return hash.finish();
}
std::wstring canonical(HANDLE file) {
  DWORD n = GetFinalPathNameByHandleW(file, nullptr, 0,
                                    FILE_NAME_NORMALIZED | VOLUME_NAME_DOS);
  require(n > 0, "FINAL_PATH");
  std::wstring path(n, L'\0');
  DWORD got = GetFinalPathNameByHandleW(file, path.data(), n,
                                      FILE_NAME_NORMALIZED | VOLUME_NAME_DOS);
  require(got && got < n, "FINAL_PATH"); path.resize(got);
  require(path.rfind(L"\\\\?\\", 0) == 0 && path.size() > 7 &&
          path[5] == L':' && path[6] == L'\\', "LOCAL_DRIVE_ONLY");
  return path.substr(4);
}
std::wstring folded(std::wstring s) {
  std::transform(s.begin(), s.end(), s.begin(), towlower); return s;
}
HANDLE retain_path(const std::wstring& path, bool directory) {
  auto key = folded(path);
  // Callers hold the native startup/peer GIL; this map has no close operation.
  static auto* handles = new std::map<std::wstring, HANDLE>;
  auto found = handles->find(key);
  if (found != handles->end()) return found->second;
  HANDLE h = CreateFileW(path.c_str(), directory ?
      (FILE_LIST_DIRECTORY | FILE_READ_ATTRIBUTES) : GENERIC_READ,
      kSharing, nullptr, OPEN_EXISTING,
      FILE_FLAG_OPEN_REPARSE_POINT | (directory ? FILE_FLAG_BACKUP_SEMANTICS : 0),
      nullptr);
  require(valid(h), "PROTECTION_OPEN");
  // Retain even a failed-validation handle conservatively; failures never enter Python.
  keeper->self.push_back(h);
  FILE_ATTRIBUTE_TAG_INFO tag{};
  require(GetFileInformationByHandleEx(h, FileAttributeTagInfo, &tag, sizeof(tag)),
          "PROTECTION_ATTRIBUTES");
  require(!(tag.FileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) &&
          bool(tag.FileAttributes & FILE_ATTRIBUTE_DIRECTORY) == directory,
          "PROTECTION_REPARSE_OR_KIND");
  require(folded(canonical(h)) == key, "PROTECTION_ALIAS");
  handles->emplace(key, h); keeper->paths.insert(key); return h;
}
void retain_ancestors(const std::wstring& path) {
  require(path.size() > 3 && path[1] == L':' && path[2] == L'\\' &&
          path.rfind(L"\\\\", 0) != 0, "ABSOLUTE_LOCAL_PATH");
  retain_path(path.substr(0, 3), true);
  for (size_t i = path.find(L'\\', 3); i != std::wstring::npos;
       i = path.find(L'\\', i + 1)) retain_path(path.substr(0, i), true);
}
HANDLE protected_file(const std::wstring& path) {
  retain_ancestors(path); return retain_path(path, false);
}
std::wstring relative_path(const char* relative) {
  auto s = wide(relative);
  require(!s.empty() && s[0] != L'/' && s[0] != L'\\' &&
          s.find(L':') == std::wstring::npos && s.find(L"..") == std::wstring::npos,
          "MANIFEST_PATH");
  std::replace(s.begin(), s.end(), L'/', L'\\');
  return installed_dir + L"\\" + s;
}
std::string verify_publisher(HANDLE file, const std::wstring& path,
                             const std::vector<std::string>& pins) {
  require(!pins.empty(), "PUBLISHER_UNCONFIGURED");
  WINTRUST_FILE_INFO info{}; info.cbStruct = sizeof(info);
  info.pcwszFilePath = path.c_str(); info.hFile = file;
  WINTRUST_DATA data{}; data.cbStruct = sizeof(data);
  data.dwUIChoice = WTD_UI_NONE; data.fdwRevocationChecks = WTD_REVOKE_NONE;
  data.dwUnionChoice = WTD_CHOICE_FILE; data.pFile = &info;
  data.dwStateAction = WTD_STATEACTION_VERIFY;
  data.dwProvFlags = WTD_CACHE_ONLY_URL_RETRIEVAL | WTD_DISABLE_MD2_MD4;
  GUID action = WINTRUST_ACTION_GENERIC_VERIFY_V2;
  LONG status = WinVerifyTrust(nullptr, &action, &data);
  std::string signer;
  if (status == ERROR_SUCCESS) {
    auto provider = WTHelperProvDataFromStateData(data.hWVTStateData);
    auto chain = provider ? WTHelperGetProvSignerFromChain(provider, 0, FALSE, 0)
                          : nullptr;
    if (chain && chain->csCertChain && chain->pasCertChain[0].pCert) {
      auto cert = chain->pasCertChain[0].pCert;
      std::array<BYTE, 32> digest{}; DWORD size = DWORD(digest.size());
      if (CryptHashCertificate2(BCRYPT_SHA256_ALGORITHM, 0, nullptr,
          cert->pbCertEncoded, cert->cbCertEncoded, digest.data(), &size) &&
          size == digest.size()) signer = hex(digest.data(), size);
    }
  }
  data.dwStateAction = WTD_STATEACTION_CLOSE;
  WinVerifyTrust(nullptr, &action, &data);
  require(status == ERROR_SUCCESS &&
          std::find(pins.begin(), pins.end(), signer) != pins.end(),
          "AUTHENTICODE_OR_PUBLISHER");
  return signer;
}
std::vector<std::string> host_publishers() {
  return std::vector<std::string>(std::begin(qa_sealed::host_publishers),
                                 std::end(qa_sealed::host_publishers));
}
struct Bytes { const BYTE* data; size_t size; };
Bytes resource(int id, const char* expected) {
  HMODULE self = GetModuleHandleW(nullptr);
  auto r = FindResourceW(self, MAKEINTRESOURCEW(id), MAKEINTRESOURCEW(10)); // RT_RCDATA is integer type 10, independent of UNICODE.
  require(r != nullptr, "RESOURCE_MISSING");
  DWORD n = SizeofResource(self, r);
  auto loaded = LoadResource(self, r);
  auto bytes = static_cast<const BYTE*>(LockResource(loaded));
  require(n && bytes, "RESOURCE_EMPTY");
  Hash hash; hash.add(bytes, n);
  require(hash.finish() == expected, "RESOURCE_HASH"); return {bytes, n};
}
void verify_closure() {
  require(qa_sealed::policy_configured, "POLICY_UNCONFIGURED");
  require(evidence.role != "PROVISION" || qa_sealed::provisioning_authorized,
          "PROVISIONING_NOT_AUTHORIZED");
  auto own = protected_file(host_path);
  verify_publisher(own, host_path, host_publishers());
  host_sha256 = hash_file(own);
  resource(101, qa_sealed::archive_sha256);
  resource(102, qa_sealed::policy_sha256);
  resource(103, qa_sealed::manifest_sha256);
  if (qa_sealed::namespace_qualified)
    resource(104, qa_sealed::namespace_recipe_sha256);
  for (const auto& entry : qa_sealed::files) {
    auto path = relative_path(entry.path);
    auto file = protected_file(path);
    uint64_t n = 0;
    require(hash_file(file, &n) == entry.sha256 && n == entry.length,
            "RUNTIME_ARTIFACT_HASH");
    if (entry.publisher_sha256 && entry.publisher_sha256[0])
      verify_publisher(file, path, {entry.publisher_sha256});
    // Non-PE artifacts are authenticated by their digest in the signed PE's
    // manifest; native artifacts additionally require their selected publisher.
  }
  // Initialization still uses CPython's stock zip/extension finders. Reject
  // every extra runtime directory entry before those finders can run, so an
  // unlisted .py/.pth/PYD cannot shadow a verified standard-library module.
  std::map<std::wstring, std::set<std::wstring>> directories;
  for (const auto& entry : qa_sealed::directory_entries)
    directories[relative_path(entry.directory)].insert(folded(wide(entry.name)));
  for (const auto& directory : directories) {
    retain_ancestors(directory.first + L"\\sentinel");
    WIN32_FIND_DATAW info{};
    HANDLE search = FindFirstFileW((directory.first + L"\\*").c_str(), &info);
    require(search != INVALID_HANDLE_VALUE, "RUNTIME_DIRECTORY_ENUMERATION");
    std::set<std::wstring> observed;
    bool ok = true;
    do {
      std::wstring name(info.cFileName);
      if (name == L"." || name == L"..") continue;
      if (info.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) ok = false;
      observed.insert(folded(name));
    } while (FindNextFileW(search, &info));
    DWORD error = GetLastError(); FindClose(search);
    require(ok && error == ERROR_NO_MORE_FILES && observed == directory.second,
            "RUNTIME_DIRECTORY_NOT_CLOSED");
  }
}
void restrict_loader() {
  require(SetDllDirectoryW(L"") && SetDefaultDllDirectories(
              LOAD_LIBRARY_SEARCH_SYSTEM32 | LOAD_LIBRARY_SEARCH_USER_DIRS),
          "DLL_SEARCH_POLICY");
  for (const char* dir : qa_sealed::dll_directories) {
    auto absolute = relative_path(dir);
    retain_ancestors(absolute + L"\\sentinel");
    auto cookie = AddDllDirectory(absolute.c_str());
    require(cookie != nullptr, "DLL_DIRECTORY"); dll_cookies.push_back(cookie);
  }
  auto path = relative_path(qa_sealed::python_dll);
  verified_python = LoadLibraryExW(path.c_str(), nullptr,
      LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR | LOAD_LIBRARY_SEARCH_SYSTEM32);
  require(verified_python != nullptr, "PYTHON_LOAD");
}
HANDLE decimal_handle(const std::wstring& v) {
  require(!v.empty() && v.size() <= 20 && v[0] != L'0', "HANDLE_DECIMAL");
  uint64_t n = 0;
  for (wchar_t c : v) {
    require(c >= L'0' && c <= L'9', "HANDLE_DECIMAL");
    unsigned digit = c - L'0';
    require(n <= ((std::numeric_limits<uintptr_t>::max)() - digit) / 10,
            "HANDLE_OVERFLOW"); n = n * 10 + digit;
  }
  HANDLE h = reinterpret_cast<HANDLE>(static_cast<uintptr_t>(n));
  DWORD flags = 0;
  require(valid(h) && GetHandleInformation(h, &flags) &&
          (flags & HANDLE_FLAG_INHERIT), "HANDLE_NOT_INHERITED");
  require(GetProcessId(h) != 0 && WaitForSingleObject(h, 0) == WAIT_TIMEOUT,
          "B_HANDLE_DEAD_OR_INVALID"); return h;
}
void cli(int argc, wchar_t** argv) {
  if (argc == 2 && std::wstring(argv[1]) == L"--role=B") evidence.role = "B";
  else if (argc == 2 && std::wstring(argv[1]) == L"--provision")
    evidence.role = "PROVISION";
  else if (argc == 6 && std::wstring(argv[1]) == L"--role=A" &&
      std::wstring(argv[2]) == L"--b-pipe" &&
      std::wstring(argv[4]) == L"--b-handle") {
    evidence.role = "A"; evidence.pipe = argv[3];
    require(evidence.pipe.rfind(L"\\\\.\\pipe\\", 0) == 0 &&
            evidence.pipe.size() > 9 && evidence.pipe.size() <= 256,
            "LOCAL_PIPE_LOCATOR");
    for (size_t i = 9; i < evidence.pipe.size(); ++i) {
      auto c = evidence.pipe[i];
      require((c >= L'a' && c <= L'z') || (c >= L'A' && c <= L'Z') ||
              (c >= L'0' && c <= L'9') || c == L'-' || c == L'_' || c == L'.',
              "PIPE_LOCATOR_SYNTAX");
    }
    evidence.inherited_b = decimal_handle(argv[5]);
  } else throw Failure("CLOSED_CLI");
}

PyObject* py_error(const char* code) {
  auto error = reinterpret_cast<PyObject**>(GetProcAddress(verified_python, "PyExc_RuntimeError"));
  if (!error) RaiseFailFastException(nullptr, nullptr, 0);
  PyErr_SetString(*error, code); return nullptr;
}
// Delay loading cannot import DLL data. Resolve type/singleton data only after
// native verification, rather than referencing PyList_Type/PyExc_* at link time.
bool exact_type(PyObject* object, const char* name) {
  return object && Py_TYPE(object) == reinterpret_cast<PyTypeObject*>(
      GetProcAddress(verified_python, name));
}
PyObject* none() {
  return Py_NewRef(reinterpret_cast<PyObject*>(GetProcAddress(verified_python, "_Py_NoneStruct")));
}
PyObject* get_evidence(PyObject*, PyObject*) {
  if (evidence.issued) return py_error("EVIDENCE_ALREADY_ISSUED");
  auto result = PyCapsule_New(&evidence, kEvidenceName, nullptr);
  if (result) evidence.issued = true;
  return result;
}
void dict_set(PyObject* d, const char* key, PyObject* value) {
  if (!value) throw Failure("PYTHON_ALLOCATION");
  int status = PyDict_SetItemString(d, key, value); Py_DECREF(value);
  require(status == 0, "PYTHON_DICT");
}
Keeper* checked_keeper(PyObject* capsule) {
  if (!PyCapsule_IsValid(capsule, kKeeperName) ||
      PyCapsule_GetPointer(capsule, kKeeperName) != keeper)
    throw Failure("FOREIGN_KEEPER");
  return keeper;
}
PyObject* keep_handles(PyObject*, PyObject* args, PyObject* kwargs) {
  PyObject* handles = nullptr; const char* closure = nullptr;
  static const char* names[] = {"handles", "closure", nullptr};
  if (!PyArg_ParseTupleAndKeywords(args, kwargs, "Os:keep_handles",
      const_cast<char**>(names), &handles, &closure)) return nullptr;
  try {
    require(exact_type(handles, "PyList_Type"), "KEEPER_HANDLE_LIST");
    require(std::string(closure) == "self" || std::string(closure) == "recovery",
            "KEEPER_CLOSURE");
    auto count = PyList_Size(handles);
    require(count >= 0 && count <= 8192, "KEEPER_HANDLE_LIMIT");
    std::lock_guard<std::mutex> lock(keeper->mutex);
    auto& dest = std::string(closure) == "self" ? keeper->self : keeper->recovery;
    // Commit each duplicate immediately. A later invalid handle cannot release
    // already acquired recovery protection.
    for (Py_ssize_t i = 0; i < count; ++i) {
      auto item = PyList_GetItem(handles, i);
      require(exact_type(item, "PyLong_Type"), "KEEPER_HANDLE_TYPE");
      auto value = PyLong_AsUnsignedLongLong(item);
      require(!PyErr_Occurred() && value > 0 &&
              value < (std::numeric_limits<uintptr_t>::max)(), "KEEPER_HANDLE");
      HANDLE copy = nullptr;
      require(DuplicateHandle(GetCurrentProcess(), reinterpret_cast<HANDLE>(
          static_cast<uintptr_t>(value)), GetCurrentProcess(), &copy, 0, FALSE,
          DUPLICATE_SAME_ACCESS), "KEEPER_DUPLICATE");
      dest.push_back(copy);
    }
    return PyLong_FromSsize_t(count);
  } catch (const Failure& e) { return py_error(e.what()); }
}
PyObject* consume_evidence(PyObject*, PyObject* capsule) {
  if (!PyCapsule_IsValid(capsule, kEvidenceName) ||
      PyCapsule_GetPointer(capsule, kEvidenceName) != &evidence ||
      !evidence.issued || evidence.consumed) return py_error("FOREIGN_OR_SPENT_EVIDENCE");
  evidence.consumed = true;
  PyObject* out = PyDict_New();
  if (!out) return nullptr;
  try {
    auto bytes = resource(102, qa_sealed::policy_sha256);
    PyObject* json = PyImport_ImportModule("json");
    require(json != nullptr, "POLICY_JSON_IMPORT");
    PyObject* policy = PyObject_CallMethod(json, "loads", "s#",
        reinterpret_cast<const char*>(bytes.data), Py_ssize_t(bytes.size));
    Py_DECREF(json); require(exact_type(policy, "PyDict_Type"), "POLICY_MAPPING");
    dict_set(out, "policy", policy);
    dict_set(out, "role", PyUnicode_FromString(evidence.role.c_str()));
    dict_set(out, "installed_dir", PyUnicode_FromWideChar(installed_dir.data(), installed_dir.size()));
    dict_set(out, "installation_dir", PyUnicode_FromWideChar(installed_dir.data(), installed_dir.size()));
    dict_set(out, "host_image", PyUnicode_FromWideChar(host_path.data(), host_path.size()));
    dict_set(out, "host_sha256", PyUnicode_FromString(host_sha256.c_str()));
    dict_set(out, "pipe_name", PyUnicode_FromWideChar(evidence.pipe.data(), evidence.pipe.size()));
    dict_set(out, "inherited_b_handle", PyLong_FromUnsignedLongLong(
        reinterpret_cast<uintptr_t>(evidence.inherited_b)));
    dict_set(out, "protection_keeper", PyCapsule_New(keeper, kKeeperName, nullptr));
    PyObject* module = PyImport_ImportModule("_qa_bootstrap");
    require(module != nullptr, "BUILTIN_MODULE");
    auto keep = PyObject_GetAttrString(module, "keep_handles"); Py_DECREF(module);
    dict_set(out, "keep_handles", keep);
    dict_set(out, "_native_evidence", Py_NewRef(capsule));
    issued_dict = Py_NewRef(out);
    return out;
  } catch (const Failure& e) { Py_DECREF(out); return py_error(e.what()); }
}
PyObject* json_bytes(const BYTE* bytes, size_t length) {
  auto json = PyImport_ImportModule("json"); require(json != nullptr, "JSON_IMPORT");
  auto result = PyObject_CallMethod(json, "loads", "s#",
      reinterpret_cast<const char*>(bytes), Py_ssize_t(length));
  Py_DECREF(json); require(exact_type(result, "PyDict_Type"), "JSON_MAPPING");
  return result;
}
std::string root_uuid() {
  PWSTR known = nullptr;
  require(SUCCEEDED(SHGetKnownFolderPath(FOLDERID_LocalAppData,
      KF_FLAG_DONT_VERIFY, nullptr, &known)) && known, "KNOWN_FOLDER");
  std::wstring root(known); CoTaskMemFree(known);
  root += L"\\" + wide(qa_sealed::root_suffix);
  auto registration_path = root + L"\\control\\root-registration.json";
  struct SnapshotAncestors {
    std::vector<HANDLE> handles;
    ~SnapshotAncestors() {for (auto h : handles) CloseHandle(h);}
  } ancestors;
  // Temporary preflight leases permit the eventual native durability owner to
  // acquire its existing write rights. They do not become B-self code leases.
  for (size_t end = 3; end != std::wstring::npos;) {
    auto part = registration_path.substr(0, end);
    auto h = CreateFileW(part.c_str(), FILE_LIST_DIRECTORY | FILE_READ_ATTRIBUTES | SYNCHRONIZE,
        FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, nullptr);
    require(valid(h), "ROOT_SNAPSHOT_ANCESTOR_OPEN"); ancestors.handles.push_back(h);
    FILE_ATTRIBUTE_TAG_INFO info{};
    require(GetFileInformationByHandleEx(h, FileAttributeTagInfo, &info, sizeof(info)) &&
            !(info.FileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) &&
            folded(canonical(h)) == folded(part), "ROOT_SNAPSHOT_ANCESTOR_IDENTITY");
    end = registration_path.find(L'\\', end == 3 ? 3 : end + 1);
  }
  // Preflight is a read-only snapshot, not current-commit authority. Do not
  // retain a deny-write self handle on mutable session metadata: the locked
  // current gate receives its actual protected read/write handles separately.
  Handle registration(CreateFileW(registration_path.c_str(), GENERIC_READ,
      FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING,
      FILE_FLAG_OPEN_REPARSE_POINT, nullptr));
  require(valid(registration.h), "ROOT_REGISTRATION_OPEN");
  auto file = registration.h;
  FILE_ATTRIBUTE_TAG_INFO tag{};
  require(GetFileInformationByHandleEx(file, FileAttributeTagInfo, &tag, sizeof(tag)) &&
          !(tag.FileAttributes & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY)) &&
          folded(canonical(file)) == folded(registration_path), "ROOT_REGISTRATION_IDENTITY");
  LARGE_INTEGER size{}, zero{};
  require(GetFileSizeEx(file, &size) && size.QuadPart > 0 && size.QuadPart <= 65536 &&
          SetFilePointerEx(file, zero, nullptr, FILE_BEGIN), "ROOT_REGISTRATION_SIZE");
  std::vector<BYTE> bytes(size_t(size.QuadPart)); DWORD n = 0;
  require(ReadFile(file, bytes.data(), DWORD(bytes.size()), &n, nullptr) &&
          n == bytes.size(), "ROOT_REGISTRATION_READ");
  auto record = json_bytes(bytes.data(), bytes.size());
  auto value = PyDict_GetItemString(record, "root_id");
  const char* text = value ? PyUnicode_AsUTF8(value) : nullptr;
  std::string uuid = text ? text : ""; Py_DECREF(record);
  require(uuid.size() == 36 && uuid != "00000000-0000-0000-0000-000000000000", "ROOT_UUID");
  for (size_t i = 0; i < uuid.size(); ++i) {
    if (i == 8 || i == 13 || i == 18 || i == 23) require(uuid[i] == '-', "ROOT_UUID");
    else require((uuid[i] >= '0' && uuid[i] <= '9') ||
                 (uuid[i] >= 'a' && uuid[i] <= 'f'), "ROOT_UUID");
  }
  return uuid;
}
PyObject* make_provision_snapshot(PyObject* candidate);
PyObject* validate_provision_evidence(PyObject*, PyObject* candidate) {
  return make_provision_snapshot(candidate);
}
PyObject* validate_evidence(PyObject*, PyObject* candidate) {
  try {
    require(evidence.consumed && issued_dict &&
        (candidate == issued_dict ||
         (PyCapsule_IsValid(candidate, kEvidenceName) &&
          PyCapsule_GetPointer(candidate, kEvidenceName) == &evidence)),
        "FOREIGN_NATIVE_EVIDENCE");
    PWSTR known = nullptr;
    require(SUCCEEDED(SHGetKnownFolderPath(FOLDERID_LocalAppData,
        KF_FLAG_DONT_VERIFY, nullptr, &known)) && known, "KNOWN_FOLDER");
    std::wstring root(known); CoTaskMemFree(known);
    root += L"\\" + wide(qa_sealed::root_suffix);
    auto bytes = resource(102, qa_sealed::policy_sha256);
    PyObject* out = PyDict_New(); require(out != nullptr, "PYTHON_ALLOCATION");
    dict_set(out, "policy_bytes", PyBytes_FromStringAndSize(
        reinterpret_cast<const char*>(bytes.data), Py_ssize_t(bytes.size)));
    dict_set(out, "installation_dir", PyUnicode_FromWideChar(installed_dir.data(), installed_dir.size()));
    dict_set(out, "root_path", PyUnicode_FromWideChar(root.data(), root.size()));
    auto uuid = root_uuid();
    validated_root_path = root;
    validated_root_uuid = uuid;
    dict_set(out, "root_id", PyUnicode_FromString(uuid.c_str()));
    dict_set(out, "bootstrap_version", PyLong_FromUnsignedLong(qa_sealed::bootstrap_version));
    dict_set(out, "bootstrap_relative_path", PyUnicode_FromString(qa_sealed::host_filename));
    dict_set(out, "seed_target", PyUnicode_FromString(qa_sealed::seed_target));
    return out;
  } catch (const Failure& e) { return py_error(e.what()); }
}
PyObject* archive_bytes(PyObject*, PyObject*) {
  try {
    auto bytes = resource(101, qa_sealed::archive_sha256);
    return PyBytes_FromStringAndSize(reinterpret_cast<const char*>(bytes.data),
                                     Py_ssize_t(bytes.size));
  } catch (const Failure& e) { return py_error(e.what()); }
}
PyObject* native_modules(PyObject*, PyObject*) {
  PyObject* result = PyDict_New(); if (!result) return nullptr;
  try {
    for (const auto& entry : qa_sealed::extensions) {
      auto path = relative_path(entry.path);
      dict_set(result, entry.module, PyUnicode_FromWideChar(path.data(), path.size()));
    }
    return result;
  } catch (const Failure& e) { Py_DECREF(result); return py_error(e.what()); }
}
struct ProcessFacts { DWORD pid; std::string creation; };
ProcessFacts process_facts(HANDLE h) {
  FILETIME created{}, exit{}, kernel{}, user{};
  DWORD pid = GetProcessId(h);
  require(pid && WaitForSingleObject(h, 0) == WAIT_TIMEOUT &&
          GetProcessTimes(h, &created, &exit, &kernel, &user), "PEER_PROCESS_FACTS");
  char value[17]{};
  std::snprintf(value, sizeof(value), "%08lx%08lx",
                static_cast<unsigned long>(created.dwHighDateTime),
                static_cast<unsigned long>(created.dwLowDateTime));
  return {pid, std::string("win32-filetime:") + value};
}
PyObject* facts_dict(const ProcessFacts& facts) {
  PyObject* out = PyDict_New(); require(out != nullptr, "PYTHON_ALLOCATION");
  dict_set(out, "pid", PyLong_FromUnsignedLong(facts.pid));
  dict_set(out, "creation_id", PyUnicode_FromString(facts.creation.c_str()));
  return out;
}
PyObject* verify_b_peer(PyObject*, PyObject* args) {
  unsigned long long pipe_value = 0, b_value = 0;
  if (!PyArg_ParseTuple(args, "KK:verify_b_peer", &pipe_value, &b_value)) return nullptr;
  try {
    require(evidence.role == "A" && pipe_value && b_value &&
            b_value == reinterpret_cast<uintptr_t>(evidence.inherited_b),
            "PEER_ROLE_OR_B_HANDLE");
    HANDLE pipe = reinterpret_cast<HANDLE>(static_cast<uintptr_t>(pipe_value));
    HANDLE b = evidence.inherited_b;
    ULONG server = 0;
    require(GetFileType(pipe) == FILE_TYPE_PIPE &&
            GetNamedPipeServerProcessId(pipe, &server), "PIPE_SERVER_ID");
    auto before = process_facts(b);
    require(before.pid == server && server != GetCurrentProcessId(), "PIPE_B_MISMATCH");
    std::wstring path(32768, L'\0'); DWORD size = DWORD(path.size());
    require(QueryFullProcessImageNameW(b, 0, path.data(), &size), "B_IMAGE_PATH");
    path.resize(size);
    auto file = protected_file(path);
    auto digest = hash_file(file);
    require(digest == host_sha256, "B_CODE_IDENTITY");
    verify_publisher(file, path, host_publishers());
    auto after = process_facts(b);
    ULONG second = 0;
    require(before.pid == after.pid && before.creation == after.creation &&
            GetNamedPipeServerProcessId(pipe, &second) && second == before.pid,
            "PEER_CHANGED");
    PyObject* out = PyDict_New(); require(out != nullptr, "PYTHON_ALLOCATION");
    auto server_dict = facts_dict(after);
    dict_set(server_dict, "image_sha256", PyUnicode_FromString(digest.c_str()));
    dict_set(out, "server", server_dict);
    dict_set(out, "self", facts_dict(process_facts(GetCurrentProcess())));
    return out;
  } catch (const Failure& e) { return py_error(e.what()); }
}
struct WorkToken { bool ended = false; };
struct SessionTail {
  bool staged = false;
  HANDLE journal = nullptr, root = nullptr, job = nullptr, root_guard = nullptr;
  uint64_t offset = 0;
  std::array<BYTE, 4096> closed{};
  std::array<BYTE, 8192> prior{};
  std::vector<HANDLE> processes;
  std::vector<HANDLE> originals;
  std::vector<HANDLE> copies;
  std::vector<HANDLE> completion_ports;
  std::array<BYTE, 16> root_uuid{};
  int outcome = 75;
};
SessionTail* const tail = new SessionTail;
uint32_t le32(const BYTE* p) { uint32_t n; std::memcpy(&n, p, sizeof(n)); return n; }
uint64_t le64(const BYTE* p) { uint64_t n; std::memcpy(&n, p, sizeof(n)); return n; }
void read_at(HANDLE file, uint64_t offset, BYTE* bytes, DWORD length) {
  LARGE_INTEGER at{}; at.QuadPart = static_cast<LONGLONG>(offset);
  DWORD n = 0;
  require(SetFilePointerEx(file, at, nullptr, FILE_BEGIN) &&
          ReadFile(file, bytes, length, &n, nullptr) && n == length, "TAIL_JOURNAL_READ");
}
void record_integrity(const BYTE* p) {
  require(std::memcmp(p, "BDESKJ01", 8) == 0 && le32(p + 8) == 1 &&
          le32(p + 12) == 4096 && le64(p + 16) <= INT64_MAX &&
          le64(p + 24) <= INT64_MAX && le32(p + 64) <= 4 && le32(p + 68) <= 2,
          "TAIL_RECORD_SCHEMA");
  Hash hash; hash.add(p, 4064);
  require(hash.finish() == hex(p + 4064, 32), "TAIL_RECORD_CHECKSUM");
  require(std::any_of(p + 32, p + 48, [](BYTE v) {return v != 0;}), "TAIL_ROOT_UUID");
  std::set<DWORD> pids, roles;
  for (unsigned i = 0; i < le32(p + 68); ++i) {
    const BYTE* child = p + 72 + i * 48;
    require((child[0] == 1 || child[0] == 2) && child[1] == 0 && child[2] == 0 &&
            child[3] == 0 && le32(child + 4) && roles.insert(child[0]).second &&
            pids.insert(le32(child + 4)).second, "TAIL_RECORD_CHILD");
  }
  const BYTE* padding = p + 72 + le32(p + 68) * 48;
  require(std::all_of(padding, p + 4064, [](BYTE v) {return v == 0;}), "TAIL_RECORD_PADDING");
  bool has_launch = std::any_of(p + 48, p + 64, [](BYTE v) {return v != 0;});
  if (le64(p + 24) == 0)
    require(le64(p + 16) == 0 && le32(p + 64) == 0 && le32(p + 68) == 0 &&
            !has_launch, "TAIL_RECORD_INITIAL");
  if (le32(p + 64) == 1)
    require(!has_launch && le32(p + 68) == 0, "TAIL_RECORD_EPOCH");
  if (le32(p + 64) == 2 || le32(p + 64) == 3)
    require(has_launch, "TAIL_RECORD_LAUNCH");
  if (le32(p + 64) == 3) require(le32(p + 68) > 0, "TAIL_RECORD_REGISTERED");
}
unsigned latest_record(const std::array<BYTE, 8192>& journal) {
  record_integrity(journal.data()); record_integrity(journal.data() + 4096);
  auto first = le64(journal.data() + 16), second = le64(journal.data() + 4096 + 16);
  require(std::memcmp(journal.data() + 32, journal.data() + 4096 + 32, 16) == 0,
          "TAIL_JOURNAL_ROOT_SPLIT");
  if (first == second) {
    require(first == 0 && journal[64] == 0 &&
            std::memcmp(journal.data(), journal.data() + 4096, 4096) == 0,
            "TAIL_JOURNAL_SEQUENCE_SPLIT");
    return 0;
  }
  require((first > second ? first - second : second - first) == 1,
          "TAIL_JOURNAL_SEQUENCE_GAP");
  return first > second ? 0 : 1;
}
void bind_closed_record(const SessionTail& state) {
  auto selected = latest_record(state.prior);
  auto prior = state.prior.data() + selected * 4096;
  auto predecessor = state.prior.data() + (1 - selected) * 4096;
  auto closed = state.closed.data();
  record_integrity(closed);
  require(le32(prior + 64) == 4 && le64(prior + 24) > 0 &&
          le32(predecessor + 64) >= 1 && le32(predecessor + 64) <= 3 &&
          le64(prior + 16) == le64(predecessor + 16) + 1 &&
          std::memcmp(prior + 24, predecessor + 24, 40) == 0 &&
          std::memcmp(prior + 68, predecessor + 68, 4064 - 68) == 0,
          "TAIL_REVOKED_PRIOR_ASSOCIATION");
  require(le64(prior + 16) < INT64_MAX && le64(closed + 16) == le64(prior + 16) + 1 &&
          le32(closed + 64) == 0 && state.offset == (1 - selected) * 4096,
          "TAIL_CLOSED_SEQUENCE_OR_SLOT");
  // Same epoch/root/launch AND full registered child associations/padding.
  // Only sequence, state and checksum may change. Do not erase child evidence
  // merely because a caller supplied a desired successful outcome.
  require(std::memcmp(prior, closed, 16) == 0 &&
          std::memcmp(prior + 24, closed + 24, 40) == 0 &&
          std::memcmp(prior + 68, closed + 68, 4064 - 68) == 0,
          "TAIL_CLOSED_ASSOCIATION");
  require(std::memcmp(prior + 32, state.root_uuid.data(), 16) == 0,
          "TAIL_NATIVE_ROOT_ASSOCIATION");
  require(state.processes.size() == le32(prior + 68) &&
          (state.outcome != 0 || state.processes.size() == 2), "TAIL_OWNED_CHILD_SET");
  std::set<DWORD> matched;
  for (HANDLE process : state.processes) {
    DWORD pid = GetProcessId(process);
    FILETIME creation{}, exited{}, kernel{}, user{};
    require(pid && GetProcessTimes(process, &creation, &exited, &kernel, &user),
            "TAIL_OWNED_PROCESS_IDENTITY");
    uint64_t stamp = (uint64_t(creation.dwHighDateTime) << 32) | creation.dwLowDateTime;
    bool found = false;
    for (unsigned i = 0; i < le32(prior + 68); ++i) {
      const BYTE* child = prior + 72 + i * 48;
      if (pid == le32(child + 4) && stamp == le64(child + 8)) found = true;
    }
    require(found && matched.insert(pid).second, "TAIL_UNREGISTERED_OR_REUSED_CHILD");
  }
}
void drain_completion_port(HANDLE port) {
  // closed-startup WindowsOwner binds this private job port with key=1. These
  // are kernel Job messages; arbitrary OVERLAPPED application I/O is rejected.
  for (unsigned i = 0; i < 4096; ++i) {
    DWORD message = 0; ULONG_PTR key = 0; OVERLAPPED* value = nullptr;
    BOOL ok = GetQueuedCompletionStatus(port, &message, &key, &value, 0);
    if (!ok) {
      require(GetLastError() == WAIT_TIMEOUT && value == nullptr,
              "TAIL_COMPLETION_PORT_UNKNOWN");
      return; // actual zero-time kernel observation: queue empty
    }
    require(key == 1 && message >= JOB_OBJECT_MSG_END_OF_JOB_TIME &&
            message <= JOB_OBJECT_MSG_JOB_MEMORY_LIMIT,
            "TAIL_COMPLETION_PORT_ASSOCIATION");
    // Job message lpOverlapped carries a numeric PID, never dereference it.
  }
  throw Failure("TAIL_COMPLETION_PORT_DRAIN_LIMIT");
}
void positive_owned_exit(const SessionTail& state) {
  for (HANDLE process : state.processes)
    require(WaitForSingleObject(process, 0) == WAIT_OBJECT_0, "TAIL_CHILD_EXIT_UNKNOWN");
  JOBOBJECT_BASIC_ACCOUNTING_INFORMATION job{};
  require(QueryInformationJobObject(state.job, JobObjectBasicAccountingInformation,
      &job, sizeof(job), nullptr) && job.ActiveProcesses == 0, "TAIL_DESCENDANTS_UNKNOWN");
}
HANDLE copy_handle(HANDLE input) {
  DWORD flags = 0; HANDLE copy = nullptr;
  require(valid(input) && GetHandleInformation(input, &flags) &&
          DuplicateHandle(GetCurrentProcess(), input, GetCurrentProcess(), &copy,
                          0, FALSE, DUPLICATE_SAME_ACCESS), "TAIL_HANDLE_DUPLICATE");
  return copy;
}
std::vector<HANDLE> handle_list(PyObject* list) {
  require(exact_type(list, "PyList_Type") && PyList_Size(list) <= 8192, "TAIL_HANDLE_LIST");
  std::vector<HANDLE> out; std::set<uintptr_t> unique;
  for (Py_ssize_t i = 0; i < PyList_Size(list); ++i) {
    auto item = PyList_GetItem(list, i);
    require(exact_type(item, "PyLong_Type"), "TAIL_HANDLE_TYPE");
    auto n = PyLong_AsUnsignedLongLong(item);
    require(!PyErr_Occurred() && n && n < (std::numeric_limits<uintptr_t>::max)() &&
            unique.insert(static_cast<uintptr_t>(n)).second, "TAIL_HANDLE_DUPLICATE_OR_RANGE");
    out.push_back(reinterpret_cast<HANDLE>(static_cast<uintptr_t>(n)));
  }
  return out;
}
PyObject* stage_session_tail(PyObject*, PyObject* args, PyObject* kwargs) {
  unsigned long long journal_value, offset, root_value, job_value;
  PyObject *closed, *owned, *original; int outcome;
  static const char* names[] = {"journal_handle", "offset", "closed_record", "root_lock_handle",
      "owned_process_handles", "job_handle", "original_handles", "outcome_exit_code", nullptr};
  if (!PyArg_ParseTupleAndKeywords(args, kwargs, "KKOKOKOi:stage_session_tail",
      const_cast<char**>(names), &journal_value, &offset, &closed, &root_value,
      &owned, &job_value, &original, &outcome)) return nullptr;
  try {
    require(evidence.role == "B" && evidence.consumed && !tail->staged &&
            exact_type(closed, "PyBytes_Type") && PyBytes_Size(closed) == 4096 &&
            (offset == 0 || offset == 4096) && (outcome == 0 || outcome == 75),
            "TAIL_STAGE_SCHEMA");
    auto originals = handle_list(original); auto processes = handle_list(owned);
    require(processes.size() <= 2, "TAIL_CHILD_LIMIT");
    HANDLE journal = reinterpret_cast<HANDLE>(static_cast<uintptr_t>(journal_value));
    HANDLE root = reinterpret_cast<HANDLE>(static_cast<uintptr_t>(root_value));
    HANDLE job = reinterpret_cast<HANDLE>(static_cast<uintptr_t>(job_value));
    require(GetFileType(journal) == FILE_TYPE_DISK && GetFileType(root) == FILE_TYPE_DISK &&
            !CompareObjectHandles(journal, root), "TAIL_JOURNAL_OR_ROOT_HANDLE");
    auto has = [&](HANDLE h) {return std::find(originals.begin(), originals.end(), h) != originals.end();};
    require(has(journal) && has(root) && has(job), "TAIL_ORIGINAL_OWNERSHIP");
    for (auto process : processes) require(has(process), "TAIL_ORIGINAL_CHILD_OWNERSHIP");
    LARGE_INTEGER size{};
    require(GetFileSizeEx(journal, &size) && size.QuadPart == 8192, "TAIL_JOURNAL_LENGTH");
    auto journal_path = canonical(journal), root_path = canonical(root);
    auto suffix = std::wstring(L"\\control\\epoch.journal");
    require(journal_path.size() > suffix.size() &&
            journal_path.compare(journal_path.size() - suffix.size(), suffix.size(), suffix) == 0 &&
            folded(root_path) == folded(journal_path.substr(0, journal_path.size() - suffix.size()) +
                                       L"\\control\\coordinator.lock"), "TAIL_ROOT_JOURNAL_TARGET");
    PWSTR known = nullptr;
    require(SUCCEEDED(SHGetKnownFolderPath(FOLDERID_LocalAppData,
        KF_FLAG_DONT_VERIFY, nullptr, &known)) && known, "KNOWN_FOLDER");
    std::wstring expected_root(known); CoTaskMemFree(known);
    expected_root += L"\\" + wide(qa_sealed::root_suffix);
    require(!validated_root_path.empty() && !validated_root_uuid.empty() &&
            folded(expected_root) == folded(validated_root_path) &&
            folded(journal_path) == folded(expected_root + L"\\control\\epoch.journal") &&
            folded(root_path) == folded(expected_root + L"\\control\\coordinator.lock"),
            "TAIL_NATIVE_ROOT_TARGET");
    auto actual_uuid = root_uuid(); // only before finalization, from held registration
    require(actual_uuid == validated_root_uuid, "TAIL_ROOT_REGISTRATION_CHANGED");
    std::string uuid_hex;
    for (char c : actual_uuid) if (c != '-') uuid_hex.push_back(c);
    auto digit = [](char c) -> unsigned {return c <= '9' ? c - '0' : c - 'a' + 10;};
    for (size_t i = 0; i != 16; ++i)
      tail->root_uuid[i] = BYTE((digit(uuid_hex[i * 2]) << 4) | digit(uuid_hex[i * 2 + 1]));
    std::lock_guard<std::mutex> lock(keeper->mutex);
    require(keeper->work.empty() && keeper->recovery.empty() && !keeper->recovery_hold,
            "TAIL_WORK_OR_RECOVERY_PENDING");
    keeper->quiescing = true;
    for (HANDLE h : originals) {
      DWORD flags = 0; require(GetHandleInformation(h, &flags), "TAIL_ORIGINAL_INVALID");
      require(std::find(keeper->self.begin(), keeper->self.end(), h) == keeper->self.end(),
              "TAIL_NATIVE_SELF_OWNERSHIP");
      for (const auto& pair : keeper->leases)
        require(h != pair.second.handle &&
                !(pair.second.kind == 1 && CompareObjectHandles(root, pair.second.handle)),
                "TAIL_LEASE_OWNERSHIP");
      bool self_query = false;
      if (GetProcessId(h) == GetCurrentProcessId()) {
        auto query = process_facts(h), actual = process_facts(GetCurrentProcess());
        self_query = query.pid == actual.pid && query.creation == actual.creation;
      }
      bool supported = GetFileType(h) == FILE_TYPE_DISK || h == job || self_query ||
          std::find(processes.begin(), processes.end(), h) != processes.end() ||
          (GetThreadId(h) && WaitForSingleObject(h, 0) == WAIT_OBJECT_0);
      if (!supported) {
        drain_completion_port(h); // invalid type fails rather than a caller bool
        tail->completion_ports.push_back(h);
      }
    }
    tail->originals = originals;
    for (HANDLE h : originals) tail->copies.push_back(copy_handle(h));
    auto copy_of = [&](HANDLE h) {
      auto at = std::find(originals.begin(), originals.end(), h) - originals.begin();
      return tail->copies[size_t(at)];
    };
    tail->journal = copy_of(journal); tail->root = copy_of(root); tail->job = copy_of(job);
    tail->root_guard = copy_handle(root);
    for (HANDLE h : processes) tail->processes.push_back(copy_of(h));
    for (HANDLE& h : tail->completion_ports) h = copy_of(h);
    tail->offset = offset; tail->outcome = outcome;
    std::memcpy(tail->closed.data(), PyBytes_AsString(closed), 4096);
    read_at(tail->journal, 0, tail->prior.data(), 8192);
    bind_closed_record(*tail); positive_owned_exit(*tail);
    tail->staged = true;
    return none();
  } catch (const Failure& error) {
    keeper->recovery_hold = true; return py_error(error.what());
  }
}
bool release_lease(uint64_t token) {
  auto found = keeper->leases.find(token);
  if (found == keeper->leases.end() || found->second.kind == 1 ||
      !keeper->python_finalized || !keeper->work.empty() ||
      !keeper->tail_releasing || keeper->recovery_hold) return false;
  if (!keeper->root_release_phase && CompareObjectHandles(found->second.handle, tail->root_guard))
    return false;
  if (!CloseHandle(found->second.handle)) return false;
  keeper->leases.erase(found); return true;
}
int finish_native_tail() {
  // This function and everything it calls uses native data/handles only. There
  // is no Python callback, import, object access or root reuse after release.
  require(tail->staged && keeper->python_finalized && keeper->work.empty() &&
          !keeper->recovery_hold, "TAIL_FINALIZATION_OR_WORK_UNKNOWN");
  std::array<BYTE, 8192> current{};
  read_at(tail->journal, 0, current.data(), DWORD(current.size()));
  require(current == tail->prior, "TAIL_JOURNAL_CHANGED_DURING_FINALIZATION");
  bind_closed_record(*tail); positive_owned_exit(*tail);
  for (HANDLE port : tail->completion_ports) drain_completion_port(port);
  std::vector<HANDLE> nonroot, roots;
  std::set<uintptr_t> unique;
  auto plan = [&](HANDLE h) {
    if (!valid(h) || !unique.insert(reinterpret_cast<uintptr_t>(h)).second) return;
    DWORD flags = 0; require(GetHandleInformation(h, &flags), "TAIL_HANDLE_LOST");
    if (CompareObjectHandles(h, tail->root_guard)) roots.push_back(h);
    else nonroot.push_back(h);
  };
  for (HANDLE h : tail->originals) plan(h);
  for (HANDLE h : tail->copies) plan(h);
  for (const auto& item : keeper->leases) {
    if (item.second.kind == 1) {
      require(!CompareObjectHandles(item.second.handle, tail->root_guard), "TAIL_SELF_ROOT_LOCK");
    } else plan(item.second.handle);
  }
  for (HANDLE h : keeper->self)
    require(!CompareObjectHandles(h, tail->root_guard), "TAIL_SELF_ROOT_LOCK");
  require(!roots.empty(), "TAIL_ROOT_REFERENCES");
  LARGE_INTEGER position{}; position.QuadPart = static_cast<LONGLONG>(tail->offset);
  DWORD n = 0;
  require(SetFilePointerEx(tail->journal, position, nullptr, FILE_BEGIN) &&
          WriteFile(tail->journal, tail->closed.data(), 4096, &n, nullptr) && n == 4096 &&
          FlushFileBuffers(tail->journal), "TAIL_CLOSED_WRITE_OR_FLUSH_UNKNOWN");
  std::array<BYTE, 4096> readback{};
  read_at(tail->journal, tail->offset, readback.data(), 4096);
  require(readback == tail->closed, "TAIL_CLOSED_READBACK_UNKNOWN");
  const int result = tail->outcome;
  keeper->tail_releasing = true;
  auto close_planned = [&](HANDLE h) {
    for (const auto& lease : keeper->leases) {
      if (lease.second.handle == h) return release_lease(lease.first);
    }
    return CloseHandle(h) != FALSE;
  };
  for (HANDLE h : nonroot) require(close_planned(h), "TAIL_CHILD_SESSION_CLOSE_UNKNOWN");
  keeper->root_release_phase = true;
  for (HANDLE h : roots) require(close_planned(h), "TAIL_ROOT_REFERENCE_CLOSE_UNKNOWN");
  // The dedicated extra root duplicate stays held through every failure above.
  // Closing it is literally the last session operation. No further root/journal
  // observation, Python cleanup, allocation or callback follows success.
  require(CloseHandle(tail->root_guard), "TAIL_ROOT_LAST_CLOSE_UNKNOWN");
  return result;
}
PyObject* begin_work(PyObject*, PyObject* capsule) {
  try {
    checked_keeper(capsule); std::lock_guard<std::mutex> lock(keeper->mutex);
    require(!keeper->quiescing, "NATIVE_WORK_QUIESCING");
    auto token = new WorkToken;
    // No capsule destructor: GC is not completion and cannot decrement count.
    auto out = PyCapsule_New(token, kWorkName, nullptr);
    if (!out) { delete token; return nullptr; }
    keeper->work.insert(token); return out;
  } catch (const Failure& e) { return py_error(e.what()); }
}
PyObject* end_work(PyObject*, PyObject* capsule) {
  try {
    require(PyCapsule_IsValid(capsule, kWorkName), "FOREIGN_NATIVE_WORK");
    void* token = PyCapsule_GetPointer(capsule, kWorkName);
    std::lock_guard<std::mutex> lock(keeper->mutex);
    require(keeper->work.erase(token) == 1, "SPENT_NATIVE_WORK");
    static_cast<WorkToken*>(token)->ended = true;
    // Keep token allocation too: address reuse cannot resurrect a spent token.
    return none();
  } catch (const Failure& e) { return py_error(e.what()); }
}
PyObject* begin_quiescence(PyObject*, PyObject* capsule) {
  try {
    checked_keeper(capsule); std::lock_guard<std::mutex> lock(keeper->mutex);
    keeper->quiescing = true;
    PyObject* out = PyDict_New(); require(out != nullptr, "PYTHON_ALLOCATION");
    dict_set(out, "active_native_work", PyLong_FromSize_t(keeper->work.size()));
    dict_set(out, "self_handles_retained", PyLong_FromSize_t(keeper->self.size()));
    dict_set(out, "recovery_handles_retained", PyLong_FromSize_t(keeper->recovery.size()));
    // This is an observation of native ownership, NOT a promise that arbitrary
    // Python finalizers are quiescent. Such uncertainty requires hold_recovery.
    dict_set(out, "python_finalization", PyUnicode_FromString("NOT_STARTED"));
    return out;
  } catch (const Failure& e) { return py_error(e.what()); }
}
[[noreturn]] void native_hold() {
  keeper->recovery_hold = true;
  HANDLE event = CreateEventW(nullptr, TRUE, FALSE, nullptr);
  if (event) {
    // Intentionally no container allocation/RAII here. Even heap exhaustion
    // must keep this raw OS-owned handle and the existing root/closure alive.
    for (;;) WaitForSingleObject(event, INFINITE);
  }
  // Even allocation failure must not run finalizers or release root protection.
  for (;;) Sleep(INFINITE);
}
PyObject* hold_recovery(PyObject*, PyObject*) {
  Py_BEGIN_ALLOW_THREADS
  native_hold();
  Py_END_ALLOW_THREADS
  return none();
}
// Fresh/locked-current native authority. No function below grants privileges,
// changes ACLs, opens a volume, repairs a partial root, or executes a callback.
// Qualification is an immutable sealed build input, not a caller assertion.
constexpr char kProvisionName[] = "qa.fresh.operation/1";
constexpr char kParentName[] = "qa.fresh.parent-lease/1";
constexpr char kProvisionCommitName[] = "qa.fresh.commit/1";
constexpr char kCurrentCommitName[] = "qa.current.commit/1";
constexpr ACCESS_MASK kFileDurabilityAccess = 0x100083; // read/write data, read attributes, SYNCHRONIZE
constexpr ACCESS_MASK kDirectoryDurabilityAccess = 0x100187; // list/add file/add dir, read/write attrs, SYNCHRONIZE
using NtCreate = NTSTATUS (NTAPI*)(PHANDLE, ACCESS_MASK, POBJECT_ATTRIBUTES,
    PIO_STATUS_BLOCK, PLARGE_INTEGER, ULONG, ULONG, ULONG, ULONG, PVOID, ULONG);
using NtQueryFile = NTSTATUS (NTAPI*)(HANDLE, PIO_STATUS_BLOCK, PVOID, ULONG, FILE_INFORMATION_CLASS);
using NtFlushEx = NTSTATUS (NTAPI*)(HANDLE, ULONG, PVOID, ULONG, PIO_STATUS_BLOCK);
struct NativeFiles {
  NtCreate create;
  NtQueryFile query;
  NtFlushEx flush;
  NativeFiles() {
    auto dll = GetModuleHandleW(L"ntdll.dll");
    require(dll != nullptr, "NTDLL_UNAVAILABLE");
    create = reinterpret_cast<NtCreate>(GetProcAddress(dll, "NtCreateFile"));
    query = reinterpret_cast<NtQueryFile>(GetProcAddress(dll, "NtQueryInformationFile"));
    flush = reinterpret_cast<NtFlushEx>(GetProcAddress(dll, "NtFlushBuffersFileEx"));
    require(create && query, "NATIVE_FILE_API_UNAVAILABLE");
  }
};
struct NativeIdentity {
  uint64_t volume;
  std::array<BYTE, 16> file;
  bool operator==(const NativeIdentity& other) const {return volume == other.volume && file == other.file;}
};
NativeIdentity native_identity(HANDLE handle, bool directory) {
  FILE_ID_INFO id{}; FILE_ATTRIBUTE_TAG_INFO tag{};
  require(valid(handle) && GetFileInformationByHandleEx(handle, FileIdInfo, &id, sizeof(id)) &&
          GetFileInformationByHandleEx(handle, FileAttributeTagInfo, &tag, sizeof(tag)) &&
          !(tag.FileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) &&
          bool(tag.FileAttributes & FILE_ATTRIBUTE_DIRECTORY) == directory, "NATIVE_FILE_IDENTITY");
  NativeIdentity out{id.VolumeSerialNumber, {}};
  std::memcpy(out.file.data(), id.FileId.Identifier, 16); return out;
}
PyObject* identity_dict(const NativeIdentity& id) {
  auto out = PyDict_New(); require(out != nullptr, "PYTHON_ALLOCATION");
  dict_set(out, "volume_serial", PyLong_FromUnsignedLongLong(id.volume));
  dict_set(out, "file_id", PyUnicode_FromString(hex(id.file.data(), 16).c_str())); return out;
}
std::string py_string(PyObject* value) {
  Py_ssize_t size = 0;
  const char* text = value ? PyUnicode_AsUTF8AndSize(value, &size) : nullptr;
  require(text && size >= 0 && size <= 32768 && std::strlen(text) == size_t(size), "NATIVE_STRING");
  return {text, size_t(size)};
}
std::string canonical_relative(const std::string& value) {
  require(!value.empty() && value.size() <= 240 && value.front() != '/' && value.back() != '/', "NATIVE_RELATIVE_PATH");
  size_t at = 0;
  while (at < value.size()) {
    size_t end = value.find('/', at); if (end == std::string::npos) end = value.size();
    auto part = value.substr(at, end - at);
    require(!part.empty() && part != "." && part != ".." && part.back() != '.', "NATIVE_RELATIVE_PATH");
    for (unsigned char c : part) require((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
        (c >= '0' && c <= '9') || c == '_' || c == '-' || c == '.', "NATIVE_RELATIVE_PATH");
    auto stem = part.substr(0, part.find('.'));
    std::transform(stem.begin(), stem.end(), stem.begin(), [](unsigned char c) {return char(std::toupper(c));});
    bool device = stem == "CON" || stem == "PRN" || stem == "AUX" || stem == "NUL" ||
        (stem.size() == 4 && (stem.substr(0, 3) == "COM" || stem.substr(0, 3) == "LPT") && stem[3] >= '0' && stem[3] <= '9');
    require(!device, "NATIVE_RELATIVE_DEVICE"); at = end + 1;
  }
  return value;
}
HANDLE nt_child(NativeFiles& api, HANDLE parent, const std::wstring& leaf,
                bool directory, bool create, ACCESS_MASK access, ULONG sharing,
                NTSTATUS* observed = nullptr) {
  require(!leaf.empty() && leaf.size() <= 240 && leaf.find_first_of(L"\\/:") == std::wstring::npos, "NATIVE_CHILD_NAME");
  UNICODE_STRING name{}; name.Buffer = const_cast<PWSTR>(leaf.data());
  name.Length = USHORT(leaf.size() * sizeof(wchar_t)); name.MaximumLength = name.Length;
  OBJECT_ATTRIBUTES attrs{}; attrs.Length = sizeof(attrs); attrs.RootDirectory = parent;
  attrs.ObjectName = &name; attrs.Attributes = 0x40 | 0x1000; // CASE_INSENSITIVE | DONT_REPARSE
  auto status = new IO_STATUS_BLOCK{}; HANDLE out = nullptr;
  // FILE_CREATE is atomic absence+creation and returns the actual new handle.
  // No mkdir/path-open gap, CREATE_ALWAYS, delete-on-close or delete permission.
  NTSTATUS code = api.create(&out, access, &attrs, status, nullptr,
      directory ? FILE_ATTRIBUTE_DIRECTORY : FILE_ATTRIBUTE_NORMAL,
      sharing, create ? 2 : 1, (directory ? 0x1 : 0x40) | 0x20 | 0x200000,
      nullptr, 0);
  if (observed) *observed = code;
  if (code != 0) {
    if (static_cast<ULONG>(code) == 0x103) {
      std::lock_guard<std::mutex> lock(keeper->mutex);
      keeper->work.insert(status); keeper->recovery_hold = true; // retain pending IOSB/handle
    }
    else delete status;
    return nullptr;
  }
  require(valid(out), "NATIVE_CREATE_HANDLE");
  if (create) require(status->Information == 2, "NATIVE_CREATE_NOT_NEW"); // FILE_CREATED
  delete status;
  return out;
}
struct OperatorFacts {HANDLE token; std::wstring folder; std::string sid; TOKEN_STATISTICS statistics;};
OperatorFacts operator_facts() {
  HANDLE thread_token = nullptr;
  if (OpenThreadToken(GetCurrentThread(), TOKEN_QUERY, TRUE, &thread_token)) {
    CloseHandle(thread_token); throw Failure("IMPERSONATED_OPERATOR_UNSUPPORTED");
  }
  require(GetLastError() == ERROR_NO_TOKEN, "OPERATOR_THREAD_TOKEN_UNKNOWN");
  HANDLE token = nullptr;
  require(OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY, &token), "OPERATOR_TOKEN_QUERY");
  DWORD count = 0;
  GetTokenInformation(token, TokenUser, nullptr, 0, &count);
  require(count && count <= 65536, "OPERATOR_SID_SIZE");
  std::vector<BYTE> user(count);
  require(GetTokenInformation(token, TokenUser, user.data(), count, &count), "OPERATOR_SID_QUERY");
  auto sid = reinterpret_cast<TOKEN_USER*>(user.data())->User.Sid;
  require(IsValidSid(sid), "OPERATOR_SID_INVALID");
  LPSTR string = nullptr; require(ConvertSidToStringSidA(sid, &string), "OPERATOR_SID_STRING");
  std::string encoded(string); LocalFree(string);
  TOKEN_STATISTICS stats{};
  require(GetTokenInformation(token, TokenStatistics, &stats, sizeof(stats), &count), "OPERATOR_TOKEN_STATISTICS");
  PWSTR path = nullptr;
  require(SUCCEEDED(SHGetKnownFolderPath(FOLDERID_LocalAppData, KF_FLAG_DONT_VERIFY, token, &path)) && path,
          "OPERATOR_KNOWN_FOLDER");
  std::wstring folder(path); CoTaskMemFree(path);
  return {token, folder, encoded, stats};
}
bool same_luid(const LUID& a, const LUID& b) {return a.LowPart == b.LowPart && a.HighPart == b.HighPart;}
struct ProtectedFile {
  std::string name;
  HANDLE original = nullptr, handle = nullptr;
  NativeIdentity identity{};
  uint64_t length = 0;
  std::string digest;
};
struct MissingRootCache : Failure {using Failure::Failure;};
bool provision_record_name(const std::string& name, bool registration);
enum class ProvisionPhase {UNSTARTED, CREATING, PREPARED, PUBLISH_VALIDATED, COMMIT_ATTEMPTED, COMMITTED, CLOSED};
struct ProvisionOperation {
  NativeFiles api;
  OperatorFacts operator_state;
  std::wstring root_path, parent_path;
  std::map<std::wstring, HANDLE> directories;
  std::map<HANDLE, NativeIdentity> directory_ids;
  std::vector<HANDLE> handles;
  std::map<std::string, ProtectedFile> reads, records;
  HANDLE parent = nullptr, installation = nullptr, bundle = nullptr, root_lock = nullptr;
  NativeIdentity parent_id{}, installation_id{};
  ProvisionPhase phase = ProvisionPhase::UNSTARTED;
  bool support_checked = false, attempted = false, recovery = false, mutation_started = false;
  std::string root_id;
  PyObject *capsule = nullptr, *parent_capsule = nullptr, *commit_capsule = nullptr;
};
ProvisionOperation* provision_operation = nullptr;
std::set<ProvisionOperation*> provision_registry;
void own_handle(ProvisionOperation& op, HANDLE handle) {
  require(valid(handle), "OPERATION_HANDLE"); op.handles.push_back(handle);
}
HANDLE operation_directory(ProvisionOperation& op, const std::wstring& path, ACCESS_MASK final_access = FILE_LIST_DIRECTORY | FILE_READ_ATTRIBUTES | SYNCHRONIZE) {
  require(path.size() >= 3 && path[1] == L':' && path[2] == L'\\' && path.rfind(L"\\\\", 0) != 0,
          "OPERATION_LOCAL_DIRECTORY");
  require(GetDriveTypeW(path.substr(0, 3).c_str()) == DRIVE_FIXED, "OPERATION_LOCAL_FIXED_DRIVE");
  for (size_t end = 3;;) {
    auto part = path.substr(0, end);
    auto key = folded(part);
    if (!op.directories.count(key)) {
      ACCESS_MASK access = end == path.size() ? final_access : FILE_LIST_DIRECTORY | FILE_READ_ATTRIBUTES | SYNCHRONIZE;
      auto handle = CreateFileW(part.c_str(), access, FILE_SHARE_READ, nullptr, OPEN_EXISTING,
          FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, nullptr);
      require(valid(handle), "OPERATION_ANCESTOR_OPEN_RIGHTS"); own_handle(op, handle);
      auto id = native_identity(handle, true);
      require(folded(canonical(handle)) == key, "OPERATION_ANCESTOR_ALIAS");
      op.directories.emplace(key, handle); op.directory_ids.emplace(handle, id);
    }
    if (end == path.size()) return op.directories.at(key);
    end = path.find(L'\\', end == 3 ? 3 : end + 1);
    if (end == std::wstring::npos) end = path.size();
  }
}
ProvisionOperation& checked_operation(PyObject* capsule) {
  require(PyCapsule_IsValid(capsule, kProvisionName), "FOREIGN_PROVISION_OPERATION");
  auto op = static_cast<ProvisionOperation*>(PyCapsule_GetPointer(capsule, kProvisionName));
  require(provision_registry.count(op) && op->phase != ProvisionPhase::CLOSED, "SPENT_PROVISION_OPERATION");
  return *op;
}
void operation_revalidate(ProvisionOperation& op) {
  require(!op.recovery && op.phase <= ProvisionPhase::PUBLISH_VALIDATED, "PROVISION_SEMANTIC_VALIDATION_CLOSED");
  auto current = operator_facts(); Handle token(current.token);
  auto& old = op.operator_state;
  require(current.sid == old.sid && current.folder == old.folder &&
          same_luid(current.statistics.TokenId, old.statistics.TokenId) &&
          same_luid(current.statistics.AuthenticationId, old.statistics.AuthenticationId) &&
          same_luid(current.statistics.ModifiedId, old.statistics.ModifiedId), "PROVISION_OPERATOR_CHANGED");
  for (const auto& directory : op.directories) {
    auto handle = directory.second;
    require(native_identity(handle, true) == op.directory_ids.at(handle) &&
            folded(canonical(handle)) == directory.first, "PROVISION_PARENT_IDENTITY_CHANGED");
  }
}
void require_original(const ProtectedFile& file) {
  DWORD flags = 0;
  require(GetHandleInformation(file.original, &flags) && CompareObjectHandles(file.original, file.handle) &&
          native_identity(file.handle, false) == file.identity, "COMMIT_PROTECTED_FILE_LOST");
  uint64_t length = 0;
  require(hash_file(file.handle, &length) == file.digest && length == file.length, "COMMIT_FILE_BYTES_CHANGED");
}
ProtectedFile observe_file(std::string name, HANDLE original, HANDLE retained) {
  uint64_t length = 0; auto digest = hash_file(retained, &length);
  return {std::move(name), original, retained, native_identity(retained, false), length, digest};
}
ProtectedFile& operation_read(ProvisionOperation& op, const std::string& area, const std::string& input) {
  canonical_relative(input);
  require(area == "bundle" || area == "installation", "PROVISION_READ_AREA");
  auto key = area + "/" + input;
  auto found = op.reads.find(key);
  if (found != op.reads.end()) {require_original(found->second); return found->second;}
  for (const auto& row : op.reads) require(folded(wide(row.first)) != folded(wide(key)), "PROVISION_READ_ALIAS");
  auto base = area == "bundle" ? installed_dir + L"\\" + wide(qa_sealed::seed_bundle_relative) : installed_dir;
  std::wstring converted = wide(input); std::replace(converted.begin(), converted.end(), L'/', L'\\');
  std::replace(base.begin(), base.end(), L'/', L'\\');
  auto absolute = base + L"\\" + converted;
  auto slash = absolute.find_last_of(L'\\');
  HANDLE parent = operation_directory(op, absolute.substr(0, slash));
  NTSTATUS status = 0;
  auto handle = nt_child(op.api, parent, absolute.substr(slash + 1), false, false,
      FILE_READ_DATA | FILE_READ_ATTRIBUTES | SYNCHRONIZE, FILE_SHARE_READ, &status);
  bool root_cache = area == "bundle" && input.rfind("metadata/", 0) == 0 && input.size() > 10 &&
      input.compare(input.size() - 10, 10, ".root.json") == 0 && provision_record_name("trust/" + input, false);
  if (!handle && root_cache && (static_cast<ULONG>(status) == 0xc0000034UL ||
                                static_cast<ULONG>(status) == 0xc000003aUL))
    throw MissingRootCache("OPTIONAL_ROOT_CACHE_ABSENT");
  require(valid(handle), "PROVISION_READ_OPEN"); own_handle(op, handle);
  require(folded(canonical(handle)) == folded(absolute), "PROVISION_READ_CANONICAL");
  auto row = observe_file(key, handle, handle);
  require(row.length <= 256 * 1024 * 1024ULL, "PROVISION_READ_SIZE");
  return op.reads.emplace(key, std::move(row)).first->second;
}
PyObject* provision_snapshot(ProvisionOperation& op) {
  operation_revalidate(op);
  auto bytes = resource(102, qa_sealed::policy_sha256);
  PyObject* out = PyDict_New(); require(out != nullptr, "PYTHON_ALLOCATION");
  dict_set(out, "policy_bytes", PyBytes_FromStringAndSize(reinterpret_cast<const char*>(bytes.data), Py_ssize_t(bytes.size)));
  dict_set(out, "installation_dir", PyUnicode_FromWideChar(installed_dir.data(), installed_dir.size()));
  dict_set(out, "installation_identity", identity_dict(op.installation_id));
  dict_set(out, "root_path", PyUnicode_FromWideChar(op.root_path.data(), op.root_path.size()));
  dict_set(out, "parent_identity", identity_dict(op.parent_id));
  dict_set(out, "bootstrap_version", PyLong_FromUnsignedLong(qa_sealed::bootstrap_version));
  dict_set(out, "bootstrap_relative_path", PyUnicode_FromString(qa_sealed::host_filename));
  dict_set(out, "seed_target", PyUnicode_FromString(qa_sealed::seed_target));
  dict_set(out, "bundle_relative_path", PyUnicode_FromString(qa_sealed::seed_bundle_relative));
  dict_set(out, "operator_sid", PyUnicode_FromString(op.operator_state.sid.c_str()));
  auto platform = PyDict_New(); require(platform != nullptr, "PYTHON_ALLOCATION");
  dict_set(platform, "os", PyUnicode_FromString("windows"));
  dict_set(platform, "version", PyUnicode_FromString("11"));
  dict_set(platform, "architecture", PyUnicode_FromString("x64"));
  dict_set(platform, "filesystem", PyUnicode_FromString("NTFS"));
  dict_set(out, "platform", platform);
  dict_set(out, "operation", Py_NewRef(op.capsule));
  dict_set(out, "parent_lease", Py_NewRef(op.parent_capsule)); return out;
}
DWORD native_os_build() {
  auto api = reinterpret_cast<NTSTATUS (NTAPI*)(OSVERSIONINFOW*)>(GetProcAddress(GetModuleHandleW(L"ntdll.dll"), "RtlGetVersion"));
  OSVERSIONINFOW version{}; version.dwOSVersionInfoSize = sizeof(version);
  require(api && api(&version) == 0 && version.dwMajorVersion == 10 && version.dwMinorVersion == 0 &&
          version.dwBuildNumber >= 22000, "WINDOWS11_NATIVE_SUPPORT_REQUIRED"); return version.dwBuildNumber;
}
DWORD ntfs_flags(HANDLE handle) {
  wchar_t fs[64]{}; DWORD flags = 0;
  require(GetVolumeInformationByHandleW(handle, nullptr, 0, nullptr, nullptr, &flags, fs, 64) &&
          std::wstring(fs) == L"NTFS" && (flags & FILE_PERSISTENT_ACLS), "LOCAL_NTFS_SUPPORT_REQUIRED");
  return flags;
}
PyObject* make_provision_snapshot(PyObject* candidate) {
  try {
    require(evidence.role == "PROVISION" && evidence.consumed && issued_dict &&
        (candidate == issued_dict || (PyCapsule_IsValid(candidate, kEvidenceName) &&
         PyCapsule_GetPointer(candidate, kEvidenceName) == &evidence)), "FOREIGN_PROVISION_EVIDENCE");
    require(qa_sealed::provisioning_authorized && qa_sealed::seed_target[0] && qa_sealed::seed_bundle_relative[0],
            "SEALED_PROVISION_SELECTOR_UNCONFIGURED");
    if (!provision_operation) {
      auto op = new ProvisionOperation; provision_operation = op; provision_registry.insert(op);
      op->operator_state = operator_facts(); own_handle(*op, op->operator_state.token);
      op->root_path = op->operator_state.folder + L"\\" + wide(qa_sealed::root_suffix);
      op->parent_path = op->root_path.substr(0, op->root_path.find_last_of(L'\\'));
      auto root_key = folded(op->root_path) + L"\\", install_key = folded(installed_dir) + L"\\";
      require(root_key.rfind(install_key, 0) != 0 && install_key.rfind(root_key, 0) != 0, "PROVISION_INSTALLATION_OVERLAP");
      // Existing immediate parent only in this recipe. Missing suffix parents
      // HOLD; no implicit parent mkdir or unsupported partial-parent recovery.
      op->parent = operation_directory(*op, op->parent_path, kDirectoryDurabilityAccess);
      op->parent_id = native_identity(op->parent, true);
      op->installation = operation_directory(*op, installed_dir);
      op->installation_id = native_identity(op->installation, true);
      native_os_build(); ntfs_flags(op->parent);
      op->capsule = PyCapsule_New(op, kProvisionName, nullptr);
      op->parent_capsule = PyCapsule_New(op, kParentName, nullptr);
      require(op->capsule && op->parent_capsule, "PROVISION_CAPSULE_ALLOCATION");
    }
    require(provision_operation->capsule && provision_operation->parent_capsule, "INCOMPLETE_PROVISION_EVIDENCE");
    return provision_snapshot(*provision_operation);
  } catch (const Failure& error) {return py_error(error.what());}
}
PyObject* revalidate_provision_evidence(PyObject*, PyObject* capsule) {
  try {return provision_snapshot(checked_operation(capsule));}
  catch (const Failure& error) {return py_error(error.what());}
}
PyObject* provision_read_file(PyObject*, PyObject* args) {
  PyObject* capsule; const char *area, *relative; unsigned long long limit;
  if (!PyArg_ParseTuple(args, "OssK:provision_read_file", &capsule, &area, &relative, &limit)) return nullptr;
  try {
    auto& op = checked_operation(capsule); operation_revalidate(op);
    require(limit > 0 && limit <= 1024 * 1024, "PROVISION_READ_LIMIT");
    auto& file = operation_read(op, area, relative);
    require(file.length <= limit, "PROVISION_READ_BOUND");
    std::vector<BYTE> bytes(size_t(file.length));
    read_at(file.handle, 0, bytes.data(), DWORD(bytes.size()));
    return PyBytes_FromStringAndSize(reinterpret_cast<const char*>(bytes.data()), Py_ssize_t(bytes.size()));
  } catch (const MissingRootCache& error) {
    auto exception = reinterpret_cast<PyObject**>(GetProcAddress(verified_python, "PyExc_FileNotFoundError"));
    if (!exception) return py_error("PYTHON_EXCEPTION_SYMBOL");
    PyErr_SetString(*exception, error.what()); return nullptr;
  } catch (const Failure& error) {return py_error(error.what());}
}
PyObject* provision_artifact_handle(PyObject*, PyObject* args) {
  PyObject* capsule; const char* relative;
  if (!PyArg_ParseTuple(args, "Os:provision_artifact_handle", &capsule, &relative)) return nullptr;
  try {
    auto& op = checked_operation(capsule); operation_revalidate(op);
    auto& file = operation_read(op, "installation", relative);
    return PyLong_FromUnsignedLongLong(reinterpret_cast<uintptr_t>(file.handle));
  } catch (const Failure& error) {return py_error(error.what());}
}

void file_access(NativeFiles& api, HANDLE handle, ACCESS_MASK wanted) {
  IO_STATUS_BLOCK status{}; struct Access {ACCESS_MASK mask;} access{};
  require(api.query(handle, &status, &access, sizeof(access), static_cast<FILE_INFORMATION_CLASS>(8)) == 0 &&
          (access.mask & wanted) == wanted, "NAMESPACE_EXISTING_HANDLE_RIGHTS_UNSUPPORTED");
  struct Mode {ULONG flags;} mode{};
  require(api.query(handle, &status, &mode, sizeof(mode), static_cast<FILE_INFORMATION_CLASS>(16)) == 0 &&
          (mode.flags & 0x30), "NAMESPACE_SYNCHRONOUS_HANDLE_REQUIRED");
}
void namespace_support(NativeFiles& api, HANDLE parent) {
  require(qa_sealed::namespace_qualified && qa_sealed::namespace_recipe_sha256[0],
          "NAMESPACE_QUALIFICATION_UNAVAILABLE");
  require(api.flush && native_os_build() == qa_sealed::namespace_os_build,
          "NAMESPACE_OS_OR_API_NOT_QUALIFIED");
  resource(104, qa_sealed::namespace_recipe_sha256);
  require(ntfs_flags(parent) == qa_sealed::namespace_filesystem_flags &&
          native_identity(parent, true).volume == qa_sealed::namespace_volume_serial,
          "NAMESPACE_FILESYSTEM_NOT_QUALIFIED");
  std::wstring path(32768, L'\0');
  DWORD size = GetModuleFileNameW(GetModuleHandleW(L"ntdll.dll"), path.data(), DWORD(path.size()));
  require(size && size < path.size(), "NAMESPACE_NTDLL_IDENTITY"); path.resize(size);
  Handle ntdll(CreateFileW(path.c_str(), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_DELETE,
      nullptr, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT, nullptr));
  require(valid(ntdll.h) && hash_file(ntdll.h) == qa_sealed::namespace_ntdll_sha256,
          "NAMESPACE_OS_IMPLEMENTATION_NOT_QUALIFIED");
  file_access(api, parent, kDirectoryDurabilityAccess);
}
void qualified_flush(NativeFiles& api, HANDLE file, bool directory = false) {
  if (!directory) require(FlushFileBuffers(file), "NAMESPACE_FILE_FLUSH_UNKNOWN");
  // Heap-owned IOSB survives an unexpected PENDING return. There is no cancel
  // or timeout-as-success path and no stack IOSB that could outlive the call.
  auto status = new IO_STATUS_BLOCK{};
  NTSTATUS code = api.flush(file, 0, nullptr, 0, status);
  if (static_cast<ULONG>(code) == 0x103) {
    std::lock_guard<std::mutex> lock(keeper->mutex);
    keeper->work.insert(status); keeper->recovery_hold = true;
  }
  require(code == 0 && status->Status == 0, "NAMESPACE_NATIVE_FLUSH_UNKNOWN");
  delete status;
}
void full_set_barrier(NativeFiles& api, const std::vector<ProtectedFile>& files,
                      std::vector<HANDLE> directories, HANDLE parent) {
  namespace_support(api, parent);
  require(!files.empty() && files.size() <= 4096 && !directories.empty(), "NAMESPACE_SET_BOUND");
  std::map<HANDLE, NativeIdentity> ids;
  for (const auto& file : files) {require_original(file); file_access(api, file.handle, kFileDurabilityAccess);}
  std::set<uintptr_t> seen;
  directories.erase(std::remove_if(directories.begin(), directories.end(), [&](HANDLE h) {
    return !seen.insert(reinterpret_cast<uintptr_t>(h)).second;
  }), directories.end());
  for (HANDLE h : directories) {
    ids.emplace(h, native_identity(h, true)); file_access(api, h, kDirectoryDurabilityAccess);
    require(ntfs_flags(h) == qa_sealed::namespace_filesystem_flags &&
            ids.at(h).volume == qa_sealed::namespace_volume_serial, "NAMESPACE_DIRECTORY_FS_BINDING");
  }
  for (const auto& file : files) {
    require(file.identity.volume == qa_sealed::namespace_volume_serial, "NAMESPACE_FILE_VOLUME_BINDING");
    qualified_flush(api, file.handle);
  }
  // This concrete candidate is eligible only with the pinned qualification of
  // these directory operations/namespace ordering on this exact OS+NTFS+volume.
  // The calls alone, cached reads or a durable=true field confer no guarantee.
  std::sort(directories.begin(), directories.end(), [](HANDLE a, HANDLE b) {
    return canonical(a).size() > canonical(b).size();
  });
  for (HANDLE h : directories) qualified_flush(api, h, true);
  for (const auto& file : files) require_original(file);
  for (HANDLE h : directories) require(native_identity(h, true) == ids.at(h), "NAMESPACE_DIRECTORY_IDENTITY_CHANGED");
}
bool provision_record_name(const std::string& name, bool registration = false) {
  canonical_relative(name);
  if (name == "control/root-registration.json") return registration;
  const std::set<std::string> fixed{"control/active-current.json", "control/installed-current.json",
    "control/epoch.journal", "trust/high-water.json", "trust/provision-seed.json",
    "trust/metadata/timestamp.json", "trust/metadata/snapshot.json", "trust/metadata/targets.json"};
  if (fixed.count(name)) return true;
  const std::string prefix = "trust/metadata/", suffix = ".root.json";
  if (name.rfind(prefix, 0) != 0 || name.size() <= prefix.size() + suffix.size() ||
      name.compare(name.size() - suffix.size(), suffix.size(), suffix) != 0) return false;
  auto number = name.substr(prefix.size(), name.size() - prefix.size() - suffix.size());
  if (number.empty() || number.size() > 19 || number[0] == '0') return false;
  uint64_t version = 0;
  for (char c : number) {
    if (c < '0' || c > '9' || version > (INT64_MAX - (c - '0')) / 10) return false;
    version = version * 10 + c - '0';
  }
  return version != 0;
}
void require_complete_records(const std::map<std::string, ProtectedFile>& records, bool registration) {
  std::set<std::string> required{"control/active-current.json", "control/installed-current.json",
    "control/epoch.journal", "trust/high-water.json", "trust/provision-seed.json",
    "trust/metadata/timestamp.json", "trust/metadata/snapshot.json", "trust/metadata/targets.json"};
  if (registration) required.insert("control/root-registration.json");
  bool root = false;
  for (const auto& item : records) {
    require(provision_record_name(item.first, registration), "PROVISION_RECORD_SET");
    root |= item.first.size() > 10 && item.first.compare(item.first.size() - 10, 10, ".root.json") == 0;
    required.erase(item.first);
  }
  require(required.empty() && root && records.size() <= 138, "PROVISION_RECORD_SET_INCOMPLETE");
}
std::vector<ProtectedFile> provision_record_rows(ProvisionOperation& op) {
  std::vector<ProtectedFile> rows;
  for (const auto& pair : op.records) rows.push_back(pair.second);
  rows.push_back(observe_file("control/coordinator.lock", op.root_lock, op.root_lock));
  require(rows.back().length == 0, "PROVISION_LOCK_FILE_NOT_EMPTY");
  return rows;
}
std::vector<HANDLE> provision_mutated_directories(ProvisionOperation& op) {
  std::vector<HANDLE> result{op.parent};
  auto prefix = folded(op.root_path) + L"\\";
  for (const auto& pair : op.directories)
    if (pair.first == folded(op.root_path) || pair.first.rfind(prefix, 0) == 0) result.push_back(pair.second);
  return result;
}
PyObject* provision_error(ProvisionOperation* op, const char* reason) {
  if (op && op->mutation_started) {op->recovery = true; keeper->recovery_hold = true;}
  return py_error(reason);
}
PyObject* provision_require_supported(PyObject*, PyObject* capsule) {
  ProvisionOperation* op = nullptr;
  try {
    op = &checked_operation(capsule); operation_revalidate(*op);
    require(op->phase == ProvisionPhase::UNSTARTED && !op->attempted && !op->support_checked, "PROVISION_SUPPORT_ORDER");
    namespace_support(op->api, op->parent);
    op->support_checked = true; return none();
  } catch (const Failure& error) {return provision_error(op, error.what());}
}
HANDLE create_operation_child(ProvisionOperation& op, HANDLE parent, const std::wstring& leaf, bool directory, ULONG sharing = FILE_SHARE_READ) {
  auto handle = nt_child(op.api, parent, leaf, directory, true,
      directory ? kDirectoryDurabilityAccess : kFileDurabilityAccess, sharing);
  require(valid(handle), "PROVISION_EXCLUSIVE_CREATE_FAILED"); own_handle(op, handle);
  if (directory) {
    auto path = folded(canonical(handle)); auto id = native_identity(handle, true);
    require(!op.directories.count(path), "PROVISION_CREATED_DIRECTORY_ALIAS");
    op.directories.emplace(path, handle); op.directory_ids.emplace(handle, id);
  } else native_identity(handle, false);
  return handle;
}
PyObject* provision_identities(ProvisionOperation& op) {
  auto identities = PyDict_New(); require(identities != nullptr, "PYTHON_ALLOCATION");
  for (const char* name : {"root", "control", "trust"}) {
    auto path = op.root_path + (std::string(name) == "root" ? L"" : L"\\" + wide(name));
    dict_set(identities, name, identity_dict(native_identity(op.directories.at(folded(path)), true)));
  }
  dict_set(identities, "installation", identity_dict(op.installation_id)); return identities;
}
PyObject* provision_create_absent(PyObject*, PyObject* capsule) {
  ProvisionOperation* op = nullptr;
  try {
    op = &checked_operation(capsule); operation_revalidate(*op);
    require(op->phase == ProvisionPhase::UNSTARTED && op->support_checked && !op->attempted, "PROVISION_CREATE_ORDER");
    namespace_support(op->api, op->parent); op->attempted = true;
    auto leaf = op->root_path.substr(op->root_path.find_last_of(L'\\') + 1);
    NTSTATUS status = 0;
    // Mark an attempted mutation before crossing the kernel boundary. Only the
    // documented name collision can establish that no object was created here.
    op->mutation_started = true; op->phase = ProvisionPhase::CREATING;
    auto root = nt_child(op->api, op->parent, leaf, true, true, kDirectoryDurabilityAccess,
                         FILE_SHARE_READ, &status);
    if (!root && static_cast<ULONG>(status) == 0xc0000035UL) {
      op->mutation_started = false; op->phase = ProvisionPhase::UNSTARTED;
      throw Failure("PROVISION_ABSENT_ONLY_COLLISION");
    }
    require(valid(root), "PROVISION_ATOMIC_DIRECTORY_CREATE_UNKNOWN"); own_handle(*op, root);
    auto id = native_identity(root, true);
    require(folded(canonical(root)) == folded(op->root_path) && id.volume == op->parent_id.volume,
            "PROVISION_NEW_ROOT_BINDING");
    op->directories.emplace(folded(op->root_path), root); op->directory_ids.emplace(root, id);
    std::array<BYTE, 16> uuid{};
    require(BCryptGenRandom(nullptr, uuid.data(), DWORD(uuid.size()), BCRYPT_USE_SYSTEM_PREFERRED_RNG) == 0,
            "PROVISION_ROOT_UUID_RANDOM");
    uuid[6] = (uuid[6] & 15) | 64; uuid[8] = (uuid[8] & 63) | 128;
    auto raw = hex(uuid.data(), uuid.size());
    op->root_id = raw.substr(0, 8) + "-" + raw.substr(8, 4) + "-" + raw.substr(12, 4) + "-" + raw.substr(16, 4) + "-" + raw.substr(20);
    auto control = create_operation_child(*op, root, L"control", true);
    auto trust = create_operation_child(*op, root, L"trust", true);
    create_operation_child(*op, trust, L"metadata", true);
    op->root_lock = create_operation_child(*op, control, L"coordinator.lock", false, 0);
    auto result = PyDict_New(); require(result != nullptr, "PYTHON_ALLOCATION");
    dict_set(result, "root_id", PyUnicode_FromString(op->root_id.c_str()));
    dict_set(result, "identities", provision_identities(*op)); return result;
  } catch (const Failure& error) {return provision_error(op, error.what());}
}
ProtectedFile write_operation_record(ProvisionOperation& op, const std::string& relative, PyObject* data) {
  require(exact_type(data, "PyBytes_Type"), "PROVISION_BYTES_REQUIRED");
  auto size = PyBytes_Size(data);
  require(size > 0 && size <= 1024 * 1024 && (relative != "trust/provision-seed.json" || size <= 65536), "PROVISION_RECORD_BOUND");
  if (relative == "trust/provision-seed.json" || relative.rfind("trust/metadata/", 0) == 0) {
    auto source_name = relative == "trust/provision-seed.json" ?
        std::string("bundle/targets/") + qa_sealed::seed_target : "bundle/" + relative.substr(6);
    auto source = op.reads.find(source_name);
    require(source != op.reads.end(), "PROVISION_ORIGINAL_BUNDLE_NOT_RETAINED");
    require_original(source->second);
    Hash hash; hash.add(reinterpret_cast<const BYTE*>(PyBytes_AsString(data)), size_t(size));
    require(source->second.length == uint64_t(size) && source->second.digest == hash.finish(), "PROVISION_ORIGINAL_BUNDLE_MISMATCH");
  }
  auto slash = relative.find_last_of('/');
  auto directory = op.root_path + L"\\" + wide(relative.substr(0, slash));
  std::replace(directory.begin(), directory.end(), L'/', L'\\');
  auto found = op.directories.find(folded(directory));
  require(found != op.directories.end(), "PROVISION_RECORD_PARENT_NOT_OWNED");
  auto handle = create_operation_child(op, found->second, wide(relative.substr(slash + 1)), false);
  const char* bytes = PyBytes_AsString(data); DWORD written = 0;
  require(WriteFile(handle, bytes, DWORD(size), &written, nullptr) && written == size && FlushFileBuffers(handle),
          "PROVISION_RECORD_WRITE_FLUSH_UNKNOWN");
  auto observed = observe_file(relative, handle, handle);
  Hash expected; expected.add(reinterpret_cast<const BYTE*>(bytes), size_t(size));
  require(observed.digest == expected.finish() && observed.length == uint64_t(size), "PROVISION_RECORD_READBACK_UNKNOWN");
  if (relative == "control/epoch.journal") {
    require(size == 8192 && std::memcmp(bytes, bytes + 4096, 4096) == 0, "PROVISION_INITIAL_JOURNAL");
    record_integrity(reinterpret_cast<const BYTE*>(bytes));
    const BYTE* record = reinterpret_cast<const BYTE*>(bytes);
    require(le64(record + 16) == 0 && le64(record + 24) == 0 && le32(record + 64) == 0 && le32(record + 68) == 0,
            "PROVISION_INITIAL_EPOCH");
    auto encoded = hex(record + 32, 16); std::string expected_uuid;
    for (char c : op.root_id) if (c != '-') expected_uuid.push_back(c);
    require(encoded == expected_uuid, "PROVISION_INITIAL_ROOT_BINDING");
  }
  return observed;
}
PyObject* provision_write_record(PyObject*, PyObject* args) {
  PyObject *capsule, *data; const char* name; ProvisionOperation* op = nullptr;
  if (!PyArg_ParseTuple(args, "OsO:provision_write_record", &capsule, &name, &data)) return nullptr;
  try {
    op = &checked_operation(capsule); operation_revalidate(*op);
    auto relative = std::string(name);
    require(op->phase == ProvisionPhase::CREATING && provision_record_name(relative) &&
            !op->records.count(relative) && op->records.size() < 137, "PROVISION_RECORD_ORDER");
    for (const auto& row : op->records) require(folded(wide(row.first)) != folded(wide(relative)), "PROVISION_RECORD_ALIAS");
    op->records.emplace(relative, write_operation_record(*op, relative, data)); return none();
  } catch (const Failure& error) {return provision_error(op, error.what());}
}
PyObject* provision_prepare_records(PyObject*, PyObject* capsule) {
  ProvisionOperation* op = nullptr;
  try {
    op = &checked_operation(capsule); operation_revalidate(*op);
    require(op->phase == ProvisionPhase::CREATING, "PROVISION_PREPARE_ORDER");
    require_complete_records(op->records, false);
    full_set_barrier(op->api, provision_record_rows(*op), provision_mutated_directories(*op), op->parent);
    op->phase = ProvisionPhase::PREPARED; return none();
  } catch (const Failure& error) {return provision_error(op, error.what());}
}
PyObject* provision_revalidate_before_publish(PyObject*, PyObject* capsule) {
  ProvisionOperation* op = nullptr;
  try {
    op = &checked_operation(capsule);
    require(op->phase == ProvisionPhase::PREPARED, "PROVISION_LAST_VALIDATION_ORDER");
    operation_revalidate(*op); namespace_support(op->api, op->parent);
    for (const auto& file : op->records) require_original(file.second);
    for (const auto& file : op->reads) require_original(file.second);
    op->phase = ProvisionPhase::PUBLISH_VALIDATED; return none();
  } catch (const Failure& error) {return provision_error(op, error.what());}
}
PyObject* strict_pairs(PyObject*, PyObject* pairs) {
  auto out = PyDict_New(); if (!out) return nullptr;
  for (Py_ssize_t i = 0; i < PyList_Size(pairs); ++i) {
    auto pair = PyList_GetItem(pairs, i); auto key = PyTuple_GetItem(pair, 0);
    if (PyDict_Contains(out, key) != 0 || PyDict_SetItem(out, key, PyTuple_GetItem(pair, 1)) != 0) {
      Py_DECREF(out); return py_error("DUPLICATE_COMMIT_JSON_KEY");
    }
  }
  return out;
}
PyObject* strict_commit_json(PyObject* bytes) {
  const char* raw = PyBytes_AsString(bytes);
  require(raw && !(PyBytes_Size(bytes) >= 3 && std::memcmp(raw, "\xef\xbb\xbf", 3) == 0), "COMMIT_JSON_BOM");
  static PyMethodDef hook = {"_commit_pairs", strict_pairs, METH_O, nullptr};
  auto json = PyImport_ImportModule("json"); require(json, "COMMIT_JSON_IMPORT");
  auto loads = PyObject_GetAttrString(json, "loads"); Py_DECREF(json);
  auto args = PyTuple_Pack(1, bytes); auto kwargs = PyDict_New();
  require(loads && args && kwargs, "PYTHON_ALLOCATION");
  dict_set(kwargs, "object_pairs_hook", PyCFunction_NewEx(&hook, nullptr, nullptr));
  auto object = PyObject_Call(loads, args, kwargs);
  Py_DECREF(loads); Py_DECREF(args); Py_DECREF(kwargs);
  require(exact_type(object, "PyDict_Type"), "COMMIT_JSON_SCHEMA"); return object;
}
void registration_matches(PyObject* data, const std::string& root_id, const std::map<std::string, NativeIdentity>& ids) {
  require(exact_type(data, "PyBytes_Type") && PyBytes_Size(data) > 0 && PyBytes_Size(data) <= 16384,
          "REGISTRATION_BYTES_BOUND");
  auto value = strict_commit_json(data);
  auto v = PyDict_GetItemString(value, "v");
  auto identities = PyDict_GetItemString(value, "identities");
  require(PyDict_Size(value) == 3 && exact_type(v, "PyLong_Type") && PyLong_AsLong(v) == 1 &&
          py_string(PyDict_GetItemString(value, "root_id")) == root_id &&
          exact_type(identities, "PyDict_Type") && PyDict_Size(identities) == 4, "REGISTRATION_SCHEMA_BINDING");
  for (const auto& id : ids) {
    auto object = PyDict_GetItemString(identities, id.first.c_str());
    require(exact_type(object, "PyDict_Type") && PyDict_Size(object) == 2, "REGISTRATION_IDENTITY_SCHEMA");
    auto volume = PyDict_GetItemString(object, "volume_serial");
    require(exact_type(volume, "PyLong_Type") && PyLong_AsUnsignedLongLong(volume) == id.second.volume && !PyErr_Occurred() &&
            py_string(PyDict_GetItemString(object, "file_id")) == hex(id.second.file.data(), 16), "REGISTRATION_IDENTITY_MISMATCH");
  }
  Py_DECREF(value);
}
PyObject* provision_commit(PyObject*, PyObject* args) {
  PyObject *capsule, *data; ProvisionOperation* op = nullptr;
  if (!PyArg_ParseTuple(args, "OO:provision_commit", &capsule, &data)) return nullptr;
  try {
    op = &checked_operation(capsule);
    require(op->phase == ProvisionPhase::PUBLISH_VALIDATED && !op->recovery, "PROVISION_COMMIT_ORDER");
    std::map<std::string, NativeIdentity> ids{{"installation", op->installation_id}};
    for (const char* name : {"root", "control", "trust"}) {
      auto path = op->root_path + (std::string(name) == "root" ? L"" : L"\\" + wide(name));
      ids.emplace(name, native_identity(op->directories.at(folded(path)), true));
    }
    registration_matches(data, op->root_id, ids);
    operation_revalidate(*op); // final operator/lease semantics, BEFORE publication
    op->phase = ProvisionPhase::COMMIT_ATTEMPTED;
    auto registration = write_operation_record(*op, "control/root-registration.json", data);
    op->records.emplace(registration.name, std::move(registration));
    require_complete_records(op->records, true);
    // Post-publication operations are durability/identity/bytes observations.
    // No freshness/operator semantic check can retroactively annul COMMITTED.
    full_set_barrier(op->api, provision_record_rows(*op), provision_mutated_directories(*op), op->parent);
    op->phase = ProvisionPhase::COMMITTED;
    op->commit_capsule = PyCapsule_New(op, kProvisionCommitName, nullptr);
    require(op->commit_capsule, "COMMIT_RECEIPT_ALLOCATION"); return Py_NewRef(op->commit_capsule);
  } catch (const Failure& error) {return provision_error(op, error.what());}
}
void close_operation_handles(ProvisionOperation& op, bool committed) {
  require(keeper->work.empty(), "PROVISION_OWNED_IO_UNKNOWN");
  std::set<uintptr_t> unique;
  for (auto it = op.handles.rbegin(); it != op.handles.rend(); ++it) {
    HANDLE h = *it;
    if (h == op.root_lock || !unique.insert(reinterpret_cast<uintptr_t>(h)).second) continue;
    require(CloseHandle(h), "PROVISION_OWNED_CLOSE_UNKNOWN");
  }
  if (committed) require(valid(op.root_lock) && CloseHandle(op.root_lock), "PROVISION_ROOT_LAST_UNKNOWN");
  op.phase = ProvisionPhase::CLOSED;
}
PyObject* provision_close_unstarted(PyObject*, PyObject* capsule) {
  ProvisionOperation* op = nullptr;
  try {
    op = &checked_operation(capsule);
    require(op->phase == ProvisionPhase::UNSTARTED && !op->mutation_started, "PROVISION_PARTIAL_ROOT_RELEASE_FORBIDDEN");
    close_operation_handles(*op, false);
    op->recovery = false;
    if (keeper->recovery.empty() && keeper->work.empty() && keeper->leases.empty()) keeper->recovery_hold = false;
    return none();
  } catch (const Failure& error) {return provision_error(op, error.what());}
}
PyObject* provision_close_committed(PyObject*, PyObject* args) {
  PyObject *capsule, *commit; ProvisionOperation* op = nullptr;
  if (!PyArg_ParseTuple(args, "OO:provision_close_committed", &capsule, &commit)) return nullptr;
  try {
    op = &checked_operation(capsule);
    require(op->phase == ProvisionPhase::COMMITTED && commit == op->commit_capsule &&
            PyCapsule_IsValid(commit, kProvisionCommitName) &&
            PyCapsule_GetPointer(commit, kProvisionCommitName) == op && !op->recovery,
            "FOREIGN_OR_UNCONFIRMED_PROVISION_COMMIT");
    close_operation_handles(*op, true); return none();
  } catch (const Failure& error) {return provision_error(op, error.what());}
}
PyObject* provision_retain_recovery(PyObject*, PyObject* args) {
  PyObject* capsule; const char* reason = nullptr;
  if (!PyArg_ParseTuple(args, "O|s:provision_retain_recovery", &capsule, &reason)) return nullptr;
  try {
    auto& op = checked_operation(capsule); op.recovery = true; keeper->recovery_hold = true;
    // The bounded caller reason is diagnostic only, never an authority input.
    return none();
  } catch (const Failure& error) {return py_error(error.what());}
}

enum class CurrentPhase {HELD, CONFIRMED, CONSUMED};
struct CurrentCommit {
  NativeFiles api;
  CurrentPhase phase = CurrentPhase::HELD;
  HANDLE root_lock = nullptr;
  uint64_t generation = 0;
  std::string root_id, component_digest;
  std::wstring root_path;
  OperatorFacts operator_state{};
  std::vector<ProtectedFile> files;
  std::vector<HANDLE> directories;
  std::map<HANDLE, NativeIdentity> directory_ids;
};
std::set<CurrentCommit*> current_registry;
std::set<uint64_t> current_generations;
HANDLE retain_current_reference(HANDLE original) {
  auto copy = copy_handle(original);
  std::lock_guard<std::mutex> lock(keeper->mutex);
  require(!keeper->quiescing && !keeper->recovery_hold && keeper->next_token < UINT64_MAX,
          "CURRENT_LEASE_ADMISSION_CLOSED");
  // These references are session leases. The existing post-finalization tail
  // includes them in its deduplicated release plan and closes root copies LAST.
  keeper->leases.emplace(keeper->next_token++, Keeper::Lease{copy, 2}); return copy;
}
void require_native_generation(uint64_t generation, HANDLE original, HANDLE copy) {
  std::lock_guard<std::mutex> lock(keeper->mutex);
  auto lease = keeper->leases.find(generation);
  require(lease != keeper->leases.end() && lease->second.kind == 2 &&
          CompareObjectHandles(original, lease->second.handle) && CompareObjectHandles(copy, lease->second.handle),
          "CURRENT_ROOT_LEASE_GENERATION_MISMATCH");
}
void exclusive_root_lock(NativeFiles& api, HANDLE lock, HANDLE control, const std::wstring& root_path) {
  require(folded(canonical(lock)) == folded(root_path + L"\\control\\coordinator.lock"), "CURRENT_ROOT_LOCK_PATH");
  native_identity(lock, false);
  NTSTATUS result = 0;
  auto opened = nt_child(api, control, L"coordinator.lock", false, false,
      FILE_READ_DATA | FILE_READ_ATTRIBUTES | SYNCHRONIZE, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, &result);
  if (opened) {CloseHandle(opened); throw Failure("CURRENT_ROOT_LOCK_NOT_EXCLUSIVE");}
  require(static_cast<ULONG>(result) == 0xc0000043UL, "CURRENT_ROOT_EXCLUSIVITY_UNKNOWN"); // SHARING_VIOLATION
}
void current_operator_unchanged(CurrentCommit& receipt) {
  auto now = operator_facts(); Handle token(now.token);
  auto& old = receipt.operator_state;
  require(now.sid == old.sid && now.folder == old.folder &&
          same_luid(now.statistics.TokenId, old.statistics.TokenId) &&
          same_luid(now.statistics.AuthenticationId, old.statistics.AuthenticationId) &&
          same_luid(now.statistics.ModifiedId, old.statistics.ModifiedId), "CURRENT_OPERATOR_CHANGED");
}
void current_unchanged(CurrentCommit& receipt, HANDLE original, const std::string& root_id, uint64_t generation) {
  require(generation == receipt.generation && root_id == receipt.root_id, "CURRENT_RECEIPT_BINDING");
  require_native_generation(generation, original, receipt.root_lock);
  current_operator_unchanged(receipt);
  for (const auto& row : receipt.files) require_original(row);
  for (const auto& directory : receipt.directory_ids)
    require(native_identity(directory.first, true) == directory.second, "CURRENT_DIRECTORY_LEASE_LOST");
}
std::vector<BYTE> protected_bytes(const ProtectedFile& file) {
  require(file.length > 0 && file.length <= 1024 * 1024, "CURRENT_RECORD_BOUND");
  std::vector<BYTE> bytes(size_t(file.length));
  read_at(file.handle, 0, bytes.data(), DWORD(bytes.size())); return bytes;
}
PyObject* verify_current_commit(PyObject*, PyObject* args) {
  PyObject *native, *rows, *directory_list; const char *root_id, *component; unsigned long long lock_value, generation;
  if (!PyArg_ParseTuple(args, "OsKOOKs:verify_current_commit", &native, &root_id, &lock_value,
      &rows, &directory_list, &generation, &component)) return nullptr;
  try {
    require(evidence.role == "B" && evidence.consumed && issued_dict &&
        (native == issued_dict || (PyCapsule_IsValid(native, kEvidenceName) &&
         PyCapsule_GetPointer(native, kEvidenceName) == &evidence)), "FOREIGN_CURRENT_NATIVE_EVIDENCE");
    require(generation && !current_generations.count(generation) && validated_root_uuid == root_id &&
            std::strlen(component) == 64 && exact_type(rows, "PyList_Type") &&
            PyList_Size(rows) >= 10 && PyList_Size(rows) <= 4096, "CURRENT_COMMIT_SCHEMA");
    for (char c : std::string(component)) require((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'), "CURRENT_COMPONENT_DIGEST");
    HANDLE original_lock = reinterpret_cast<HANDLE>(static_cast<uintptr_t>(lock_value));
    require_native_generation(generation, original_lock, original_lock);
    current_generations.insert(generation); // No same-owner receipt/barrier retry.
    auto receipt = new CurrentCommit; current_registry.insert(receipt);
    receipt->generation = generation; receipt->root_id = root_id; receipt->component_digest = component;
    receipt->operator_state = operator_facts();
    {Handle original_token(receipt->operator_state.token);
     receipt->operator_state.token = retain_current_reference(original_token.h);}
    receipt->root_path = receipt->operator_state.folder + L"\\" + wide(qa_sealed::root_suffix);
    require(folded(receipt->root_path) == folded(validated_root_path), "CURRENT_NATIVE_ROOT_MAPPING");
    receipt->root_lock = retain_current_reference(original_lock);
    auto directory_handles = handle_list(directory_list);
    std::map<std::wstring, HANDLE> paths;
    for (HANDLE directory : directory_handles) {
      auto copy = retain_current_reference(directory); auto id = native_identity(copy, true);
      auto path = folded(canonical(copy));
      require(paths.emplace(path, copy).second, "CURRENT_DIRECTORY_ALIAS");
      receipt->directories.push_back(copy); receipt->directory_ids.emplace(copy, id);
    }
    auto path_handle = [&](const std::wstring& path) -> HANDLE {
      auto found = paths.find(folded(path)); require(found != paths.end(), "CURRENT_REQUIRED_PARENT_LEASE_MISSING");
      return found->second;
    };
    auto root_handle = path_handle(receipt->root_path);
    auto control_handle = path_handle(receipt->root_path + L"\\control");
    auto trust_handle = path_handle(receipt->root_path + L"\\trust");
    path_handle(receipt->root_path + L"\\trust\\metadata");
    auto parent = path_handle(receipt->root_path.substr(0, receipt->root_path.find_last_of(L'\\')));
    auto installation = path_handle(installed_dir);
    exclusive_root_lock(receipt->api, receipt->root_lock, control_handle, receipt->root_path);
    std::map<std::string, ProtectedFile> root_records;
    std::set<std::wstring> names; std::set<std::string> identities;
    const std::string catalog_name = std::string("installation/catalogs/") + component + ".json";
    bool catalog = false;
    for (Py_ssize_t i = 0; i < PyList_Size(rows); ++i) {
      auto row = PyList_GetItem(rows, i);
      require(exact_type(row, "PyDict_Type") && PyDict_Size(row) == 4, "CURRENT_FILE_ROW_SCHEMA");
      auto name = canonical_relative(py_string(PyDict_GetItemString(row, "name")));
      require(names.insert(folded(wide(name))).second, "CURRENT_FILE_ROW_ALIAS");
      bool in_root = name.rfind("root/", 0) == 0;
      require(in_root || name == catalog_name, "CURRENT_FILE_ROW_AREA");
      auto relative = in_root ? name.substr(5) : name.substr(std::string("installation/").size());
      require((in_root && provision_record_name(relative, true)) || name == catalog_name, "CURRENT_FILE_ROW_NAME");
      auto value = PyDict_GetItemString(row, "handle"), length_value = PyDict_GetItemString(row, "length");
      require(exact_type(value, "PyLong_Type") && exact_type(length_value, "PyLong_Type"), "CURRENT_FILE_ROW_INTEGER");
      auto raw = PyLong_AsUnsignedLongLong(value), length = PyLong_AsUnsignedLongLong(length_value);
      require(!PyErr_Occurred() && raw && raw < UINTPTR_MAX && length > 0 && length <= 1024 * 1024,
              "CURRENT_FILE_ROW_BOUND");
      HANDLE original = reinterpret_cast<HANDLE>(static_cast<uintptr_t>(raw));
      HANDLE copy = retain_current_reference(original);
      auto actual = observe_file(name, original, copy);
      auto hash = py_string(PyDict_GetItemString(row, "digest"));
      require(actual.length == length && actual.digest == hash, "CURRENT_FILE_ROW_BYTES");
      auto expected = (in_root ? receipt->root_path : installed_dir) + L"\\" + wide(relative);
      std::replace(expected.begin(), expected.end(), L'/', L'\\');
      require(folded(canonical(copy)) == folded(expected), "CURRENT_FILE_ROW_PATH_IDENTITY");
      require(identities.insert(std::to_string(actual.identity.volume) + ":" + hex(actual.identity.file.data(), 16)).second,
              "CURRENT_FILE_HARDLINK_ALIAS");
      path_handle(expected.substr(0, expected.find_last_of(L'\\')));
      if (in_root) root_records.emplace(relative, actual);
      else {require(actual.digest == component, "CURRENT_CATALOG_COMPONENT_BINDING"); catalog = true;}
      receipt->files.push_back(std::move(actual));
    }
    require(catalog, "CURRENT_CATALOG_MISSING"); require_complete_records(root_records, true);
    auto registration = protected_bytes(root_records.at("control/root-registration.json"));
    PyObject* bytes = PyBytes_FromStringAndSize(reinterpret_cast<const char*>(registration.data()), registration.size());
    registration_matches(bytes, receipt->root_id, {{"root", native_identity(root_handle, true)},
        {"control", native_identity(control_handle, true)}, {"trust", native_identity(trust_handle, true)},
        {"installation", native_identity(installation, true)}}); Py_DECREF(bytes);
    auto journal = protected_bytes(root_records.at("control/epoch.journal"));
    require(journal.size() == 8192, "CURRENT_JOURNAL_SIZE");
    std::array<BYTE, 8192> raw_journal{}; std::memcpy(raw_journal.data(), journal.data(), 8192);
    auto latest = latest_record(raw_journal); auto selected = journal.data() + latest * 4096;
    require(le32(selected + 64) == 0, "CURRENT_PRIOR_EPOCH_NOT_CLOSED");
    std::string uuid_hex; for (char c : receipt->root_id) if (c != '-') uuid_hex.push_back(c);
    require(hex(selected + 32, 16) == uuid_hex, "CURRENT_JOURNAL_ROOT_BINDING");
    // Include the actual existing lock file in the durability set, unchanged.
    receipt->files.push_back(observe_file("root/control/coordinator.lock", original_lock, receipt->root_lock));
    require(receipt->files.back().length == 0, "CURRENT_LOCK_CONTENT");
    // Flush only directories belonging to the full record set and its root
    // publication parent. Read-only ancestors remain protected but are not
    // gratuitously flushed. Every selected handle must ALREADY have the rights.
    std::set<HANDLE> affected{parent, root_handle, control_handle, trust_handle,
        path_handle(receipt->root_path + L"\\trust\\metadata"), installation,
        path_handle(installed_dir + L"\\catalogs")};
    std::vector<HANDLE> durability_dirs(affected.begin(), affected.end());
    full_set_barrier(receipt->api, receipt->files, durability_dirs, parent);
    current_unchanged(*receipt, original_lock, root_id, generation);
    receipt->phase = CurrentPhase::CONFIRMED;
    auto capsule = PyCapsule_New(receipt, kCurrentCommitName, nullptr);
    require(capsule != nullptr, "CURRENT_COMMIT_RECEIPT_ALLOCATION"); return capsule;
  } catch (const Failure& error) {keeper->recovery_hold = true; return py_error(error.what());}
}
PyObject* consume_current_commit(PyObject*, PyObject* args) {
  PyObject* capsule; unsigned long long lock_value, generation; const char* root_id;
  if (!PyArg_ParseTuple(args, "OKsK:consume_current_commit", &capsule, &lock_value, &root_id, &generation)) return nullptr;
  try {
    require(PyCapsule_IsValid(capsule, kCurrentCommitName), "FOREIGN_CURRENT_COMMIT");
    auto receipt = static_cast<CurrentCommit*>(PyCapsule_GetPointer(capsule, kCurrentCommitName));
    require(current_registry.count(receipt) && receipt->phase == CurrentPhase::CONFIRMED, "SPENT_OR_UNCONFIRMED_CURRENT_COMMIT");
    auto original = reinterpret_cast<HANDLE>(static_cast<uintptr_t>(lock_value));
    current_unchanged(*receipt, original, root_id, generation);
    receipt->phase = CurrentPhase::CONSUMED; return none();
  } catch (const Failure& error) {keeper->recovery_hold = true; return py_error(error.what());}
}

bool native_provision_succeeded() {
  return provision_operation && provision_operation->phase == ProvisionPhase::CLOSED &&
      provision_operation->commit_capsule && provision_operation->mutation_started && !provision_operation->recovery;
}
bool native_provision_needs_hold() {
  return provision_operation && provision_operation->mutation_started &&
      (provision_operation->phase != ProvisionPhase::CLOSED || provision_operation->recovery);
}
PyMethodDef methods[] = {
  {"get_evidence", get_evidence, METH_NOARGS, "Issue native evidence once."},
  {"consume_evidence", consume_evidence, METH_O, "Consume the exact host capsule once."},
  {"validate_evidence", validate_evidence, METH_O, "Snapshot native evidence; caller fields confer no authority."},
  {"validate_provision_evidence", validate_provision_evidence, METH_O, "Native fresh-root facts; no existing registration required."},
  {"revalidate_provision_evidence", revalidate_provision_evidence, METH_O, "Reobserve the same native operator/parent/operation projection."},
  {"provision_read_file", provision_read_file, METH_VARARGS, "Read the fixed installed bundle while retaining file/ancestor identity."},
  {"provision_artifact_handle", provision_artifact_handle, METH_VARARGS, "Borrow an operation-owned protected installed artifact handle."},
  {"provision_require_supported", provision_require_supported, METH_O, "Require sealed qualified OS/NTFS/rights before mutation."},
  {"provision_create_absent", provision_create_absent, METH_O, "Atomic FILE_CREATE under the retained parent, new handle first."},
  {"provision_write_record", provision_write_record, METH_VARARGS, "Exclusive bounded file creation/write/flush/readback."},
  {"provision_prepare_records", provision_prepare_records, METH_O, "Full prepared-set qualified barrier; registration still absent."},
  {"provision_revalidate_before_publish", provision_revalidate_before_publish, METH_O, "Last native semantics/lease check before publication."},
  {"provision_commit", provision_commit, METH_VARARGS, "Exclusive registration publication and qualified full-set commit receipt."},
  {"provision_close_committed", provision_close_committed, METH_VARARGS, "Consume this operation's exact commit receipt and close root last."},
  {"provision_close_unstarted", provision_close_unstarted, METH_O, "Release only native-proven mutation-zero ownership."},
  {"provision_retain_recovery", provision_retain_recovery, METH_VARARGS, "Keep incomplete/unknown ownership alive; no repair or release."},
  {"verify_current_commit", verify_current_commit, METH_VARARGS, "Qualified same-bytes namespace barrier under actual root-lease generation."},
  {"consume_current_commit", consume_current_commit, METH_VARARGS, "Consume opaque same-owner/same-identity/hash-set evidence once."},
  {"keep_handles", reinterpret_cast<PyCFunction>(keep_handles), METH_VARARGS | METH_KEYWORDS,
   "Duplicate OS handles into process-lifetime self/recovery ownership."},
  {"verify_b_peer", verify_b_peer, METH_VARARGS, "Observe and authenticate actual same-host B peer."},
  {"begin_work", begin_work, METH_O, "Register a native work completion token."},
  {"end_work", end_work, METH_O, "Complete one registered work token explicitly."},
  {"begin_quiescence", begin_quiescence, METH_O, "Close work admission and observe outstanding count."},
  {"hold_recovery", hold_recovery, METH_NOARGS, "Retain ownership alive without Python teardown."},
  {"stage_session_tail", reinterpret_cast<PyCFunction>(stage_session_tail), METH_VARARGS | METH_KEYWORDS,
   "Stage raw native session ownership for actual post-finalization CLOSED/root-last."},
  {"_archive_bytes", archive_bytes, METH_NOARGS, nullptr},
  {"_native_modules", native_modules, METH_NOARGS, nullptr},
  {nullptr, nullptr, 0, nullptr}
};
PyModuleDef module = {PyModuleDef_HEAD_INIT, "_qa_bootstrap", nullptr, -1, methods};
PyMODINIT_FUNC PyInit__qa_bootstrap() { return PyModule_Create(&module); }

// Fixed entry only. Resource bytes never become a filesystem script and no
// user script/-m/-c, working directory, PYTHONPATH, .pth or site participates.
constexpr char entry[] = R"PY(
import sys, io, zipfile, importlib.abc, importlib.machinery, importlib.util, zipimport
import _qa_bootstrap as native
_archive = zipfile.ZipFile(io.BytesIO(native._archive_bytes()), 'r')
_members = frozenset(_archive.namelist())
if len(_members) != len(_archive.infolist()):
    raise RuntimeError('DUPLICATE_SEALED_MEMBER')
_extensions = native._native_modules()
class _SealedLoader(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path=None, target=None):
        base = fullname.replace('.', '/')
        package = base + '/__init__.py'
        module = base + '.py'
        if package in _members or module in _members:
            return importlib.util.spec_from_loader(fullname, self,
                                                   is_package=package in _members)
        if fullname in _extensions:
            # Every allowed PYD was loaded by exact verified path and registered
            # in the native inittab BEFORE interpreter initialization. No
            # filesystem extension/path finder participates, even during init.
            return importlib.machinery.BuiltinImporter.find_spec(fullname)
        return None
    def create_module(self, spec):
        return None
    def exec_module(self, module):
        name = module.__name__.replace('.', '/')
        member = name + ('/__init__.py' if module.__spec__.submodule_search_locations is not None else '.py')
        code = compile(_archive.read(member), 'sealed:/' + member, 'exec', dont_inherit=True)
        module.__file__ = 'sealed:/' + member
        if module.__spec__.submodule_search_locations is not None:
            module.__path__ = ['sealed:/' + name]
        exec(code, module.__dict__)
    def get_data(self, path):
        if not path.startswith('sealed:/'):
            raise OSError('SEALED_RESOURCE_ONLY')
        return _archive.read(path[len('sealed:/'):])
    def get_resource_reader(self, fullname):
        from importlib.resources.abc import TraversableResources
        root = fullname.replace('.', '/') + '/'
        if root + '__init__.py' not in _members:
            return None
        class Reader(TraversableResources):
            def files(self):
                return zipfile.Path(_archive, root)
        return Reader()
    def find_distributions(self, context=None):
        # importlib.metadata.version() must inspect the SAME pinned wheel
        # metadata in the resource archive, rather than installed site-packages.
        from importlib.metadata import Distribution
        from pathlib import PurePosixPath
        def normalized(name):
            return name.lower().replace('-', '_').replace('.', '_')
        wanted = getattr(context, 'name', None)
        class SealedDistribution(Distribution):
            def __init__(self, directory):
                self.directory = directory
            def read_text(self, filename):
                name = self.directory + '/' + filename
                return _archive.read(name).decode('utf-8') if name in _members else None
            def locate_file(self, path):
                return PurePosixPath('sealed:/') / path
        for directory in sorted({n.split('/')[0] for n in _members
                                 if n.endswith('.dist-info/METADATA')}):
            distribution = SealedDistribution(directory)
            if wanted is None or normalized(distribution.metadata['Name']) == normalized(wanted):
                yield distribution
_stdlib = zipimport.zipimporter(sys.path[0])
class _StdlibOnly(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if path is None:
            return _stdlib.find_spec(fullname)
        prefix = fullname.rpartition('.')[0].replace('.', '/')
        try:
            return zipimport.zipimporter(sys.path[0] + '/' + prefix).find_spec(fullname)
        except zipimport.ZipImportError:
            return None
sys.meta_path[:] = [_SealedLoader(), importlib.machinery.BuiltinImporter,
                    importlib.machinery.FrozenImporter, _StdlibOnly()]
sys.path[:] = [sys.path[0]]
sys.path_hooks[:] = []
sys.path_importer_cache.clear()
from backend.desktop import bootstrap
_qa_exit_code = bootstrap.main()
if type(_qa_exit_code) is not int or not 0 <= _qa_exit_code <= 255:
    raise RuntimeError('ENTRY_EXIT_CODE')
)PY";

void checked_status(PyStatus status) {
  require(!PyStatus_Exception(status), "PYTHON_CONFIG_OR_INITIALIZE");
}
int run_python() {
  const char* version = Py_GetVersion();
  size_t version_size = std::strlen(qa_sealed::python_version);
  require(version && std::strncmp(version, qa_sealed::python_version, version_size) == 0 &&
          (version[version_size] == ' ' || version[version_size] == '\0'), "CPYTHON_VERSION");
  require(PyImport_AppendInittab("_qa_bootstrap", PyInit__qa_bootstrap) == 0,
          "BUILTIN_REGISTRATION");
  static auto* native_libraries = new std::vector<HMODULE>;
  for (const auto& extension : qa_sealed::extensions) {
    auto path = relative_path(extension.path);
    auto library = LoadLibraryExW(path.c_str(), nullptr,
        LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR | LOAD_LIBRARY_SEARCH_SYSTEM32 |
        LOAD_LIBRARY_SEARCH_USER_DIRS);
    require(library != nullptr, "SEALED_EXTENSION_LOAD");
    native_libraries->push_back(library); // retained past finalization/CRT tail
    std::string name(extension.module);
    auto dot = name.find_last_of('.');
    auto symbol = std::string("PyInit_") + name.substr(dot == std::string::npos ? 0 : dot + 1);
    auto initialize = reinterpret_cast<PyObject* (*)()>(GetProcAddress(library, symbol.c_str()));
    require(initialize && PyImport_AppendInittab(extension.module, initialize) == 0,
            "SEALED_EXTENSION_REGISTRATION");
  }
  PyConfig config;
  PyConfig_InitIsolatedConfig(&config);
  config.isolated = 1; config.use_environment = 0;
  config.site_import = 0; config.user_site_directory = 0;
  config.parse_argv = 0; config.safe_path = 1;
  config.write_bytecode = 0; config.install_signal_handlers = 0;
  config.pathconfig_warnings = 0; config.module_search_paths_set = 1;
  config.use_hash_seed = 0; config.configure_c_stdio = 0;
  config.interactive = 0; config.inspect = 0;
  try {
    auto home = relative_path(qa_sealed::python_home);
    checked_status(PyConfig_SetString(&config, &config.home, home.c_str()));
    checked_status(PyConfig_SetString(&config, &config.program_name, host_path.c_str()));
    checked_status(PyConfig_SetString(&config, &config.executable, host_path.c_str()));
    checked_status(PyConfig_SetString(&config, &config.base_executable, host_path.c_str()));
    auto stdlib = relative_path(qa_sealed::stdlib_zip);
    checked_status(PyWideStringList_Append(&config.module_search_paths, stdlib.c_str()));
    // Exactly one filesystem import location: the held, hashed stdlib ZIP.
    // PYDs, including zlib needed for the ZIP, are in the native inittab above.
    checked_status(PyWideStringList_Append(&config.argv, host_path.c_str()));
    checked_status(Py_InitializeFromConfig(&config));
    python_started = true;
  } catch (...) { PyConfig_Clear(&config); throw; }
  PyConfig_Clear(&config);
  int result = 1;
  PyObject* main = PyImport_AddModule("__main__");
  PyObject* globals = main ? PyModule_GetDict(main) : nullptr;
  PyObject* evaluation = globals ? PyRun_StringFlags(entry, Py_file_input, globals, globals, nullptr)
                                 : nullptr;
  if (evaluation) {
    Py_DECREF(evaluation);
    PyObject* code = main ? PyObject_GetAttrString(main, "_qa_exit_code") : nullptr;
    if (exact_type(code, "PyLong_Type")) {
      long n = PyLong_AsLong(code); if (n >= 0 && n <= 255) result = int(n);
    }
    Py_XDECREF(code);
  } else {
    // Exceptions after ownership may have been acquired are UNKNOWN, never a
    // normal process exit that would silently drop duplicated recovery locks.
    PyErr_Clear(); // never print arbitrary exception data or handle SystemExit
    std::fputs("qa-bootstrap: SEALED_ENTRY_FAILED\n", stderr);
    native_hold();
  }
  if (evidence.role == "PROVISION") {
    if (native_provision_needs_hold()) native_hold();
    if (result == 0 && !native_provision_succeeded()) result = 78;
  }
  const bool pending_tail = result == 72;
  {
    std::lock_guard<std::mutex> lock(keeper->mutex);
    keeper->quiescing = true;
    bool owns_session = std::any_of(keeper->leases.begin(), keeper->leases.end(),
        [](const auto& entry) {return entry.second.kind != 1;});
    if (!keeper->work.empty() || !keeper->recovery.empty() || keeper->recovery_hold ||
        pending_tail != tail->staged || (owns_session && !pending_tail) ||
        (evidence.role == "B" && result == 0 && !pending_tail)) native_hold();
  }
  // 72 is an INTERNAL request to perform native finalization. It is neither
  // startup success nor process-exit evidence and is never returned externally.
  if (Py_FinalizeEx() < 0) native_hold();
  keeper->python_finalized = true;
  if (pending_tail) {
    try { return finish_native_tail(); }
    catch (...) { native_hold(); }
  }
  // Do not FreeLibrary/python DLL, RemoveDllDirectory, close keeper handles or
  // destroy keeper here: native CRT/Python termination tails still execute.
  return result;
}
} // namespace

extern "C" __declspec(dllexport) uint64_t WINAPI BLeaseRetainHandle(HANDLE handle, DWORD kind) {
  try {
    require(kind >= 1 && kind <= 3, "LEASE_KIND");
    std::lock_guard<std::mutex> lock(keeper->mutex);
    require(!keeper->quiescing && !keeper->recovery_hold &&
            keeper->next_token < UINT64_MAX, "LEASE_ADMISSION_CLOSED");
    HANDLE copy = copy_handle(handle);
    uint64_t token = keeper->next_token++;
    keeper->leases.emplace(token, Keeper::Lease{copy, kind});
    return token;
  } catch (...) { return 0; }
}
extern "C" __declspec(dllexport) BOOL WINAPI BLeaseReleaseHandle(uint64_t token) {
  try {
    std::lock_guard<std::mutex> lock(keeper->mutex);
    // Same implementation the native tail uses. Before its flushed CLOSED
    // commit, session releases are unavailable; self is never releasable.
    return release_lease(token) ? TRUE : FALSE;
  } catch (...) { return FALSE; }
}
extern "C" __declspec(dllexport) BOOL WINAPI BLeaseQuiesce() {
  try {
    std::lock_guard<std::mutex> lock(keeper->mutex);
    keeper->quiescing = true;
    return keeper->work.empty() && !keeper->recovery_hold;
  } catch (...) { return FALSE; }
}
extern "C" __declspec(dllexport) DWORD WINAPI BLeaseQueryQuiescence() {
  try {
  std::lock_guard<std::mutex> lock(keeper->mutex);
  // All host file operations are synchronous. Registered native work represents
  // any participating external operation; the coordinator separately drains
  // its actual OVERLAPPED channels before staging. These bits scope native
  // owner I/O/work only and do not assert Python finalizer completion.
  DWORD bits = keeper->quiescing && keeper->work.empty() && !keeper->recovery_hold ? 1 | 2 : 0;
  if (keeper->python_finalized && keeper->work.empty() && !keeper->recovery_hold)
    bits |= 4;
  return bits;
  } catch (...) { return 0; }
}

static FARPROC WINAPI delay_hook(unsigned notification, PDelayLoadInfo info) {
  if (notification == dliNotePreLoadLibrary &&
      _stricmp(info->szDll, "python312.dll") == 0) {
    if (!verified_python) RaiseFailFastException(nullptr, nullptr, 0);
    return reinterpret_cast<FARPROC>(verified_python);
  }
  return nullptr;
}
extern "C" const PfnDliHook __pfnDliNotifyHook2 = delay_hook;

#if defined(QA_B_COMPILE_ONLY)
int qa_b_compile_only_entry(int argc, wchar_t** argv) {
#else
int wmain(int argc, wchar_t** argv) {
#endif
  try {
    cli(argc, argv);
    std::wstring path(32768, L'\0');
    DWORD size = GetModuleFileNameW(nullptr, path.data(), DWORD(path.size()));
    require(size && size < path.size(), "HOST_IMAGE_PATH"); path.resize(size);
    host_path = path;
    auto split = path.find_last_of(L'\\'); require(split != std::wstring::npos, "HOST_DIR");
    installed_dir = path.substr(0, split);
    verify_closure();
    restrict_loader();
    return run_python();
  } catch (const Failure& error) {
    // Bounded safe reason only: never echo argv/pipe/handles/personal paths.
    std::fprintf(stderr, "qa-bootstrap: %.80s\n", error.what());
    if (python_started) native_hold();
    return 78;
  } catch (...) {
    std::fputs("qa-bootstrap: NATIVE_FAILURE\n", stderr);
    if (python_started) native_hold();
    return 78;
  }
}
