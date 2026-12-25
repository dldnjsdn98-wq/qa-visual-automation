import math
import re
from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import field_validator, model_validator
from .common import Closed, Patch, Audit, Slug, Name, Description
from backend.app.errors import DomainError


class ProjectCreate(Closed):
    slug: Slug
    name: Name
    description: Description = None


class ProjectPatch(Patch):
    name: Name = None
    description: Description = None


class Project(ProjectCreate, Audit):
    description: Description


class BuildCreate(Closed):
    label: Name
    description: Description = None


class BuildPatch(Patch):
    description: Description


class Build(BuildCreate, Audit):
    project_id: UUID
    description: Description


class LocaleCreate(Closed):
    code: str
    name: Name

    @field_validator("code")
    @classmethod
    def canonical_code(cls, value):
        match = re.fullmatch(r"([A-Za-z]{2,3})(?:-([A-Za-z]{4}))?(?:-([A-Za-z]{2}|[0-9]{3}))?", value)
        if not match:
            raise DomainError(code="UNSUPPORTED_LOCALE_CODE", field="body.code", reason="unsupported locale code")
        language, script, region = match.groups()
        return "-".join(p for p in [language.lower(), script.title() if script else None, region.upper() if region else None] if p)


class LocalePatch(Patch):
    name: Name


class Locale(LocaleCreate, Audit):
    project_id: UUID


class CategoryCreate(Closed):
    slug: Slug
    name: Name


class CategoryPatch(Patch):
    name: Name


class Category(CategoryCreate, Audit):
    project_id: UUID


class SituationCreate(CategoryCreate):
    category_id: UUID
    description: Description = None


class SituationPatch(ProjectPatch):
    pass


class Situation(SituationCreate, Audit):
    project_id: UUID
    description: Description


# --- M1-1a: DB-backed 1:1 project profile -----------------------------------

ProjectProfilePreset = Literal["landscape_game", "portrait_app", "cross_platform", "custom"]
ProjectPlatform = Literal["android", "ios", "both"]
ExpectedOrientation = Literal["landscape", "portrait", "any"]

# Same pattern as services.device_manager.PACKAGE_RE; duplicated so the schema
# layer does not import the device/adb service (and its agent dependencies).
PACKAGE_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+$")
IOS_BUNDLE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{1,254}$")
OCR_LANG_RE = re.compile(r"^[A-Za-z]{2,3}([-_][A-Za-z0-9]{2,8})?$")
REFERENCE_MAX = 100000
NOTES_MAX = 1000
ARTIFACT_PATH_MAX = 512

PROJECT_PROFILE_PRESETS: dict[str, dict] = {
    "landscape_game": {"platform": "both", "expected_orientation": "landscape", "reference_width": 1920, "reference_height": 1080, "visual_threshold": 0.98, "default_ocr_language": "ko"},
    "portrait_app": {"platform": "android", "expected_orientation": "portrait", "reference_width": 1080, "reference_height": 2400, "visual_threshold": 0.98, "default_ocr_language": "ko"},
    "cross_platform": {"platform": "both", "expected_orientation": "any", "reference_width": 1920, "reference_height": 1080, "visual_threshold": 0.97, "default_ocr_language": "ko"},
    "custom": {"platform": "android", "expected_orientation": "any", "reference_width": None, "reference_height": None, "visual_threshold": 0.98, "default_ocr_language": "ko"},
}
_PRESET_FIELDS = ("platform", "expected_orientation", "reference_width", "reference_height", "visual_threshold", "default_ocr_language")
_NON_NULLABLE = ("platform", "expected_orientation", "visual_threshold", "default_ocr_language")


def _profile_error(field, reason):
    return DomainError(field=f"body.{field}", reason=reason)


def _optional_text(value, field):
    if value is None:
        return None
    if not isinstance(value, str):
        raise _profile_error(field, "must be a string or null")
    value = value.strip()
    return value or None


def _check_reference_pair(width, height):
    if (width is None) != (height is None):
        raise _profile_error("reference_width", "reference_width and reference_height must both be set or both be null")


class _ProfileFieldChecks(Closed):
    """Per-field format validation shared by the upsert and read models."""

    @field_validator("android_package", mode="before", check_fields=False)
    @classmethod
    def _android_package(cls, value):
        value = _optional_text(value, "android_package")
        if value is not None and (len(value) > 255 or not PACKAGE_RE.fullmatch(value)):
            raise _profile_error("android_package", "invalid Android package name")
        return value

    @field_validator("ios_bundle_id", mode="before", check_fields=False)
    @classmethod
    def _ios_bundle_id(cls, value):
        value = _optional_text(value, "ios_bundle_id")
        if value is not None and (not IOS_BUNDLE_RE.fullmatch(value) or "." not in value or ".." in value or value.endswith(".")):
            raise _profile_error("ios_bundle_id", "invalid iOS bundle identifier")
        return value

    @field_validator("app_artifact_path", mode="before", check_fields=False)
    @classmethod
    def _app_artifact_path(cls, value):
        value = _optional_text(value, "app_artifact_path")
        if value is not None and (len(value) > ARTIFACT_PATH_MAX or ".." in value or "\x00" in value):
            raise _profile_error("app_artifact_path", "max 512 chars, must not contain '..' or NUL")
        return value

    @field_validator("default_ocr_language", mode="before", check_fields=False)
    @classmethod
    def _default_ocr_language(cls, value):
        if value is None:
            return None  # explicit null handled by the owning model
        if not isinstance(value, str) or len(value) > 16 or not OCR_LANG_RE.fullmatch(value):
            raise _profile_error("default_ocr_language", "invalid language tag")
        return value

    @field_validator("reference_width", "reference_height", mode="before", check_fields=False)
    @classmethod
    def _reference_dimension(cls, value, info):
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= REFERENCE_MAX:
            raise _profile_error(info.field_name, f"must be an integer in 1..{REFERENCE_MAX} or null")
        return value

    @field_validator("visual_threshold", mode="before", check_fields=False)
    @classmethod
    def _visual_threshold(cls, value):
        if value is None:
            return None
        reason = "must be a finite number in 0.0..1.0"
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise _profile_error("visual_threshold", reason)
        try:
            # Huge Python ints (e.g. 10**400) overflow float conversion.
            fval = float(value)
        except OverflowError:
            raise _profile_error("visual_threshold", reason) from None
        if not math.isfinite(fval) or not 0.0 <= fval <= 1.0:
            raise _profile_error("visual_threshold", reason)
        return fval

    @field_validator("notes", mode="before", check_fields=False)
    @classmethod
    def _notes(cls, value):
        if value is None:
            return None
        if not isinstance(value, str) or len(value) > NOTES_MAX or "\x00" in value:
            raise _profile_error("notes", f"must be a string up to {NOTES_MAX} chars")
        return value


class ProjectProfileUpsert(_ProfileFieldChecks):
    """PUT body. Omitted preset-driven fields take the preset default; an
    explicit null on a nullable field (e.g. reference size) is preserved."""

    preset: ProjectProfilePreset = "landscape_game"
    platform: ProjectPlatform | None = None
    android_package: str | None = None
    ios_bundle_id: str | None = None
    app_artifact_path: str | None = None
    default_ocr_language: str | None = None
    reference_width: int | None = None
    reference_height: int | None = None
    expected_orientation: ExpectedOrientation | None = None
    visual_threshold: float | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def _apply_preset(self):
        provided = self.model_fields_set
        for field in _NON_NULLABLE:
            if field in provided and getattr(self, field) is None:
                raise _profile_error(field, "null is not allowed")
        defaults = PROJECT_PROFILE_PRESETS[self.preset]
        # The reference size is a pair: fill from the preset only if neither side was provided.
        reference_provided = bool({"reference_width", "reference_height"} & provided)
        for field in _PRESET_FIELDS:
            if field in provided:
                continue
            if field in ("reference_width", "reference_height") and reference_provided:
                continue
            object.__setattr__(self, field, defaults[field])
        _check_reference_pair(self.reference_width, self.reference_height)
        return self


class ProjectProfile(_ProfileFieldChecks):
    project_id: UUID
    preset: ProjectProfilePreset
    platform: ProjectPlatform
    android_package: str | None = None
    ios_bundle_id: str | None = None
    app_artifact_path: str | None = None
    default_ocr_language: str
    reference_width: int | None = None
    reference_height: int | None = None
    expected_orientation: ExpectedOrientation
    visual_threshold: float
    notes: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    exists: bool = True

    @model_validator(mode="after")
    def _reference_pair(self):
        _check_reference_pair(self.reference_width, self.reference_height)
        return self
