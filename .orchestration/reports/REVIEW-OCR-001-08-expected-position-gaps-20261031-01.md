# OCR expected-position gaps — 독립 소스·저장 결과 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
Requested gpt-6.1-sol/high / actual unverified / branch·commit null/null.

**ACCEPTED_EXPECTED_POSITION_GAPS_SOURCE_AND_RECORDED_PURE_RESULTS / 필수 수정 0.**
비음수 expected position의 gap 보존 계약에 맞춘 입력 상한 두 곳의 제거와 해당 최종 버전의 기록된 집중 순수 시험13 PASS를 한정 수락한다. Backend/DB/Frontend 연결은 정적 source 검토다. native OCR·실DB/HTTP·전체 Phase3 수락이나 새로운 실행 활성화는 아니다.

## 완료한 검토의 재사용과 입력 pin

중단된 review turn01a18d60-9bc2-7823-9afc-4868102d669e에서 source/원 실행/18입력 pin 검토를 완료했고 최종 문서는 아직 저장하지 않은 상태였다. 이번 재개는 그 근거와 잠정 결론을 재사용하여 own 최종 pair만 완성한다. 이미 끝난 source/시험/원 출력 대조를 다시 실행하지 않았다. 재개 시 live AGENTS의 적용 부분과 PM-situation-edit-resume-20261031-01.md를 읽고 현재 두 목적 파일의 부재·조상 non-reparse를 확인했다.

| 입력/버전 — root 기준 | bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/OCR-001-05-expected-position-gaps-20261031-01.md | 5870 | 1d90cd236ac0bfec85ec8f6879091554fceba5126eed08ddd67b9f3c0620349b |
| .orchestration/handoffs/OCR-001-05-expected-position-gaps-20261031-01.md | 2203 | 1264adb51d963ff3439d841fd73a5c9fde95ff70b7fdb872ac7d3dc587ccdf90 |
| worker/ocr/schemas/v1/expected-snapshot.schema.json — 최종/실행본 | 1322 | c6e8259ae47dd7dc88b65b811ecdc97f6c2bce422bf0aa607371c0ae87dba05b |
| worker/verification/adapter.py — 최종/실행본 | 19271 | bf566a06cf277e17b5f2875ddec5992f35dcf00e477b04db008710e3acea7eae |
| tests/ocr/test_expected_position_gaps.py — 신규/실행본 | 5161 | e8f55e536b72bf0b594de5ce4981b7695e677e39aa5588647f31766068449b31 |
| before-00.snapshot — 원 schema | 1338 | 477d745b2003448ea4d67651b171e8de54891725d24f9fc095c094b0770adefa |
| before-01.snapshot — 원 adapter | 19296 | 0590d70344f3207c3c6fcd95e68d0f2b6011eaea274107579f305fc66ff39178 |

05 최종 pair를 whole-read했고 PM pin과 일치했다. evidence root는 .orchestration/reports/OCR-001-05-expected-position-gaps-20261031-01/이다. 위 before snapshots 및 이하 artifact는 이 폴더 기준이다. 중단 전 검토에서 source와 저장 자료의 경계·조상 non-reparse를 확인했다.

## 계약과 정확한 두 변경

docs/architecture/phase-3-ocr-contract.md:15의1000은 snapshot 항목 개수다. 같은 계약:185는 비음수 expected positions의 gaps가 유효하며 오름차순으로 정렬하되 재번호를 부여하지 않도록 한다. 계약 pin은56878 bytes /478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44다.

원 schema와 adapter는 단일 항목의 position1000도 maximum999로 거부하여 이 구분을 어겼다. 이는 원본 source로 확인한 결함이며 원본을 이번 사이클에서 실행한 RED 기록은 아니다.

중단 전 전체 문자열 대조로 다음을 확인했다.

- 원 schema에서 position의 `, "maximum": 999`만 제거하면 최종 schema와 정확히 같다.
- 원 adapter의 position require_int 호출에서 `maximum=999` 한 줄만 제거하면 최종 adapter와 정확히 같다.
- canonical OCR region_index의 별도 maximum999는 그대로 남는다. dense region index 제약과 sparse expected position의 의미를 혼동해 모든999 제한을 제거하지 않았다.

schema의 integer/minimum0, items.maxItems1000, item_count/missing_count의0..1000, expected text의10000 상한 및 닫힌 객체 제약은 유지한다. adapter의 MAX_ITEMS1000, position/string_key_id/string_id 중복 거부, 기존 status/identity·item_count/missing_count 일치 검사도 유지한다. require_int는 bool 및 비int를 거부하며 schema의 integer 검사도 type(value) is int다. 음수는 minimum0에서 거부된다.

items.sort(position), output expected_position=원 item.position, count 기반 output allocation과 기존 assign_candidates 호출은 변경되지 않았다. position을 배열 offset으로 재사용하거나 max(position)만큼 할당하지 않으므로 gap 허용을 위해 항목 수·쌍 수·normalization/distance-work 한도를 풀 필요가 없다. one-to-one matcher/95·85 판정/norm-v1의 계약도 바뀌지 않았다.

## 공개 verify_execute 시험의 의미

새 테스트는 공개 worker.verification.verify_execute를 import하여 실제 expected schema/parser/정렬/assignment/output 경로를 사용한다. 검사13개는 XML testcase13개와 대응한다.

| 경우 | 기록된 검사 수 / 의미 |
| --- | --- |
| reversed positions[1000,2], 동일 Play 기대2개/OCR1개 | 1. 입력 deepcopy 불변, output positions[2,1000], key-1의 region0/EXACT/PASS/MATCHED, key-0의 미할당/NONE/FAIL/NO_MATCH, pass1/fail1/total2 및 output schema 검증. gap를 재번호하지 않고 낮은 position부터 기존 one-to-one assignment에 전달한다. |
| 단일 high position | 2. 1000과1000000을 항목 개수와 구분하여 position 및 EXACT/summary PASS를 보존한다. |
| invalid position | 5. -1/True/False/1.5/문자열1000이 ENGINE_OUTPUT_INVALID/VERIFY로 거부된다. |
| duplicate position | 1. 중복1000이 SNAPSHOT_INTEGRITY_ERROR/VERIFY로 거부된다. |
| duplicate identifiers | 2. string_key_id 및 string_id 중복이 각각 SNAPSHOT_INTEGRITY_ERROR/VERIFY로 거부된다. |
| sparse1000개 | 1. reversed sparse positions를 정확히 정렬하고 재번호하지 않는다. 빈 expected이므로1000개 모두 EMPTY_EXPECTED/UNVERIFIED이며 이 사례를1000개 matching PASS로 표시하지 않는다. |
| 1001개 | 1. item-count cap을 넘어 ENGINE_OUTPUT_INVALID/VERIFY로 거부된다. |

item_count/missing_count의 모든 조합이나 matcher 전체를 새로 시험한 것은 아니다. 이 불변 조건들은 변경 없는 source로 확인한 범위와 위 실제 집중 시험의 범위를 구분한다. 전체 기존 suite는 재실행하지 않았다.

autouse fixture는 각 testcase 실행 중 builtins.__import__를 감싸 paddle/paddleocr/paddlex/numpy/PIL/cv2/rapidfuzz/socket/subprocess/psycopg 이름의 import 시도를 실패시키고 teardown에서 blocked가 비었는지 확인한다. 단, 테스트 모듈의 상단 import는 fixture 설치 전이다. 이것은 collection 전체·모든 import 방식·기존 로드 모듈의 모든 native 호출·모든 network syscall을 막는 sandbox 증거가 아니다. 이 한계를 명시한 채 해당 순수 경로의 tripwire로 수락한다.

Play exact match와 빈 expected 경로를 사용하므로 이번 사례는 optional native distance port를 호출할 필요가 없다. 실제 OCR/model load/download, fuzzy native backend, DB/HTTP 연결 또는 package 설치 자격을 입증하지 않는다.

## downstream 연결 — 정적 한정

| 읽은 source | 확인 범위 |
| --- | --- |
| backend/app/services/verification_runs.py:318–345 | _expected가 SituationExpectedString.position으로 정렬하고 mapping.position을 복사한다. 제한은 len(rows)>MAX_SNAPSHOT_ITEMS이며 원 position을1000개 기준으로 재번호하지 않는다. |
| backend/app/services/verification_results.py:552–582 | 결과 item.expected_position이 snapshot expected.position과 같아야 하며 해당 원 position으로 VerificationItem을 저장하는 source 경로를 확인했다. |
| backend/app/models/strings.py 및 verification.py | position>=0, scoped uniqueness/PK 및 result→expected 원 position FK 선언이 있다. 실제 DB에 이 schema가 적용됐거나 실제 transaction이 성공했다는 관측은 아니다. DB Integer의 실제 표현 범위를 무한 정수 지원으로 일반화하지 않는다. |
| worker/ocr/schemas/v1/verification-adapter-output.schema.json | expected_position은 integer/minimum0이며999 상한을 요구하지 않는다. 이 schema의 pin은18입력에 포함된다. |
| frontend/lib/types.ts 및 components/screenshots.tsx:118/120 | run snapshot/result의 position을 number 필드로 받아 원 position을 표시한다. UI 전체·실브라우저 동작을 실행하지 않았다. 다른 화면의 순서 표시용 position+1을 데이터 재번호 처리라고 오인하지 않는다. |

확인한 연결에서는 추가 Backend/DB/output schema/Frontend 제품 변경이 필요하지 않다. 이는 선언·source 정합성 판정이며 실제 영속성·MVCC·서비스 전달의 runtime 수락이 아니다. architecture 및 다른 역할 파일을 수정하지 않았다.

## 원 실행, XML, 입력 버전 및 소유 종료

Owner05 원 turn **01a18d56-e7bd-7242-881b-f0e14ca589e5**의 실행 item **exec-9d3a2679-6d4c-4ef3-90b9-b0732706013d**는 root에서 보존된 run01.ps1를1회 호출하고 outer exit0/truncated:false로 끝났다. 출력의 pass:true/tests13/failure0/error0/skip0/exit0/EXIT_OBSERVED와 저장 stdout의13 passed in0.14s가 일치한다.

후속 readback item **exec-08daa9db-7336-48f8-b21f-180823f1102b**는 XML/terminal/artifact hashes와 최종 제품3 pin을 출력했다. 그 원 출력과 저장 artifacts를 필요한 범위에서 대조했다. 이 readback은 두 번째 pytest 실행이 아니다.

정확한 자식 명령은 다음과 같고 cwd는 C:/Dev/qa-visual-automation이다. 이 보고서는 실행하지 않고 기록을 인용한다.

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_expected_position_gaps.py --junitxml=C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-expected-position-gaps-20261031-01/pytest-01.xml
```

process-only 환경은 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='', PYTEST_PLUGINS=''다. run01은 launch 전 CreateNew invocation 기록과18 source snapshot/bytes/hash를 남긴다. 실제 runtime version/import probe는 하지 않았으며 executable SHA256은 UNKNOWN_NOT_READ다. saved cfg의 version3.12.10은 실행 binary의 독립 적격성 증거가 아니다.

UTC2026-10-30T15:09:49.2681581Z→15:09:49.9374120Z, KST2026-10-31 00:09:49의 한 실행이다. parent19540, 반환받은 Process3984/handle2400의 pin_confirmed=true, EXIT_OBSERVED/exit0이며 deadline_missed/wait_unknown/evidence_failed=false다. attempt snapshot은 Dispose 이전이라 dispose=false이고 owner-terminal/verification.owned는 dispose_attempted/confirmed=true다. 서로 다른 단계의 정상 기록으로 구분했다. PID만으로 다른 프로세스를 찾아 종료 확인한 증거로 바꾸지 않는다.

accepted generic owned-supervisor의 pin bf866d245f5fb775da610e4fbf37083c30b73bed61fbbbbaf4dfa023e148bb33을 재사용했다. 이번13 PASS는 F1 guard suite 재검증이나 native wrapper 적격성 결과가 아니다. wrapper는 실제 redirect sizes/hash만 기록하고 hard output cap을 입증한다고 주장하지 않는다.

XML은 testcase13개/failure0/error0/skip0 및0.110s로 stdout·verification 요약과 일치한다. 첫 PASS로 종료했고 추가 실행 기록은 없다. 중단 전 검토에서 invocation의18개 각각에 대해 verification.before/after와 snapshot copy 및 당시 current의 bytes/SHA256이 모두 일치했다. 이 중3개 제품·test, schema/validation/assignment/normalization·관련 schemas/contract/AGENTS/pyproject/cfg/accepted supervisor/run script의 고정 버전이 연결된다. 중단 뒤 이 비교를 반복하거나 새 current 적격성을 추정하지 않았다.

## 핵심 evidence pin

| evidence 파일 | bytes | SHA256 |
| --- | ---: | --- |
| run01.ps1 | 6082 | 83719cc106c566db42dd2f48b72f2412dc27db77894dc7b940db4d8639e55908 |
| invocation01.json | 7618 | 1f61ce0a2f3fff74976b9e20b90feaf9218831969a5a78204cfd8c366fb64727 |
| attempt01.json | 588 | caf4116173f209a7f9136fb10aac808b81dcefe04c25bc08ce8e44f7b1daafea |
| owner-terminal01.json | 586 | adfd8d4d71f4840645c246900b6f75cbb79b88704428c74bf3525bbcf273941e |
| verification01.json | 11675 | 660d47676b4721461d3ba5cfd60c896947e9e5b275d9df9d37d6436a78ae2517 |
| pytest-01.xml | 2060 | 97e948618b412c0558a9517a252b4af2e105ff4bde9327b472b9af77df1350d0 |
| stdout-01.txt | 101 | cc64e90fd2d9c2671032a8f52ada87dfa2751e4c1db264fadcb2d7f0c6b0a5af |
| stderr-01.txt | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |

## 최종 처분과 변경 기록

필수 finding은 없다. 정확한 schema/adapter 입력 경계 delta와 최종 test 버전의 기록된13 PASS를 수락한다. live DB/HTTP/Backend transaction/Frontend/native OCR/model/전체 matching suite 적격성은 미실행으로 남긴다. 과거 manifest·실패·UNKNOWN·소진 권한을 재작성하지 않는다.

reviewer 변경은 이 own NEW report/handoff 두 파일뿐이다. 제품/source/test/API/config/architecture/다른 역할·shared4 변경0. reviewer 재시험/import/runtime/network/model/DB/HTTP/native 실행0이며 reviewer 실제 실행 시험은 **NOT_RUN**이다. Catalog/Situation/D1/06/tracker/완료 suite 검토를 재개하지 않았다. 삭제·ACL·설치·Git/push·실제 차단 우회0.

최종 pair strict UTF-8 whole-read/조상 non-reparse/bytes/SHA256 확인 후 PM에 전달한다. 다음 owner는 PM의 정확 한정 채택이며 작성 시 채택은 미확인이다. 추가 runtime을 활성화하지 않는다. Phase3 BLOCKED/E7 UNKNOWN/actual02 NOT_AUTHORIZED를 유지한다.
