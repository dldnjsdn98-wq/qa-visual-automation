# ARCH-DESKTOP-001 — 설치형 전환 및 시작 업데이트 제안

2026-09-29 / Architect02 / DESIGN PROPOSAL, NOT ADOPTED.

## 1. 범위와 권고

사용자 요구는 외부 브라우저 없이 설치한 프로그램을 실행하고 시작 시 릴리스 업데이트를 확인하는 것이다. 내장 Web UI는 이 요구를 충족할 수 있다. 브라우저가 불필요하다는 요구만으로 오프라인·단일 사용자·Windows 전용을 확정하지 않는다.

**권고 최소안:** Electron + 기존 React UI의 정적 내장 renderer + 로컬 단일 운영자용 Python API/PostgreSQL 17/OCR/upload 프로세스 묶음. 최초 Windows 패키지 검증을 제안하되 Linux 배포와 기존 Windows/Linux OCR 계약을 삭제하지 않는다. 기존 신뢰된 로컬 운영 모델과 데이터를 유지하고, 원격 인증·공유 서버 운영·동기화를 첫 전환에 추가하지 않는 것이 근거다. '최소'는 변경하는 계약의 수이며 설치 크기가 작다는 뜻은 아니다. 별도 Docker나 개발용 Node/Python 설치를 최종 사용자에게 요구하지 않는 패키지가 목표다. 패키징·재배포 권한·정적 export·자원 한계는 아직 입증되지 않았다.

사용자가 다중 사용자/중앙 서버를 우선하면 이 권고를 다시 검토하여 인증된 원격 Backend안을 선택해야 한다. 중앙 서버나 클라우드가 이미 준비되어 있다는 가정은 하지 않는다. Linux OCR qualification이 미완료인 상태에서 Windows 패키지 성공만으로 전체 제품 AVAILABLE을 선언할 수 없다.

이번 산출물은 설계와 후속 작업 제안이다. 기술/OS/토폴로지/채널/호스팅/서명키/인증은 미확정이며, 구현·설치·빌드·테스트·키 생성·배포를 활성화하지 않는다. 순서는 정확한 제출본 → 기존 Reviewer08 독립 검토 → PM 명시 채택 → 별도 구현 활성화다.

## 2. 현재 증거와 기술 비교

현재 `frontend/package.json`은 Next ^16.1.0/React ^19.2.0, `frontend/next.config.ts`는 standalone이다. 클라이언트 Workspace와 hash navigation은 재사용성이 높지만 static export 성공 증거는 없다. `frontend/lib/api.ts`는 build-time API origin(기본 127.0.0.1:8001), credentials omit 및 browser File/FormData를 사용한다. `screenshots.tsx`의 pending OCR create는 sessionStorage에 있어 앱 교체 후 복구 보장이 부족하다.

`backend/app/main.py`의 CORS는 개발 origin에 제한되고 `/health`는 liveness, `/ready`는 DB SELECT 1이다. 이는 패키지/스키마/모델 호환성 검사나 접근 통제가 아니다. `overview.md`의 현 운영 모델은 trusted local single operator이며 project scope는 인증/인가가 아니다. `config.py`의 DB 설정과 상대 storage root를 설치 디렉터리에 그대로 적용할 수 없다.

`agent/screenshot_upload/config.py`, `runtime.py`, `lock.py`의 absolute spool, canonical origin binding, OS-held lock, 기존 identity/receipt 계약을 보존한다. OCR은 Python 3.12와 pinned native/model/profile 조합 및 both-OS qualification 계약을 갖는다. 라이브러리 라이선스가 모델 재배포 허가를 대신하지 않는다.

| 선택 | UI 재사용/빌드 | 크기·OS·운영 부담 | 판단 |
|---|---|---|---|
| Electron | React/DOM/CSS/hash 대부분 재사용, main/preload 추가. 정적 export 입증 후 내장 assets 사용 | Chromium/Node 포함으로 상대적으로 큰 shell, 지속 보안 패치 필요. 플랫폼별 서명/패키지와 Python·DB·OCR은 별도 검증 | 권고 기준안: 일정한 renderer 동작과 적은 UI 재작성 |
| Tauri | 동일 UI 정적 export가 적합, Rust와 narrow commands 추가 | shell은 상대적으로 작지만 Windows WebView2/Linux WebKit 등 의존성과 접근성 차이 검증 필요. 총 패키지는 OCR/DB가 지배할 수 있음 | export·WebView·sidecar 종료/업데이트가 입증되면 크기 우선 대안 |
| OS-native UI | domain/API 계약만 주로 재사용; 화면·폼·polling·접근성 재작성 | OS별 toolkit/build/signing; Web runtime 절감 가능하나 Python/DB/OCR 비용은 남음 | native widget 필수 요구가 없는 현재 최소안으로 비권고 |

크기·메모리·시작 시간 수치는 측정하지 않았다. static export 실패 시 별도 승인한 Electron+standalone Next sidecar 또는 renderer build 조정 중 선택한다. Next 서버를 자동 추가하거나 UI 전체를 다시 쓰는 결론으로 건너뛰지 않는다. 기존 Web-only 기능 확대는 HOLD다.

| 토폴로지 | 오프라인/사용자 | 장점 | 새 부담과 선택 조건 |
|---|---|---|---|
| 로컬 bundle: UI/API/PG/OCR/queue | 한 PC 한 운영자, 필요한 모델이 모두 배포·검증되어야 오프라인 OCR 가능 | 현재 로컬 계약과 데이터 위치 유지, 원격 계정 불필요 | 가장 큰 설치 파일, PG child/backup/native 자원 격리/모델 권리. 권고안이나 오프라인 완성 주장 아님 |
| 원격 Backend/PG/OCR + 로컬 shell/capture/queue | 공유 다중 사용자, 오프라인은 캡처·큐까지만; 조회/OCR 가용성 별도 | 중앙 DB/worker 운영, 작은 클라이언트 | 인증/인가/TLS/저장소 권한·개인정보·서버 운영/버전 혼재 신규 설계. 현재 무인증 API를 네트워크에 노출할 수 없음 |
| Hybrid: local OCR/cache + remote catalog/storage | 정책에 따라 부분 오프라인 | 장치 가까이 처리, 중앙 협업 | identity/sync/conflict/중복 job/모델 버전/데이터 소유권 복잡도 최대. 구체적 필요 전에는 비권고 |

## 3. 제안 프로세스·데이터 경계

Trusted bootstrap/updater가 단일 app coordinator를 시작하고, coordinator가 PG → API → worker/uploader → renderer 순으로 소유 프로세스를 관리한다. 개발 서버를 열거나 외부 브라우저를 띄우지 않는다. 설치 트리의 versioned immutable 실행 파일과 사용자별 영구 data root(settings, DB, originals, spool, durable pending requests, update journal)를 분리한다. 로그/partial download/cache는 데이터 보존 대상과 구분한다. 모델은 digest-addressed immutable component로 보존하며 pending job이 참조하는 이전 profile 자산을 즉시 삭제하지 않는다.

설치 디렉터리/current working directory 변경으로 DB·original·spool 위치가 달라지면 안 된다. 기존 경로는 탐지 후 명시된 import/mapping 절차에서만 변경하고, 원본을 이동/삭제하기 전에 별도 승인된 백업·복구 검증이 필요하다. cloud-synced 폴더를 PG data root 기본값으로 쓰지 않는다. uninstall/업데이트가 사용자 자료 삭제를 수행하지 않는 것이 기본 계약이다.

Renderer는 sandbox, context isolation, Node integration off, 제한 CSP로 실행한다. main/preload는 typed API request, opaque file handle, internal image viewer, lifecycle/update status, durable pending-request persistence만 노출한다. generic shell/SQL/path/URL execution은 제공하지 않는다. API proxy는 route/method/body size 및 sender를 검증한다. DB 자격·로컬 서비스 capability·release credential은 renderer assets/storage에 넣지 않는다. 새 창과 외부 navigation은 기본 차단하고 screenshot 전체 보기는 앱 안에서 제공한다.

권고 transport는 renderer→typed IPC broker→인증된 loopback API다. API는 loopback에만 bind하고 설치 시 정한 canonical origin을 settings와 spool binding에 영구 보존한다. 기존 큐는 origin을 그대로 사용하며 localhost/127.0.0.1/port를 자동 치환하지 않는다. 새 설치의 port 선택은 첫 queue binding 이전에 완료한다. 충돌 시 다른 서버로 연결하거나 다음 포트로 넘어가지 않고 진단 화면에서 중단한다. 로컬 서비스 instance identity와 앱 전용 capability 검증이 추가되어야 하며, CORS만으로 보호됐다고 간주하지 않는다. 기존 uploader에 필요한 인증 전달은03/06 공동 계약 후 구현한다. OS 보호와 token custody의 구체 설정은 후속 보안 검토 대상이며 이번 작업에서 변경하지 않는다.

단일 data root당 coordinator OS lock을 유지한다. 두 번째 실행은 검증된 기존 인스턴스에 focus만 전달하거나 종료하며 두 번째 DB/uploader/updater를 시작하지 않는다. 기존 spool OS lock도 유지한다. PID 파일만으로 배타성을 판정하지 않는다. 별도 사용자의 공유 DB/여러 PC 운영은 로컬 최소안 범위 밖이다.

## 4. 릴리스 신뢰 계약

로컬 Git commit은 다른 PC에 전달되지 않는다. 제안 흐름은 **선택된 보호 remote release ref에 push → 정책상 허용된 정확한 commit SHA 고정 → CI 테스트/플랫폼별 build/qualification → 서명된 immutable artifact와 인증된 metadata 게시 → 앱의 bounded startup 확인**이다. 모든 개발 commit을 릴리스하지 않으며 `git pull` 후 repository code를 실행하지 않는다. 이 설계는 현재 push/배포 허가가 아니다.

후속 CI는 lockfile/toolchain/OS/architecture, source SHA, SBOM·라이선스/모델 권리, 계약 테스트 및 실제 packaged upgrade 결과를 evidence로 연결한다. tag 이동이나 같은 version 재게시를 금지한다. 플랫폼별 qualification을 통과하지 못한 조합은 offered artifact에서 제외한다. 개발 CI와 release signing 역할을 분리하고 untrusted PR이 release key에 접근할 수 없게 한다. 구체 제공자와 보호 규칙은 미정이다.

서명되는 canonical metadata의 최소 필드:

| 그룹 | 필수 필드/검증 |
|---|---|
| identity | product_id, channel, monotonically increasing release_sequence, display_version, full source_commit, build_id, metadata_schema |
| 시간/trust | issued_at, expires_at, root_version, key_ids, role/threshold signatures, metadata digest |
| target | OS, CPU architecture, package type, minimum OS/runtime/bootstrap version; 지정 platform 일치 |
| artifact | 불변 허용 HTTPS URL, byte length, SHA-256, artifact signature, publisher/code-sign identity, component digests와 sizes |
| compatibility | API protocol range, DB schema read/write range and target, queue/manifest/state/UI-state versions, model/profile/native digests, migration ID/digest, downgrade/rollback compatibility |
| 운영 | known-good predecessor range, release notes as inert text, rollout cohort/policy, required disk/space budget |

Manifest 크기 제안 상한은 1 MiB, JSON duplicate keys/unknown mandatory version/과도한 nesting을 거부한다. unsigned hash는 인증이 아니며 manifest 서명과 artifact/platform 서명 둘 다 검증한다. TLS도 서명을 대체하지 않는다. URL/redirect는 승인 호스트와 HTTPS에 제한하고 경로 traversal, symlink/reparse escape, 압축 해제 크기 폭증, 임의 post-install script를 거부한다. updater는 사전 정의된 단계와 서명된 component만 처리한다.

설치본에는 신뢰 root와 bootstrap 검증기가 포함된다. 제안은 offline threshold root(2-of-3)와 제한된 online release signer, 짧은 수명의 timestamp 역할을 분리하는 TUF 계열 체계다. 직접 새 서명 프로토콜을 만들기보다 검증된 구현을 선정한다. 키 보관 주체/알고리즘/서명 서비스는 채택 전 확정한다. root rotation은 이전 root와 새 root 양쪽 threshold가 승인한 연속 root version만 수락한다. 알 수 없는 키, 누락된 rotation 단계, 만료·철회된 trust는 새 설치를 차단한다. 온라인 계정 토큰은 OS credential store 등 검토된 위치에 두고 로그에 남기지 않는다.

최고 신뢰 root/release sequence와 현재/known-good digest를 영구 journal에 기록하여 replay/downgrade를 거부한다. OS 시간 불확실·metadata 만료·인증 실패 시 새로운 artifact 설치만 보류하고 현재 정상 앱은 실행한다. 과거 버전의 복원은 일반 download downgrade와 다르다. 이번 transaction이 이미 신뢰하고 보존한 exact known-good digest만 아래 호환성 조건에서 복원하며 high-water mark는 낮추지 않는다. 임의 과거 버전 설치에는 별도 서명된 recovery 정책이 필요하다. 호스팅에서 릴리스를 삭제하는 것만으로 이미 수락된 클라이언트 신뢰를 철회할 수는 없다.

## 5. 시작 확인·교체·복구 상태 머신

제안 기본값: metadata connect 2초, 전체 확인 5초, 시작 경로 inline retry 없음. 실제 숫자는 구현 시 qualification하고 PM이 정책으로 채택한다. 인터넷 실패가 무한 spinner나 빈 창이 되지 않게 trusted bootstrap이 현재 버전 실행을 보장한다. 다운로드는 정상 앱 실행과 독립적으로 진행하고 자동 강제 재시작하지 않는다. '시작 시 확인'은 '시작 시 모든 다운로드가 끝날 때까지 대기'를 뜻하지 않는다.

| 상태 | 진입 조건/다음 동작 | 실패·재시작 처리 |
|---|---|---|
| RECOVER | app/update lock 취득, durable journal 읽기; interrupted transaction 먼저 분류 | 불명확한 데이터/스키마 상태는 진단 모드, 임의 reset 금지 |
| CHECK | authenticated metadata, sequence/time/platform/compatibility 검증 | 5초/오프라인/인증 오류면 current 실행, 다음 시작에 확인 |
| DOWNLOAD | 정확한 artifact identity로 별도 partial 파일, bounded background 다운로드 | 연결 중단은 partial 보존, current 계속 실행 |
| VERIFY/STAGE | 전체 length/hash/signatures, unpack confinement, space 및 component 호환성 확인 | 거부된 bytes 실행 금지, current 유지; 사용자 data를 지워 공간 확보하지 않음 |
| QUIESCE | 새로운 작업 차단, 소유자별 checkpoint 및 lock 확인 | 360초 제안 deadline 초과 시 활성화 연기, 강제 kill로 성공을 만들지 않음 |
| PREPARE | known-good 위치/호환성·backup/journal durable, 모든 local writer stopped | 준비 실패면 pointer 그대로, 기존 앱 재개 |
| ACTIVATE | OS별 검증된 installer가 별도 version directory 완성 후 active pointer를 durable replace | live executable 덮어쓰기 금지, power loss는 journal로 복구 |
| PROBATION | 새 버전 readiness와 schema/component/renderer smoke, writer admission은 아직 닫음 | 제안 60초 health deadline 실패 시 compatible known-good 복귀 또는 복구 모드 |
| COMMIT | 건강한 버전/pointer/journal 확정 후 job/쓰기 admission 열기 | 이전 버전/backup은 retention 정책 전까지 유지; 이후 실패의 rollback은 데이터 호환성 다시 판정 |

Partial download는 release/artifact digest, length, URL, strong ETag 및 offset에 묶는다. Range 응답의 Content-Range와 identity가 일치할 때만 이어 붙인다. server가 Range를 무시하거나 ETag/identity가 달라지면 partial만 새로 받는다. 재개 후에도 전체 bytes를 다시 hash/서명 검증한다. metadata offer가 바뀌어도 서로 다른 artifact bytes를 합치지 않는다. 재개 정보 자체를 실행 신뢰로 사용하지 않는다.

Updater는 서명된 helper를 통해 old/new 프로세스 종료 확인 및 platform-specific replacement를 수행한다. Windows 파일 잠금·Linux rename/fsync 의미를 실제 OS에서 따로 입증해야 한다. active pointer/journal/backup은 별개의 파일이므로 한 번의 rename이 전체 transaction을 원자적으로 만든다고 주장하지 않는다. 각 durable 단계와 `prepared/activated/probation/committed` marker를 기준으로 재진입한다. helper 자체 업데이트에는 신뢰 bootstrap 최소 버전과 복구 경로를 검증한다.

`/health`나 `/ready`만 성공해서 COMMIT하지 않는다. exact release/component digest, DB schema compatibility, originals root/readability, spool binding/state readability, required model/profile availability, local service identity, renderer load를 확인한다. 부작용 없는 smoke로 확인하며 실제 사용자 업로드/OCR job을 health probe로 실행하지 않는다. 이미 HOLD인 OCR qualification을 smoke로 대신할 수 없다.

## 6. 작업 정지와 영속성

Lock 순서는 coordinator/update gate → producer admission → 각 owner checkpoint → uploader spool lock 인계 → API/worker writers 중지 → DB 유지보수다. lock을 기다리는 동안 renderer callbacks를 요구하여 deadlock을 만들지 않는다. 하나라도 배타성/종료 증거가 없으면 교체를 연기한다. 구체 OS lock/IPC 구현은 후속08 검토한다.

- Capture07: 새 캡처를 받지 않고 쓰는 중인 원본을 기존 producer 계약에 따라 완성/flush한다. incomplete 파일을 완료로 승격하지 않는다. uploader가 소유한 처리·삭제를 producer가 대신하지 않는다.
- Upload06: 새 discovery/attempt를 멈추고 진행 중 요청이 끝나거나 기존 timeout/recovery 경계에 도달할 때까지 기다린다. 서버 commit 후 응답이 사라지면 동일 upload identity/manifest/원본을 보존하여 reconcile/retry한다. 새 id를 만들거나 성공으로 표기하거나 원본을 삭제하지 않는다. updater가 uploader가 들고 있는 spool lock을 강탈하지 않는다.
- OCR03/05: 새 job claim/create admission을 닫는다. 기존 worker는 정해진 300초/2GiB 및 parent/lease 계약으로 완료/복구하고, 부모가 child 종료·lease 상태·terminal publication을 확인해야 한다. v1에 없는 cancel API나 updater 임의 terminal 판정을 추가하지 않는다. 해결되지 않은 job/child는 update defer 사유다. remote job을 desktop 종료와 함께 kill하지 않는다.
- UI04: polling/새 mutations 중지 전에 ambiguous OCR create의 같은 client_run_id와 request payload를 versioned durable store에 원자 기록한다. 기록 실패 시 create를 보내지 않는다. 성공 응답 전 crash 후에는 동일 id로 재조회/재시도한다. raw Unicode, null/empty 차이, history snapshots와 profile identity를 보존한다.

업데이트 cache와 durable queue는 별개다. 기존 queue/manifest/state v1을 첫 전환에서 유지하고 path/origin/metadata 의미를 그대로 읽는다. 형식 변경이 필요한 릴리스는 old/new reader compatibility와 중간 중단 복구를 먼저 검증한다. backup에서 queue만 과거로 되돌려 이미 수락된 업로드와 불일치시키지 않는다. originals는 immutable이며 모호한 DB commit/응답을 삭제 허가로 해석하지 않는다.

## 7. DB와 binary rollback은 별개

권고 첫 desktop update cut은 동일 PostgreSQL major와 호환 schema/API/queue/profile 범위 안의 binary 교체다. destructive migration 또는 PG major upgrade를 일반 자동 업데이트에 넣지 않는다. 필요한 additive migration도 아래 소유·복구 증거 없이 수행하지 않는다.

로컬 DB owner03가 exclusive writers-stopped 상태에서 migration preflight, 실제 schema version, migration checksum, 예상 target, old/new read/write 범위를 검사한다. 원본/object store와 DB의 일관된 quiescent backup 및 restore manifest를 소유하고 backup 위치/용량/완료 digest를 journal에 기록한다. 같은 볼륨 snapshot의 failure 성격과 logical/physical backup의 버전 제약을 선정 시 기록하며 restore rehearsal 증거를 요구한다. backup 파일 존재만으로 복구 가능하다고 판단하지 않는다.

Migration은 transaction 가능 여부를 명시하고 시작/완료 record를 남긴다. 중단 시 schema 실제 상태와 record를 대조해 owner가 승인한 resume/restore 경로만 사용한다. 새 버전 검증 중 사용자·job 쓰기는 열지 않는다. 실패 후 old binary가 현재 schema/data format을 읽고 쓸 수 있는 경우에만 binary rollback한다. 불호환이면 old binary를 실행하지 않고 복구 UI에서 자료를 보존한다. DB restore는 명시된 소유자와 승인된 복구 절차로 일관된 DB+objects를 복구하며, COMMIT 이후 사용자 쓰기가 있었으면 자동 과거 snapshot restore로 유실시키지 않는다. 초기화/drop/recreate는 복구 전략이 아니다.

원격 대안에서는 서버 owner가 migration/backup/API 호환 window를 관리하고 desktop updater는 서버 DB를 migrate/restore하지 않는다. 여러 클라이언트 버전이 공존하므로 minimum/maximum protocol을 협상하고 불호환 기능을 막는다. 강제 원격 DB rollback을 클라이언트 health 실패의 대응으로 삼지 않는다.

## 8. 기존 증거 재사용과 AC

| 기존 산출물/증거 | 재사용 범위 | 새 증거가 필요한 부분 |
|---|---|---|
| Phase1/2 ACCEPTED, domain/API/storage/Unicode/idempotency 계약 | historical regression 기준, 동일 의미 유지 | 설치 경로·인증 transport·패키지·업데이트에서 재검증; desktop PASS 전환 금지 |
| 기존 UI component/API tests와 Web 수동 증거 | 화면/오류/폼/상태 의미 | embedded asset/navigation/file/blob/a11y/지속 상태/업데이트 UX |
| uploader v1/ProcessLock/BindingGuard 증거 | 불변 identity·origin·recovery 설계 | wrapper 재시작/동시 인스턴스/실제 OS 교체 및 response-loss |
| Phase3 OCR 계약과 현 qualification 자료 | both-OS, immutable profile/model, lease/publication 요구 | packaged native/model/자원 경계, offline readiness; Phase3 AC01–04 NOT_RUN 유지 |
| ARCH-OCR-HARNESS r2+r3 independent ACCEPTED 및 PM design adoption | 정확한 채택 composition 보존 | desktop prod supervisor로 자동 승격 불가, native/security qualification HOLD |
| preservation17/18/19 | 2026-09-29 승인된 1회 check의 25+23+11 MATCH/PASS | 과거 실패 이력 보존, desktop 제품/실행 검증 아님 |
| Backend core20 진행 checkpoint |03의 saved impact 판정에 따라 순수 codec/lifecycle/test 저작물 보존 | 미적용 산출물은 deployed code 아님; topology-bound 작업은 별도 gate |

| 새 AC (모두 NOT_RUN) | 실패를 드러낼 후속 검증 | 주 소유자 |
|---|---|---|
| AC-DESKTOP-01 | clean supported OS 설치/실행, 개발 서버·외부 브라우저 없이 모든 현 UI 경로/파일/이미지/a11y |04/09,08 |
|02 | 허용 remote SHA→CI evidence→signed immutable artifact 매핑; local commit만으로 offer 발생 안 함; moved tag/서명 오류 거부 | release owner 지정 후09/08 |
|03 | offline/DNS/TLS/auth/metadata 지연에서 5초 check budget 후 current 정상 실행 |04/09 |
|04 | Range/ETag 변화·중단 재개, partial/hash/signature/platform/sequence/root 회전·expiry 오류 injection | updater owner/09/08 |
|05 | 모든 journal transition의 crash/power interruption, disk 부족/파일 lock/health timeout, exact known-good 복귀 | updater owner/09/08 |
|06 | populated multilingual DB+objects migration interruption/restore rehearsal/새 쓰기 후 rollback 거부/remote DB 무변경 |03/09/08 |
|07 | settings/original byte hashes/Unicode history/pending UI identity/spool manifest·state 전후 비교 |03/04/06/09 |
|08 | capture write·upload server-commit-response-loss·active OCR·두 인스턴스·deadlock·lease 복구 중 update defer 및 안전 재개 |03/05/06/07/09/08 |

기존 Windows3/cleanup2 pause와 native/security/runtime HOLD, 완료된39/42/14 반복 금지 유지. 이번 문서 작성으로 테스트나 phase 승격을 만들지 않는다.

## 9. 후속 작업/파일 소유권 제안

아래 ID는 구현 활성화가 아닌 PM 계획 입력이다.07/09의 원래 WAITING과10 미활성 상태를 유지한다. 요청 난이도별 배정 규칙을 유지하며 실제 모델은 관측 없이 추정하지 않는다.

| 순서/제안 작업 | owner·파일 claim | 선행 조건/완료 기준 |
|---|---|---|
| REVIEW-ARCH-DESKTOP-001 | 기존08 own report/handoff | 본문+4개 saved impact 정확한 hash, PM 활성화 후 독립 trust/recovery/concurrency 검토 |
| DESKTOP-DECISIONS |01 PM state/decision/task files;02 architecture/API/schema only |08 수용 후 사용자 결정과 PM 명시 채택; shared contract 변경은02 조정 |
| SPIKE-DESKTOP-STATIC-UI |04 frontend build/output/fixtures, 임시 spike 위치 별도 claim | static export와 Electron/Tauri 대표 packaged 동작·크기/a11y 비교, 실행 권한 별도 필요 |
| DESKTOP-SUPERVISOR-CONTRACT |02 docs/API schemas;03 backend config/lifecycle;06 uploader handshake | root/path/origin/auth/lock/checkpoint/version contracts 먼저 검토 |
| DESKTOP-PACKAGING-UPDATER | 신규 desktop/ 및 release workflow **owner 미지정, PM이 한 명 지정**;02는 설계만 | OS/기술/signing/hosting 결정 및 owner 지정 전 BLOCKED; UI04/API03 파일 claim 침범 금지 |
| DESKTOP-BACKEND-DATA |03 backend/, migrations 및 해당 tests | 승인된 local/remote 선택, authenticated service/DB startup/backup/schema capability |
| DESKTOP-OCR-PACKAGE |05 OCR adapter/model manifest·qualification own files,03 worker/lease boundaries | model redistribution+both-OS native constraints+component binding; 기존 worker 파일은03과 조정 |
| DESKTOP-UPLOAD-LIFECYCLE |06 agent/screenshot_upload/ 및 해당 tests | stable origin·auth·durable queue handshake, v1 보존, 기존 core 작업 중복 배정 금지 |
| DESKTOP-UI-ADAPTERS |04 frontend/ | transport/pending store/update UX/내장 viewer; desktop main/preload는 지정 owner와 계약 조정 |
| DESKTOP-CAPTURE-CHECKPOINT |07 기존 device/capture 소유 영역 | 별도 PM 활성화 후 producer quiescence; 게임 내부 API/메모리/hook 금지 |
| DESKTOP-INTEGRATION |09 own integration evidence,08 독립 검토 | role exact submissions 후 새 AC 전체 증거,08 검토 후 PM 수용 |
| RELEASE-OPERATIONS | owner/key custodian 미정 | 별도 명시 허가 전 commit/push/deploy 금지;10 자동 활성화 금지 |

## 10. 채택 전에 필요한 결정

| 결정 | 제안 | 미결 시 제한 |
|---|---|---|
| 사용자/오프라인/데이터 위치 | 단일 운영자 로컬 bundle | 다중 사용자/원격 sync 구현 시작 안 함 |
| OS/CPU/최초 검증 순서 | Windows-first 검증, Linux OCR 계약 보존; CPU 명시 필요 | package matrix·릴리스 대상 확정 불가 |
| UI shell | Electron 기준, static spike 후 Tauri 비용 비교 | dependency/installer 도입 보류 |
| API/instance/auth | typed IPC broker+authenticated stable loopback | 현 무인증 API 외부 노출 불가; secret/계정 설정 실행 안 함 |
| 모델/license/크기 | pinned redistribution-approved offline component | 모델 cache를 그대로 installer로 배포하지 않음 |
| release selection/hosting | 보호 ref의 선택된 commit, immutable HTTPS artifact | branch/channel/CI provider/host를 임의 생성 안 함 |
| signer/root custody | 검증된 TUF 계열 root rotation+플랫폼 서명 | 담당자·키 보관/복구·signing provider 확정 전 release 불가 |
| update UX/rollout | 매 시작 5초 확인, background download, quiescent restart; mandatory 차단 없음 | 강제 업데이트/재시작·채널 변경은 별도 결정 |
| backup/retention | DB owner의 일관 backup+검증, current와 known-good 유지 | 용량/보관 기간·복구 권한 확정 전 migration release 불가 |

## 11. 제출 증거 상태

역할별 saved impact의 exact identity와 종합 판정은 paired handoff에 기록한다. 요청 모델은 highest Astra/medium, 실제 실행 모델·reasoning은 unverified. 신규 사용자 chat/subagent를 만들지 않았다. 소스/문서 read-only 분석과 이 문서·paired handoff 작성만 수행한다. 기술 비교는 현 코드와 owner 분석에 근거하며 upstream 기능/성능을 실제 패키지로 검증한 결과가 아니다.

## 12. Saved impact 통합 판정

03/04/05/06 base notes와06 GitHub/OSS addendum을 읽고 아래 조건을 통합했다. 정확한 해시는 handoff에 고정한다.

-03: PostgreSQL JSONB/UUID/row locks/SKIP LOCKED/DB clock/lease/constraints 의미를 유지한다. SQLite로 바꾸는 것은 패키징 대체가 아니다. 현재 container의 `alembic upgrade head` startup을 desktop 시작마다 복사하지 않고 단일 migration owner의 pinned transition으로 바꿔야 한다.
-04: 내장 정적 renderer는 가능성만 확인됐다. 내장 origin에서 asset/file/blob/hash/polling/접근성 검증이 필요하며 `target=_blank`는 내부 viewer로 바꾼다.04의 runtime port discovery 제안은06 origin 계약으로 제한한다: 최초 binding 이전의 선택만 허용하고 기존 spool endpoint 자동 변경은 불가하다.
-05: 현재 profile은 PP-OCRv6 medium detector/unified recognizer와 Korean PP-OCRv5 mobile recognizer다. Windows peak RSS 관측은 OS hard containment 증거가 아니다. Linux 실증은 Debian13/glibc2.41 및 특정 native libs 범위다. desktop process-tree 300s/2GiB/one-thread enforcement는 별도 검증한다. wheelhouse/cache의 bytes는 최종 설치 크기도 배포 artifact도 아니다. old-profile queued/retry job이 있으면 exact old runtime/model을 유지하거나 활성화를 막는다.
-06: binding/manifest/upload protocol/metadata/queue state를 모두 v1로 고정한다. spool inventory는 closed이므로 updater lock/journal/download/log/settings를 spool 안에 넣지 않는다. pending/uploaded/failed 원본·receipt의 무기한 보존 계약을 유지한다. install root와 data root 구분만으로 충분하지 않고 그 안에서도 spool은 독립 root여야 한다. check/download 동안 updater는 spool을 열거나 변경하지 않는다. 기존 앱 자체의 정상 처리는 별개다.

core20 정책 checkpoint `bbfd10584d6dc343769de1ce78a60a458b6f01b4db8863ce8f630be103375b63`은 `_step` 미구현 및 ordinary/migration/retirement transition 미완성으로 INCOMPLETE_TOPOLOGY_HOLD다. 기존 범위의 wire primitives/test 저작·정적 checkpoint만03 판정에 따라 진행 가능하며 tests는 NOT_RUN이다. '순수 Python'이라는 이유로 Docker/PID1/host-terminal 의미까지 topology-neutral로 분류하지 않는다.

기존 harness는 양 OS qualification 개발 도구로 필요할 가능성이 있으므로 보존한다. 다만 권고 로컬 desktop에서는 Docker migration gateway/remote administrative placement/PID1 retirement를 최종 사용자 runtime으로 도입할 이유가 확인되지 않았다. production updater dependency에서 제외하는 제안이며 harness 삭제/취소가 아니다. 별도 qualification 계획에서 필요성을 결정한다. terminal latch/fencing 등 추상 불변조건만 참고하고 미완성 harness를 이름만 바꿔 updater로 사용하지 않는다.

## 13. 기존 GitHub 저장소와 버전 발행 규칙

추가 activation은 `CR-DESKTOP-001-github-02.md`, `CR-DESKTOP-001-oss-03.md`다. PM의 read-only 관측에 따라 기존 저장소 [qa-visual-automation](https://github.com/dldnjsdn98-wq/qa-visual-automation)을 릴리스 소스로 사용한다. 새 저장소를 제안하지 않는다. local `main`은 checkout 관측일 뿐 승인된 release branch가 아니다. local `.github/workflows` 부재와 현재 frontend/pyproject `0.1.0`은 remote Actions/Releases 부재 또는 버전 권위 확정을 뜻하지 않는다. 원격 프로젝트 CI/Release 설정은 이번 제출에서 UNVERIFIED다.

| 방식 | 발행 자격/장단점 | 권고 |
|---|---|---|
| version tag push | 명시적인 release 의도, 정확한 commit pin. tag/file 불일치·이동·재사용 방지 필요 | 권고: `desktop-vX.Y.Z` tag와 단일 desktop version file의 일치 |
| 선택 branch의 version-file bump push | 사용자는 commit push만으로 요청 가능; 일반 변경과 release bump를 비교해야 함. merge/revert/동시 bump/중복 build 처리 복잡 | 대안, branch 이름과 비교 base/eligibility 별도 채택 필요 |

**정확한 권고 규칙(미채택):** 향후 `desktop/release.json`의 `version`을 desktop 표시 버전의 단일 권위로 한다. `desktop-vX.Y.Z` protected annotated tag의 peeled commit에서 같은 값이 읽히고, 그 commit이 PM이 별도로 선택한 release branch에 포함되며, CI/플랫폼 qualification을 통과한 경우만 발행한다. `release_sequence`와 channel도 해당 manifest/발행 기록에 고정한다. 기존 frontend/Python version은 component version으로 남고 desktop version과 우연히 같아야 한다는 규칙을 만들지 않는다. 파일/태그/branch는 이번 작업에서 생성하지 않는다. prerelease/channel 문법은 첫 stable cut 외 별도 결정이다.

사용자가 '버전마다 push'할 때 code push만 하고 태그를 보내지 않으면 build 검사만 가능하고 새 update offer는 발행하지 않는다. 이 조작 차이를 PM 채택 시 명확히 안내한다. code push만 원하는 경우 대안 규칙을 명시 선택해야 한다.

CI concurrency/idempotency key는 repository+channel+version+OS+CPU+package다. 동일 key 재시도에서 commit·metadata·artifact digest가 같으면 기존 발행 결과를 재사용하고, 하나라도 다르면 실패시킨다. 같은 version을 재빌드해 다른 bytes로 덮어쓰지 않는다. 실패한 build의 재시도는 아직 발행되지 않은 slot에서만 가능하며, 발행 후에는 새 version/sequence가 필요하다. 모든 필수 platform asset이 verify된 뒤 signed metadata offer를 마지막에 게시한다. 일부 asset만 올라간 draft를 startup client가 릴리스로 취급하지 않는다. tag 서명만으로 artifact가 신뢰되는 것은 아니다.

기존 GitHub Actions/Releases는 hosting 후보이며 선택 전 확인할 항목은 기존 workflow triggers/artifact naming, permissions와 protected environment, tag policy, draft/prerelease/immutable-release 지원, public/private asset 인증, 보존·크기·rate limits, 현재 release/version 충돌, signing 및 TUF metadata 게시 순서다. 원격 현황이 미확인인 상태에서 workflow를 교체하거나 기존 release가 없다고 가정하지 않는다. private 배포라면 공유 PAT를 앱에 넣지 않고 선택된 인증/credential custody를 별도 설계한다. GitHub release JSON/YAML은 TUF 인증 metadata를 대체하지 않는다.

## 14. 오픈소스 통합 비교 및 직접 구현 한계

2026-09-29 GitHub read-only connector로 아래 release/tag/commit 및 명시 파일을 확인했다. 외부 문서의 설치·실행 명령은 실행하지 않았다. 버전은 비교 snapshot이며 의존성 채택/pin 완료가 아니다. 공개 저장소라는 이유만으로 copying/redistribution을 허용하지 않는다.

| 후보/정확한 출처 | 확인한 license·maintenance/security 증거 | OS/의존성/의무·비용 | 통합 판단 |
|---|---|---|---|
| [Electron v44.4.5](https://github.com/electron/electron/tree/694f45852a0f1726cd23bfd379854de489cccb65), commit `694f45852a0f1726cd23bfd379854de489cccb65` | tag LICENSE는 MIT, SECURITY.md reporting 경로 확인. 2026-09-23 release notes에 Chromium/V8 등 upstream fix backport 명시 | Chromium/Node/native component notices는 root MIT와 별개. 정확 Node ABI/Windows·Linux minimum 및 전체 third-party inventory는 OPEN. shell 보안 패치 유지 비용 중간~높음 | React 재사용 기준안, root license 확인만으로 bundle 전체 재배포 검증 완료 아님 |
| [electron-builder 26.17.0 / electron-updater 6.8.10](https://github.com/electron-userland/electron-builder/tree/5cdf0178759fa9619e47e5a0b3c203e2961b2411), tag `electron-builder@26.17.0`, commit `5cdf0178759fa9619e47e5a0b3c203e2961b2411` | root LICENSE MIT와 updater package version/license 확인. 2026-09-26 release에 blockmap cache/multi-range download fix 명시 | README: Windows NSIS, Linux AppImage/rpm/deb, macOS Squirrel. updater deps fs-extra/js-yaml/semver/builder-util-runtime 등, package의 Electron dev pin은39.8.5이므로 Electron44 호환 자동 추정 금지. NSIS/native tools/전체 transitive notices는 OPEN | 우선 packager/installer/download adapter 후보. 본문 safe slot/rollback/TUF를 기본 제공한다고 주장하지 않음. 통합 spike 비용 중간, lifecycle gap 크면 교체 helper 재선정 |
| [Tauri updater 2.13.0](https://github.com/tauri-apps/plugins-workspace/tree/a2364a5f216324439feedeb25b2db74e7b1eba90/plugins/updater), tag `updater-v2.13.0`, commit `a2364a5f216324439feedeb25b2db74e7b1eba90` | workspace `Apache-2.0 OR MIT`, LICENSE_MIT 원문 확인, LICENSE.spdx 선언 확인. 2026-09-26 updater release, Linux TLS 환경 handling fix 및 Rust MSRV 변경 기록 | Rust1.90, workspace Tauri2.12 range; reqwest0.13/rustls0.23/minisign-verify0.2/OS native deps. plugin Cargo의 Windows/Linux/macOS full 표시는 desktop 본제품 검증 아님. WebView·installer transitive license OPEN | Tauri 선택 시 native updater 후보. minisign 의존성만으로 root rotation/TUF/DB rollback 충족 증거가 되지 않음. Rust/WebView 추가 통합 비용 중간~높음 |
| [tuf-js 6.0.0](https://github.com/theupdateframework/tuf-js/tree/c30653d07f0c41fbe5a2030d25eca6fd04f8547f), tag `tuf-js@6.0.0`, commit `c30653d07f0c41fbe5a2030d25eca6fd04f8547f` | LICENSE 및 client package MIT. 2026-06-01 release, README의 TUF1.0 conformance 의도와 GitHub Package Security maintainers 명시 확인; 실제 conformance CI 통과를 검증한 것은 아님 | Node `^22.22.2 || ^24.15.0 || >=26.0.0`, @tufjs/models5.0.0/@gar/promise-retry/debug. 선택 Electron embedded Node와 compatibility 필수, 전체 transitive license/security inventory OPEN | Electron privileged layer의 metadata/root verification 우선 후보. installer·job drain·DB 복구는 제공 범위 아님. key custody/metadata publishing 운영 비용 추가 |
| 기존03 service/DB stack 및05 OCR/06 uploader |03 lock: FastAPI0.141.1, SQLAlchemy2.0.52, Alembic1.19.2, Pydantic2.13.5, psycopg3.3.5.05 exact native/model evidence는 own note. upstream license/security audit는 이 제출에서 OPEN | Python/PG/Paddle/OpenCV/모델·바이너리 각각 source/license/notices 필요. psycopg/native tool 등의 copyleft·linking 의무를 root 앱 license로 면제할 수 없음 | 동작하는 코어를 대체하지 않고 조건부 재사용. 새 updater/queue를 직접 재작성할 근거 없음 |

확인한 원문 위치는 각 exact commit의 `LICENSE`, Electron `SECURITY.md`, builder `packages/electron-updater/{package.json,README.md}`, Tauri `Cargo.toml`, `LICENSE_MIT`, `LICENSE.spdx`, `plugins/updater/Cargo.toml`, tuf-js `packages/client/package.json`, `README.md`다. release 날짜는 각 repository release API의 해당 tag에서 읽었다. Tauri의 추정 `LICENSE_APACHE` 및 builder의 추정 `pages/auto-update.md`는404였으며 해당 파일 내용에 근거한 주장은 하지 않는다. root license 확인은 구성요소 전체 license 확인과 다르다.

MIT 선택 부분은 copyright/permission notice를 배포에 포함한다. Apache 선택 부분은 해당 LICENSE/NOTICE·수정 고지 등 실제 조건을 검토한다. transitive GPL/LGPL 또는 별도 binary/model 조건은 정확 source/package inventory 후 source offer/relinking/notice 의무를 판정한다. 아직 전체 SBOM/advisory audit를 하지 않았으므로 '취약점 없음', 'copyleft 없음', '상업 재배포 모두 허용'을 선언하지 않는다. unknown license인 component는 resolved 전 copying/adoption/redistribution을 막는다. upstream maintenance 활동은 보안 적합성 보증이 아니다.

**권고 조합은 조건부 Electron + electron-builder/선택 installer adapter + tuf-js다.** electron-updater를 사용하는 경우 자동 install-on-quit나 자체 unsigned feed 선택이 검증 gate를 우회하지 않아야 한다. TUF가 승인한 exact asset만 staging에 전달하고 모든 path/hash identity를 재검증한다. 라이브러리 기본 behavior가 version slots/known-good retention/health rollback을 제공하는지 아직 확인하지 않았으므로 AC05 충족을 주장하지 않는다. 이를 구현 spike의 go/no-go 기준으로 삼고 필요하면 다른 검증된 installer engine을 비교한다. 라이브러리를 억지로 patch하거나 parallel updater 두 개를 실행하는 방식은 피한다.

직접 작성이 불가피한 것은 기존 capture/upload/OCR admission/drain, stable origin binding, pending UI identity, DB/schema/job compatibility, release component mapping 및 rollback eligibility 조정이다. 암호 알고리즘/TUF verification/일반 archive extraction/installer 엔진은 검증된 라이브러리를 재사용한다. release envelope는 TUF targets의 authenticated custom metadata에 bind하고 별도 독자 서명 protocol을 추가하지 않는다. 구현 비용 추정은 상대 비교이며 일정·인력 일수는 package spike와 OS/owner 결정 전 미정이다.

### 추가 owner snapshot 통합

아래는05의 appended section12(`b6446b5e...`)에 저장된 2026-09-29 upstream 관측을 읽어 통합한 것이다.02가 같은 원격 조사를 반복한 결과는 아니다. 모든 후보의 advisory database/전체 dependency closure/Paddle clean-machine 동작은 미검증이다.

| 후보/정확 source identity | owner 관측 license·날짜·OS/의존성 |02 통합 판단/의무 |
|---|---|---|
| [PyInstaller v6.22.3](https://github.com/pyinstaller/pyinstaller/tree/ecd7993d65c43b254f4e3f718e36d5b4a70a3ed5) | 2026-09-12 release; GPL-2.0-or-later WITH Bootloader-exception, runtime hooks Apache-2.0/일부 MIT; Python3.8–3.15, Windows/macOS/Linux, per-OS build | Python/OCR sidecar의 첫 packaging spike 후보. bootloader exception을 전체 native/model license 면제로 해석하지 않음; notices/수정 source 의무와 collected DLL/SBOM 검토. 통합 비용 중간 |
| [Nuitka tag4.2.2](https://github.com/Nuitka/Nuitka/tree/2050236e00d3ae2ec6203453e5d0c79d0a8e0d9a) | 2026-09-18 tag, GitHub release 없음; AGPL-3.0 + Runtime Library Exception1.0; CPython/Windows/Linux/macOS 등, C/C++ compiler 필요 | secondary packaging 후보. compiler 배포/수정의 copyleft와 target-code exception 구분, native plugins 검증; build 비용 높아 첫 cut 비우선 |
| [Briefcase v0.4.5](https://github.com/beeware/briefcase/tree/10d54df7d2ad64a17c07f194cecc9b037d68f5da) | 2026-09-08 release; BSD-3-Clause, Python>=3.11; desktop/mobile/Web targets, packaging/pip/build/Cookiecutter/GitPython/psutil/httpx 등 | 전체 Python app packaging 대안. Electron sidecar 및 Paddle wheel closure 미입증; template/support runtime 별도 license·binary notice 필요. 현재 PyInstaller보다 우선하지 않음 |
| [PyOxidizer0.24.0](https://github.com/indygreg/PyOxidizer/tree/42513bf0417cf61bf879be7360d55ae3d3bf2637) | 2022-12-30 release,05가 본 main 최신2024-11-03; MPL-2.0, Rust/Cargo+embedded Python | 유지보수 관측과 native embedding 불확실성으로 shortlist 제외. 재검토 시 MPL-covered 수정 파일/source availability와 notices 필요 |
| [python-tuf v7.0.1](https://github.com/theupdateframework/python-tuf/tree/49eb1da48c58cf0cbb0f2e490f7ad39fbd8c1f15) | 2026-09-01 release; Apache-2.0 OR MIT, Python>=3.10/Windows/macOS/Linux; securesystemslib~=1.0/urllib3~=2.0 | Python bootstrap을 선택한다면 tuf-js의 대안. 동시에 두 trust authority를 만들지 않음; selected license/notices/transitive crypto 검토. 설치·DB rollback 기능 아님 |
| [sigstore-python v4.5.0](https://github.com/sigstore/sigstore-python/tree/181074f4dc11b7e85ef44556e25248ef14fcb554) | 2026-07-28 release; Apache-2.0, Python>=3.10; OIDC/keyless 및 bundle/offline verification | CI provenance/signature 보완 후보. TUF freshness/target policy·OS code signing 대체 아님. trust bundle/identity/rotation/NOTICE와 crypto dependencies 검토; 첫 cut 필수 추가 의존성으로 확정 안 함 |
| [Velopack1.2.161](https://github.com/velopack/velopack/tree/92d6a1c91716729d449034df5c50307dcce39493) | 2026-09-29 release; MIT; README Windows/macOS/Linux, Rust-native/language-agnostic 주장 | electron-builder adapter의 slot/rollback gap이 크면 비교할 installer/updater 대안. license notice 필요, exact dependencies/signature/rollback/client fit OPEN. 언어 중립성을 기능 검증으로 간주하지 않음 |

따라서 제안 bundle의 Python sidecar는 PyInstaller spike를 먼저 평가하되 PG binary 패키징과 OCR/native/model qualification을 별도 소유한다. 여러 packager/updater를 동시에 도입하지 않는다.03 최신 impact의 Alembic default-branch LICENSE blob `b03e235f9a94f5893b5d33eb8756eee57a26853f`는 MIT 관측이며, locked1.19.2 exact distribution 라이선스 검토 완료가 아니다.

03 final core20 report `6a62e0f2846e8d7d078c115e1c8630d6e8639ac3660c3fca97ca3ac05e1746c6`를 읽고 hash를 확인했다. generic wire+32 wire-only tests 저작, parent AST/import-text/hash 및 독립 scoped static PASS는 해당 owner의 결과다.02는 checker/tests/imports를 실행하지 않았다. full core20 미완성·UNAPPLIED·정책 HOLD·32 tests NOT_RUN을 유지한다. 이 checkpoint를 desktop 구현 완료나 전체 harness 검증으로 승격하지 않는다.
