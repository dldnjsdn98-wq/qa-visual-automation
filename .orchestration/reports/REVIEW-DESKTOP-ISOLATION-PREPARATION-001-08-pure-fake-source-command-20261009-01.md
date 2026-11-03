# NEW pure-fake 소스·정확한 명령 독립 검토

Task REVIEW-DESKTOP-ISOLATION-PREPARATION-001 / pure-fake-trial-admission-20261009-01. Reviewer 기존08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32. Root C:/Dev/qa-visual-automation. 난이도 상, requested gpt-6.1-sol/high, actual unverified. Branch/commit null/null.

## 판정

**CHANGES_REQUESTED**. Findings: R08-TRIAL-001(P2), R08-TRIAL-002(P2). 새 wrapper/preflight 소비자와 정확한 검토용 명령에만 적용한다. 기존 조건부 사용자 승인, 승인 clause, 원본16/기존 privacy/inventory/consumer/source/support 수용은 변경하거나 다시 열지 않았다. 실제 동작 실패를 관측한 판정이 아니라 아래 두 유한 소스 경로의 독립 검토 결과다.

명령 disposition: CHANGES_REQUESTED_SOURCE_DEPENDENT_NOT_PUBLISHABLE. 현재 명령을 실행·활성화·사용자 실행 지시로 전달하지 않는다. PM future final record/evidence/reservation도 만들지 않는다. 이번 부정 판정 pair를 findings=[]의 긍정 실행 채택 기록으로 사용하면 안 된다. 필요한 수정과 새 source/command 봉인 검토 뒤에만 PM이 final adoption을 진행할 수 있다. 이미 받은 같은 조건부 사용자 승인은 재질문하지 않는다.

## 유한 수정 요청

### R08-TRIAL-001 — 외부 final review의 findings 타입 판정 불일치 (P2)

대상: NEW wrapper.ps1:416–438, 특히425; 대응 NEW preflight.py:365–390, 특히378. README의 external record는 independentReview.findings=[]를 요구한다. wrapper는 `$final.independentReview.findings.Count -eq 0`만 검사한다. JSON 빈 객체 `{}` 역시 PowerShell dictionary Count=0이므로 빈 배열과 구분되지 않는다. Python은 `final["independentReview"]["findings"] == []`로 빈 객체를 거절한다.

정적 반례: 미래 PM record의 나머지 mandatory 값·seals·정확한 command·review verdict/pair pins는 모두 맞고 findings만 `{}`라고 가정한다. wrapper의 해당 predicate와 두 ReadTrialAdmission 호출(907,940→459)은 이 값을 배제하지 않는다. 그 결과 reservation932를 소진하고 Start960에 도달할 수 있지만, Python trial_gate518의378에서 TRIAL_FINAL_ADOPTION으로 거절한다. 같은 external record에 대한 두 소비자의 의미가 다르며, 사전 거절해야 할 형식 오류로 조건부 단일 시도가 낭비될 수 있다. 실제 record를 만들거나 이 반례를 실행하지 않았다.

최소 수정: wrapper final findings에 명시적인 array 타입과 count0 검사를 넣어 Python의 빈 배열 의미와 일치시킨다. 기존 inventory reader294에는 이미 동일한 타입 검사 형태가 있다. 현재 immutable preparation adoption404의 count-only도 입력 자체가 고정 봉인됐다는 점과 구분한다. 여기의 필수 수정은 앞으로 PM이 작성할 unpinned-final의 동적 findings 검사다. owner는 T07 관련 유한 source-only 회귀 선언에 empty-array 허용/empty-object 거절/start0 및 reservation 이전 거절을 기록하고 source/metadata/pins를 다시 제출한다. 검토를 위해 실제 record·reservation·trial을 생성하거나 실행하지 않는다.

### R08-TRIAL-002 — 사후 게시 오류가 최초 주 오류를 덮어씀 (P2)

대상: NEW wrapper.ps1:761–825, 특히784와807–815/814. FinishTrial은 `$primary`를 receipt.primaryError에 넣은 뒤, stdout 또는 stderr-notice 게시의 catch에서 이를 무조건 PUBLICATION_PARTIAL_UNCONFIRMED로 교체한다. 최초 오류를 별도로 보존하는 필드도 없다.

정적 반례: TIMEOUT으로 capture가 종료되어 primary=TIMEOUT/complete=false인 상태에서, 후속 stderr.utf8 CREATE_NEW/write/close가 실패하거나 불확실해지는 경우다. 784가 보존한 TIMEOUT을814가 덮어써 최종 receipt에서 최초 종료 원인이 사라진다. 다른 안전한 binding/privacy 오류에도 같은 경로가 있다. 모든 게시가 실패해 receipt 자체가 없을 수 있다는 허용과, 남은 receipt에서 이미 관측한 주 오류를 지우는 것은 별개다. 실제 timeout/게시 실패를 발생시키지 않았다.

요구 근거: 승인 clause§1의 accepted management-r2 보존, §3의 primary failure/불완전성 기록. 보존 계약의 q0-management-admission-amendment.md:98/115는 최초 trusted primary 고정 및 cleanup/stop/evidence 오류로 대체 금지를 명시한다. 그 문장만 named text anchor로 대조했으며 기존 계약 의미 승인 전체를 재검토하지 않았다.

최소 수정: 기존 primary가 있으면 그대로 보존하고 게시 오류는 별도의 bounded safe publication/secondary failure 항목으로 기록한다. primary가 없을 때만 게시 실패를 첫 오류로 설정할 수 있다. outcome/result는 불완전 상태로 내릴 수 있으나 원인을 덮어쓰지 않는다. 새 mandatory 항목도 terminal R와 같은 B/N/R에 포함하고 noRetry/CREATE_NEW/unsafe stream withholding을 유지한다. T16/T24 관련 유한 설계에 기존 primary+publication failure 및 primary 없음의 두 경우를 구분해 기록한다. 변경된 source/명령·metadata 봉인만 다시 제출하며 candidate 함수·encoder·실제 실패 trial을 호출하지 않는다.

## 정확한 입력과 활성화

현재 reviewer activation: .orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-pure-fake-source-command-20261009-01.md. 전체 읽기294e0e. 기존03 formal turn01a11e2d-1398-7550-a3b0-32881bc3eeae completed/error=null 및 PM f5b04e exact intake는 배정 선행조건이다. PM 정적 intake나 owner의 저자 확인을 독립 동작/소스 승인으로 전용하지 않았다.

봉인 index .orchestration/reports/PM-first-execution-route-20261009-01/trial-source-review-inputs.json:27049 bytes/SHA25617495aa0c1c3e18aa6ec31e27730b58da6f8d22e60ce156a5c1a19255ac38f69. 정확한136 metadata paths/2778026 bytes 및 알려진3 role records/379695 bytes. 각136 경로의 정확한 bytes/hash는 index.inputs에 있다. 실제 known binaries/private config/base locator를 추가 조회하지 않았다. 139 named saved roles의 기록과 이번 독립 검토가 실제 binary 신원을 재관측했다는 주장을 구분한다.

136개 모두 root containment/regular file/full ancestor nonreparse/strict UTF8/two sequential reads/size/SHA256 PASS(0f46a3 exit0), 게시 직전 불변도 확인했다. 이는 sequential saved-file 신원 확인이지 hardlink/atomicity/loader confinement 증거가 아니다. 역할 prompt/TEMPLATE는 지침으로 사용했다. shared4/다른 채팅/역사 audit/설정/실제 startup 조회는 하지 않았다. live AGENTS11071/7435c8025eff810c1278d24081cdb87a1d700d2971e16160d9109b7ef2e3ed3a 및 삭제·권한 무재시도 정책 유지.

다음 주요 leaf는 .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01/ 아래다.

| 입력 | bytes | SHA256 |
| --- | ---: | --- |
| preflight.py |32249 |15351fa06387eee7e4b56e682f47532c74cc5165cd27e4e7e7179b74eecf8e07 |
| wrapper.ps1 |68768 |f691e297c99892341b7397cdc2ef3e28e0175b5cdac73602a8cfd747677f68f9 |
| wrapper-inputs.json |25632 |ce5cbfe8a0dfa3795d28288b0bf018923a589954faf11aca732383e0615efa42 |
| publication-integrity.json |39651 |b71058df3818b190eb67fbb75cc4058fc26ee6f9a724c8c67214a4040318cc5d |
| README.md |8739 |904e94a6adc91c7e32e748fdc5c6f677ea2feaf1a82c8dd1d40a8b99be7c2006 |
| static-cases.json |38922 |f4b9f893eabfa2d81fddabc538de06e27c89b5a79615215a14fb5c073140bc42 |
| coverage.json |10493 |ae6b55617a4ed1a808fc2c2f88cfcc797b8e356a590a23e1262535a45994d450 |
| expected-case-inventory.json |111470 |485df78fd03f7674ffc58a74ea1b1b616c59e5c951e69264680591f94499cd96 |
| run_fake.py |9953 |09d3464b6cdd94eded6208ddc011e41d2ba89515c74aed41495b115c15ba95bc |

Owner matching report16275/ed73f627e1fff5c3e47f8d93e76dc51347fd21cc4501eded2661069f24215fa2 및 handoff7268/45d73a007afb9183fc3e8362cffa3b582db5b1a4e9ec7170b62f64b3c8743226는 각각 reports/handoffs에 있다. 0f46a3/638052에서 whole read했다. Owner activation5339/0bfe689fd84a43386b18b370784b43a558b2ccbe16a52b41babdc02038ba37cb와 intent2966/f009c1dbc27cf780e69296e713638956a911d67627b424386766db0401af0290도 whole read했다. 기존 clause8161/78daff199a30ca83ff07961c8a85f1aa83d9ab1161c9bd4a7f6367a13f990a6b는 완료된 승인 기준으로만 재사용했다.

## source false와 external true, 정확한 명령

source manifest.fixedLaunch.userCommandActivated=false는 현재 준비 상태다. 두 trial readers는 이 값만 true로 조작하는 방식이 아니라, 지정 PM external final record의 effective fixedLaunch.userCommandActivated=true를 별도 검증한다(wrapper416–438/Python365–390). 정확한 mode/grant/revision/derivative/intent hash, wrapper/manifest/integrity seals, exact command, accepted source-command verdict/findings/pair pins, maxAttempts1/retryfalse/agentfalse/actualQ0false/closurefalse가 조건이다. 이 새 encoding 자체에는 별도 수정 요청을 하지 않지만 R08-TRIAL-001의 빈 배열 형식 검증은 보완해야 한다.

trial-final-adoption-receipt.json은 최대4096, future reviewpair는 합32768 이하의 추가 입력이다. active authority6로 재귀 추가하거나 evidence allowance/미래 실제0 bytes로 취급하지 않는다. PM external final record는 source package/integrity의 자기 봉인 출력에 들어가지 않으며, 현재 없다. Owner report/handoff/integrity의 정확한 command 문자열은 서로 같다(255653). 원문 whitespace를 제외한 인자를 바꾸거나 별도 대체 명령을 제공하지 않았다.

정확한 명령 신원: UTF8/noBOM/finalLF 없음663 bytes/SHA256 a162e98b54861f2193e6ef99ff4cb668313ac6644feec938011dfc1ffd24151d. 원문은 봉인된 owner report의 첫 powershell fence 및 integrity.exactCommand다. wrapper의 TrialCommand310–315와 Python trial_command261–266의 문자열 구성도 고정 cwd/path/literal wrapper·manifest hashes 및 동일한 integrity file hash 식에 대응한다. 이 helper들을 실행하지 않고 평문으로만 대조했다.

명령의 Set-Location은 정확한 root와 ErrorAction Stop, 호출 대상은 정확한 wrapper 한 개다. 실제 child argv는 wrapper947–953 및 Python435–447의 project .venv/-I/-S/-B/fixed preflight/sealed manifest/sealed integrity로 제한된다. 임의 argv/provider/다른 interpreter/fallback 명령은 없다.

명령 속 Get-FileHash는 단 하나의 고정 publication-integrity.json을 해시하는 식이다. 그것만으로 권한을 만들지 않는다. wrapper884–887은 읽은 integrity raw bytes와 별도 file hash를 supplied digest에 대조하며, ReadTrialAdmission415–423은 external PM의 literal adopted integrity seal과 supplied digest를 다시 대조한다. Python497–500/371–375도 같은 raw bytes/seals/command 연결이다. manifest raw bytes도 wrapper843–846/Python448–451에서 검증한다. integrity→owner report→command→literal integrity 자기해시 순환을 피하되 external literal seal 요구를 제거하지 않았다. 단 현재 source는 두 finding 때문에 명령으로 승인할 수 없다. 수정 시 wrapper/manifest literal pins, 관련 source/metadata/integrity 및 명령 신원도 갱신해야 한다.

## 변경 소스의 다른 경계 확인

- 동일 trial mode PURE_FAKE_ONE_SHOT_PARTIAL_RUNTIME, grant PM-PURE-FAKE-TRIAL-20261009-01, exact trialAdmission5 keys, 고정 reservation/intent/path/known3/active5를 두 소비자가 검증한다(wrapper364–410/Python304–359). Private locator는 봉인 config에서 이미 지정된 한 개만 읽도록 저술됐으며 새 search/fallback/query가 없다. 이번에 config/launcher/base를 읽어 재관측하지 않았다.
- unknown transitive/controller/version/prefix는 PARTIAL_KNOWN_STARTUP_TRANSITIVE_UNKNOWN/false/빈 full allowlists/null로 남는다. Python406–416/519–563은 named project modules의 origin/pins를 유지하며 일반 transitive origin은 완전 봉인하지 않는다. 의도된 unreviewed current-project/venv import origin은 거절한다. startup/loader에 대한 실제 confinement 또는 malicious actor에 대한 비재생 보장은 검증하지 않았다.
- Historical6/39464는 manifest의 prior currentAuthority와 정확히 같고 inventory의 prior4/adoption은 historicalAuthority로 이동했다(wrapper259/288/Python209/234). Active5/33109는 별도 고정 정확 집합이며 current core60/1021613/policyMapping/lineage를 유지한다. inventory/source 기대 집합을 actual registration으로 만들지 않는다.
- wrapper907의 pre-gates와 기존 evidence directory 거절911–915 뒤 새 directory, nonce, exclusive CREATE_NEW reservation932, bounded prestart receipt939, publication/known/source/adoption recheck940, creator/start-count gate956 이후 Start960 한 번이다. Reservation 생성 성공 직후 consumed=true, write/close/creation uncertainty는 noRetry/UNKNOWN으로 남긴다(736–759). 생성·소진·Start call·관측된 child start를 구분한다.
- Python391–403은 environment의 nonce/adoption digest를 저장 reservation과 external final digest에 대조하고 trial_gate가 import554 이전 및 이후562–563에 있다. wrapper는 requireReservation과 nonce/consumed/seals/adoption checks를 prestart/postcapture recheck에서 재사용한다. wrapper 재호출은 existing evidence만으로 차단되며 absent receipt를 fresh grant로 보지 않는다. 이 handshake는 review된 wrapper workflow의 연결이지 OS parent identity/악의적 직접 bootstrap 재실행 방지 증명은 아니다.
- Clock은 wrapper958에서 Start 호출 전 보수적으로 시작한다. Demand19, loop970, result994에서30000ms progression 차단, owned object/handle/start identity의 유효·live 조건에서 termination 최대1회1013–1017, 최대5000ms 관측이다. Synchronous IO/start/스케줄링의 늦은 반환·unknown start/STOP_UNCONFIRMED를 성공이나 hard walltime/resource/fullstop으로 승격하지 않는다.
- Exact ordinal828 result set/JSON duplicate/case-only substitution, case/summary/exit, retained/scoped/privacy/sourcePins20 경계는602–671에 유지된다. Python이나 wrapper 기대값 reload 비교가 직접 observed bootstrap-ID attestation이 된다고 주장하지 않는다. Complete honest FAIL은 FAIL candidate이며 exit0/PASS candidate도 독립 actual evidence 검토 대기다. Real status NOT_RUN/real counts0/executionGofalse/Q0NO_GO gate는615–618/803–804에 유지된다.

## T01–T24 소스 대응 — 모두 NOT_RUN

24개 actual=null/status=NOT_RUN이며 기존121+신규24=145 declarations, wire16이다. 아래는 소스 대응 위치/한계이지 실행 PASS 표가 아니다.

| 설계 | source 대응 및 판정 한계 |
| --- | --- |
| T01–T03 | scope/absent final/exactkeys, wrapper366–429/833–852 및 Python305–382; prior actualPASS 요구 없음 |
| T04–T06 | known3/locator/active5, wrapper320–410 및 Python269–359; supplied raw identity drift 거절 저술 |
| T07–T08 | final effective activation/verdict/seals/명령/raw bytes, wrapper416–438/843–887 및 Python365–390/448–500; T07 관련 타입 구멍 R08-TRIAL-001 미해결 |
| T09–T12 | existing evidence/noReceipt, exclusive reservation·uncertainty/prestart publication, wrapper911–940/736–759; no reset/retry |
| T13–T16 | single Start/late return/deadline/ownership/one Kill/unknown lifetime, wrapper956–1032/783–795; 후속 게시의 primary 보존 R08-TRIAL-002 미해결 |
| T17–T18 | stream sentinels/overflow/exact IDs/duplicate JSON, wrapper673–689/971–993/603–638 |
| T19–T20 | exact honest FAIL/PASS candidate, summary/exit/no phase promotion, wrapper639–647/773–804 |
| T21–T22 | privacy/retained/scoped/source pins 및 pre/post reload, wrapper451–601/648–670/940/992 및 Python562–563 |
| T23 | exact unknown branch/runtime flags + project-origin guard, wrapper375–398 및 Python317–344/406–416/526–563 |
| T24 | ledger/side publication/terminal cap, wrapper692–826; cap overflow withholding 있음, 최초 primary 손실 반례는 보완 필요 |

처음 trial 전 actual runtime/등록828/output-fit/동작/stop PASS를 요구하지 않는다. 이번 변경 요청은 이미 승인된 조건을 양 소비자에서 일관되게 구현하고 기록된 오류를 보존하라는 유한 수정이다.

## 보존·봉인·서로 다른 도메인

9edde8 exit0: 원본 wrapperR3와 NEW16 whole leaf의 byte-for-byte 비교 PASS, accepted inventory의 raw byte 복제 PASS. 기존 saved historicalCases/cases/residualCases/bindingCases/wireDeclarations/residualWireDeclarations 기록 보존 PASS; 의미론적 재검토 없음. sourceBound/core/active/history/expectation/external/sourcePreparation refs가 manifest와 integrity에서 같다. Privacy/retained block(StringPrivacy부터 ValidateResult 전)8830 chars의 old/new plain text 동일성 PASS. Global Demand의 새 deadline guard 영향은 별도 changed-source로 읽었다.

255653 exit0: 실제24 regular package leaves/no extras, nonself integrity outputs25와 index136의 exact union을 확인했다.

| 도메인 | 실제 bytes/조건 |
| --- | --- |
| core60+M |1021613+25632=1047245<=1048576 |
| active5+M |33109+25632=58741<=65536 |
| M |25632<=effective26963 및 hard27000 |
| source artifacts22 |715411 |
| package24+ownerpair2 |804237<=1048576 |
| ownerpair |23543<=32768 |
| integrity |39651<=65536 |
| finite context46 |930138<=1048576 |
| external unique110 |1973789, core/active overlap liveAGENTS11071 한 번만 계산 |
| review metadata union136 |2778026=1973789+804237 |
| known3 기록 |379695<=33554432, 실제 binary 재검증 NOT_RUN |
| future final record/reviewpair |현재 없음, additional max4096/32768; 실제0-byte proof 아님 |

M은 core/active 각각 한 번, unique union은 shared paths 한 번만 센다. 외부 final/review metadata를 sixth active policy pin 또는 별도 출력 allowance로 바꾸지 않는다. Source input domains를 전역1MiB 입력 보장으로 합치지 않는다. Integrity는 owner nonself outputs25를 봉인하고 index가 self를 외부 봉인한다. Future final record는 그 source 자체를 다시 자기 pin에 포함하지 않으며 실제 제출된 긍정 independent pair를 정확히 봉인해야 한다.

ONE execution evidence B1048576/N1032192/R16384 유지. 저술된 ordinary allocation418946 = captures196609+16385 + stdout publication196608 + stderr notice1024 + reservation4096 + prestart4096 + console128; terminal16384, 합435330. entry별 최대 할당과 monotonic charges/full uncertain charge/no reuse, CREATE_NEW 허용5 leaves 및 bounded console이692–825에 있다. Stdout+LF196608/stderr16384/receipt32768이며 terminal은 추가 R16384 이하. Captures/publications를 보수적으로 별도 충전한다. 이 static allocation 합은 실제 encoder/output-fit/메모리/시간/OS confinement/원자성 증거가 아니다. R08-TRIAL-002 수정 후 추가 bounded failure 항목도 같은 ledger/R 안에 있어야 한다.

## 실제 수행한 명령과 한계

- 294e0e exit0: Get-Location와 정확한 reviewer activation/index whole read. cwd 일치.
- 0f46a3 exit0: IO raw reads/strict UTF8/SHA256/Get-Item/전체 finite ancestry/고유 path 합으로136pins 확인 PASS; owner report/prompt/TEMPLATE whole read. known3는 safe saved-role records만 사용.
- 638052 exit0: owner activation/handoff/PM intent/README whole read.
- fc2ee6/231de1/40d6e0 exit0: NEW preflight574줄 전체 분할 평문 읽기. e84a17/1bfa80/be1cb7/4e3c58/1a04db/37afa3 exit0: NEW wrapper1038줄 전체 분할 평문 읽기 및 T01–T24 full design read. Candidate 함수 호출/구문 검사 없음.
- 4db906 exit0: combined saved metadata projection 일부 truncated. 필요한 current fields/budgets/source scope는1408b8, coverage binding/count/NOT_RUN 및保존정보는9edde8, union/actual bytes는255653로 한정 회복했다. 그 truncated 출력으로 전체 coverage 의미 검토를 주장하지 않는다.
- 9edde8 exit0: saved JSON/list normalization comparison/원본 raw byte comparison/지정 plain text block comparison PASS. helper SavedEqual은 일반 saved-data 비교용 즉석 shell 함수이며 candidate 함수가 아니다. rg는 정확한 named 파일의 관련 문장 검색만이며 candidate regex/schema 실행이 아니다. First primary에 관련된 보존 계약 문장만 대조했다.
- 1408b8 exit0: 필요한 integrity/manifest metadata 및 두 finding의 정확한 text anchors. 255653 exit0: exact union/domain/record/command text 및 미래 파일 부재 확인 PASS. command text663 bytes/hash는 독립 텍스트 신원 bookkeeping이며 candidate serializer/fit estimator가 아니다. Get-FileHash expression을 포함한 후보 command는 string으로만 비교하고 호출하지 않았다.

권한/승인 거부나 명령 실패는 이번 확인에서 없었다. Owner report가 기록한 저자 syntax/path/binary-decode/text-replacement 오류는 owner 역사로만 읽었으며 이번 오류·권한 거부·model 실패·startup 실패로 재사용하지 않았다. Candidate parser/AST/import/compile/execute/default wrapper/fake/helper/model/harness/encoder/fit/runtime/probe/query/repair/retry 모두 NOT_RUN. 실제 attempts/tests/passed/failed=0. 위 정적 반례도 실행하지 않았다.

쓰기 직전 NEW pair 부재와 parent nonreparse, index136 불변을 재확인하고 apply_patch로 own NEW 두 파일만 작성한다. Whole readback/strict UTF8/regular finite nonreparse/two sequential read identity/정확 bytes/hash/pair<=32768 및 게시 후136입력 불변 결과는 own final 외부 봉인으로 제출한다. Self hash를 자기 파일 안에 넣지 않는다.

## 현재 상태와 다음 소유자

255653에서 PM future trial-final-adoption-receipt.json, evidence directory 및 attempt-reservation.json 부재를 확인했다. 현재 command 미활성/agent 실행 권한 없음. 본 검토가 outgoing message, 명령/record/grant 활성화, 새 support/subagent/chat/TaskID나 shared state 변경을 하지 않는다. 수정 owner는 기존03이며 PM01이 유한 수정 배정·수신 및 재검토를 조율한다. 본인은 owner 소스를 수정하지 않았다.

No Git/Commit/Push/배포/config/security/account/ACL/DB초기화/native/VM/네트워크/운영copy/build/데이터삭제. 삭제 필요 없음; current-root 승인 exact 대상 휴지통/외부 직접 허락/불가 보존 정책 유지. Phase1/2 ACCEPTED,3 IN_PROGRESS,12AC NOT_RUN/fullQ0 NO_GO/PROOF BLOCKED/oldgrants CONSUMED/395970 UNKNOWN noRetry 유지. 미래 실제828/start/fit/privacy/stop은 trial 후 독립 판정이며 최초 trial 이전 실제 성공을 다시 요구하지 않는다.
