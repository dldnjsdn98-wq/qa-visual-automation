from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import SQLAlchemyError
from backend.app.models import Project, Build, Locale, Category, Situation, StringEntry, ProjectProfile
from backend.app.repositories import catalog as repo
from backend.app.repositories.strings import key_by_string_id
from backend.app.errors import database_error, DomainError
from backend.app.schemas.catalog import PROJECT_PROFILE_PRESETS

_DEFAULT_PROFILE_PRESET = "landscape_game"


def validate_references(session, project_id, values, field_prefix="body", lock=False):
    repo.project(session, project_id, key_share=lock)
    for field, model in (("build_id", Build), ("locale_id", Locale), ("category_id", Category), ("situation_id", Situation)):
        if values.get(field) is not None:
            row = repo.get(session, model, values[field], project_id, key_share=lock)
            if field == "situation_id" and values.get("category_id") is not None and row.category_id != values["category_id"]:
                raise DomainError(code="RELATIONSHIP_MISMATCH", field=f"{field_prefix}.situation_id", reason="situation does not belong to category")


def serialize(session, row):
    values = {column.key: getattr(row, column.key) for column in row.__mapper__.column_attrs}
    if isinstance(row, StringEntry):
        from backend.app.models import StringKey
        values["string_id"] = repo.get(session, StringKey, row.string_key_id, row.project_id).string_id
    return values


def create(session, model, values, project_id=None):
    values = dict(values)
    try:
        session.connection(execution_options={"isolation_level": "READ COMMITTED"})
        if project_id is not None:
            validate_references(session, project_id, values)
            values["project_id"] = project_id
        if model is StringEntry:
            values["string_key_id"] = key_by_string_id(session, project_id, values.pop("string_id")).id
        row = repo.insert(session, model, values)
        result = serialize(session, row)
        session.commit()
        return result
    except SQLAlchemyError as exc:
        session.rollback()
        raise database_error(exc) from None


def patch(session, model, identity, values, project_id=None):
    try:
        session.connection(execution_options={"isolation_level": "READ COMMITTED"})
        if project_id is not None:
            repo.project(session, project_id)
        row = repo.get(session, model, identity, project_id)
        for key, value in values.items():
            setattr(row, key, value)
        session.flush()
        result = serialize(session, row)
        session.commit()
        return result
    except SQLAlchemyError as exc:
        session.rollback()
        raise database_error(exc) from None


def get_project_profile(session, project_id):
    """Return the stored profile, or the unsaved preset default (exists=False).

    The default is computed on read and never written, so GET stays side-effect free.
    """
    repo.project(session, project_id)
    row = session.scalar(select(ProjectProfile).where(ProjectProfile.project_id == project_id))
    if row is not None:
        return {**serialize(session, row), "exists": True}
    return {
        "project_id": project_id,
        "preset": _DEFAULT_PROFILE_PRESET,
        **PROJECT_PROFILE_PRESETS[_DEFAULT_PROFILE_PRESET],
        "android_package": None,
        "ios_bundle_id": None,
        "app_artifact_path": None,
        "notes": None,
        "created_at": None,
        "updated_at": None,
        "exists": False,
    }


def upsert_project_profile(session, project_id, values):
    """Full-replace PUT. A single INSERT .. ON CONFLICT DO UPDATE keeps concurrent
    first-time PUTs from racing into a duplicate-key 409."""
    values = {key: value for key, value in values.items() if key not in ("project_id", "created_at", "updated_at", "exists")}
    try:
        session.connection(execution_options={"isolation_level": "READ COMMITTED"})
        # KEY SHARE blocks a concurrent project DELETE until this transaction ends.
        repo.project(session, project_id, key_share=True)
        statement = (
            pg_insert(ProjectProfile)
            .values(project_id=project_id, **values)
            .on_conflict_do_update(index_elements=[ProjectProfile.project_id], set_={**values, "updated_at": func.now()})
            .returning(*ProjectProfile.__table__.c)
        )
        result = dict(session.execute(statement).mappings().one())
        session.commit()
        return {**result, "exists": True}
    except SQLAlchemyError as exc:
        session.rollback()
        raise database_error(exc) from None


def delete(session, model, identity, project_id=None):
    try:
        session.connection(execution_options={"isolation_level": "READ COMMITTED"})
        if project_id is not None:
            repo.project(session, project_id)
        row = repo.get(session, model, identity, project_id)
        session.delete(row)
        session.commit()
    except SQLAlchemyError as exc:
        session.rollback()
        raise database_error(exc) from None
