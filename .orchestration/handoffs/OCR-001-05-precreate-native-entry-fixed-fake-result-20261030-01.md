# OCR-001 /05 — fixed fake01 result

2026-10-30 Asia/Seoul. 중/requested gpt-6.1-sol/medium, actual unverified. **READY_FOR_SOURCE_AND_RESULT_REVIEW — recorded fake only**. PM exact1회 활성화와08 risk9145/7e77f42946c348b3c5609e39076b4de940298e499e0f7b82012bbc4446baff2f 전체읽기/핀 확인 후 실행. 사전 gate는 전체 구현 수락이 아니다.

**실제 60 PASS / failure0 / error0 / skip0,19 groups,1.52s**. 원 stdout와 XML60 records를 대조했고19 source test 함수와 XML groups 일치. 소유 pytest PID51192, 반환 Process객체/handle 보유, HasExited/ExitCode0와 errornull을 관측했다. UTC2026-10-30T05:20:26.1472833Z–05:20:28.3334479Z(KST14:20:26–14:20:28).20초 관측 이내 정상 종료, timeout/kill/추가실행0. **이번 활성화1/1 소진; 자동2회 권한 없음.**

## 고정 실행·보존

cwd `C:/Dev/qa-visual-automation`. 정확 executable `.venv/Scripts/python.exe`, argv `-B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_native_entry.py --junitxml=.orchestration/reports/OCR-001-05-precreate-native-entry-source-20261030-01/pytest-01.xml`. 프로세스 env4개 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='', PYTEST_PLUGINS=''; 호출 후 기존 process env 복구. 옵션/설정/런타임 추가변경0.

Hidden/PassThru/명시 WorkingDirectory/stdout·stderr redirect, 자기 Process객체로 Wait-Process20s만 사용했다. PID 검색/다른프로세스 채택/중첩/임의종료0. interpreter **현재 binary content SHA UNKNOWN/미조회**이며 과거 PASS/pin을 현재 검증으로 사용하지 않았다. redirect의 hard disk-output cap을 주장하지 않는다.

증거 폴더 `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-precreate-native-entry-source-20261030-01/`: 부재/부모 full-ancestor nonreparse 확인 후 신규생성. 기존 산출물 덮어쓰기0. inputs-before/after, entry/test invocation snapshots, attempt01-start/attempt01, raw XML/stdout/stderr, artifacts01 및 verification01을 신규 보존했다. JSON은 CreateNew, snapshots는 overwrite=false. 소스 writer 정지 유지/수정0, exact8개 핀 before-after-live MATCH 및 두 snapshot 실제바이트 MATCH. snapshot/hash/XML 검증은 추가 behavioral invocation이 아니다.

|증거(위 폴더 기준)|Bytes|SHA256|
|---|---:|---|
|pytest-01.xml|10127|77b661a1ec3aa58d20bc0ce6ed40e4a2f12b16a7f578588130fba0efdef465fb|
|stdout-01.txt|101|d7e76d0f325f55f779ca22533e7e19b992fc9076cb4e37a20a1b8e95f14736d7|
|stderr-01.txt|0|e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855|
|attempt01.json|3275|43896c2ccb817f7eae00148780d9952f510b4151980c9171f8c7603906571237|
|artifacts01.json(원9개 pin)|1518|2ee10d84b57a57da5d0b3ab246dc43ddd04c921671748a240f2c5a2b58b9ea86|
|verification01.json|4057|2e6fd108680c24bfda6b56166869f34bab56104a93ea4c2a773d9274b4cc4a72|

실행 source `worker/ocr/preparation_native_entry.py`48646/f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e; test44593/457ae0ff277a9ec54d2a2702f2d116abee99db304cf46368278992430783ae12. 검토표의 기존3source/pyproject/AGENTS/원ownerhandoff까지8개 unchanged. 원 SOURCE+FAKE 준비 인계8551/c3b5ced8…는 수정하지 않았다.

## 결과 범위·다음

새4-source namespace loader의 compile/exec와 선택된 fake 사례는 **이번 승인 안에서 실제 실행**됐다. kernel/FFI/claim/contents는 인메모리 모델, forbidden/violation teardown 포함. 시험 loader/stdlib/pytest 정상 파일읽기와 XML/출력/receipt의 실제 파일쓰기는 있었다. 실제 test runner 프로세스1이며 **entry의 실제 Win32 provider/probe child0**, 모델·런처 content pin·DBhost/설치/ACL/삭제/push0. 모든 실제 파일효과0이라는 주장은 하지 않는다. 두 content digest는 명시 fake fixture이며 실제 payload/preimage/ABI/enforcement 검증이 아니다.

기본 native NOT_READY/current Runtime·quiescence·child termination UNKNOWN/live/actionfalse, 외부 실제packet/currentSystemRoot/currentpins/enforcement/제어면 reader 미연결은 그대로다. source기능·coverage의 최종 수락은 **08의 구현+실제결과 묶음 독립검토** 후 PM 채택 대상. 독립 전체수락/실제read/actual02/Phase3/fullQ0/productAC/역사UNKNOWN·소진권한 변경0. 이번 permission/환경오류0, 과거failed trial 재실행0, 새 helper/chat0. 다음 PM01a06f36-8c18-7e01-8783-34f726415b9b가 exactpins 접수→기존08 검토를 조율한다.05는 코드를 고치거나 두번째 실행을 하지 않는다. 전달/검토착수/완료/수락은 별도 기록한다.
