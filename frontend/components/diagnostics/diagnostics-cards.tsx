"use client";
/** 환경 진단 상세 카드 모음. 새 도구는 카드 하나를 추가하고 `system-diagnostics.tsx`의 그리드에 배치합니다. */
import { useEffect, useRef, useState, type ReactNode } from "react";
import { Database, FolderOpen, MonitorPlay, ScanText, Smartphone } from "lucide-react";
import type { DesktopOpenPathTarget, QaDesktopBridge } from "../../lib/api";
import type { MigrateOcrCacheResult, ScrcpyServerAvailability, SystemDiagnostics } from "../../lib/types";
import { ErrorBox } from "../common";
import { AdvancedOptions } from "../live/advanced-options";
import { asBool, asText, iosBadge, iosTunnelPending, ocrLabel, ocrTone, sourceLabels, useCopyCommand, type IosDiagnosticsView, type Tone } from "./diagnostics-helpers";

function Badge({ tone, children }: { tone: Tone; children: ReactNode }) {
  return <span className={`status-badge diag-badge-${tone}`}>{children}</span>;
}

function PathValue({ value }: { value: string | null | undefined }) {
  return value ? <code>{value}</code> : <span className="muted">없음</span>;
}

function Row({ label, children }: { label: string; children: ReactNode }) {
  return <><dt>{label}</dt><dd>{children}</dd></>;
}

function Unknown() { return <span className="muted">확인 불가</span>; }

/** Shared card shell: icon + title on the left, one status badge on the right. */
function DiagnosticsCard({ id, title, icon, badge, className, children }: { id: string; title: string; icon: ReactNode; badge: ReactNode; className?: string; children: ReactNode }) {
  return <article className={className ? `diag-card ${className}` : "diag-card"} aria-labelledby={id}>
    <h2 id={id}><span className="diag-card-title">{icon}<span>{title}</span></span> {badge}</h2>
    {children}
  </article>;
}

export function DatabaseDiagnosticsCard({ database }: { database: SystemDiagnostics["database"] }) {
  const ok = database.status === "ok";
  return <DiagnosticsCard id="diag-db-title" title="Database" icon={<Database size={18} aria-hidden="true" />} badge={<Badge tone={ok ? "ok" : "warn"}>{ok ? "OK" : "꺼짐"}</Badge>}>
    {!ok && <p className="diag-hint">DB 없이도 라이브 QA·시나리오·녹화를 바로 쓸 수 있어요. 스크린샷 검수를 할 때만 PostgreSQL을 켜 주세요.</p>}
    <dl>
      <Row label="모드">{database.mode === "embedded_pg" ? "내장 PostgreSQL" : "외부 PostgreSQL"}</Row>
      <Row label="주소"><code>{database.host}:{database.port}</code></Row>
    </dl>
    {database.error && <AdvancedOptions title="오류 내용" summary={[]}><p className="diag-error-text">{database.error}</p></AdvancedOptions>}
    <dl className="diag-dev-detail">
      <Row label="pg_bin 사용 가능">{database.pg_bin_available ? "예" : "아니오"}</Row>
      <Row label="pg_bin_dir"><PathValue value={database.pg_bin_dir} /></Row>
    </dl>
  </DiagnosticsCard>;
}

export function OcrDiagnosticsCard({ ocr, migrating, migration, migrationError, onMigrate }: { ocr: SystemDiagnostics["ocr"]; migrating: boolean; migration?: MigrateOcrCacheResult; migrationError?: unknown; onMigrate: () => void }) {
  return <DiagnosticsCard id="diag-ocr-title" title="OCR Engine" icon={<ScanText size={18} aria-hidden="true" />} badge={<Badge tone={ocrTone(ocr.status)}>{ocrLabel(ocr.status)}</Badge>}>
    <AdvancedOptions title="경로" summary={[]}><dl>
      <Row label="Python"><PathValue value={ocr.python_path} /> <small>{sourceLabels[ocr.python_source] ?? ocr.python_source}</small></Row>
      <Row label="모델 경로"><PathValue value={ocr.model_root} /> <small>{sourceLabels[ocr.model_source] ?? ocr.model_source}</small></Row>
    </dl></AdvancedOptions>
    {ocr.can_migrate_legacy_cache && <button type="button" className="primary" onClick={onMigrate} disabled={migrating}>{migrating ? "복사 중…" : "영구 앱 데이터로 OCR 모델 복사"}</button>}
    <ErrorBox error={migrationError} />
    {migration && <div className="diag-migration" role="status" aria-live="polite">
      <strong>파일 {migration.copied_files}개 복사 완료</strong>
      <div>대상: <code>{migration.destination}</code></div>
      {migration.python_venv_note && <small>{migration.python_venv_note}</small>}
    </div>}
  </DiagnosticsCard>;
}

export function AdbDiagnosticsCard({ adb }: { adb: SystemDiagnostics["adb"] }) {
  const ok = adb.status === "ok";
  return <DiagnosticsCard id="diag-adb-title" title="Android (ADB)" icon={<Smartphone size={18} aria-hidden="true" />} badge={<Badge tone={ok ? "ok" : "error"}>{ok ? "OK" : "미설치"}</Badge>}>
    <dl>
      <Row label="adb 경로"><PathValue value={adb.adb_path} /></Row>
      <Row label="연결된 기기 수">{adb.device_count}</Row>
    </dl>
    {!ok && <p className="muted">Android SDK Platform-Tools를 설치하고 adb를 PATH에 추가하거나 QA_ADB_PATH 환경 변수를 지정한 뒤 새로고침하세요.</p>}
  </DiagnosticsCard>;
}

export function ScrcpyDiagnosticsCard({ scrcpy, adbAvailable }: { scrcpy: ScrcpyServerAvailability; adbAvailable: boolean }) {
  const { copied, copyError, copy } = useCopyCommand();
  const available = asBool(scrcpy.available) === true;
  const version = asText(scrcpy.version);
  const setupCommand = asText(scrcpy.setup_command);
  const versionLabel = version ? (version.startsWith("v") ? version : `v${version}`) : null;
  const streamMode = !available
    ? "Stage 1 JPEG 스냅샷 폴백 (1~2fps)"
    : adbAvailable
      ? "WebCodecs H.264 실시간 스트림 (최대 24fps)"
      : "ADB 미설치로 비활성 (ADB 설치 필요)";

  return <DiagnosticsCard id="diag-scrcpy-title" className="diag-scrcpy-card" title="scrcpy-server (실시간 스트림)" icon={<MonitorPlay size={18} aria-hidden="true" />} badge={<Badge tone={available ? "ok" : "warn"}>{available ? "OK" : "미설치 (선택)"}</Badge>}>
    <dl>
      <Row label="scrcpy-server 경로"><PathValue value={asText(scrcpy.path)} /></Row>
      <Row label="대상 버전">{versionLabel ? <code>{versionLabel}</code> : <Unknown />}</Row>
      <Row label="스트림 모드">{streamMode}</Row>
    </dl>
    {!available && <div className="diag-cmd-box">
      <p>선택 구성 요소입니다. 미설치 상태에서도 라이브 월은 JPEG 스냅샷 폴백으로 동작하며, 아래 명령으로 <code>scrcpy-server</code>를 받으면 H.264 실시간 스트림이 활성화됩니다.</p>
      {setupCommand && <>
        <code className="diag-cmd">{setupCommand}</code>
        <div className="diag-cmd-actions">
          <button type="button" onClick={() => void copy(setupCommand)}>{copied ? "복사됨" : "설치 명령 복사"}</button>
          {copyError && <small role="alert" className="ios-setup-error">{copyError}</small>}
        </div>
      </>}
      <small>또는 <code>QA_SCRCPY_SERVER_PATH</code> 환경 변수에 JAR 경로를 지정한 뒤 [새로고침]을 누르세요.</small>
    </div>}
  </DiagnosticsCard>;
}

/** Elevated PowerShell command for the iOS 17+ tunnel with 1-click copy. */
function IosAdminCommand({ command }: { command: string }) {
  const { copied, copyError, copy } = useCopyCommand();

  return <div className="ios-admin-cmd-box diag-ios-admin">
    <p>iOS 17 이상 기기는 관리자 권한 보안 터널이 필요합니다. 관리자 권한 Windows PowerShell에서 아래 명령을 실행해 주세요.</p>
    <code className="ios-admin-cmd">{command}</code>
    <div className="ios-admin-cmd-actions">
      <button type="button" onClick={() => void copy(command)}>{copied ? "복사됨" : "관리자 PowerShell 명령 복사"}</button>
      {copyError && <small role="alert" className="ios-setup-error">{copyError}</small>}
    </div>
    <p className="ios-poll-badge">3초 간격 자동 감지 중…</p>
    <small>명령을 실행하면 3초 안에 터널 상태가 자동으로 갱신됩니다. 바로 확인하려면 [새로고침]을 누르세요.</small>
  </div>;
}

export function IosDiagnosticsCard({ ios }: { ios: IosDiagnosticsView }) {
  const badge = iosBadge(ios);
  return <DiagnosticsCard id="diag-ios-title" className="diag-ios-card" title="iOS (go-ios · WDA)" icon={<Smartphone size={18} aria-hidden="true" />} badge={<Badge tone={badge.tone}>{badge.label}</Badge>}>
    <AdvancedOptions title="세부 상태" summary={[]}><dl>
      <Row label="go-ios 경로"><PathValue value={ios.goIosPath} /></Row>
      <Row label="Wintun">
        {ios.wintunAvailable === null ? <Unknown /> : ios.wintunAvailable ? "사용 가능" : "없음"}
        {ios.wintunPath && <> <code>{ios.wintunPath}</code></>}
      </Row>
      <Row label="iOS 17+ 터널 상태">{ios.tunnelRunning === null ? <Unknown /> : ios.tunnelRunning ? "실행 중" : "미실행"}</Row>
      <Row label="연결된 iOS 기기 수">{ios.deviceCount === null ? <Unknown /> : ios.deviceCount}</Row>
    </dl>
    {ios.error && <p className="diag-error-text">{ios.error}</p>}</AdvancedOptions>
    {!ios.goIosAvailable && <p className="muted">go-ios가 없습니다. <code>scripts/prepare-go-ios.ps1</code>을 실행해 go-ios를 준비하거나 QA_GO_IOS_PATH 환경 변수에 ios.exe 경로를 지정한 뒤 새로고침하세요.</p>}
    {iosTunnelPending(ios) && <IosAdminCommand command={ios.adminCommand} />}
  </DiagnosticsCard>;
}

const FOLDER_ACTIONS: ReadonlyArray<{ target: DesktopOpenPathTarget; label: string }> = [
  { target: "data", label: "데이터 폴더 열기" },
  { target: "logs", label: "로그 폴더 열기" },
  { target: "project", label: "프로젝트 폴더 열기" },
];

/** Desktop-only folder shortcuts; rendered only when the bridge exposes `openPath`. */
export function FolderActions({ bridge }: { bridge: QaDesktopBridge }) {
  const [pending, setPending] = useState<DesktopOpenPathTarget | null>(null);
  const [feedback, setFeedback] = useState<{ ok: boolean; text: string } | null>(null);
  const mounted = useRef(true);
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);

  async function open(target: DesktopOpenPathTarget, label: string) {
    const openPath = bridge.openPath;
    if (!openPath) return;
    setPending(target);
    setFeedback(null);
    try {
      const result = await openPath.call(bridge, target);
      if (!mounted.current) return;
      setFeedback(result.ok
        ? { ok: true, text: `${label.replace(/ 열기$/, "")}를 열었습니다: ${result.path}` }
        : { ok: false, text: `폴더를 열지 못했습니다${result.path ? ` (${result.path})` : ""}: ${result.error || "알 수 없는 오류"}` });
    } catch (issue) {
      if (mounted.current) setFeedback({ ok: false, text: `폴더를 열지 못했습니다: ${issue instanceof Error ? issue.message : String(issue)}` });
    } finally {
      if (mounted.current) setPending(null);
    }
  }

  return <div className="diag-folder-actions">
    <div className="diag-folder-buttons" role="group" aria-label="로컬 폴더 열기">
      {FOLDER_ACTIONS.map(action => <button key={action.target} type="button" onClick={() => void open(action.target, action.label)} disabled={pending !== null}>{action.label}</button>)}
    </div>
    {feedback && <p role={feedback.ok ? "status" : "alert"} className={feedback.ok ? "diag-folder-ok" : "diag-error-text"}>{feedback.text}</p>}
  </div>;
}

export function AppPathsCard({ data, bridge }: { data: SystemDiagnostics; bridge?: QaDesktopBridge }) {
  const paths: ReadonlyArray<[string, string | null | undefined]> = [
    ["app_data_dir", data.app_data_dir],
    ["bundle_root", data.bundle_root],
    ["storage_root", data.paths.storage_root],
    ["scenarios_root", data.paths.scenarios_root],
    ["qa_runs_root", data.paths.qa_runs_root],
    ["recordings_root", data.paths.recordings_root],
  ];
  return <DiagnosticsCard id="diag-app-title" title="앱 모드 & 저장소 경로" icon={<FolderOpen size={18} aria-hidden="true" />} badge={<Badge tone="ok">{data.app_mode === "managed" ? "로컬 올인원" : "개발 모드"}</Badge>}>
    {/* Open by default: the diagnostics contract requires these paths to be visible without a click. */}
    <AdvancedOptions title="상세 경로 보기" summary={[`${paths.length}개`]} defaultOpen>
      <dl className="diag-paths">
        {paths.map(([label, value]) => <Row key={label} label={label}><PathValue value={value} /></Row>)}
      </dl>
    </AdvancedOptions>
    {bridge && typeof bridge.openPath === "function" && <FolderActions bridge={bridge} />}
  </DiagnosticsCard>;
}
