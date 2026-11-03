# BACKEND-OCR-001 /03 CURRENT14 — Reviewer08 독립 소스 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
최상/requested gpt-6.1-sol/xhigh; actual unverified. Branch/commit null/null.

**CHANGES_REQUESTED_CURRENT14_NATIVE_HASH_LIFETIME_ONLY / 필수 R1 한 건.**

고정14파일의 실제 소스를 분할 독립 검토했다. Addon의 CNG hash backing buffer 파괴 순서에 구체적인 수명 결함이 있다. 그 밖의 확인 범위에서 추가 확정 소스 결함은 없지만 실제 TUF/crypto·native compile/ABI/Win32 동작·프로세스 종료·설치/제품 자격은 수락하지 않는다. Full15 source batch와 전체 B/A/M 경로는 PARTIAL이다. Fresh-seed S1은 이 검토와 별개이며 재검토하지 않았다.

## 고정 입력과 핀

다음 두 입력을 strict UTF-8 전체 읽기, 조상 non-reparse·hash로 확인했다.

| 입력(.orchestration/ 기준) | bytes / SHA256 |
| --- | --- |
| handoffs/BACKEND-OCR-001-03-desktop-closed-startup-source-20261031-01.md | 6541 / 711fdd52a92f498b6cf4ef57d237c001652e6d0be3a3fb274fc649b88b447a21 |
| reports/BACKEND-OCR-001-03-desktop-source-parse-20261031-01.json | 4526 / 5d5a30fe4cb911da9841d4bc80501c583bb64f272b597ef54f58066ac8480343 |

아래14파일은 실제 읽은 bytes의 SHA256/length를 고정 입력과 비교했다. 최종 메타데이터 재확인도 모두 일치하여 mutable로 판정을 보류한 파일은 없다. 향후 fresh body나 수정본이 바뀌면 이 핀의 확인 결과를 새 버전에 소급하지 않는다.

| File | bytes | SHA256 |
| --- | ---: | --- |
| backend/desktop/__init__.py | 77 | 659f34dfdd3c788a14056f1183fa93bf2de1b49f34c3eadd64eae3a62d9ef2c2 |
| backend/desktop/bootstrap.py | 2592 | 92c6a79dc8ce5916a7d7e7dcd2398e8231cfbfd3bb548b41067e31c68c76bff9 |
| backend/desktop/coordinator.py | 6494 | c5613a4f2303e5573d14c5788b15cd3bced0b6cd1e51919176b2d224f70ac87b |
| backend/desktop/launch_plan.py | 2058 | 4f41f319ce44a5af0a79a27faf4f5ceb0a49e71ca6cbfbebc26f346a578094fa |
| backend/desktop/windows_owner.py | 70750 | a36ac400991985eb10d764c6bba60a1b9d36dac51aa158903fc108f5986a7d27 |
| backend/desktop/startup_channel.py | 19438 | 8a12c82780727cae48a834c567159a869766b25d7d07a35c315750bebcfc48dd |
| backend/desktop/api_supervisor.py | 3033 | 0af82f51a3cabe64dc10f2a2e5b0983ab5fe269c4dcf641f2a3d9b6b2cd6756b |
| backend/desktop/installed_verifier.py | 35384 | 0459733a34912fc1489a3908f4873d354496d303c33d21c0878128e1eeda6dd7 |
| desktop/native/b_startup_peer_win.cc | 49011 | e82c164d9251bd5651c10c87442c3ec2220a0b7e270a061449ef64854d5fe518 |
| desktop/native/binding.gyp | 884 | 4919cd7d2c67cb68e7c36d6cdb9e8079ceb835f36867c39854bf97e1236067f4 |
| desktop/bootstrap/b_host_win.cc | 62009 | a13b8dbfc8788b788f44a28e62e7ee99c077b4ec82ffc228eddc7bd249799ce9 |
| desktop/bootstrap/build_bootstrap.py | 27722 | ccb7069d11978ddd6037a4e17c6f4423dbf1a9f033258c62dee09f0db9d3456e |
| desktop/bootstrap/verification-lock.json | 10152 | 73021aaa1dbed8a68ea1c4836965bb7abcdfd3236e666e72bf77fff8e42f4e4d |
| tests/backend/test_desktop_bootstrap_entry.py | 23221 | d512ba0fa6e818a79f01e5417ce9035589e148f208a0abce319697df61578812 |

provision_control.py는 checkpoint에서 미구현으로 기록됐으며 이번14파일에 포함되지 않는다. Fresh/S1 후속 body의 완료 판정은 하지 않았다.

## R1 — HashImage backing buffer를 hash handle보다 오래 유지할 것

**P1 / owner03 / desktop/native/b_startup_peer_win.cc:239–258, 핵심246–247행.**

HashImage는239–242행에서 destructor가 BCryptDestroyHash→BCryptCloseAlgorithmProvider를 호출하는 local Hash를 선언한 뒤,246행에서 vector object를 선언한다.247행은 object.data()를 BCryptCreateHash의 pbHashObject로 전달한다.

정상 return과 예외 unwind에서 local 변수는 역순으로 파괴된다. 따라서 vector의 backing storage가 먼저 해제되고, 그 뒤 Hash destructor가 BCryptDestroyHash를 호출한다. CNG hash object buffer는 hash 파괴까지 살아 있어야 하므로 이 순서는 수명 계약을 위반한다. B image를 검증하는 정상 OpenPeer 경로에서도 실행되는 코드이며, 내부 API의 임의 오용을 가정한 지적이 아니다. Native 실행으로 heap fault를 관측했다는 결과는 아니다.

최소 수정은 buffer를 Hash의 member로 소유하여 destructor 본문에서 hash를 파괴한 뒤 member가 해제되도록 하거나, vector를 Hash보다 먼저 선언해 필요한 크기로 resize하는 것이다. 정상/실패/예외 경로 모두 BCryptDestroyHash가 buffer 해제보다 먼저, algorithm provider close가 hash 파괴보다 나중이어야 한다. Reviewer가 제품을 수정하거나 native 시험을 실행하지는 않는다.03의 해당 delta와 필요한 한정 검증을 후속 확인하면 되며 전체14 재감사나 완료 시험 반복은 불필요하다.

## 분할 검토와 통합

승인된 범위에서 readonly·독립 파일 영역으로 분할했다. 각 worker는 sol/xhigh를 요청했고 actual unverified이며 변경·실행은0이다. 모두 완료 후 close했다. Parent08만 이 신규 handoff를 작성한다.

| 담당 | 독립 범위 | agent ID |
| --- | --- | --- |
| Parent08 | package/bootstrap/coordinator/launch plan/channel/A registry 및 test의7파일 | 현재08 |
| Harvey | windows_owner.py | 01a18fcc-78ce-7470-abff-0e1bb275d308 |
| Rawls | M addon/binding.gyp | 01a18fcc-7960-78e1-a175-90e35b0fd564 |
| Godel | native B host/build/verification-lock | 01a18fcc-79f4-73f2-9ccc-7693883df6c3 |
| Heisenberg | installed_verifier.py | 01a18fcc-7a88-78a0-878e-1733d8925088 |

Parent는 통합에 필요한 finding/ABI/호출 부분만 추가 대조했다.03 자체의 선행 Bernoulli 검토를 독립 채택의 대용으로 사용하지 않았다.

**B/A entry와 기존 두 P1 수정 분기.** effect-free package→built-in evidence origin/consume→B/A role 선택→실 verifier/WindowsOwner/ChannelFactory로 연결된다. B는 locked-current 재검증·고정 plan 뒤 epoch/launch intent, 두 child suspended 생성·등록, resume, 공유5s handshake/context/ACK로 진행한다. A는 native 자기 process facts와 B image를 대조하고 private registry/ACK 뒤 revoke를 기다린다. A cleanup 예외는 endpoint/registry를 recovery에 강하게 보유한다. GetOverlappedResult의 비종료 관측 실패는 pending OVERLAPPED/buffer를 해제하지 않고 close/drain에서도 완료로 오인하지 않는다. 선행 두 P1의 변경 분기는 실제 소스로 독립 확인했다. 관련 fixture도 해당 actual body를 호출하지만 NOT_RUN이다.

**Owner·epoch·Job.** 기존 root/ancestor의 identity/reparse/NTFS와 보호 handle, exclusive lock/journal 및 두4096-byte record가 연결된다. 최대2 child의 intent/register/resume, 제한된 B query/synchronize handle만의 상속, 원 process handle/PID/creation과 Job ACTIVE_PROCESS_ZERO/active0에 의한 종료 관측이 있다. ACK로 보호를 해제하지 않는다. 실패 시 recovery 보유, native token을 원본보다 먼저 해제하고 SELF는 일반 cleanup에서 닫지 않는 경로에 추가 확정 finding은 없다. 실제 Windows containment/durability의 증거는 아니다.

**Python→native tail ABI와 순서.** stage_session_tail(journal_handle,offset,closed_record,root_lock_handle,owned_process_handles,job_handle,original_handles,outcome_exit_code)의8인자, offset0/4096·bytes4096·outcome0/75가 일치한다. WINAPI keeper export와 lease1SELF/2SESSION/3CHILD, quiescence bits1IO/2workers/4finalized도 같다. Journal header72bytes, seq@16/epoch@24/root@32/launch@48/state@64/count@68, child48bytes×2@72/120·SHA@4064가 일치한다.

Stage는 intent와 raw handle을 native로 복제·보유하며 실패 시 recovery_hold+예외를 전달한다. 이는 owner가 stage 반환값을 검사하지 않는 계약과 맞는다.72인데 stage가 없거나 stage가 있는데72 이외 결과면 hold한다. 실제 finalizer bit가 false인 completion은72 handoff로 가고, Py_FinalizeEx 후에만 native가 journal/intent·positive exit/Job/work를 재확인한다. 그 뒤 CLOSED write→flush→readback→child/session 참조 해제→root guard LAST를 수행한다. Post-finalize 호출 경로에는 Python callback이 없고 Bself 보호는 OS exit까지 남기는 구조다. UNKNOWN은 필요한 native/root 참조를 유지한다. 실제 동작이나 B 사망 뒤 보호를 증명한 결과는 아니다.

**M native와04 계약.** Sole openBStartupDelivery,4-token locator,8 delivery methods, static/server/self facts와 closeAndDrain의 DRAINED|UNKNOWN은04의 고정 계약과 맞는다. Factory 실패는 worker/drain을 관측한 경우만 reject하며 미완료라면 inactive delivery 또는 pending Promise와 native 참조를 남기는 분기가 있다.04는 delivery 취득 뒤 isActive를 확인하고, ACK 뒤 보유·loss→drain·DRAINED 후에만 app.exit를 요청한다. 실제 native factory partial cleanup/IO/inactive ordering/OS exit는 미검증이며04의53PASS로 대체하지 않는다.

**Verifier와 crypto fixture.** Production API는 native evidence만 받고 built-in module/function 출처와 native validate_evidence를 거친다. CLI/env로 policy/clock/reader/observer를 선택하는 경로는 없다. Fixture seam은 동일 _verify_cached_current를 호출하며 공개 RFC8032 seed로 서명한 실제 Ed25519 chain과5 artifact bytes를 전달한다. Production에 test policy dict를 전달하는 거절 fixture도 있다. Native evidence와 sealed policy는 TCB이며 seam 자체가 실제 서명·runtime·host 자격을 발행하지 않는다.

Tamper fixture는 targets bytes를 변경하고 high-water hash를 유지하므로 hash 검사에서 먼저 거절될 수 있다. 이를 잘못된 서명 자체의 독립 거절 증거로 확대하지 않는다. 양성 crypto 성공도 아직 NOT_RUN이다.

## 확정 결함으로 채택하지 않은 후보와 미검증 항목

- Native Facts getter는 inactive delivery에서도 호출할 수 있지만 현재04는 listener/active guard를 먼저 통과하고, 정상 open은 facts 기록 완료 뒤 반환한다. 초기 분할 검토의 getter 경합 후보는 이 실제 consumer에서 도달하지 않아 철회했다.
- Native tail의 원본 handle 번호 재사용·서로 다른 Job/port 혼합 후보는 현 OwnerLease의 단일 handoff·검사된 Job 배정·stage 뒤 원본 보유·no __del__/자동 close 조건에서 실제 실패 경로가 확인되지 않아 P1에서 제외했다. 신뢰한 내부 caller의 임의 오용을 현 소스 결함으로 대체하지 않는다. 독립 native identity/Job/port 보장을 실행 확인했다는 주장도 아니다.
- installed_verifier.py:491의 TrustedMetadataSet.update_targets 호출과 pin python-tuf6.0.0 API의 적합성은 미확인이다. 정확한 pin의 API 자료/의존 실체를 이번에 읽지 않았으므로 메서드 부재나 다른 API로의 수정을 확정 finding으로 채택하지 않는다. 의존이 제공되면 실제 body/fixture 검증 전 API 적합성을 확인해야 한다. C++ compile/ABI/toolchain도 미실행이며 별도의 명백한 compile error는 확정하지 않았다.
- Build는 sealed source/runtime manifest/resources101–103, isolated/no site/env/CWD import, B 확정 뒤 addon pins와 M/helper closure를 연결하는 body를 가진다. 그러나 verification-lock은 PARTIAL_UNRESOLVED_NOT_BUILDABLE이며 runtime/import closure·toolchain/서명·전개 파일은 미적격이다. 공개 공급 artifact의 metadata/pin만으로 실제 runtime을 적격 처리하지 않는다. UNCONFIGURED policy/anchor/custodian는 실제 build/launch를 허용하지 않는다.

## 기록된 검사와 NOT_RUN

고정 parse record의 명령은 project .venv/python -B -c이며 실제 줄바꿈17개가 있는 script를 보존한다. Python10개를 ast.parse, JSON2개를 json.loads, gyp1개를 literal_eval한다. JSON에는 PM policy가 포함되고14 source의 C++2개는 parse하지 않았다. 기록 actual_result는 SOURCE_PARSE_OK/terminal exit0/raw608ef1/source_parse_consumed1/product_imports0/native_execution0이다. 이 한정 syntax 결과만 접수했으며 reviewer는 재실행하지 않았다. C++/TUF/기능 PASS가 아니다.

기존 지정 pytest는 cwd C:/Dev/qa-visual-automation에서 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_bootstrap_entry.py --tb=short, plugin/bytecode off·addons/plugins empty 계약이다. Checkpoint는 tuf6.0.0/securesystemslib1.3.1/cryptography46.0.3/cffi2.0.0/pycparser2.23/urllib3 2.6.3의6 dependency metadata 부재로 NOT_RUN/소비0을 기록한다. 이번에 새 dependency 조사·설치·import·시험은 하지 않았으며, 저장된 부재 기록을 현재 환경 전체 재감사로 표시하지 않는다.

Test source는 실제 entry/coordinator/channel/A registry와 공통 verifier body에 연결된다. Fake OS의 순서·보유 fixture는 실제 Windows keeper/Job/IO/exit를 입증하지 않는다.04 저장53PASS/typecheck는 앞선 별도 한정 리뷰이며03 미실행 pytest에 재사용하지 않는다. 지정 pytest/crypto fixture/native compile/load/실제 B/A/M/DB/HTTP/provision/install은 모두 NOT_RUN이다.

## 변경과 후속

Writer 변경은 이 own NEW handoff1건뿐이다. 제품/shared/03source/config/Git 변경0, 실행/import/tests/syntax parser/native build/DB/network/runtime/host 조사/install/ACL/delete0이다. Readonly source/고정 증거 확인과 이 문서 작성·strict UTF-8 전체 재독/non-reparse/hash 확인만 수행했다. 실제 실행 시험은 NOT_RUN이다.

PM→03의 R1 국소 수정→해당 변경분 독립 확인을 권고한다. Fresh seed/S1 후속은 별도 delta로 합류하고 원14를 무변경 재감사하지 않는다. 다른13파일의 확인 범위는 재사용할 수 있으나 full source/실행/제품 완료를 채택하지 않는다. Phase3 BLOCKED/E7 UNKNOWN/D1 terminal/actual02 NOT_AUTHORIZED/역사 UNKNOWN·소진 권한을 보존하며 전달/수정 착수/채택/완료를 구분한다.
