# OCR-001 /05 두 파일 provenance map

2026-10-30 KST / C:/Dev/qa-visual-automation. 중/requested sol/medium, actual unverified. PM 읽기 배정만 수행. **현재 두 hash는10/09 독립수락된 초기형 소스와 정확히 같으므로, 미승인 변경 UNKNOWN은 해소된다. 실제 엔진 qualification·최신 배포 manifest 포함은 별도다.**

| 파일 | Worker42 이후 실제 delta | 승인/검증 범위와 남은 것 |
| --- | --- | --- |
| `worker/ocr/adapter.py` 현재3856 / `5b837dca3e39a170de2db32af37f52638f6285ba08aa4252123a05fb8b378e0d` | Git diff +6/-0: validate_schema_instance import, size/SHA 검사 다음 source-facts v1 검증, canonicalization/engine dispatch 전 profile-manifest v1 검증. profile AdapterError를 PROFILE_DIGEST_MISMATCH/OCR로 매핑 |10/09 owner36PASS1SKIP·08독립 신규14PASS 및 source ACCEPTED에 이 정확 핀이 포함됨. source 검증/오류 분류 수락이며 실제 native decoding/inference 증명 아님. |
| `worker/ocr/paddle_engine.py` 현재18609 / `382a16bfbb22a6422a108fe75755c0b428347ad4003582cc0bbf6ddedd1ed543` | Git diff +3/-0: `_decode`의 numpy/Pillow import try를 이미지 decode try와 분리, ImportError를 ENGINE_UNAVAILABLE/OCR로 매핑. 과거에는 미정의 UnidentifiedImageError handler 평가로 내부 예외가 가능했음 |동일10/09 정확 핀으로 source ACCEPTED. 부재 import·손상 image 예외 분류는 stubbed 회귀 범위. 성공 inference 본문/모델/options/profile/lock/matching 변경은 이 diff에 없음; 현재 native qualification을 추론하지 않는다. |

## 역사 baseline과 가장 최근 연결된 수락

- Git source 최초 commit `ec71113d7c81cde596064cdaf92130dd8c0b43f8`, 현재 HEAD `49301b7c9077b558c9b31be0cebfec0ed20e3588`에서도 두 baseline blob이 같다. Raw `git cat-file blob` 메모리 읽기/hash로 Worker42와 정확 일치 확인: adapter blob e8530b7f…3529/`aa052072b25d6c650dfdd732a56f70e826efba94a09852e4d45d80751caac045`; engine blob a9697a97…18500/`8715c57f9dc8a4b5352ecf1878a19cb3cbbff42fe18635209d23777b27228196`. 두 현재 파일은 Git상 uncommitted M이며 이번 수정은0. CRLF 안내는 Git 읽기 경고로, checkout/reset/add나 줄바꿈 변환을 하지 않았다.
- **05 제출:** `.orchestration/reports/OCR-001-05-prototype-first-cut-20261009-01.md`12859/`09f1c37df88e70d9ddcb0af631096f4d4f55de4fda6c5764259a4c96dc050284`, matching handoff6225/86a3daa6…. 현재 두 핀·delta·36PASS1SKIP를 명시. RapidFuzz 전용 skip 및 actual native NOT_RUN 유지.
- **08 독립 판정:** `.orchestration/reports/REVIEW-OCR-001-08-prototype-first-cut-20261009-01.md`18476/`53bc8e113da3e3f7e45b1c79aeee7bd9d673a3f1fdbaa3e34ea27cabef80b669`, matching handoff5516/e77b4265…. 보고서§05 검토와 changed-source 표가 두 정확 핀을 수락. 통합 CHANGES_REQUESTED는04 finding이며05는 ACCEPTED;08 신규14PASS/0.22s는 synthetic, native NOT_RUN.
- **PM 채택:** `.orchestration/handoffs/PM-prototype-first-cut-result-20261009-01.md`7000/`256418ad8a86b00cedb5ed6de45b66e358f16b05dfba311f9d8e7574087bbf0d`의 OCR-001/05 DONE prototype source accepted 및 owner36PASS1SKIP/08신규14PASS.09/25 양OS actual engine qualification은 변경 전 기록이며10/09 source-only 수락으로 갱신된 actual qualification이 아니다. 이번 명시 보고서/버전 범위에서 연결된 최신 source 승인은10/09, 변경 후 현재 target 실제 엔진 qualification은 UNKNOWN/기록상 NOT_RUN.

## 03 포함 여부 / 다음 scope 판단

03 보고서 `.orchestration/reports/BACKEND-OCR-001-03-prototype-first-cut-20261009-01.md`13655/764530e2…는05 최종 pair와 두 현재 핀을 **수신**했다고 명시한다. 이것은 최신 배포 manifest 포함 증거가 아니다. 알려진 역사 `.orchestration/reports/BACKEND-OCR-001-runtime-conformance-source-manifest.txt`10669/73bcf6e6…에는 두 Worker 경로의 행이 없고, 그 시점 Worker42 비교는 별도 기록이다. **검증 가능한 더 최신03 배포 manifest 경로/핀은 이번 명시 근거에 없으므로 포함 여부 UNKNOWN.** 05 source-manifest39(6782/ac779fae…)는08 보고에 고정돼 있으나 cache에 있어 이번 접근하지 않았다.

남은 것은 두 파일 재구현·재순수시험이 아니다.03이 선택한 현재 source/image manifest에 위 accepted3856/18609 핀을 연결하고, 해당 runtime/model/containment의 실제 qualification 및 제품 진입 증거를 별도로 고정해야 한다. 역사 native PASS를 변경 revision으로 승계하거나 source 수락만으로 live gate를 열지 않는다. 이전 O17 인계의 두 hash provenance UNKNOWN을 이 자료로 좁힐 수 있으나 actual02/live 활성화 충족 선언은 아니다.

지정 source/owner/reviewer/PM 보고와 읽기 전용 Git 비교·일반 hash만. 신규 MD1개 외 source/sharedmaster 변경0. cache/model/denieddirs/광범위 reports 검색0; runtime import/native/시험/fixture/새 harness/정책설계/설치ACL삭제push0. 기록된36/14 시험은 재실행하지 않았다. PM 접수 후 이 좁은 배정 종료.
