# ARCH-OCR-001/02 — fresh provision seed 계약

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
기존 ARCH-OCR-001 /02→PM01a06f36-8c18-7e01-8783-34f726415b9b→08 국소 검토→03 보류 body 합류.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.
**계약 제안 제출 / 제품·생성·실행 활성화0.** E7/D1 재개0, 진행03/04 중단0.

입력03 .orchestration/handoffs/BACKEND-OCR-001-03-provision-seed-minimal-delta-20261031-01.md 전체 읽기:3691bytes/SHA256 096778880bd5d04435150b9283730eb50a55e831d3796a1a2a134b1a02170471, PM pin 일치.
현재03 installed_verifier/native validate_provision_evidence/build 위치정책/windows_owner의 관련 부분만 읽었다. 진행 source의 완료·수락을 주장하지 않는다.

## 1. 결정과 producer

fresh 경로는 **sealed PROVISION native evidence→동일 embedded TUF anchor로 seed+component 검증→ABSENT_ONLY 생성**이다. verify_installed_current/revalidate_locked_current/_facts의 root_id/registration/current/high-water 경로를 fresh 진입에 재사용하지 않는다.

producer는 **향후 동일하게 선택될 release/installation custodian**이다. 현재 실제 custodian/production anchor가 있다고 단정하지 않는다. 해당 custodian이 동일 TUF targets에 seed/component target을 발행하고, 설치 전달물이 metadata/target 원 bytes를 보호된 installation에 보관하는 계약이다. 새 trust root/key/다운로더/updater/설치 정책을 만들지 않는다. UNCONFIGURED policy는 계속 거절한다.

seed target 이름과 bundle 상대 위치는 기존03 build manifest/resource에 고정한다. CLI/env/renderer/seed body가 선택하지 않는다. seed digest를 B 안에 자기참조로 내장하지 않으며 실제 digest/length는 인증된 TUF target에서 얻는다.

## 2. seed target의 정확 closed schema

body의 exact17keys와 값 형식:

    {
      "schema_version": 1, "profile": "closed-startup/1",
      "product": "<policy product>", "channel": "<policy channel>",
      "version": "<component version>", "component_id": "<component id>",
      "platform": {"os":"windows","version":"11","architecture":"x64","filesystem":"NTFS"},
      "component_target": "<canonical relative TUF target>",
      "component_digest": "<64lowerhex sha256>",
      "release_digest": "<64lowerhex sha256>",
      "active_slot_digest": "<64lowerhex sha256>",
      "release_sequence": 1, "minimum_bootstrap": 1,
      "root_location_policy_sha256": "<64lowerhex sha256>",
      "operator_identity_mode": "CURRENT_OPERATOR",
      "initial_epoch": 0, "initial_root_state": "ABSENT_ONLY"
    }

sequence/bootstrap의1은 예시다. platform의4keys는 기존 closed-startup 후보/embedded diagnostic_target과 정확히 일치해야 하며 이번에 제품 플랫폼 선택을 성립시키지 않는다.

seed TargetFile.custom의 exact keys는 {profile,purpose}, 값은 closed-startup/1 및 FRESH_PROVISION_SEED다. component custom/catalog는 기존 closed schema를 유지한다. seed에 root_id/실FSidentity/credential/임의 rootpath/trusted bool을 넣지 않는다.

- seed 원 bytes는1..65536/strict UTF8/BOM0/depth4. metadata각1MiB/depth32, root rotation최대128, artifact최대4096은 기존 상한 유지. TUF parser 전 decoded duplicate key/잘못된 UTF8·Unicode/비유한수/trailing을 거절한다. 우리 seed/custom/생성 record의 unknown/missing keys는 거절하며 TUF 자체 schema는 표준 구현을 사용한다.
- schema_version=exact int1, initial_epoch=exact int0. sequence/minimum_bootstrap/metadata versions는exact int1..2^63-1. bool/float/지수/숫자문자열/음수는 정수 대체가 아니다. seed 정수는 canonical decimal lexical form으로 -0도 거절한다. target length는exact int1..해당 기존 상한이며 seed/catalog는각 상한 이내. Python exact int로 처리한다.
- digest는64lowerhex SHA256. product/channel은 기존ASCII [A-Za-z0-9_.-]{1,80} 및policy와exact 일치. version/component_id는비어있지 않은UTF8각128bytes이하/NUL·control0, 정규화 없이 metadata/catalog와exact 일치.
- component_target/고정seed selector/bundle 내부명은ASCII1..240의canonical POSIX relative path. absolute/drive/UNC/backslash/ADS/%escape/query/fragment, 빈·dot·dotdot segment,중복slash,말단dot/space,Windows예약명을 거절한다. 기존_relative 규칙을 줄이지 않고 수정/URLdecode/case변환해 수용하지 않는다. Windows casefold alias도 중복 수용0. seed/component는 서로 다른top-level target이며 delegation/탐색0.
- root_location_policy_sha256은embedded root_location_policy mapping의RFC8785 canonical UTF8 bytes 해시다. producer/build/verifier가 같은 encoding을 사용하고 caller가 재구성한 policy를 쓰지 않는다. TUF 서명 canonicalization은 표준TUF 구현에 맡기며 이 해시와 혼동하지 않는다.

## 3. chain·cross binding·fresh root rollback 한계

verify_installed_for_provision(native_evidence)는 실제 표준TUF/crypto로 embedded anchor부터 연속root 업데이트와timestamp→snapshot→targets의서명/threshold/version/hash/length를 검사한다. seed/component는 **동일 trusted targets snapshot**에서 찾아 각각 원bytes의length/hash를 검증한다. 서로 다른bundle/targets를 섞지 않는다.

검증 시작·artifact 검증 완료·최초 생성 직전·provision 성공 확정 전에 production UTC/freshness를 확인한다. 모든root/timestamp/snapshot/targets가current/unexpired,root 변경은old/new threshold 규칙과128회/u63상한을 지킨다. clock후퇴/expiry/시간불확실은거절한다. current launch 정책을 여기서 완화하지 않는다.

cross binding은 다음과 같다.
1. seed profile/product/channel↔component custom/catalog↔embedded policy가exact 일치.
2. seed version/component_id/sequence/release·slot·component digest/target이component metadata/catalog 및signed artifact table과일치.
3. seed platform↔embedded diagnostic_target, component os/architecture가일치. native 실제platform/filesystem도그policy를충족해야하며signed문자열만으로host적격을주장하지않음.
4. minimum_bootstrap은component custom과일치하고sealed bootstrap version이상요구를충족. 기존publisher/runtime/host/component closure 검사를생략하지않음.
5. location digest/CURRENT_OPERATOR/ABSENT_ONLY/epoch0가고정값과일치. seed가별도operator/destination을선택하지않음.

fresh root에는 이전high-water가없다. 보장범위는embedded anchor/version,표준chain,현expiry,기존sealed build constraints까지이며 **전역최신release 또는이전다른root의최고값을증명하지않는다**. 독립floor를새로발명하지않는다. 초기high-water는이번검증chain의versions/hash/sequence/accepted digests·검증시각에서만도출한다. unsigned file을초기authority로읽지않는다. 기존/partial root를버려epoch0로되돌리지않는다. 외부에서과거root를지운사실/미기록재provision을absence만으로판별할수도없다. 추가rollback보장이필요한경우본계약으로충족했다고쓰지않고HOLD한다.

## 4. 두 entry와 생성 경계 — 원등록 읽기0

기존03 소유파일 내 책임:
- desktop/bootstrap/build_bootstrap.py/b_host_win.cc: sealed selector/bundle/policy binding과PROVISION role의native evidence/validate_provision_evidence 생산.
- backend/desktop/installed_verifier.py:전용 ProvisionFacts/VerifiedProvisionSeed 및verify_installed_for_provision. 기존Facts/VerifiedInstallation에가짜UUID를넣지않음.
- backend/desktop/provision_control.py/windows_owner.py:검증seed와native parent/creation lease만소비. 명시--provision 경로이며 기존B/A entry 권한확대0.

validate_provision_evidence는sealed policy bytes,installation identity,고정seed selector/bundle위치,bootstrap version/path,CURRENT_OPERATOR의실token SID,같은token으로해결한Known Folder+고정suffix destination,retainedparent/ancestor identity·보호lease를native-owned evidence/operation에결합한다. CLI/SID문자열/trusted bool에서authority를만들지않는다.

root_id/root-registration/installed-current/active-current/high-water/epoch 읽기는 **0**이다. 기존dict에없는seed/location/operator사실은동일native body가생산하고Python이unsignedpacket으로보충하지않는다. 검증은보호된installation bundle/artifact만읽으며destination에는제한된native absence/identity확인만수행한다.

VerifiedProvisionSeed는원metadata/target bytes·versions/hash,artifact lease,policy/location/operator/parent/operation binding,검증시각/expiry를보유한1회용결과다. caller가dict/tuple을만들어권한을얻지못한다. 생성직전동일operator/parent/시간·구성을재확인해소비하고fixture callback/임의clock·trust override는production에서받지않는다.

## 5. ABSENT_ONLY·부분생성 보존

**정확 생성실행 권한은별도**다. seed서명/--provision/이번schema채택만으로생성권한을만들지않는다. 현재policy/anchor/custodian 미확정은유지하며source작성과실생성·ACL설정을구분한다.

1. Known Folder는 현재 operator token에서 해결하고 embedded suffix만 사용한다. 기존 ancestor의 local NTFS/volume/file identity·reparse/overlap/권한을 handle로 고정한다. suffix 안에 필요한 parent가 없으면, exact 생성 권한에 포함된 고정 suffix 구성요소만 차례로 exclusive create하여 각 handle/identity를 유지할 수 있다. 승인 밖 parent/임의 mkdir/대체 path는0이며, 안전한 ancestor 고정이 불가능하면 생성0이다. 이 과정의 부분 생성도 실패 시 보존한다.
2. 최종 root의 absence precheck는 생성 권한이 아니다. retained parent 아래 **exclusive create가 새 directory handle/identity를 반환하는 원자적 native 경계**로만 root를 만들고 그 handle로 하위를 생성한다. 최종 root가 이미 존재하거나 race로 타인이 생성/identity를 변경하면 overwrite0이며 ABSENT_ONLY 위반으로 거절한다. check→비구속 path open은 부적합하다. 실제 Windows 구현/qualification은 기존 native gate다.
3. exclusive create 성공 후 local UUID를 생성한다. control/trust/coordinator.lock을 만들고 provision이 그 lock의 exclusive handle과 생성 lease를 최종 flush/readback까지 유지한다. epoch.journal은 같은 UUID의4096bytes×2/sequence0/epoch0/CLOSED/children빈값으로 생성한다. 이 경로에서 B/A 실행·PG/spool/originals/models/별도root 생성은0이다.
4. metadata원bytes와verified값에서installed-current/active-current/high-water를생산한다. registration은기존 {v:1,root_id,identities:{root,control,trust,installation}} 및실native FileIdentity로만생산한다. seed에실FSidentity가있었다고쓰지않는다.
5. 각file은exclusive create/flush/readback,hash·record대응/필요durability를확인한다. registration은마지막공개record로flush/readback한다. 존재하나로다중file원자성을주장하지않고normalcurrent가전체record/epoch를다시검증한다.
6. 중간expiry/clock/operator/lease/IO/durability실패는 PROVISION_INCOMPLETE/UNKNOWN. 생성분은보존하고성공보고/정상launch/자동재시도·repair·rollback·삭제·재생성0. 생성전실패는mutation0. 기존/partial destination은읽어서복구하지않고보존거절한다.

## 6. 합류·실시 범위

새source path/owner/trust/설치·제품정책을추가하지않는다. 기존03 native/build/verifier/provisioner/windows_owner 안에서닫는다. producer표현은“기존실재custodian”이아닌“향후동일선택custodian”으로정정한다.03 current구현/04구현은계속하며중단요청0이다.

이번own NEW MD만작성한다. source수정·시험·runtime/host/DB·설치·ACL·삭제0,모두NOT_RUN. source읽기중provision_control.py absent는보류body상태이며권한거부/실행실패가아니다. 진행source의완료pin/재감사로기록하지않는다.

Next PM→08 국소schema/비순환·생성경계확인→03해당body합류. 현재계약은제안이며자체수락·실provision성공을주장하지않는다. actual02 NOT_AUTHORIZED/역사UNKNOWN·소진은불변이다.

