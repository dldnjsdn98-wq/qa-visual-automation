"""JSON/YAML scenario loader with safe relative template path resolution."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from ..core.errors import ScenarioConfigError
from ..core.models import (
    ActionKind,
    AnchorKind,
    AnchorRole,
    AnchorSpec,
    CheckpointSpec,
    InputAction,
    PollingPolicy,
    Region,
    ScenarioSpec,
    ScenarioStep,
    StateSpec,
)


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ScenarioConfigError(f"{label} must be an object")
    return value


def _require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise ScenarioConfigError(f"{label} must be a list")
    return value


def _parse_region(raw: Any, label: str) -> Region | None:
    if raw is None:
        return None
    obj = _require_mapping(raw, label)
    try:
        return Region(
            x=obj["x"],
            y=obj["y"],
            width=obj["width"],
            height=obj["height"],
        )
    except KeyError as exc:
        raise ScenarioConfigError(f"{label} is missing required key {exc}") from exc


def _resolve_template_path(
    raw_path: Any,
    *,
    base_dir: Path | None,
    allow_external_templates: bool,
    label: str,
) -> Path | None:
    if raw_path is None:
        return None
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ScenarioConfigError(f"{label} must be a non-empty path string")
    if "\x00" in raw_path:
        raise ScenarioConfigError(f"{label} must not contain NUL bytes")
    try:
        candidate = Path(raw_path)
        if base_dir is not None and not candidate.is_absolute():
            resolved_base = base_dir.resolve()
            resolved = (resolved_base / candidate).resolve()
            if not allow_external_templates and not resolved.is_relative_to(resolved_base):
                raise ScenarioConfigError(
                    f"{label} escapes scenario base directory: {raw_path!r}"
                )
            return resolved
        if base_dir is not None and not allow_external_templates:
            resolved_base = base_dir.resolve()
            resolved = candidate.resolve()
            if not resolved.is_relative_to(resolved_base):
                raise ScenarioConfigError(
                    f"{label} points outside scenario base directory: {raw_path!r}"
                )
            return resolved
        return candidate
    except ScenarioConfigError:
        raise
    except (ValueError, OSError) as exc:
        raise ScenarioConfigError(f"{label} is not a valid path: {exc}") from exc


def _parse_anchor(
    raw: Any,
    *,
    base_dir: Path | None,
    allow_external_templates: bool,
    label: str,
) -> AnchorSpec:
    obj = _require_mapping(raw, label)
    try:
        role = AnchorRole(str(obj.get("role", AnchorRole.REQUIRED.value)))
    except ValueError as exc:
        raise ScenarioConfigError(f"{label}.role is invalid") from exc
    try:
        kind = AnchorKind(str(obj.get("kind", AnchorKind.TEMPLATE.value)))
    except ValueError as exc:
        raise ScenarioConfigError(f"{label}.kind is invalid") from exc

    template_path = _resolve_template_path(
        obj.get("template_path"),
        base_dir=base_dir,
        allow_external_templates=allow_external_templates,
        label=f"{label}.template_path",
    )
    return AnchorSpec(
        name=obj.get("name", ""),
        role=role,
        kind=kind,
        threshold=obj.get("threshold", 0.85),
        region=_parse_region(obj.get("region"), f"{label}.region"),
        template_path=template_path,
        ocr_text=obj.get("ocr_text"),
        ocr_regex=obj.get("ocr_regex"),
        ocr_case_sensitive=bool(obj.get("ocr_case_sensitive", False)),
        weight=obj.get("weight", 1.0),
    )


def _parse_state(
    raw: Any,
    *,
    base_dir: Path | None,
    allow_external_templates: bool,
    label: str,
) -> StateSpec:
    obj = _require_mapping(raw, label)
    raw_anchors = _require_list(obj.get("anchors"), f"{label}.anchors")
    anchors = tuple(
        _parse_anchor(
            item,
            base_dir=base_dir,
            allow_external_templates=allow_external_templates,
            label=f"{label}.anchors[{idx}]",
        )
        for idx, item in enumerate(raw_anchors)
    )
    return StateSpec(
        name=obj.get("name", ""),
        anchors=anchors,
        min_optional_matches=obj.get("min_optional_matches", 0),
    )


def _parse_action(raw: Any, label: str) -> InputAction:
    obj = _require_mapping(raw, label)
    try:
        kind = ActionKind(str(obj.get("kind", "")))
    except ValueError as exc:
        raise ScenarioConfigError(f"{label}.kind is invalid") from exc
    keycode = obj.get("keycode")
    if keycode is not None:
        keycode = str(keycode).upper()
    return InputAction(
        kind=kind,
        x=obj.get("x"),
        y=obj.get("y"),
        x2=obj.get("x2"),
        y2=obj.get("y2"),
        duration_ms=obj.get("duration_ms"),
        keycode=keycode,
        text=obj.get("text"),
    )


def _parse_polling(raw: Any, label: str) -> PollingPolicy:
    if raw is None:
        return PollingPolicy()
    obj = _require_mapping(raw, label)
    return PollingPolicy(
        timeout_s=obj.get("timeout_s", 10.0),
        interval_s=obj.get("interval_s", 0.5),
        max_attempts=obj.get("max_attempts", 20),
    )


def _parse_checkpoint(raw: Any, label: str) -> CheckpointSpec | None:
    if raw is None:
        return None
    obj = _require_mapping(raw, label)
    extra = obj.get("extra_metadata", {})
    if not isinstance(extra, Mapping):
        raise ScenarioConfigError(f"{label}.extra_metadata must be an object")
    return CheckpointSpec(
        name=obj.get("name", ""),
        project_id=obj.get("project_id", ""),
        build_id=obj.get("build_id", ""),
        locale_id=obj.get("locale_id", ""),
        category_id=obj.get("category_id", ""),
        situation_id=obj.get("situation_id", ""),
        original_filename=obj.get("original_filename"),
        extra_metadata=dict(extra),
    )


def _parse_step(raw: Any, label: str) -> ScenarioStep:
    obj = _require_mapping(raw, label)
    after = _require_list(obj.get("expected_after_states"), f"{label}.expected_after_states")
    before = obj.get("expected_before_states", [])
    if not isinstance(before, list):
        raise ScenarioConfigError(f"{label}.expected_before_states must be a list")
    pre_poll = (
        _parse_polling(obj.get("precondition_polling"), f"{label}.precondition_polling")
        if obj.get("precondition_polling") is not None
        else None
    )
    return ScenarioStep(
        name=obj.get("name", ""),
        action=_parse_action(obj.get("action"), f"{label}.action"),
        expected_after_states=tuple(str(item) for item in after),
        polling=_parse_polling(obj.get("polling"), f"{label}.polling"),
        expected_before_states=tuple(str(item) for item in before),
        precondition_polling=pre_poll,
        checkpoint=_parse_checkpoint(obj.get("checkpoint"), f"{label}.checkpoint"),
        continue_on_failure=bool(obj.get("continue_on_failure", False)),
    )


def parse_scenario_dict(
    data: Mapping[str, Any],
    *,
    base_dir: Path | None = None,
    allow_external_templates: bool = False,
) -> ScenarioSpec:
    """Parse an in-memory JSON-like mapping into a validated ScenarioSpec."""
    obj = _require_mapping(data, "scenario")
    raw_states = _require_list(obj.get("states"), "scenario.states")
    raw_steps = _require_list(obj.get("steps"), "scenario.steps")
    states = tuple(
        _parse_state(
            item,
            base_dir=base_dir,
            allow_external_templates=allow_external_templates,
            label=f"scenario.states[{idx}]",
        )
        for idx, item in enumerate(raw_states)
    )
    steps = tuple(
        _parse_step(item, label=f"scenario.steps[{idx}]")
        for idx, item in enumerate(raw_steps)
    )
    return ScenarioSpec(
        name=obj.get("name", ""),
        states=states,
        steps=steps,
        ambiguity_margin=obj.get("ambiguity_margin", 0.05),
    )


def load_structured_file(
    path: str | Path,
    *,
    label: str = "config",
    max_bytes: int = 10 * 1024 * 1024,
) -> Mapping[str, Any]:
    """Load a UTF-8 JSON or YAML mapping safely without following symlinks."""
    raw_str = str(path)
    if "\x00" in raw_str:
        raise ScenarioConfigError(f"{label} path must not contain NUL bytes")
    file_path = Path(path)
    if file_path.is_symlink():
        raise ScenarioConfigError(f"{label} file must not be a symlink: {file_path}")
    for ancestor in file_path.parents:
        if ancestor.exists() and ancestor.is_symlink():
            raise ScenarioConfigError(f"{label} ancestor must not be a symlink: {ancestor}")
    if not file_path.is_file():
        raise ScenarioConfigError(f"{label} file does not exist: {file_path}")
    try:
        if file_path.stat().st_size > max_bytes:
            raise ScenarioConfigError(f"{label} file exceeds maximum allowed size")
        raw_text = file_path.read_text(encoding="utf-8")
    except ScenarioConfigError:
        raise
    except OSError as exc:
        raise ScenarioConfigError(f"Failed to read {label} file '{file_path}': {exc}") from exc

    suffix = file_path.suffix.lower()
    if suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ScenarioConfigError(
                f"PyYAML is required to load YAML {label} file '{file_path}'"
            ) from exc
        try:
            parsed = yaml.safe_load(raw_text)
        except yaml.YAMLError as exc:
            raise ScenarioConfigError(f"Invalid YAML in {label} file '{file_path}': {exc}") from exc
    else:
        try:
            parsed = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ScenarioConfigError(f"Invalid JSON in {label} file '{file_path}': {exc}") from exc

    if not isinstance(parsed, Mapping):
        raise ScenarioConfigError(f"{label} root must be an object")
    return parsed


def load_scenario(
    path: str | Path,
    *,
    allow_external_templates: bool = False,
) -> ScenarioSpec:
    """Load and validate a ScenarioSpec from a UTF-8 JSON or YAML file."""
    file_path = Path(path)
    parsed = load_structured_file(file_path, label="scenario")
    return parse_scenario_dict(
        parsed,
        base_dir=file_path.parent,
        allow_external_templates=allow_external_templates,
    )


def load_scenario_json(
    path: str | Path,
    *,
    allow_external_templates: bool = False,
) -> ScenarioSpec:
    """Load and validate a ScenarioSpec from a UTF-8 JSON file."""
    file_path = Path(path)
    try:
        raw_text = file_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ScenarioConfigError(f"Failed to read scenario file '{file_path}': {exc}") from exc
    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ScenarioConfigError(f"Invalid JSON in scenario file '{file_path}': {exc}") from exc
    return parse_scenario_dict(
        parsed,
        base_dir=file_path.parent,
        allow_external_templates=allow_external_templates,
    )
