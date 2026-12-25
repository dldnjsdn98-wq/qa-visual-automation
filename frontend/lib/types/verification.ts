/** OCR 검증 도메인: OCR 프로필, 검증 실행(Run) 생명주기, OCR 영역, 문자열 매칭 결과. */
import type { Audit } from "./catalog";
import type { ExtensibleString, Json, UUID } from "./common";

export type CoordinateSpace = ExtensibleString<"original-raster-v1">;
export type ProfileAvailability = ExtensibleString<"AVAILABLE" | "UNAVAILABLE">;
export type RunStatus = ExtensibleString<"PENDING" | "RUNNING" | "RETRY_WAIT" | "SUCCEEDED" | "FAILED">;
export type RunStage = ExtensibleString<"QUEUED" | "OCR" | "VERIFY" | "COMPLETE">;
export type VerificationStatus = ExtensibleString<"PASS" | "REVIEW" | "FAIL" | "UNVERIFIED">;
export interface ProfileSummary {
  profile_id: string;
  profile_digest: string;
  engine_name: string;
  engine_version: string;
  model_ids: string[];
  language_tags: string[];
  coordinate_space: CoordinateSpace;
  normalization_version: string;
  matching_version: string;
  availability: ProfileAvailability;
  unavailable_code: string | null;
}
export interface ProfileList { items: ProfileSummary[] }
export type ProfilePage = ProfileList;
export interface RunError {
  code: string;
  correlation_id: UUID;
  cause_code: string | null;
  stage: ExtensibleString<"QUEUED" | "OCR" | "VERIFY">;
  retryable: boolean;
  message: string;
  attempt: number;
}
export interface RunSummary extends Audit {
  id: UUID;
  project_id: UUID;
  screenshot_id: UUID;
  client_run_id: UUID;
  protocol_version: 1;
  profile_id: string;
  profile_digest: string;
  status: RunStatus;
  stage: RunStage;
  started_at: string | null;
  completed_at: string | null;
  attempt_count: number;
  next_attempt_at: string | null;
  verification_status: VerificationStatus | null;
  error: RunError | null;
}
export interface RunSnapshot {
  version: 1;
  sha256: string;
  captured_at: string;
  item_count: number;
  missing_count: number;
  locale_code: string;
  ocr_language: string;
  screenshot_file_hash: string;
  width: number;
  height: number;
}
export interface RunConfiguration {
  profile_id: string;
  profile_digest: string;
  normalization_version: string;
  matching_version: string;
  pass_threshold: number;
  review_threshold: number;
}
export interface RunLinks { self: string; expected: string; ocr: string; regions: string; verification: string; items: string }
export interface Run extends RunSummary {
  snapshot: RunSnapshot;
  configuration: RunConfiguration;
  ocr_result_id: UUID | null;
  verification_result_id: UUID | null;
  links: RunLinks;
}
export interface CreateVerificationRun {
  protocol_version: 1;
  client_run_id: UUID;
  profile_id: string;
  verification?: { pass_threshold?: number; review_threshold?: number };
}
export interface RunCreationResult {
  run: Run;
  status: 200 | 202;
  location: string | null;
  retryAfter: string | null;
  idempotencyReplayed: boolean | null;
}
export interface RunReadResult { run: Run; retryAfter: string | null }
export interface ExpectedItem {
  position: number;
  string_key_id: UUID;
  string_id: string;
  entry_id: UUID | null;
  expected_text: string | null;
  translation_status: ExtensibleString<"present" | "missing">;
}
export type Matrix3x3 = [[number, number, number], [number, number, number], [number, number, number]];
export interface OcrPreprocessingStep { kind: string; input_width: number; input_height: number; output_width: number; output_height: number; matrix3x3: Matrix3x3 }
export interface OcrSummary {
  id: UUID;
  run_id: UUID;
  project_id: UUID;
  screenshot_id: UUID;
  coordinate_space: CoordinateSpace;
  width: number;
  height: number;
  region_count: number;
  no_text: boolean;
  profile_id: string;
  profile_digest: string;
  engine_name: string;
  engine_version: string;
  ocr_language: string;
  runtime_manifest: { [key: string]: Json };
  preprocessing: { exif_policy: ExtensibleString<"ignored-v1">; exif_orientation: number | null; pixel_sha256: string; steps: OcrPreprocessingStep[]; original_to_inference_matrix3x3: Matrix3x3 };
  output_sha256: string;
  created_at: string;
}
export interface Region {
  region_index: number;
  text: string;
  confidence: number;
  confidence_semantics: ExtensibleString<"recognition">;
  detection_confidence: number | null;
  detection_confidence_unavailable_reason: ExtensibleString<"NOT_EXPOSED_BY_PROFILE"> | null;
  polygon: [number, number][];
  bbox: { x: number; y: number; width: number; height: number };
  clipped: boolean;
  engine_region_index: number;
}
export type OcrRegion = Region;
export type EvaluationReason = ExtensibleString<"EVALUATED" | "PARTIAL_UNVERIFIED" | "NO_EVALUABLE_EXPECTATIONS" | "NO_EXPECTATIONS">;
export interface VerificationSummary {
  id: UUID;
  run_id: UUID;
  project_id: UUID;
  screenshot_id: UUID;
  ocr_result_id: UUID;
  snapshot_sha256: string;
  configuration_sha256: string;
  matching_version: string;
  normalization_version: string;
  verification_status: VerificationStatus;
  evaluation_reason: EvaluationReason;
  incomplete: boolean;
  total_count: number;
  evaluated_count: number;
  unverified_count: number;
  pass_count: number;
  review_count: number;
  fail_count: number;
  unmatched_region_count: number;
  pass_threshold: number;
  review_threshold: number;
  created_at: string;
}
export interface VerificationItem {
  expected_position: number;
  string_key_id: UUID;
  string_id: string;
  entry_id: UUID | null;
  expected_text: string | null;
  normalized_expected: string | null;
  translation_status: ExtensibleString<"present" | "missing">;
  region_index: number | null;
  observed_text: string | null;
  normalized_observed: string | null;
  match_method: ExtensibleString<"EXACT" | "NORMALIZED" | "FUZZY" | "NONE"> | null;
  match_score: number | null;
  score_numerator: number | null;
  score_denominator: number | null;
  verification_status: VerificationStatus;
  reason: ExtensibleString<"MATCHED" | "NO_MATCH" | "MISSING_TRANSLATION" | "EMPTY_EXPECTED" | "NORMALIZED_EMPTY_EXPECTED">;
}
export interface RunListQuery { selection?: "all" | "succeeded"; limit?: number; offset?: number }
export interface PageQuery { limit?: number; offset?: number }
