/**
 * Binary frame protocol & H.264 Annex-B helpers for Stage 2 real-time device streaming
 * (`WS /api/v1/devices/ws/stream`). Mirrors `backend/app/services/device_stream.py`.
 */

export const FRAME_JPEG = 1;
export const FRAME_H264_CONFIG = 2;
export const FRAME_H264_KEY = 3;
export const FRAME_H264_DELTA = 4;

export type StreamFrameKind =
  | typeof FRAME_JPEG
  | typeof FRAME_H264_CONFIG
  | typeof FRAME_H264_KEY
  | typeof FRAME_H264_DELTA;

export interface DecodedStreamFrame {
  kind: StreamFrameKind;
  serial: string;
  width: number;
  height: number;
  payload: Uint8Array;
}

const textDecoder = new TextDecoder("utf-8");

/** Decode `[1B kind][1B serial_len][serial UTF-8][2B width BE][2B height BE][payload]`. */
export function decodeStreamFrame(buffer: ArrayBuffer | Uint8Array): DecodedStreamFrame | null {
  const bytes = buffer instanceof Uint8Array ? buffer : new Uint8Array(buffer);
  if (bytes.byteLength < 7) return null;
  const kind = bytes[0]!;
  const serialLen = bytes[1]!;
  if (serialLen < 1 || bytes.byteLength < 6 + serialLen) return null;
  if (kind !== FRAME_JPEG && kind !== FRAME_H264_CONFIG && kind !== FRAME_H264_KEY && kind !== FRAME_H264_DELTA) {
    return null;
  }
  const serial = textDecoder.decode(bytes.subarray(2, 2 + serialLen));
  const view = new DataView(bytes.buffer, bytes.byteOffset + 2 + serialLen, 4);
  const width = view.getUint16(0, false);
  const height = view.getUint16(2, false);
  const payload = bytes.subarray(6 + serialLen);
  return { kind, serial, width, height, payload };
}

/**
 * Extract RFC 6381 `avc1.PPCCLL` codec string from an Annex-B H.264 SPS NAL unit (type 7).
 * Falls back to Constrained Baseline Level 3.0 (`avc1.42E01E`) if no SPS is found.
 */
export function parseH264AvcCodecString(annexB: Uint8Array): string {
  const len = annexB.byteLength;
  for (let i = 0; i < len - 5; i++) {
    let startLen = 0;
    if (annexB[i] === 0 && annexB[i + 1] === 0 && annexB[i + 2] === 1) {
      startLen = 3;
    } else if (i < len - 6 && annexB[i] === 0 && annexB[i + 1] === 0 && annexB[i + 2] === 0 && annexB[i + 3] === 1) {
      startLen = 4;
    }
    if (startLen > 0) {
      const nalStart = i + startLen;
      const nalType = annexB[nalStart]! & 0x1f;
      if (nalType === 7 && nalStart + 3 < len) {
        const profile = annexB[nalStart + 1]!.toString(16).padStart(2, "0").toUpperCase();
        const compat = annexB[nalStart + 2]!.toString(16).padStart(2, "0").toUpperCase();
        const level = annexB[nalStart + 3]!.toString(16).padStart(2, "0").toUpperCase();
        return `avc1.${profile}${compat}${level}`;
      }
      i = nalStart;
    }
  }
  return "avc1.42E01E";
}

/** Concatenate two byte buffers (used to prepend Annex-B SPS/PPS config to H.264 IDR keyframes). */
export function concatBytes(a: Uint8Array, b: Uint8Array): Uint8Array {
  const out = new Uint8Array(a.byteLength + b.byteLength);
  out.set(a, 0);
  out.set(b, a.byteLength);
  return out;
}

/** Feature detection for browser WebCodecs H.264 decoding (Chromium / Edge / Electron). */
export function isWebCodecsH264Supported(): boolean {
  return (
    typeof globalThis.VideoDecoder === "function"
    && typeof globalThis.EncodedVideoChunk === "function"
  );
}
