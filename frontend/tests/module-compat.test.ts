import { describe, expect, expectTypeOf, it, vi } from "vitest";
import * as batchPanel from "../components/live/batch-job-panel";
import * as helpers from "../components/live/live-helpers";
import * as liveManager from "../components/live-manager";
import * as recordingStudio from "../components/recording-studio";
import * as scenarios from "../components/scenarios";
import * as screenshots from "../components/screenshots";
import * as systemDiagnostics from "../components/system-diagnostics";
import * as apiBarrel from "../lib/api";
import { ApiClientBase } from "../lib/api/client";
import * as types from "../lib/types";
import type { QaBatchJob } from "../lib/types";
import type { QaBatchJob as DomainQaBatchJob } from "../lib/types/qa-runs";

/** Runtime exports that existed before the domain split; every one must stay importable from the original path. */
const CONTRACT: Array<[string, object, string[]]> = [
  ["lib/api", apiBarrel, ["ApiClient", "ApiError", "INSTALL_APK_TIMEOUT_MS", "QA_RUN_TIMEOUT_MS", "api", "changedPatch", "getDesktopBridge", "projectSlugQuery", "queryString", "resolveDefaultApiOrigin", "resourcePath", "scalarLength", "validateUnicode"]],
  ["lib/types", types, ["QA_BATCH_TERMINAL_STATUSES"]],
  ["live-helpers", helpers, ["DEFAULT_DEMO_APK_PATH", "IGNORE_REGION_PRESETS", "SWIPE_MIN_DISTANCE_PX", "UI_SCALE_MODE_LABELS", "UI_SCALE_MODE_OPTIONS", "alignDeviceCoordSize", "appendIgnoreRegionToScenario", "appendWatchRegionToScenario", "computeContainedRect", "computePointerGesture", "computeRoiFromDrag", "computeTapPoint", "formatDualCoord", "formatSimilarityPercent", "overlayBoxPercent", "parseScenarioOverlays", "roiStatusLabel", "roiStatusTone", "runStatusLabel", "runStatusTone", "setExpectedOrientationInScenario", "setUiScaleModeInScenario", "tapModeLabel"]],
  ["live-manager", liveManager, ["DEFAULT_DEMO_APK_PATH", "IGNORE_REGION_PRESETS", "IOS_STATUS_POLL_MS", "LiveManagerView", "ProjectScopeBadge", "appendIgnoreRegionToScenario", "appendWatchRegionToScenario", "computeRoiFromDrag", "computeTapPoint", "filterBaselineCandidates", "formatSimilarityPercent", "installerPathForPlatform", "parseScenarioOverlays", "setExpectedOrientationInScenario"]],
  ["batch-job-panel", batchPanel, ["BatchJobPanel", "batchScenarioRowState", "multiJobsAggregateProgress", "qaJobTone"]],
  ["recording-studio", recordingStudio, ["RecordingStudio", "formatActionSummary"]],
  ["scenarios", scenarios, ["DEMO_PRESET", "DEMO_PRESET_FILENAME", "IGNORE_PRESET_BUTTONS", "NEW_SCENARIO_TEMPLATE", "ORIENTATION_OPTIONS", "ScenariosView", "UI_SCALE_MODE_OPTIONS", "appendDismissPopup", "appendState", "appendStep", "cliCommand", "formatOf", "hasExpectedOrientationKey", "hasIgnorePreset", "hasUiScaleModeKey", "readExpectedOrientation", "readUiScaleMode"]],
  ["screenshots", screenshots, ["ScreenshotDetail", "ScreenshotList", "Upload"]],
  ["system-diagnostics", systemDiagnostics, ["DIAGNOSTICS_IOS_POLL_MS", "DiagnosticsBanner", "SystemDiagnosticsView", "normalizeIosDiagnostics"]],
];

describe("domain module split keeps the original import paths", () => {
  it.each(CONTRACT)("%s re-exports every original runtime symbol", (_path, module, names) => {
    expect(Object.keys(module).sort()).toEqual([...names].sort());
  });

  it("shares one type identity between the barrel and its domain module", () => {
    expectTypeOf<QaBatchJob>().toEqualTypeOf<DomainQaBatchJob>();
  });

  it("composes all domain mixins into one ApiClient that shares origin and fetcher", async () => {
    const fetcher = vi.fn(async (..._args: Parameters<typeof fetch>) => new Response(JSON.stringify({ items: [] }), { status: 200 }));
    const client = new apiBarrel.ApiClient("http://qa.local:9000", fetcher);
    expect(client).toBeInstanceOf(ApiClientBase);
    await client.ocrProfiles("p1");
    await client.listDevices();
    await client.listScenarios(undefined, "demo");
    await client.getStorageSummary("demo");
    expect(fetcher.mock.calls.map(([url]) => String(url))).toEqual([
      "http://qa.local:9000/api/v1/projects/p1/ocr-profiles",
      "http://qa.local:9000/api/v1/devices",
      "http://qa.local:9000/api/v1/scenarios?project_slug=demo",
      "http://qa.local:9000/api/v1/system/storage?project_slug=demo",
    ]);
  });
});
