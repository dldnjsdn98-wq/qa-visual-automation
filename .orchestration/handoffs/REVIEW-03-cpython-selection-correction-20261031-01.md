# 03 CPython selection correction — P2 한정 재검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified.

**ACCEPTED_CPYTHON_SELECTION_P2_CORRECTION_AND_RECORDED_9PASS_ONLY / 필수 finding0 / 기존 P2 CLOSED.**

중단 전 입력 읽기를 재사용하고 남은 source diff·기록9시험·사후 핀만 확인했다. 기존 관측/18/44/67 감사는 반복하지 않았다. 사용량 초기화는 실행 권한·횟수·UNKNOWN 초기화가 아니다.

## 고정 입력

폴더 C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-cpython-members-20261031-01/.

| 입력 | bytes | SHA256 |
| --- | ---: | --- |
| selection-correction-handoff.md | 3464 | d770c1ee042b014b0af146d59758cdcae7ddca73ece87e92136a176a6cefdc3c |
| selection-correction-submission.json | 12712 | 0fdeec617d9866cb4234408d9e07c603b3ba6d1fdc929bab33a2d6f5aea20a8a |
| selection-correction-result.json | 5846 | 3039b2f304d72ac112b3b421d264d4b39ffadcccf4c7859aeb8532b5cae86dda |
| desktop/bootstrap/build_bootstrap.py (root 기준) | 48341 | e089761fcb4a00a0a218b486867477632ba00fbc6d9ec6036b10a27071a4578e |
| tests/backend/test_desktop_builder_binding.py (root 기준) | 21008 | 5dc570cf74a86e27389b777c302cfe71933328cdee0351567b09332c80e270bd |

## P2 닫힘 근거

C:/Dev/qa-visual-automation/desktop/bootstrap/build_bootstrap.py:459–472는 같은 artifact의 selected_rows 수를 관측 수와 같게 요구하고, 각 관측의 artifact/member/path/SHA/length에 정확히 일치하는 row가 하나임을 확인한다. 고정 관측은 서로 다른 member31개다. 따라서31개 서로 겹치지 않는 정확 match와 총수31 조건이 모든 선택 row를 소비하며, 원본31개를 유지한 extra alias/duplicate는 남을 수 없다. 대체 alias·digest·누락/중복은 exact match에서, 잘못된 PYD module은 기존 basename 비교에서 거절된다. 다른 artifact는 이 함수의 선택 수에서 분리하고 후속 collect 검증 책임을 유지한다.

기존 P2 보고서 C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-03-cpython-members-20261031-01.md의 추가 _ssl.pyd alias 반례를 새 시험이 그대로 포함한다. 새9개는 정상31/정상31+다른 artifact 및 extra alias/extra duplicate/대체 alias/잘못된 module/digest/누락/누락 뒤 중복이다. Positive는 관측 metadata를 복사해 가상 서명 방식·module을 넣은 구조 fixture다. 실제 서명/publisher/runtime 선택이나 자격 증명이 아니며 관측 원본 null 값도 보존한다.

Source diff는 선택 수/검색 집합 수정과 명시적인 새 candidate/provenance 경로뿐이다. Candidate148408/d4626c6adf1aca9da335148e08d0cc927fafa519e81a441d8810a6b48b0d0d2d는 기존 candidate 대비 builder self-pin/길이와 source_manifest만 바뀌었다. CPython35/599 관측 및7 package mapping은 그대로이며 runtime_files=null이다. 이전 고정 basis·canonical 비교·hash-cycle 회피를 유지한다. 원래18PASS 및 기존 P2 보고서를 재작성하지 않았다.

## 실제 결과·불변성

Raw stdout115/d3af265a9385159ddd592b3b18812ba452aa3aa7a956e43676bd55b75cea728a를 읽고 “9 passed, 62 deselected in 5.66s”를 확인했다. Stderr0/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855, child16068 EXITED/exit0, terminal a1ca20352247a8f4947e94b179cc44313540b58d724458e85ed75ec642bad78c와 post-check INPUT_AND_TARGET_PINS_UNCHANGED가 연결된다. **9PASS/0FAIL/0SKIP/62deselected, attempt1**을 수락한다. Deselected62는 이번 PASS가 아니다.

정확 argv는 프로젝트 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_builder_binding.py -k cpython_selection_correction --tb=short, cwd=root다. Wrapper2824/exit0·session36760 최종4f3342는 pinned result 기록에 근거하며 reviewer가 기존 세션을 재연하지 않았다. 첫 충분 PASS로 해당 사이클 종료, reviewer 재시험0이다.

시간은 이번 원본에 정확 UTC로 기록됐다: intent 2026-10-31T06:04:54.0989190+00:00, process06:04:54.1442687+00:00, child완료06:05:00.5184830+00:00, post06:05:06.8493803+00:00. KST post15:05:06.8493803+09:00과 같은 instant이며 이번 기록에는 초 절삭 불일치가 없다.

독립 사후 대조는 submission artifacts51, plan artifacts42, source12, raw2 모두 일치했다. Plan14162/edd909c96350e0b4ed068a36c5c16d60ef86da2a10f89405c84154b24d50bb37, 원본 입력·실패 finding·소스 snapshot 보존을 확인했다. 기존 target297개 path/length/SHA와 파일 집합 차이0, 검사 대상 non-reparse, 새 cache/stop/두 번째 보정 실행 absent다. 선택 base RECORD closure는 기존 실행기 검토·기록을 재사용하며 새 실행 검사를 하지 않았다.

## 범위와 후속

현행 live AGENTS와 EXECUTION_BOARD의 현재08 owner/REVIEW 범위를 확인했다. 별도 역할 registry의 정확 파일 경로는 확인하지 못했으므로 읽었다고 주장하지 않는다. 역할/채팅 재생성·subagent·공유 TASKS 쓰기/차단 쓰기 재시도0이다. 파일명 검색에서 나온 관련 없는 과거 임시 경로의 WinError5는 재접근·권한 변경 없이 두었다.

변경은 own NEW 리뷰1개뿐이다. 실제 시험/제품 수정/Python/import/runner/download/install/extract/vendor/native/build/DB/ACL/delete0/NOT_RUN. 기존 공급 관측·18/44/67 완료 시험을 다시 실행하지 않았다.

PM은 P2를 닫고 수정 소스+기록9PASS를 한정 채택한 뒤 다음 기존 미완료 개발을 연결할 수 있다. 실제 runtime/signature/publisher 선택·제품 readiness 수락은 아니다. 공급/import/toolchain/namespace UNKNOWN, native HOLD, Phase3 BLOCKED, E7 UNKNOWN, actual02 NOT_AUTHORIZED 및 역사 소진 권한은 유지한다.

