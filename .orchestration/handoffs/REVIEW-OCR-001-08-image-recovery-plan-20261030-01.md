# 이미지 오류 회복 NEW 1case 계획 인계

2026-10-30. **ACCEPTED_SINGLE_SYNTHETIC_CASE_PLAN_WITH_CONDITIONS**, 결함·실행PASS 아님. 기존 REVIEW-OCR-001/08, 난이도중/requested gpt-6.1-sol/medium/actual unverified. PM Astra/medium,branch/commit null/null.

Whole-read report C:/Dev/qa-visual-automation/.orchestration/reports/REVIEW-OCR-001-08-image-recovery-plan-20261030-01.md. 04auditpair eddcd054…/aade7ed4… 및16namedpins MATCH. screenshots2e60f2ac…/commonc92d73a6…/liveAGENTSeaf4e7da…고정. ‘NEW결함입증없음’은bounded결론만. 기존content retrieval거부시험은decodeerror회복을입증하지않아NEW frontend/tests/image-recovery.test.tsx 1case 타당/현재파일없음.

조건: retry로identity변경→data숨김→effect cleanup후A revoke1/이미지없음/loading/기존decodealert유지. act/waitFor로관측하고즉시동기revoke나pending오류해소를기대하지않는다. BlobB resolve뒤새URL/오류reset/expectations유지,unmount뒤B revoke1·전체2. 정확이미지오류문구의rolealert내버튼만1click,global중복‘다시불러오기’선택금지. no-run/빈history/all+succeeded2query등initialbaseline을settle후content1→2/자동3차0/다른조회증가0을검사한다.

unexpected API/fetch/create/upload는호출기록+최종0 assertion:reject만하면UI가catch할수있다. 실제스토리지clear없이syntheticstorage격리. 실패경로포함unmount/Reactcleanup먼저→mocks/globals복원,URL별해제횟수확인. vitestconfig가QA_API_BASE_URL truthy면integration분기이므로후속exact단위시험환경은absent/empty보장;현재env읽기·변경없음. 조건수락후PM후속활성화로test작성/고정→npm.cmd test -- tests/image-recovery.test.tsx(cwd frontend)/필요typecheck --incremental false→결과검토. 전부현재NOT_RUN/미활성화,필요1max2/충분한PASS중단/실패보존/no권한차단반복.

제품patch는이번계획범위아님. 새시험이실제결함을입증할때만최소delta별도검토. 실제browserdecode/HTTPAPI/DB수락확대금지. Reviewerstaticread/hash와own NEWpair뿐,04/shared/11변경0/실행DBHTTPhostbrowser설치삭제ACLpush0/역사deniedtemp재접근0. source전체/poll수락/완료suite재검토없음. actual01CONSUMED/closureUNKNOWN/check49/actual02미승인/Phase3BLOCKED유지.

Next기존PM01a06f36-8c18-7e01-8783-34f726415b9b→기존04에조건전달/필요후속활성화. 원Reviewer01a06d9e-1f60-74e0-b8f2-c5af626c0f32,계획검토완료/test미작성·실행미활성화/processapprovalwait이전없음/새helperchat없음. MD-first전체읽기/원본안전중지/PMregistry·singlewriter유지,전달·채택·작성·실행완료분리.
