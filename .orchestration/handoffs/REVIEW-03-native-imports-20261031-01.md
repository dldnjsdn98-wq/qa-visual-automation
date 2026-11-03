# 03 static native imports — 소스·실제48PASS delta 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified.

**ACCEPTED_STATIC_NATIVE_IMPORT_SOURCE_AND_RECORDED_48PASS_ONLY / 필수 finding0.**

기존9/18/44/67·공급 검토를 재사용하고 PE parser/metadata 결합 및 이번 결과만 수락한다. 실제 native 실행·full dependency closure·제품 readiness 수락은 아니다.

## 입력

폴더 C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-imports-20261031-01/.

| 입력 | bytes | SHA256 |
| --- | ---: | --- |
| handoff.md | 3465 | f6ec25b1ec9bc0dc34edc7f37dae309faa4b2f4c8ef7734b0c0027edb60d7abe |
| result.json | 5240 | f27a67ac601f27dc832473d3b04fece7eb70b899abd0461a8c18760d6abff483 |
| submission-manifest.json | 6758 | 990ae7a4c2aa2acd5ad8f88dd59d4eaac3e1b96075205f5b163791a493141336 |
| desktop/bootstrap/build_bootstrap.py (root 기준) | 59796 | 8d23576c8317204a674c542945a4c2480ba97ed73ea1af087894caaf11cb942d |
| tests/backend/test_desktop_builder_binding.py (root 기준) | 31146 | e238e4350a599d739aea6ff2296a3f50501ff6e533cf8483b586d87a0718f7bc |

Candidate369630/8ae5bdb23e5af5c3e5a6fe90cb01fe6063f46e7ce0e6ea9865de3d555aae6b5d,
plan12376/a0d2dd971ef2f3c76f1235beba47123764f1dad91c73c451b0d34a28381c1b53를 대조했다. Handoff/result/manifest, source/test diff, materialization plans/results 및 raw/terminal을 읽었다.

## 소스 판단

C:/Dev/qa-visual-automation/desktop/bootstrap/build_bootstrap.py:478–653의 pe_imports는 bytes 길이·DOS/PE signature·AMD64/PE32+·optional header/data directory/section table 범위를 확인한다. Header offset≤1MiB, sections≤96, directory≤1MiB, DLL≤512/kind, symbols≤8192/DLL·65536 total, 문자열 길이 상한이 고정돼 있다. Virtual/raw section 겹침을 거부하고 RVA가 headers 또는 한 section에 속하며 실제 읽기 구간이 file-backed인지 확인한다. Delay handle만 가상 zero-fill을 허용하고 역참조하지 않는다.

Normal/지정 RVA-delay descriptor와 INT/IAT의 개수·문자열/ordinal·중복·종료를 검사한다. INT에서만 symbol을 읽고 IAT는 대응 항목 비영값 및 마지막0을 확인한다. 지원하지 않는 PE variant는 거부한다. 이는 image loader나 export/OS resolver 구현이 아니다.

첫 guarded materialization은 PE_IAT_TERMINATOR/exit1, candidate 미생성으로 기록됐다(chunk2a3d14). 원인 관측은 실제 _wmi.pyd의 timestamp0·예약된 all-zero bound delay IAT다. 628–640행 수정은 bound table이면서 stamp0인 경우만 필요한 전체 슬롯0을 허용한다. Stamp0 부분 populated는 거부하고, timestamp가 있는 bound table 및 unload table은 기존 populated slots/마지막0·RVA backing 검사를 유지한다. Bound/unload RVA가 같아도 unload 검사는 별도로 적용된다. 네 신규 회귀 case가 reserved-zero/정상 populated/잘못된 끝/stamp0 부분 populated를 다룬다.

수정 전 source59331/a84146013257f7c21cc8e7229daa2218070fbd0b96b88320ea51e46dc12a7e59, 첫 plan/failure 및 test snapshot을 보존했다. 수정 materialization은 별도 plan/script·실제 수정본으로 exit0(chunk240f24)였다. **Materialization2회와 pytest1회는 서로 다른 실행 기록**이며, 같은 소스의 조용한 재시도나 pytest3회로 바꾸지 않는다. 두 materializer는 기존 local builder를 제한된 효과 guard 아래 읽고 새 candidate만 생성하는 경로이며 vendor code를 load/import하지 않는다.

656–694행은 공급 archive pin 및 member bytes를 확인해 고유 artifact/member/path31개와 canonical import digest를 생성한다. CPython DLL/PYD29+wheel native2에 관측31개가 정확히 대응함을 별도 metadata 대조로 확인했다. Normal DLL row236/delay row1, symbol4563이며31개 static_imports_sha256가 각 imports의 canonical digest와 일치한다. 모든 resolution/dynamic/API-set/OS/forwarded-export/closure 표시는 UNKNOWN이다.

Native 선택 수와 관측 수가 같고 각 관측에 artifact/member/path/length/SHA가 정확히 하나 대응하며 metadata digest도 같아야 한다. collect:706–709가 재계산된 전체 관측과 선언값을 비교하고 이 선택 gate를 staging 전에 호출한다. Positive 시험은 구조 metadata 결합만 검증하며 실제 runtime/signature/publisher 선택을 발급하지 않는다.

Immutable basis d4626c6adf1aca9da335148e08d0cc927fafa519e81a441d8810a6b48b0d0d2d 대비 새 관측 목록 외 delta는 현재 builder pin/길이·지정 provenance뿐이었다. 기존 CPython/package mapping은 동일하고 policy/qualification은 바뀌지 않았다. Fixed path/canonical bytes 비교/no CLI-env override/no historical fallback을 유지하며 현재 candidate digest를 builder에 내장하지 않아 hash cycle이 없다.

## 실제 결과·사후 확인

Raw stdout117/83dbf47e2150c89100f27b6663e5f32446f48434e502647a366a9b0ecd02b105는 “48 passed, 71 deselected in 10.77s”, stderr0/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855다. **48PASS/0FAIL/0SKIP/71deselected, pytest attempt1**을 수락한다. Deselected71은 이번 PASS가 아니다.

Child22116 EXITED/exit0, terminal7b3474376708ef6af83e9f5db0b4f3b3cb5c645667dd3082b2380bb9bc4a2abb 및 post-check INPUT_AND_TARGET_PINS_UNCHANGED를 대조했다. Wrapper PID64304는 intent/process에서 확인했고 wrapper exit0·session87217 최종f9345e는 pinned result의 실행 기록에 근거한다. Reviewer가 해당 session을 재연하지 않았다.

정확 argv는 프로젝트 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_builder_binding.py -k pe_imports --tb=short, cwd=root다. 기존 효과 차단 fixture와 direct WaitForExit/raw drain/child-only 환경·exclusive/fresh evidence guard는 유지됐다. 첫 충분 PASS로 사이클 종료, 추가 시험0이다.

원본 UTC: intent2026-10-31T07:33:08.6663156+00:00, process07:33:08.7124727, child완료07:33:20.1852392, post07:33:26.6783974는 모두 +00:00이다. Post는 KST16:33:26.6783974+09:00과 같다. Result의 completed_utc07:34:24.9011097은 별도 결과 기록 시각이며 child terminal 시각으로 대체하지 않는다.

독립 핀 대조: submission source2/artifacts25, plan artifacts35/source12, raw2 모두 일치. Target297개 exact path/length/SHA/파일 집합 차이0, 대상 조상 non-reparse, 새 cache/stop/두 번째 pytest absent. 기존 history·policy·snapshot·실패 기록을 보존했다. Base RECORD closure는 기존 실행기 검토/기록을 재사용하고 재실행하지 않았다.

## 범위·후속

기존 Helmholtz01a19007-cd07-7742-8418-7b49b28d2ca0를 PE parser·delay 수정의 독립 readonly 부분에만 재사용했고 finding0 완료 후 close했다. Parent08은 metadata 선택 결합/basis delta/materialization 및 실제48결과·핀을 담당했다. 상 난이도로 한정 검토 가능했으며 전체 설계로 확대하지 않았다. 별도 품질 finding은 없다.

Own NEW 리뷰1개 외 reviewer/worker 제품 수정·Python/import/실행·pytest·vendor/native·download/install/extract/build/compiler/DB/ACL/delete0/NOT_RUN. Shared TASKS/board 쓰기·WinError5 재시도0. 완료9/18/44/67 및 공급 전체 감사는 반복하지 않았다.

PM은 정적 관측 소스+기록48PASS를 한정 채택하고 다음 기존 미완료 개발을 연결할 수 있다. Full closure/API-set/dynamic load/OS/forwarded exports·공급서명/publisher/runtime/toolchain/namespace qualification은 UNKNOWN, runtime_files=null·policy UNCONFIGURED·제품/native HOLD다. 실제 build/native 권한·Phase3/E7/actual02 및 역사 소진 기록은 바뀌지 않는다.

