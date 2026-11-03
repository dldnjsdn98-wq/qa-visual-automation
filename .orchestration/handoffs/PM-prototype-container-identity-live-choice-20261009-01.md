# PM — 검토 완료된 컨테이너 확인의 실행 선택

현재 루트 C:/Dev/qa-visual-automation. 기존 BACKEND-OCR-001 준비와 REVIEW-OCR-001 독립 검토를 PM이 접수했다. 판정 ACCEPTED_PREPARATION_ONLY, findings[]. 이 문서는 실행 선택을 위한 구체안이며 실행 활성화가 아니다.

## 정확 대상·명령

Windows 로컬 Docker named pipe npipe:////./pipe/docker_engine에서 qa-visual-automation-postgres-1 한 컨테이너만 1회 formatted inspect한다. 이름, Compose 프로젝트 작업 경로, 5432/tcp의 포트 매핑만 확인한다. 예상값은 프로젝트 C:/Dev/qa-visual-automation 및 127.0.0.1:5433이다. 비밀번호 입력/DB 접속/전체 컨테이너 목록/환경변수 값/전체 inspect JSON 출력은 없다.

동의와 PM 활성화 이후에만 일반 Windows PowerShell에서 실행할 고정 명령:

```powershell
& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-container-identity-20261009-01/container-identity.ps1'
```

고정 스크립트 5000 bytes / SHA256 e38950df36530258eaec0c7cac07eed160a1d2374eced12fcc4e0b2b905e447c. 관리자 실행/설치/서비스 시작/설정·계정·ACL 변경/DB 생성/삭제/Commit·Push를 포함하지 않는다. 실행 상한 1회, 자동 재시도 없음. 현재 실제 호출0이며 활성화false다.

## 실행 전에 알아야 할 한계

- 시간 제한과 메모리 상한, 자동 종료 기능이 없다. Docker가 응답하지 않으면 계속 기다릴 수 있고 출력은 수집 후 검사한다. 원문 출력은 내부 메모리에 일시 존재할 수 있으나 사용자 출력/보고서에는 전달하지 않는다.
- 중단하거나 오류가 나도 자식 프로세스 종료를 보장하지 않는다. 불확실한 경우 재실행·겹쳐 실행하지 말고 그 상태만 알린다. 임의 다른 runtime/pipe로 바꾸지 않는다.
- Windows PowerShell5.1의 실제 실행·Docker 인자/템플릿 동작은 미실행이다. 정적 및 순수 합성 검증을 실제 조회 성공으로 해석하지 않는다.
- METADATA_MATCH는 선언된 설정값의 일치다. 현재 포트의 실제 소유, 실제 DB 신원·접속 권한·쓰기 안전을 입증하지 않으며 기존 DB 스크립트의 YES 입력이나 재접속을 자동 허용하지 않는다.

완료하면 안전한 JSON, exit_code, 실행 횟수와 시각, 프롬프트 복귀 여부만 회신받는다. 비밀번호·환경변수 값·임의 Docker 원문은 받지 않는다. 응답하지 않으면 재실행 없이 미복귀 사실만 알린다. 누락/불일치/오류/권한 차단은 STOP이고 우회하지 않는다.

## 사용자에게 한 번 전달할 선택

`준비와 독립 검토가 끝났습니다. 기존 Docker 컨테이너 하나의 이름·프로젝트 경로·포트만 비밀번호 없이 1회 확인합니다. 설치·시작·설정 변경·DB 접속은 없습니다. 다만 시간·메모리 상한과 자동 종료가 없어 멈추면 계속 기다릴 수 있고 중단 후 자식 프로세스가 남을 수 있습니다. 결과가 일치해도 DB 소유 증명은 아닙니다. 이 한계를 알고 일반 PowerShell에서 이 점검을 1회 실행하는 데 동의하시나요? 동의 전에는 명령을 실행하지 마세요.`

새 확인이 필요한 이유: 직접 인간 01a12021-1250-7f42-a91e-ba1c5d35a8b1의 `넹`은 바로 앞의 준비 방향 선택에 대한 답이며, 무기한 대기·자동 종료 부재를 포함한 구체 실행 선택은 아직 하지 않았다. 같은 방향 선택이나 이미 동의한 추가 DB1회 의사를 다시 묻는 것이 아니다. 기존 DB 소유 UNKNOWN/추가DB활성화false는 유지한다.

## 검증 증거와 상태

독립 report6250/c922dc23c3cbc4b01820c11a4e82587181ddf7e2d43997322e35ea1487171e0b, handoff2359/a832b1c5edeab4b609ab26f4f08367eb932f5e6d217a7b292482c581b7612a2e; 이름은 REVIEW-OCR-001-08-prototype-container-identity-20261009-01.md, 각각 reports와 handoffs. PM 전체 읽기와 고정 크기/해시 대조 완료.

Owner parser오류0 및 합성10건 PASS, Reviewer 최초 harness 실패1(함수 scope, 입력0) 후 순수 reducer3입력 PASS를 각각 귀속한다. 성공 검증2건과 실패 harness1건을 모두 보존하며 실패를 숨기거나 새 횟수 권한으로 바꾸지 않는다. 추가 시험 없음. PM은 파일/상태 확인만 실행; Docker/host/provider/DB 조회 NOT_RUN. 기존 Phase1/2 ACCEPTED, Phase3 IN_PROGRESS, fullQ0 NO_GO/product12AC NOT_RUN 유지. PM requested gpt-6-astra/medium, 역할03/08 gpt-6.1-sol/medium; actual unverified.
