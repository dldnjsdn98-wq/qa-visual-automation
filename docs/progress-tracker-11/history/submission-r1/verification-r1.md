# 역할11 독립 지적 수정 r1 검증

2026-10-30 08:45 KST. requested gpt-6.1-sol/high, actual unverified. **OWNER_READY_FOR_REREVIEW**, 자기 독립 수락·finding CLOSED 아님.

독립08 REVIEW-PROGRESS-11-20261030-01 CHANGES_REQUESTED의 두 P2와 PM 후속 활성화를 적용했다. 보고서 SHA256 68ec82bf768184ecce56b9edeb282384985636155dc5a76cfb64461840b1891f, handoff 00d5797cf5e9aad36e4d5639cf94cd0b14d158697e09b8975ab3f450eb1f330f를 읽었다. 기존12개·manifest를 변경 전에 history/submission-01/에 정확한 바이트로 보존했다. 기존14PASS/14PASS·캡처는 과거 수정본 결과다.

## 변경

- PROGRESS-JSON-01: status의 typeof string을 먼저 확인하고 own enum을 검사한다. 배열 등의 property-key 변환을 막아 필터/MD의 엄격한 비교와 일치시킨다.
- PROGRESS-STORAGE-01: 이 버전의 같은 origin 참여 writer 모두 같은 Web Locks 이름의 exclusive 콜백 안에서 current bytes 대조·후보 직렬화/크기 검사·유일한 setItem·lastStored/dirty 갱신을 수행한다. 사전 schema/merge 검사는 먼저 끝나며 잠금 대기 중 이 탭의 추가 변이는 writePending으로 막는다. 잠금을 얻어도 원본이 다르면 쓰지 않고 메모리를 보존한다.
- Web Locks 미지원이면 기존 localStorage는 읽되 쓰지 않는다. API 거부/실패·quota·손상은 memory-only + JSON 백업으로 전환한다. 외부 storage 변경/clear가 저장 보장을 무효화하면 storageWritable=false 및 dirty=true, 미저장 표시·백업 안내·beforeunload 요청을 켠다.
- UI/MD는 같은 origin의 이 버전 참여 페이지만 직렬화하며 외부 도구·구버전 쓰기는 보장 범위 밖임을 명시한다. 외부 변화를 감지하면 메모리를 보존하고 미저장으로 바꾼다. 다른 저장소 영역과 동일 값 이벤트도 구분한다.

## 실제 실행: 집중 Node 1회 / 6 PASS / 0 FAIL

고정 HTML 48273 bytes / SHA256 cd756f218793446d6df5ce868c840b0437f26bdfaa062b75891c77c7af94046d.

실행 전 r1-test-dispatch.json에 source/harness pins·목적·명령·환경·소유·종료·필요1/max2를 기록했다. 명령 `node docs/progress-tracker-11/verify-r1.cjs`, cwd C:/Dev/qa-visual-automation, 기존 Node v24.19.0, built-ins만. 도구 소유 Node 한 프로세스, 하위 프로세스/서버 없음. harness SHA256 eda32630be7373775055886bd258170c01bd79cb20ad145c9af2b754f57e5940.

2026-10-30 08:44:26.694 KST 결과 terminal exit0. verification-r1-results.json에 6 PASS/0 FAIL. 첫 회로 충분해 추가 실행 없음. 기존14개 suite 재실행 없음.

1. done/progress 단일배열·빈배열·객체·숫자키객체/null/number/bool status를 거부하고 메모리/기존 저장 바이트 불변. 유효 done 문자열은 필터와 MD 완료 구역에 남는다.
2. 두 script context가 같은 prior를 load한 뒤 A/B 후보 저장을 요청하는 통제 일정. lock 대역에서 두 요청이 대기하고 grant 전 저장 연산0, A read→write→B read, active 최대1·동일 이름을 확인했다. B는 A 저장을 덮어쓰지 않고 자기 메모리·dirty·백업·unload를 유지한다.
3. 성공 저장 뒤 외부 바이트 변경과 이벤트 전달: 기존 메모리/foreign 바이트 보존, dirty/미저장/백업/unload 요청. 이후 쓰기 및 clear 이벤트도 안전한 메모리 상태.
4. 잠금 미지원·거부 시 기존 데이터 읽기/원본 보존/메모리 기록/미저장 안내/writePending 해제.
5. 변경된 async form 저장·수정과 quota/손상 원본 보존.
6. UI/MD 한정 보장 문구·유일한 잠금 내 영속 write·삭제/HTML 삽입 API 부재.

HTML의 실제 script를 실행하되 DOM/storage/Web Locks는 **대역**이다. 배타적 API 계약을 가정한 통제 일정이며 실제 브라우저 native scheduler·두 탭 손실 재현/방지 실험이 아니다. old race를 실제 관측했다고 주장하지 않는다.

## NOT_RUN / 후속

r1 실제 브라우저 Web Locks·저장·두 탭·unsupported origin·quota/clipboard, preview/HTTP 재시작, file: 반복·대체 브라우저 모두 NOT_RUN. PM 지시에 따라 실행하지 않았다. 이전 캡처는 이전 수정본 근거이며 file: 정책 차단도 보존한다. 추가 browser 검증은 exact 수정본/진입/소유·종료 조건과 필요한 gap을 PM에 보고한 뒤 판단한다.

제품 runtime/API/DB/native OCR/host/probe/소진 시험/제품 suite/설치/ACL/보안/삭제/push/배포0. 과거08:24 스냅샷은 그대로이며 이후02 재작업과 구분한다. 최소 독립 재검토와 PM 채택을 기다린다. 새 현재 제출은 submission-pins-r1.json이고 최초 submission-pins.json은 보존된 역사다.
