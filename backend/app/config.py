from functools import lru_cache
import os
from pathlib import Path
import stat
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
_MAX_PASSWORD_FILE_BYTES = 4096


def _read_password_file(raw_path: str) -> str | None:
    """Read a password from a regular, non-symlink file; return None if unusable."""
    if not raw_path or "\x00" in raw_path:
        return None
    try:
        st = os.lstat(raw_path)
    except (OSError, ValueError):
        return None
    if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & _REPARSE or not stat.S_ISREG(st.st_mode):
        return None
    if st.st_size > _MAX_PASSWORD_FILE_BYTES:
        return None
    try:
        return Path(raw_path).read_text(encoding="utf-8").strip() or None
    except (OSError, UnicodeDecodeError):
        return None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[2] / ".env", extra="ignore")
    postgres_db: str = "qa_visual"
    postgres_user: str = "qa_visual"
    postgres_password: str = ""
    database_host: str = "127.0.0.1"
    database_port: int = 5433
    storage_root: str = "storage/local"

    @model_validator(mode="after")
    def _apply_managed_runtime_defaults(self):
        # Password file fallback (embedded/managed PostgreSQL): only when no password was given.
        if not self.postgres_password:
            password_file = os.environ.get("QA_DB_PASSWORD_FILE")
            if password_file:
                password = _read_password_file(password_file)
                if password:
                    self.postgres_password = password
        # Managed app data: default storage root moves under app data dir unless explicitly set
        # (env var, .env or init kwarg all count as explicit).
        if "storage_root" not in self.model_fields_set:
            from backend.app.runtime_paths import is_managed_app_mode, resolve_storage_root

            if is_managed_app_mode():
                self.storage_root = str(resolve_storage_root())
        return self

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+psycopg", username=self.postgres_user,
            password=self.postgres_password, host=self.database_host,
            port=self.database_port, database=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
