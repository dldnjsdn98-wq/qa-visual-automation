# Desktop B D-B-01/02 — Reviewer08 독립 설계 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
Requested gpt-6.1-sol/xhigh; actual unverified. Branch/commit null/null.

**CHANGES_REQUESTED_DESIGN_ONLY / 필수 수정 F1 한 건.**
closed-startup/1의 생산자·소유권·wire 방향은 수락 가능하다. ACK에서 끝나는 파일 보호 수명을 먼저 보완해야 한다. 이 검토는 source 작성 활성화, native 실행, 설치 또는 제품 수락을 대신하지 않는다.

## 입력과 읽기 범위

주 입력은 C:/Dev/qa-visual-automation/.orchestration/handoffs/ARCH-OCR-001-02-desktop-B-boundary-20261031-01.md — 29459 bytes / SHA256 a1664f39d60071ca2065ed8d4ceee1e5e461485b6d8a26a835cd9cb325539f97. 전체 읽기와 strict UTF-8/hash 확인을 재사용하고 모든 절을 검토했다. 아래 행 번호는 이 고정 입력 기준이다.

정확 연결점만 추가 확인했다.

| 입력 | bytes / SHA256 | 확인 범위 |
| --- | --- | --- |
| .orchestration/handoffs/BACKEND-OCR-001-03-desktop-B-producer-20261031-01.md | 28887 / 25569435a349ce6882855c1c6ea6195301a330e75af167a9280c382120e0d01f | entry graph, 양방향 native peer, 원 child handle, lifecycle 및 source 시험 경계 |
| .orchestration/handoffs/FRONTEND-OCR-001-04-desktop-B-consumer-20261031-01.md | 8271 / bda2b40eeb536ef0ea8afaaf0f525dd6fa302d850d56a7ce220149eee4a5e303 | producer 기대값, native delivery, retained binding/loss와 renderer admission 분리 |

두 보조 입력의 전체 bytes/hash와 조상 non-reparse를 확인했으며 전체 재감사로 확대하지 않았다. Live AGENTS는 38308 bytes / c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739로 기존 입력과 일치한다. 역할 prompt도 읽었다. r3 전체, 다른 채팅, E7/D1 완료 조사와 과거 시험은 재개하지 않았다.

## F1 — ACK 이후에도 실행되는 코드의 파일·slot 보호 수명을 고정할 것

**P1 / owner02 설계 delta, 구현03, consumer04 연계.**

주 입력 99행은 write/delete sharing을 막는 검증 파일 handle, ancestor rename/reparse 방지 및 DLL 검색 제한을 요구한다. 그러나 109행의 명시 수명은 **“검증부터 ACK까지”**다. 실제 종료는 164–165행에서 두 ACK 뒤 revoke/close/positive owned exit 순으로 일어난다. 111행의 loss 시 revoke와 UNKNOWN handle 유지는 정상 ACK 뒤 보호 해제 시점을 고정하지 않는다.

그대로 구현하면 양쪽 ACK 뒤 파일·slot 보호를 놓고도 Python/Electron 종료 callback, 지연 import/DLL load 또는 관련 descendant가 실행되는 해석을 허용한다. 최초 검증한 파일과 이후 로딩되는 코드의 결합이 끊길 수 있다. private 진단이고 renderer가 없어도 ACK는 실행 종료 증거가 아니다. 실제 교체나 공격을 관측했다는 판정은 아니다.

필수 delta는 다음과 같다.

- 검증 runtime/DLL/stdlib/archive/main/addon 및 필요한 slot/ancestor 보호를 ACK, lease revoke 또는 pipe close로 해제하지 않는다. 실제 관련 코드가 실행될 수 있는 동안 같은 검증 association과 검색 제한을 유지한다.
- 정상 해제 조건을 필요한 owned A/M·descendant의 positive exit와 관련 overlapped I/O completion/drain에 연결한다. journal CLOSED flush 후 root lock을 마지막에 놓는 기존 순서를 유지하고, 보호 lease의 명시 owner와 해제 순서를 call graph에 넣는다.
- exit/drain이 UNKNOWN이면 필요한 파일·process·slot reference와 lock을 유지하고 relaunch0으로 처리한다. B 사망 시 OS가 handle을 닫는 경우까지 존속한다고 주장하지 말고 기존 별도 native containment/recovery gate에 남긴다.
- 후속 source 시험은 ACK 직후에도 lease가 살아 있음, 한쪽/양쪽 ACK 후 지연 종료, cleanup timeout/UNKNOWN에서 조기 해제0, 실제 owned completion 뒤 정상 해제 순서를 검증한다. fake OS의 source 순서 검증과 실제 Windows sharing/ancestor 보호 자격을 구분한다. 지금 시험을 실행하라는 지시는 아니다.

02가 §§5/8의 해당 수명과 owner를 짧게 고치면 이 항목만 다시 확인할 수 있다. 전체 trust/wire 조사나 완료 시험을 반복할 필요는 없다.

## 나머지 경계 판단

**실제 성공 경로와 코드 신원.** 전용 sealed B/A host → import 전 runtime 검증 → isolated embedded Python → 실제 installed V → locked-current 재검증 → durable epoch → suspended children/Job/등록 → private peer/context/ACK → positive exit의 연결은 구체적이다. 일반 interpreter hash, trusted=true provider, parser만 있는 all-deny 대체를 배제한다. B 확정 → addon에 B digest 고정 → M/catalog 확정 순서는 self-hash 순환을 피한다. 소스는 아직 미구현이며 adapter 실재·성공을 검증한 것은 아니다.

**동적 expectation.** B image의 독립 build expectation, native 자기/peer 관측, V/root/epoch/owned spawn을 수행한 B의 동적 값을 구분한다. 동일 미인증 frame을 다시 hash한 expected로 비교하지 않는다. signed catalog·자기 main/addon·원 child handle의 association을 production 구현에서 그대로 보존해야 한다.

**같은 Bhost의 A role.** 같은 image digest만으로 B 역할을 증명할 수는 없다. 이 설계에서 역할 권한은 신뢰한 sealed 코드의 닫힌 dispatch와 producer 경로에 의존한다. A는 api_supervisor의 client registry/ACK/close에 한정하고, B coordinator만 root/epoch/spawn/context authority를 생산하는 계약으로 읽었다(43/74/119/153–163행). 임의 script/debug 진입과 untrusted frame의 role 승격을 금지하므로 같은 실행파일이라는 사실만으로 별도 취약점을 확정하지 않는다. 후속 source 리뷰에서 A 진입이 B coordinator/provision/publication을 호출하지 않는지 확인해야 하며, native image 일치만 검사하는 구현으로 축소하면 수락할 수 없다. 동일 사용자 injection/광범위 handle 복제까지 방어한다는 주장은 없다.

**direct M·Job·epoch.** B가 pipe client를 원래 소유 child handle/creation/artifact/role에 대조하므로 진짜 B query handle을 얻은 direct M만으로 등록되지 않는다. inherited handle은 제한 query/synchronize만 허용하고 Job assign-before-resume, durable launch intent, positive exit와 root release LAST를 분리한다. 두-record epoch의 flush/readback/overflow/ambiguous-write/미종료 intent는 fail closed다. 실제 NTFS 전원 장애 내구성, nested Job/B death containment는 미검증 native gate다.

**wire와 취소.** closed-startup/1의 정확 key set, u63 decimal string, FILETIME bit 보존, byte/depth 제한, duplicate/extra/truncated/late 입력 거절과 공유 5s handshake/별도 10s cleanup은 해당 private profile에 한정해 일관된다. CONTEXT/ACK는 등록만 의미하며 PG/API/renderer/WRITE 권한을 만들지 않는다. CancelIoEx 요청, ACK, pipe close, GC를 drain/exit로 쓰지 않는 처분도 유지한다. source 구현 시 양쪽 parser가 같은 고정 wire를 소비해야 한다.

## 추가 경로와 source batch를 닫는 조건

추가 여섯 경로는 sealed host/build, 실제 verifier, 최초 provisioner, 공개 policy와 exact dependency lock에 각각 대응한다. 첫 genuine 경로에 필요한 producer를 명시한 비례적인 분해로 판단하며 단순 helper를 늘린다는 이유로 거부하지 않는다. 03 기존10+추가5, 04 기존9, PM public trust-policy1의 소유권은 **제안**이다. PM 채택 전 예약·생성·구현을 활성화하지 않는다. Provisioner 소스 작성과 실제 root/ACL 생성은 별도다.

F1 보완 및 PM exact 범위 채택 뒤 **연결된 production 소스 작성과 제한된 관련 시험**을 배정할 수 있다. 실제 signer/설치 전체가 완성될 때까지 소스 작성을 보류할 이유는 없다. 반대로 미선정 dependency와 trust 값만으로 지금 genuine 성공·시험 완료를 선언할 수도 없다.

- 03은 같은 batch에서 표준 TUF library/API·crypto·CPython artifact의 exact pin과 offline accepted-current 정책을 verification-lock/실제 verifier 호출에 결합해야 한다. 이는 내부 기술 결정이다. 현재 환경에 해당 dependency가 설치됐다는 증거는 없다. 시험 실행 전 가용성을 정확히 확인하고 미충족이면 해당 시험을 NOT_RUN으로 남긴다. 설치·대체 runtime 사용을 묵시 활성화하거나 fake verifier/skip 결과로 성공을 대신하지 않는다.
- 유효한 암호 fixture는 test 전용 anchor/artifact로 같은 verifier 검증 body의 성공·거절을 검사할 수 있다. 제품 host의 release anchor 선택 경로는 바꾸지 않아야 한다. test anchor 주입 경로가 production B entry/CLI/env에 도달하지 않는지도 source 수락 조건이다. mock OS/publisher/channel 결과는 source 연결 증거에 한정한다. native signed-install 성공으로 승격하지 않는다.
- Windows11 x64/local NTFS는 첫 진단 target 후보로만 다룬다. 전체 제품 지원 플랫폼 축소, 실제 공개 TUF root/publisher/custodian와 provisioning 책임은 별도 제품·배포 선택이다. 공개 값 미확정은 배포 build/실기동 차단이며, 사용자에게 추상적인 승인 질문을 다시 만드는 이유는 아니다. PM은 실제 배포가 필요할 때 구체적 후보·영향·필요한 최소 결정을 준비한다.
- 실제 frozen host/Win32 pipe·Job/파일 보호·durability/Electron ABI/package 서명·반입·설치·기동은 별도 exact native gate다. 이 리뷰나 짧은 fake 시험으로 해소하지 않는다. UI/API 없는 CLOSED_STARTUP_REGISTERED_AND_EXITED는 private 등록/종료 시험 결과만 의미한다.

현재 처분은 **F1 수정 요청**이며 source/test batch 활성화는 PM 판단으로 남긴다. public trust/dependency 선택을 무기한 선행 문서 조사로 늘리거나 UI/API 제품 완성을 주장하는 처분은 추천하지 않는다.

## 수행·결과·인계

변경은 이 own NEW handoff 한 파일뿐이다. 지정 문서 읽기·hash/조상 non-reparse 확인과 이 문서 작성·전체 재독·strict UTF-8/hash 확인만 수행했다. 제품/03·04/shared/config/권한/ACL/DB/Git 변경0, 설치·삭제0. 실제 실행 시험은 **NOT_RUN**이다. Runtime/native compile/host 조사/network/DB/API/앱 실행0. E7/D1 완료 조사나 과거 UNKNOWN/소진 grant를 재개·초기화하지 않았다.

다음 owner는 PM →02의 F1 한정 수명 delta →08 해당 수정 확인 →PM이 exact03/04 source+짧은 시험 batch 채택 여부 결정이다. 승인된 역할 조율 전달에는 별도 전송 허락을 요구하지 않는다. 전달 성공, 수정 착수, 설계 수락, native qualification과 실제 앱 성공은 따로 기록한다. Phase3 BLOCKED/E7 UNKNOWN/actual02 NOT_AUTHORIZED/D1 terminal UNKNOWN·NOT_READY를 유지한다.
