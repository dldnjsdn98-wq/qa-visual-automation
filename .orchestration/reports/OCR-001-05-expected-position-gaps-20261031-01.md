# OCR-001 /05 expected position 간격 수정 결과

2026-10-31 KST / C:/Dev/qa-visual-automation. PM의 독립 결함 delta 배정, 상/requested sol/high, actual unverified. Owner05 `01a07127-0569-7a52-baa7-9829f2886e1b`. 상태 IMPLEMENTED + FOCUSED_PURE_PASS / READY_FOR_08_REVIEW, 수락 자기선언 없음. Branch/commit null/null.

## 변경 및 downstream

계약 phase-3-ocr-contract.md:15의1000은 항목 수이며:185는 비음수 position gap 보존·오름차순·재번호 금지를 명시한다. 기존 expected-snapshot schema와 verification adapter의 position.maximum999는 단일 position1000도 거부해 이 계약과 불일치했다.

수정은 schema의 `maximum:999`와 require_int의 `maximum=999` 제거뿐이다. integer/minimum0, items.maxItems1000, MAX_ITEMS1000, item_count/missing_count 제한, position·key/string ID 중복 거부, 정렬·one-to-one assignment는 유지했다. 과거 schema/manifest/시험 증거는 수정하지 않았다. 변경 전 정확 bytes는 신규 증거 폴더 before-00/01.snapshot에 보존했다.

Backend verification_runs._expected는 mapping.position 복사/정렬과 항목 수만 제한한다. verification_results는 item.expected_position과 원 expected.position 일치를 검사해 그대로 저장한다. DB는 nonnegative/unique·원 position FK, output schema는 expected_position minimum0, Frontend는 number 필드를 그대로 표시한다. 확인한 연결에999 상한 추가 수정은 필요하지 않아 Backend/Frontend/architecture/dependency/native engine/shared4는 미수정이다.

| 변경 파일 | Bytes | SHA256 |
| --- | --- | --- |
| worker/ocr/schemas/v1/expected-snapshot.schema.json |1322|`c6e8259ae47dd7dc88b65b811ecdc97f6c2bce422bf0aa607371c0ae87dba05b`|
| worker/verification/adapter.py |19271|`bf566a06cf277e17b5f2875ddec5992f35dcf00e477b04db008710e3acea7eae`|
| NEW tests/ocr/test_expected_position_gaps.py |5161|`e8f55e536b72bf0b594de5ce4981b7695e677e39aa5588647f31766068449b31`|

## 실제 집중 시험

기존 test_normalization_matching.py를 수정/전체 실행하는 대신 NEW targeted pure test를 선택했다. 공개 verify_execute와 실제 schema/정렬/assignment 경로를 사용하며 native/service import tripwire를 둔다. 동일 Play expected2개와 OCR1개, reversed positions[1000,2]에서 input 불변·output[2,1000]·낮은position EXACT/PASS·높은position NONE/NO_MATCH/FAIL을 확인한다. 단일1000/1000000, negative/bool/float/string 거부, position/key/string 중복 거부, sparse1000개 허용 및1001개 거부를 포함한다.

정확 명령은 실행 전 PM에 전달했고 신규 run01.ps1가18개 입력 bytes/hash/snapshot·명령·env·scope를 실제 launch 전에 CreateNew로 기록했다:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_expected_position_gaps.py --junitxml=C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-expected-position-gaps-20261031-01/pytest-01.xml
```

Cwd project root; process-only PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='', PYTEST_PLUGINS=''. Saved cfg3.12.10/include-system-site-packages=false·project launcher metadata274424 확인; 실제 version/import probe나 binary hash 읽기는 하지 않았다(UNKNOWN_NOT_READ). 이 정확 project pytest 경로의 미해소 startup/permission 실패는 알려진 것이 없으며 직전10/30 pure18 PASS 저장 결과와 구분했다. 모델 read denial/Frontend EPERM/native-host 한계는 미해소 상태를 유지하며 해당 경로 접근·재시도0.

**첫 실행13 PASS, failures/errors/skips0**, stdout0.14s/XML0.110s. 첫 PASS로 사이클 종료, 두 번째 실행 없음. Parent19540, 반환받은 pytest Process3984/handle2400; UTC2026-10-30T15:09:49.2681581Z–15:09:49.9374120Z(KST10/31 00:09:49), EXIT_OBSERVED/exit0, 원 객체 pin·Dispose 확인, deadline/evidence/wait 실패0. 기존 수락된 generic process guard를 재사용했으며 F1 시험/native wrapper를 재실행한 것이 아니다.18개 고정 입력 전후 bytes/hash 일치. Redirect 실제 파일 sizes/hash 기록이며 hard output cap 주장은 없다.

## 증거 핀 / 잔여

Root `.orchestration/reports/OCR-001-05-expected-position-gaps-20261031-01/`:

| Artifact | Bytes | SHA256 |
| --- | --- | --- |
| run01.ps1 |6082|`83719cc106c566db42dd2f48b72f2412dc27db77894dc7b940db4d8639e55908`|
| invocation01.json |7618|`1f61ce0a2f3fff74976b9e20b90feaf9218831969a5a78204cfd8c366fb64727`|
| attempt01.json |588|`caf4116173f209a7f9136fb10aac808b81dcefe04c25bc08ce8e44f7b1daafea`|
| owner-terminal01.json |586|`adfd8d4d71f4840645c246900b6f75cbb79b88704428c74bf3525bbcf273941e`|
| verification01.json |11675|`660d47676b4721461d3ba5cfd60c896947e9e5b275d9df9d37d6436a78ae2517`|
| pytest-01.xml |2060|`97e948618b412c0558a9517a252b4af2e105ff4bde9327b472b9af77df1350d0`|
| stdout-01.txt |101|`cc64e90fd2d9c2671032a8f52ada87dfa2751e4c1db264fadcb2d7f0c6b0a5af`|
| stderr-01.txt |0|`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`|

Before schema1338/477d745b… 및 adapter19296/0590d703… snapshot 보존. Live AGENTS01209977…와 계약478fafdc…는 이번 입력으로 고정됐으며 과거 manifest를 재작성하지 않았다. Git diff --check 통과(읽기 CRLF 안내만, 변환/checkout 없음).

PM이 정확 변경3개/기록13검사/downstream 정적 연결을08에 독립 검토 요청한다. 이 범위의 추가 알려진 구현 차단은 없으나 독립 수락·live 제품 검증은 미완료다. DB/HTTP/nativeOCR/model download/load/import probe·설치·ACL/security·삭제·push0. 과거 provenance/native preparation/DBclosure/D1/완료 suite 재개0; 전체 Phase3 및 actual02 활성화 아님.05 fixed submission writer 종료, 공유 상태는 PM만 변경한다.
