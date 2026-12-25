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
    DismissPopupSpec,
    ExpectedOrientation,
    InputAction,
    NormalizedRegion,
    PollingPolicy,
    Region,
    Resolution,
    ScenarioSpec,
    ScenarioStep,
    StateSpec,
    UiScaleMode,
    WatchRegionSpec,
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


def _parse_normalized_region(raw: Any, label: str) -> NormalizedRegion | None:
    if raw is None:
        return None
    _require_mapping(raw, label)
    try:
        return NormalizedRegion.from_dict(raw)
    except ScenarioConfigError as exc:
        raise ScenarioConfigError(f"{label}: {exc}") from exc


def _parse_reference_resolution(raw: Any, label: str) -> Resolution | None:
    if raw is None:
        return None
    _require_mapping(raw, label)
    try:
        return Resolution.from_dict(raw)
    except ScenarioConfigError as exc:
        raise ScenarioConfigError(f"{label}: {exc}") from exc


def _parse_expected_orientation(raw: Any, label: str) -> ExpectedOrientation:
    if raw is None:
        return ExpectedOrientation.ANY
    if not isinstance(raw, str):
        raise ScenarioConfigError(f"{label} must be one of {[o.value for o in ExpectedOrientation]}")
    try:
        return ExpectedOrientation(raw)
    except ValueError as exc:
        raise ScenarioConfigError(
            f"{label} must be one of {[o.value for o in ExpectedOrientation]}, got {raw!r}"
        ) from exc


_REGION_KEYS = ("x", "y", "width", "height")


def _parse_ignore_region(raw: Any, label: str) -> Region | NormalizedRegion:
    """Parse one ignore region in one of three explicit forms.

    - ``{"normalized_region": {x, y, width, height}}`` -> :class:`NormalizedRegion`
    - ``{"region": {x, y, width, height}}`` -> pixel :class:`Region`
    - ``{x, y, width, height[, "normalized": bool]}`` -> ``NormalizedRegion`` when
      ``normalized`` is ``true``, otherwise pixel ``Region`` (no implicit float sniffing).
    """
    obj = _require_mapping(raw, label)
    wrapper_keys = [key for key in ("normalized_region", "region") if key in obj]
    if wrapper_keys:
        if len(wrapper_keys) > 1:
            raise ScenarioConfigError(f"{label} must not define both region and normalized_region")
        extra = sorted(str(key) for key in obj if key not in wrapper_keys)
        if extra:
            raise ScenarioConfigError(f"{label} has unexpected keys {extra}")
        key = wrapper_keys[0]
        if obj[key] is None:
            # Explicit null wrappers would otherwise yield None and be dropped/misused.
            raise ScenarioConfigError(f"{label}.{key} must be an object, not null")
        if key == "normalized_region":
            normalized = _parse_normalized_region(obj[key], f"{label}.normalized_region")
            assert normalized is not None
            return normalized
        region = _parse_region(obj[key], f"{label}.region")
        assert region is not None
        return region

    unknown = sorted(str(key) for key in obj if key not in (*_REGION_KEYS, "normalized"))
    if unknown:
        raise ScenarioConfigError(f"{label} has unknown keys {unknown}")
    normalized = obj.get("normalized", False)
    if type(normalized) is not bool:
        raise ScenarioConfigError(f"{label}.normalized must be a boolean")
    coords = {key: obj[key] for key in _REGION_KEYS if key in obj}
    if normalized:
        return _parse_normalized_region(coords, label)  # type: ignore[return-value]
    if any(isinstance(value, float) for value in coords.values()):
        raise ScenarioConfigError(
            f"{label} has float coordinates; set \"normalized\": true for a normalized region "
            "or use integer pixel coordinates"
        )
    region = _parse_region(coords, label)
    assert region is not None
    return region


def _parse_ignore_regions(raw: Any, label: str) -> tuple[Region | NormalizedRegion, ...]:
    if raw is None:
        return ()
    items = _require_list(raw, label)
    return tuple(_parse_ignore_region(item, f"{label}[{idx}]") for idx, item in enumerate(items))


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
        normalized_region=_parse_normalized_region(
            obj.get("normalized_region"), f"{label}.normalized_region"
        ),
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
        # Normalized TAP (nx, ny) / SWIPE (nx, ny, nx2, ny2); InputAction enforces
        # "pixel XOR normalized" and rejects normalized fields on other kinds.
        nx=obj.get("nx"),
        ny=obj.get("ny"),
        nx2=obj.get("nx2"),
        ny2=obj.get("ny2"),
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


def _parse_watch_regions(raw: Any, label: str) -> tuple[WatchRegionSpec, ...]:
    if raw is None:
        return ()
    items = _require_list(raw, label)
    specs: list[WatchRegionSpec] = []
    seen: set[str] = set()
    for idx, item in enumerate(items):
        item_label = f"{label}[{idx}]"
        obj = _require_mapping(item, item_label)
        region = _parse_region(obj.get("region"), f"{item_label}.region")
        normalized_region = _parse_normalized_region(
            obj.get("normalized_region"), f"{item_label}.normalized_region"
        )
        if region is None and normalized_region is None:
            raise ScenarioConfigError(f"{item_label}.region or normalized_region is required")
        for key in ("check_visual", "check_ocr", "expect_change"):
            if key in obj and type(obj[key]) is not bool:
                raise ScenarioConfigError(f"{item_label}.{key} must be a boolean")
        spec = WatchRegionSpec(
            name=obj.get("name", ""),
            region=region,
            normalized_region=normalized_region,
            check_visual=obj.get("check_visual", True),
            visual_threshold=obj.get("visual_threshold", 0.98),
            check_ocr=obj.get("check_ocr", True),
            expected_text=obj.get("expected_text"),
            expect_change=obj.get("expect_change", False),
        )
        if spec.name in seen:
            raise ScenarioConfigError(f"{label} has duplicate watch region name '{spec.name}'")
        seen.add(spec.name)
        specs.append(spec)
    return tuple(specs)


def _parse_step(
    raw: Any,
    label: str,
    *,
    base_dir: Path | None = None,
    allow_external_templates: bool = False,
) -> ScenarioStep:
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
    ties = obj.get("tie_states", [])
    if not isinstance(ties, list):
        raise ScenarioConfigError(f"{label}.tie_states must be a list")
    delay_raw = obj.get("delay_before_s", 0.0)
    if isinstance(delay_raw, bool) or not isinstance(delay_raw, (int, float)):
        raise ScenarioConfigError(f"{label}.delay_before_s must be a number")
    tap_target_raw = obj.get("tap_target")
    tap_target: AnchorSpec | None = None
    if tap_target_raw is not None:
        tap_target = _parse_anchor(
            tap_target_raw,
            base_dir=base_dir,
            allow_external_templates=allow_external_templates,
            label=f"{label}.tap_target",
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
        watch_regions=_parse_watch_regions(obj.get("watch_regions"), f"{label}.watch_regions"),
        delay_before_s=float(delay_raw),
        tap_target=tap_target,
        tie_states=tuple(str(item) for item in ties),
    )


_DISMISS_POPUP_KEYS = frozenset({"name", "anchor", "tap_action", "action", "max_attempts"})


def _parse_dismiss_popups(
    raw: Any,
    *,
    base_dir: Path | None,
    allow_external_templates: bool,
    label: str,
) -> tuple[DismissPopupSpec, ...]:
    """Parse the optional top-level ``dismiss_popups`` list (PLAN-GAP-05).

    Each entry: ``name``, ``anchor`` (same schema as state anchors), optional
    ``tap_action`` (alias ``action``; pixel or normalized TAP) and optional
    ``max_attempts`` (integer 1..3, default 3). Unknown keys are rejected.
    """
    if raw is None:
        return ()
    items = _require_list(raw, label)
    specs: list[DismissPopupSpec] = []
    for idx, item in enumerate(items):
        item_label = f"{label}[{idx}]"
        obj = _require_mapping(item, item_label)
        unknown = sorted(str(key) for key in obj if key not in _DISMISS_POPUP_KEYS)
        if unknown:
            raise ScenarioConfigError(f"{item_label} has unknown keys {unknown}")
        if "tap_action" in obj and "action" in obj:
            raise ScenarioConfigError(f"{item_label} must not define both tap_action and action")
        if obj.get("anchor") is None:
            raise ScenarioConfigError(f"{item_label}.anchor is required")
        anchor = _parse_anchor(
            obj["anchor"],
            base_dir=base_dir,
            allow_external_templates=allow_external_templates,
            label=f"{item_label}.anchor",
        )
        action_key = "tap_action" if "tap_action" in obj else "action"
        raw_action = obj.get(action_key)
        tap_action = (
            _parse_action(raw_action, f"{item_label}.{action_key}")
            if raw_action is not None
            else None
        )
        max_attempts = obj.get("max_attempts", 3)
        if type(max_attempts) is not int or not 1 <= max_attempts <= 3:
            raise ScenarioConfigError(f"{item_label}.max_attempts must be an integer in [1, 3]")
        specs.append(
            DismissPopupSpec(
                name=obj.get("name", ""),
                anchor=anchor,
                tap_action=tap_action,
                max_attempts=max_attempts,
            )
        )
    return tuple(specs)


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
        _parse_step(
            item,
            label=f"scenario.steps[{idx}]",
            base_dir=base_dir,
            allow_external_templates=allow_external_templates,
        )
        for idx, item in enumerate(raw_steps)
    )
    ui_scale_mode_raw = obj.get("ui_scale_mode")
    if ui_scale_mode_raw is None:
        ui_scale_mode = UiScaleMode.STRETCH
    elif isinstance(ui_scale_mode_raw, str):
        try:
            ui_scale_mode = UiScaleMode(ui_scale_mode_raw)
        except ValueError as exc:
            raise ScenarioConfigError(
                f"scenario.ui_scale_mode must be one of {[m.value for m in UiScaleMode]}"
            ) from exc
    else:
        raise ScenarioConfigError("scenario.ui_scale_mode must be a string")
    return ScenarioSpec(
        name=obj.get("name", ""),
        states=states,
        steps=steps,
        ambiguity_margin=obj.get("ambiguity_margin", 0.05),
        reference_resolution=_parse_reference_resolution(
            obj.get("reference_resolution"), "scenario.reference_resolution"
        ),
        expected_orientation=_parse_expected_orientation(
            obj.get("expected_orientation"), "scenario.expected_orientation"
        ),
        ignore_regions=_parse_ignore_regions(obj.get("ignore_regions"), "scenario.ignore_regions"),
        dismiss_popups=_parse_dismiss_popups(
            obj.get("dismiss_popups"),
            base_dir=base_dir,
            allow_external_templates=allow_external_templates,
            label="scenario.dismiss_popups",
        ),
        ui_scale_mode=ui_scale_mode,
        app_id=obj.get("app_id"),
        platform=obj.get("platform"),
        variants=_parse_variants(
            obj.get("variants"),
            name=obj.get("name", ""),
            base_dir=base_dir,
            allow_external_templates=allow_external_templates,
        ),
    )


def _parse_variants(
    raw: Any, *, name: Any, base_dir: Path | None, allow_external_templates: bool
) -> tuple[ScenarioSpec, ...]:
    """The same scenario recorded on other devices; each entry is a scenario that takes over the name."""
    if raw is None:
        return ()
    specs = []
    for idx, item in enumerate(_require_list(raw, "scenario.variants")):
        obj = _require_mapping(item, f"scenario.variants[{idx}]")
        if obj.get("variants") is not None:
            raise ScenarioConfigError(f"scenario.variants[{idx}] must not have its own variants")
        try:
            specs.append(parse_scenario_dict(
                {**obj, "name": name}, base_dir=base_dir, allow_external_templates=allow_external_templates
            ))
        except ScenarioConfigError as exc:
            raise ScenarioConfigError(f"scenario.variants[{idx}]: {exc}") from exc
    return tuple(specs)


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
