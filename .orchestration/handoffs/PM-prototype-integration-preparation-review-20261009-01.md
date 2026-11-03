# REVIEW-OCR-001 /08 — 환경 준비안의 한정 독립 검토

현재 루트 C:/Dev/qa-visual-automation. Owner03/05 새 preparation 제출을 PM이 접수한 뒤에만 활성화한다. 현재는 대기이며 완료된 초기형 소스·43 UI 검사를 다시 실행하지 않는다.

판정 범위는 사용자가 다음 선택을 할 수 있을 만큼 준비안이 정확하고 실제 실행 효과가 명확한지다. 다음을 각 owner의 고정 제출과 현재 지정 소스에 대조한다.

- DB: 과거 qa_visual 및 postgres_data 보존. 새 DB·저장소의 이름 충돌/기존 내용 존재 시 중단, 설정 override의 적용 범위, 자격증명 비노출, 명시 대상·권한 확인 없이 migrate/start하지 않는 단계 구분. 선택을 위한 명령 초안과 실행 승인 구분.
- OCR: 역사적 qualification과 현재 runtime/파일 접근/패키지 설치 사실 구분. 실제 제공 가능한 interpreter·wheel·모델 경로/버전/핀만 제시. 접근 거부 원문과 미확인 해시는 보존. 과거 assertion을 새 현재 환경의 실행 허가로 복제하지 않음.
- 최소 사용자 결정이 구체적이며 후속 첫 실행 범위·위험·결과 회신 방법이 명확한지 확인. 이미 소진한 UI 권한 재사용, 파일 읽기 차단 우회, 새 포괄 hostprobe·설치·실제 OCR 실행은 불가.

필요한 범위만 ACCEPTED 또는 CHANGES_REQUESTED로 보고한다. preparation 수락은 설치·서비스·DB/native 실행과 제품 수락이 아니다. 실제 명령은 실행하지 않는다. 새로운 코드가 있다면 정적 검토 및 제출된 합성 증거를 검토하고, 필요한 추가 테스트가 있어도 기존 횟수·실행 조건을 확인한다. 신규 테스트를 임의 반복하지 않는다.

03/05 코드·공유 상태를 수정하지 말고 자기 report/handoff만 작성한다. 중/requested gpt-6.1-sol medium, actual unverified. 명시적으로 비중복 검토가 도움이 되면 기존 난이도표에 맞는 서브에이전트 지원을 사용한다. 판정 책임은08. 삭제 없음, Commit/Push 없음.
