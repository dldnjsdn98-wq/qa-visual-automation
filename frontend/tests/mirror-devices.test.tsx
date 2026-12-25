import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { LiveManagerView } from "../components/live-manager";
import { targetAppLabel } from "../components/live/batch-job-helpers";
import { assertMainDevice, recordedAppFor, versionIndexFor } from "../components/live/helpers/scenario-devices";
import { parseScenarioOverlays } from "../components/live/live-helpers";
import { api, ApiError } from "../lib/api";
import type { DeviceList, RecordingDetail, RecordingStep, ScenarioDevice, ScenarioListItem } from "../lib/types";

const TAB = "TAB1";
const PAD = "PAD1";
const devices: DeviceList = {
  adb_available: true, adb_path: "adb",
  devices: [
    { serial: TAB, state: "device", model: "Galaxy", platform: "android", screen_size: { width: 3040, height: 1904 } },
    { serial: PAD, state: "device", model: "iPad", platform: "ios", screen_size: { width: 2224, height: 1668 } },
  ],
};

function recording(id: string, serial: string, extra: Partial<RecordingDetail> = {}): RecordingDetail {
  return {
    recording_id: id, name: "구매", serial, package_name: null, status: "recording", screen_width: 100, screen_height: 50,
    frame_interval_ms: 900, created_at: "2026-12-25T00:00:00+00:00", finished_at: null, duration_s: 0, video_artifact: null,
    initial_frame: "f.png", frames: [], steps: [], ...extra,
  };
}

function step(index: number): RecordingStep {
  return {
    step_index: index, name: `s${index}`, timestamp_ms: 0, after_timestamp_ms: 0, delay_before_s: 1, action: { kind: "keyevent", keycode: "HOME" },
    before_frame: "b.png", after_frame: "a.png", tap_crop: null, tap_crop_region: null, after_anchor: null, after_anchor_region: null, watch_regions: [],
  };
}

const sent = (serial: string) => ({ serial, status: "sent" as const, reason: "found", message: null });
const waiting = (serial: string) => ({ serial, status: "waiting" as const, reason: "not_similar", message: null });

beforeEach(() => {
  vi.spyOn(api, "listDevices").mockResolvedValue(devices);
  vi.spyOn(api, "listDevicePackages").mockImplementation(async serial => ({ packages: ["com.game"], foreground_package: serial === TAB ? "com.game" : null }));
  vi.spyOn(api, "listScenarios").mockResolvedValue([]);
  vi.spyOn(api, "listQaRuns").mockResolvedValue({ items: [], latest_baselines: {} });
  vi.spyOn(api, "listRecordings").mockResolvedValue({
    items: [{
      recording_id: "old", name: "예전", serial: PAD, package_name: "com.game.ios", status: "completed", duration_s: 1, step_count: 1,
      frame_count: 1, video_artifact: null, created_at: null, finished_at: null,
    }],
  });
  vi.spyOn(api, "getIosDeviceStatus").mockResolvedValue({ ready: true } as never);
});

afterEach(() => {
  window.location.hash = "";
  cleanup();
  vi.restoreAllMocks();
});

async function openRecordStep() {
  render(<LiveManagerView />);
  await screen.findByLabelText("연결된 기기");
  fireEvent.click((await screen.findAllByRole("tab", { name: /녹화/ }))[0]);
}

describe("operating two devices together", () => {
  it("sends one press to both devices and asks for help only where it was missed", async () => {
    const mirror = vi.spyOn(api, "mirrorDeviceInput")
      .mockResolvedValueOnce({ serial: TAB, ok: true, action: {}, targets: [sent(PAD)] })
      .mockResolvedValueOnce({ serial: TAB, ok: true, action: {}, targets: [waiting(PAD)] });
    const single = vi.spyOn(api, "sendDeviceInput").mockResolvedValue({ serial: PAD, ok: true, action: {} });
    await openRecordStep();

    fireEvent.click(await screen.findByRole("button", { name: "2대 함께 조작하기" }));
    expect(await screen.findByAltText("iPad 화면")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "홈" }));
    expect(await screen.findByText("기기 2대에서 함께 눌렀어요.")).toBeVisible();
    expect(mirror).toHaveBeenCalledWith(TAB, [PAD], { kind: "keyevent", keycode: "HOME" });
    expect(screen.queryByRole("alert")).toBeNull();

    fireEvent.click(screen.getByRole("button", { name: "홈" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("같은 버튼을 찾지 못했어요");
    // The missed press is done on that device alone; pressing it everywhere would repeat it.
    fireEvent.click(screen.getByRole("button", { name: "이 기기에서 누르기" }));
    fireEvent.click(await screen.findByRole("button", { name: "홈" }));
    await waitFor(() => expect(single).toHaveBeenCalledWith(PAD, { kind: "keyevent", keycode: "HOME" }));
    expect(mirror).toHaveBeenCalledTimes(2);
    await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());
  });

  it("is not offered with a single device", async () => {
    vi.spyOn(api, "listDevices").mockResolvedValue({ ...devices, devices: devices.devices.slice(0, 1) });
    await openRecordStep();
    expect(await screen.findByRole("button", { name: "● 녹화 시작" })).toBeVisible();
    expect(screen.queryByText(/함께/)).toBeNull();
  });
});

describe("recording two devices together", () => {
  it("records both, lets the waiting device catch up or skip, and stops them as one", async () => {
    const start = vi.spyOn(api, "startRecording").mockResolvedValue(
      recording("main", TAB, { linked: [{ recording_id: "other", serial: PAD }], linked_recordings: [recording("other", PAD)] }),
    );
    const act = vi.spyOn(api, "recordAction")
      .mockResolvedValueOnce({ ...step(1), linked: [{ ...sent(PAD), status: "recorded", recording_id: "other", step: step(1) }], waiting: [] })
      .mockResolvedValueOnce({ ...step(2), linked: [{ ...waiting(PAD), recording_id: "other", step: null }], waiting: [{ recording_id: "other", serial: PAD }] })
      .mockResolvedValueOnce({ ...step(2), linked: [], waiting: [] })
      .mockResolvedValueOnce({ ...step(3), linked: [{ ...waiting(TAB), recording_id: "main", step: null }], waiting: [{ recording_id: "main", serial: TAB }] });
    const skip = vi.spyOn(api, "skipRecordingStep").mockResolvedValue({ recording_id: "main", waiting: [] });
    const stop = vi.spyOn(api, "stopRecording").mockResolvedValue(
      recording("main", TAB, { status: "completed", steps: [step(1), step(2)], linked: [{ recording_id: "other", serial: PAD }] }),
    );
    await openRecordStep();

    fireEvent.click(await screen.findByRole("checkbox", { name: "기기 2대를 함께 녹화하기" }));
    // An iPad does not tell which app is open; the last recording on it does.
    expect(await screen.findByLabelText("iPad에서 여는 앱")).toHaveValue("com.game.ios");
    fireEvent.click(screen.getByRole("button", { name: "● 녹화 시작" }));
    await waitFor(() => expect(start).toHaveBeenCalledWith(expect.objectContaining({
      serial: TAB, platform: "android", linked: [{ serial: PAD, platform: "ios", package_name: "com.game.ios" }],
    })));

    fireEvent.click(await screen.findByRole("button", { name: "홈" }));
    expect(await screen.findByText("기기 2대에 스텝 #1을 기록했어요.")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "홈" }));
    expect(await screen.findByRole("alert")).toBeVisible();

    fireEvent.click(screen.getByRole("button", { name: "이 기기에서 누르기" }));
    fireEvent.click(await screen.findByRole("button", { name: "홈" }));
    await waitFor(() => expect(act).toHaveBeenLastCalledWith("other", { kind: "keyevent", keycode: "HOME" }));
    await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());

    // The iPad leads now, and the tablet does not need this step.
    fireEvent.click(await screen.findByRole("button", { name: "홈" }));
    fireEvent.click(await screen.findByRole("button", { name: "이 기기는 건너뛰기" }));
    await waitFor(() => expect(skip).toHaveBeenCalledWith("main"));
    await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());

    fireEvent.click(screen.getAllByRole("button", { name: "■ 녹화 끝내기" })[0]);
    await waitFor(() => expect(stop).toHaveBeenCalledWith("main"));
    expect(await screen.findByText(/기기 2대의 화면이 시나리오 하나에/)).toBeVisible();
  });
});

describe("recording together when something changes", () => {
  async function record() {
    vi.spyOn(api, "startRecording").mockResolvedValue(
      recording("main", TAB, { linked: [{ recording_id: "other", serial: PAD }], linked_recordings: [recording("other", PAD)] }),
    );
    await openRecordStep();
    fireEvent.click(await screen.findByRole("checkbox", { name: "기기 2대를 함께 녹화하기" }));
    fireEvent.click(await screen.findByRole("button", { name: "● 녹화 시작" }));
    await screen.findAllByRole("button", { name: "■ 녹화 끝내기" });
  }

  it("records the app on screen, not a default one", async () => {
    vi.mocked(api.listDevicePackages).mockResolvedValue({ packages: ["com.qavisual.startapquest", "com.game"], foreground_package: null });
    await openRecordStep();
    await waitFor(() => expect(screen.getByLabelText(/설치된 앱/, { selector: "input" })).toHaveValue("com.qavisual.startapquest"));
    // The game was opened after the page was loaded.
    vi.mocked(api.listDevicePackages).mockResolvedValue({ packages: ["com.qavisual.startapquest", "com.game"], foreground_package: "com.game" });
    const start = vi.spyOn(api, "startRecording").mockResolvedValue(recording("main", TAB));
    fireEvent.click(screen.getByRole("button", { name: "● 녹화 시작" }));
    await waitFor(() => expect(start).toHaveBeenCalledWith(expect.objectContaining({ package_name: "com.game" })));
  });

  it("shows which device is still waiting when the server refuses the next press", async () => {
    vi.spyOn(api, "recordAction").mockRejectedValue(
      new ApiError(409, "LINKED_DEVICE_WAITING", "waiting", [{ field: "serial", reason: PAD }]),
    );
    await record();
    fireEvent.click(await screen.findByRole("button", { name: "홈" }));
    expect(await screen.findByRole("button", { name: "이 기기는 건너뛰기" })).toBeVisible();
    expect(screen.getByText(/노란 칸에 표시된 기기에서 먼저/)).toBeVisible();
  });

  it("keeps an unplugged recorded device in the list", async () => {
    await record();
    vi.mocked(api.listDevices).mockResolvedValue({ ...devices, devices: devices.devices.filter(d => d.serial !== PAD) });
    fireEvent.click(screen.getAllByRole("button", { name: /기기.*새로고침|다시 찾기/, hidden: true })[0]);
    await waitFor(() => expect(screen.getByAltText(`${PAD} 화면`)).toBeInTheDocument());
  });
});

const versions: ScenarioDevice[] = [
  { platform: "android", app_id: "com.game", screen_size: { width: 3040, height: 1904 } },
  { platform: "ios", app_id: "com.game.ios", screen_size: { width: 2224, height: 1668 } },
  { platform: "android", app_id: "com.game", screen_size: { width: 1080, height: 2400 } },
];

describe("a scenario with one version per device", () => {
  it("picks the version like the backend: platform, then screen shape", () => {
    expect(versionIndexFor(versions, { platform: "ios", screenSize: null })).toBe(1);
    expect(versionIndexFor(versions, { platform: "android", screenSize: { width: 1920, height: 1200 } })).toBe(0);
    expect(versionIndexFor(versions, { platform: "android", screenSize: { width: 1440, height: 3200 } })).toBe(2);
  });

  it("opens each device's own app", () => {
    const item = { app_id: "com.game", devices: versions } as ScenarioListItem;
    expect(recordedAppFor(item, "ios")).toBe("com.game.ios");
    expect(recordedAppFor({ app_id: "com.only" }, "ios")).toBe("com.only");
    expect(targetAppLabel({ packageName: "com.game.ios", chosen: false }, [item], "ios")).toBe("com.game.ios");
  });

  const anchor = (x: number) => `
- name: home
  anchors:
  - name: a
    region: {x: ${x}, y: 1, width: 5, height: 5}`;
  const doc = `name: buy
platform: android
reference_resolution: {width: 3040, height: 1904}
states:${anchor(10)}
steps: []
variants:
- platform: ios
  reference_resolution: {width: 2224, height: 1668}
  states:${anchor(77).replaceAll("\n", "\n  ")}
  steps: []
`;

  it("draws only the areas of the device on screen", () => {
    const x = (platform: "android" | "ios") => parseScenarioOverlays(doc, "yaml", { platform, screenSize: null }).map(o => o.region?.x);
    expect(x("android")).toEqual([10]);
    expect(x("ios")).toEqual([77]);
  });

  it("refuses an area drawn on another device's screen", () => {
    expect(() => assertMainDevice(doc, "yaml", { platform: "android", screenSize: null })).not.toThrow();
    expect(() => assertMainDevice(doc, "yaml", { platform: "ios", screenSize: null })).toThrow(/먼저 녹화한 기기\(Android 3040×1904\)/);
  });
});
