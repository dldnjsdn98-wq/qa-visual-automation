# Desktop B lifetime correction — Reviewer08 F1 한정 확인

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**ACCEPTED_F1_LIFETIME_CORRECTION_DESIGN_ONLY / 원 F1 CLOSED / 남은 필수 finding0.**

원 설계와 이번 delta를 함께 적용하면 F1의 ACK 이후 파일·slot 보호 수명 누락이 설계 범위에서 해소된다. 원 리뷰의 역사적 CHANGES_REQUESTED 기록은 수정하지 않는다. 구현·시험·Windows 보장 또는 제품 완료를 수락한 결과는 아니다.

## 고정 입력과 확인

| 입력(.orchestration/handoffs/ 기준) | bytes / SHA256 | 처리 |
| --- | --- | --- |
| ARCH-OCR-001-02-desktop-B-lifetime-correction-20261031-01.md | 7546 / f485bd787f78f0797c1c240c01c3605e36eab5cd8c457ad178d0e21c6ff56407 | 전체 읽기, PM pin 일치, strict UTF-8·전체 조상 non-reparse 확인 |
| REVIEW-desktop-B-boundary-20261031-01.md | 11151 / 92db9af9ada425b0c0fe815a98eca7dda2e0a5a58a3ab782d649718f17340350 | 기존 F1 요구와 수락 경계 전체 재독·hash 일치 |
| ARCH-OCR-001-02-desktop-B-boundary-20261031-01.md | 29459 / a1664f39d60071ca2065ed8d4ceee1e5e461485b6d8a26a835cd9cb325539f97 | 직전 전체 검토·최종 pin 확인을 재사용, 전체 trust/wire 재감사0 |

Live AGENTS는 38308/c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739로 직전 확인값과 일치한다. 다른 역할 소스·경로·채팅·환경을 조사하지 않았다.

## F1을 닫는 근거

- Delta §1은 03 B/windows_owner keeper를 보호 owner로 정하고, runtime/DLL/stdlib/archive/main/addon·slot/ancestor 보호와 고정 module search 제한을 관련 실행·접근 수명 전체에 적용한다. ACK/revoke/pipe close/cancel/GC는 해제 조건이 아니다. 04는 binding revoke와 자기 종료만 담당한다.
- Child closure와 B self closure를 분리했다. 공유 파일/ancestor는 child 참조만 줄일 수 있고, B 자신 또는 남은 감독 callback/finalizer의 접근 가능성이 있으면 실제 handle을 닫지 않는다. native keeper가 B self 보호를 Python 객체/GC 수명보다 길게, 실제 B process 종료 시 OS 정리까지 유지한다.
- Delta §2의 순서는 보호 유지 → inactive-first revoke/close → 원 owned A/M와 필요한 descendant의 positive exit·관련 overlapped completion/drain·worker 종료 → last-access/finalizer quiescence → journal CLOSED flush → child-only 보호 해제 → session root lock LAST → B self 보호를 유지한 native 종료 tail이다. CLOSED는 세션 종료 기록이며 B 자신의 positive exit를 선행 주장하지 않는다. Root 해제 후 root/child 재접근·새 spawn/publication도 금지한다.
- Exit/descendant/drain/finalizer/flush 중 하나라도 UNKNOWN이면 필요한 reference와 root lock을 B 생존 중 유지하고 RECOVERY_REQUIRED/relaunch0이다. Deadline을 조기 release로 바꾸지 않는다. B 사망 뒤 OS가 handle을 닫는 한계를 명시하며, lock 재획득으로 과거 작업 종료를 추정하지 않는다. 실제 Job/nested containment/B-death recovery는 별도 native gate로 남긴다.
- Delta §4의 후속 시험 assertion은 ACK 뒤 retained lease, 지연 exit/drain, UNKNOWN 조기해제0, 정상 quiescence/flush/child-only release/root LAST 및 B self 잔존을 직접 다룬다. Fake keeper의 production call-site 순서 증거와 실제 Windows 파일 보호·DLL load·containment 자격을 구분한다. 이번 시험은 전부 NOT_RUN이다.

이 보완으로 원 F1이 요구한 수명·owner·해제 순서·UNKNOWN 처리·후속 source 시험 경계가 명확해졌다. 추가 설계 문서 순환을 요구하는 필수 finding은 없다. 실제 구현이 이 순서를 지키는지는 후속 source/결과 독립 리뷰에서 확인한다.

## PM이 배정할 수 있는 정확 범위

설계 입력은 **고정 원안 + 이번 lifetime delta**의 결합이다. Lifetime 충돌에는 delta를 적용하고 나머지 trust/wire/실제 verifier·제품 경계는 원 리뷰를 유지한다. PM은 다음 기존 범위를 연결 구현과 짧은 관련 source 시험 묶음으로 채택·배정할 수 있다. 실제 활성화는 PM 책임이며 이 문서 자체는 활성화가 아니다.

| Owner | 변경 가능한 배정 후보: 원안 §3의 정확 경로 유지 |
| --- | --- |
| 03 기존10 | backend/desktop/__init__.py, bootstrap.py, coordinator.py, launch_plan.py, windows_owner.py, startup_channel.py, api_supervisor.py; desktop/native/b_startup_peer_win.cc, binding.gyp; tests/backend/test_desktop_bootstrap_entry.py |
| 03 추가5 | desktop/bootstrap/b_host_win.cc, build_bootstrap.py, verification-lock.json; backend/desktop/installed_verifier.py, provision_control.py |
| 04 기존9 | desktop/package.json, package-lock.json, tsconfig.json, scripts/build.mjs, main/index.ts, main/control-request-boundary.ts, preload/index.ts, preload/control-request-bridge.ts; frontend/tests/desktop-sender-binding.test.ts |
| PM public policy1 | desktop/bootstrap/trust-policy.json. 실제 release anchor/publisher/custodian 값을 임의 생성·확정하지 않음 |

위 표의 디렉터리 뒤 연속 파일명은 같은 디렉터리에 한정한다. 새 owner/경로/시험 family를 추가하지 않는다. 03 keeper와 native host의 수명 보완을 04 native delivery/binding loss/종료 연결과 함께 구현하고, 기존03/04 연결 시험에 delta §4 assertion을 포함하면 된다. 정확 실행 명령·수정본·횟수·소유 프로세스·종료 증거는 PM의 관련 시험 배정에서 고정하며 기존 완료 suite는 반복하지 않는다.

03의 실제 표준 TUF/API·crypto·CPython artifact pin과 production verifier body는 같은 source batch의 필수 입력이다. 미선정 dependency를 fake/all-deny verifier나 skip 결과로 대체해 완료하지 않는다. 현재 설치 가용성이나 실행 성공은 미확인이다. 유효한 test-only 암호 fixture와 production anchor override 차단을 실제 verifier body로 확인하되 fake OS 결과는 source 연결 증거에 한정한다.

Signer/root/publisher/custodian, 실제 signed installation, native toolchain/ABI/build·반입·provision·Win32 durability/containment와 제품 지원 플랫폼 결정은 미충족 상태를 유지한다. 이들을 source authoring 전체의 선행 완료 조건으로 확대하지 않으며, 소스 작성 가능을 실제 배포 build/설치/기동 허가로 확대하지도 않는다. Windows11 x64/local NTFS는 첫 진단 target 후보다. UI/API 없는 closed-startup/1은 private 등록·종료 단위이며 제품 완료가 아니다.

## 수행·한계·다음 owner

변경은 이 own NEW handoff 한 파일이다. 지정 입력 읽기·hash/strict UTF-8/non-reparse 확인 및 문서 작성·전체 재독·최종 hash 확인만 수행했다. 제품/shared/타 역할/config 수정0, runtime/native/host/DB/network/설치/ACL/삭제/시험0. 실제 실행 시험은 **NOT_RUN**이다. 과거 UNKNOWN·소진 권한은 보존한다. E7/D1 완료 조사·전체 trust/wire/경로 재감사0.

다음은 **PM의 기존03/04 연결 구현·짧은 관련 시험 배정**이다. F1을 이유로 추가 설계 문서 라운드를 요구하지 않는다. 이후 source/실행 결과의 독립 리뷰와 PM 채택은 별도다. Phase3 BLOCKED/E7 UNKNOWN/actual02 NOT_AUTHORIZED/D1 terminal UNKNOWN·NOT_READY는 그대로다. 전달 성공, 실제 착수 및 완료는 구분한다.
