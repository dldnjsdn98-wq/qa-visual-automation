# BACKEND-OCR-001 — B 설치계획 delta 독립 검토

2026-10-31 Asia/Seoul. Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
실제 cwd/root C:/Dev/qa-visual-automation 일치. 상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**ACCEPTED_INSTALL_PLAN_PREPARATION_DELTA_ONLY / 필수 finding 0.** 공개 제품 pin과 단계별 계획·명령 의미를 한정 수락한다. NOT_EXECUTABLE / EXECUTION_HOLD를 유지하며 bootstrapper 취득·layout 실행·설치·native 수락으로 확대하지 않는다. 원문 정정이나 새 문서 체인은 필요하지 않다.

대상 C:/Dev/qa-visual-automation/.orchestration/handoffs/BACKEND-OCR-001-03-toolchain-install-plan-20261031-01.md 전체를 읽었다. 13639 bytes / SHA256 d5b33cd9273c856b0b75b25a07a837656fd35f3d5aceec761ed03c28dad645ca가 일치하며 대상/조상 nonreparse도 확인했다. AGENTS hash는 a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696이다. 완료 acquisition-options 및 실패 증거는 재감사하지 않았다.

## 공식 HTML 대조와 최소 판정

- 공식 Fixed version bootstrappers 표에 Current17.14.44 / 2026-10-29 / build17.14.37827.9 및 해당 Build Tools 링크가 있다. 이를 Evergreen 또는 VS2026 링크와 구분한 제품 출처 지정은 맞다. 링크된 바이너리는 열지 않았다. 이 행은 host 설치값이나 취득 bytes/signature/hash 확인이 아니다. [Release history](https://learn.microsoft.com/en-us/visualstudio/releases/2022/release-history)
- 선택 component 두 개와 그 필수 종속만 layout으로 취득하는 D 방향은 유효하다. layout 생성은 bootstrapper 실행이며 단순 다운로드가 아니다. 설치 전에 manifest/closure/크기·제품 대응을 확인하고 I를 별도로 판단한다는 경계가 적절하다. layout은 이후 유지보수에도 필요하므로 임의 이동·삭제하지 않는다. [Local layout reference](https://learn.microsoft.com/en-us/visualstudio/install/create-an-offline-installation-of-visual-studio?view=vs-2022)
- 최근 bootstrapper의 최신 Installer 사용과 고정 제품 버전은 별개다. `--wait`는 bootstrapper용으로 setup.exe에 치환할 수 없다. `--noweb`는 누락 payload를 온라인으로 보충하지 않지만 update 확인 통신 전체를 차단하는 보장은 아니다. `--quiet --noUpdateInstaller`는 엔진 업데이트 필요 시 비영 종료하도록 한다. `--norestart`는 필요한 재부팅을 미룬다. 원문의 설명과 부합한다. [Parameters](https://learn.microsoft.com/en-us/visualstudio/install/use-command-line-parameters-to-install-visual-studio?view=vs-2022)
- 종료0은 명령 완료 범위다. 3010은 사용 전 재부팅 필요, 1641은 재부팅 시작 결과이므로 원문의 HOLD/예상 밖 사건 구분이 맞다. 실행 중단·UNKNOWN을 자동 kill/retry/repair로 바꾸지 않고 소유 실행 종료 확인 전 NO_OVERLAP을 유지하는 범위도 적절하다. [Exit-code reference](https://learn.microsoft.com/en-us/visualstudio/install/use-command-line-parameters-to-install-visual-studio?view=vs-2022)

## 실행 전 잔여와 권한 구분

현재 D/I는 placeholder가 있는 문법 초안이다. 취득 bootstrapper bytes/signature/hash·Installer engine·catalog/channel/response·실제 MSVC/SDK servicing payload·필수 closure·drive별 비용은 아직 미확정이다. D 결과를 고정한 뒤 I의 실제 인수/선택 파일을 결합해야 한다. 초안 I의 `--installPath`만으로 새 독립 instance나 기존 shared 구성 무영향을 보장하지 않는다. 원문은 충돌/shared 영향이 설명되지 않으면 HOLD하며 이 점을 숨기지 않는다.

단계1 파일 취득은 bootstrapper 실행과 다르고, D의 Installer 초기화/업데이트/system/cache 영향은 별도 실행 범위에 들어가야 한다. D 승인은 I 승인도, native build/qualification 승인도 아니다. 15분/60분/60분은 활성화 전에 확정할 예산 후보이며 전체 vendor/OS hard 종료 보증이나 강제 종료 허가가 아니다. 최종 명령·관찰·안전한 로그 요약·종료/UNKNOWN 처리는 기존 실행 절차에 결합하면 되고 추가 framework/task는 필요하지 않다.

사용자에게 필요한 잔여 입력은 기존 지시에 이미 없는 실제 허용 host/설치 범위·경로 선택, 관리 및 사용권 판단 책임/결론, 자원 예산과 유지보수 제약 등 사용자·관리 주체만 정할 수 있는 부분이다. UNKNOWN이면 알려진 담당 역할만 먼저 받아 내부 조율을 진행할 수 있다. 현재 source에서 모든 상세 환경 기록을 즉시 필수로 요구하거나 공개 버전으로 실제 설치 상태를 채우지 않는다.

반대로 공개 출처 URL 식별, artifact 검증 설계, exact command/quoting·상한·owner 고정, 필요한 한정 preflight 제안, 취득 후 manifest/의존/크기 대조는 내부 준비다. 이 항목들을 다시 일반적인 계획 준비 승인 질문으로 전환하지 않는다. 실제 host 관측이 필요하면 정확 대상·목적·명령 범위를 먼저 준비해야 하며 이 리뷰로 조회를 시작하지 않는다. 설치 적용 라이선스 전문/자격, 실제 OS/권한·기존 instance·여유량은 아직 확정하지 않았다.

**B 문서 준비는 이미 승인됨, A 기록은 선택 입력, 이전 B 준비 동의 질문은 SUPERSEDED, 이번 작업의 WAIT_USER 전환 없음.** 이 문서의 입력 패킷은 향후 실제 취득/설치 범위 결합용이다. 현재 일반 준비 허락이나 미완성 I 설치 승인을 사용자에게 묻는 패킷으로 쓰지 않는다. 구체 download/layout/install 승인이 실제로 필요할 때만 완성된 해당 단계 범위로 조율한다.

이번 변경은 이 NEW 리뷰 파일 하나다. 실제 수행은 대상 MD/AGENTS identity·경로 확인과 공식 HTML 문서 읽기뿐이다. 바이너리 링크 접근/취득, host/registry 조회, 소진 caller 재시도·fallback, 시험·설치·native/build·제품/shared 수정·권한 확대0 / NOT_RUN. 기존 UNKNOWN/noRetry/noReset/noFallback 및 compilerSDK null/qualification HOLD를 보존한다. PM은 이 준비 delta를 한정 채택하고 승인된 내부 구체화를 이어갈 수 있다.
