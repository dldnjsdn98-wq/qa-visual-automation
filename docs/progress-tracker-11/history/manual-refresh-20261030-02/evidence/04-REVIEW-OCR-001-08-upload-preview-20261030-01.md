# Upload preview 기능 묶음 독립 검토

2026-10-30. **ACCEPTED_SOURCE_AND_TYPECHECK_ONLY**, 새 수정 요구0. 동작 검증은 NOT_RUN/VALIDATION_INCOMPLETE다. 기존08/중/requested gpt-6.1-sol/medium/actual unverified, root/cwd C:/Dev/qa-visual-automation, branch/commit null/null. live AGENTS4ef46366…와 기능 단위 구현·관련 짧은 시험 묶음 원칙 유지.05 native 작업·완료 mapping은 재검토하지 않았다.

## 변경분과 준비된 시험

보존 screenshots.before.tsx 대비 diff는 UploadPreview 추가, file input ref, 선택 해제 버튼뿐이다. 기존 submit 함수 및 ScreenshotList부터 파일 끝까지의 문자열이 각각 완전히 같음을 확인했다. Remote ScreenshotImage/OCR/pending/poll, 원본 업로드·ambiguous 처리의 재검토나 변경은 없다.

UploadPreview는 선택 File을 그대로 createObjectURL에 전달한다. effect가 생성한 URL을 cleanup closure가 보관하므로 replace/clear/unmount에 이전 URL을 정리한다. URL 생성 실패는 preview-only 오류로 처리하고, 재선택으로 새 상태가 생긴다. decode 오류는 이미지를 숨기며 파일을 변경하지 않는다. current/file identity 검사와 onError의 함수형 갱신은 이전 File의 오류가 다른 File 미리보기를 오염시키지 않도록 제한한다. 새 코드에는 API/픽셀 변환·File 재생성 경로가 없다. 해제 버튼은 type=button, native input value를 비우며 ambiguous를 해제하지 않는다. 기존 onChange의 ambiguous reset 정책은 보존됐다.

새5case는 수명(replace/clear/unmount·선택시API0), decode 오류 후 재선택, 입력 비움, URL 생성 실패 후 회복, 명시 submit의 정확 원본 File 참조 및 ambiguous gating을 각각 다룬다. fetch/request/OCR 호출은 거부뿐 아니라 afterEach 최종0 assertion으로 검증하며, explicit upload case만 mock upload1을 허용한다. cleanup이 globals 복원보다 먼저다. Mock 타입 수정은 signatures만 좁혔으며 fixture/assertion 요구를 약화하지 않았다.

준비된 시험은 합성 jsdom용이며 **5건 전부 NOT_RUN**이다. 늦은 이전-image 오류와 실제 파일 선택기의 같은 파일 재선택은 직접 시험한 증거가 없다. 특히 fireEvent로 files만 설정한 input의 value="" assertion은 실제 브라우저의 파일 선택기 초기화 증거가 아니다. 이 미검증 경계는 source-only 수락의 한계로 남기며 새 실행을 요구하지 않는다. 현재 범위에서 수정이 필요한 구체 소스 결함은 찾지 못했다.

## 실제 타입 검사 증거

원04 thread01a070d8-d6fd-7773-bb3b-64813e89e1d8 관련2turn에서 다음 명령의 원 output을 저장 raw JSON과 문자열/exit로 각각 비교해 정확 일치를 확인했다. 둘 다 cwd C:/Dev/qa-visual-automation/frontend, PowerShell 명령 프로세스에서 QA_API_BASE_URL='' 후 npm.cmd run typecheck -- --incremental false, 즉시 LASTEXITCODE 저장 후 동일 코드 exit다.

- 최초 exec-62e99da3-ea52-42c9-8e23-3f56df29ad54 / chunk8f76b3: UTC04:21:03.8635806→04:21:07.4930138, exit2/wall3.7237465s/원3723ms. test18 TS2417 URL static createObjectURL의 넓은 Mock 타입 오류. 원본6869/9e60489f…와 FAIL/소진 기록을 보존했다.
- 최종 exec-754ca3eb-71f3-449d-8527-02036b675cf2 / chunk3f3861: UTC04:23:18.4273808→04:23:21.6013438, exit0/wall3.3030417s/원3303ms. tsc --noEmit --incremental false 출력. 명시 Mock signatures 수정 후 cycle2/2 최종 타입 PASS다. 두 시각은2026-10-30UTC이며 receipt와 일치한다. ongoing session 없음/terminal 결과이며 host 전체 process tree 부재 보장은 아니다.

최초9개 입력 pin은 과거 test를 보존 snapshot에 대응해 전부 MATCH, 최종 before2/after2/current source pin도 MATCH다. image-recovery/common/API/CSS/package/config/AGENTS의 고정 핀은 유지됐다. 최초 handoff의 ‘수정본 NOT_RUN’은 당시 상태이고 후속 타입 PASS가 시간 순서상 보완한다. 원 evidence를 고치거나 실패를 소급 PASS로 만들지 않는다.

## 정확 입력 핀

경로 기준 C:/Dev/qa-visual-automation. 소스·인계·증거를 합친 지정13개 자료의 bytes/hash/fullancestor nonreparse를 확인했다. 핵심 핀은 아래와 같다.

|파일|Bytes|SHA256|
|---|---:|---|
|.orchestration/handoffs/FRONTEND-OCR-001-04-upload-preview-20261030-01.md|3462|28ec1ed0c898f22dece644547eedb8b09adc4ab4442e4918bfc737f233d4b4ba|
|.orchestration/handoffs/FRONTEND-OCR-001-04-upload-preview-corrected-typecheck-20261030-01.md|1785|88b4a6bc8996b1b6aa866981964177d645ddeb0b3cac4e5b864a15760d5e57f8|
|frontend/components/screenshots.tsx|31601|852687d077235444b61d00d7596eee2026b83fc701484907a43e700c71462684|
|frontend/tests/upload-preview.test.tsx|6951|3b695d89ac478f7047bd0eb2605627704cf136c9c87b6fe142f94eebd8d15be4|
|.orchestration/reports/FRONTEND-OCR-001-04-upload-preview-20261030-01/screenshots.before.tsx|30062|2e60f2acf3fec9278296435f606f1befcf0ab9113c818217f75f0126f9a7d079|
|.orchestration/reports/FRONTEND-OCR-001-04-upload-preview-corrected-typecheck-20261030-01/receipt.json|1262|73412512cfe37cac2c75efc9c8599cdf24b39870f8acd842708c1e9593915b17|
|.orchestration/reports/FRONTEND-OCR-001-04-upload-preview-corrected-typecheck-20261030-01/tool-result.json|306|8c43b99012a03183017c7eec9e342cc2888d398f68e2108cc472629831263955|

최종 inputs-before.json와 inputs-after.json은 각각327bytes/SHA256c55f8dcaff3682e13a8f3b0782e2ea4de25567d3aa2aea0740720c16c5b1349b로 동일하다. 최초 raw typecheck-tool-result.json1208/SHA2563ff8ec6e232a40ed2ba5f033624206965f69aa757a8526f10457c2b73d4b5aab도 원 출력 일치다.

Reviewer는 정적 diff/read/hash/원04 결과 대조와 own NEW review/handoff만 수행했다. 실제 Vitest/build/browser/decoder/API/DB/native/runtime 우회/설치/ACL/삭제0, 제품 source/shared 쓰기0. 기존 EPERM 때문에 Vitest/build 실행0/재시도0, 두 타입 검사 모두 owner 실행을 확인한 것이며 reviewer 재실행0. 파일 diff 조회의 줄바꿈 경고는 쓰기나 시험 결과가 아니다.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b가 source+type 범위로 채택할 수 있다. 이미지 행동 PASS·제품 완료로 확대하지 않는다. actual02 NOT_AUTHORIZED/Phase3 BLOCKED/역사 UNKNOWN·소진 권한 유지. matching handoff C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-upload-preview-20261030-01.md. 새 helper/chat 없음.
