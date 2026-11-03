# OCR-001 / 05 — 실제 OCR 연동의 최소 준비

2026-10-09 Asia/Seoul. **READY_FOR_REVIEW: 새 준비 범위만**. 기존 prototype source/synthetic DONE 수락은 보존한다. branch/commit null/null. 난이도 상, requested gpt-6.1-sol/high, actual unverified.

첫 선택은 **현재 프로젝트에 기록된 CPython3.12.10을 기반으로 별도 Windows AMD64 후보 환경을 준비하고 unified 모델의 새 profile qualification을 진행하는 경로**를 추천한다. 기존 수락native target/profile은 여전히 Windows11 AMD64/CPython3.12.14와 기존 unified profile이며 새3.12.10 후보에 이를 승계하지 않는다. CPU·FP32·동일74wheel/동일모델을 유지하고 첫 실제 시험은 en synthetic 한 장으로 한정하는 제안이다. 지금 재사용물은 현재hash가 일치한74wheel과 고정모델·프로필 명세다. PM/02 후보선택·새profile 결정, 설치/시험의 별도승인과 모델읽기 차단 해결이 선행한다. DB 단독 연결 준비는03이 OCR과 독립적으로 진행할 수 있다.

## 입력과 소유권

PM activation `C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-prototype-integration-preparation-20261009-01.md`: 4733 bytes / SHA256 `4429e3d8682be77de4874e80bcdd6055f9e60d3b4fa8a85542ef7b4a1315e99d` 확인. live AGENTS: 15721 / `99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be`. 실제 cwd는 `C:/Dev/qa-visual-automation`이었다. 역할 prompt, 이전 제출, registry/lock, 지정된 saved evidence와 현재 단계 기록을 읽었다.

이번 변경은 이 보고서와 같은 이름의 own handoff 두 파일뿐이다. source/profile/lock/model/admission/.env/공유4는 미수정. 준비에 필요한 기존 데이터가 충분하므로 새 helper 구현·테스트를 추가하지 않았다. 외부 폴더, 사용자 credential, host/VM 조사와 삭제는 없다.

## 고정 첫 후보와 최소 준비물

프로필 파일: `C:/Dev/qa-visual-automation/worker/ocr/profiles/registered/paddleocr-unified-medium-windows-amd64-cpython312-v1.profile.json`, 25849 bytes / file SHA256 `f73d83fa82d15cc27aff79c8f9e7b25f34782ae6db12d68f2c64490c9fee467e`. canonical profile digest는 `39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916`로 file hash와 다르다. 첫 fixture는 `C:/Dev/qa-visual-automation/tests/ocr/fixtures/runtime/en.png`(원본 10599 bytes / `5cebaf7105405219a5eeb73cd74c06d643e491ef232776afc82289a772ab2a00`). 선택 이유는 이미 최종 profile smoke가 있는 한정된 영어 경로로 interpreter/package/model 연결부터 확인하기 위함이다. 한국어/나머지 언어 및 Linux 의무는 이후에도 유지한다.

| 준비물 | 정확한 프로젝트 경로·수량 | 이번 확인 / 재사용 범위 |
| --- | --- | --- |
| Windows package closure | `C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/windows-wheelhouse/`의 saved manifest 지정 74개 wheel, 220256232 bytes | **현재 74개 size/SHA 모두 일치**, registered profile의 74 package 기록과도 일치. 재취득 불필요. 설치·native load는 별도 미실행. |
| Hash lock | `C:/Dev/qa-visual-automation/worker/ocr/requirements-windows.lock`, 7299 bytes | SHA `b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6`, 74 locked requirements. |
| Wheel inventory/source URLs | `C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/windows-wheel-manifest.json` | SHA `c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61`; filename/size/hash/official files.pythonhosted.org URLs. |
| Original resolver record | `C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/windows-resolver-report.json` | SHA `cb82762ec7c6abc7234726e2ef9ce48359ffbd000052c02148ba73af61a771e7`; 저장 공급기록이며 이번resolver 실행 없음. |
| Selected model root | `C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/model-cache/official_models/` | unified의 아래6파일, 합계139110993 bytes 필요.첫 파일읽기 거부로 현재bytes/hash 확인중단.기존root 가용성·불변성 미확인. |
| Model inventory | `C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/model-artifact-manifest.json` | SHA `c1f470956200736ad48dda6e6a8df5bc11daa2a7fda9f1907231e34ef99cc617`; extracted23개와 archive3개 원본source/hash.선택6개 기대입력 재사용. |
| Historical venv configuration | `C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/windows-venv/pyvenv.cfg` | 400 bytes / SHA `e35fd9da5ad6ab931ca3a72ff7aec88ef8386458d80e8705e55587fd4037d3da`, version3.12.14, system-site-packages=false.venv설정은 standalone배포물·현재실행가능성 증거가 아님. |

Direct pins는 PaddleOCR3.7.0, PaddlePaddleCPU3.3.1, PaddleX[ocr-core]3.7.2, opencv-contrib-python4.10.0.84, RapidFuzz3.14.6, RFC8785 0.1.4다.headless/GPU/no-deps 대체 없음.초기lock 비교는 `paddlex[ocr-core]`를 distribution명으로 잘못 비교했지만 저장행과wheel metadata 직접조회로 extras표기임을 확인했다.`paddlex-3.7.2-py3-none-any.whl` 2239708 bytes / `f1678bf650bbaccfd8f0d4e49d0ae631b4685c829fdae6e802ccd90d4fcb9a7f`가lock행과 일치한다.lock변경·추가wheel 재hash 없음.

모델은 official BOS archive에서 추출한 다음 기대파일을 사용한다.각 행은 등록profile의 기대값이며 현재파일hash PASS가 아니다.

| model root 아래 path | Bytes | SHA256 |
| --- | ---: | --- |
| PP-OCRv6_medium_det/inference.json | 312150 | 0f1a7ec35da36173529c7a60238b7f7919e3831929c3f700ad90ad4896adecd5 |
| PP-OCRv6_medium_det/inference.pdiparams | 61960476 | 85218d2e3d98f5a21c58b4220627be923a97aee5db3cc71f39536ab31ac53960 |
| PP-OCRv6_medium_det/inference.yml | 886 | 7298d5ead546584af2504d03355f881ac7a7bc0eb1e282d3e159277c1d0af871 |
| PP-OCRv6_medium_rec/inference.json | 221814 | 0b2e25e990bd072f1bf77d59d67d508bce6c4bd44af6624e0fb27d6da2cd00e8 |
| PP-OCRv6_medium_rec/inference.pdiparams | 76465087 | 1b01c79a914587933f615569e75de54f2e638ebb5d3f3b3c1b38c24ede8c7319 |
| PP-OCRv6_medium_rec/inference.yml | 150580 | 991b700facf5b50a7de193468207d5f4255b538dde0d312ae3b7c7a9b6873129 |

저장archive 위치는 `C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/model-archives/PP-OCRv6_medium_det_infer.tar`(62279680 / `144d0621e059566e5086e228829171591c144c2deb07b2dad4962214fbabfcf7`)와 같은폴더 `PP-OCRv6_medium_rec_infer.tar`(76851200 / `4eecc1c6a4623765042e6fc15446da0da110b7d875b6b72b2d351d2b2dbd4da6`)다.출처는manifest의 `https://paddle-model-ecology.bj.bcebos.com/paddlex/official_inference_model/paddle3.0.0/`.모델read거부 후archive 읽기·추출우회도 하지 않았고 현재archive완전성은 미확인이다.release installer가 아니다.

## 첫 사용자 조치와 이후 명령

사용자가 답할 최소선택은 **현재3.12.10 별도prototype 후보를 새qualification할지**, 혹은 **이미 알고 있는3.12.14 원본공급물/증빙을 제공할 수 있어 기존baseline 복원부터 할지**다. 후자에는 공급주체/release/build ID·WindowsAMD64 archive명·크기·SHA256·source/license와 과거실행 연결 증빙이 필요하다. PREP의 bundled 표기와venv cfg만으로 공급주체 또는 원본archive를 특정할 수 없다. 사용자가 모르는 공급자를 찾게 하는 일을 유일한 다음행동으로 남기지 않는다. 공식3.12.14 Windows installer가 있다고 가정하지 않는다.

| 선택 | 준비물·추가비용 | 추천 판단 |
| --- | --- | --- |
| 현재3.12.10 별도후보 / 추천 | 현재project launcher와 saved3.12.10 cfg, 검증된74wheel, 모델6개 read권한·hash, 새cache.02가 새profile ID/qualification metadata 결정,03이 별도runtime 연결 검토.새native imports·en smoke·실패/종료경계 시험은 후속승인·증거 필요. | pyproject Python범위>=3.12,<3.13와 cp312 wheels에 맞는 현실적 후보이며 이전source pytest가 이project launcher에서 완료됐다.이는3.12.10 native/ABI/DLL PASS가 아니다.공급자 미상 문제를 기다리지 않고 준비결정 가능. |
| 기존3.12.14 baseline 복원 | 위 정확runtime 공급물/증빙이 제공될 때만 executable path 고정 가능.모델권한·현재bytes/native확인은 여전히 필요. | 원본확보가 가능하면 기존profile과 동일baseline이라는 장점.미확인 공급원·binary를 가용하다고 가정하거나3.12.10으로 대신 실행할 수 없음. |

등록profile qualification.platforms는3.12.14를 고정한다.3.12.10 선택은 동일ID의 문구변경이 아닌 **별도candidate와 새profile에 대한 Architect/PM 결정**이다. 이번에 새contract/schema/profile/qualification 명세는 작성하지 않는다.전체12AC/host Q0를 이준비 선택조건으로 재부과하지 않는다.기존Windows profile은 기준입력으로 보존한다.

추천3.12.10 경로의 아래명령은 **후속 별도 승인용 NOT_RUN recipe**다. 현재project `.venv`와 historical windows-venv를 변경하지 않고 새candidate를 만든다.실행 전03/PM이 현재launcher의 정확version/architecture와 후보경로를 고정하고02의 새profile 결정이 필요하다.지금 새runtime 조회·생성·설치는 하지 않는다.

```powershell
# NOT_RUN. 추천3.12.10 선택과 정확version/architecture/새profile 고정 후 별도승인용.
$ocrApprovedPython = 'C:/Dev/qa-visual-automation/.venv/Scripts/python.exe'
$ocrCandidate = 'C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/prototype-native-runtime-candidate-cpython31210'
& $ocrApprovedPython -m venv $ocrCandidate
& ($ocrCandidate + '/Scripts/python.exe') -m pip install --no-index --find-links='C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/windows-wheelhouse' --require-hashes -r 'C:/Dev/qa-visual-automation/worker/ocr/requirements-windows.lock'
```

효과/위험: 기존base interpreter에 연결된 새venv와 native DLL을 포함한74distribution을 설치한다.새interpreter archive 설치명령은 아니다.별도위치라도 native code와 새파일 쓰기가 있으므로 현재준비승인은 실행승인이 아니다.기존 QA/DB/env/source는 보존한다.wheelhash 일치는 ABI/DLL load나 새qualification을 증명하지 않는다.3.12.14 선택 시 위launcher를 사용하면 안 되며 미확보 exact3.12.14binary로 별도recipe를 고정해야 한다.

후속 cache는 위 candidate 아래 `cache/paddlex`, `cache/paddle`, scratch의 새 일반 권한 경로를 제안한다(현재 생성/쓰기시험 없음). `QA_OCR_MODEL_ROOT`는 위 read 차단이 별도 승인·해결되고6개 기대hash가 확인된 root만 사용한다. `PADDLE_PDX_CACHE_HOME`과 `PADDLE_HOME`은 모델root와 분리한다. 기존 Backend child allowlist가 이3개를 전달하며 TEMP/TMP/HOME/USERPROFILE은 child scratch, OMP/MKL/OPENBLAS=1, `PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True`를 설정한다. 마지막 값만으로 network 차단을 증명하지 않는다.

첫 native 확인도 별도 PM 승인 후 exact candidate에서 package metadata/pip check와 한정된 contained native import, 이어 위 en fixture 하나의 source/OCR/verification/종료 확인으로 범위를 고정한다. guest/runtime evidence와 관리host Q0를 혼동하지 않는다. Backend job/API 경로를 열려면03/PM이 검토된 worker target/release ID 및 정확profile digest를 포함한 admission bytes/SHA를 제공해야 한다. `QA_OCR_ADMISSION_PATH/SHA256/WORKER_TARGET/RELEASE_ID`를 이번에 작성·활성화하지 않았다. source-only 직접adapter 시험은 production admission 발급과 별개다. 성공 전까지 실제 Web/OCR는 미준비로 표시한다.

## 실제 확인과 차단

실행한 것은 프로젝트 내부 PowerShell의 `Get-Location`, `Get-Content`, 좁은 saved-evidence 목록/검색, `ConvertFrom-Json`, `Get-Item`, `Get-FileHash`뿐이다. no-link guard는 project prefix를 확인하고 각 component의 ReparsePoint를 거부한 뒤 파일bytes/hash를 읽도록 구성했다. 첫 wheel+model file-inspection은 모델 첫파일 metadata 접근에서 중단(exit1). 이후 **이미 접근 가능한 wheel/manifest만** 독립적으로 확인한 명령은 exit0,74wheel0mismatch/74profilepackages0mismatch였다. 거부된 model path에는 재접근하지 않았다. 이는 helper/native 시험 사이클이 아닌 static file inspection이다. 새 코드·helper 테스트는 불필요하므로 NOT_RUN; 과거36PASS/1SKIP는 이번 시험으로 재귀속하지 않는다.

정확 차단 대상: `C:/Dev/qa-visual-automation/.pytest_cache/phase3-ocr-05/model-cache/official_models/PP-OCRv6_medium_det/inference.json`.
명령: bound-path checker 내부 `Get-Item -LiteralPath $ocrBoundCurrent -ErrorAction Stop` (`$ocrBoundCurrent`가 위 절대경로).
원문: `Access to the path 'C:\Dev\qa-visual-automation\.pytest_cache\phase3-ocr-05\model-cache\official_models\PP-OCRv6_medium_det\inference.json' is denied.`
목적은 read-only link/size/SHA 확인, 위험은 모델 파일 metadata/내용 읽기이며 설치·추론·ACL 변경은 포함하지 않는다. **filesystem denial이며 auto-review rejection이 아니다.** 정확동작의 별도 명시승인/운영경로 검토가 필요함을 PM에 전달했다. 승인 완료를 추정하지 않고 다른runtime/다른archive를 사용한 우회도 하지 않았다. 이후에도 permission 해결 전 모델bytes는 UNKNOWN이다.

지원 McClintock `01a11fd0-ec3c-70b3-9948-9fedf54d7f74`: 중/requested sol/medium/actual unverified, saved runtime provenance/cache 자료 반환, 편집·runtime/native/test 실행0, 완료 후 닫음. 독립Reviewer가 아니다. 지원은 지시한 지정입력보다 넓은 `.orchestration` inventory를 조회했고 이미 접근거부 이력이 있는 다른owner temp 경로까지 닿았다. 불필요한 범위조회였으며 재발하지 않도록 중단·닫았다. 부모는 해당 경로를 읽지 않았고 지원에 추가tool 없이 기존출력만 회신하도록 했다. 이 실수를 permission허용·환경FAIL해결로 기록하지 않는다.

지원의 원래명령은 `Get-Content -LiteralPath AGENTS.md; rg --files .orchestration | rg 'prototype-integration-preparation-20261009-01|PREP-OCR-001-05|handoff'`(exit1), 보존된 사유는 `액세스가 거부되었습니다. (os error 5)`다. root내 `.orchestration/reports/` 아래 정확거부 대상은 `backend-review-rework-03-risk-tmp`, `backend-review-rework-03-regression-tmp`, `backend-review-rework-03-full-final-tmp`, `backend-review-rework-03-full-tmp`, `REVIEW-UPLOAD-001-rereview-08-receipt-tmp`, `REVIEW-UPLOAD-001-rereview-08-b-win-tmp`, `REVIEW-UPLOAD-001-rereview-08-b-live-tmp`, `REVIEW-UPLOAD-001-rereview-08-a-tmp`, `REVIEW-UPLOAD-001-rereview-08-receipt-final-tmp`, `R08-WEB-002-review-08-tmp-20260912-a`, `BACKEND-OCR-001-observer-validation-evidence-12/primary/basetemp`다. `BACKEND-OCR-001-native-diagnostic-evidence-03/windows-identity-03-mokoyye2`도 출력에 있었으나 해당사유줄이 잘려 별도사유를 추정하지 않는다. 이번 준비물과 무관하므로 이목록 접근의 승인이나 복구를 요청하지 않는다.

역사적 Windows adapter matrix(`.../evidence/windows-adapter-matrix.json`, SHA `0f1964875c46e1f691dc83ba2b31a572c04af763bb9bc812224c078a581ee65a`)는 Windows11/Python3.12.14를 기록하지만 초기 profile digest를 담는다. 최종profile 연결은 `.../evidence/windows-final-profile-smoke.json`, SHA `0a9c24af0a382d4292ce64ef31b210fc7194b9582a1d2b369a6bfd33ffc64dfc`의 위canonicaldigest/en PASS 기록을 참조한다. 최종smoke 자체에는 Pythonversion 필드가 없으며 과거records의 연결자료로만 사용한다. runtime manifest SHA `237a3975cb7199f22382c722aee0ae6c1517ed0516945cc37833f10a8f692896`는 standalone interpreter payload hash가 아니다.

이번 native imports/probes/inference, runtime/package 설치·모델획득·copy/build·cache쓰기·DB서비스·migration·admission발급·Web연동은 모두 **NOT_RUN**.Phase3/fullQ0와12제품AC 보존.새release archive/installer를 발견·검증했다고 주장하지 않는다.PM01은 **3.12.10별도후보 추천 대 원본3.12.14제공 가능 시 복원**의 한정선택과 정확model read 차단을 묶어 사용자에게 한 번 전달하고08의 최소독립리뷰를 조율한다.02가 선택된 새profile 경계를 담당한다.03의 DB/storage 준비·DB단독 연동은 OCR 선택·native준비와 독립적으로 계속할 수 있다.
