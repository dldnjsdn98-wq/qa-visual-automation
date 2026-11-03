# Desktop sender 통합 준비 — Reviewer08 최종 인계

2026-10-30 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
Requested gpt-6.1-sol/high; actual unverified; branch/commit null/null. 모델 변경·재시작 없음.

**ACCEPTED_PREPARATION_ONLY / 준비 문서 필수 수정 0 / 연결 구현 NOT_READY.**

보고서: C:/Dev/qa-visual-automation/.orchestration/reports/REVIEW-DESKTOP-sender-integrated-preparation-20261030-01.md.

02 API/lifetime 증거와 04 별도 private desktop package의 아홉 미래 claim, 실제 entry→등록 handler→preload/bridge→sender gate→기존 raw preflight 연결 계획은 준비 범위에서 정합하다. 준비 수락은 source/runtime/제품 수락이 아니다. Electron45.1.0은 증거 후보만이며 설치·채택·현재 latest·보안/ABI 적격성은 확정하지 않았다.

고정 입력 최종 확인:
- PM 통합 요청: 4268 bytes / e14843caba6dc9d6e35ffe55eb7bc8a55b563566b0ac1752fd312a286bc012cc. interim intake 추가분이 있어 이 변경 입력만 다시 whole-read했다. 최초 3676/e1041e3a08acf14b854b372d658f13f31aec1d8568560e7a0f646400a01d878d와 구분한다.
- 02 final feasibility handoff: 16126 / 6270dc474c53d2524592801884201ffc1f8c3c508c9afe8d04586f1da87a8fdb.
- 04 final preparation report: 13787 / 2abcdd59a6fbecb93166f970486da42f172d8a07365ed7241d91a24093327dd2.
- 04 final preparation handoff: 4237 / 245083abcc7ef68c0d865288b338f775fe1a4e9e5ecd3452718811328561c2ff.
02/04는 기존 whole-read를 재사용하고 최종 hash 일치를 확인했다. 공식 v45.1.0 문서/소스 읽기의 근거와 한계는 보고서에 연결했다. 완료 읽기/시험 반복 없음.

D1 미충족: 최초 등록과 매 delivery를 발생 문서 incarnation에 결합하여 이전 문서의 queued delivery가 same-origin rearm 후 새 문서로 귀속되지 않아야 한다. 원래 captured lease를 inactive-first revoke하고 preflight/publication에서 재확인하는 계획은 타당하지만, rearm 후 처음 도착한 과거 문서 호출 식별을 보장하지 않는다. URL/frame 관측/counter/fake document ID는 대체 증거가 아니다. receiver/RFH의 문서 수명·reset·queue 경로 증거가 부족하며 Electron 불가능/취약점 판정이 아니다.

별도 잔여: B authenticated startup/private root·slot·release context producer, verified immutable asset/resolver/MIME/CSP/renderer adapter producer, exact bundler/compiler/runtime/lock qualification. 현재 Next standalone/direct HTTP renderer는 verified app://bundle가 아니다. electron .은 M entry이며 B authority가 아니다. 04 main/preload ownership을 bootstrap/update 권한으로 확대하지 않는다.

Transport는 original bounded Uint8Array encoded bytes와 view/ownership 보존이 필요하다. structured-clone object를 stringify하여 원 중복키·byte bound 검증이라고 주장하지 않는다. sender/admission/domain pending 및 dispatchAllowed=false 유지.

**현재 유용한 진짜 연결 source subset: 없음.** 고립 matcher, fake-ID 연결 또는 all-deny package shell을 요청된 연결 진전으로 수락하지 않는다.

**다음 정확한 PM 결정 하나:** 기존02를 D1 privileged document-delivery binding 증거의 단일 producer로 명시하고, 후보45.1.0의 한 메커니즘에 대해 initial authenticated bind→document replacement teardown/reset→queued delivery→same-origin rearm 이후 원문서 귀속/차단의 정확한 native versioned call-site 증거 사슬을 요구한다. 광범위 API 재조사나 native probe 권한 요청이 아니다. 이번 인계가 재배정/재개를 활성화하지 않는다. 증거가 없으면 NOT_READY 보존. window-per-generation 정책은 별도 명시 제안/검토가 필요하다. D1 해결이 다른 producer 잔여를 닫지 않는다.

변경은 own NEW pair만. 시험 전부 NOT_RUN / source·type·native·browser·runtime·DB·HTTP 실행 0 / source/package/config/shared4·설치·ACL·삭제·Gitpush 0. 기존83PASS/238NOT_RUN/typePASS 재사용, E7/DBclosureUNKNOWN/actual02NOT_AUTHORIZED/Phase3BLOCKED/과거실패·소진 보존. 과거 전송오류 감사/추가 메시지시험 재개 없음.

최종화 metadata 명령의 Split-Path parameter-set 오류는 IO.Path.GetDirectoryName/Stop-on-error로 바로잡았고 첫 조상검사 출력은 근거에서 제외했다. 실제 권한 차단 없음. 두 최종 파일 strict UTF-8 whole-read/전체 조상 non-reparse/bytes/fullSHA256 확인값은 PM 제출 메시지에 기록한다. 전달 성공·PM 채택·구현 착수·완료를 구분하며 PM 채택은 아직 미확인이다.
