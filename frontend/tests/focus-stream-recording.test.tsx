import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { FocusStreamPanel } from "../components/live/focus-stream-panel";
import { alignDeviceCoordSize, computeContainedRect, computePointerGesture } from "../components/live/live-helpers";
import { RecordingStudio } from "../components/recording-studio";
import type { RecordingDetail } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("Live stream gesture & coordinate helpers", () => {
  it("computes contained rect for exact-fit and letterboxed media", () => {
    expect(computeContainedRect(300, 600, 540, 1080)).toEqual({ offsetX: 0, offsetY: 0, width: 300, height: 600 });
    // Portrait content (1:2) inside a 400x400 square box -> centered 200x400 with 100px left/right bars
    const pillarboxed = computeContainedRect(400, 400, 500, 1000);
    expect(pillarboxed).toEqual({ offsetX: 100, offsetY: 0, width: 200, height: 400 });
    // Landscape content (2:1) inside a 400x400 square box -> centered 400x200 with 100px top/bottom bars
    const letterboxed = computeContainedRect(400, 400, 1000, 500);
    expect(letterboxed).toEqual({ offsetX: 0, offsetY: 100, width: 400, height: 200 });
  });

  it("aligns physical device capture resolution when stream rotates between portrait and landscape", () => {
    // Portrait device (1904x3040) streaming scaled portrait (676x1080) keeps full physical coords
    expect(alignDeviceCoordSize({ width: 1904, height: 3040 }, { width: 676, height: 1080 })).toEqual({
      width: 1904,
      height: 3040,
    });
    // Device rotates to landscape (1080x676) -> swaps physical coords to 3040x1904
    expect(alignDeviceCoordSize({ width: 1904, height: 3040 }, { width: 1080, height: 676 })).toEqual({
      width: 3040,
      height: 1904,
    });
    // Code-M1: unknown physical resolution NEVER falls back to downscaled stream dimensions
    expect(alignDeviceCoordSize(null, { width: 676, height: 1080 })).toBeNull();
  });

  it("classifies short press as tap and long drag as swipe in physical device coordinates", () => {
    const tap = computePointerGesture(
      { x: 150, y: 300 },
      { x: 154, y: 303 },
      300,
      600,
      1080,
      2160,
      90,
      540,
      1080,
    );
    expect(tap).toMatchObject({ kind: "tap", x: 540, y: 1080 });

    const swipe = computePointerGesture(
      { x: 250, y: 300 },
      { x: 50, y: 300 },
      300,
      600,
      1080,
      2160,
      420,
      540,
      1080,
    );
    expect(swipe).toMatchObject({ kind: "swipe", x: 900, y: 1080, x2: 180, y2: 1080, duration_ms: 420 });

    // Click starting inside pillarbox bar (left of offsetX=100) is rejected
    expect(computePointerGesture({ x: 30, y: 200 }, { x: 30, y: 200 }, 400, 400, 1080, 2160, 50, 500, 1000)).toBeNull();

    // Code-M2: pillarbox overlay percentages are relative to full frame width (400px), not inner content width (200px)
    const pillarTap = computePointerGesture({ x: 200, y: 200 }, { x: 200, y: 200 }, 400, 400, 1080, 2160, 50, 500, 1000);
    expect(pillarTap).toMatchObject({ kind: "tap", x: 540, y: 1080, p1Pct: { x: 50, y: 50 } });
    const leftEdgeTap = computePointerGesture({ x: 100, y: 200 }, { x: 100, y: 200 }, 400, 400, 1080, 2160, 50, 500, 1000);
    expect(leftEdgeTap).toMatchObject({ kind: "tap", x: 0, y: 1080, p1Pct: { x: 25, y: 50 } });
  });
});

function makeRecording(overrides: Partial<RecordingDetail> = {}): RecordingDetail {
  return {
    recording_id: "0123456789abcdef0123456789abcdef",
    name: "상점 스크롤 테스트",
    serial: "TABLET01",
    package_name: "com.qavisual.startapquest",
    status: "recording",
    created_at: "2026-12-09T14:00:00Z",
    finished_at: null,
    duration_s: 4.5,
    screen_width: 1080,
    screen_height: 2160,
    frame_interval_ms: 900,
    initial_frame: "initial.png",
    video_artifact: null,
    frames: [],
    steps: [
      {
        step_index: 1,
        name: "tap_540_1080",
        timestamp_ms: 500,
        after_timestamp_ms: 1000,
        delay_before_s: 0.5,
        action: { kind: "tap", x: 540, y: 1080 },
        before_frame: "step_01_before.png",
        after_frame: "step_01_after.png",
        tap_crop: null,
        tap_crop_region: null,
        after_anchor: null,
        after_anchor_region: null,
        watch_regions: [],
      },
      {
        step_index: 2,
        name: "swipe_2",
        timestamp_ms: 2100,
        after_timestamp_ms: 2800,
        delay_before_s: 1.1,
        action: { kind: "swipe", x: 900, y: 1080, x2: 180, y2: 1080, duration_ms: 320 },
        before_frame: "step_02_before.png",
        after_frame: "step_02_after.png",
        tap_crop: null,
        tap_crop_region: null,
        after_anchor: null,
        after_anchor_region: null,
        watch_regions: [],
      },
    ],
    ...overrides,
  };
}

describe("FocusStreamPanel interactive tap/swipe & recording", () => {
  it("dispatches tap and swipe actions in device coordinates, adapts keys for Android vs iOS, and guards frozen state", () => {
    const onStopRecording = vi.fn();
    const onDeviceAction = vi.fn();
    const subscribeFrames = vi.fn(() => () => {});

    const { rerender } = render(
      <FocusStreamPanel
        serial="TABLET01"
        device={{ serial: "TABLET01", state: "device", model: "OPD2413", platform: "android" }}
        streamState={{ phase: "live", codec: "h264", fps: 20, width: 540, height: 1080, reason: null }}
        subscribeFrames={subscribeFrames}
        frozen={false}
        busy={false}
        deviceScreenSize={{ width: 1080, height: 2160 }}
        activeRecording={null}
        onCodecUnsupported={vi.fn()}
        onSwitchToSnapshot={vi.fn()}
        onDeviceAction={onDeviceAction}
        onStopRecording={vi.fn()}
      />,
    );

    // Android shows both BACK and HOME
    expect(screen.getByRole("button", { name: "뒤로" })).toBeVisible();
    expect(screen.getByRole("button", { name: "홈" })).toBeVisible();
    // Recordings start on the record step only: a second start button here would ignore the typed name.
    expect(screen.queryByRole("button", { name: /녹화/ })).toBeNull();

    const stage = screen.getByRole("region", { name: "실시간 스트림 조작 캔버스" });
    vi.spyOn(stage, "getBoundingClientRect").mockReturnValue({
      x: 0, y: 0, left: 0, top: 0, right: 300, bottom: 600, width: 300, height: 600, toJSON: () => ({}),
    });

    // Click -> Tap mapped to 1080x2160
    fireEvent.pointerDown(stage, { button: 0, pointerId: 1, clientX: 150, clientY: 300 });
    fireEvent.pointerUp(stage, { button: 0, pointerId: 1, clientX: 152, clientY: 302 });
    expect(onDeviceAction).toHaveBeenLastCalledWith({ kind: "tap", x: 540, y: 1080 });

    // Drag -> Swipe mapped to 1080x2160
    fireEvent.pointerDown(stage, { button: 0, pointerId: 2, clientX: 250, clientY: 300 });
    fireEvent.pointerMove(stage, { button: 0, pointerId: 2, clientX: 50, clientY: 300 });
    fireEvent.pointerUp(stage, { button: 0, pointerId: 2, clientX: 50, clientY: 300 });
    expect(onDeviceAction).toHaveBeenLastCalledWith(
      expect.objectContaining({ kind: "swipe", x: 900, y: 1080, x2: 180, y2: 1080 }),
    );

    // Hardware key
    fireEvent.click(screen.getByRole("button", { name: "뒤로" }));
    expect(onDeviceAction).toHaveBeenLastCalledWith({ kind: "keyevent", keycode: "BACK" });

    // Second pointer during an active drag does not hijack the first pointer's gesture
    fireEvent.pointerDown(stage, { button: 0, pointerId: 10, isPrimary: true, clientX: 150, clientY: 300 });
    fireEvent.pointerDown(stage, { button: 0, pointerId: 11, isPrimary: false, clientX: 20, clientY: 20 });
    fireEvent.pointerUp(stage, { button: 0, pointerId: 11, isPrimary: false, clientX: 20, clientY: 20 });
    fireEvent.pointerUp(stage, { button: 0, pointerId: 10, isPrimary: true, clientX: 150, clientY: 300 });
    expect(onDeviceAction).toHaveBeenLastCalledWith({ kind: "tap", x: 540, y: 1080 });

    // iOS hides BACK, keeps HOME, and offers to end the recording
    rerender(
      <FocusStreamPanel
        serial="00008110-IOS"
        device={{ serial: "00008110-IOS", state: "device", model: "iPhone 15", platform: "ios" }}
        streamState={{ phase: "live", codec: "jpeg", fps: 12, width: 540, height: 1080, reason: null }}
        subscribeFrames={subscribeFrames}
        frozen={false}
        busy={false}
        deviceScreenSize={{ width: 1179, height: 2556 }}
        activeRecording={makeRecording()}
        onCodecUnsupported={vi.fn()}
        onSwitchToSnapshot={vi.fn()}
        onDeviceAction={onDeviceAction}
        onStopRecording={onStopRecording}
      />,
    );
    expect(screen.queryByRole("button", { name: "뒤로" })).toBeNull();
    expect(screen.getByRole("button", { name: "홈" })).toBeVisible();
    expect(screen.getByText(/그대로 기록돼요 · 2스텝/)).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "■ 녹화 끝내기" }));
    expect(onStopRecording).toHaveBeenCalledTimes(1);

    // Frozen stream ignores pointer interactions
    const callsBeforeFreeze = onDeviceAction.mock.calls.length;
    rerender(
      <FocusStreamPanel
        serial="00008110-IOS"
        device={{ serial: "00008110-IOS", state: "device", model: "iPhone 15", platform: "ios" }}
        streamState={{ phase: "live", codec: "jpeg", fps: 12, width: 540, height: 1080, reason: null }}
        subscribeFrames={subscribeFrames}
        frozen={true}
        busy={false}
        deviceScreenSize={{ width: 1179, height: 2556 }}
        activeRecording={null}
        onCodecUnsupported={vi.fn()}
        onSwitchToSnapshot={vi.fn()}
        onDeviceAction={onDeviceAction}
        onStopRecording={vi.fn()}
      />,
    );
    fireEvent.pointerDown(stage, { button: 0, pointerId: 3, clientX: 150, clientY: 300 });
    fireEvent.pointerUp(stage, { button: 0, pointerId: 3, clientX: 150, clientY: 300 });
    expect(onDeviceAction).toHaveBeenCalledTimes(callsBeforeFreeze);
  });
});

describe("RecordingStudio swipe overlays and scenario flow preview", () => {
  it("renders swipe trajectory SVG overlays and scenario flow summary before YAML export", () => {
    const completed = makeRecording({
      status: "completed",
      frames: [
        {
          index: 0,
          timestamp_ms: 2100,
          filename: "step_02_before.png",
          kind: "action_before",
          step_index: 2,
          action_marker: { kind: "swipe", x: 900, y: 1080, x2: 180, y2: 1080 },
        },
      ],
    });
    render(
      <RecordingStudio
        selectedSerial="TABLET01"
        packageName="com.qavisual.startapquest"
        activeRecording={null}
        recordingElapsedS={0}
        recordings={[]}
        selectedRecording={completed}
        selectedRoi={null}
        busy={false}
        onStartRecording={vi.fn()}
        onStopRecording={vi.fn()}
        onSelectRecording={vi.fn()}
        onRefreshRecordings={vi.fn()}
        onSaveEdits={vi.fn().mockResolvedValue(undefined)}
        onExportScenario={vi.fn().mockResolvedValue(undefined)}
      />,
    );

    // Both timeline player and step 2 Before card render swipe trajectory SVG
    expect(screen.getAllByLabelText("스와이프 궤적")).toHaveLength(2);
    const preview = screen.getByLabelText("시나리오 흐름 요약");
    expect(within(preview).getByText("이렇게 실행돼요 (2스텝)")).toBeVisible();
    expect(screen.getByText(/기준 해상도 1080×2160/)).toBeInTheDocument();
    expect(within(preview).getByText("탭 (540, 1080)")).toBeVisible();
    expect(within(preview).getByText("스와이프 (900,1080) → (180,1080)")).toBeVisible();
  });
});
