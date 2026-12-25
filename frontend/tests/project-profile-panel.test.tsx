import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { PROJECT_PROFILE_PRESET_DEFAULTS, ProjectProfilePanel, resolveProfileAppTarget } from "../components/project-profile-panel";
import { api, ApiClient } from "../lib/api";
import type { Project, ProjectProfile } from "../lib/types";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  delete window.qaDesktop;
});

const project: Project = { id: "11111111-1111-4111-8111-111111111111", slug: "alpha", name: "Alpha", description: null, created_at: "2026-12-01T00:00:00Z", updated_at: "2026-12-01T00:00:00Z" };

function profile(overrides: Partial<ProjectProfile> = {}): ProjectProfile {
  return {
    project_id: project.id,
    preset: "landscape_game",
    platform: "both",
    android_package: null,
    ios_bundle_id: null,
    app_artifact_path: null,
    default_ocr_language: "ko",
    reference_width: 1920,
    reference_height: 1080,
    expected_orientation: "landscape",
    visual_threshold: 0.98,
    notes: null,
    created_at: null,
    updated_at: null,
    exists: false,
    ...overrides,
  };
}

function input(label: string) { return screen.getByLabelText(label) as HTMLInputElement; }
function presetButton(name: string) { return screen.getByRole("button", { name }); }

describe("ProjectProfilePanel", () => {
  it("loads unsaved preset defaults and shows the 미저장 badge", async () => {
    const get = vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile());
    render(<ProjectProfilePanel project={project} />);
    expect(await screen.findByText("미저장 · 기본 프리셋")).toBeVisible();
    expect(get).toHaveBeenCalledWith(project.id, expect.any(AbortSignal));
    expect(presetButton("가로형 게임")).toHaveAttribute("aria-pressed", "true");
    expect(presetButton("세로형 앱")).toHaveAttribute("aria-pressed", "false");
    expect(presetButton("크로스플랫폼")).toHaveAttribute("aria-pressed", "false");
    expect(presetButton("사용자 정의")).toHaveAttribute("aria-pressed", "false");
    expect(input("기준 가로(px)").value).toBe("1920");
    expect(input("기준 세로(px)").value).toBe("1080");
    expect(input("Android 패키지").value).toBe("");
    expect(screen.queryByRole("button", { name: "파일 선택" })).toBeNull();
  });

  it("applies portrait_app / cross_platform / custom presets while preserving package, bundle, artifact and notes", async () => {
    vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile());
    render(<ProjectProfilePanel project={project} />);
    await screen.findByText("미저장 · 기본 프리셋");
    fireEvent.change(input("Android 패키지"), { target: { value: "com.example.game" } });
    fireEvent.change(input("iOS 번들 ID"), { target: { value: "com.example.ios" } });
    fireEvent.change(input("앱 설치 파일 경로"), { target: { value: "C:/builds/game.apk" } });
    fireEvent.change(screen.getByLabelText("메모"), { target: { value: "QA 메모" } });

    fireEvent.click(presetButton("세로형 앱"));
    expect(presetButton("세로형 앱")).toHaveAttribute("aria-pressed", "true");
    expect(presetButton("가로형 게임")).toHaveAttribute("aria-pressed", "false");
    expect((screen.getByLabelText("플랫폼") as HTMLSelectElement).value).toBe("android");
    expect((screen.getByLabelText("화면 방향") as HTMLSelectElement).value).toBe("portrait");
    expect(input("기준 가로(px)").value).toBe("1080");
    expect(input("기준 세로(px)").value).toBe("2400");
    expect(input("시각 비교 임계값").value).toBe("0.98");
    expect(input("Android 패키지").value).toBe("com.example.game");
    expect(input("iOS 번들 ID").value).toBe("com.example.ios");
    expect(input("앱 설치 파일 경로").value).toBe("C:/builds/game.apk");
    expect((screen.getByLabelText("메모") as HTMLTextAreaElement).value).toBe("QA 메모");

    fireEvent.click(presetButton("크로스플랫폼"));
    expect((screen.getByLabelText("플랫폼") as HTMLSelectElement).value).toBe("both");
    expect((screen.getByLabelText("화면 방향") as HTMLSelectElement).value).toBe("any");
    expect(input("기준 가로(px)").value).toBe("1920");
    expect(input("기준 세로(px)").value).toBe("1080");
    expect(input("시각 비교 임계값").value).toBe("0.97");
    expect(input("Android 패키지").value).toBe("com.example.game");
    expect(input("iOS 번들 ID").value).toBe("com.example.ios");

    fireEvent.click(presetButton("사용자 정의"));
    expect(input("기준 가로(px)").value).toBe("");
    expect(input("기준 세로(px)").value).toBe("");
    expect(input("Android 패키지").value).toBe("com.example.game");
  });

  it("blocks save when only one reference dimension is set or the threshold is outside 0..1", async () => {
    vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile());
    const save = vi.spyOn(api, "saveProjectProfile");
    render(<ProjectProfilePanel project={project} />);
    await screen.findByText("미저장 · 기본 프리셋");

    fireEvent.change(input("기준 세로(px)"), { target: { value: "" } });
    fireEvent.click(screen.getByRole("button", { name: "프로필 저장" }));
    expect(await screen.findByText("기준 해상도는 가로·세로를 모두 입력하거나 모두 비워 두세요.")).toBeVisible();

    fireEvent.change(input("기준 세로(px)"), { target: { value: "1080" } });
    fireEvent.change(input("시각 비교 임계값"), { target: { value: "1.5" } });
    fireEvent.click(screen.getByRole("button", { name: "프로필 저장" }));
    expect(await screen.findByText("시각 비교 임계값은 0~1 사이의 숫자여야 합니다.")).toBeVisible();
    expect(save).not.toHaveBeenCalled();
  });

  it("saves the full explicit payload, switches the badge to 저장됨 and calls onSaved", async () => {
    vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile());
    const saved = profile({ preset: "portrait_app", platform: "android", expected_orientation: "portrait", reference_width: 1080, reference_height: 2400, android_package: "com.example.app", exists: true, updated_at: "2026-12-02T00:00:00Z" });
    const save = vi.spyOn(api, "saveProjectProfile").mockResolvedValue(saved);
    const onSaved = vi.fn();
    render(<ProjectProfilePanel project={project} onSaved={onSaved} />);
    await screen.findByText("미저장 · 기본 프리셋");

    fireEvent.click(presetButton("세로형 앱"));
    fireEvent.change(input("Android 패키지"), { target: { value: "  com.example.app  " } });
    fireEvent.click(screen.getByRole("button", { name: "프로필 저장" }));

    await screen.findByText("저장됨");
    expect(save).toHaveBeenCalledTimes(1);
    expect(save).toHaveBeenCalledWith(project.id, {
      preset: "portrait_app",
      platform: "android",
      expected_orientation: "portrait",
      android_package: "com.example.app",
      ios_bundle_id: null,
      app_artifact_path: null,
      default_ocr_language: "ko",
      reference_width: 1080,
      reference_height: 2400,
      visual_threshold: 0.98,
      notes: null,
    });
    expect(onSaved).toHaveBeenCalledWith(saved);
    expect(screen.getByText("프로젝트 프로필을 저장했습니다.")).toBeVisible();
  });

  it("fills the artifact path from the Electron selectInstallerFile bridge", async () => {
    const selectInstallerFile = vi.fn().mockResolvedValue("C:/builds/app-release.apk");
    window.qaDesktop = { apiBaseUrl: "http://127.0.0.1:8001", getStatus: vi.fn(), selectInstallerFile };
    vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile({ exists: true, android_package: "com.example.app" }));
    render(<ProjectProfilePanel project={project} />);
    await screen.findByText("저장됨");

    fireEvent.click(screen.getByRole("button", { name: "파일 선택" }));
    await waitFor(() => expect(input("앱 설치 파일 경로").value).toBe("C:/builds/app-release.apk"));
    expect(selectInstallerFile).toHaveBeenCalledTimes(1);
    expect(input("Android 패키지").value).toBe("com.example.app");
  });

  it("keeps the artifact path when the file dialog is cancelled", async () => {
    window.qaDesktop = { apiBaseUrl: "http://127.0.0.1:8001", getStatus: vi.fn(), selectInstallerFile: vi.fn().mockResolvedValue(null) };
    vi.spyOn(api, "getProjectProfile").mockResolvedValue(profile({ exists: true, app_artifact_path: "C:/builds/old.apk" }));
    render(<ProjectProfilePanel project={project} />);
    await screen.findByText("저장됨");
    fireEvent.click(screen.getByRole("button", { name: "파일 선택" }));
    await waitFor(() => expect(window.qaDesktop!.selectInstallerFile).toHaveBeenCalled());
    expect(input("앱 설치 파일 경로").value).toBe("C:/builds/old.apk");
  });
});

describe("PROJECT_PROFILE_PRESET_DEFAULTS", () => {
  it("mirrors backend PROJECT_PROFILE_PRESETS", () => {
    expect(PROJECT_PROFILE_PRESET_DEFAULTS).toEqual({
      landscape_game: { platform: "both", expected_orientation: "landscape", reference_width: 1920, reference_height: 1080, visual_threshold: 0.98, default_ocr_language: "ko" },
      portrait_app: { platform: "android", expected_orientation: "portrait", reference_width: 1080, reference_height: 2400, visual_threshold: 0.98, default_ocr_language: "ko" },
      cross_platform: { platform: "both", expected_orientation: "any", reference_width: 1920, reference_height: 1080, visual_threshold: 0.97, default_ocr_language: "ko" },
      custom: { platform: "android", expected_orientation: "any", reference_width: null, reference_height: null, visual_threshold: 0.98, default_ocr_language: "ko" },
    });
  });
});

describe("resolveProfileAppTarget", () => {
  const configured = profile({ exists: true, android_package: "com.example.game", ios_bundle_id: "com.example.ios", app_artifact_path: "C:/builds/game.apk", default_ocr_language: "en", visual_threshold: 0.95 });

  it("returns empty identifiers (no hardcoded sample app) without a profile", () => {
    for (const value of [null, undefined]) {
      const target = resolveProfileAppTarget(value);
      expect(target).toEqual({ packageOrBundleId: "", artifactPath: "", ocrLanguage: "ko", visualThreshold: 0.98 });
      expect(JSON.stringify(target)).not.toContain("star");
    }
    expect(resolveProfileAppTarget(profile()).packageOrBundleId).toBe("");
  });

  it("picks the Android package or iOS bundle ID by device platform", () => {
    expect(resolveProfileAppTarget(configured, "android")).toEqual({ packageOrBundleId: "com.example.game", artifactPath: "C:/builds/game.apk", ocrLanguage: "en", visualThreshold: 0.95 });
    expect(resolveProfileAppTarget(configured, "ios").packageOrBundleId).toBe("com.example.ios");
    expect(resolveProfileAppTarget({ ...configured, ios_bundle_id: null }, "ios").packageOrBundleId).toBe("");
  });

  it("follows profile.platform without a device platform; both prefers Android then iOS", () => {
    expect(resolveProfileAppTarget({ ...configured, platform: "ios" }).packageOrBundleId).toBe("com.example.ios");
    expect(resolveProfileAppTarget({ ...configured, platform: "android" }).packageOrBundleId).toBe("com.example.game");
    expect(resolveProfileAppTarget(configured).packageOrBundleId).toBe("com.example.game");
    expect(resolveProfileAppTarget({ ...configured, android_package: null }).packageOrBundleId).toBe("com.example.ios");
  });
});

describe("ApiClient project profile & project_slug", () => {
  function client() {
    const fetcher = vi.fn(async (..._args: Parameters<typeof fetch>) => new Response(JSON.stringify({ items: [], latest_baselines: {} }), { status: 200, headers: { "Content-Type": "application/json" } }));
    return { client: new ApiClient("http://api.test", fetcher as unknown as typeof fetch), fetcher };
  }
  function calledUrl(fetcher: ReturnType<typeof client>["fetcher"], index = 0) { return String(fetcher.mock.calls[index][0]); }

  it("GET/PUT /projects/{id}/profile", async () => {
    const { client: c, fetcher } = client();
    await c.getProjectProfile("a/b");
    expect(calledUrl(fetcher)).toBe("http://api.test/api/v1/projects/a%2Fb/profile");
    await c.saveProjectProfile(project.id, { preset: "custom", reference_width: null, reference_height: null });
    expect(calledUrl(fetcher, 1)).toBe(`http://api.test/api/v1/projects/${project.id}/profile`);
    const init = fetcher.mock.calls[1][1]!;
    expect(init.method).toBe("PUT");
    expect(JSON.parse(String(init.body))).toEqual({ preset: "custom", reference_width: null, reference_height: null });
  });

  it("appends project_slug only for a non-empty slug and keeps legacy URLs unchanged", async () => {
    const { client: c, fetcher } = client();
    await c.listQaRuns();
    await c.listQaRuns(undefined, "");
    await c.listQaRuns(undefined, null);
    await c.listQaRuns(undefined, "alpha");
    await c.listScenarios(undefined, "alpha");
    await c.listRecordings(undefined, "alpha");
    expect(calledUrl(fetcher, 0)).toBe("http://api.test/api/v1/qa-runs");
    expect(calledUrl(fetcher, 1)).toBe("http://api.test/api/v1/qa-runs");
    expect(calledUrl(fetcher, 2)).toBe("http://api.test/api/v1/qa-runs");
    expect(calledUrl(fetcher, 3)).toBe("http://api.test/api/v1/qa-runs?project_slug=alpha");
    expect(calledUrl(fetcher, 4)).toBe("http://api.test/api/v1/scenarios?project_slug=alpha");
    expect(calledUrl(fetcher, 5)).toBe("http://api.test/api/v1/recordings?project_slug=alpha");
    expect(c.qaRunArtifactUrl("r1", "a.png")).toBe("http://api.test/api/v1/qa-runs/r1/artifacts/a.png");
    expect(c.qaRunArtifactUrl("r1", "a.png", "alpha")).toBe("http://api.test/api/v1/qa-runs/r1/artifacts/a.png?project_slug=alpha");
    expect(c.recordingMediaUrl("rec", "f.png", "alpha")).toBe("http://api.test/api/v1/recordings/rec/media/f.png?project_slug=alpha");
  });

  it("POSTs import-shared with project_slug, optional filenames and overwrite", async () => {
    const { client: c, fetcher } = client();
    await c.importSharedScenarios("alpha");
    await c.importSharedScenarios("alpha", ["a.yaml"], true);
    expect(calledUrl(fetcher)).toBe("http://api.test/api/v1/scenarios/import-shared");
    expect(JSON.parse(String(fetcher.mock.calls[0][1]!.body))).toEqual({ project_slug: "alpha", overwrite: false });
    expect(JSON.parse(String(fetcher.mock.calls[1][1]!.body))).toEqual({ project_slug: "alpha", filenames: ["a.yaml"], overwrite: true });
  });
});
