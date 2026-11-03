# PRE_CREATE fixed fake — 실행 전 위험 검토

2026-10-30. **ACCEPTED_FIXED_FAKE_EXECUTION_BOUNDARY_WITH_CONDITIONS**, 새 소스 수정 차단0. 기존08/상/requested gpt-6.1-sol/high/actual unverified. root/cwd C:/Dev/qa-visual-automation/live AGENTS4ef46366… 유지. 아래 고정 조건으로 PM이05의 새1회만 별도 활성화할 수 있다. **현재 실행 NOT_ACTIVATED/NOT_RUN**. 전체 구현 수락·시험 결과 검토는 실제 결과 후 한 묶음으로 남긴다. UI EPERM 차단을 이 독립 fake의 차단이나 우회 근거로 쓰지 않는다.

## 실행 효과의 한정

owner handoff 전체와 test의 loader/fixture/kernel/claim/경계 시험 및 entry의 효과 전달·native 기본 경로를 정적으로 읽었다. mapping r1 수락을 재사용했고 완료 명세나 전체 구현을 재리뷰하지 않았다.

- test module의 import는 builtins/hashlib/json/pathlib/types/pytest다. 모듈 초기화에 native 라이브러리·프로세스 생성은 없다. `_load`는 fixture에서 정확 entry/guard/binding/supervisor4개 소스 bytes를 읽고 Python의 실제 compile/exec로 제한 namespace에 정의한다. 이것은 후속 시험 실행의 일부이며 이번 reviewer는 compile/import를 실행하지 않았다. worker package/__init__는 거치지 않는다.
- namespace는 builtin dict의 **사본**을 써서 source의 open/input/exec/eval/compile/breakpoint를 recording tripwire로 바꾸고 import는 json만 허용한다. 실제 native factories/old orchestrators도 tripwire다. 전역 builtins나 installed package를 패치하지 않는다. 세 dependency source는 loader 안에서도 길이/hash를 확인하며 entry/test는 실행 전 외부 고정 핀을 확인해야 한다.
- `_FFI`는 Python class/buffer 모형, `_Kernel`은 in-memory records/handles·고정 메서드다. CreateFileW/ReadFile/CreateProcessW/Job/취소/close라는 이름은 실제 OS 호출이 아니다. claim store에는 실제 os가 아니라 `_ClaimOS` dict 포트만 공급한다. Path.read_bytes의 실제 대상은 위4개 소스뿐이고 launcher/cfg/lock/manifest의 내용은 fixture bytes다. fake literal 경로를 실제로 읽지 않는다.
- forbidden 호출과 kernel assertion violation을 기록해 fixture teardown에서 확인한다. source가 예외를 잡아도 이를 성공으로 숨기지 않도록 돼 있다. default `collect`는 서비스를 보지 않고 NOT_READY/current UNKNOWN/CreateProcess0을 반환한다. `collect_fake`는 명시 fake services와 fake provenance로 분리하며 real/live/action flags false를 검사한다. 이것은 hostile-code sandbox/현재 native 보증이 아니다.
- lock/manifest의 특정 fixture bytes를 기대 digest로 매핑하는 `_hash/_Digest`는 **명시적 가짜 hash-port**다. real SHA preimage 검증을 했다고 볼 수 없지만 파일/네트워크/실제 provider로 fallback하는 경로는 없다. 해당 가짜 digest가 실제 효과를 허용하는 장치는 아니며 positive PLAN도 fake 모델의 consistency 결과뿐이다.

`pyproject.toml`의 pytest 설정은 testpaths뿐이다. 다른 named config pytest.ini/.pytest.ini/tox.ini/setup.cfg 및 tests/__init__.py·tests/ocr/__init__.py는 부재다. 제안4개 환경값과 -B/no:cacheprovider/--noconftest가 third-party plugin autoload·env addopts/plugin·bytecode/cache·conftest 경로를 제한한다. 실제 pytest/stdlib/테스트 loader의 정상 파일 읽기와 XML/stdout/stderr 쓰기는 남으므로 ‘시험 전체 실제 파일 효과0’이라고 표현하면 안 된다.

19개 test 함수는 텍스트로 확인했으나 parametrized60은 정적 예상일 뿐 **미수집**이다. 수집 수·PASS·skip/error/실제 시간은 실행 후 raw/XML만으로 판정한다.

## PM의 정확1회 활성화 조건

```text
cwd C:/Dev/qa-visual-automation
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_native_entry.py --junitxml=.orchestration/reports/OCR-001-05-precreate-native-entry-source-20261030-01/pytest-01.xml
```

명령 프로세스에서만 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='', PYTEST_PLUGINS=''를 지정한다. 영구 환경·pool/runtime/config 변경은 없다. 상위20초 runner는 source의 가짜5000ms clock과 별개다.

1. 실행 직전 아래 entry/test/accepted3source·pyproject 핀과 정확 cwd/환경4개/argv를 확인한다. drift면 중단하고 source/history를 자동 수리하지 않는다. 05 writer를 정지 경계에 두고 검사 중 수정·중복 실행을 막는다.
2. evidence directory는 현재 부재다. PM 범위로 이 정확 폴더와 pytest-01.xml/stdout-01.txt/stderr-01.txt/새 receipt·pin 자료만 생성하도록 고정한다. 부모 nonreparse와 기존 동일 산출물 부재를 실행 직전 확인해 덮어쓰지 않는다. 실제 claim/모델/cache/native content를 위한 디렉터리 생성은 허용하지 않는다.
3. 정확 interpreter를 **Hidden/PassThru/명시 WorkingDirectory/root** 및 위 stdout/stderr 경로로 시작하고 반환된 자기 Process 객체를 보존한다. 최대20초 wait 관측 후 HasExited/ExitCode·UTC 시작/종료·소유 PID/출력·XML·전후 핀을 기록한다. PID 검색/다른 프로세스 채택/kill은 포함하지 않는다.
4. 20초는 관측 한도이며 timeout이 프로세스를 종료시킨다는 보장이 아니다. 종료 미확인이면 UNKNOWN/pending과 소유 객체를 보존하고 재실행·중첩·임의 kill을 하지 않는다. 시작 거부나 실제 권한 실패도 그대로 중단/no bypass다. exit0+완결 결과가 확인되기 전 PASS 금지. 출력 파일의 실제 크기/hash도 기록하되 redirect 자체가 hard disk-output cap이라고 주장하지 않는다.
5. 이번 활성화는1회만이다. 첫 충분한 PASS에서 종료, FAIL도 그대로 보존한다. 최대2라는 일반 상한이 자동 두 번째 권한은 아니다. 실제 수정·첫 종료·동일 목적을 바탕으로 필요한 잔여만 PM이 판단한다. 완료 suite·별도 probe·native 실행은 추가하지 않는다.

Hidden20s runner의 기법은 재사용할 수 있으나 구체 argv/env/cwd/output/종료 처리까지 PM 활성화에 고정해야 한다. 이를 새 일반 실행기 설계나 추가 host 조사로 확대할 필요는 없다.

## interpreter 현재 pin의 필요성

이 **정적 fake 실행 위험 검토를 위해 현재 interpreter content SHA를 새로 읽을 필요는 없다**. 검토의 근거는 고정 시험/source/config와 명시 fake 포트의 실제 효과 경계다. 같은 프로젝트 interpreter의 과거 성공은 실행 방법의 역사적 참고로만 재사용하고 현재 bytes·가용성·20초 종료·새60case PASS로 치환하지 않는다.

실제 승인 대상은 위 exact interpreter path/argv를 사용한 새 실행이다. 현재 binary content pin은 이번 미확인으로 기록해도 이 source/fake 경계 수락과 모순되지 않는다. interpreter 자체를 현재 byte-authenticated/격리 sandbox라고 주장하려는 별도 목표라면 새 exact 필요성을 판단해야 하며, 이번에는 그 목표를 만들지 않는다. native4content/pyvenv.cfg/모델 또는 포괄 startup/host inventory를 추가 요구하지 않는다.

## 정확 입력과 NOT_RUN

아래8개 bytes/hash/fullancestor nonreparse MATCH. 경로 기준 C:/Dev/qa-visual-automation.

|파일|Bytes|SHA256|
|---|---:|---|
|.orchestration/handoffs/OCR-001-05-precreate-native-entry-source-20261030-01.md|8551|c3b5ced8a74b9bd1eff6f5316c3376775f9ab5bb034d84a86d37882382b0001e|
|worker/ocr/preparation_native_entry.py|48646|f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e|
|tests/ocr/test_preparation_native_entry.py|44593|457ae0ff277a9ec54d2a2702f2d116abee99db304cf46368278992430783ae12|
|worker/ocr/preparation_guard.py|20910|18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294|
|worker/ocr/preparation_windows_binding.py|27063|9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be|
|worker/ocr/preparation_probe_supervisor.py|31356|06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728|
|pyproject.toml|1064|55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57|
|AGENTS.md|29346|4ef46366c50c315319ec19c73a54951bc04db326f416f8531631ceedeb6f1e80|

Reviewer 실제 작업은 named MD/source/config 정적 읽기·hash/파일 부재 확인과 own NEW MD뿐이다. 잘린 합친 표시의 효과·시험 경계는 좁혀 읽었다. pytest/import/AST/compile/collection/runtime/probe/native/launcher content/denied model/DB/host/설치/삭제/ACL/push0. source/shared/history 수정0, 새 helper/chat0. actual02 미승인/Phase3/역사 UNKNOWN·소진 권한 유지.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b가 위 조건의05 exact1회를 활성화할 수 있다. 실행 후 source+fake 결과 독립 검토에서 기능 오류·coverage·실제 수집/결과를 함께 판단한다. 이번 사전 gate는 그 후속 수락을 대신하지 않는다.
