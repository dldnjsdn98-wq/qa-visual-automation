# BACKEND-OCR-001 /03 — fixed metadata invocation stopped before child

**UNKNOWN_STOP_NO_OVERLAP / caller exit1.** PM exact caller를1회 실행했다(tool a41918, completed exit1; wrapper56404).08 review416bac8562114eeba7db29341522f800d97cafa69686b844040a3abea46c2ae0 전체읽기/hash와 plan5dcb4babfa326c69ca681f1f36c7e975e582495adabd18422b29d003a760409c/입력6pins/제출핀/새 출력 부재/과거 owned exit 증거를 먼저 대조했다(tool b99068). 소스 변경0. Requested sol/high, actual unverified.

Sanitized terminal의 failure_stage=VSWHERE_FILE, failure_code=HOST_PATH_ABSENT_UNKNOWN이다. 승인된 고정 경로 또는 그 조상의 해당 attribute 조회가 부재로 끝났다는 범위이며 **VS/MSVC/SDK 미설치 판정이 아니다**. 대체 경로나 registry view/key를 찾지 않았다.

이 중단은 child Start 이전이다. terminal.child=null, process.json 부재, vswhere Start0, termination_requests0, timeout=false. MSVC default/cl/link metadata 및 SDK registry read0, metadata candidate도 생성되지 않았다. Rawstream은 설정되지 않아 digest array가 비어 있고 io_drained=false, collector post_input_pins=false다. 이를 EOF/drain/cap 성공으로 표시하지 않는다. Run에는 CreateNew intent.json602 bytes와 terminal.json762 bytes만 있으며 raw bodies/private root/원문 오류 파일은 없다. CLI도 고정 UNKNOWN 문구만 출력했다.

후속 owner 검증(tool a894ce)은 **workspace 입력6pins와 저장된 정제 기록만** 읽었다. Intent/terminal wrapper PID+nonce가 일치하고 fixed source/plan/product/candidate pins가 불변임을 확인했다. 이 별도 rehash를 collector postpin 성공으로 대체하지 않았다. Host 경로 재확인/새 command/다른 root/runtime/key/fallback/설치·download/pytest/native/build/ACL/계정/delete/push0, 제품/공유정책 변경0.

정확 caller1회 권한은 소진됐고 재시도/reset/overlap은 하지 않는다. Stream bound/EOF/JSON/MSVC/registry/timeout·Kill 분기는 이번 실패 경로에서 실행 검증되지 않았다. Actual toolchain identity·compiler/SDK candidate null·signature/ABI/compatibility UNKNOWN/operational HOLD 유지. 다음은 PM/08의 이 실패 범위 결과검토와 PM/02의 **별도 정확 입력 경로 판단**이며 자동 대체조회·설치나 외부 사용자 대기로 전환하지 않는다. run-result.json/run-submission.json에 정확 pins를 제출한다.
