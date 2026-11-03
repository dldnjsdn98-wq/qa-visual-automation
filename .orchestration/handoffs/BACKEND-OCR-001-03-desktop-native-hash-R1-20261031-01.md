# 03 CURRENT14 R1 — native hash buffer lifetime delta

2026-10-31 Asia/Seoul. Existing BACKEND-OCR-001;03 01a06f50-21ad-7d41-9c55-676bf7d3d4fd → PM01a06f36-8c18-7e01-8783-34f726415b9b →08 delta confirmation. Requested gpt-6.1-sol/high; actual unverified. Parent performed this bounded correction; no duplicate worker was spawned or resumed.

Status: **R1_SOURCE_CORRECTION_SUBMITTED / independent acceptance pending.** No native/functionality/product PASS is claimed. Fresh provision S1/body remains inactive and separate.

## Fixed input and exact scope

Whole-read REVIEW-03-desktop-current14-source-20261031-01.md,14274bytes/SHA256 `2b46f5b73e3cbba572354e5a99cf10e413c2860aee2abb68b48f608c4b84b858`, matched PM input. R1 concerns HashImage's CNG backing buffer lifetime on the actual addon OpenPeer path.

Product change: only `C:/Dev/qa-visual-automation/desktop/native/b_startup_peer_win.cc`. The other13 fixed source hashes/lengths were compared with the unchanged prior manifest;13/13 matched. Old checkpoint, manifest and verification-lock are not rewritten. New evidence is only this own handoff.

| Addon version | bytes | SHA256 |
| --- | ---: | --- |
| Before, reviewer pin | 49011 | e82c164d9251bd5651c10c87442c3ec2220a0b7e270a061449ef64854d5fe518 |
| After, R1 correction | 49094 | 25e48eb42db2fb7985168a21e01febe850f13238f845fc0ee889b75493a8d5fc |

Historical source-parse manifest remains SHA256 `5d5a30fe4cb911da9841d4bc80501c583bb64f272b597ef54f58066ac8480343`. Its earlier syntax result is not extended to this new C++ version.

## Exact diff

```diff
--- a/desktop/native/b_startup_peer_win.cc
+++ b/desktop/native/b_startup_peer_win.cc
@@ -238,13 +238,14 @@
       !SetFilePointerEx(file, zero, nullptr, FILE_BEGIN)) Fail("IMAGE_SIZE");
   struct Hash {
     BCRYPT_ALG_HANDLE algorithm = nullptr; BCRYPT_HASH_HANDLE hash = nullptr;
+    std::vector<BYTE> object; // Outlives the destructor body on return and unwind.
     ~Hash() { if (hash) BCryptDestroyHash(hash); if (algorithm) BCryptCloseAlgorithmProvider(algorithm, 0); }
   } hash;
   DWORD objectSize = 0, bytes = 0;
   if (BCryptOpenAlgorithmProvider(&hash.algorithm, BCRYPT_SHA256_ALGORITHM, nullptr, 0) < 0 ||
       BCryptGetProperty(hash.algorithm, BCRYPT_OBJECT_LENGTH, reinterpret_cast<PUCHAR>(&objectSize), sizeof(objectSize), &bytes, 0) < 0) Fail("SHA256_INIT");
-  std::vector<BYTE> object(objectSize);
-  if (BCryptCreateHash(hash.algorithm, &hash.hash, object.data(), objectSize, nullptr, 0, 0) < 0) Fail("SHA256_INIT");
+  hash.object.resize(objectSize);
+  if (BCryptCreateHash(hash.algorithm, &hash.hash, hash.object.data(), objectSize, nullptr, 0, 0) < 0) Fail("SHA256_INIT");
   std::array<BYTE, 65536> buffer{}; uint64_t total = 0;
   for (;;) {
     CheckLive(s); DWORD read = 0;
```

Three exact replacements were checked to occur once each. Reversing those replacements reproduced the original text exactly before writing. Strict UTF-8 encoding and existing line endings were preserved. No unrelated formatting or source changes were made.

## Static destruction-order verification

Current lines239–248 define the Hash local with its own vector member, resize that member, and pass `hash.object.data()` to BCryptCreateHash. No separate later-declared backing-buffer local remains.

1. On successful return, the return value is constructed and Hash destruction runs. Its destructor body calls BCryptDestroyHash before BCryptCloseAlgorithmProvider. Member destruction follows the destructor body, so vector storage is released after both calls.
2. If provider/property initialization or vector resize fails, the completed Hash local still unwinds with its vector member alive. A null hash is guarded; any initialized algorithm is closed in the same body before the member is destroyed.
3. If hash creation, liveness/read/update/finish, or return-string construction fails, the same completed Hash object unwinds. Any non-null hash is destroyed while its backing member is alive, then the algorithm provider is closed, then the member is destroyed.

This verifies C++ lifetime/call ordering in the source. It does not claim successful execution of CNG cleanup calls or observed native heap behavior.

## Performed checks and NOT_RUN

PowerShell source read/hash and exact replacement/inverse comparison returned exit0/raw `1c1640`. Post-change line inspection,13 unchanged source-pin comparisons and unchanged historical-manifest comparison returned exit0/raw `c602ee`. The documented diff was also read back and reversed entirely in memory: its13 old/14 new lines match the current source, and the reconstructed whole-file SHA256 equals the reviewer's original pin; exit0/raw `e98957`, source mutation0. These are source inspections only.

Native compile/load/execution, pytest, prior suites, new mirror tests, dependency installation, provisioning, DB/HTTP, security/ACL, deletion, push/deploy: **NOT_RUN/0**. No historical UNKNOWN or consumed grant is reset. No package/build/lock/04/PM shared file changed.

Next:08 checks this one R1 delta, PM decides adoption. The other13 review scope is reused; full15 source/native qualification remains partial, with fresh S1 handled separately.
