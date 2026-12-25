"""project profiles (1:1 with projects)

Revision ID: 0005_project_profiles
Revises: 0004_phase3_ocr_verification
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0005_project_profiles"
down_revision = "0004_phase3_ocr_verification"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "project_profiles",
        sa.Column("project_id", postgresql.UUID(), nullable=False),
        sa.Column("preset", sa.String(length=32), server_default=sa.text("'landscape_game'"), nullable=False),
        sa.Column("platform", sa.String(length=16), server_default=sa.text("'android'"), nullable=False),
        sa.Column("android_package", sa.String(length=255), nullable=True),
        sa.Column("ios_bundle_id", sa.String(length=255), nullable=True),
        sa.Column("app_artifact_path", sa.String(length=512), nullable=True),
        sa.Column("default_ocr_language", sa.String(length=16), server_default=sa.text("'ko'"), nullable=False),
        sa.Column("reference_width", sa.Integer(), nullable=True),
        sa.Column("reference_height", sa.Integer(), nullable=True),
        sa.Column("expected_orientation", sa.String(length=16), server_default=sa.text("'any'"), nullable=False),
        sa.Column("visual_threshold", sa.Float(precision=53), server_default=sa.text("0.98"), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", postgresql.TIMESTAMP(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", postgresql.TIMESTAMP(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("project_id"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.CheckConstraint("preset IN ('landscape_game', 'portrait_app', 'cross_platform', 'custom')", name="ck_project_profiles_preset"),
        sa.CheckConstraint("platform IN ('android', 'ios', 'both')", name="ck_project_profiles_platform"),
        sa.CheckConstraint("expected_orientation IN ('landscape', 'portrait', 'any')", name="ck_project_profiles_expected_orientation"),
        sa.CheckConstraint("reference_width IS NULL OR (reference_width >= 1 AND reference_width <= 100000)", name="ck_project_profiles_reference_width"),
        sa.CheckConstraint("reference_height IS NULL OR (reference_height >= 1 AND reference_height <= 100000)", name="ck_project_profiles_reference_height"),
        sa.CheckConstraint("(reference_width IS NULL) = (reference_height IS NULL)", name="ck_project_profiles_reference_pair"),
        sa.CheckConstraint("visual_threshold >= 0.0 AND visual_threshold <= 1.0", name="ck_project_profiles_visual_threshold"),
    )


def downgrade():
    op.drop_table("project_profiles")
