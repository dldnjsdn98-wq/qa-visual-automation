# D1 invoke terminal evidence delta — Reviewer08 최종 인계

2026-10-30 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
Requested gpt-6.1-sol/high / actual unverified / branch·commit null/null. 모델 전환·재시작 없음.

**ACCEPTED_EVIDENCE_DELTA_ONLY / 필수 문서 수정 0 / M1 미충족 / D1 UNKNOWN / 연결 구현 NOT_READY.**

보고서: C:/Dev/qa-visual-automation/.orchestration/reports/REVIEW-DESKTOP-D1-invoke-evidence-20261030-01.md.
검토 입력: .orchestration/handoffs/ARCH-OCR-001-02-D1-invoke-evidence-20261030-01.md, 14125 bytes / SHA256 1e137921363f8dd94fd7b7d327e2c169705d32e529ab658206999cb2cf70d757. whole-read/PM pin/최종 hash 일치. 기존6270dc feasibility와 bab350ef 통합 준비 판정 재사용; 전체 재심 아님.

02 원 turn 01a18d2e-a49b-72b3-8549-e81693f04267 한 개를 읽고, web 반환 본문은 동일 local session의 기존 네 출력(행6986/6993/7000/7009)에서 관련 source L 행만 대조했다. 원 call ID와 근거 위치는 보고서에 있다. 새 URL 요청·실패 URL 재조회·mirror/latest/main·다운로드·대체 runtime 우회 0.

독립 확인한 양성 delta: C1 current renderer context/frame에서 associated remote 획득 및 weak context 보관, C2 RFH binder가 같은 RFH로 handler Create, C5 matching 또는 empty context의 release에서 remote.reset 및 cleared remote의 후속 Invoke error guard. C4 rest argument array→V8 serialization→native Invoke→ConvertToV8/dispatch와 converter의 실제 Deserialize도 확인했다.

이를 already-sent/queued invoke purge, browser disconnect가 rearm보다 먼저 처리됨, 매 문서 RFH identity 교체 또는 originating document incarnation 보장으로 승격하지 않은 문서 처분이 타당하다. ElectronFrame 앞 ordering 주석은 별도 ElectronApiIPC.Invoke teardown 보장이 아니며 observer forwarding을 IPCRenderFrame override caller로 오인하지 않았다. 조건부 오귀속 interleaving은 입증/배제되지 않았으므로 반례 FAIL·취약점·불가능/D1 PASS 주장 모두 없음.

**정확 M1:** old-context remote reset과 문서 교체 후 모든 old queued invoke가 원 문서 귀속을 유지하거나 새 same-origin rearm 문서 handler의 수락 전에 거부됨을 증명할 context-release/receiver-disconnect/enqueued-dispatch/delivery-RFH/rearm ordering 사슬. 이 native 연결은 여전히 미확인이다.

DEPS의 Chromium156.0.8078.49 pin 및 patch hook, named manifest/patch의 pending-site-instance hook을 확인했다. pinned render_frame_host_impl.cc의 기존 원 반환 Internal Error 및 'is not accessible via this tool'는 문서와 일치한다. HTTP/account/ACL/승인 메타데이터는 없어 account permission 진단이 아니다. 정확 missing link+획득 불가 pinned source를 식별한 terminal 종료는 수락한다. 파일 하나의 추후 확보만으로 M1이 자동 해소되는 것도 아니다. **새 검증 가능한 고정 버전 근거 없이는 동일 조사 재반복 없음.**

Raw bytes는 별도 미적격: SerializedValue size는 V8 transport envelope 경계이고 원 JSON request byteLength가 아니다. ValueDeserializer 관측은 동일 Uint8Array identity/backing ownership·zero-copy·subview/byteOffset 보존 증명이 아니다. 고정 V8 구현 및 실제 runtime 확인 없음. 향후 original bounded Uint8Array 전달→수신 정확 view/크기 확인→immutable owned snapshot→기존 raw preflight 요구를 유지하며 parse/stringify로 원 duplicate/encoding/byte-limit를 복원하지 않는다.

D1 UNKNOWN/NOT_READY, sender/admission/domain pending/dispatchAllowed=false 유지. B startup/private context·verified assets/resolver/MIME/CSP/adapter·build/dependency/lock 잔여 불변. source 활성화0, 다른 mechanism/window-per-generation 정책 자동 채택0. 다음 owner는 PM의 terminal evidence 결과 채택이며 새 근거가 생길 때만 필요한 delta를 정한다.

own NEW pair만 작성. 시험 전부 NOT_RUN/source·typecheck·build·native·browser·runtime·DB·HTTP 실행0, 설치/ACL/delete/Gitpush/shared4 변경0. 과거 source 성공 시험 재감사0. E7/DBclosureUNKNOWN/actual02NOT_AUTHORIZED/Phase3BLOCKED/과거실패·UNKNOWN·소진 보존. read_thread의 첫 maxOutput24000 인자 검증 실패는 지원 한도20000으로 수정했고 권한 차단은 없었다. 원 source 출력의 로컬 가공은 source별/행 범위를 바로잡은 결과로 대조했다.

최종 pair whole-read/strict UTF-8/전체 조상 non-reparse/bytes/fullSHA256 확인값은 PM 제출 메시지에 기록한다. 전달·PM 채택·구현·native qualification은 구분하며 최종 PM 채택은 아직 미확인이다.
