"""Lightweight CLI entry point for Game Visual Automation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Sequence

import os
import tempfile

from .adapters import AdbBlackBoxAdapter
from .core.errors import ScenarioConfigError, VisualAutomationError
from .core.models import InputAction, PollingPolicy
from .execution.checkpoint import (
    UploadSpoolCheckpointSink,
    assert_debug_dir_outside_spool,
    assert_path_outside_spool,
)
from .execution.runner import ScenarioRunner
from .execution.scenario_loader import load_scenario
from .graph import StateGraph, StateNavigator, load_state_graph
from .recording import ActionRecorder, RecordingReplayer, generate_scenario_draft
from .vision.detector import StateDetector
from .vision.matching import (
    OpenCvTemplateMatcher,
    PillowTemplateMatcher,
    TemplateMatcher,
    create_default_matcher,
)


def _atomic_write_png(output: Path, data: bytes) -> None:
    """Write bytes atomically (temp file in same directory + replace)."""
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{output.name}.", suffix=".tmp", dir=output.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, output)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _build_matcher(name: str) -> TemplateMatcher:
    if name == "auto":
        return create_default_matcher(prefer_opencv=True)
    if name == "opencv":
        return OpenCvTemplateMatcher()
    if name == "pillow":
        return PillowTemplateMatcher()
    raise ValueError(f"Unsupported matcher backend: {name}")


def _parse_int_list(raw: str, *, count: int, spec: str) -> list[int]:
    parts = [p.strip() for p in raw.split(",")]
    if len(parts) != count:
        raise ScenarioConfigError(f"Invalid --action {spec!r}: expected {count} comma-separated integers")
    try:
        return [int(p) for p in parts]
    except ValueError as exc:
        raise ScenarioConfigError(f"Invalid --action {spec!r}: coordinates must be integers") from exc


def parse_action_spec(spec: str) -> InputAction:
    """Parse ``tap:x,y | swipe:x1,y1,x2,y2,ms | keyevent:CODE | text:STR | noop``."""
    kind, sep, value = spec.partition(":")
    kind = kind.strip().lower()
    if kind == "noop" and not sep:
        return InputAction.noop()
    if not sep:
        raise ScenarioConfigError(f"Invalid --action {spec!r}: expected '<kind>:<args>' or 'noop'")
    if kind == "tap":
        x, y = _parse_int_list(value, count=2, spec=spec)
        return InputAction.tap(x, y)
    if kind == "swipe":
        x1, y1, x2, y2, ms = _parse_int_list(value, count=5, spec=spec)
        return InputAction.swipe(x1, y1, x2, y2, duration_ms=ms)
    if kind == "keyevent":
        if not value.strip():
            raise ScenarioConfigError(f"Invalid --action {spec!r}: keycode is empty")
        return InputAction.keyevent(value.strip())
    if kind == "text":
        return InputAction.input_text(value)
    raise ScenarioConfigError(f"Invalid --action {spec!r}: unsupported action kind {kind!r}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m agent.visual_automation",
        description="Black Box Game Visual Automation CLI (Phase 4)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    devices_cmd = sub.add_parser("devices", help="List connected ADB devices")
    devices_cmd.add_argument("--adb", default="adb", help="ADB executable path or name")

    shot_cmd = sub.add_parser("screenshot", help="Capture one PNG screenshot via the Black Box ADB adapter")
    shot_cmd.add_argument("--output", type=Path, required=True, help="Output PNG path (written atomically)")
    shot_cmd.add_argument("--serial", default=None, help="Target ADB device serial")
    shot_cmd.add_argument("--adb", default="adb", help="ADB executable path or name")
    shot_cmd.add_argument(
        "--spool-root",
        type=Path,
        default=None,
        help="Uploader spool root; --output must be outside it",
    )

    detect_cmd = sub.add_parser(
        "detect-state",
        help="Capture one screenshot and detect the current screen state from a scenario's states",
    )
    detect_cmd.add_argument("--scenario", type=Path, required=True, help="Scenario JSON/YAML file")
    detect_cmd.add_argument("--serial", default=None, help="Target ADB device serial")
    detect_cmd.add_argument("--adb", default="adb", help="ADB executable path or name")
    detect_cmd.add_argument(
        "--matcher",
        choices=("auto", "opencv", "pillow"),
        default="auto",
        help="Visual template matcher backend",
    )

    validate_cmd = sub.add_parser("validate-scenario", help="Validate a JSON/YAML scenario definition")
    validate_cmd.add_argument("scenario", type=Path, help="Path to scenario JSON or YAML file")
    validate_cmd.add_argument(
        "--matcher",
        choices=("auto", "opencv", "pillow"),
        default="auto",
        help="Visual template matcher backend to check",
    )

    run_cmd = sub.add_parser(
        "run",
        aliases=["run-scenario"],
        help="Run a visual automation scenario on an ADB device",
    )
    run_cmd.add_argument("scenario", type=Path, help="Path to scenario JSON or YAML file")
    run_cmd.add_argument("--serial", default=None, help="Target ADB device serial")
    run_cmd.add_argument("--adb", default="adb", help="ADB executable path or name")
    run_cmd.add_argument("--spool-root", type=Path, default=None, help="Uploader spool root (e.g. captures)")
    run_cmd.add_argument(
        "--backend-origin",
        default=None,
        help="Canonical backend origin for uploader spool binding (required when --spool-root is set)",
    )
    run_cmd.add_argument(
        "--init-spool",
        action="store_true",
        help="Initialize uploader spool binding if not already bound",
    )
    run_cmd.add_argument(
        "--debug-dir",
        type=Path,
        default=None,
        help="Isolated directory for failure debug screenshots/JSON (must be outside --spool-root)",
    )
    run_cmd.add_argument(
        "--matcher",
        choices=("auto", "opencv", "pillow"),
        default="auto",
        help="Visual template matcher backend",
    )

    record_cmd = sub.add_parser(
        "record",
        help="Record Before -> Input -> After steps to an isolated recording directory",
    )
    record_cmd.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Recordings root directory (must be outside --spool-root)",
    )
    record_cmd.add_argument("--name", required=True, help="Recording session name")
    record_cmd.add_argument("--recording-id", default=None, help="Optional safe recording id (default: random UUID)")
    record_cmd.add_argument(
        "--scenario",
        type=Path,
        default=None,
        help="Optional scenario JSON/YAML whose states label before/after screens",
    )
    record_cmd.add_argument("--serial", default=None, help="Target ADB device serial")
    record_cmd.add_argument("--adb", default="adb", help="ADB executable path or name")
    record_cmd.add_argument(
        "--spool-root",
        type=Path,
        default=None,
        help="Uploader spool root used to guard --output-dir isolation",
    )
    record_cmd.add_argument(
        "--action",
        action="append",
        default=[],
        metavar="SPEC",
        help="Repeatable: tap:x,y | swipe:x1,y1,x2,y2,ms | keyevent:CODE | text:STR | noop",
    )
    record_cmd.add_argument(
        "--matcher",
        choices=("auto", "opencv", "pillow"),
        default="auto",
        help="Visual template matcher backend (used with --scenario)",
    )

    replay_cmd = sub.add_parser(
        "replay",
        help="Replay a persisted recording and validate states via bounded polling",
    )
    replay_cmd.add_argument("recording_dir", type=Path, help="Path to recorded session directory")
    replay_cmd.add_argument(
        "--scenario",
        type=Path,
        required=True,
        help="Scenario JSON defining states used for replay validation",
    )
    replay_cmd.add_argument("--serial", default=None, help="Target ADB device serial")
    replay_cmd.add_argument("--adb", default="adb", help="ADB executable path or name")
    replay_cmd.add_argument(
        "--failure-dir",
        type=Path,
        default=None,
        help="Isolated directory for replay reports and failure screenshots (outside --spool-root)",
    )
    replay_cmd.add_argument(
        "--spool-root",
        type=Path,
        default=None,
        help="Uploader spool root used to guard --failure-dir isolation",
    )
    replay_cmd.add_argument(
        "--matcher",
        choices=("auto", "opencv", "pillow"),
        default="auto",
        help="Visual template matcher backend",
    )
    replay_cmd.add_argument("--timeout-s", type=float, default=10.0, help="Bounded poll timeout seconds")
    replay_cmd.add_argument("--interval-s", type=float, default=0.5, help="Bounded poll interval seconds")
    replay_cmd.add_argument("--max-attempts", type=int, default=20, help="Bounded poll max attempts")
    replay_cmd.add_argument(
        "--continue-on-failure",
        action="store_true",
        help="Continue replaying remaining steps after a step fails",
    )
    replay_cmd.add_argument(
        "--allow-unlabeled-after",
        action="store_true",
        help="Replay steps lacking a recorded after_state (observe-only) instead of failing before input",
    )

    draft_cmd = sub.add_parser(
        "generate-draft",
        help="Generate reviewable transition/template candidates and a Phase 4 scenario draft",
    )
    draft_cmd.add_argument("recording_dir", type=Path, help="Path to recorded session directory")
    draft_cmd.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Output directory for templates/, candidates.json, and scenario_draft.json",
    )
    draft_cmd.add_argument(
        "--spool-root",
        type=Path,
        default=None,
        help="Uploader spool root used to guard --output-dir isolation",
    )
    draft_cmd.add_argument("--crop-size", type=int, default=48, help="Template crop size in pixels")
    draft_cmd.add_argument("--roi-padding", type=int, default=16, help="ROI padding around crop in pixels")
    draft_cmd.add_argument("--threshold", type=float, default=0.85, help="Default anchor match threshold")

    goto_cmd = sub.add_parser(
        "goto-state",
        help="Navigate to a target screen state using StateGraph shortest path and bounded recovery",
    )
    goto_cmd.add_argument(
        "graph",
        type=Path,
        nargs="?",
        default=None,
        help="Path to StateGraph JSON/YAML file (mutually exclusive with --candidates)",
    )
    goto_cmd.add_argument(
        "--candidates",
        type=Path,
        default=None,
        help="Phase 5 candidates.json (from generate-draft) used to build the graph instead of a graph file",
    )
    goto_cmd.add_argument(
        "--scenario",
        type=Path,
        required=True,
        help="Scenario JSON defining visual states used by StateDetector",
    )
    goto_cmd.add_argument("--target", required=True, help="Target state name registered in graph")
    goto_cmd.add_argument("--serial", default=None, help="Target ADB device serial")
    goto_cmd.add_argument("--adb", default="adb", help="ADB executable path or name")
    goto_cmd.add_argument(
        "--debug-dir",
        type=Path,
        default=None,
        help="Isolated directory for navigation report and recovery/failure diagnostics (outside --spool-root)",
    )
    goto_cmd.add_argument(
        "--spool-root",
        type=Path,
        default=None,
        help="Uploader spool root used to guard --debug-dir isolation",
    )
    goto_cmd.add_argument(
        "--matcher",
        choices=("auto", "opencv", "pillow"),
        default="auto",
        help="Visual template matcher backend",
    )
    goto_cmd.add_argument("--timeout-s", type=float, default=10.0, help="Bounded poll timeout seconds")
    goto_cmd.add_argument("--interval-s", type=float, default=0.5, help="Bounded poll interval seconds")
    goto_cmd.add_argument("--max-attempts", type=int, default=20, help="Bounded poll max attempts")
    goto_cmd.add_argument(
        "--max-recovery",
        type=int,
        default=3,
        help="Maximum bounded recovery attempts on unexpected or uncertain state",
    )
    goto_cmd.add_argument(
        "--recovery-keyevent",
        action="append",
        default=[],
        help="Optional fallback ADB keyevent (e.g. KEYCODE_BACK) for uncertain-state recovery",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    try:
        if args.command == "devices":
            adapter = AdbBlackBoxAdapter(adb_executable=args.adb)
            devices = adapter.list_devices()
            payload = {
                "devices": [
                    {
                        "serial": dev.serial,
                        "state": dev.state,
                        "model": dev.model,
                        "transport": dev.transport,
                    }
                    for dev in devices
                ]
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        if args.command == "screenshot":
            if args.spool_root is not None:
                assert_path_outside_spool(args.output, args.spool_root, label="output")
            adapter = AdbBlackBoxAdapter(serial=args.serial, adb_executable=args.adb)
            frame = adapter.capture_screenshot()
            _atomic_write_png(args.output, frame.image_bytes)
            payload = {
                "output": str(args.output),
                "width": frame.width,
                "height": frame.height,
                "media_type": frame.media_type,
                "bytes": len(frame.image_bytes),
                "device_id": frame.device_id,
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        if args.command == "detect-state":
            scenario = load_scenario(args.scenario)
            matcher = _build_matcher(args.matcher)
            detector = StateDetector(
                scenario.states,
                template_matcher=matcher,
                ambiguity_margin=scenario.ambiguity_margin,
            )
            adapter = AdbBlackBoxAdapter(serial=args.serial, adb_executable=args.adb)
            frame = adapter.capture_screenshot()
            detection = detector.detect(frame)
            payload = detection.to_dict()
            payload["scenario"] = scenario.name
            payload["device_id"] = frame.device_id
            payload["matcher_backend"] = detector.matcher_backend
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        if args.command == "validate-scenario":
            scenario = load_scenario(args.scenario)
            matcher = _build_matcher(args.matcher)
            checkpoint_count = sum(1 for step in scenario.steps if step.checkpoint is not None)
            payload = {
                "valid": True,
                "scenario": scenario.name,
                "states": len(scenario.states),
                "steps": len(scenario.steps),
                "checkpoints": checkpoint_count,
                "matcher_backend": matcher.backend_name,
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        if args.command in {"run", "run-scenario"}:
            scenario = load_scenario(args.scenario)
            matcher = _build_matcher(args.matcher)
            detector = StateDetector(
                scenario.states,
                template_matcher=matcher,
                ambiguity_margin=scenario.ambiguity_margin,
            )
            adapter = AdbBlackBoxAdapter(serial=args.serial, adb_executable=args.adb)
            sink: UploadSpoolCheckpointSink | None = None
            if args.spool_root is not None:
                if args.debug_dir is not None:
                    assert_debug_dir_outside_spool(args.debug_dir, args.spool_root)
                if not args.backend_origin:
                    parser.error("--backend-origin is required when --spool-root is provided")
                sink = UploadSpoolCheckpointSink.for_spool(
                    args.spool_root,
                    args.backend_origin,
                    initialize=bool(args.init_spool),
                )
            runner = ScenarioRunner(
                adapter,
                detector,
                checkpoint_sink=sink,
                debug_dir=args.debug_dir,
                spool_root=args.spool_root,
            )
            result = runner.run(scenario)
            payload = {
                "run_id": result.run_id,
                "scenario": result.scenario_name,
                "device_id": result.device_id,
                "adapter_kind": result.adapter_kind,
                "success": result.success,
                "failed_step": result.failed_step,
                "checkpoints": [
                    {
                        "name": cp.checkpoint_name,
                        "client_upload_id": cp.client_upload_id,
                        "screen_state": cp.screen_state,
                        "item_dir": str(cp.item_dir),
                    }
                    for cp in result.checkpoints
                ],
                "steps": [
                    {
                        "name": step.step_name,
                        "success": step.success,
                        "attempts": step.attempts,
                        "elapsed_s": round(step.elapsed_s, 4),
                        "detected_state": step.detected_state,
                        "reason": step.reason,
                        "error": step.error,
                    }
                    for step in result.steps
                ],
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0 if result.success else 1

        if args.command == "record":
            if args.spool_root is not None:
                assert_path_outside_spool(args.output_dir, args.spool_root, label="output_dir")
            actions = [parse_action_spec(spec) for spec in args.action]
            detector = None
            if args.scenario is not None:
                scenario = load_scenario(args.scenario)
                detector = StateDetector(
                    scenario.states,
                    template_matcher=_build_matcher(args.matcher),
                    ambiguity_margin=scenario.ambiguity_margin,
                )
            adapter = AdbBlackBoxAdapter(serial=args.serial, adb_executable=args.adb)
            recorder = ActionRecorder(
                adapter,
                args.output_dir,
                session_name=args.name,
                recording_id=args.recording_id,
                detector=detector,
                spool_root=args.spool_root,
            )
            for action in actions:
                recorder.record_step(action)
            session = recorder.finalize()
            payload = {
                "recording_id": session.recording_id,
                "recording_dir": str(session.recording_dir),
                "recording_path": str(session.recording_dir / "recording.json"),
                "name": session.name,
                "device_id": session.device_id,
                "steps": len(session.steps),
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        if args.command == "replay":
            if args.spool_root is not None and args.failure_dir is not None:
                assert_path_outside_spool(args.failure_dir, args.spool_root, label="failure_dir")
            scenario = load_scenario(args.scenario)
            matcher = _build_matcher(args.matcher)
            detector = StateDetector(
                scenario.states,
                template_matcher=matcher,
                ambiguity_margin=scenario.ambiguity_margin,
            )
            adapter = AdbBlackBoxAdapter(serial=args.serial, adb_executable=args.adb)
            polling = PollingPolicy(
                timeout_s=args.timeout_s,
                interval_s=args.interval_s,
                max_attempts=args.max_attempts,
            )
            replayer = RecordingReplayer(
                adapter,
                detector,
                polling=polling,
                failure_dir=args.failure_dir,
                spool_root=args.spool_root,
                stop_on_failure=not bool(args.continue_on_failure),
            )
            report = replayer.replay(
                args.recording_dir,
                require_expected_after_state=not args.allow_unlabeled_after,
            )
            payload = report.to_dict()
            if report.report_path is not None:
                payload["report_path"] = str(report.report_path)
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0 if report.success else 1

        if args.command == "generate-draft":
            generated = generate_scenario_draft(
                args.recording_dir,
                args.output_dir,
                spool_root=args.spool_root,
                crop_size=args.crop_size,
                roi_padding=args.roi_padding,
                default_threshold=args.threshold,
            )
            payload = {
                "output_dir": str(generated.output_dir),
                "scenario_draft": str(generated.scenario_draft_path),
                "candidates": str(generated.candidates_path),
                "templates": [str(p) for p in generated.template_paths],
                "states": generated.state_count,
                "transitions": generated.transition_count,
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        if args.command == "goto-state":
            if args.spool_root is not None and args.debug_dir is not None:
                assert_path_outside_spool(args.debug_dir, args.spool_root, label="debug_dir")
            if (args.graph is None) == (args.candidates is None):
                raise ScenarioConfigError(
                    "goto-state requires exactly one of a graph file argument or --candidates <candidates.json>"
                )
            if args.candidates is not None:
                graph = StateGraph.from_candidates_json(args.candidates)
            else:
                graph = load_state_graph(args.graph)
            scenario = load_scenario(args.scenario)
            matcher = _build_matcher(args.matcher)
            detector = StateDetector(
                scenario.states,
                template_matcher=matcher,
                ambiguity_margin=scenario.ambiguity_margin,
            )
            adapter = AdbBlackBoxAdapter(serial=args.serial, adb_executable=args.adb)
            polling = PollingPolicy(
                timeout_s=args.timeout_s,
                interval_s=args.interval_s,
                max_attempts=args.max_attempts,
            )
            recovery_actions = tuple(InputAction.keyevent(k) for k in args.recovery_keyevent)
            navigator = StateNavigator(
                adapter,
                detector,
                graph,
                polling=polling,
                max_recovery_attempts=args.max_recovery,
                recovery_actions=recovery_actions,
                debug_dir=args.debug_dir,
                spool_root=args.spool_root,
            )
            result = navigator.goto_state(args.target)
            print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
            return 0 if result.success else 1

    except VisualAutomationError as exc:
        print(json.dumps({"error": type(exc).__name__, "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2

    return 2
