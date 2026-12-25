import { act, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DeviceScreenWall } from "../components/live/device-screen-wall";
import { LiveStreamCanvas } from "../components/live/live-stream-canvas";
import { api } from "../lib/api";
import {
  decodeStreamFrame,
  FRAME_H264_CONFIG,
  FRAME_H264_DELTA,
  FRAME_H264_KEY,
  FRAME_JPEG,
  parseH264AvcCodecString,
  type DecodedStreamFrame,
} from "../lib/device-stream-protocol";
import type { DeviceInfo } from "../lib/types";

function packFrame(kind: number, serial: string, width: number, height: number, payload: Uint8Array): ArrayBuffer {
  const serialBytes = new TextEncoder().encode(serial);
  const out = new Uint8Array(2 + serialBytes.length + 4 + payload.length);
  out[0] = kind;
  out[1] = serialBytes.length;
  out.set(serialBytes, 2);
  const view = new DataView(out.buffer);
  view.setUint16(2 + serialBytes.length, width, false);
  view.setUint16(4 + serialBytes.length, height, false);
  out.set(payload, 6 + serialBytes.length);
  return out.buffer;
}

class FakeWebSocket {
  static OPEN = 1;
  static CONNECTING = 0;
  static CLOSED = 3;
  static instances: FakeWebSocket[] = [];

  readyState = FakeWebSocket.CONNECTING;
  binaryType = "blob";
  sent: string[] = [];
  onopen: (() => void) | null = null;
  onmessage: ((ev: { data: string | ArrayBuffer }) => void) | null = null;
  onerror: (() => void) | null = null;
  onclose: (() => void) | null = null;

  constructor(public url: string) {
    FakeWebSocket.instances.push(this);
  }

  send(data: string) {
    this.sent.push(data);
  }

  close() {
    this.readyState = FakeWebSocket.CLOSED;
    this.onclose?.();
  }

  emitOpen() {
    this.readyState = FakeWebSocket.OPEN;
    this.onopen?.();
  }

  emitJson(obj: unknown) {
    this.onmessage?.({ data: JSON.stringify(obj) });
  }

  emitBinary(buf: ArrayBuffer) {
    this.onmessage?.({ data: buf });
  }
}

afterEach(() => {
  FakeWebSocket.instances = [];
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

describe("Stage 2 Real-Time Streaming (WebSocket + WebCodecs + WDA MJPEG)", () => {
  it("decodes binary frames, parses H.264 SPS codec strings, and builds ws:// URL", () => {
    const payload = new Uint8Array([0x00, 0x00, 0x00, 0x01, 0x67, 0x64, 0x00, 0x28, 0xac]);
    expect(parseH264AvcCodecString(payload)).toBe("avc1.640028");
    expect(parseH264AvcCodecString(new Uint8Array([1, 2, 3]))).toBe("avc1.42E01E");

    const buf = packFrame(FRAME_H264_CONFIG, "AOS-01", 1080, 2400, payload);
    const decoded = decodeStreamFrame(buf);
    expect(decoded).not.toBeNull();
    expect(decoded!.kind).toBe(FRAME_H264_CONFIG);
    expect(decoded!.serial).toBe("AOS-01");
    expect(decoded!.width).toBe(1080);
    expect(decoded!.height).toBe(2400);
    expect(Array.from(decoded!.payload)).toEqual(Array.from(payload));

    expect(api.deviceStreamWsUrl()).toMatch(/^ws:\/\/.+\/api\/v1\/devices\/ws\/stream$/);
  });

  it("multiplexes wall subscriptions over 1 WebSocket, upgrades ready tiles to canvas, and falls back unavailable tiles to Stage 1 JPEG", () => {
    vi.stubGlobal("WebSocket", FakeWebSocket);
    const devices: DeviceInfo[] = [
      { serial: "AOS-01", state: "device", model: "Galaxy S24", platform: "android" },
      { serial: "IOS-01", state: "device", model: "iPhone 15", platform: "ios" },
    ];

    render(
      <DeviceScreenWall
        devices={devices}
        selectedSerial="AOS-01"
        onFocusDevice={vi.fn()}
        onSwitchToSingle={vi.fn()}
      />,
    );

    expect(FakeWebSocket.instances).toHaveLength(1);
    const ws = FakeWebSocket.instances[0]!;
    act(() => ws.emitOpen());

    const commands = ws.sent.map(s => JSON.parse(s));
    expect(commands).toEqual([
      { op: "subscribe", serial: "AOS-01", platform: "android", profile: "wall" },
      { op: "subscribe", serial: "IOS-01", platform: "ios", profile: "wall" },
    ]);

    // IOS-01 goes live (WDA MJPEG), AOS-01 falls back (scrcpy missing).
    act(() => {
      ws.emitJson({ type: "stream_ready", serial: "IOS-01", codec: "jpeg", width: 480, height: 960 });
      ws.emitJson({ type: "stream_fallback", serial: "AOS-01", reason: "scrcpy_server_unavailable" });
    });

    const tiles = screen.getAllByRole("listitem");
    // AOS-01 stays cleanly on Stage 1 JPEG <img>.
    expect(within(tiles[0]!).getByRole("img")).toBeInTheDocument();
    // IOS-01 upgrades to live canvas with LIVE · WDA badge.
    expect(within(tiles[1]!).getByText(/LIVE · WDA/)).toBeInTheDocument();
    expect(within(tiles[1]!).getByLabelText("iPhone 15 (IOS-01) 실시간 스트림")).toBeInTheDocument();

    // Hiding tab unsubscribes remaining live streams; returning re-subscribes.
    ws.sent = [];
    Object.defineProperty(document, "hidden", { value: true, configurable: true });
    act(() => { document.dispatchEvent(new Event("visibilitychange")); });
    expect(ws.sent.map(s => JSON.parse(s))).toEqual([{ op: "unsubscribe", serial: "IOS-01" }]);

    ws.sent = [];
    Object.defineProperty(document, "hidden", { value: false, configurable: true });
    act(() => { document.dispatchEvent(new Event("visibilitychange")); });
    expect(ws.sent.map(s => JSON.parse(s)).map(c => c.op)).toEqual(["subscribe", "subscribe"]);

    // Toggling off real-time stream switches IOS-01 cleanly back to Stage 1 JPEG <img>.
    fireEvent.click(screen.getByRole("button", { name: "● 실시간 스트림 (WS)" }));
    expect(within(tiles[1]!).getByRole("img")).toBeInTheDocument();
  });

  it("decodes H.264 Annex-B config+key+delta via WebCodecs VideoDecoder and ignores pre-keyframe deltas", () => {
    const configured: Array<Record<string, unknown>> = [];
    const decodedChunks: Array<{ type: string; size: number }> = [];
    let closed = false;

    class FakeEncodedVideoChunk {
      type: string;
      data: Uint8Array;
      constructor(init: { type: string; timestamp: number; data: Uint8Array }) {
        this.type = init.type;
        this.data = init.data;
      }
    }
    class FakeVideoDecoder {
      state = "unconfigured";
      constructor(private init: { output: (frame: { displayWidth: number; displayHeight: number; close: () => void }) => void }) {}
      configure(cfg: Record<string, unknown>) {
        configured.push(cfg);
        this.state = "configured";
      }
      decode(chunk: FakeEncodedVideoChunk) {
        decodedChunks.push({ type: chunk.type, size: chunk.data.byteLength });
        this.init.output({ displayWidth: 480, displayHeight: 960, close: vi.fn() });
      }
      close() {
        closed = true;
        this.state = "closed";
      }
    }

    vi.stubGlobal("VideoDecoder", FakeVideoDecoder);
    vi.stubGlobal("EncodedVideoChunk", FakeEncodedVideoChunk);
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue({
      drawImage: vi.fn(),
    } as unknown as CanvasRenderingContext2D);

    let pushFrame: ((f: DecodedStreamFrame) => void) | null = null;
    const subscribeFrames = (_serial: string, listener: (f: DecodedStreamFrame) => void) => {
      pushFrame = listener;
      return () => { pushFrame = null; };
    };
    const onDimensions = vi.fn();

    const { unmount } = render(
      <LiveStreamCanvas serial="AOS-01" subscribeFrames={subscribeFrames} onDimensions={onDimensions} />,
    );

    const sps = new Uint8Array([0, 0, 0, 1, 0x67, 0x64, 0x00, 0x28]);
    const idr = new Uint8Array([0, 0, 0, 1, 0x65, 1, 2, 3]);
    const delta = new Uint8Array([0, 0, 0, 1, 0x41, 4, 5]);

    pushFrame!({ kind: FRAME_H264_CONFIG, serial: "AOS-01", width: 480, height: 960, payload: sps });
    // Pre-keyframe delta must be skipped.
    pushFrame!({ kind: FRAME_H264_DELTA, serial: "AOS-01", width: 480, height: 960, payload: delta });
    expect(decodedChunks).toHaveLength(0);

    // Keyframe prepends SPS/PPS config bytes; subsequent delta decodes normally.
    pushFrame!({ kind: FRAME_H264_KEY, serial: "AOS-01", width: 480, height: 960, payload: idr });
    pushFrame!({ kind: FRAME_H264_DELTA, serial: "AOS-01", width: 480, height: 960, payload: delta });

    expect(configured).toEqual([{ codec: "avc1.640028", optimizeForLatency: true }]);
    expect(decodedChunks).toEqual([
      { type: "key", size: sps.length + idr.length },
      { type: "delta", size: delta.length },
    ]);
    expect(onDimensions).toHaveBeenCalledWith(480, 960);

    unmount();
    expect(closed).toBe(true);
  });

  it("reports webcodecs_unavailable when H.264 arrives on a browser without VideoDecoder", () => {
    vi.stubGlobal("VideoDecoder", undefined);
    let pushFrame: ((f: DecodedStreamFrame) => void) | null = null;
    const onUnsupported = vi.fn();
    render(
      <LiveStreamCanvas
        serial="AOS-01"
        subscribeFrames={(_s, fn) => { pushFrame = fn; return () => {}; }}
        onCodecUnsupported={onUnsupported}
      />,
    );

    pushFrame!({ kind: FRAME_H264_CONFIG, serial: "AOS-01", width: 480, height: 960, payload: new Uint8Array([0, 0, 0, 1, 0x67, 0x42, 0x00, 0x1f]) });
    expect(onUnsupported).toHaveBeenCalledWith("webcodecs_unavailable");
  });

  it("ignores JPEG frame decoding when frozen=true", () => {
    const createBitmap = vi.fn();
    vi.stubGlobal("createImageBitmap", createBitmap);
    let pushFrame: ((f: DecodedStreamFrame) => void) | null = null;
    render(
      <LiveStreamCanvas
        serial="IOS-01"
        frozen={true}
        subscribeFrames={(_s, fn) => { pushFrame = fn; return () => {}; }}
      />,
    );

    pushFrame!({ kind: FRAME_JPEG, serial: "IOS-01", width: 480, height: 960, payload: new Uint8Array([0xff, 0xd8, 0xff, 0xd9]) });
    expect(createBitmap).not.toHaveBeenCalled();
  });

  it("caches H.264 config & keyframe in the hub so LiveStreamCanvas configures even when mounted after frames arrive (H3)", () => {
    vi.stubGlobal("WebSocket", FakeWebSocket);
    const configured: Array<Record<string, unknown>> = [];
    const decodedCount = { value: 0 };

    class FakeEncodedVideoChunk {
      constructor(public init: { type: string; timestamp: number; data: Uint8Array }) {}
    }
    class FakeVideoDecoder {
      state = "unconfigured";
      constructor(private init: { output: (f: { displayWidth: number; displayHeight: number; close: () => void }) => void }) {}
      configure(cfg: Record<string, unknown>) {
        configured.push(cfg);
        this.state = "configured";
      }
      decode() {
        decodedCount.value += 1;
        this.init.output({ displayWidth: 480, displayHeight: 960, close: vi.fn() });
      }
      close() {
        this.state = "closed";
      }
    }
    vi.stubGlobal("VideoDecoder", FakeVideoDecoder);
    vi.stubGlobal("EncodedVideoChunk", FakeEncodedVideoChunk);
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue({
      drawImage: vi.fn(),
    } as unknown as CanvasRenderingContext2D);

    const devices: DeviceInfo[] = [
      { serial: "AOS-H3", state: "device", model: "Galaxy S24", platform: "android" },
    ];
    render(
      <DeviceScreenWall
        devices={devices}
        selectedSerial="AOS-H3"
        onFocusDevice={vi.fn()}
        onSwitchToSingle={vi.fn()}
      />,
    );

    const ws = FakeWebSocket.instances[0]!;
    const sps = new Uint8Array([0, 0, 0, 1, 0x67, 0x64, 0x00, 0x28]);
    const idr = new Uint8Array([0, 0, 0, 1, 0x65, 1, 2, 3]);

    // Server sends stream_ready + CONFIG + KEY in the same tick BEFORE LiveStreamCanvas mounts!
    act(() => {
      ws.emitOpen();
      ws.emitJson({ type: "stream_ready", serial: "AOS-H3", codec: "h264", width: 480, height: 960 });
      ws.emitBinary(packFrame(FRAME_H264_CONFIG, "AOS-H3", 480, 960, sps));
      ws.emitBinary(packFrame(FRAME_H264_KEY, "AOS-H3", 480, 960, idr));
    });

    // LiveStreamCanvas mounted after stream_ready must still have received cached config + keyframe!
    expect(configured).toEqual([{ codec: "avc1.640028", optimizeForLatency: true }]);
    expect(decodedCount.value).toBe(1);
  });
});
