import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DiffCompareModal } from "../components/live/diff-compare-modal";
import { LiveCanvasRoi } from "../components/live/live-canvas-roi";
import { LiveStreamCanvas } from "../components/live/live-stream-canvas";
import { RecordingStudio } from "../components/recording-studio";
import { ScenariosView } from "../components/scenarios";
import Workspace from "../components/workspace";
import { api } from "../lib/api";
import { FRAME_H264_CONFIG, FRAME_H264_DELTA, FRAME_H264_KEY } from "../lib/device-stream-protocol";
import type { RecordingDetail } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("Code-H3: LiveStreamCanvas stale H.264 keyframe replay", () => {
  it("decodes the replayed cached keyframe once but skips mid-GOP deltas until the next live keyframe", () => {
    const decodedChunks: Array<{ type: string; size: number }> = [];

    class FakeEncodedVideoChunk {
      type: string;
      timestamp: number;
      byteLength: number;
      constructor(init: { type: string; timestamp: number; data: Uint8Array }) {
        this.type = init.type;
        this.timestamp = init.timestamp;
        this.byteLength = init.data.byteLength;
      }
    }
    class FakeVideoDecoder {
      state = "unconfigured";
      decodeQueueSize = 0;
      configure() { this.state = "configured"; }
      decode(chunk: FakeEncodedVideoChunk) { decodedChunks.push({ type: chunk.type, size: chunk.byteLength }); }
      close() { this.state = "closed"; }
    }

    const origDecoder = globalThis.VideoDecoder;
    const origChunk = globalThis.EncodedVideoChunk;
    // @ts-expect-error test mock
    globalThis.VideoDecoder = FakeVideoDecoder;
    // @ts-expect-error test mock
    globalThis.EncodedVideoChunk = FakeEncodedVideoChunk;

    try {
      let pushFrame: ((frame: any, meta?: { staleKeyReplay?: boolean }) => void) | null = null;
      const subscribeFrames = vi.fn((_serial: string, listener: any) => {
        pushFrame = listener;
        // Replay cached config + stale keyframe (deltas already passed before mount)
        listener({ kind: FRAME_H264_CONFIG, serial: "S1", width: 540, height: 1080, payload: new Uint8Array([0, 0, 0, 1, 0x67, 0x42, 0x00, 0x1f]) });
        listener({ kind: FRAME_H264_KEY, serial: "S1", width: 540, height: 1080, payload: new Uint8Array([0, 0, 0, 1, 0x65, 1, 2]) }, { staleKeyReplay: true });
        return () => {};
      });

      render(<LiveStreamCanvas serial="S1" subscribeFrames={subscribeFrames} />);
      // Cached keyframe decoded once for instant visual preview
      expect(decodedChunks).toHaveLength(1);
      expect(decodedChunks[0].type).toBe("key");

      // Mid-GOP live delta must be DROPPED because replayed keyframe was stale
      pushFrame!({ kind: FRAME_H264_DELTA, serial: "S1", width: 540, height: 1080, payload: new Uint8Array([0, 0, 0, 1, 0x41, 3, 4]) });
      expect(decodedChunks).toHaveLength(1);

      // Next live keyframe re-opens delta decoding
      pushFrame!({ kind: FRAME_H264_KEY, serial: "S1", width: 540, height: 1080, payload: new Uint8Array([0, 0, 0, 1, 0x65, 5, 6]) });
      pushFrame!({ kind: FRAME_H264_DELTA, serial: "S1", width: 540, height: 1080, payload: new Uint8Array([0, 0, 0, 1, 0x41, 7, 8]) });
      expect(decodedChunks.map(c => c.type)).toEqual(["key", "key", "delta"]);
    } finally {
      globalThis.VideoDecoder = origDecoder;
      globalThis.EncodedVideoChunk = origChunk;
    }
  });
});

describe("UI-H5 & UI-M2: DiffCompareModal a11y, reduced-motion, focus trap, and tab arrows", () => {
  it("silences aria-live during autoBlink, honors prefers-reduced-motion, traps Tab, and navigates tabs with Arrow keys", () => {
    const prevMatchMedia = Object.getOwnPropertyDescriptor(window, "matchMedia");
    Object.defineProperty(window, "matchMedia", {
      configurable: true,
      value: (query: string) => ({
        matches: query.includes("prefers-reduced-motion"),
        media: query,
        onchange: null,
        addListener: () => {},
        removeListener: () => {},
        addEventListener: () => {},
        removeEventListener: () => {},
        dispatchEvent: () => false,
      }),
    });

    try {
      const { unmount } = render(
        <DiffCompareModal title="Step #1" baselineSrc="/a.png" currentSrc="/b.png" diffSrc="/d.png" initialMode="blink" onClose={vi.fn()} />,
      );
      // Reduced motion -> autoBlink starts false -> badge is polite
      const badge = screen.getByRole("status");
      expect(badge).toHaveAttribute("aria-live", "polite");
      // Turn autoBlink on -> aria-live switches off to stop 600ms spam
      fireEvent.click(screen.getByRole("button", { name: /자동 깜빡임 시작/ }));
      expect(badge).toHaveAttribute("aria-live", "off");
      // Manual toggle disables autoBlink and restores polite announcement
      fireEvent.click(screen.getByRole("button", { name: "A↔B 수동 전환" }));
      expect(badge).toHaveAttribute("aria-live", "polite");

      // ArrowRight navigates tablist
      const tablist = screen.getByRole("tablist", { name: "비교 방식" });
      fireEvent.keyDown(tablist, { key: "ArrowRight" });
      expect(screen.getByRole("tab", { name: "히트맵 (Diff)" })).toHaveAttribute("aria-selected", "true");

      // Shift+Tab from first focusable wraps to last focusable inside dialog
      const closeBtn = screen.getByRole("button", { name: "비교 창 닫기" });
      closeBtn.focus();
      fireEvent.keyDown(document, { key: "Tab", shiftKey: true });
      expect(document.activeElement).not.toBe(closeBtn);
      expect(screen.getByRole("dialog").contains(document.activeElement)).toBe(true);

      unmount();
    } finally {
      if (prevMatchMedia) Object.defineProperty(window, "matchMedia", prevMatchMedia);
      else delete (window as unknown as Record<string, unknown>).matchMedia;
    }
  });
});

describe("UI-M5 & UI-M6: Scenarios dirty guard, RecordingStudio revert, and LiveCanvasRoi input clear", () => {
  it("warns before discarding unsaved scenario edits and reverts recording step edits", async () => {
    vi.spyOn(api, "listScenarios").mockResolvedValue([
      { filename: "demo.yaml", format: "yaml", name: "demo", state_count: 1, step_count: 1, valid: true, error: null, updated_at: "2026-12-09T00:00:00Z", size_bytes: 100 },
    ]);
    const getScenarioSpy = vi.spyOn(api, "getScenario").mockResolvedValue({
      filename: "demo.yaml", format: "yaml", content: "name: demo\nstates: []\nsteps: []\n", parsed_summary: null, valid: true, error: null, updated_at: "2026-12-09T00:00:00Z",
    });
    const confirmSpy = vi.spyOn(window, "confirm").mockReturnValue(false);

    render(<ScenariosView />);
    await screen.findByText("demo.yaml");

    const editor = screen.getByLabelText(/시나리오 내용/);
    fireEvent.change(editor, { target: { value: "name: edited\n" } });
    expect(screen.getByText("저장 전이에요")).toBeVisible();

    // Clicking another scenario triggers confirm and aborts when cancelled
    fireEvent.click(screen.getByRole("button", { name: /demo\.yaml/ }));
    expect(confirmSpy).toHaveBeenCalledTimes(1);
    expect(getScenarioSpy).not.toHaveBeenCalled();

    // RecordingStudio revert restores edited step name and delay
    const rec: RecordingDetail = {
      recording_id: "a".repeat(32),
      name: "테스트 녹화",
      serial: "DEV-1",
      package_name: null,
      status: "completed",
      created_at: "2026-12-09T00:00:00Z",
      finished_at: "2026-12-09T00:00:05Z",
      duration_s: 5,
      screen_width: 1080,
      screen_height: 2400,
      frame_interval_ms: 900,
      initial_frame: "init.png",
      video_artifact: null,
      frames: [],
      steps: [
        {
          step_index: 1, name: "original_step", timestamp_ms: 1000, after_timestamp_ms: 1500, delay_before_s: 1.0,
          action: { kind: "tap", x: 100, y: 200 }, before_frame: "b.png", after_frame: "a.png",
          tap_crop: null, tap_crop_region: null, after_anchor: null, after_anchor_region: null, watch_regions: [],
        },
      ],
    };
    render(
      <RecordingStudio
        selectedSerial="DEV-1" packageName="" activeRecording={null} recordingElapsedS={0}
        recordings={[]} selectedRecording={rec} selectedRoi={null} busy={false}
        onStartRecording={vi.fn()} onStopRecording={vi.fn()} onSelectRecording={vi.fn()}
        onRefreshRecordings={vi.fn()} onSaveEdits={vi.fn().mockResolvedValue(undefined)} onExportScenario={vi.fn().mockResolvedValue(undefined)}
      />,
    );
    const stepNameInput = screen.getByLabelText("스텝 1 이름");
    fireEvent.change(stepNameInput, { target: { value: "changed_name" } });
    expect(stepNameInput).toHaveValue("changed_name");
    fireEvent.click(screen.getByRole("button", { name: "원래대로 되돌리기" }));
    expect(stepNameInput).toHaveValue("original_step");
  });

  it("allows clearing ROI coordinate inputs via Backspace before typing a new value", () => {
    const onChange = vi.fn();
    render(
      <LiveCanvasRoi
        selectedSerial="DEV-1" busy={false} autoRefreshMs={0} onAutoRefreshMsChange={vi.fn()} onRefreshFrame={vi.fn()}
        interactionMode="roi" onInteractionModeChange={vi.fn()} onKeyevent={vi.fn()}
        screenSrc="/screen.png" screenSize={{ width: 1080, height: 2400 }} screenError={null}
        imgRef={{ current: null }} onScreenLoad={vi.fn()} onScreenError={vi.fn()} onRetryCapture={vi.fn()}
        onStagePointerDown={vi.fn()} onStagePointerMove={vi.fn()} onStagePointerUp={vi.fn()} onStagePointerCancel={vi.fn()}
        overlayBoxStyle={null} selectedRoi={{ x: 120, y: 240, width: 300, height: 150 }} onRoiCoordChange={onChange}
        roiForm={{ name: "", targetStep: "", expectedText: "", visualThreshold: "0.98", checkVisual: true, checkOcr: true, expectChange: false }}
        onRoiFormChange={vi.fn()} selectedScenario="" onAddWatchRegion={vi.fn()}
        templateName="" onTemplateNameChange={vi.fn()} onCropTemplate={vi.fn()} cropResult={null}
      />,
    );
    const xInput = screen.getByLabelText("X");
    expect(xInput).toHaveValue(120);
    fireEvent.change(xInput, { target: { value: "" } });
    expect(xInput).toHaveValue(null);
    fireEvent.change(xInput, { target: { value: "450" } });
    expect(onChange).toHaveBeenCalledWith("x", 450);
  });
});

describe("UI-L4: Dashboard includes Scenarios and System Diagnostics entry cards", () => {
  it("renders 시나리오 관리 and 환경 진단 cards on the Dashboard", async () => {
    vi.spyOn(api, "list").mockResolvedValue({ items: [], total: 0, limit: 100, offset: 0 });
    vi.spyOn(api, "getSystemDiagnostics").mockRejectedValue(new Error("skip"));
    window.location.hash = "#/dashboard";
    render(<Workspace />);
    await waitFor(() => expect(screen.getByRole("heading", { level: 2, name: "시나리오 관리" })).toBeVisible());
    expect(screen.getByRole("heading", { level: 2, name: "환경 진단" })).toBeVisible();
  });
});
