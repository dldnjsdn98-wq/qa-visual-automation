"use client";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { api } from "../../lib/api";
import {
  decodeStreamFrame,
  FRAME_H264_CONFIG,
  FRAME_H264_DELTA,
  FRAME_H264_KEY,
  FRAME_JPEG,
  type DecodedStreamFrame,
} from "../../lib/device-stream-protocol";
import type { DevicePlatform, DeviceStreamCodec, DeviceStreamProfile } from "../../lib/types";

export interface StreamSubscriptionSpec {
  serial: string;
  platform?: DevicePlatform;
  profile: DeviceStreamProfile;
}

export type DeviceStreamPhase = "idle" | "connecting" | "live" | "fallback";

export interface DeviceStreamState {
  phase: DeviceStreamPhase;
  codec: DeviceStreamCodec | null;
  width: number;
  height: number;
  fps: number;
  reason: string | null;
}

export interface StreamFrameMeta {
  /** True when replaying a cached H.264 keyframe after subsequent delta frames have already arrived. */
  staleKeyReplay?: boolean;
}

export type StreamFrameListener = (frame: DecodedStreamFrame, meta?: StreamFrameMeta) => void;

export interface DeviceStreamHubHandle {
  wsConnected: boolean;
  states: Readonly<Record<string, DeviceStreamState>>;
  subscribeFrames: (serial: string, listener: StreamFrameListener) => () => void;
  markFallback: (serial: string, reason: string) => void;
}

const INITIAL_RECONNECT_MS = 1000;
const MAX_RECONNECT_MS = 8000;
const FPS_WINDOW_MS = 1000;

/**
 * Multiplexes 1..N real-time device streams over a single WebSocket (`/api/v1/devices/ws/stream`).
 * Binary frames are dispatched directly to per-serial canvas listeners without triggering 30fps
 * React re-renders; the last H.264 config & keyframe per serial are cached so newly mounted
 * `<LiveStreamCanvas>` instances configure immediately even if config arrived right after `stream_ready` (H3).
 */
export function useDeviceStreamHub(
  subscriptions: readonly StreamSubscriptionSpec[],
  enabled: boolean,
): DeviceStreamHubHandle {
  const [wsConnected, setWsConnected] = useState(false);
  const [states, setStates] = useState<Record<string, DeviceStreamState>>({});

  const wsRef = useRef<WebSocket | null>(null);
  const listenersRef = useRef<Map<string, Set<StreamFrameListener>>>(new Map());
  const frameCountsRef = useRef<Map<string, number>>(new Map());
  const cachedConfigRef = useRef<Map<string, DecodedStreamFrame>>(new Map());
  const cachedKeyRef = useRef<Map<string, DecodedStreamFrame>>(new Map());
  const cachedKeyStaleRef = useRef<Map<string, boolean>>(new Map());
  const subsRef = useRef<readonly StreamSubscriptionSpec[]>(subscriptions);
  subsRef.current = subscriptions;

  const activeSentRef = useRef<Map<string, StreamSubscriptionSpec>>(new Map());
  const hiddenRef = useRef<boolean>(typeof document !== "undefined" && document.hidden);

  const subKey = useMemo(
    () => subscriptions.map(s => `${s.serial}:${s.platform ?? ""}:${s.profile}`).join("|"),
    [subscriptions],
  );

  const clearCachedFrames = useCallback((serial?: string) => {
    if (serial) {
      cachedConfigRef.current.delete(serial);
      cachedKeyRef.current.delete(serial);
      cachedKeyStaleRef.current.delete(serial);
      frameCountsRef.current.delete(serial);
    } else {
      cachedConfigRef.current.clear();
      cachedKeyRef.current.clear();
      cachedKeyStaleRef.current.clear();
      frameCountsRef.current.clear();
    }
  }, []);

  const subscribeFrames = useCallback((serial: string, listener: StreamFrameListener) => {
    let set = listenersRef.current.get(serial);
    if (!set) {
      set = new Set();
      listenersRef.current.set(serial, set);
    }
    set.add(listener);
    // Synchronously replay cached SPS/PPS config + last keyframe so late-mounting canvases decode immediately (H3).
    // When delta frames have already passed since cachedKeyRef, mark staleKeyReplay so the decoder paints the
    // cached keyframe as a still preview but keeps waiting for the next live keyframe before decoding deltas.
    const cfg = cachedConfigRef.current.get(serial);
    if (cfg) listener(cfg);
    const key = cachedKeyRef.current.get(serial);
    if (key) {
      const stale = cachedKeyStaleRef.current.get(serial) === true;
      listener(key, stale ? { staleKeyReplay: true } : undefined);
    }
    return () => {
      const current = listenersRef.current.get(serial);
      if (!current) return;
      current.delete(listener);
      if (current.size === 0) listenersRef.current.delete(serial);
    };
  }, []);

  const markFallback = useCallback((serial: string, reason: string) => {
    clearCachedFrames(serial);
    setStates(prev => {
      const cur = prev[serial];
      if (cur?.phase === "fallback" && cur.reason === reason) return prev;
      return {
        ...prev,
        [serial]: {
          phase: "fallback",
          codec: cur?.codec ?? null,
          width: cur?.width ?? 0,
          height: cur?.height ?? 0,
          fps: 0,
          reason,
        },
      };
    });
    const ws = wsRef.current;
    if (ws && ws.readyState === WebSocket.OPEN && activeSentRef.current.has(serial)) {
      activeSentRef.current.delete(serial);
      ws.send(JSON.stringify({ op: "unsubscribe", serial }));
    }
  }, [clearCachedFrames]);

  const syncSubscriptions = useCallback(() => {
    const ws = wsRef.current;
    if (!ws || ws.readyState !== WebSocket.OPEN) return;

    const desired = new Map<string, StreamSubscriptionSpec>();
    if (!hiddenRef.current) {
      for (const item of subsRef.current) desired.set(item.serial, item);
    }

    const removed: string[] = [];
    for (const [serial] of activeSentRef.current) {
      if (!desired.has(serial)) {
        ws.send(JSON.stringify({ op: "unsubscribe", serial }));
        activeSentRef.current.delete(serial);
        clearCachedFrames(serial);
        removed.push(serial);
      }
    }
    if (removed.length > 0) {
      setStates(prev => {
        let changed = false;
        const next = { ...prev };
        for (const s of removed) {
          if (s in next) {
            delete next[s];
            changed = true;
          }
        }
        return changed ? next : prev;
      });
    }

    for (const [serial, spec] of desired) {
      const prev = activeSentRef.current.get(serial);
      if (!prev) {
        ws.send(JSON.stringify({
          op: "subscribe",
          serial: spec.serial,
          platform: spec.platform,
          profile: spec.profile,
        }));
        activeSentRef.current.set(serial, spec);
        setStates(curr => ({
          ...curr,
          [serial]: curr[serial]?.phase === "live"
            ? curr[serial]!
            : { phase: "connecting", codec: null, width: 0, height: 0, fps: 0, reason: null },
        }));
      } else if (prev.profile !== spec.profile) {
        clearCachedFrames(serial);
        ws.send(JSON.stringify({
          op: "set_profile",
          serial: spec.serial,
          platform: spec.platform,
          profile: spec.profile,
        }));
        activeSentRef.current.set(serial, spec);
      }
    }
  }, [clearCachedFrames]);

  useEffect(() => {
    if (!enabled) return;
    syncSubscriptions();
  }, [enabled, subKey, syncSubscriptions]);

  // 1Hz FPS flush (also decays live streams to 0 fps when stalled).
  useEffect(() => {
    if (!enabled) return;
    const timer = setInterval(() => {
      const snapshot = new Map(frameCountsRef.current);
      frameCountsRef.current.clear();
      setStates(prev => {
        let changed = false;
        const next: Record<string, DeviceStreamState> = { ...prev };
        for (const [serial, cur] of Object.entries(next)) {
          if (cur.phase !== "live") continue;
          const count = snapshot.get(serial) ?? 0;
          if (cur.fps !== count) {
            next[serial] = { ...cur, fps: count };
            changed = true;
          }
        }
        return changed ? next : prev;
      });
    }, FPS_WINDOW_MS);
    return () => clearInterval(timer);
  }, [enabled]);

  // WebSocket lifecycle with exponential backoff & tab-visibility pause/resume.
  useEffect(() => {
    if (!enabled || subscriptions.length === 0) {
      setWsConnected(false);
      setStates({});
      activeSentRef.current.clear();
      clearCachedFrames();
      return;
    }
    const WsCtor = typeof globalThis.WebSocket === "function" ? globalThis.WebSocket : undefined;
    if (!WsCtor) {
      const fb: Record<string, DeviceStreamState> = {};
      for (const s of subscriptions) {
        fb[s.serial] = { phase: "fallback", codec: null, width: 0, height: 0, fps: 0, reason: "websocket_unavailable" };
      }
      setStates(fb);
      return;
    }

    let disposed = false;
    let reconnectDelay = INITIAL_RECONNECT_MS;
    let reconnectTimer: ReturnType<typeof setTimeout> | undefined;

    const scheduleReconnect = () => {
      if (disposed) return;
      reconnectTimer = setTimeout(() => {
        reconnectDelay = Math.min(MAX_RECONNECT_MS, reconnectDelay * 2);
        connect();
      }, reconnectDelay);
    };

    const connect = () => {
      if (disposed) return;
      let ws: WebSocket;
      try {
        ws = new WsCtor(api.deviceStreamWsUrl());
      } catch {
        setWsConnected(false);
        scheduleReconnect();
        return;
      }
      ws.binaryType = "arraybuffer";
      wsRef.current = ws;

      ws.onopen = () => {
        if (disposed || wsRef.current !== ws) {
          ws.close();
          return;
        }
        reconnectDelay = INITIAL_RECONNECT_MS;
        activeSentRef.current.clear();
        clearCachedFrames();
        setWsConnected(true);
        syncSubscriptions();
      };

      ws.onmessage = event => {
        if (disposed || wsRef.current !== ws) return;
        if (typeof event.data === "string") {
          let msg: Record<string, unknown>;
          try {
            msg = JSON.parse(event.data) as Record<string, unknown>;
          } catch {
            return;
          }
          const serial = typeof msg.serial === "string" ? msg.serial : "";
          if (!serial) return;
          if (msg.type === "stream_ready") {
            const codec = msg.codec === "h264" || msg.codec === "jpeg" ? msg.codec : null;
            setStates(prev => ({
              ...prev,
              [serial]: {
                phase: "live",
                codec,
                width: typeof msg.width === "number" ? msg.width : (prev[serial]?.width ?? 0),
                height: typeof msg.height === "number" ? msg.height : (prev[serial]?.height ?? 0),
                fps: prev[serial]?.fps ?? 0,
                reason: null,
              },
            }));
          } else if (msg.type === "stream_fallback" || msg.type === "stream_error") {
            const activeSpec = activeSentRef.current.get(serial);
            if (msg.type === "stream_fallback" && typeof msg.profile === "string" && activeSpec && activeSpec.profile !== msg.profile) {
              return;
            }
            activeSentRef.current.delete(serial);
            clearCachedFrames(serial);
            setStates(prev => ({
              ...prev,
              [serial]: {
                phase: "fallback",
                codec: null,
                width: 0,
                height: 0,
                fps: 0,
                reason: typeof msg.reason === "string"
                  ? msg.reason
                  : (typeof msg.code === "string" ? msg.code : "stream_unavailable"),
              },
            }));
          }
          return;
        }

        const handleBinary = (buf: ArrayBuffer) => {
          if (disposed || wsRef.current !== ws) return;
          const decoded = decodeStreamFrame(buf);
          if (!decoded) return;
          if (decoded.kind === FRAME_H264_CONFIG) {
            cachedConfigRef.current.set(decoded.serial, decoded);
          } else if (decoded.kind === FRAME_H264_KEY || decoded.kind === FRAME_JPEG) {
            cachedKeyRef.current.set(decoded.serial, decoded);
            cachedKeyStaleRef.current.set(decoded.serial, false);
          } else if (decoded.kind === FRAME_H264_DELTA) {
            cachedKeyStaleRef.current.set(decoded.serial, true);
          }
          frameCountsRef.current.set(decoded.serial, (frameCountsRef.current.get(decoded.serial) ?? 0) + 1);
          const targets = listenersRef.current.get(decoded.serial);
          if (targets) {
            for (const fn of targets) fn(decoded);
          }
        };

        if (event.data instanceof ArrayBuffer) {
          handleBinary(event.data);
        } else if (typeof Blob !== "undefined" && event.data instanceof Blob) {
          void event.data.arrayBuffer().then(handleBinary);
        }
      };

      ws.onerror = () => {
        // Error precedes close; onclose handles fallback + reconnect.
      };

      ws.onclose = () => {
        // Ignore stale socket closes so an old socket never clobbers the active connection (M5).
        if (wsRef.current !== ws) return;
        wsRef.current = null;
        activeSentRef.current.clear();
        clearCachedFrames();
        setWsConnected(false);
        if (disposed) return;
        setStates(prev => {
          const next: Record<string, DeviceStreamState> = {};
          for (const s of subsRef.current) {
            next[s.serial] = {
              phase: "fallback",
              codec: prev[s.serial]?.codec ?? null,
              width: prev[s.serial]?.width ?? 0,
              height: prev[s.serial]?.height ?? 0,
              fps: 0,
              reason: "ws_disconnected",
            };
          }
          return next;
        });
        scheduleReconnect();
      };
    };

    const onVisibility = () => {
      hiddenRef.current = typeof document !== "undefined" && document.hidden;
      syncSubscriptions();
    };
    if (typeof document !== "undefined") {
      document.addEventListener("visibilitychange", onVisibility);
    }

    connect();

    return () => {
      disposed = true;
      if (reconnectTimer !== undefined) clearTimeout(reconnectTimer);
      if (typeof document !== "undefined") {
        document.removeEventListener("visibilitychange", onVisibility);
      }
      const ws = wsRef.current;
      wsRef.current = null;
      activeSentRef.current.clear();
      clearCachedFrames();
      if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) {
        ws.close();
      }
    };
  }, [enabled, subscriptions.length > 0, syncSubscriptions, clearCachedFrames]);

  return { wsConnected, states, subscribeFrames, markFallback };
}
