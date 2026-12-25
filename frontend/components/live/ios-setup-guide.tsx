"use client";
import { useEffect, useRef, useState, type ReactNode } from "react";
import type { IosDeviceStatus } from "../../lib/types";

export interface IosSetupGuideProps {
  serial: string;
  status: IosDeviceStatus | null;
  loading?: boolean;
  error?: string | null;
  busy?: boolean;
  pollingActive?: boolean;
  onRefresh: () => void;
  onRestartWda: () => void;
}

export type IosStepState = "ok" | "warn" | "error";

const STATE_LABEL: Record<IosStepState, string> = { ok: "완료", warn: "확인 필요", error: "조치 필요" };

/** Step 1: the device must be physically connected and trust this PC. */
export function usbStepState(status: IosDeviceStatus | null): IosStepState {
  if (!status) return "warn";
  if (status.usb_connected && status.trusted) return "ok";
  return status.usb_connected ? "warn" : "error";
}

/** Step 2: iOS 17+ needs a running Wintun tunnel; older iOS skips it. */
export function tunnelStepState(status: IosDeviceStatus | null): IosStepState {
  if (!status) return "warn";
  if (!status.tunnel_required || status.tunnel_running) return "ok";
  return status.wintun_available && status.go_ios_available ? "warn" : "error";
}

/** Step 3: WebDriverAgent must answer on the forwarded 127.0.0.1 port. */
export function wdaStepState(status: IosDeviceStatus | null): IosStepState {
  if (!status) return "warn";
  if (status.wda_reachable) return "ok";
  // WDA cannot answer before the device and tunnel are ready, so that case is only a warning.
  return usbStepState(status) === "ok" && tunnelStepState(status) === "ok" ? "error" : "warn";
}

function StepCard({ state, title, children }: { state: IosStepState; title: string; children: ReactNode }) {
  return (
    <li className={`ios-step-card is-${state}`} aria-label={`${title} · ${STATE_LABEL[state]}`}>
      <div className="ios-step-head">
        <strong>{title}</strong>
        <span className={`ios-step-badge is-${state}`}>{STATE_LABEL[state]}</span>
      </div>
      <div className="ios-step-body">{children}</div>
    </li>
  );
}

/** UI-UX-05: 3-step iOS connection guide (USB/trust → Wintun tunnel → WDA). */
export function IosSetupGuide({ serial, status, loading = false, error = null, busy = false, pollingActive = false, onRefresh, onRestartWda }: IosSetupGuideProps) {
  const [copied, setCopied] = useState(false);
  const [copyError, setCopyError] = useState<string | null>(null);
  const copyTimerRef = useRef<number | null>(null);
  useEffect(() => () => { if (copyTimerRef.current !== null) window.clearTimeout(copyTimerRef.current); }, []);

  const usbState = usbStepState(status);
  const tunnelState = tunnelStepState(status);
  const wdaState = wdaStepState(status);
  const ready = Boolean(status?.ready);
  const adminCommand = status?.admin_command?.trim() || "";
  // The polling indicator is rendered once: inside step 2 while the tunnel is the blocker, otherwise in the header.
  const tunnelPending = Boolean(status && status.tunnel_required && !status.tunnel_running);

  async function handleCopy() {
    if (!adminCommand) return;
    setCopyError(null);
    try {
      if (!navigator.clipboard?.writeText) throw new Error("클립보드를 사용할 수 없습니다.");
      await navigator.clipboard.writeText(adminCommand);
      setCopied(true);
      if (copyTimerRef.current !== null) window.clearTimeout(copyTimerRef.current);
      copyTimerRef.current = window.setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      setCopied(false);
      setCopyError(`복사 실패: ${err instanceof Error ? err.message : String(err)} — 명령을 직접 선택해 복사해 주세요.`);
    }
  }

  return (
    <details className={`ios-setup-guide ${ready ? "is-ready" : "is-pending"}`} open={!ready}>
      <summary className="ios-setup-summary">
        <span className={`ios-overall-badge ${ready ? "is-ok" : "is-warn"}`}>{ready ? "iOS 준비 완료" : "iOS 연결 준비 필요"}</span>
        <span className="ios-setup-serial"><code>{serial}</code></span>
        {pollingActive && !tunnelPending && <span className="ios-poll-badge">3초 간격 자동 감지 중…</span>}
        <button
          type="button"
          className="ios-refresh-btn"
          onClick={event => { event.preventDefault(); onRefresh(); }}
          disabled={loading}
        >
          상태 새로고침
        </button>
      </summary>

      {error && <p className="ios-setup-error">iOS 상태 확인 실패: {error}</p>}
      {!status && loading && <p className="muted">iOS 연결 상태 확인 중…</p>}
      {status?.error && <p className="ios-setup-error">{status.error}</p>}

      <ol className="ios-stepper" aria-label="iOS 연결 준비 단계">
        <StepCard state={usbState} title="1. USB 연결 · 기기 신뢰">
          {!status ? (
            <p>상태를 확인하는 중입니다.</p>
          ) : usbState === "ok" ? (
            <p>
              USB 연결 및 신뢰 확인됨
              {(status.model || status.os_version) && (
                <> · {status.model ?? "iOS 기기"}{status.os_version ? ` (iOS ${status.os_version})` : ""}</>
              )}
            </p>
          ) : !status.usb_connected ? (
            <p>
              USB 케이블로 iPhone/iPad를 PC에 연결해 주세요. Windows에서는 Microsoft Store의{" "}
              <strong>Apple Devices(Apple 기기)</strong> 앱을 설치·실행해야 USB 통신(<code>127.0.0.1:27015</code>)이 열립니다.
            </p>
          ) : (
            <p>기기 화면의 &ldquo;이 컴퓨터를 신뢰하시겠습니까?&rdquo; 알림에서 <strong>신뢰</strong>를 누르고 암호를 입력해 주세요.</p>
          )}
        </StepCard>

        <StepCard state={tunnelState} title="2. iOS 17+ Wintun 보안 터널">
          {!status ? (
            <p>상태를 확인하는 중입니다.</p>
          ) : !status.tunnel_required ? (
            <p>이 기기는 보안 터널이 필요하지 않습니다.</p>
          ) : status.tunnel_running ? (
            <p>보안 터널 실행 중</p>
          ) : (
            <>
              <p>
                iOS 17 이상은 관리자 권한 보안 터널이 필요합니다. Wintun:{" "}
                <strong>{status.wintun_available ? "확인됨" : "없음"}</strong>
                {status.wintun_path && <> (<code>{status.wintun_path}</code>)</>}
                {" "}· go-ios: <strong>{status.go_ios_available ? "확인됨" : "없음"}</strong>
              </p>
              {adminCommand ? (
                <div className="ios-admin-cmd-box">
                  <p>
                    Apple Devices 앱을 열어 둔 상태에서 관리자 권한 Windows PowerShell에서 아래 명령을 실행하고 창을 유지해 주세요.
                  </p>
                  <code className="ios-admin-cmd">{adminCommand}</code>
                  <div className="ios-admin-cmd-actions">
                    <button type="button" onClick={() => void handleCopy()}>
                      {copied ? "복사됨" : "관리자 PowerShell 명령 복사"}
                    </button>
                    {copyError && <small className="ios-setup-error">{copyError}</small>}
                  </div>
                </div>
              ) : (
                <p>관리자 터널 명령을 받지 못했습니다. go-ios / Wintun 설치 상태를 확인해 주세요.</p>
              )}
              {pollingActive && <p className="ios-poll-badge">3초 간격 자동 감지 중…</p>}
            </>
          )}
        </StepCard>

        <StepCard state={wdaState} title="3. WDA 127.0.0.1 응답">
          {!status ? (
            <p>상태를 확인하는 중입니다.</p>
          ) : status.wda_reachable ? (
            <p>WDA 응답 확인: <code>{status.wda_url}</code></p>
          ) : (
            <>
              <p>
                WebDriverAgent가 <code>{status.wda_url}</code>에서 응답하지 않습니다.
                {wdaState === "warn"
                  ? " 앞 단계를 먼저 완료해 주세요."
                  : " 기기 잠금을 해제한 뒤 아래 버튼으로 WDA를 기동해 주세요(서명된 WDA 번들 ID 자동 탐색 · iOS 17+는 개발자 디스크 이미지 마운트 필요)."}
              </p>
              <button type="button" onClick={onRestartWda} disabled={busy}>
                WDA 재기동
              </button>
            </>
          )}
        </StepCard>
      </ol>
    </details>
  );
}
