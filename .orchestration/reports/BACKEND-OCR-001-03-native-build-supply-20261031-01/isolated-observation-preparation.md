# BACKEND-OCR-001 /03 — startup P2 최소 교정 준비

**PREPARATION_ONLY / NOT_RUN.** PM의 이번 지시는 소스·plan 준비만이다. 기존 GET1 소진, old observer/plan/receipt, startup P2 UNVERIFIED를 그대로 보존했다. Product/shared/policy 수정0. Requested sol/high, actual unverified.

별도 고정본 observe-package-isolated.py는 기존 observer의 plan/output 이름을 분리하고, import sys 직후 isolated/no_site/ignore_environment/dont_write_bytecode/safe_path를 검사해 충족하지 않으면 다른 observer imports 전에 중단한다. 결과에도 다섯 flag를 기록한다. ZIP/path/암호화·비정규·중복 검사,10000 entries/expanded128MiB/header4MiB/lib8MiB/실제 read 상한, exact OPC root metadata 예외와 선택 멤버/버전/hash/DLL 비교 로직은 변경하지 않았다. 새 parser/helper/framework가 아니다.

정확 child argv(cwd C:/Dev/qa-visual-automation):

```
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/observe-package-isolated.py
```

새 wrapper run-static-observation-isolated.ps1는 기존 capture wrapper의 plan/run 경로와 console marker만 분리한 고정본이다. isolated-observation-plan.json SHA **e6f898e864a26f62c588f73838e7799f4ae2055678b84f14e401556c7345e138**에 입력핀/정확argv와 다음 경로를 고정했다. Child PID+wrapper PID/실제 WaitForExit/stdout·stderr drain/terminal exit/post fixed-input pins 절차를 유지한다.

- 새 capture: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/static-observation-isolated-execution-1
- 새 receipt: 같은 own folder의 static-member-observations-isolated.json (CreateNew)
- 입력: 같은 python.3.12.10.nupkg14515433/SHA0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8 및 기존 공개SHA512. GET추가0. 이전 원본/기록과 current product source/interpreter/pyvenv/runtime basis를 핀했다.

**검토할 import 경계.** 표준 라이브러리와 고정 local desktop/bootstrap/build_bootstrap.py(SHA2ec95bf63761b907a89fac029abff512b1213322893a94a9182f2eb75d6290f6) 전체 모듈 import 하나를 유지한다. 이는 read_local/no_reparse, require, checked_zip, relative, read_json, canonical 재사용용이다. Source-hash 대조와 socket/ctypes/subprocess/os.system guards 뒤 고정 spec path로 import하므로08은 해당 top-level 실행 경계를 직접 검토할 수 있다. Builder의 imports는 stdlib이며 main()은 __main__ guard 안에 있다. import 뒤 prepare/pin_host/collect/output/authenticode/native_build_inputs/expected_build_lock/load_build_lock를 금지한다. 공급 archive/code/props는 module search/import 경로에 넣지 않는다.

**실행0 / 다음:** Python/observer/wrapper 실행·실제 새 ZIP 관측·pytest·GET·설치/native/build0. 소스의 텍스트 delta·입력 해시만 확인했다. 이번에 실행 디렉터리/receipt는 생성하지 않았다.08 독립검토 후 PM이 정확 아래 caller 활성화를 결정해야 하며, 현재 권한은 준비뿐이다:

```
C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe -NoLogo -NoProfile -NonInteractive -File C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/run-static-observation-isolated.ps1 -PlanSha256 e6f898e864a26f62c588f73838e7799f4ae2055678b84f14e401556c7345e138
```

-I/-S는 Python 초기 경로·환경/site hook 격리의 제어다. 전체 OS 무효과나 공급 신뢰/서명/COFF ABI/closure/native qualification을 보증하지 않는다. P2의 실제 해소·관측 수락은 아직 주장하지 않는다. UNCONFIGURED/UNKNOWN/operational HOLD와 역사 grants/noReset을 유지한다. PM01a06f36-8c18-7e01-8783-34f726415b9b에08 검토 연결을 요청한다.
