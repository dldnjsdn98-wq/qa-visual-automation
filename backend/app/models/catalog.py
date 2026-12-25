from datetime import datetime
from uuid import UUID
from sqlalchemy import CheckConstraint, Float, ForeignKey, ForeignKeyConstraint, Integer, String, Text, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID as PGUUID, TIMESTAMP
from backend.app.db import Base


class Identity:
    id: Mapped[UUID] = mapped_column(PGUUID, primary_key=True, server_default=func.gen_random_uuid())


class Audit:
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())


class Scoped:
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="RESTRICT"), index=True)


def scope_fk(column, table):
    return ForeignKeyConstraint(["project_id", column], [f"{table}.project_id", f"{table}.id"], ondelete="RESTRICT")


class Project(Identity, Audit, Base):
    __tablename__ = "projects"
    slug: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text)


class Build(Identity, Audit, Scoped, Base):
    __tablename__ = "builds"
    __table_args__ = (UniqueConstraint("project_id", "label"), UniqueConstraint("project_id", "id"))
    label: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text)


class Locale(Identity, Audit, Scoped, Base):
    __tablename__ = "locales"
    __table_args__ = (UniqueConstraint("project_id", "code"), UniqueConstraint("project_id", "id"))
    code: Mapped[str] = mapped_column(String(63))
    name: Mapped[str] = mapped_column(String(120))


class Category(Identity, Audit, Scoped, Base):
    __tablename__ = "categories"
    __table_args__ = (UniqueConstraint("project_id", "slug"), UniqueConstraint("project_id", "id"))
    slug: Mapped[str] = mapped_column(String(64))
    name: Mapped[str] = mapped_column(String(120))


class Situation(Identity, Audit, Scoped, Base):
    __tablename__ = "situations"
    __table_args__ = (UniqueConstraint("project_id", "category_id", "slug"), UniqueConstraint("project_id", "id"), UniqueConstraint("project_id", "category_id", "id"), scope_fk("category_id", "categories"))
    category_id: Mapped[UUID] = mapped_column(PGUUID)
    slug: Mapped[str] = mapped_column(String(64))
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text)


class ProjectProfile(Audit, Base):
    """1:1 DB-backed profile for a Phase 1 project (M1-1a); see migration 0005."""

    __tablename__ = "project_profiles"
    __table_args__ = (
        CheckConstraint("preset IN ('landscape_game', 'portrait_app', 'cross_platform', 'custom')", name="ck_project_profiles_preset"),
        CheckConstraint("platform IN ('android', 'ios', 'both')", name="ck_project_profiles_platform"),
        CheckConstraint("expected_orientation IN ('landscape', 'portrait', 'any')", name="ck_project_profiles_expected_orientation"),
        CheckConstraint("reference_width IS NULL OR (reference_width >= 1 AND reference_width <= 100000)", name="ck_project_profiles_reference_width"),
        CheckConstraint("reference_height IS NULL OR (reference_height >= 1 AND reference_height <= 100000)", name="ck_project_profiles_reference_height"),
        CheckConstraint("(reference_width IS NULL) = (reference_height IS NULL)", name="ck_project_profiles_reference_pair"),
        CheckConstraint("visual_threshold >= 0.0 AND visual_threshold <= 1.0", name="ck_project_profiles_visual_threshold"),
    )
    project_id: Mapped[UUID] = mapped_column(PGUUID, ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True)
    preset: Mapped[str] = mapped_column(String(32), server_default=text("'landscape_game'"))
    platform: Mapped[str] = mapped_column(String(16), server_default=text("'android'"))
    android_package: Mapped[str | None] = mapped_column(String(255))
    ios_bundle_id: Mapped[str | None] = mapped_column(String(255))
    app_artifact_path: Mapped[str | None] = mapped_column(String(512))
    default_ocr_language: Mapped[str] = mapped_column(String(16), server_default=text("'ko'"))
    reference_width: Mapped[int | None] = mapped_column(Integer)
    reference_height: Mapped[int | None] = mapped_column(Integer)
    expected_orientation: Mapped[str] = mapped_column(String(16), server_default=text("'any'"))
    visual_threshold: Mapped[float] = mapped_column(Float(53), server_default=text("0.98"))
    notes: Mapped[str | None] = mapped_column(Text)
