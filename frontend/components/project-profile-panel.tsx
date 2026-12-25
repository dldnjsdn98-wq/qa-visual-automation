"use client";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { api, getDesktopBridge } from "../lib/api";
import type { ExpectedOrientation, Project, ProjectPlatform, ProjectProfile, ProjectProfilePreset, ProjectProfileUpsert } from "../lib/types";
import { ErrorBox, Field, Loading } from "./common";

export interface ProjectProfilePresetDefaults {
  readonly platform: ProjectPlatform;
  readonly expected_orientation: ExpectedOrientation;
  readonly reference_width: number | null;
  readonly reference_height: number | null;
  readonly visual_threshold: number;
  readonly default_ocr_language: string;
}

/** Mirrors backend/app/schemas/catalog.py PROJECT_PROFILE_PRESETS. Keep in sync. */
export const PROJECT_PROFILE_PRESET_DEFAULTS: Readonly<Record<ProjectProfilePreset, ProjectProfilePresetDefaults>> = {
  landscape_game: { platform: "both", expected_orientation: "landscape", reference_width: 1920, reference_height: 1080, visual_threshold: 0.98, default_ocr_language: "ko" },
  portrait_app: { platform: "android", expected_orientation: "portrait", reference_width: 1080, reference_height: 2400, visual_threshold: 0.98, default_ocr_language: "ko" },
  cross_platform: { platform: "both", expected_orientation: "any", reference_width: 1920, reference_height: 1080, visual_threshold: 0.97, default_ocr_language: "ko" },
  custom: { platform: "android", expected_orientation: "any", reference_width: null, reference_height: null, visual_threshold: 0.98, default_ocr_language: "ko" },
};

/** Backend default preset when a project has no saved profile. */
const FALLBACK_PRESET: ProjectProfilePreset = "landscape_game";
const REFERENCE_MAX = 100000;

const PRESET_BUTTONS: ReadonlyArray<{ preset: ProjectProfilePreset; label: string; hint: string }> = [
  { preset: "landscape_game", label: "가로형 게임", hint: "Android·iOS / 가로 / 1920×1080" },
  { preset: "portrait_app", label: "세로형 앱", hint: "Android / 세로 / 1080×2400" },
  { preset: "cross_platform", label: "크로스플랫폼", hint: "Android·iOS / 방향 무관 / 1920×1080" },
  { preset: "custom", label: "사용자 정의", hint: "기준 해상도 없음" },
];
const PLATFORM_LABELS: Record<ProjectPlatform, string> = { android: "Android", ios: "iOS", both: "Android + iOS" };
const ORIENTATION_LABELS: Record<ExpectedOrientation, string> = { landscape: "가로", portrait: "세로", any: "무관" };

export interface ProfileAppTarget { packageOrBundleId: string; artifactPath: string; ocrLanguage: string; visualThreshold: number }

/**
 * Resolve the app identifiers a run/launch form should pre-fill from a project profile.
 * Never invents a package: with no profile (or no matching ID) the result is "" so the
 * caller keeps an empty field rather than a hardcoded sample app.
 * - devicePlatform given: pick that platform's ID only.
 * - otherwise: follow profile.platform; "both" prefers the Android package, then the iOS bundle ID.
 */
export function resolveProfileAppTarget(profile: ProjectProfile | null | undefined, devicePlatform?: "android" | "ios"): ProfileAppTarget {
  const fallback = PROJECT_PROFILE_PRESET_DEFAULTS[FALLBACK_PRESET];
  if (!profile) return { packageOrBundleId: "", artifactPath: "", ocrLanguage: fallback.default_ocr_language, visualThreshold: fallback.visual_threshold };
  const android = profile.android_package?.trim() ?? "";
  const ios = profile.ios_bundle_id?.trim() ?? "";
  const target = devicePlatform ?? (profile.platform === "both" ? null : profile.platform);
  const packageOrBundleId = target === "android" ? android : target === "ios" ? ios : android || ios;
  return {
    packageOrBundleId,
    artifactPath: profile.app_artifact_path?.trim() ?? "",
    ocrLanguage: profile.default_ocr_language || fallback.default_ocr_language,
    visualThreshold: Number.isFinite(profile.visual_threshold) ? profile.visual_threshold : fallback.visual_threshold,
  };
}

interface ProfileForm {
  preset: ProjectProfilePreset;
  platform: ProjectPlatform;
  expected_orientation: ExpectedOrientation;
  android_package: string;
  ios_bundle_id: string;
  app_artifact_path: string;
  default_ocr_language: string;
  reference_width: string;
  reference_height: string;
  visual_threshold: string;
  notes: string;
}

function formFromProfile(profile: ProjectProfile): ProfileForm {
  return {
    preset: profile.preset,
    platform: profile.platform,
    expected_orientation: profile.expected_orientation,
    android_package: profile.android_package ?? "",
    ios_bundle_id: profile.ios_bundle_id ?? "",
    app_artifact_path: profile.app_artifact_path ?? "",
    default_ocr_language: profile.default_ocr_language,
    reference_width: profile.reference_width === null ? "" : String(profile.reference_width),
    reference_height: profile.reference_height === null ? "" : String(profile.reference_height),
    visual_threshold: String(profile.visual_threshold),
    notes: profile.notes ?? "",
  };
}

/** Apply preset-driven fields only; package/bundle/artifact/notes stay as entered. */
function applyPreset(form: ProfileForm, preset: ProjectProfilePreset): ProfileForm {
  const d = PROJECT_PROFILE_PRESET_DEFAULTS[preset];
  return {
    ...form,
    preset,
    platform: d.platform,
    expected_orientation: d.expected_orientation,
    reference_width: d.reference_width === null ? "" : String(d.reference_width),
    reference_height: d.reference_height === null ? "" : String(d.reference_height),
    visual_threshold: String(d.visual_threshold),
    default_ocr_language: d.default_ocr_language,
  };
}

function optionalText(value: string): string | null {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}

function parseDimension(value: string): number | null | undefined {
  const trimmed = value.trim();
  if (trimmed === "") return null;
  if (!/^\d+$/.test(trimmed)) return undefined;
  const parsed = Number(trimmed);
  return parsed >= 1 && parsed <= REFERENCE_MAX ? parsed : undefined;
}

type PayloadResult = { ok: true; payload: ProjectProfileUpsert } | { ok: false; message: string };

/** Client guard mirroring backend validation; every field is sent explicitly so preset defaults never override edits. */
function buildPayload(form: ProfileForm): PayloadResult {
  const width = parseDimension(form.reference_width);
  const height = parseDimension(form.reference_height);
  if (width === undefined || height === undefined) return { ok: false, message: `기준 해상도는 1~${REFERENCE_MAX} 사이의 정수여야 합니다.` };
  if ((width === null) !== (height === null)) return { ok: false, message: "기준 해상도는 가로·세로를 모두 입력하거나 모두 비워 두세요." };
  const thresholdText = form.visual_threshold.trim();
  const threshold = Number(thresholdText);
  if (thresholdText === "" || !Number.isFinite(threshold) || threshold < 0 || threshold > 1) return { ok: false, message: "시각 비교 임계값은 0~1 사이의 숫자여야 합니다." };
  const ocrLanguage = form.default_ocr_language.trim();
  if (!ocrLanguage) return { ok: false, message: "기본 OCR 언어를 입력해 주세요." };
  return {
    ok: true,
    payload: {
      preset: form.preset,
      platform: form.platform,
      expected_orientation: form.expected_orientation,
      android_package: optionalText(form.android_package),
      ios_bundle_id: optionalText(form.ios_bundle_id),
      app_artifact_path: optionalText(form.app_artifact_path),
      default_ocr_language: ocrLanguage,
      reference_width: width,
      reference_height: height,
      visual_threshold: threshold,
      notes: form.notes.trim() === "" ? null : form.notes,
    },
  };
}

export function ProjectProfilePanel({ project, onSaved }: { project: Project; onSaved?: (profile: ProjectProfile) => void }) {
  const [profile, setProfile] = useState<ProjectProfile>();
  const [form, setForm] = useState<ProfileForm>();
  const [loadError, setLoadError] = useState<unknown>();
  const [loading, setLoading] = useState(true);
  const [reloadTick, setReloadTick] = useState(0);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<unknown>();
  const [validationError, setValidationError] = useState<string>();
  const [savedMessage, setSavedMessage] = useState<string>();
  const activeProjectId = useRef(project.id);
  const onSavedRef = useRef(onSaved);
  useEffect(() => { onSavedRef.current = onSaved; }, [onSaved]);

  useEffect(() => {
    activeProjectId.current = project.id;
    const controller = new AbortController();
    setLoading(true);
    setLoadError(undefined);
    setProfile(undefined);
    setForm(undefined);
    setSaveError(undefined);
    setValidationError(undefined);
    setSavedMessage(undefined);
    setSaving(false);
    api.getProjectProfile(project.id, controller.signal)
      .then(result => { if (!controller.signal.aborted) { setProfile(result); setForm(formFromProfile(result)); } })
      .catch(issue => { if (!controller.signal.aborted) setLoadError(issue); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [project.id, reloadTick]);

  function update<K extends keyof ProfileForm>(key: K, value: ProfileForm[K]) {
    setForm(current => current && { ...current, [key]: value });
    setSavedMessage(undefined);
    setValidationError(undefined);
  }

  function choosePreset(preset: ProjectProfilePreset) {
    setForm(current => current && applyPreset(current, preset));
    setSavedMessage(undefined);
    setValidationError(undefined);
  }

  const bridge = getDesktopBridge();
  const selectInstallerFile = bridge?.selectInstallerFile;
  async function pickArtifact() {
    if (!selectInstallerFile) return;
    const projectId = project.id;
    try {
      const selected = await selectInstallerFile.call(bridge);
      if (selected && activeProjectId.current === projectId) update("app_artifact_path", selected);
    } catch (issue) {
      if (activeProjectId.current === projectId) setSaveError(issue);
    }
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!form || saving) return;
    setSaveError(undefined);
    setSavedMessage(undefined);
    const built = buildPayload(form);
    if (!built.ok) { setValidationError(built.message); return; }
    setValidationError(undefined);
    const projectId = project.id;
    setSaving(true);
    try {
      const saved = await api.saveProjectProfile(projectId, built.payload);
      if (activeProjectId.current !== projectId) return;
      setProfile(saved);
      setForm(formFromProfile(saved));
      setSavedMessage("프로젝트 프로필을 저장했습니다.");
      onSavedRef.current?.(saved);
    } catch (issue) {
      if (activeProjectId.current === projectId) setSaveError(issue);
    } finally {
      if (activeProjectId.current === projectId) setSaving(false);
    }
  }

  const disabled = saving || loading;
  return <section className="project-profile-panel" aria-label="프로젝트 프로필">
    <div className="run-status-line">
      <h2>프로젝트 프로필 · {project.name}</h2>
      {profile && <span className={`status-badge ${profile.exists ? "diag-badge-ok" : "diag-badge-warn"}`} data-testid="project-profile-status">{profile.exists ? "저장됨" : "미저장 · 기본 프리셋"}</span>}
    </div>
    <ErrorBox error={loadError} retry={() => setReloadTick(value => value + 1)} />
    {loading && !form && <Loading />}
    {form && <form onSubmit={submit} noValidate>
      <fieldset disabled={disabled}>
        <legend>프리셋 빠른 적용</legend>
        <div className="preset-buttons" role="group" aria-label="프리셋">
          {PRESET_BUTTONS.map(item => <button key={item.preset} type="button" aria-pressed={form.preset === item.preset} title={item.hint} onClick={() => choosePreset(item.preset)}>{item.label}</button>)}
        </div>
        <p className="muted">프리셋은 플랫폼·화면 방향·기준 해상도·임계값·OCR 언어만 바꾸며, 입력한 패키지/번들 ID·설치 파일·메모는 유지합니다.</p>
      </fieldset>
      <fieldset disabled={disabled}>
        <legend>앱 대상</legend>
        <Field label="플랫폼" name="platform" error={saveError}>{props => <select {...props} value={form.platform} onChange={event => update("platform", event.target.value as ProjectPlatform)}>
          {(Object.keys(PLATFORM_LABELS) as ProjectPlatform[]).map(key => <option key={key} value={key}>{PLATFORM_LABELS[key]}</option>)}
        </select>}</Field>
        <Field label="Android 패키지" name="android_package" error={saveError}>{props => <input {...props} value={form.android_package} placeholder="com.example.app" autoComplete="off" spellCheck={false} onChange={event => update("android_package", event.target.value)} />}</Field>
        <Field label="iOS 번들 ID" name="ios_bundle_id" error={saveError}>{props => <input {...props} value={form.ios_bundle_id} placeholder="com.example.app" autoComplete="off" spellCheck={false} onChange={event => update("ios_bundle_id", event.target.value)} />}</Field>
        <Field label="앱 설치 파일 경로" name="app_artifact_path" error={saveError}>{props => <span className="input-with-action">
          <input {...props} value={form.app_artifact_path} placeholder="APK / IPA 경로" autoComplete="off" spellCheck={false} onChange={event => update("app_artifact_path", event.target.value)} />
          {selectInstallerFile && <button type="button" onClick={() => void pickArtifact()}>파일 선택</button>}
        </span>}</Field>
        <p className="muted">저장한 패키지/번들 ID와 설치 파일 경로는 실행 화면의 기본값으로 자동 입력됩니다.</p>
      </fieldset>
      <fieldset disabled={disabled}>
        <legend>화면·비교 기준</legend>
        <Field label="화면 방향" name="expected_orientation" error={saveError}>{props => <select {...props} value={form.expected_orientation} onChange={event => update("expected_orientation", event.target.value as ExpectedOrientation)}>
          {(Object.keys(ORIENTATION_LABELS) as ExpectedOrientation[]).map(key => <option key={key} value={key}>{ORIENTATION_LABELS[key]}</option>)}
        </select>}</Field>
        <Field label="기준 가로(px)" name="reference_width" error={saveError}>{props => <input {...props} type="number" inputMode="numeric" min={1} max={REFERENCE_MAX} step={1} value={form.reference_width} onChange={event => update("reference_width", event.target.value)} />}</Field>
        <Field label="기준 세로(px)" name="reference_height" error={saveError}>{props => <input {...props} type="number" inputMode="numeric" min={1} max={REFERENCE_MAX} step={1} value={form.reference_height} onChange={event => update("reference_height", event.target.value)} />}</Field>
        <Field label="시각 비교 임계값" name="visual_threshold" error={saveError}>{props => <input {...props} type="number" inputMode="decimal" min={0} max={1} step={0.01} value={form.visual_threshold} onChange={event => update("visual_threshold", event.target.value)} />}</Field>
        <Field label="기본 OCR 언어" name="default_ocr_language" error={saveError}>{props => <input {...props} value={form.default_ocr_language} placeholder="ko" autoComplete="off" spellCheck={false} onChange={event => update("default_ocr_language", event.target.value)} />}</Field>
        <Field label="메모" name="notes" error={saveError}>{props => <textarea {...props} value={form.notes} maxLength={1000} rows={3} onChange={event => update("notes", event.target.value)} />}</Field>
      </fieldset>
      {validationError && <p role="alert" className="error">{validationError}</p>}
      <ErrorBox error={saveError} />
      <div className="run-status-line">
        <button type="submit" disabled={disabled}>{saving ? "저장 중…" : "프로필 저장"}</button>
        <span className="muted" role="status" aria-live="polite">{savedMessage ?? ""}</span>
      </div>
    </form>}
  </section>;
}
