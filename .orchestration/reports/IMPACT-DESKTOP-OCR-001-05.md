# IMPACT-DESKTOP-OCR-001 / OCR·Verification Desktop 전환 영향

- Date: 2026-09-29
- Owner: 05 OCR / Verification Engineer
- Activation: `.orchestration/handoffs/CR-DESKTOP-001-01.md`
- Status: **READY_FOR_ARCHITECT_INTEGRATION — planning impact note only.** Desktop plan acceptance, implementation activation, 배포 승인이 아니다.
- User direction: 외부 browser 접속 없이 사용하는 설치형 프로그램과 시작 시 update 확인. Local commit만으로 다른 PC에 update할 수 없으므로 selected remote release branch → CI → signed immutable artifact → 검증·안전교체가 제안되었지만 branch/channel/hosting/signing/auth/rollout/platform/topology는 미확정이다.
- Requested agent model: PM assignment는 `high Sol/high`이다. 이 task에서 실제 적용된 assistant model identity는 노출·감사되지 않아 **UNKNOWN**이며 requested model이 실제 사용되었다고 주장하지 않는다.
- Scope: 기존 OCR05 evidence를 보존한 채 model/native runtime packaging, offline assets, resource/platform qualification, update 중 OCR job과 version compatibility만 분석했다.
- Branch / commit: null / null.
- Execution: source·manifest·기존 report의 read-only 조회와 이 report 저장만 수행했다. Runtime probe, test, install, download, model reacquisition, model-cache traversal, permission/ACL 변경, update 실행, commit/push/deploy는 **NOT_RUN**이다.

## 1. 현재 실제 evidence와 배포 전제

현재 실제 qualified OCR runtime은 CPython 3.12.14, PaddleOCR 3.7.0, PaddlePaddle CPU 3.3.1, `paddlex[ocr-core]` 3.7.2, `opencv-contrib-python` 4.10.0.84, RapidFuzz 3.14.6, RFC8785 0.1.4 조합이다. CPU/FP32/`paddle_static`/one inference thread, network-disabled local models, immutable profile digest가 적용되었다.

실제 OCR model은 다음과 같다. 이는 future desktop 선택안이 아니라 기존 qualification에 실제 사용된 model이다.

| Family | Actual detector | Actual recognizer | Profile identity |
| --- | --- | --- | --- |
| en/ja/zh-Hans/zh-Hant | `PP-OCRv6_medium_det` | `PP-OCRv6_medium_rec` | platform별 `paddleocr-unified-medium-...-v1` |
| ko | `PP-OCRv6_medium_det` | `korean_PP-OCRv5_mobile_rec` | platform별 `paddleocr-korean-medium-...-v1` |

Model archive 총량은 152,811,520 bytes이고 production에 필요한 unique extracted runtime files 9개의 총량은 152,767,427 bytes다. Windows wheelhouse는 74 artifacts / 220,256,232 bytes, Linux wheelhouse는 72 artifacts / 346,366,980 bytes다. 이 수치는 acquired wheel/model bytes이며 최종 installer, installed runtime, updater delta 크기가 아니다. Desktop artifact의 실제 설치 크기는 **UNKNOWN / NOT_RUN**이다.

| Evidence | Existing path | SHA-256 / identity |
| --- | --- | --- |
| OCR owner report | `.orchestration/reports/OCR-001-05.md` | `00bd6bad784e49a13201b4022a57bd7661d174c81818fa0c8d21394d4ea56d27` |
| OCR source manifest | `.orchestration/reports/OCR-001-05-source-manifest.txt` | file `98ea7e81109668dd073ef4f011b4d4c14eff3eea2a96340a00062f6850050b0a`; source aggregate `058a445d90b7c50897f77f503a31e7dd425ea71f845a70a40666816e3c7a7b94` |
| Model provenance | `.pytest_cache/phase3-ocr-05/model-artifact-manifest.json` | `c1f470956200736ad48dda6e6a8df5bc11daa2a7fda9f1907231e34ef99cc617` |
| Windows lock | `worker/ocr/requirements-windows.lock` | `b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6` |
| Linux lock | `worker/ocr/requirements-linux.lock` | `8136db6b61b6d4c25e9d433a701ff8397d620cda89b3f18516ab08839fb1b9d3` |
| Windows wheel manifest | `.pytest_cache/phase3-ocr-05/windows-wheel-manifest.json` | `c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61` |
| Linux wheel manifest | `.pytest_cache/phase3-ocr-05/linux-wheel-manifest.json` | `8531aa4878daf238a515629fbb8c8cc86208bb5a1297211f3e94766fed1ae7e8` |
| Windows actual matrix | `.pytest_cache/phase3-ocr-05/evidence/windows-adapter-matrix.json` | `0f1964875c46e1f691dc83ba2b31a572c04af763bb9bc812224c078a581ee65a` |
| Linux actual matrix | `.pytest_cache/phase3-ocr-05/evidence/linux-adapter-matrix.json` | `7d47783d57942b02a2546b5c214c7f77d9bfa5f1a050700e2e4306aa826a4215` |
| Final Windows profile smoke | `.pytest_cache/phase3-ocr-05/evidence/windows-final-profile-smoke.json` | `0a9c24af0a382d4292ce64ef31b210fc7194b9582a1d2b369a6bfd33ffc64dfc` |
| Final Linux profile smoke | `.pytest_cache/phase3-ocr-05/evidence/linux-final-profile-smoke.json` | `a3a887c6c5c2cb43f76cfa45ed4a02c02dbc9f87cdd30485abeb822fed9f8112` |

Final canonical profile digests는 Windows unified `39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916`, Windows Korean `00300d2aebd8097cba3879f8f35cae888c3e7a6b0abd3f426b654e5d7201c679`, Linux unified `89d587ee744e52a53593eae177366efe9b72079d6c0eacecad91c0ec916221ed`, Linux Korean `f4daa25d626111e2ca975c50abceaa838e2a3f5d49bcec69fdeab5cea3723c16`이다.

`.pytest_cache/phase3-ocr-05/model-cache`, wheelhouse, qualification venv는 qualification input/cache이며 signed desktop release artifact가 아니다. 이 cache를 installer에 임의 복사하거나 사용자 PC에서 first-run network download로 재구성해서는 현재 qualification을 계승할 수 없다. CI가 exact manifest에서 release-owned model/runtime payload를 생성하고 immutable artifact digest/signature에 포함해야 한다.

## 2. 기존 산출물 재사용 판단

| Artifact / behavior | Decision | Desktop 영향 |
| --- | --- | --- |
| `worker/ocr`, `worker/verification`, v1 schemas | **재사용 가능** | DB/UI topology와 독립적인 pure adapter/matching core다. Desktop process boundary와 package resource inclusion은 별도 검증이 필요하다. |
| Immutable profile IDs/digests, model hashes, wheel/native provenance | **재사용 가능한 qualification baseline** | Release manifest가 exact profile/runtime/model mapping을 유지할 때만 계승된다. 다른 model/options/version은 새 profile identity가 필요하다. |
| Windows/Linux actual multilingual evidence | **역사적 evidence로 보존** | Current source/profile baseline에는 유효하지만 desktop installer, updater, signing, clean-machine startup evidence가 아니다. |
| Platform-aware registry and `QA_OCR_MODEL_ROOT` fail-closed behavior | **재사용 권고** | Active release의 read-only model root와 writable cache를 분리해야 한다. Path는 API/job input이나 release identity가 될 수 없다. |
| Windows runtime qualification | **부분 재사용** | CPython 3.12.14/Windows 11 x64에서 실제 inference는 통과했다. 기존 2GiB evidence는 peak RSS 측정과 threshold assertion이며 Windows OS-level hard containment 증빙은 아니다. |
| Linux runtime qualification | **부분 재사용** | Debian 13 x86-64/glibc 2.41 및 `libgl1`, `libglib2.0-0t64`, `libgomp1` 조합만 증명한다. AppImage/Flatpak/Snap/다른 distro 또는 bundled native libs를 일반화하지 않는다. |
| `.pytest_cache` model/wheel/venv bytes | **배포 artifact로 부적합** | Untracked cache, host permission, writable cache state가 섞여 있다. CI가 source manifest에서 새 signed release payload를 만들어야 한다. |
| Existing durable OCR job/profile snapshot/fencing contract | **설계 원칙 재사용, topology-bound** | Local/remote/hybrid Backend와 DB 선택 후 Owner03이 updater quiescence와 resume/rollback semantics를 구체화해야 한다. |
| Browser delivery evidence | **Desktop acceptance로 사용 불가** | OCR algorithm evidence는 보존하지만 browser/server hosting evidence는 새 delivery acceptance가 아니다. |

## 3. Local bundled OCR, remote worker, hybrid 비교

### Local bundled OCR

사용자 요구와 가장 직접적으로 맞는 제안이다. External browser 없이 동작하고 screenshot/model data를 PC 밖으로 보내지 않으며 network unavailable 상태에서도 OCR을 수행할 수 있다. Initial release에는 Python/native runtime과 three model set을 signed immutable payload로 포함해야 한다. Windows evidence 기준 acquired wheel+runtime model bytes만 약 373MB decimal이며 final installer/installed footprint는 더 클 수 있다.

위험은 큰 artifact와 update bandwidth, Paddle/OpenCV native DLL 수집, antivirus/file-lock behavior, writable Paddle cache, signer가 model weights 재배포를 포함할 수 있는지에 대한 license 검토다. Existing model source/repository license evidence를 library license와 동일시해 weight redistribution permission을 자동 확정해서는 안 된다.

### Remote OCR worker

Thin desktop와 중앙 model update는 가능하지만 현재 사용자 요구가 뜻하는 offline 범위가 확정되지 않았다. “외부 browser 없음”은 remote network service 허용과 같지 않다. Screenshot upload, authentication, tenant isolation, latency, service availability, retention/privacy, remote profile/version transparency가 새 요구가 된다. 현재 approved hosting/auth/signing/service 운영 evidence가 없으므로 **제안 대안 / implementation HOLD**다.

### Hybrid

Local default와 explicit remote fallback 또는 선택을 제공할 수 있지만 두 runtime의 profile digest, data routing, privacy UI, result equivalence, offline fallback을 동시에 유지해야 한다. V1 최소 cut으로는 복잡도가 크다. 사용자가 remote processing과 data policy를 명시적으로 선택하기 전까지 자동 remote fallback을 금지해야 한다.

### OCR05 권고

Architecture의 minimum viable proposal에는 **local bundled OCR을 기본 권고안**으로 두고 remote/hybrid는 사용자 결정이 필요한 대안으로 표시한다. 이는 Windows-first나 특정 desktop framework 선택을 승인하는 의미가 아니다. 첫 supported OS, Electron/Tauri/native, embedded/local/remote Backend·DB는 여전히 미확정이다. Initial supported release는 선택된 OS용 runtime과 필요한 모델을 함께 제공해 설치 후 browser나 model download 없이 OCR 가능해야 한다. 별도 model pack을 사용한다면 app artifact와 동일한 trust chain의 signed immutable subordinate artifact이고 install 완료 전에 전부 검증되어야 한다.

## 4. Desktop release에 필요한 OCR payload contract

Signed release metadata 또는 그 hash-covered manifest는 최소 다음을 고정해야 한다.

- release ID/version, source commit SHA, release channel, target OS/architecture/runtime ABI;
- application/backend schema compatibility, OCR `adapter_version`, profile IDs와 canonical digests;
- Python/PaddleOCR/PaddlePaddle/PaddleX/OpenCV/RapidFuzz/RFC8785 exact versions 및 full lock/wheel hashes;
- model file relative paths, byte sizes, SHA-256, source/license evidence;
- native runtime artifacts 및 selected packaging format가 요구하는 external system dependencies;
- normalization/matching versions, runtime policy(CPU/FP32/one-thread/network false), minimum updater/bootstrap version;
- artifact size/digest/signature와 release metadata authentication identity;
- compatible durable job/snapshot/result schema range와 rollback compatibility range.

Runtime layout는 immutable versioned release root와 writable application data/cache를 분리해야 한다. `QA_OCR_MODEL_ROOT`는 active verified release의 read-only model directory를 가리키고 Paddle temp/cache/locks는 versioned writable cache로 분리한다. User data, screenshot originals, durable jobs, settings는 release replacement directory 안에 두지 않는다.

Current adapter는 inference 전에 profile package versions와 model files를 exact 검증하며 model files를 읽어 hash한다. Desktop startup/update 최적화를 이유로 이 검사를 생략하거나 mutable “latest” model alias로 바꾸면 기존 contract/evidence를 계승하지 못한다. Immutable release activation 시 검증 결과를 안전하게 재사용하는 최적화는 별도 contract와 tamper model, qualification이 필요하다.

## 5. Startup update와 OCR job quiescence

Update check는 startup에서 bounded하게 수행하되 network failure가 last-known-good complete release의 offline launch를 막아서는 안 된다. Partial download, unverified model pack, unsigned/wrong-platform/downgrade artifact는 active release가 될 수 없다. Download/staging은 old release와 별도 directory에서 진행할 수 있지만 activation/replacement는 다음 quiescent boundary를 요구한다.

1. New OCR job claim을 중지하고 현재 runner generation/token/lease 상태를 durable하게 확인한다.
2. Active OCR child가 있으면 bounded deadline까지 정상 완료를 기다린다. 완료 output은 기존 fence가 유효할 때만 commit한다.
3. Deadline 또는 resource policy로 child를 종료하면 partial OCR/verification output을 publish하지 않는다. Job은 existing lease/retry semantics에 따라 compatible runner가 재처리한다.
4. New release가 모든 queued/running/retry job의 frozen `profile_id`/digest와 adapter/result schema를 처리할 수 있는지 확인한다.
5. Old-profile jobs가 남았다면 old runtime/model payload를 retain하거나 drain 전 activation을 막는다. 새 model/version/options를 기존 profile ID에 덮어쓰지 않는다.
6. Signed staged release를 atomic active pointer/safe replacement로 선택하고 restart한다. Windows in-use DLL/model file을 제자리 교체하지 않는다.
7. New runner가 compatible jobs만 claim한다. Incompatible schema/profile이면 silent fallback 없이 update activation rollback 또는 explicit operational hold를 선택한다.

Application process가 OCR child 외 UI/embedded Backend/DB도 포함하면 current 2GiB budget은 OCR child gate로 유지하고 whole-application memory budget을 별도로 정해야 한다. Updater download/hash/signature 작업과 OCR이 동시에 수행될 때 CPU/I/O interference도 qualification 대상이다.

## 6. Version, queued job, rollback compatibility

| Change | Required disposition |
| --- | --- |
| App/UI-only, exact OCR runtime/profile unchanged | Frozen profile digest가 같고 package/model payload가 보존되면 OCR job resume 가능 후보. Desktop integration test 필요. |
| Package/native runtime change | New qualification과 보통 새 profile identity/release compatibility entry 필요. 이전 job을 처리할 old runtime retention 결정 필요. |
| Model/options/preprocessing change | 반드시 새 profile ID/digest. Existing queued/retry jobs는 old exact profile로 처리한다. |
| `adapter_version`, output schema, normalization/matching version change | New versioned schema/config; Owner03 persistence/read compatibility와 migration 필요. Mixed-version job test 없이는 activation 불가. |
| DB/job schema change | OCR05 단독 결정 불가. Owner03 migration/backup/rollback matrix가 old/new runner compatibility를 증명해야 한다. |
| Rollback | Old binary가 current DB/job/profile metadata를 읽고 old profile payload가 남아 있을 때만 가능. Incompatible schema로 silent rollback 금지. |

Release cleanup은 active/rollback release만 보고 old model/runtime를 삭제하면 안 된다. Durable DB에 참조된 nonterminal job과 retained result provenance가 요구하는 profile/runtime 보존 정책을 먼저 정해야 한다. Completed result에는 safe runtime manifest/hash가 남지만 recomputation 또는 retry 가능성을 요구한다면 artifact retention 기간도 release policy에 포함해야 한다.

## 7. 보존해야 할 양 OS/resource/failure gates

- Windows와 Linux qualification은 서로 대체하지 않는다. Windows-first는 proposal이며 Linux profile/evidence를 삭제하거나 자동 downgrade하지 않는다.
- OCR attempt budget 300s, child RSS 2GiB, one child per runner, one inference CPU thread를 유지한다.
- Windows desktop은 process tree에 대한 enforceable hard memory/time containment와 owned-child termination을 새로 증명해야 한다. Existing peak measurement만으로 containment PASS를 주장하지 않는다.
- Linux packaging format가 Debian 13/glibc 2.41 baseline과 달라지면 native load, package/license provenance, display-free execution을 다시 qualify한다.
- Offline model digest validation, no network fallback/download, single OpenCV distribution, no HighGUI/window calls, model missing/corrupt/package/platform mismatch fail-closed를 유지한다.
- 과거 failure를 release engineering gate로 유지한다: unwritable user cache, missing `libGL.so.1`, missing `libgomp.so.1`, CP949 child output corruption, missing RFC8785 in worker lock, model download stall, sandbox/model-cache permission 제한, native package delimiter defect. Installer/updater가 이 실패를 숨기거나 다른 model/package로 대체해서는 안 된다.

## 8. 미확정 결정과 blockers

| Decision needed | OCR impact |
| --- | --- |
| First supported OS: Windows only vs Windows+Linux | Release count, native runtime, qualification matrix와 support claim을 결정한다. |
| Local vs remote vs hybrid OCR | Installer size, offline promise, screenshot data boundary, auth/hosting 필요성을 결정한다. |
| Electron/Tauri/native 및 Backend/DB topology | OCR child launch/supervision, resource isolation, model path와 update ownership을 결정한다. |
| Installer/container format | Python/OpenCV/Paddle native collection과 Linux dependency strategy를 결정한다. |
| Release branch/channel/hosting | 어떤 commit이 release이며 model/runtime artifact를 어디서 받는지 결정한다. |
| Signing/auth/key rotation | Model/runtime/update metadata trust root와 compromised release recovery를 결정한다. |
| Update policy and quiescence UX | Startup deadline, prompt/forced behavior, active job wait/cancel/restart semantics를 결정한다. |
| Old release/profile retention | Queued/retry job와 rollback 가능 기간, disk budget을 결정한다. |
| Model redistribution approval | Bundled model weights를 signed installer/model pack에 포함할 수 있는지 결정한다. |

이 결정 전에는 desktop OCR package, installer hook, updater integration, remote worker, model relocation을 구현하거나 현재 profile을 desktop-available로 자동 승격할 수 없다.

## 9. 권장 후속 tasks와 ownership

1. **Architect02 / ARCH-DESKTOP-001**: user decision table과 selected topology, release/update trust, quiescence, rollback contract에 이 note를 반영한다.
2. **PM01**: platform/topology/framework/release channel/hosting/signing/model redistribution/update policy를 명시적으로 채택한 뒤 implementation task를 활성화한다.
3. **Owner03**: durable job/DB migration compatibility, stop-claim/drain/lease takeover, updater activation/rollback과 process supervision contract를 소유한다.
4. **Owner05 future `DESKTOP-OCR-PACKAGING-001` proposal**: selected OS/framework/release format가 확정된 뒤 exact runtime/model payload builder, signed manifest input, offline clean-machine OCR, native/resource qualification을 소유한다. 현재 task에서는 활성화하지 않는다.
5. **Owner04**: update/offline/error/quiescence UX와 accessibility를 selected framework에서 구현한다.
6. **Owner06**: screenshot originals/upload queue가 release 교체와 rollback에서 보존되는 경계를 검증한다.
7. **Reviewer08**: exact architecture adoption과 impact notes가 모두 제출된 뒤 별도 PM activation으로 독립 review한다.

## 10. Falsifiable validation proposal — 전부 NOT_RUN

현재 planning-only 범위에서는 아래 검증을 실행하지 않았다.

- **Clean install/offline**: selected OS clean VM에 signed installer만 설치하고 system Python/browser/model network 없이 app 시작, five-locale actual OCR, verification, shutdown을 통과한다.
- **Artifact integrity**: runtime/model manifest의 모든 path/size/hash/signature를 검증한다. Missing/corrupt/extra/wrong-platform/unsigned artifact는 activation 또는 OCR 전에 명시적 오류로 닫히며 download fallback이 없다.
- **Native packaging**: exactly one OpenCV distribution, Paddle/cv2 native import, no HighGUI, required DLL/shared-library/license inventory를 packaged artifact에서 검증한다.
- **Resource containment**: actual desktop parent가 OCR process tree를 Windows/Linux에서 300s/2GiB/one-thread로 enforce/observe하고 over-limit child를 종료해 `ENGINE_RESOURCE_LIMIT`로 처리하며 partial result를 publish하지 않는다.
- **Update while idle**: signed N→N+1을 stage/verify/atomic activate하고 settings, screenshot originals, DB/jobs를 byte/record evidence로 보존한다.
- **Update during OCR**: active child의 finish-before-switch와 forced-stop 두 경로에서 stale generation finalize/partial result가 없고 job이 exact compatible profile로 한 번만 commit된다.
- **Old-profile queue**: N profile job을 queue/retry 상태로 남긴 뒤 N+1 update에서 old runtime retention 또는 activation block이 계약대로 동작한다. New model이 old profile ID로 실행되면 실패다.
- **Update failures**: offline metadata timeout, interrupted/resumed download, tampered signature/hash, downgrade, wrong architecture, disk-full, in-use file을 주입하고 last-known-good release가 유지되는지 확인한다.
- **Rollback compatibility**: N+1 DB/job change 뒤 N rollback이 compatibility manifest에 따라 허용 또는 안전하게 거부되며 DB reset/data loss가 없다.
- **Remote/hybrid only if selected**: screenshot confidentiality/auth/tenant isolation, profile digest transparency, latency/deadline, service outage와 explicit no-remote-fallback policy를 검증한다.

기존 OCR tests 23 passed, Windows/Linux actual matrices와 resource measurements는 historical retained evidence다. 이 note 작성 시 재실행하지 않았으며 desktop packaging/update acceptance로 표시하지 않는다.

## 11. 결론

현재 OCR core와 immutable profiles는 desktop 전환에서 유지할 가치가 높다. 가장 작은 사용자 요구 정합 경로는 selected OS의 local runtime과 three model set을 signed release에 함께 묶고, immutable side-by-side release와 quiescent job handoff를 사용하는 제안이다. Remote/hybrid, Windows-first, 특정 framework, local/remote DB는 아직 결정이 아니다. Desktop release는 기존 Windows/Linux qualification을 삭제하거나 넓게 일반화할 수 없으며, signed packaged artifact와 updater/process containment를 실제로 검증하기 전까지 desktop OCR availability/acceptance는 **NOT_RUN**이다.

## 12. 2026-09-29 additive GitHub release / OSS reuse findings

이 절은 `CR-DESKTOP-001-github-02.md`와 `CR-DESKTOP-001-oss-03.md`의 추가 조건만 반영한다. 기존 repository `https://github.com/dldnjsdn98-wq/qa-visual-automation.git`를 사용한다. Read-only local 확인에서 checkout은 `main`, `.github/workflows`는 absent, `pyproject.toml` version은 `0.1.0`이었다. `main`은 승인된 release branch가 아니며 `0.1.0`도 desktop release authority로 지정되지 않았다. Remote Actions/Releases/settings와 branch protection 상태는 **UNKNOWN**이다. 모든 commit을 release로 보지 않으며 push, CI 편집, release 생성, install, security/config 변경, 배포는 수행하지 않았다.

### Release eligibility와 OCR payload mapping 권고

| Trigger option | 장점 | 위험 / 필요한 control | OCR05 disposition |
| --- | --- | --- | --- |
| Immutable SemVer tag trigger | Release 의도가 명시적이고 tag가 한 commit을 고정한다. 재현·감사와 rollback identity가 단순하다. | Tag 권한·보호, version-file mismatch, tag 재지정 방지, duplicate event idempotency가 필요하다. | **권고**: selected protected release flow에서 tag가 release를 요청하고 embedded version/package metadata가 tag와 exact 일치해야 한다. |
| Selected branch의 version-file bump trigger | 사용자가 branch에 각 version을 push하는 흐름과 직접 연결할 수 있다. | 일반 commit과 release commit의 구분, concurrent/repeated build, version authority 충돌, rewrite/retry 시 같은 version의 다른 artifact 위험이 더 크다. | 대안. 채택하려면 selected protected branch와 단일 authoritative version file, monotonic version, exact commit gate를 PM/Architect가 먼저 결정해야 한다. |

CI는 `tag version ↔ authoritative embedded version ↔ source commit SHA ↔ application artifact digest/signature ↔ OCR runtime/profile/model manifest digests`를 한 immutable release record로 고정하고 mismatch를 reject해야 한다. 동일 tag/commit 입력의 duplicate trigger는 동일 artifact를 재사용하거나 byte-identical result만 허용하고, 같은 version/tag에 다른 digest를 publish하지 않아야 한다. Branch/channel/tag naming, protection, signing identity, hosting과 rollout은 user/PM decision이다. GitHub Actions/Releases는 기존 repository에서 사용할 수 있는 candidate일 뿐 remote compatibility는 검증되지 않았다.

OCR release subordinate manifest는 4절 contract에 더해 qualified package tuple(CPython 3.12.14, PaddleOCR 3.7.0, PaddlePaddle CPU 3.3.1, `paddlex[ocr-core]` 3.7.2, `opencv-contrib-python` 4.10.0.84, RapidFuzz 3.14.6, RFC8785 0.1.4), platform lock/wheel hashes, profile IDs/digests, model relative path/size/SHA-256와 model/license evidence를 release commit에 연결해야 한다. Current Windows wheelhouse 74 files / 220,256,232 bytes, Linux wheelhouse 72 files / 346,366,980 bytes, model manifest 23 files / 152,769,632 bytes, production unique model files 9 files / 152,767,427 bytes는 qualification input 규모이며 installer/installed-size claim이 아니다. Signed CI build가 이 exact inputs에서 release-owned payload를 새로 만들고 app artifact 또는 같은 trust chain의 immutable model pack으로 publish해야 한다.

### Official upstream snapshot과 OCR 범위 disposition

아래는 2026-09-29에 official GitHub release/tag source와 tag-bound LICENSE/README/`pyproject.toml`을 browser로 read-only 조회한 결과다. Release date는 UTC다. Source를 download·install·execute하지 않았고 advisory database, full dependency closure, Paddle/OpenCV packaging 동작은 검증하지 않았다.

| Candidate / official source | Exact upstream identity / dated maintenance evidence | Verified license and supported surface | Native/transitive / redistribution notes | OCR05 disposition |
| --- | --- | --- | --- | --- |
| [PyInstaller](https://github.com/pyinstaller/pyinstaller) | `v6.22.3`, commit `ecd7993d65c43b254f4e3f718e36d5b4a70a3ed5`, release `2026-09-12T21:55:20Z`; repository not marked archived | `GPL-2.0-or-later WITH Bootloader-exception`; runtime hooks/additional runtime modules Apache-2.0, isolated submodule dual MIT. README: Python 3.8–3.15, Windows/macOS/GNU/Linux; per-target build, not cross-compiler. | Bootloader exception permits linked/embedded final combinations, but PyInstaller source modifications remain GPL-governed; Apache/MIT notices and every bundled third-party/native/model license remain required. CPython bootloader, hooks and collected Paddle/OpenCV DLL closure must be SBOMed. | **Preferred OCR packaging proof-of-concept candidate**, because CPython 3.12 and major native-package collection are explicitly supported. Paddle 3.3.1/OpenCV/model clean-machine behavior remains **UNVERIFIED**; no adoption yet. |
| [Nuitka](https://github.com/Nuitka/Nuitka) | GitHub Releases page has no releases; latest tag `4.2.2`, commit `2050236e00d3ae2ec6203453e5d0c79d0a8e0d9a`, tag date `2026-09-18T20:03:09Z`; repository not marked archived | Compiler `AGPL-3.0` plus `Nuitka Runtime Library Exception 1.0`; exception permits Target Code under terms of choice while compiler modification/distribution remains AGPL. README: CPython, Python 2.6/2.7 and 3.4–3.14; Linux/FreeBSD/NetBSD/macOS/Windows. | Requires C/C++ toolchain; Windows compiler path includes Visual Studio or Nuitka-managed MinGW/Zig constraints. Build-only versus redistributed compiler, notices/source offer and plugin/component licenses require legal/SBOM review. | **Secondary candidate**. Potential native compatibility and performance benefit, but build complexity and exact Paddle plugin/native closure are **UNVERIFIED**. |
| [Briefcase](https://github.com/beeware/briefcase) | `v0.4.5`, commit `10d54df7d2ad64a17c07f194cecc9b037d68f5da`, release `2026-09-08T08:38:07Z`; repository not marked archived | BSD-3-Clause; `pyproject.toml` requires Python `>=3.11`; README targets macOS, Windows, Linux, iOS/iPadOS, Android and Web. | Binary redistribution must reproduce copyright/license/disclaimer. Tool dependencies include packaging/pip/setuptools/wheel/build, Cookiecutter, GitPython, psutil, httpx and target-specific tooling; generated templates/support packages can carry separate licenses. | **Architecture-level packaging candidate**, but Paddle/OpenCV scientific native-wheel inclusion and selected desktop framework integration are **UNVERIFIED**. Lower OCR-specific confidence than PyInstaller until a clean-machine proof exists. |
| [PyOxidizer](https://github.com/indygreg/PyOxidizer) | `pyoxidizer/0.24.0`, commit `42513bf0417cf61bf879be7360d55ae3d3bf2637`, release `2022-12-30T01:38:05Z`; repository not marked archived, but latest visible `main` commit is `1ceca8664c71f39e849ce4873e00d821504b32bd` dated `2024-11-03` | MPL-2.0; Rust-based embedded Python/single-file packaging for cross-platform application distribution. | Rust/Cargo and embedded-Python dependency closure is substantial; MPL-covered modified files and notices/source availability need review. Current Paddle/OpenCV embedding compatibility is **UNKNOWN**. | **Reject for current shortlist** due old release and stale visible maintenance compared with active alternatives; reconsider only with new maintenance/security evidence. |
| [python-tuf](https://github.com/theupdateframework/python-tuf) | `v7.0.1`, commit `49eb1da48c58cf0cbb0f2e490f7ad39fbd8c1f15`, release `2026-09-01T12:05:31Z`; repository not marked archived | Dual `Apache-2.0 OR MIT`; Python `>=3.10`, classifiers include Windows/macOS/POSIX/Linux; dependencies `securesystemslib~=1.0`, `urllib3~=2.0`. | Reference/client metadata framework for compromise-resilient updates, not installer, process quiescence or artifact builder. Preserve selected license/NOTICE and full transitive inventory. | **Recommended trust-design reference / possible dependency evaluation** for signed metadata, rollback/freeze protection. Integration choice belongs to Architect02; it does not replace application signature, installer, OCR compatibility or job-drain logic. |
| [sigstore-python](https://github.com/sigstore/sigstore-python) | `v4.5.0`, commit `181074f4dc11b7e85ef44556e25248ef14fcb554`, release `2026-07-28T07:32:46Z`; repository not marked archived | Apache-2.0; Python `>=3.10`; CLI/API supports keyless/OIDC signing, Sigstore bundle verification and explicit offline verification with a bundle. | CI signing may depend on OIDC, transparency-log and trust-root operations; offline desktop verification still requires shipped bundle/trust material and rotation/recovery design. Apache NOTICE plus all transitive crypto/network licenses require inventory. | **Signing/verification component candidate**, not a full updater. Keyless CI and offline updater consequences need Architect/security decision before adoption. |
| [Velopack](https://github.com/velopack/velopack) | `1.2.161`, commit `92d6a1c91716729d449034df5c50307dcce39493`, release `2026-09-29T11:39:58Z`; repository not marked archived | MIT; README states installer/auto-update support for Windows/macOS/Linux, Rust-native and language-agnostic clients. | Copyright/license notice must accompany substantial copies. Exact platform package/native dependencies, signature trust, downgrade/rollback behavior and client-language integration were not verified. | **General updater candidate for Architect02/UI04 comparison**. OCR05 does not select it; any adoption must still enforce side-by-side activation, job quiescence, profile retention and exact manifest verification. |

`PyInstaller` and `Nuitka` are serious native packaging comparisons; `PyInstaller` is the current OCR-focused first proof candidate without becoming a final framework choice. `python-tuf` and `sigstore-python` provide complementary trust primitives, while Velopack is a broader updater option; none alone satisfies the app-specific database/job/profile rollback contract. Public GitHub visibility is not a license. Full component license inventory, source-offer/NOTICE handling, model-weight redistribution permission, SBOM, vulnerability/advisory review and exact selected-version lock remain release blockers. Architect02 owns the consolidated source/decision matrix and final framework/update recommendation.

### Remaining UNKNOWN / validation status

- Selected release branch/channel/tag protection, remote GitHub Actions/Releases availability, permissions, runner OS, artifact retention and signing identity;
- authoritative app version file and whether `pyproject.toml` remains package-only metadata;
- exact installer format, final artifact/installed/delta size, antivirus/file-lock behavior and Windows process-tree containment;
- each candidate's complete native/transitive closure and current security advisories at adoption time;
- PaddlePaddle/PaddleOCR/OpenCV/model redistribution compatibility with the selected packager and every component/model notice/source obligation;
- clean-machine offline OCR, update, rollback, duplicate-trigger and tamper tests.

No implementation, runtime probe, dependency install, upstream download/execution, CI edit, release creation or test was performed for this addendum. Existing evidence remains historical; every desktop validation item in section 10 remains **NOT_RUN**.
