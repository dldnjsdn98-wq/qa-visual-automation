/** 공통 원시 타입: UUID · 확장 가능 문자열 · JSON · 픽셀 사각형 · API 오류 봉투. 여러 도메인이 함께 쓰는 타입만 둡니다. */
export type UUID = string;
export type ExtensibleString<Known extends string> = Known | (string & {});
/** Device pixel rectangle (scenario `region` / crop-template `region`). */
export interface RoiRect { x: number; y: number; width: number; height: number }
export interface ErrorDetail { field: string | null; reason: string }
export interface ErrorEnvelope { error: { code: string; message: string; details: ErrorDetail[]; request_id: UUID } }
export type Json = string | number | boolean | null | Json[] | { [key: string]: Json };
