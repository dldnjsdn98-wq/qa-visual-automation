"""Pure connection example: no environment reads, database or application startup."""
import json
from pathlib import Path


def settings_for(target: str, secret: str) -> dict[str, str]:
    """Return explicit Settings environment keys; never log or persist this mapping."""
    if target not in ("host", "container"):
        raise ValueError("ISOLATED_TARGET_REQUIRED")
    if not isinstance(secret, str) or not secret.strip():
        raise ValueError("ISOLATED_PASSWORD_REQUIRED")
    example = json.loads(
        Path(__file__).with_name("connection-settings.example.json").read_text(encoding="utf-8")
    )
    result = dict(example["targets"][target])
    result["POSTGRES_PASSWORD"] = secret
    return result
