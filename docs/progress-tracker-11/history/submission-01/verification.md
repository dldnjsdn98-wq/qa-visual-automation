# 역할 11 — 실제 검증 기록

갱신: 2026-10-30 08:30 Asia/Seoul. 담당 requested gpt-6.1-sol/high, actual unverified. 이 기록은 역할 11의 owner 검증이며 독립 리뷰 결과가 아니다.

## 범위와 고정 수정본

- 범위: 이 폴더의 로컬 `index.html`과 기록·백업·인계 기능만. 제품 소스, PM 공유 상태는 수정하지 않았다.
- 최종 HTML SHA256: `42e49f4e99e03fa85885f5c8abb7ae6f8a22cb33da3fea8af86f30a1c73e35d1`.
- 원본 상태: Phase 1·2 ACCEPTED, Phase 3 IN_PROGRESS. actual01 readiness FAIL / DB closure UNKNOWN / actual02 NOT_AUTHORIZED. r2는 소스·기록된 fake 한정 독립 수락. 이 페이지의 시험 결과로 바꾸지 않았다.
- 초기 근거 내용 기준: 2026-10-30 08:24 KST. 입력별 바이트·SHA256·측정시각은 `snapshot-evidence.json`. 동시 작업이 있는 live 파일의 비원자적 측정이며 저장소 전체 고정 스냅샷은 아니다.

## 격리 HTML 시험 — PASS

명령: 프로젝트 루트에서 `node docs/progress-tracker-11/verify.cjs`.

Node v24.19.0, 내장 모듈만 사용. HTML의 실제 script를 읽어 VM에서 실행하되 DOM·브라우저 저장소·다운로드·클립보드는 격리 대역이다. 실제 브라우저나 제품 runtime 증명으로 해석하지 않는다. 외부 설치·네트워크·DB·제품 import 없음. 파일 쓰기는 이 폴더의 시험 결과 JSON뿐이다.

1. 08:25:55 KST: 14개 검사 PASS / 0 FAIL, exit 0. `verification-cycle-01.json` 보존. 입력 HTML SHA256 `6608606ae0de3c62991b3263ce44791a7e3fec7b3e6ed1780f5604d0d67d56e3`.
2. 날짜 정규화 문제를 예방하기 위해 `updatedAt`도 실제 ISO UTC 시각과 정확히 일치하도록 검증을 보강했다. 불가능한 2월 31일 갱신시각 거부 사례를 추가했다. 08:29:38 KST 최종 수정본: 14개 검사 PASS / 0 FAIL, exit 0. `verification-results.json`. 동일 수정본 무변경 반복 실행 없음.

검사 항목:

- script 문법, 외부 의존성·네트워크·HTML 삽입·저장소 삭제 API 부재.
- 11개 역할, 14개 초기 근거 기록, 수락 범위 구분.
- 사용자 기록 추가·저장·다시 불러오기·수정.
- HTML 모양 입력의 텍스트 렌더링.
- 검색·상태/역할 AND 필터·빈 결과·시간순 정렬·역할 카드 선택.
- 실제 Blob JSON 내보내기와 재가져오기 왕복.
- 중복 제외·ID 충돌 복사본 추가·기존 기록 보존.
- 잘못된 JSON/version/필드/타입/역할/상태/날짜/글자 수/중복 ID/파일 크기 거부와 원자적 보존.
- 저장소 quota 오류 시 메모리 유지·원본 저장 자료 유지·미저장 종료 경고·JSON 백업 가능.
- 손상된 기존 저장 자료 덮어쓰기 중단.
- 다른 탭 변경 및 저장소 변경 이벤트 시 덮어쓰기 중단.
- 인계 MD의 내용·제약·안전 경계 절차·프로젝트 MD 자동 갱신 아님 표시.
- 클립보드 성공 및 수동 복사 대체 화면.
- 500개 한도와 해당 JSON 왕복. 사용자 저장 자료 1 MiB 상한, 입력 백업 파일 2 MiB 상한으로 자기 백업을 재가져올 수 있게 구분.

## 실제 브라우저 확인 — PASS (로컬 HTTP)

도구: CUA 내장 브라우저. 자체 `node docs/progress-tracker-11/preview.cjs` 프로세스, 127.0.0.1:8761 전용 정적 HTML만 제공. 제품 API·DB·임의 파일 제공 기능 없음. 서버는 QA 종료 후 소유 세션에서 중단한다.

- 최초 페이지·기록 폼 표시 확인.
- 검증용 역할 11 메모 1개 추가 → 저장 안내 → reload → 15개 전체 / 내 기록 1개 확인.
- 검색으로 1개 선택 → 수정 → 완료 상태 반영 → 역할11 + 완료 필터 확인.
- `<img src=x onerror=alert(1)>` 입력을 텍스트로 확인, 실제 `#logList img` 요소 0개.
- JSON 실제 다운로드 성공. 다운로드 파일을 데이터로 읽어 version 1 / 사용자 기록 1개 / 근거 14개 확인. 사본 `browser-backup-fixture.json` 보존.
- 같은 백업을 실제 파일 선택기로 가져와 중복1개 제외 / 기존 기록1개 유지 안내 확인. 네트워크 전송 기능은 없으며 파일은 브라우저에서만 읽는다.
- 인계 MD 실제 다운로드 성공. 사본 `browser-handoff-fixture.md` 보존. 프로젝트 `HANDOFF.md`와 다른 파일임을 안내에서 확인.
- 재개 프롬프트 복사 성공 안내 및 브라우저 클립보드의 정확한 프로젝트 HANDOFF 절대경로 확인.
- 1280×900: scrollWidth 1265 ≤ innerWidth 1280, 상단/역할 카드 읽기 확인. `preview-desktop.jpg`.
- 390×844: scrollWidth 375 ≤ innerWidth 390, 필터 줄바꿈·기록·수정 버튼 표시 확인. `preview-mobile.jpg`. 임시 viewport override 복원.
- 이 확인 구간의 페이지 console error/warn 0개. 브라우저 도구 초기 시스템 알림과 페이지 오류는 구분한다.

도구상 시행착오: 폼의 ‘역할’ label이 필터와 중복되어 최초 selector 1회가 strict-mode 오류로 실행되지 않았다. 관측된 `#noteRole`로 범위를 지정해 완료했다. 제품·권한 실패가 아니다.

## 미실행·제약

- **file: 직접 열기 검증 NOT_RUN / 브라우저 정책 차단.** 내장 브라우저는 `http:` / `https:`만 허용한다. 원문: “The requested URL protocol is not allowed. Allowed protocols: \"http:\", \"https:\".” `file:///C:/Dev/qa-visual-automation/docs/progress-tracker-11/index.html` 요청은 차단됐으며 다른 브라우저·명령·런타임으로 우회 또는 동일 요청 반복을 하지 않았다. 로컬 HTTP 검증만 PASS다.
- 실제 브라우저의 강제 quota·저장 손상·다중 탭 경합·클립보드 거부는 NOT_RUN. 해당 분기는 위 격리 대역에서만 검증했다.
- 다중 브라우저/OS, 장기 저장 지속성, 전체 접근성 감사, 독립 리뷰는 본 owner 검증으로 PASS 표시하지 않는다.
- 제품 runtime/API/DB/native OCR/host/Docker/Hyper-V/probe/소진 시험, 제품 빌드·회귀 suite는 NOT_RUN. 권한/ACL/보안 설정 변경·설치·삭제·push·배포 0건.
- .orchestration의 초기 독립 목록 명령 rg 및 git status 출력에서 과거 `.orchestration/reports/`의 7개 임시 시험 경로에서 os error 5 접근 거부를 관측했다. 해당 경로는 재접근하거나 ACL을 변경하지 않았다. 이후 지정된 공개 상태/보고서만 읽었다.
- 파일 삭제 및 브라우저 저장소 삭제 기능 없음. 검증용 내장 브라우저 메모와 다운로드는 보존했다.

## 독립 검토

PM이 전용 폴더 소유권을 접수했다. 고정 최종 HTML·보고서·실제 결과/NOT_RUN·해시를 PM에 제출해 최소 필수 독립 리뷰 소유권을 조율한다. 전달 성공, 실제 리뷰 착수, 독립 verdict, PM 채택은 각각 확인해야 하며 owner PASS로 대신하지 않는다.

## 최종화 — 08:32 KST

최종 HTML reload에서 전체15개/내 기록1개 복원, 로컬 저장 표시와 페이지 error/warn0 확인. 별도 정적 HTTP 응답200/한국어 제목/최종시각검증함수 포함 확인. 소유 preview 세션44759에 Ctrl+C 한 번 후 terminal exit1로 종료됨을 확인했다(검사 실패 아님). 재시작·다른 프로세스 조사 없음. `open_in_codex`는 정확 HTML 경로에 대해 queued를 반환했으므로 이 채팅 선택 시 패널 표시 예정이며 현재 노출 완료로 주장하지 않는다.
