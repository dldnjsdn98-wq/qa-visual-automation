# REVIEW-ARCH-OCR-001 /08 — OCR31210 contract delta

2026-10-09 KST. Root/cwd C:/Dev/qa-visual-automation. Revision prototype-ocr31210-candidate-20261009-01. 중/requested gpt-6.1-sol/medium, actual unverified; branch/commit null/null. 기존task/지원agent없음. 신규candidate계약만 정적으로 검토했으며 옛계약/Q0 전체를 재개하지 않았다.

## 판정

**CHANGES_REQUESTED**, blocking finding **R08-ARCH-OCR31210-001 / P2** 1건. 실행 위험이나 native 실패가 아니라 deterministic 계약의 schema-vs-phase 우선순위 불명확성이다. 수정된 exactbytes의 한정 재검토 전05활성화는 유지하지 않는다. 구체 쟁점이 작으므로 현재중난이도 유지, 실행권한/제품수락 확대없음.

## R08-ARCH-OCR31210-001 — 전체 schema 오류와 이전 단계 중단 규칙 충돌

대상 `docs/architecture/ocr31210-candidate-preparation-20261009-01.md`: §3/§4/§5/§6, lines57,99,103,132,202.

- §3은 전체 declaredkeys/types 검증을 요구하고 §5 line132는 badschema에 정확히 INPUT_INVALID:input 하나를 반환한다.
- §6 line202는 clean result 뒤의 required post facts null을 INPUT_INVALID로 규정한다.
- 동시에 §4 line103과 §5 line132는 최초 blocking phase에서 중단하고 later phase를 평가하지 말라고 하며 §6 line202는 단계간 불일치에서도 earlier prefix가 먼저 실패한다고 한다.

**구체 입력:** POST_CREATE, top-level와snapshot/ref/cycle/result의 일반형식은 정상; F0의 `pre.target`만 DENIED(nullvalue)로 변경. `created.result`는F1의 clean OBSERVED/exit0/confirmed 결과이되 `created.nodes/runtime/layout`은null. 다른identity/path/핀은정상이다.

1. 입력 전체에 phase-dependent schema rule을 먼저 적용하면 clean-result/null 위반으로 **INPUT_INVALID:input**이다.
2. 문서의 earlier-prefix-first를 적용하면 PRE_CREATE가 먼저 **EVIDENCE_DENIED:pre.target**로 중단하고 created postdata를 검사하지 않는다.

두 결과 모두 현재 문구를 근거로 구현할 수 있어 completeoutput oracle과 reason 결정성이 보장되지 않는다. 이는 실제 runtime 재현이 아니라 계약 문구의 정적 counterexample이다. 36행은 single-change 중심이고 이런 earlier-blocker + later-clean/null 조합의 우선순위를 고정하지 않는다. creationfailure/null 자체의19·20 및installfailure/null26·27은 정상적으로 분리되어 있으며 문제를 그행들에 잘못 귀속하지 않는다.

**최소 수정 요청:** global structural schema 검증과 해당phase에 도달했을 때의 conditional postdata 검증의 경계를 명시하고 위 입력의 정확한 verdict/reasons를 고정한다. 추천은 global requiredkeys/enums/basictypes/unknownkeys 등과 semantic phase-dependent null 허용판정을 구분하고, 후자는 해당phase에 도달한 뒤 수행하는 것이다. 전체schema우선 정책을 선택한다면 earlier-prefix 문구를 그 예외에 맞춰 명확히 제한해야 한다. 반대편 정상pre+cleancreated/null의 INPUT_INVALID와 failedcreated/null의 CREATE_FAILED도 함께 작은 oracle variant로 고정하면 충분하다. 새framework/collector/실행기/광범위명세를 요청하지 않는다.

## 확인된 준비 경계와 나머지 정합성

- 새candidate ID는immutable3.12.14 registered ID/digest/qualification과 분리되고 새canonicaldigest/registration을 부여하지 않는다. 모든plan은execute/registered/qualified/available/admission=false,cleanupNONE/partialsKEEP이다. expectedruntime/pins와callerobserved값·authenticity·실행허가는 분리한다.
- Fact의OBSERVED/MISSING/UNKNOWN/DENIED와source_ref표지,누락INPUT_INVALID,unknown/denied≠absence,pretargetcollision은명시적이다. callerlabels/object_id가실제OS신원 증명이아님을유지한다.
- 고정11paths의canonicalgrammar/component-boundary/ASCIIcase/fullancestry/no-link/FILEhardlinkcount/중복object_id,cache·scratch분리를 검토했다. optional R/cache missing + bothleavesmissing을 허용하는35, presentchild를LAYOUT_MISMATCH로거부하는36은 구현 시 명시적예외로 반영해야 한다. 실제candidateabsence/cacheparent/model/wheel을조회한것은아니다.
- cycle/refparent chain 및순차result/exit/ownership/terminationgate,identitycontinuity와canonicalfixedsubjects/reasonorder는 명시되어 있다. failed/unconfirmed action은 partial보존/후속install차단이며 실제성공으로표시하지않는다. 일반적identity/path precedence와oracle36행/작은variant를정적비교했으며 별도추가blockingfinding없음.
- 36oracle은명세이며 **NOT_RUN**,02staticchecks는owner보고로귀속한다. Reviewer pure/parser/pytest/native/host/modelwheelinventory0. 05가일반immutabledata/string비교로구현할 수 있으나 위phase-validationpriority만 먼저 고정해야 completeoutput 구현이 결정적이다.

## 실제 확인과 정확 입력 핀

d80ea4/8f1ac3/803201 exit0: cwd/liveAGENTS/role08/PMreview·activation 및지정3파일전체읽기. 7e84bd exit0:3pins/root containment/regular/fullancestor nonreparse/strictUTF8/2rawreads/bytesSHA,own출력부재,쟁점줄번호,관련shared4 CONTRACT_READY_FOR_REVIEW 투영. source읽기/비교만이며추가시험은없다.

| root 기준 입력 | Bytes | SHA256 |
| --- | ---: | --- |
| docs/architecture/ocr31210-candidate-preparation-20261009-01.md | 26305 | 74d75034d7cc86d4a7bd5c6070224916d461e694bdd54fdfa7d30f485a849f59 |
| .orchestration/reports/ARCH-OCR-001-02-prototype-ocr31210-candidate-20261009-01.md | 10510 | 3d8f8dfac3e43727cbe9c45f076ed6eef5e0bf9d738fd69638ee70375f69f964 |
| .orchestration/handoffs/ARCH-OCR-001-02-prototype-ocr31210-candidate-20261009-01.md | 4977 | 9350f39340a81e88b6c4f30ef38c54661f4bcbc30d4f513ca4c50da2e8ec49a7 |

## 변경·인계·미해결

신규ownreport/handoff만작성;02source/PMshared4/worker/profile/lock/oldartifact변경없음. model/wheel/차단파일/archives/host/runtime/DB/Docker/native조회·시험0;install/start/보안/삭제/CommitPush0. NextPM:정확pair접수→02에위1finding 한정수정인계→새핀한정재검토. 05는WAITING_CONTRACT_ACCEPTANCE,Reviewer활성화/실행안내없음. oldgrantsUNKNOWN/DBownershipUNKNOWN/remaininglive0/childterminationUNKNOWN/Phase3/fullQ0/12AC보존. delivery/intake/start/completion구분.
