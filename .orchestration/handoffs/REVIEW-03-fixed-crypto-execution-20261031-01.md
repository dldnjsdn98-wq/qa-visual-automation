# 03 fixed crypto execution — Reviewer08 최소 경로 독립 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**ACCEPTED_FIXED_CRYPTO_INITIAL_CHAIN_PREPARATION_ONLY / 필수 finding0.**

PM이 아래 고정 Initial 전체 chain을 단계별 성공 조건으로 한 번 활성화할 수 있는 실행 준비를 한정 수락한다. 이 문서는 실행 권한을 발급하지 않으며 reviewer의 download/install/실행/import/pytest는 모두0/NOT_RUN이다. Native 전체 qualification·derivative build 완성은 이 최소 crypto fixture 경로의 선행조건이 아니다.

## 실행에 사용할 정확 핀

기준 폴더: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01/.

| 파일 | bytes / SHA256 |
| --- | --- |
| execution-manifest.json | 5634 / f9b894276da1e50eef6e0c6e0dd708344dfc1b1a61aafb7051373cdb9a5b856d |
| run-fixed-crypto-test.ps1 | 22049 / d53806d0fe8c6c1c53ebd1d360e991623c36e73320c2ce82b93d15c77a3f1740 |
| execution-handoff.md | 5455 / da7e53637bbe5b48147eae26dbf2277fcf305626f2427c69f99ca79624ff9146 |
| source-binding.json | 4366 / d68680f80a5686915ebd3eb5b22d197c3b0687fae7bdf3da07d0e5887db3df3c |
| candidate-verification-lock.json | 11759 / ec7bc81ce61bf7ebedf711e78c87cbcb9a49f0769540ec1db44ed095e8b8ea5d |
| crypto-requirements.txt | 667 / e5d1ccb9609182ed54bd35d8b7ef63ee503bedd46f7c2e0b0687d2b7b73edb93 |
| base-pytest-metadata.json | 5537 / 04a5183ebcbbae75b2d5ee44ebc8039fb10128cef2d4e6d02ba65af823082b26 |
| dependency-plan.json | 16155 / 755db20e4f48fd69c3bca0fad057371f5f4646c71a38498400bafa6c4ee4f50d |

Manifest/handoff/wrapper를 전체 읽었다. 필요한 source-binding·candidate의 package 부분과 공급/metadata 참조만 대조했으며 기존 source 리뷰를 반복하지 않았다. Native candidate 전체 설계·build qualification은 검토 범위 밖이다.

Manifest artifact10, source-binding의 source15+extra6, base pytest/pip의 METADATA/RECORD14 등 지정45개 실제 파일 핀이 모두 일치한다. 프로젝트 경계·조상 non-reparse도 확인했다. Run-evidence/wheelhouse/crypto-target/pip-tmp/unused-pycache/wheel-metadata-audit.json은 현재 모두 absent다. 이는 본 batch의 출력 존재 확인이며 전체 host 프로세스 부재를 주장하는 조사는 아니다.

## 최소 공급·설치 경로

고정7개는 tuf6.0.0, securesystemslib1.3.1, cryptography46.0.3, cffi2.0.0, pycparser2.23, urllib3 2.6.3, rfc8785 0.1.4다. Requirements의 각 SHA256 하나가 candidate의 distribution/version/hash와 정확히 일치한다. Candidate는7개 wheel filename/length와 공개 PyPI metadata 출처를 고정한다. Cryptography의 cp311-abi3/win_amd64 및 cffi의 cp312/win_amd64와 universal wheel은 선택된 CPython3.12/Windows64 경로에 맞는다. 실제 wheel bytes는 아직 받지 않았다.

Download는 pinned interpreter의 pip로 고정 pypi.org/simple, require-hashes/only-binary/no-deps 및 CPython3.12/win_amd64/ABI 인수를 사용한다. Wheelhouse의 정확7 filename·각 length/hash를 확인하고, wheel audit가 tag/Requires-Python·METADATA/WHEEL·ZIP path/중복/symlink/크기·pth/pyc 및 활성 전이 의존성/extras를 검사한다. 외부 URL 의존성·미고정 의존성을 거절한다. Optimization guard가 assertion 검사보다 먼저 있고 wrapper도 optimize 환경값을 제거·실제 flags0을 확인한다.

Audit exit0와 실제 audit JSON의 hash/status AUDIT_PASS_NOT_INSTALL_AUTHORITY·packages7을 확인해야 다음 단계로 간다. 이 status 자체가 설치 권한은 아니며, 전체 성공 조건을 사전에 포함한 PM의 정확 Initial 활성화가 따로 필요하다. 단계마다 사용자나 PM 승인을 다시 요구하는 chain은 아니다.

설치는 같은 wheelhouse만 사용한 --no-index/--find-links/--require-hashes/--only-binary/--no-deps/--no-compile/--ignore-installed/--target이다. Target은 처음에는 absent인 이 보고 폴더의 crypto-target으로 한정되며 기존 .venv 전역 패키지를 교체·제거하지 않는다. Install 뒤 실제 target 파일 전체를 snapshot으로 고정하고 metadata/test 및 slot2 전에 같은 파일 집합/bytes를 다시 확인한다. Overlay metadata는7배포판의 버전·실제 target 위치를 확인한 뒤 기존 고정 pytest로 연결된다.

Wheel 내부 RECORD 각 항목을 별도 검증하는 audit는 아니다. 전체 wheel SHA256을 검증하고, 고정 pip로 설치한 target의 실제 bytes를 snapshot으로 묶는 경로다. Metadata preflight도 설치 bytes의 독립 공급 검증을 대신하지 않는다. 이 한계를 별도 residual로 남기며 현재 고정 공급/target 경로의 실행 불가나 중대한 공급 위험을 새로 확정하지 않았다.

## Wrapper·환경·종료·횟수 판단

Initial은 interpreter-1→download-1→wheel-audit-1→offline-install-1→overlay-metadata-1→pytest-1 순서이며 각 stage는1회다. 선행 stage의 실제 nonzero·pin/closure/audit 실패면 즉시 STOP한다. Interpreter guard는 프로젝트 .venv 경로의 CPython3.12.10/Windows64/optimize0을 실제로 확인한다. Base pytest/pip의 선택된 RECORD members 재검증도 첫 child 전에 수행한다. 저장된 과거 RECORD 검증 수치를 새 PASS로 대체하지 않는다.

Manifest/self/준비물/source/interpreter/base METADATA·RECORD/review 핀과 안전한 경로를 반복 확인한다. 외부 입력의 command string을 평가하지 않고 ProcessStartInfo.ArgumentList로 고정 executable/argv/cwd를 전달한다. Child-only 환경에서 plugins·bytecode·user site를 제한하고 optimize/home/inspect를 제거한다. PYTHONPATH overlay는 metadata/pytest에만 적용하며 TMP/TEMP는 소유 보고 폴더다. 존재하면 중단하는 cache prefix를 사용하고 부모 환경값을 출력하지 않는다.

Exclusive persistent lease와 CreateNew activation/stage/stream/terminal 경로가 횟수를 보존한다. Child는 직접 소유 Process로 WaitForExit하고 stdout/stderr의 async copy 완료·flush 뒤 실제 exit/stream hash를 기록한다. StartInfo는 shell 실행·visible window를 만들지 않는다. Timeout/kill/background·대체 runtime fallback은 없다. Child exit가 불명확하면 UNKNOWN_CHILD와 기존 intent/부분 기록을 보존하며 다시 실행하지 않는다. CallerCorrelationTag는 실제 tool session ID가 아니다.

SecondPytest는 같은 manifest/source/target에 대해 별도 새 PM 활성화가 있어야 한다. 첫 activation의 FAILED_STOP, 성공한 모든 dependency stage terminal, 첫 pytest의 확인된 nonzero terminal과 raw-stream pin, 불변 target snapshot이 필요하다. 첫 exit0나 UNKNOWN/미확인 종료/실패한 dependency 단계 뒤에는 slot2로 진행하지 않는다. 두 번째 slot도 한 번이며 download/install을 반복하지 않는다. 이번 수락은 slot2를 자동 활성화하지 않는다.

## PM이 실행 전에 채울 필수 값

기존 실측 PowerShell7 실행 파일은 C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe다. Cwd는 C:/Dev/qa-visual-automation이며 다음 모양을 사용한다.

    -NoLogo -NoProfile -NonInteractive -File <위 고정 wrapper 절대경로>
    -Mode Initial
    -ManifestSha256 f9b894276da1e50eef6e0c6e0dd708344dfc1b1a61aafb7051373cdb9a5b856d
    -ActivationId <새 정확 PM 활성화 ID>
    -ReviewEvidencePath C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-03-fixed-crypto-execution-20261031-01.md
    -ReviewSha256 <이 최종 리뷰의 외부 전달 SHA256>
    -CallerCorrelationTag <새 고유 caller correlation>

Manifest와 review의 hash는 외부에서 제공하며 자기참조를 넣지 않는다. ID/hash 인수만으로 사용자/제품/도구 승인을 인증한다고 주장하지 않는다. PM은 정확 Initial 전체 범위의 활성화를 먼저 기록하고 wrapper의 fresh-path/pin/RECORD 검사를 통과해야 한다. Drift·기존 evidence·실제 도구 차단이면 STOP하며 repair/reset·동일 차단 반복·권한 우회는 없다.

명령이 yield하면 caller가 그 실제 exec session을 보유·대기하고 새 Initial을 중복 호출하지 않는다. 실제 child terminal·UTC·raw stream·wrapper 결과·환경/핀 보존과 pytest passed/failed/skipped를 읽어 결과를 확인한다. Wrapper exit0은 제품 readiness나 시험 count PASS의 대용이 아니다. 실제 결과 뒤 필요한 한정 결과 검토로 다음 기존 구현을 연결하면 되며 추가 native 설계 문서 체인을 요구하지 않는다.

## 수행·후속

Parent08은 wrapper/guard/호출·횟수·상태를 검토했고, 기존 Helmholtz01a19007-cd07-7742-8418-7b49b28d2ca0(sol/high, actual unverified)을 dependency-plan/requirements/base metadata의 독립 readonly 부분에 재사용했다. Candidate package·requirements 대조와 wrapper audit 소비를 parent가 통합했다. 해당 worker는 완료 후 close했으며 중복 source 감사나 파일 변경은 없다.

현행 AGENTS41799/a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696의 짧은 개발 주기·최소 시험 우선·최대2/종료/UNKNOWN 보존 지침과 일치한다. 별도 native/build/DB/생성 권한을 활성화하지 않는다.11 발행은 이번 과업이 아니며 재검토하지 않았다.

Writer 변경은 이 own NEW handoff 한 파일뿐이다. 준비물/제품/shared 수정·download/HTTP/install/실행/import/pytest/nativebuild/runtime/DB/ACL/delete0, reviewer 시험은 NOT_RUN이다. 필수 finding은 없고 잔여 필수 조건은 위 새 PM 활성화·실행 직전 고정 검사·실제 session/terminal 보존 및 결과 판정뿐이다. 기존 source 리뷰를 재사용하며 역사 UNKNOWN·소진/Phase3/E7/D1/actual02 경계를 보존한다.
