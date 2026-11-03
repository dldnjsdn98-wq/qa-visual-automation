# 03 CPython members — 구현·실제18시험 한정 독립 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified.

**CHANGES_REQUESTED_CPYTHON_RUNTIME_SELECTION_GATE / 필수 finding1 (P2).**
공급 bytes·member 관측 및 기록된18PASS는 한정 수락한다. 새 runtime 선택 gate는 아래 최소 수정을 요청한다. 실제 build/native qualification을 이번 수정 조건으로 확대하지 않는다.

## 필수 finding

**[P2] 추가 CPython 선택 row가 정확 경로·module 검사를 통과하지 않고 남을 수 있다.**

대상 C:/Dev/qa-visual-automation/desktop/bootstrap/build_bootstrap.py:456–469.
456–458행은 CPython 선택 row의 member가 관측 목록에 속하는지만 확인한다. 459–469행은 각 관측값과 artifact/member/path/SHA/length가 정확히 일치하는 필수 row 하나를 찾아 그 row의 서명·PYD module을 검사한다. 모든 선택 row가 이 정확 비교에 소비됐는지는 검사하지 않는다.

소스 조건의 구체 반례: 정상31개 필수 선택 row를 유지하고, 관측 _ssl.pyd와 같은 artifact/member/SHA/length에 path=runtime/alias.pyd, module=alias 및 허용된 서명 방식의 row를 추가한다. 이 추가 row는 member 허용 검사에는 들어가지만 원래 runtime/_ssl.pyd row와 정확 일치하지 않아 후속 per-observation 검사에서 빠진다. collect:504–537의 경로·서명 방식·module 문법 조건도 이 별도 alias 경로 자체를 거부하지 않는다. 따라서 새 gate가 의도한 정확한 CPython 경로/module 선택을 모든 입력 row에 적용하지 못한다.

최소 수정: 해당 CPython artifact의 모든 선택 row를 관측 artifact/member/path/SHA/length와 일대일 대조하고, 각 PYD row의 module도 관측 basename과 대조한다. 정상 필수 row에 추가 alias row를 붙였을 때 거부하는 짧은 관련 회귀를 고정 수정본에 연결해야 한다. 이번 reviewer는 수정·시험을 실행하거나 새 실행 권한을 활성화하지 않았다.

이 반례는 source-level 판단이며 제품을 실행해 관측한 실패가 아니다. 현재 고정 candidate의 runtime_files=null, canonical basis binding 및 policy/closure gate는 그대로 차단하므로 이 반례로 실제 실행이 가능했다거나 HOLD가 해제됐다고 주장하지 않는다. 기록된18PASS를 소급 변경하지 않는다. 전체 native 설계 재검토 대신 이 새 함수의 좁은 선택 검증 결함만 수정하면 된다.

## 입력과 공급 관측

폴더 C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-cpython-members-20261031-01/.

| 입력 | bytes | SHA256 |
| --- | ---: | --- |
| handoff.md | 5366 | 9a8072344f25d0dbe33b8e5b1eff8105d7c54e081d59456668e6a61766cfe4cf |
| submission-manifest.json | 6221 | ebab11d0aff40fb7fccca41e9624cb189882d7a958d75b0a5d4aa4c57f207f63 |
| result.json | 6338 | 49ba08104fa19a6f2382ee466dea3fc130fe42c5b7eb71f6421a08f755817a80 |
| desktop/bootstrap/build_bootstrap.py (root 기준) | 48097 | 909312e5f4bf6bb6888f7730367cb5424b95c49fa5f5467b5713bc2a2b1367dd |
| tests/backend/test_desktop_builder_binding.py (root 기준) | 18658 | 814d1b5dd2abdbc8fbbf069a217b498511c94f748911803fff2617eeba924045 |

Candidate148387/2fed34ebdbe8457976b7b6ef89e6f6af32c1838825eb26b37e114c7c056c9b6e,
source-binding2926/ee4ec2b78752ddf424412bcaef72135980e023e4bbdcdec35d774a2d62ed816b,
plan11279/f8f96f9803b8dc4fbcdf8258adf61f732d7abbaab7b60bc06680a07480039e0e도 대조했다. 기존 package44/17/crypto67 및 capture 검토를 재사용했다.

download plan/intent/result/script 전체를 읽었다. PM의 이번 위임과 저장된 정확 수집 계획은 https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip 1회 GET을 가리킨다. Script는 고정 URL/출력·fresh CreateNew·조상 non-reparse·HTTP200·header/실제 length·SHA를 확인하고 body 쓰기를11133606 bytes로 제한한다. 90초 cancellation, redirect=false, 재시도 loop 없음, 부분 파일 보존/중단이다. 실제 저장 ZIP11133606/4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3가 일치한다.

수집 PID53436/result HTTP200/exit0, tool chunk3f186d는 pinned result와 제출 기록에 근거한다. Download terminal 시각은 2026-10-31T05:37:32.4324147+00:00이다. Reviewer는 재수집하지 않았다. Sigstore identity NOT_VERIFIED, publisher UNKNOWN을 유지한다.

기존 저장 ZIP을 별도 readonly stream으로 읽어 outer35와 nested599의 정확 이름 집합/길이/SHA를 모두 대조했고 차이0이다. Outer는 DLL8/PYD21/stdlib ZIP1/data1=runtime 후보31, python.exe/pythonw.exe/python312._pth/python.cat 제외4다. Nested는 pyc 이름589+ancillary10, uncompressed8899723 bytes이며 stdlib ZIP hash는 fb131c0ef7e35cc5250a74c8cd18744bf4115fb8163710711f3758d7df3d1f88이다. Pickle2/batch/확장자 없는 helper는 bytes 관측만 했고 unpickle/unmarshal/import/execute/extract하지 않았다.

## 나머지 구현 경계

cpython_members:379–445는 기존 package guard를 재사용하고 nested에도 raw/canonical path, case/prefix collision, member kind/크기·실제 bytes·선언 coverage 검사를 적용한다. EXE/startup/catalog 및 미분류 outer는 observation-only, nested member의 개별 outer runtime 선택은 거부한다. collect:474–476은 실제 mapping 검증과 새 선택 gate를 호출한다. 이 부분의 호출 연결 자체는 확인했으며 실제 collect/build는 NOT_RUN이다.

고정 이전 basis4f19a302894a3c9f4aeed13d5ce9f8979f85bbc7fbaa0953dc1af129b11870a8와 현재 candidate의 정적 구조 diff에서 CPython 관측 목록 외 변경은 현재 builder pin/길이·지정 provenance·UNKNOWN 설명뿐이다. 기존7 package mapping은 동일했다. Canonical 전체 bytes 비교/fixed path/no CLI-env override/no historical fallback을 유지하며 현재 candidate hash를 builder에 내장하지 않아 hash cycle이 없다. Source 일관성 규칙은 공급 서명·실행 권한 인증이 아니다. runtime_files=null, policy UNCONFIGURED 및 closure/toolchain/namespace UNKNOWN은 변하지 않았다.

Guarded materialization1은 pinned local builder로 새 candidate만 작성한 기록이다. Downloaded CPython/stdlib/PYD를 실행한 것이 아니다. 관련 materializer source/plan/result를 읽고 제품·network/native 효과 차단과 exclusive 새 출력 경계를 확인했다.

## 실제18시험과 사후 핀

정확 child는 프로젝트 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_builder_binding.py -k cpython --tb=short, cwd=root다. Raw116/6116519d0f920d3ebd393d96a067a9864ec678b0de18aa1631bdddde88ba3c7a는 “18 passed, 44 deselected in 6.60s”, stderr0/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855다. **18PASS/0FAIL/0SKIP/44deselected, attempt1**을 기록대로 수락한다. Deselected44는 이번 실행 PASS가 아니다.

Child25920 EXITED/exit0, terminal f7e7f20bc9f5a88943ad5288d526245ef155acb452f10b45d920351bce044133, post-check INPUT_AND_TARGET_PINS_UNCHANGED를 확인했다. Wrapper16108/exit0·session57187 최종959d54는 pinned result의 실행 기록에 근거하며 reviewer가 session을 재연하지 않았다. 충분 PASS로 기존 시험 사이클은 종료됐고 재시험0이다. 위 finding은 이18개에 없는 추가 alias-row 입력 경계다.

결과 *_utc의 +09:00은 terminal UTC와 같은 instant다. 정확 intent05:49:04.3689501, process05:49:04.4147560, child완료05:49:11.7189791, post05:49:18.3755388은 모두 2026-10-31 +00:00이며 KST14시대와 대응한다. post_completed_kst .0000000은 초 절삭이므로 정확14:49:18.3755388+09:00을 사용한다. 원본 수정·시험 반복 사유가 아니다.

독립 사후 대조: submission artifacts24, plan artifacts31, source12, raw2 일치. 기존 target297개 path/length/SHA/파일 집합 차이0, 검사 대상 non-reparse, 새 cache/stop/execution-2 absent다. Download/test PS parse error0. 기존 lease/CreateNew/WaitForExit/raw drain/child-only 환경·사후 guard는 유지됐으며 선택 base RECORD closure는 실행기 구현/기록에 한정하고 재실행하지 않았다.

## 수행·다음 행동

기존 Helmholtz01a19007-cd07-7742-8418-7b49b28d2ca0를 새 CPython 소스 경계에만 재사용했고 P2 finding을 parent가 해당 body/collect로 확인한 뒤 close했다. Parent08은 수집 계획/결과·basis diff·outer/nested bytes·18시험 증거/핀을 담당했다. 별도 품질 finding은 없다.

Own NEW 리뷰1개 외 reviewer/worker 제품 수정·download/install/extract/vendor 실행/Python/import/pytest/native/build/compiler/DB/ACL/delete0. Static ZIP stream은 저장 bytes 읽기이며 공급 실행이 아니다.

PM은 byte 관측·실제18PASS를 유지하고 기존03에게 위 gate의 최소 수정과 관련 짧은 회귀 준비를 연결하면 된다. 이 리뷰가 재실행·runtime 선택·서명/publisher 선택을 활성화하지 않는다. 기존 소진/실행 기록과 제품 readiness HOLD, Phase3 BLOCKED, E7 UNKNOWN, actual02 NOT_AUTHORIZED를 보존한다.

