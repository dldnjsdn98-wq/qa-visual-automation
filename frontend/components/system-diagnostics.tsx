"use client";
/** 환경 진단 컨테이너: 데이터 로딩·폴링·OCR 이전만 담당합니다. 판정은 diagnostics-helpers, 표시는 diagnostics-cards에 있습니다. */
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { api, getDesktopBridge, type QaDesktopBridge } from "../lib/api";
import type { MigrateOcrCacheResult, SystemDiagnostics } from "../lib/types";
import { ErrorBox, Loading } from "./common";
import { AdbDiagnosticsCard, AppPathsCard, DatabaseDiagnosticsCard, IosDiagnosticsCard, OcrDiagnosticsCard, ScrcpyDiagnosticsCard } from "./diagnostics/diagnostics-cards";
import { DIAGNOSTICS_IOS_POLL_MS, iosBadge, iosTunnelPending, normalizeIosDiagnostics, ocrTone } from "./diagnostics/diagnostics-helpers";
import { DiagnosticsSummaryBar } from "./diagnostics/diagnostics-summary-bar";
import { AdvancedOptions } from "./live/advanced-options";
import { StorageMaintenanceCard } from "./storage-maintenance-card";

export { DIAGNOSTICS_IOS_POLL_MS, normalizeIosDiagnostics, type IosDiagnosticsView } from "./diagnostics/diagnostics-helpers";

export function SystemDiagnosticsView() {
  const [data, setData] = useState<SystemDiagnostics>();
  const [error, setError] = useState<unknown>();
  const [loading, setLoading] = useState(true);
  const [tick, setTick] = useState(0);
  const [migrating, setMigrating] = useState(false);
  const [migration, setMigration] = useState<MigrateOcrCacheResult>();
  const [migrationError, setMigrationError] = useState<unknown>();
  const mounted = useRef(true);
  const refresh = useCallback(() => setTick(value => value + 1), []);
  const [bridge, setBridge] = useState<QaDesktopBridge>();

  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);
  // Read the desktop bridge after mount so server and first client render stay identical.
  useEffect(() => { setBridge(getDesktopBridge()); }, []);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError(undefined);
    api.getSystemDiagnostics(controller.signal)
      .then(result => { if (!controller.signal.aborted) setData(result); })
      .catch(issue => { if (!controller.signal.aborted) setError(issue); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [tick]);

  const ios = data ? normalizeIosDiagnostics(data) : null;
  const tunnelPending = iosTunnelPending(ios);
  // Silent 3s auto-detection while the iOS 17+ admin tunnel is down: no loading flicker, and a
  // failed poll keeps the last good data (manual 새로고침 still surfaces errors). Never overlaps.
  useEffect(() => {
    if (!tunnelPending) return;
    const controller = new AbortController();
    let inFlight = false;
    const timer = window.setInterval(() => {
      if (inFlight) return;
      inFlight = true;
      api.getSystemDiagnostics(controller.signal)
        .then(result => { if (!controller.signal.aborted) setData(result); })
        .catch(() => undefined)
        .finally(() => { inFlight = false; });
    }, DIAGNOSTICS_IOS_POLL_MS);
    return () => { window.clearInterval(timer); controller.abort(); };
  }, [tunnelPending]);

  async function migrate() {
    setMigrating(true);
    setMigrationError(undefined);
    setMigration(undefined);
    try {
      const result = await api.migrateOcrCache();
      if (!mounted.current) return;
      setMigration(result);
      refresh();
    } catch (issue) {
      if (mounted.current) setMigrationError(issue);
    } finally {
      if (mounted.current) setMigrating(false);
    }
  }

  // Only cards that need the user stay on the page; healthy tools and their paths are folded.
  const scrcpy = data?.scrcpy_server && typeof data.scrcpy_server === "object" ? data.scrcpy_server : null;
  const cards: { key: string; label: string; attention: boolean; node: ReactNode }[] = !data ? [] : [
    { key: "adb", label: "Android", attention: data.adb.status !== "ok", node: <AdbDiagnosticsCard key="adb" adb={data.adb} /> },
    ...(scrcpy ? [{ key: "scrcpy", label: "실시간 영상", attention: !scrcpy.available, node: <ScrcpyDiagnosticsCard key="scrcpy" scrcpy={scrcpy} adbAvailable={data.adb.status === "ok"} /> }] : []),
    ...(ios ? [{ key: "ios", label: "iOS", attention: iosBadge(ios).tone !== "ok", node: <IosDiagnosticsCard key="ios" ios={ios} /> }] : []),
    // Stays in place after a copy so its result message is not folded away.
    { key: "ocr", label: "OCR", attention: ocrTone(data.ocr.status) !== "ok" || Boolean(migration || migrationError), node: <OcrDiagnosticsCard key="ocr" ocr={data.ocr} migrating={migrating} migration={migration} migrationError={migrationError} onMigrate={() => void migrate()} /> },
    { key: "db", label: "DB", attention: data.database.status !== "ok", node: <DatabaseDiagnosticsCard key="db" database={data.database} /> },
  ];
  const attention = cards.filter(card => card.attention);
  const healthy = cards.filter(card => !card.attention);

  return <section className="diag-view" aria-label="환경 진단">
    <DiagnosticsSummaryBar data={data} loading={loading} onRefresh={refresh} />
    <ErrorBox error={error} retry={refresh} />
    {loading && !data && <Loading />}
    {data && <>
      {attention.length > 0 && <div className="diag-grid">{attention.map(card => card.node)}</div>}
      <div className="diag-grid"><StorageMaintenanceCard refreshTick={tick} /></div>
      <AdvancedOptions title="정상 항목과 경로" summary={healthy.map(card => card.label)}>
        <div className="diag-grid">{healthy.map(card => card.node)}<AppPathsCard data={data} bridge={bridge} /></div>
      </AdvancedOptions>
    </>}
  </section>;
}

export function DiagnosticsBanner({ onOpenDiagnostics }: { onOpenDiagnostics?: () => void }) {
  const [data, setData] = useState<SystemDiagnostics>();

  useEffect(() => {
    const controller = new AbortController();
    api.getSystemDiagnostics(controller.signal)
      .then(result => { if (!controller.signal.aborted) setData(result); })
      .catch(() => undefined);
    return () => controller.abort();
  }, []);

  if (!data) return null;
  const issues: string[] = [];
  // The No-DB mode has its own banner, and a legacy OCR cache still works: neither blocks the user here.
  if (data.ocr.status === "missing") issues.push("OCR 미설치");
  if (data.adb.status === "missing") issues.push("ADB 미설치");
  if (!issues.length) return null;

  return <div className="diag-banner" role="status" aria-live="polite">
    <span>환경 점검 필요: {issues.join(" · ")}</span>
    <a href="#/diagnostics" onClick={onOpenDiagnostics ? event => { event.preventDefault(); onOpenDiagnostics(); } : undefined}>환경 진단 열기</a>
  </div>;
}
