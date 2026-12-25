"use client";
/**
 * 라이브 화면 영역: 보기 모드 전환 바 + 전체 기기 월 / Focus 스트림 / 스냅샷 ROI 캔버스 중 하나를 렌더링합니다.
 * 새로운 화면 보기 모드는 여기에 버튼과 분기를 추가합니다.
 */
import type { QaBatchJob } from "../../lib/types";
import { DeviceScreenWall } from "./device-screen-wall";
import { FocusStreamPanel } from "./focus-stream-panel";
import { MirrorPanel } from "./mirror-panel";
import { LiveCanvasRoi, type LiveInteractionMode } from "./live-canvas-roi";
import type { useLiveDevices } from "./use-live-devices";
import type { useLiveRecordings } from "./use-live-recordings";
import type { LiveRoiState } from "./use-live-roi";
import type { useLiveRuns } from "./use-live-runs";
import type { LiveStageState } from "./use-live-stage";
import type { MirrorState } from "./use-mirror-devices";

export interface LiveStageSectionProps {
  stage: LiveStageState;
  mirror: MirrorState;
  roi: LiveRoiState;
  devices: Pick<ReturnType<typeof useLiveDevices>, "deviceData" | "selectedSerial" | "selectedDevice" | "setSelectedSerial" | "loadDevices">;
  runs: Pick<ReturnType<typeof useLiveRuns>, "selectedScenario" | "canvasOverlays">;
  recording: Pick<ReturnType<typeof useLiveRecordings>, "activeRecording" | "recordingActive" | "recordingElapsedS">;
  activeJobs: QaBatchJob[];
  busy: boolean;
  batchActive: boolean;
  interactionMode: LiveInteractionMode;
  onInteractionModeChange: (mode: LiveInteractionMode) => void;
  onStopRecording: () => void;
  onOpenRecordTab: () => void;
}

/** 단일 화면 ↔ 전체 기기 월 전환과 실시간 스트림 켜기/일시정지. */
function StageModeSwitch({ stage, mirror, hasDevice, recording }: { stage: LiveStageState; mirror: MirrorState; hasDevice: boolean; recording: boolean }) {
  const multiDevice = stage.connectedDeviceCount >= 2;
  if (!multiDevice && !hasDevice) return null;
  return (
    <div className="live-canvas-mode-switch" role="group" aria-label="화면 보기 모드">
      {multiDevice && (
        <>
          <button type="button" aria-pressed={stage.canvasViewMode === "single"} onClick={() => stage.setCanvasViewMode("single")}>
            한 대 보기
          </button>
          <button type="button" aria-pressed={stage.canvasViewMode === "wall"} onClick={() => stage.setCanvasViewMode("wall")}>
            {stage.connectedDeviceCount}대 함께 보기
          </button>
          {stage.canvasViewMode === "single" && mirror.available && (
            <button type="button" aria-pressed={mirror.enabled} disabled={recording} onClick={() => mirror.setEnabled(!mirror.enabled)}>
              {mirror.enabled ? `● ${mirror.deviceCount}대 함께 조작 중` : `${mirror.deviceCount}대 함께 조작하기`}
            </button>
          )}
        </>
      )}
      {stage.canvasViewMode === "single" && hasDevice && (
        <>
          <button type="button" aria-pressed={stage.focusStreamEnabled} onClick={stage.toggleFocusStream}>
            {stage.focusStreamEnabled ? "● 실시간 영상 켜짐" : "실시간 영상 켜기"}
          </button>
          {stage.focusStreamLive && (
            <button type="button" aria-pressed={stage.focusStreamFrozen} onClick={stage.toggleFocusStreamFrozen}>
              {stage.focusStreamFrozen ? "▶ 다시 재생" : "⏸ 화면 멈추기"}
            </button>
          )}
          {stage.focusStreamEnabled && stage.focusStreamState?.phase === "fallback" && (
            <small className="muted">
              실시간 영상을 쓸 수 없어 캡처 화면으로 보여 주고 있어요 ({stage.focusStreamState.reason})
            </small>
          )}
        </>
      )}
    </div>
  );
}

export function LiveStageSection({
  stage,
  mirror,
  roi,
  devices,
  runs,
  recording,
  activeJobs,
  busy,
  batchActive,
  interactionMode,
  onInteractionModeChange,
  onStopRecording,
  onOpenRecordTab,
}: LiveStageSectionProps) {
  const { selectedSerial, selectedDevice } = devices;
  const { frame } = stage;

  return (
    <div className="live-stage-section">
      <StageModeSwitch stage={stage} mirror={mirror} hasDevice={Boolean(selectedSerial)} recording={recording.recordingActive} />
      {stage.canvasViewMode === "single" && (
        <MirrorPanel
          mirror={mirror}
          recording={recording.recordingActive}
          busy={busy}
          onOperate={stage.handleOperate}
          onSkip={serial => void stage.handleSkipWaiting(serial)}
        />
      )}
      {stage.canvasViewMode === "wall" ? (
        <DeviceScreenWall
          devices={devices.deviceData?.devices ?? []}
          selectedSerial={selectedSerial}
          activeJobs={activeJobs}
          onFocusDevice={serial => {
            devices.setSelectedSerial(serial);
            stage.setCanvasViewMode("single");
            frame.refreshFrame();
          }}
          onFocusLiveStream={serial => {
            devices.setSelectedSerial(serial);
            stage.openFocusStream();
          }}
          onSwitchToSingle={() => stage.setCanvasViewMode("single")}
          onRefreshDevices={() => void devices.loadDevices()}
        />
      ) : stage.focusStreamLive && selectedSerial ? (
        <FocusStreamPanel
          serial={selectedSerial}
          device={selectedDevice}
          streamState={stage.focusStreamState}
          subscribeFrames={stage.focusStreamHub.subscribeFrames}
          frozen={stage.focusStreamFrozen}
          busy={busy || batchActive}
          deviceScreenSize={stage.resolvedDeviceScreenSize}
          activeRecording={stage.activeRecordingForDevice}
          onCodecUnsupported={reason => stage.focusStreamHub.markFallback(selectedSerial, reason)}
          onSwitchToSnapshot={stage.closeFocusStream}
          onDeviceAction={action => stage.handleDeviceAction(action)}
          onStopRecording={onStopRecording}
          probeFailed={stage.probeFailed}
          onRetryProbe={stage.retryProbe}
        />
      ) : (
        <LiveCanvasRoi
          selectedSerial={selectedSerial}
          busy={busy}
          autoRefreshMs={stage.autoRefreshMs}
          onAutoRefreshMsChange={stage.setAutoRefreshMs}
          onRefreshFrame={frame.refreshFrame}
          interactionMode={interactionMode}
          onInteractionModeChange={onInteractionModeChange}
          onKeyevent={keycode => void stage.handleDeviceAction({ kind: "keyevent", keycode })}
          screenSrc={stage.screenSrc}
          screenSize={stage.screenSize}
          screenError={frame.screenError}
          imgRef={roi.imgRef}
          onScreenLoad={stage.handleScreenLoad}
          onScreenError={() => frame.setScreenError("기기 화면을 불러오지 못했습니다. USB 연결과 Backend 상태를 확인해 주세요.")}
          onRetryCapture={() => { frame.resetScreenError(); frame.refreshFrame(); }}
          onStagePointerDown={e => void roi.handleStagePointerDown(e)}
          onStagePointerMove={roi.handleStagePointerMove}
          onStagePointerUp={roi.handleStagePointerUp}
          onStagePointerCancel={roi.handleStagePointerCancel}
          overlayBoxStyle={roi.overlayBoxStyle}
          selectedRoi={roi.selectedRoi}
          onRoiCoordChange={roi.handleRoiCoordChange}
          roiForm={roi.roiForm}
          onRoiFormChange={roi.updateRoiForm}
          selectedScenario={runs.selectedScenario}
          onAddWatchRegion={() => void roi.handleAddWatchRegionToScenario()}
          templateName={roi.templateName}
          onTemplateNameChange={roi.setTemplateName}
          onCropTemplate={() => void roi.handleCropTemplate()}
          cropResult={roi.cropResult}
          selectedDevice={selectedDevice}
          activeRecording={recording.activeRecording}
          recordingElapsedS={recording.recordingElapsedS}
          onStopRecording={onStopRecording}
          canvasOverlays={interactionMode === "roi" ? runs.canvasOverlays : undefined}
          onAddIgnoreRegion={draft => void roi.handleAddIgnoreRegion(draft)}
        />
      )}
    </div>
  );
}
