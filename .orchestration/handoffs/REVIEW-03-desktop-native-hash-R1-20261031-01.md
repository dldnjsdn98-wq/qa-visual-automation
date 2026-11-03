# 03 native hash R1 — Reviewer08 한정 source 확인

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
중/requested gpt-6.1-sol/medium; actual unverified. Branch/commit null/null.

**ACCEPTED_R1_NATIVE_HASH_LIFETIME_SOURCE_ONLY / 원 R1 CLOSED / 남은 R1 finding0.**

고정 addon 한 파일의 CNG backing-buffer 수명 수정만 수락한다. 실제 CNG cleanup 성공·native compile/ABI/runtime/기능 또는 전체15 source 완료를 수락한 결과는 아니다. S1 설계 수락과 이번 R1 source 판정은 별개다.

## 고정 입력과 핀

03 인계 C:/Dev/qa-visual-automation/.orchestration/handoffs/BACKEND-OCR-001-03-desktop-native-hash-R1-20261031-01.md를 전체 읽었다.5196 bytes / SHA256 b26037b4d097554f4aa36de26339959bc6e896799a2d05590d66b46efb0282fe가 PM pin과 일치하며 strict UTF-8·조상 non-reparse를 확인했다.

원 reviewer 판정14274/2b46f5b73e3cbba572354e5a99cf10e413c2860aee2abb68b48f608c4b84b858의 R1과 나머지13파일 검토 이력을 재사용했다. 전체14 source·기존 suite를 다시 검토하거나 실행하지 않았다.

| desktop/native/b_startup_peer_win.cc 버전 | bytes | SHA256 |
| --- | ---: | --- |
| 원 CURRENT14 reviewer pin | 49011 | e82c164d9251bd5651c10c87442c3ec2220a0b7e270a061449ef64854d5fe518 |
| 이번 R1 고정 수정본 | 49094 | 25e48eb42db2fb7985168a21e01febe850f13238f845fc0ee889b75493a8d5fc |

실제 수정본 bytes를 hash로 대조하고239–259행의 변경 함수를 확인했다. 원 parse manifest의 SHA256도5d5a30fe4cb911da9841d4bc80501c583bb64f272b597ef54f58066ac8480343으로 유지됨을 메타데이터로 확인했다. 과거 검사 결과를 새 C++ 버전의 compile/기능 PASS로 확장하지 않는다.

## Exact delta와 독립 역변환

변경은 Hash의 vector member 추가, local vector 생성을 hash.object.resize(objectSize)로 변경, BCryptCreateHash 인자를 hash.object.data()로 변경한 세 곳이다. 각 수정 표현이 정확히 한 번 존재하는지 확인했다.

현재 파일을 strict UTF-8로 읽어 세 변경을 **메모리 안에서만** 역변환했다. 복원 결과가49011 bytes / e82c164d9251bd5651c10c87442c3ec2220a0b7e270a061449ef64854d5fe518로 원 전체 파일 pin을 정확히 재현했다. 따라서 이 addon에는 제시한 R1 외의 변경이 없음을 고정 원본과 대조할 수 있다. 제품 파일 쓰기·임시 복원 파일 생성·source 실행은0이다.

## 정상 반환과 예외 수명 판단

- 현재241행의 vector는 Hash 객체의 member다.247행에서 resize한 그 member의 data를248행에서 CNG hash backing buffer로 사용한다. 뒤에 따로 선언한 backing-buffer local은 없다.
- 정상 return에서 반환 문자열을 구성한 뒤 Hash destructor 본문이 실행된다.242행은 non-null hash에 BCryptDestroyHash, 그 뒤 algorithm에 BCryptCloseAlgorithmProvider를 호출한다. Member 파괴는 destructor 본문 뒤이므로 vector storage는 두 호출이 끝날 때까지 살아 있다.
- Provider/property 초기화 또는 resize가 실패하면, 이미 완성된 Hash 객체가 unwind한다. Null hash는 guard되고 초기화된 provider는 member가 살아 있는 destructor 본문에서 정리된다. Hash 객체가 생성되기 전에는 CNG resource 생성이 시작되지 않는다.
- Hash 생성·liveness/read/update/finish 또는 반환 문자열 구성이 예외로 중단돼도 같은 Hash 객체가 unwind한다. Non-null hash 파괴→provider close→vector member 해제 순서가 유지된다.

이 C++ 객체 수명과 호출 순서가 원 R1을 해소한다. CNG 함수의 반환 성공이나 실제 heap 동작을 관측한 것은 아니다. 이번 범위에서 추가 필수 finding은 없다.

## 나머지 source와 실행 한계

PM은 R1 수정 당시 나머지13 source의 hash/length가 원 pin과 일치함을 확인해 전달했다. Reviewer는 그13파일의 기존 검토를 재사용하며 현재 상태를 다시 읽거나 hash하지 않았다. 이후 PM이 fresh/locked-current source delta만 활성화했으므로, 해당 후속 변경은 별도 입력/변경분 리뷰가 필요하다. 이번 고정 addon25e48…는 그 작업과 분리한다.

03 pytest는 기존6 crypto dependency 부재 기록에 따라 NOT_RUN/소비0을 유지한다. Native compile/load/runtime/CNG 실제 실행·기존 suite·새 mirror 시험·dependency 설치·provision·DB/HTTP·ACL/삭제·push/deploy는 모두 NOT_RUN/0이다. 원14 검토의 TUF API 적합성/runtime import closure/toolchain/서명/namespace 등 미검증 자격도 이 국소 수락으로 해소하지 않는다.

## 수행과 후속

변경은 이 own NEW handoff 한 파일뿐이다. 지정03 인계 전체 읽기, addon hash/한정 source 대조와 메모리 역변환, 원 manifest hash 확인 및 이 문서 작성·strict UTF-8 전체 재독/non-reparse/hash 확인만 수행했다. 제품/shared/03source 수정·runtime/import/tests/nativebuild/install/DB/ACL/delete0이다.

PM은 R1 source 수정본을 한정 채택할 수 있다. 추가 무변경 재감사·suite 반복을 요구하지 않는다. Fresh/S1 후속 source·관련 시험과 전체 native/제품 자격은 별도로 남는다. 원 R1의 역사적 CHANGES_REQUESTED pin은 보존하고 Phase3 BLOCKED/E7 UNKNOWN/D1 terminal/actual02 NOT_AUTHORIZED/역사 UNKNOWN·소진 권한을 유지한다. 전달/PM 채택/후속 착수/완료는 구분한다.
