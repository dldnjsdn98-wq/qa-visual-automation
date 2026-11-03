# REVIEW-OCR-001 /08 — container identity r2 delta

2026-10-09 KST. Root C:/Dev/qa-visual-automation. Revision prototype-container-identity-r2-20261009-01. 중/requested gpt-6.1-sol/medium, actual unverified; branch/commit null/null. 기존task, 새agent 없음. 옛 전체명세·완료리뷰 재개 없음.

## 판정

**ACCEPTED_PREPARATION_ONLY**, findings []. 새 reducer reason 세분화와 저장된 pure test 증거만 수락한다. live 권한은0/activationfalse이며 사용자 실행 안내·재승인·조회 활성화를 하지 않는다. 과거 user-reported STOP4 원인UNKNOWN/remaining0/DBownershipUNKNOWN/추가activationfalse, 기존단계/fullQ0/12AC를 보존한다. 새 reason은 과거 오류 원인을 소급 확정하는 증거가 아니다.

## 독립 delta 검토

reducer가 literal reason만 반환하며 원문 Metadata/exception message/label/name/env/stderr/sentinel을 오류 결과에 삽입하지 않는다. 각 JSON 변환에 -ErrorAction Stop을 지정하여 parse 실패 위치를 catch reason으로 전달한다. syntactically valid이지만 기대type/value가 다른name/path는 기존 METADATA_MISMATCH이며 JSON_INVALID로 잘못 분류하지 않는다.

| 새 reason | 정적 조건 |
| --- | --- |
| OUTPUT_TOO_LONG | 수집된string.Length>4096 |
| EXPECTED_THREE_LINES | 말미 CR/LF 제거 후 LF 분할이3행 아님 |
| NAME_JSON_INVALID / WORKING_DIR_JSON_INVALID / PORT_JSON_INVALID | 해당 JSON 변환의 terminating 오류 |
| PORT_NULL | 유효 port JSON의 trim된원문이null |
| PORT_NOT_ARRAY | 유효 port JSON이지만배열prefix 아님 |
| REDUCER_EXCEPTION | JSON·portshape 확인 후 평가의 예상밖예외 |

null/nonarray는 JSON parse 뒤 분류하므로 malformed JSON을 null/nonarray로 오인하지 않는다. empty port array는 기존 mismatch2다. 초기 native exit nonzero=>CLI_FAILED3가 reducer JSON 처리보다 먼저이며 정상match0/mismatch2/reducererror4/preflight5 의미를 유지한다. catch는고정reason/STOP4만 반환하고 정상metadata도고정canonical값만 제공한다. generic main LOCAL_OR_CHILD_FAILURE는여전히존재한다.

원본packet pin을 독립 확인했고 `$identityProcess = $null` 이후 provider suffix는 정확 문자열 동일하다. localpipe/한컨테이너/세필드/overrideguard/nativequoting/단일child/stream처리/출력경계가 바뀌지 않았다. 이전 무기한WaitForExit/unboundedReadToEndAsync/수집후4096character검사/Dispose미종료 한계는 그대로다. Q0 hardcap요구를 새로 수입하거나 이러한 한계를 해결된 것으로 표시하지 않는다. metadata match는 DB/listener/volume/ownership 증명이 아니다.

## 저장 pure test의 경계와 귀속

test-reducer.ps1은newpacket hash/ParseFile/정확FunctionDefinitionAst 추출 후 reducer text만 ScriptBlock에 넣어 synthetic입력을 실행한다. pureSource의provider-symbol부재 guard와oldpin/providersuffix 비교가 있다. 전체packet을 실행·dot-source하지 않는다. test만의 faultSource derivative는 평가 직전에 sentinel예외를 넣어 REDUCER_EXCEPTION을 검사한다. productionpacket변경이나실제환경예외 증거가 아니다.

21 cases는 LF/WindowsCRLF 정상,4096/4097경계,행수,각JSON실패,portnull/object/string/emptyarray,secretname/path mismatch,missingpath/nonloopback/wrongport,CLInonzero 및injectedexception을 포함한다. 모든 case는 reason/code와직렬화JSON의sentinel부재를 assert한다. 소스에원문을 결과로돌려주는경로가없음을독립검토했지만 이sentinel 시험을 모든가능비밀의포괄proof로 확대하지 않는다.

saved JSON은 packetSHA/engine7.6.5/parse_errors0/pure_cycle1/21PASS/providersuffixtrue/fullpacket0/livequeries0로 owner report/handoff와 일치한다. **Owner pure1/max2, failed0,21PASS**에귀속하며Reviewer실행PASS로표시하지않는다. Reviewer추가pure시험/파서실행 **0회**: 현재정적delta·저장된재현source/결과로충분하여남은1회를소비하지않았다. PS5.1-era API/ASCII/PS7전용JSONflag미사용을소스로확인했지만 PS5.1runtime/Dockerargv/Goformat/pipe/provider/DB/host 모두NOT_RUN이다.

## 실제 확인·핀

3cce59/0ffeda exit0: liveAGENTS/role08/PMreview·activation 및고정source/test/result/report/handoff전체읽기. f6dc79 exit0:6pins root/regular/fullancestor nonreparse/strictUTF8/2reads/bytesSHA,providersuffix동일,저장21PASS·attributionfields정합,own출력부재,관련shared4 READY_FOR_REVIEW_PREPARATION_ONLY투영. 이는저장자료비교이지pure/provider시험이아니다.

| 입력(root/.orchestration 기준) | Bytes | SHA256 |
| --- | ---: | --- |
| reports/BACKEND-OCR-001-03-prototype-container-identity-r2-20261009-01/container-identity.ps1 | 5463 | a2211eb97e8d9dcd8520d81ad425354a0fee0141f28a473316af96de8e725d50 |
| 같은r2폴더/test-reducer.ps1 | 5632 | 35c38bae6a04f6068dcb3f9c33ec240a450adf06d49dda747730e6c0c62cab46 |
| 같은r2폴더/pure-test-results.json | 2036 | 5cd9be0c59d156f7613f240200cb78d6b3bb50da41116e87fa2998c5c5e1135a |
| reports/BACKEND-OCR-001-03-prototype-container-identity-r2-20261009-01.md | 5739 | ced28c0c2715f66ece6f31ce4779f4686fdcdf6b0301cf07f3481268f41ccf74 |
| handoffs/BACKEND-OCR-001-03-prototype-container-identity-r2-20261009-01.md | 2120 | 3b2e438d4d37a5085ae532a7d6cd508eb91273e254dac2ccee41a630565d6c79 |
| reports/BACKEND-OCR-001-03-prototype-container-identity-20261009-01/container-identity.ps1 | 5000 | e38950df36530258eaec0c7cac07eed160a1d2374eced12fcc4e0b2b905e447c |

## 변경·인계·미해결

신규ownr2report/handoff만작성;owner/source/shared4/oldartifacts/config수정없음. Docker/DB/host/provider/native/live/fullpacket0,install/start/admin/ExecutionPolicy/ACL/delete/CommitPush0. NextPM finalpairexactintake만;실제사용자실행안내·동의·activation없음. unresolvedoldcause/childtermination/DBownership은UNKNOWN그대로,남은live0. 사용자조치대기의pause규칙과기존Phase3/fullQ0/12AC보존. delivery/intake/start/completion구분.
