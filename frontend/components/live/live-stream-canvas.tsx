"use client";
import { useEffect, useRef } from "react";
import {
  concatBytes,
  FRAME_H264_CONFIG,
  FRAME_H264_DELTA,
  FRAME_H264_KEY,
  FRAME_JPEG,
  isWebCodecsH264Supported,
  parseH264AvcCodecString,
  type DecodedStreamFrame,
} from "../../lib/device-stream-protocol";
import type { StreamFrameListener, StreamFrameMeta } from "./use-device-stream-hub";

const MAX_DECODER_RECOVERY_ATTEMPTS = 2;
const MAX_DECODE_QUEUE_SIZE = 3;

export interface LiveStreamCanvasProps {
  serial: string;
  subscribeFrames: (serial: string, listener: StreamFrameListener) => () => void;
  /** When true, holds the last rendered frame steady (e.g., for pixel-accurate ROI selection). */
  frozen?: boolean;
  /** Called if a stream delivers H.264 but this browser cannot decode it (or recovery is exhausted). */
  onCodecUnsupported?: (reason: string) => void;
  /** Called when the natural video dimensions change. */
  onDimensions?: (width: number, height: number) => void;
  className?: string;
  ariaLabel?: string;
}

/**
 * Dual-codec zero-flicker live video canvas:
 * - JPEG frames (iOS WDA MJPEG): `createImageBitmap` -> 2D canvas draw, dropping overlapping frames.
 * - H.264 Annex-B NAL packets (Android scrcpy): hardware-accelerated WebCodecs `VideoDecoder` with
 *   bounded transient error recovery and `decodeQueueSize` backpressure protection.
 */
export function LiveStreamCanvas({
  serial,
  subscribeFrames,
  frozen = false,
  onCodecUnsupported,
  onDimensions,
  className = "live-stream-canvas",
  ariaLabel,
}: LiveStreamCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const frozenRef = useRef(frozen);
  frozenRef.current = frozen;
  const onUnsupportedRef = useRef(onCodecUnsupported);
  const onDimensionsRef = useRef(onDimensions);
  useEffect(() => {
    onUnsupportedRef.current = onCodecUnsupported;
    onDimensionsRef.current = onDimensions;
  });

  useEffect(() => {
    let disposed = false;
    let jpegBusy = false;
    let decoder: VideoDecoder | null = null;
    let h264Config: Uint8Array | null = null;
    let h264Configured = false;
    let h264NeedsKey = true;
    let recoveryAttempts = 0;
    let timestampUs = 0;
    let lastW = 0;
    let lastH = 0;

    const closeDecoder = () => {
      if (decoder && decoder.state !== "closed") {
        try {
          decoder.close();
        } catch { /* ignore */ }
      }
      decoder = null;
      h264Configured = false;
      h264NeedsKey = true;
    };

    const drawDrawable = (drawable: CanvasImageSource, w: number, h: number) => {
      const canvas = canvasRef.current;
      if (!canvas || disposed || frozenRef.current || w <= 0 || h <= 0) return;
      if (canvas.width !== w || canvas.height !== h) {
        canvas.width = w;
        canvas.height = h;
      }
      const ctx = canvas.getContext("2d");
      if (ctx) ctx.drawImage(drawable, 0, 0, w, h);
      if (w !== lastW || h !== lastH) {
        lastW = w;
        lastH = h;
        onDimensionsRef.current?.(w, h);
      }
    };

    const handleJpeg = (frame: DecodedStreamFrame) => {
      if (jpegBusy || frozenRef.current) return;
      jpegBusy = true;
      const copy = new Uint8Array(frame.payload.byteLength);
      copy.set(frame.payload);
      const blob = new Blob([copy], { type: "image/jpeg" });
      if (typeof globalThis.createImageBitmap === "function") {
        globalThis.createImageBitmap(blob)
          .then(bitmap => {
            try {
              drawDrawable(bitmap, bitmap.width, bitmap.height);
            } finally {
              bitmap.close();
            }
          })
          .catch(() => { /* drop corrupt frame */ })
          .finally(() => { jpegBusy = false; });
      } else {
        const url = URL.createObjectURL(blob);
        const img = new Image();
        img.onload = () => {
          drawDrawable(img, img.naturalWidth, img.naturalHeight);
          URL.revokeObjectURL(url);
          jpegBusy = false;
        };
        img.onerror = () => {
          URL.revokeObjectURL(url);
          jpegBusy = false;
        };
        img.src = url;
      }
    };

    const ensureH264Decoder = (configPayload: Uint8Array): boolean => {
      if (!isWebCodecsH264Supported()) {
        onUnsupportedRef.current?.("webcodecs_unavailable");
        return false;
      }
      if (!decoder || decoder.state === "closed") {
        decoder = new VideoDecoder({
          output: videoFrame => {
            try {
              recoveryAttempts = 0;
              drawDrawable(videoFrame, videoFrame.displayWidth, videoFrame.displayHeight);
            } finally {
              videoFrame.close();
            }
          },
          error: () => {
            // Bounded self-recovery on transient decode errors before falling back to snapshots (M6).
            closeDecoder();
            if (disposed) return;
            if (h264Config && recoveryAttempts < MAX_DECODER_RECOVERY_ATTEMPTS) {
              recoveryAttempts += 1;
              ensureH264Decoder(h264Config);
            } else {
              onUnsupportedRef.current?.("webcodecs_decode_error");
            }
          },
        });
      }
      const codec = parseH264AvcCodecString(configPayload);
      try {
        decoder.configure({ codec, optimizeForLatency: true });
        h264Configured = true;
        h264NeedsKey = true;
        return true;
      } catch {
        onUnsupportedRef.current?.("webcodecs_configure_failed");
        return false;
      }
    };

    const handleH264 = (frame: DecodedStreamFrame, meta?: StreamFrameMeta) => {
      if (frame.kind === FRAME_H264_CONFIG) {
        h264Config = frame.payload.slice();
        ensureH264Decoder(h264Config);
        return;
      }
      if (!h264Configured || !decoder || decoder.state !== "configured") return;
      if (frame.kind === FRAME_H264_DELTA) {
        if (h264NeedsKey) return;
        // Drop deltas when decoder falls behind, then wait for next clean keyframe.
        if (typeof decoder.decodeQueueSize === "number" && decoder.decodeQueueSize > MAX_DECODE_QUEUE_SIZE) {
          h264NeedsKey = true;
          return;
        }
      }
      const isKey = frame.kind === FRAME_H264_KEY;
      const chunkBytes = isKey && h264Config ? concatBytes(h264Config, frame.payload) : frame.payload;
      timestampUs += 33_333;
      try {
        decoder.decode(new EncodedVideoChunk({
          type: isKey ? "key" : "delta",
          timestamp: timestampUs,
          data: chunkBytes,
        }));
        if (isKey) {
          // On a stale cached-keyframe replay, decode the single keyframe for an instant visual frame
          // but keep h264NeedsKey=true so mid-GOP P-frames are skipped until the next live keyframe (Code-H3).
          h264NeedsKey = Boolean(meta?.staleKeyReplay);
        }
      } catch {
        h264NeedsKey = true;
      }
    };

    const unsubscribe = subscribeFrames(serial, (frame, meta) => {
      if (disposed) return;
      if (frame.kind === FRAME_JPEG) {
        handleJpeg(frame);
      } else {
        handleH264(frame, meta);
      }
    });

    return () => {
      disposed = true;
      unsubscribe();
      closeDecoder();
    };
  }, [serial, subscribeFrames]);

  return <canvas ref={canvasRef} className={className} aria-label={ariaLabel ?? `${serial} 실시간 스트림`} />;
}
