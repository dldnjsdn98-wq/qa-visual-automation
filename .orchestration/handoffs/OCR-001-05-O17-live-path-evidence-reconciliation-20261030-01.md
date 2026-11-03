# OCR-001 /05 O17·AC-P3-04 증거 조정

2026-10-30 KST / C:/Dev/qa-visual-automation. 상/requested sol/high, actual unverified. 원본05 `01a07127-0569-7a52-baa7-9829f2886e1b`, PM `01a06f36-8c18-7e01-8783-34f726415b9b`. 지정04 follow-up와 PM r1 host decision 전체 읽기. F1r1 source+기록10검사 수락은 재개하지 않았다.

**제품 경로는 `ocr_source.py:110..118 → ocr_execute → execute_paddle → verify_execute`로 이미 구현됐으며 preparation 모듈을 호출하지 않는다.** fixture 준비 수락은 제품 runtime/admission/O17을 대신하지 않는다. 해당 fixture를 모든 제품 경로의 새 선행조건으로 추가할 근거도 없다. 선택한 준비 경로를 사용할 때 기존 gate는 유지한다.

| 경계 | 현재/저장 증거 | 제품 실제 진입에 필요한 것 |
| --- | --- | --- |
| O17·현재 Worker 소스 | 계약§8은 실제 API/worker/DB/Web·rerun·이력/source/result 요구. 선택13개 중11개가 역사 Worker42 manifest와 동일하나 adapter.py·paddle_engine.py는 다름 | 아래 현재2핀의 승인/qualification provenance 및03 최신 Backend manifest 포함 여부를 대조.9월 pre-fix live PASS는 변경 revision 검증이 아니다. 차이를 곧바로 결함/과거 증거 무효로 단정하지 않는다. |
| Profile/runtime | 등록4 profile raw bytes는 역사와 동일. Windows qualification.platforms=3.12.14, runtime_policy.python 값은 `3.12`. 별도 `3.12.10` 준비 candidate는 계획 ID이며 canonical digest/등록/qualification 없음 | QUALIFIED·production_eligible와 실제 선택 target qualification 필요. 기존3.12.14 ID를3.12.10으로 재지정하지 않는다. registry 문구만으로 현재 runtime 준비를 증명하지 않는다. |
| Package/model/엔진 | 두 lock·en.png·fixture manifest 현재 hash 일치.74wheel 일치는10/09 저장 관측, 양OS 실제 OCR PASS는09/25 귀속. 현재 interpreter/native/model6개 bytes UNKNOWN; detector inference.json 저장 read denial 해소 증거 없음 | exact 차단 대상의 승인된 처리 뒤 현재 모델 size/hash·immutable root/cache·native/엔진·종료 확인. 이번 모델/cache/상위/archive 재접근0. 준비 PASS는 실제 Paddle 또는 모델 준비가 아니다. |
| 제품 admission·live | API `_profile_available`와 runner가 exact profile/digest+worker_target/release를 공유하는 content-pinned assertion 요구. 기본 fail-closed | 현재 qualified release assertion bytes/SHA/대상은05 자료로 확정 못함.03의 Backend/image/DB 현재 증거와 결합 후04가 현재 harness/fixture를 고정해 실제 O17+rerun. test-only qualification admission은 production 발급이 아니다. |
| Native6잔여·수명 | DLL/ABI, issuer/current packet+source inclusion, current content/runtime, ancestor/name continuity, writable maps, synchronous latency 미해소. PM은 r1 indefinite parent retention에 commit 불가 | control packet과 제품 admission은 별도 계약. Win32 fixture ABI는 Paddle/전체 worker 예산을 증명하지 않는다. 제품에도 실제 runtime/content·무결성·bounded containment 증거가 필요하나 control-specific 보증을 모든 제품 경로에 확대하지 않는다. 제품300s/2GiB containment source의 현재 qualification도 별도다. |

## 확인 핀

- 현재 adapter.py3856 / `5b837dca3e39a170de2db32af37f52638f6285ba08aa4252123a05fb8b378e0d`(역사3529/aa052072… 불일치).
- 현재 paddle_engine.py18609 / `382a16bfbb22a6422a108fe75755c0b428347ad4003582cc0bbf6ddedd1ed543`(역사18500/8715c57f… 불일치). 변경 의미/승인 provenance를 닫은 감사는 아니다.
- registry3792/61b802ce…, verification adapter19296/0590d703…, normalization1300/79ba9cd7… 및 등록4 profile raw bytes는 역사 manifest와 일치. 저장 canonical digest: Windows unified39917d5b…/Korean00300d2a…, Linux unified89d587ee…/Koreanf4daa25d…. 전체 digest는 OCR-001-05.md 그대로; 이번 canonical 재계산/import0.
- 현재 Windows lock7299/b51a4c32…, Linux lock7134/8136db6b…, en.png10599/5cebaf71…, fixture manifest2914/c1c4d9cf…는 동일. model manifest c1f47095…·wheel manifest c3f263a6…는 저장 기대값만 인용; 이번 payload/74wheel 확인0.

## 최소 결정 하나 / 후속 순서

05 자료로 현재 제품 실행 가능한 qualified/admitted target을 확인하지 못했다. 모든 Linux/Backend 경로가 물리적으로 불가능하다고 단정하지 않으며03 현재 조사와 합쳐야 한다.03이 유효한 current target을 제시하면 이 Win32 fixture를 새 선행조건으로 붙이지 않고, 기존 양OS 계약도 Linux-only로 임의 축소하지 않는다.

**현재 Windows 준비 경로를 계속할 때 최소 결정1개는, 기존 승인 경로에서 정확한 finite owned-child termination/lifetime 정책을 채택할지다.** 원래 반환된 Process/입증된 owned job만 대상으로 deadline·허용 stop 동작·종료 확인·실패시 UNKNOWN을 명시하는 제한된 정책을 추천한다. PM host decision의 대안이며 이번 정책채택/kill권한/실행/묵시적 완화0. 기존 제품300s 계약과 검증용 부모 정책은 구분한다. host death/disconnect 보증은 새로 생기지 않는다.

순서: 정책 disposition → 기존 구현 재사용/필요한 최소 delta만 독립검토·PM exact activation → 선택 runtime/profile의 model/package 접근·identity 및 필요한 실제 엔진/종료 qualification →03 current Backend/image/DB·worker target/release/profile에 맞는 검토 admission/source manifest →04 affected O17·rerun 및 결과 독립검토. 각 단계의 UNKNOWN·소진권한·권한 차단은 보존한다.

독립적인 새05 제품 source 작업은 이 제한된 읽기에서 정당화되지 않았다. 엔진/adapter/registry/verification은 존재한다.2개 hash 차이는 provenance 대조 대상이지 재구현 근거가 아니다. 유한 수명 delta는 정책 결정에 의존한다. 새 반복 harness/F1재검증/가짜 QUALIFIED를 제안하지 않는다.

## 수행 / 다음 PM

저장 MD/JSON/source·일반 파일 hash 및 이 신규 MD만. runtime import/compile·fixture 생성·native·HTTP·DB·model load·시험·제품 변경0/NOT_RUN; shared master/ACL/install/delete/push0, denied report/cache 광범위 탐색·재접근0. guessed source glob2개는 Windows 문법/부재 오류라 알려진 파일명으로 좁혔고 실제 권한 차단/우회는 없었다. 거대 shared-state 출력은 잘려 current qualification 근거로 사용하지 않았다.

근거: 지정04 follow-up2932/2c7d0018…, PM host decision1865/d70c337b…, 04 rerun-blocked, 계약§8/§10.3(478fafdc…), OCR-001-05 report12063/00bd6bad…·42 manifest5065/98ea7e81…,10/09 integration-preparation·10/30 db-independent-next-step, 현재 제품 adapter/engine/registry 및 Backend admission/child 진입부.09/27 qualification plan은 역사 참고이며03 현재 결론을 대체하지 않는다.

PM은03 결과와 합쳐 실제 제품 blockers와 최소 정책 결정을 disposition. nativehost 보증 불가·actual02 NOT_AUTHORIZED·Phase3 BLOCKED·DBclosure UNKNOWN·6외부잔여 유지. 일반 자율승인을 실제 관측으로 바꾸지 않는다. 전달/채택/실행 구분.
