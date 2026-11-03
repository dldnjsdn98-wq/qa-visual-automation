# BACKEND-OCR-001 /03 Fresh/S1 delta — Reviewer08 독립 소스 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
최상/requested gpt-6.1-sol/xhigh; actual unverified. Branch/commit null/null.

**ACCEPTED_FRESH_S1_SOURCE_DELTA_AND_RECORDED_AST_ONLY / 필수 finding0 / OPERATIONAL_HOLD 유지.**

고정 변경8경로의 source 연결과 저장된 변경 Python AST 결과만 한정 수락한다. 실제 fresh 생성·namespace durability·native compile/ABI/실행·crypto 성공·전체 startup/제품 완료를 수락한 결과는 아니다.15 source 경로의 존재는 full startup 완료가 아니다. 기존 CURRENT14/R1/04 검토는 재사용하고 순수 미변경 영역을 재감사하지 않았다.

## 고정 입력과 핀

다음 입력을 전체 읽고 bytes/SHA256으로 대조했다. Handoff와 inspection은 strict UTF-8·조상 non-reparse도 확인했다.

| 입력(.orchestration/ 기준) | bytes / SHA256 |
| --- | --- |
| handoffs/BACKEND-OCR-001-03-fresh-commit-source-20261031-01.md | 10694 / 224d9952f7402c4eb26bd3034c628f148e5a5018c777de09c13ea2efbe968b76 |
| reports/BACKEND-OCR-001-03-fresh-source-inspection-20261031-01.json | 10347 / 03a43e10021685a7b7ed27c61647d269e910a461bbad8607ed8bf3c37b20d43d |
| reports/BACKEND-OCR-001-03-fresh-source-baseline-20261031-01.json | 4633 / 7a9f5200d11666a072872d310fb31c16615830d1426450ac1c01d82449efde05 |

Baseline의 affected8 before와 inspection delta8 before가 전부 일치한다. Protected14의 before/after 저장 메타데이터도 전부 일치한다. 해당 보호 파일의 소스·현재 상태를 다시 읽거나 hash하지 않았고 기존 검토를 재사용했다.

실제 검토한 변경 source와 최종 재확인 핀은 다음과 같다. 모두 일치하며 mutable로 판정을 보류한 부분은 없다.

| File | bytes | SHA256 |
| --- | ---: | --- |
| desktop/bootstrap/b_host_win.cc | 119472 | 23a5b843799bb42bf3241c68f28b27f3adffab3dea8fcad55ee5251014080fc7 |
| desktop/bootstrap/build_bootstrap.py | 34298 | e89e825b2b49e314d1144521480da8afcf655b3430d72d32fe3c85a0d34a333c |
| backend/desktop/installed_verifier.py | 64530 | 669a5cc3ac1983ead5d0609d0bdde0503c9e630cfac1c1e77696c39558a026a3 |
| backend/desktop/provision_control.py | 9115 | 4825d25b78c570c049c65ef610eeeeea03c1bd2c0e228baf9fdf1368fbe16dde |
| backend/desktop/windows_owner.py | 92797 | f89843c794f075736898477aa2855c5baaa0a34252f7787a734f11a4598aa076 |
| backend/desktop/bootstrap.py | 2379 | 849fb24feb3eeaf2d49fe1cfcc49324aac4708bcd47d49ad5af9cc1ae770f8a0 |
| backend/desktop/coordinator.py | 6898 | bdd02461a07cf5f1453d333c02487a0746486d2f6f34eae5933611ac22d92d69 |
| tests/backend/test_desktop_bootstrap_entry.py | 44875 | 179a13daae1d6836f54c9289ea77024d96a5781670467b6a0300b371a08b339d |

설계 기준은 seed e2d04cc6… + S1 correction098e9a48… 및 한정 수락b4203b4a…다. 기존 CURRENT14 리뷰2b46f5b7…, R1 source 수락123ddc7a…,04 최종 서술 정정본92dd26f0…의 미변경 검토 범위를 재사용했다. 과거 pin과 결과를 새 source에 소급 갱신하지 않는다.

## 독립 분할 검토

동일 영역의 중복 감사를 피하고 기존 reviewer context를 재사용했다. Parent08만 이 own NEW handoff를 작성한다. 모든 worker는 readonly·변경0/실행0이며 완료 후 close했다. Actual model은 전부 unverified다.

| 담당 | 이번 전담 범위 | 요청 / agent ID |
| --- | --- | --- |
| Parent08 | provision_control/bootstrap/coordinator 및 test의4경로 | sol/xhigh / 현재08 |
| Heisenberg | installed_verifier의 fresh/raw-seed/current-material 변경 | sol/xhigh / 01a18fcc-7a88-78a0-878e-1733d8925088 |
| Harvey | windows_owner의 fresh adapter/current evidence 변경 | sol/xhigh / 01a18fcc-78ce-7470-abff-0e1bb275d308 |
| Godel | b_host_win의 PROVISION/namespace/current-evidence 변경 | sol/xhigh / 01a18fcc-79f4-73f2-9ccc-7693883df6c3 |
| Helmholtz | build_bootstrap의 selector/recipe/evidence sealing | sol/high / 01a19007-cd07-7742-8418-7b49b28d2ca0 |

부모는 실제 caller 순서·시험 변경과 worker가 전달한 정확 ABI/소유권/생성 field를 통합 대조했다.03 자체의 Bernoulli 재검토나 AST 성공을 독립 소스 채택의 대용으로 쓰지 않았다.

## Production source 연결 판단

**Fresh authority와 real TUF body.** NativeProvisionFacts는 installation/root 경로, bootstrap/selector/bundle, 실제 operator SID·installation/parent identity·platform과 native operation/parent lease를 받는다. Fresh snapshot에 root_id/current_record가 있으면 거절하며 읽기 영역은 bundle/installation이다. 기존 root UUID/등록/current/high-water/epoch를 선행 authority로 읽는 순환이 없다.

전용 verifier는 동일 trusted TUF snapshot의17-key seed/component와 raw bytes/hash/length, closed custom/schema·정수 lexical·bounds·platform/version/bootstrap/target·RFC8785 location digest를 대조한다. Production refresh는 policy/raw seed/component/metadata/artifact를 다시 비교하고 실제 native facts와 UTC/expiry도 확인한다. Fixture는 같은 검증 body를 사용하지만 data-only _ProvisionVerification만 반환하므로 production ticket을 발행하지 못한다.

VerifiedProvisionSeed는 verifier가 발급한 ticket에 결합된다. 동일 operation 재발급을 막고 ISSUED→CHECKING→STARTED로 한 번 소비하며 실패는 FAILED다. STARTED의 재검증은 새 ticket 소비를 발행하지 않는다. CLI/env의 fixture clock·trust callback·일반 dict로 production seed authority를 만들지 않는다.

**Native provenance와 원자적 생성.** Sealed PROVISION evidence/selector, 실제 token/SID/Known Folder와 보유 parent/installation identity가 operation에 결합된다. 재검증 snapshot은 보존된 operation·parent capsule에 Py_NewRef를 사용하여 같은 Python 객체를 반환한다. 따라서 verifier의 facts 동등성 비교와 일치한다.

Operation은 operator/parent 획득 전에 native 전역 pointer/registry에 등록된다. Factory나 TUF 검증 실패로 Python adapter가 반환되지 않더라도 그 소유권이 adapter list에만 의존하지 않는다. Capsule GC는 handle을 해제하지 않는다. 예상 밖 PENDING은 heap IOSB·native work/recovery hold로 보유하고, 생성 직전에 mutation flag를 먼저 설정한다. Mutation 이후 오류는 부분 생성과 참조를 유지하며 dispatch도 미완료 mutation의 종료를 차단한다.

실제 생성은 retained parent를 NtCreateFile.RootDirectory로 사용한 FILE_CREATE와 새 directory handle/identity 반환으로 연결된다. Mkdir 후 비구속 path-open 방식이 아니다. Missing suffix parent는 지원 범위 밖 HOLD이며 임의 parent/대체 root를 만들지 않는다. Provision 경로의 A/M·DB 기동은 없다.

**Actor의 공개·commit·cleanup 순서.** 실제 bootstrap PROVISION 진입은 ProvisionCoordinator를 호출한다. Production 순서는 verify fresh→owner require_supported→ticket 소비/재검증→exclusive create→실 UUID/identity 기반 record 생성→기록/prepare barrier→verifier 최종 재검증 및 native parent/operator/lease 확인→COMMIT_ATTEMPTED→단일 v1 registration exclusive publish/qualified barrier·readback→COMMITTED→owned cleanup/보고다. Registration 이외 done/confirmed marker는 없다.

InitialRecords는 accepted-current/active/high-water·원 metadata·raw trust/provision-seed.json과4096bytes×2 epoch0를 생산한다. Cached raw seed는 signed target 재검증용이며 completion marker가 아니다. 최종 의미 검사 실패는 publish0이고, 공개/commit 불명확은 COMMIT_UNKNOWN 및 RECOVERY_REQUIRED, commit 뒤 cleanup 불명확은 COMMITTED를 보존한 RECOVERY_REQUIRED다. 뒤늦은 의미 검사로 이미 성립한 commit을 취소하거나 보고 유실을 과거 성공으로 재작성하지 않는다.

Native commit은 COMMITTED 이후에만 정확한 opaque commit capsule을 발급하고, cleanup도 그 operation과 발급된 동일 commit 객체를 요구한다. CLOSED operation·bool·재사용으로 cleanup/commit authority를 대체하지 못한다. 정상 cleanup은 root lock을 마지막에 해제한다.

**Current gate와 epoch.** Read-only preflight 뒤 exclusive owner가 cached raw seed 및 기존 current/high-water/rollback/expiry 검증을 거친다. Verifier-issued locked material은 owner/evidence에 결합되며 한 번만 소비된다. Material의 원 bytes·길이·digest/file set을 보존된 handle의 identity/크기/재읽기 bytes와 대조하고 필요한 registration/epoch 행을 추가한다.

Owner/native의 호출 형태는 다음과 같이 맞는다.

    verify_current_commit(native_evidence, root_id, root_lock_handle,
                          rows, directory_handles, generation, component_digest)
    consume_current_commit(receipt, root_lock_handle, root_id, generation)

Rows는 정확한 {name,handle,digest,length} 집합이며 generation은 실제 kind2 root-lock lease token이다. Native receipt는 UUID/operator·component·file identity/hash/length 및 generation에 결합되고 CONFIRMED→CONSUMED로 한 번 소비된다. 성공은 None, 실패는 예외여서 owner의 반환값 미검사와 맞는다. 소비 호출이 끝나야 epoch 쓰기가 가능하다.

Record 존재나 epoch0/CLOSED만으로 현재 eligibility를 만들지 않는다. Current barrier가 UNKNOWN이면 owner를 유지하고 epoch/child 작업을 시작하지 않는다. Same-bytes barrier가 현재 persistence를 처음 성립시켜도 과거 receipt UNKNOWN은 보존한다. 기존 미종료 epoch/child·cleanup gate를 현재 commit으로 덮지 않는다.

**예외·취소 경계.** ProvisionOwner 생성자는 참조만 보관하고 native 작업/소비/생성을 시작하지 않는다. Native operation의 앞선 factory 소유권도 전역으로 보존된다. 따라서 actor의 owner 미반환 경로에 숨은 생성 작업을 가정하지 않는다.

실제 actor는 creation 전후·publication·cleanup의 BaseException을 잡고 적절한 native/actor 참조를 유지한다. 정상 B coordinator도 current 검증이나 epoch write가 불명확하면 child/session cleanup을 추정하지 않고 acquired owner를 직접 recovery에 남긴다. epoch_started는 commit_epoch의 성공 반환 뒤에만 세워진다. 이는 epoch 자체의 commit authority를 대신하지 않는다. Recovery 보존 중 취소가 다시 발생해도 actor의 강참조는 남는다. 기존 lifetime/root-last/Bself·history/소진 규칙은 유지한다.

## Namespace/build 지원과 HOLD의 의미

Source에는 실제 same-handle granted-access/synchronous-mode 검사, FlushFileBuffers/NtFlushBuffersFileEx(flags0), file-first→deepest-directory-first namespace flushing과 readback/identity/hash 확인의 candidate body가 있다. 모든 경로를 단순 unsupported로 대체하거나 fixture bool을 positive proof로 쓰는 stub은 아니다.

Native는 sealed recipe와 정확한 build binding, OS build/ntdll SHA256·NTFS flags/volume serial, parent 보호와 실제 권한을 요구한다. File mask0x100083/directory mask0x100187 및 barrier 순서가 build output과 맞는다. Recipe가 없으면 namespace_qualified=false, 빈 hash/0 값과 resource104 부재로 표현되어 HOLD한다.

Build는 fixed seed/bundle, source/archive/policy/runtime·CPython/compiler/SDK/CRT·headers/import-library 등의 build binding, recipe/evidence의 length/hash를 결합한다. 헤더의 seed_target/seed_bundle_relative·namespace_* fields, manifest의 fresh_provision/namespace_durability, 선택적 RCDATA104도 native 소비와 맞는다. **Qualification evidence 내용의 진실성을 build 코드가 증명하는 것은 아니다.** 검토된 lock/recipe가 공급 TCB이며 임의 blob의 hash 일치만으로 qualification PASS를 주장할 수 없다.

현재 qualification record 부재, readonly current handles의 부족한 flush 권한, missing parent, UNCONFIGURED 정책은 명시된 운영 HOLD다. 더 강한 권한으로 재open·ACL 변경·admin/volume flush·대체 runtime으로 우회하지 않는다. Source 수락은 이 조건이 충족됐다는 뜻이 아니다.

Protected verification-lock은 이전 checkpoint 그대로이며 fresh selector/qualification 입력 및 runtime/import closure/toolchain이 미확정이다. 새 source에 맞춰 조용히 repin하지 않은 점을 보존한다. 실제 preparation/build는 별도 검토된 derivative binding과 지원 증거가 필요하며 현재 build 가능·생성 가능·namespace persistence를 선언하지 않는다.

## 실제 시험 body와 저장된 검사

기존 test family의 변경분을 원 test source와 메모리 line diff로 대조했다. 추가 fixture는 실제 ProvisionCoordinator/entry/current coordinator와 InitialRecords를 호출한다. Fake native는 순서·보유·gate 소비만 나타낸다. 공개 전 실패 publish0, unsupported/no mutation, complete-looking COMMIT_UNKNOWN에서 current barrier 전 launch0, cleanup UNKNOWN, 보고 유실·receipt 불변, creation/current-validation/epoch/publication/cleanup 취소를 다룬다.

Real Ed25519 fixture는 validly signed seed/component snapshot을 실제 fresh verifier body로 검증하도록 구성된다. Closed schema/lexical/duplicate/BOM/trailing·location/target binding 거절, data-only fixture의 ticket 생성/소비 거절과 fresh 원 bytes로 만든 current의 raw seed 재검증을 포함한다. Native capsule/Win32/namespace 또는 실제 암호 성공을 증명한 실행 결과는 없다. 기존04의53PASS를 이번 pytest에 재사용하지 않는다.

저장된 검사명령은 cwd C:/Dev/qa-visual-automation, project .venv/Scripts/python.exe -B -c와 실제 줄바꿈을 보존한 ast.parse script, PYTHONDONTWRITEBYTECODE=1이다. 변경 Python7개에 대해 CHANGED_SOURCE_PARSE_OK/terminal exit0/raw1d0602/attempt1·첫 충분한 PASS 종료를 기록한다. Product imports0/native product execution0/pytest_runs0이다. C++는 이 검사에서 parse/compile하지 않았다. Reviewer는 재실행하지 않았다.

지정 pytest는 기존 prerequisite에 따른 NOT_RUN/소비0을 유지한다. 추가 rfc8785 공급 metadata도 설치/적격성을 뜻하지 않는다. Real crypto·native compile/load/runtime·실제 provision/B/A/M/DB/HTTP·설치/ACL/삭제/배포는 전부 NOT_RUN/0이다. Fake positive·skip PASS·권한 소비 reset은 없다.

## 수행과 후속

변경은 이 own NEW handoff 한 파일뿐이다. 고정 입력/변경 source와 metadata 읽기·memory diff·hash 대조 및 문서 작성/strict UTF-8 전체 재독/non-reparse/hash 확인만 수행했다. 제품/shared/다른 역할 source/config/Git 수정·import/runtime/test/syntax parser/native build/install/DB/ACL/delete0이다. 실제 실행 시험은 NOT_RUN이다.

추가 필수 finding은 없다. PM은 고정8경로 source delta와 저장된 한정 AST 결과를 채택할 수 있다. 무변경 current14/R1/04/기존 suite 재감사·재실행을 요구하지 않는다. 운영 HOLD 해소에 필요한 native qualification·권한/지원 범위·trusted 공급/derivative build binding과 실제 관련 검증은 별도 후속이다. 이 리뷰로 실제 생성/namespace qualification·전체15 구현 적격성·startup/제품 완료를 활성화하지 않는다.

Phase3 BLOCKED/E7 UNKNOWN/D1 terminal/actual02 NOT_AUTHORIZED/역사 UNKNOWN·소진 권한을 보존한다. 전달/PM 채택/후속 착수/실제 완료는 구분한다.
