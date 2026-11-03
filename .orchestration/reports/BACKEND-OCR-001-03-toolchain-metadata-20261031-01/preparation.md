# BACKEND-OCR-001 /03 — fixed toolchain metadata collector preparation

**PREPARATION_ONLY / NOT_RUN.** Own report 소스·plan만 작성했다. 실제 host 경로 존재/속성/파일·registry·vswhere를 읽거나 실행하지 않았다. Product/shared/trust-policy 변경0, GET/Python/pytest/install/native/build0. Requested sol/high, actual unverified. 실제 toolchain 존재·버전은 UNKNOWN이다.

새 고정 source19696/SHA **c0c42921ecfdcbb8d68943abdf7046f251561354cf3333f7c4020dceec644b34**: collect-fixed-toolchain-metadata.ps1. Collector와 capture를 한 파일로 묶었으며 범용 framework/class/module/helper 파일을 만들지 않았다. 기존 reviewed finite capture의 Process identity/60s/10s/one-stop+5s/UNKNOWN 정책을 재사용하되, raw file CopyToAsync 경로는 이번 요구 때문에 **명시적 bounded ReadAsync memory pump**로 교체했다. 이 변경 경계는08 검토 대상이다.

- 고정 child는 C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe 한 개, argv `-latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -format json -utf8`, maximum Starts1. 실제 존재/initial hash는 아직 UNKNOWN. 정확 경로의 부재는 미설치 판정이 아니며 UNKNOWN/STOP, 다른 root 탐색·대체 실행·설치가 없다.
- 단일 JSON array/object만 허용(depth8/중복 top-level key 거부). 제품 enum/ASCII 숫자 version/bool fields를 확인하고 absolute canonical drive root/nonreparse/금지 path alias·정확 상대경계를 확인한다. 반환 root에서 MSVC default TXT1개(4KiB), 그 숫자 version 하위 cl.exe/link.exe2개의 metadata/hash만 읽는다(각64MiB, 실행0). vswhere image16MiB. 모든 file hash는 held read-only/share-read handle과 두 번의 digest/length/creation/write/attributes/FileVersion 대조, target/조상 nonreparse 검사로 변경을 감지한다. **물리 FileID/ancestor lease/서명 검증은 아니다.** Explicit hash read 상한은 metadata 포함 합301998080 bytes이며 OS FileVersion resource IO를 별도 계측한 값은 아니다.
- SDK는 Registry32 HKLM/SOFTWARE/Microsoft/Microsoft SDKs/Windows/v10.0 한 key의 ProductVersion/InstallationFolder 두 이름과 kinds만 읽고 재대조한다. 다른 view/key·directory 탐색0, SDK bin/include/lib 관측0. REG_SZ/ASCII version 및 private absolute nonreparse root 검사에서 결손/거부/불일치면 UNKNOWN이다.
- stdout/stderr는 각각65536 **실제 read 상한**. outstanding read1개/stream, request<=remaining(최대8192), 완료된 task에서만 GetResult, child wait은 최대25ms slice로 pump와 병행한다. 정확65536에 닿아도 EOF 추가1byte를 읽지 않고 보수적으로 UNKNOWN으로 멈춘다. 공통10s drain을 stream별로 초기화하지 않는다. Same retained Process+SafeHandle/PID/startUTC가 확실할 때만 미종료 child에 종료요청 최대1회/추가5s 확인, 재조회 PID/이름/트리 kill0. 불확실한 pending pipe/tasks는 root 유지하며 sync Dispose로 종료를 꾸미지 않는다. 전체 OS hard shutdown 보증은 아니다.
- raw bodies/전체 JSON/절대 설치root/환경·계정·license·key·인증서·connection·원문 예외를 disk/console에 쓰지 않는다. 메모리에서 whitelist 정제 후 `${VS_ROOT}`,`${SDK_ROOT}`,정확 상대명·numeric metadata·length/hash만 기록한다. 각 rawstream은 EOF/limit/fault와 completed-chunk-prefix length/SHA256만 보존한다. 미완료 hash는 full body hash가 아니다. 원문이 없어 독립 재파싱/실제 absolute location 복원은 할 수 없다는 증거 한계를 유지한다. 오류는 고정 code/stage만 기록한다.

Plan7804/SHA **5dcb4babfa326c69ca681f1f36c7e975e582495adabd18422b29d003a760409c**, collector-plan.json에 정확 argv/입력6pins/한정 field·byte·timer·출력·결손/권한 경계를 고정했다. 새 CreateNew output은 own execution-1/{intent,process,terminal}.json 및 toolchain-metadata-candidate.json, 각 정제 JSON32KiB 상한이다. Raw stdout.bin/stderr.bin은 만들지 않는다. Host단계 결손은 stage별 UNKNOWN terminal과 no-overlap/noRetry, metadata candidate는 만들지 않는다. Own preflight 실패로 run 기록도 생성할 수 없으면 safe CLI nonzero만 남고 grant는 reset되지 않는다.

08 검토 후 PM이 판단할 exact caller(cwd C:/Dev/qa-visual-automation), **현재 실행 금지**:

```
C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe -NoLogo -NoProfile -NonInteractive -File C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-toolchain-metadata-20261031-01/collect-fixed-toolchain-metadata.ps1 -PlanSha256 5dcb4babfa326c69ca681f1f36c7e975e582495adabd18422b29d003a760409c
```

Source-only text parse0errors와 own6pins/실행 output 부재만 확인했다(tool2a38a9). 기존 readonly agent도 새 privacy/bounded-memory 경계를 소스로만 확인해 actionable finding 없음을 회신했다(08 verdict/실행 검증 아님). 실제 registry/JSON/API/timeout 동작은 NOT_RUN이다. Read-only metadata 권한과 설치/보안/빌드 권한을 분리하며 실제 거부는 우회하지 않는다. Product compiler/SDK null·native review/ABI/SDK files/signature/supply/compatibility UNKNOWN·UNCONFIGURED/operational HOLD 및 과거 grants는 그대로다. Metadata를 얻어도 compiler/SDK candidate에 자동 입력하지 않는다. PM이08 준비 검토를 연결한 뒤 별도 exact activation으로만 진행한다.
