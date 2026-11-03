"""Fixed A/M launch selection from the verified installed component."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .startup_channel import StartupRejected


@dataclass(frozen=True)
class LaunchSpec:
    role: str
    image: Path
    arguments: tuple[str, ...]
    artifacts: tuple
    image_digest: str


def _relative(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or "\\" in value or ":" in value:
        raise StartupRejected("INSTALLED_ARTIFACT_PATH")
    return path


def fixed_A_M(verified) -> tuple[LaunchSpec, LaunchSpec]:
    """Neither argv, CWD nor an environment variable can select an entry point."""
    artifacts = tuple(verified.artifacts)
    roles = {}
    for artifact in artifacts:
        role = artifact.role
        if role in ("B_HOST", "M_RUNTIME", "M_MAIN", "M_ADDON"):
            if role in roles:
                raise StartupRejected("DUPLICATE_ARTIFACT_ROLE")
            roles[role] = artifact
        _relative(artifact.relative_path)
    if set(roles) != {"B_HOST", "M_RUNTIME", "M_MAIN", "M_ADDON"}:
        raise StartupRejected("INSTALLED_COMPONENT_CLOSURE")
    if roles["M_MAIN"].relative_path != "dist/main/index.cjs" or roles["M_ADDON"].relative_path != "dist/native/qa_b_startup_peer.node":
        raise StartupRejected("INSTALLED_M_ENTRY")
    helper = [a for a in artifacts if a.relative_path == "dist/main/control-request-boundary.js"]
    if len(helper) != 1 or helper[0].lifetime not in ("child", "shared"):
        raise StartupRejected("INSTALLED_M_IMPORT_CLOSURE")
    base = Path(verified.installation_dir)
    host = roles["B_HOST"]
    runtime = roles["M_RUNTIME"]
    return (
        LaunchSpec("A", base.joinpath(*_relative(host.relative_path).parts), ("--role=A",), artifacts, host.digest),
        LaunchSpec("M", base.joinpath(*_relative(runtime.relative_path).parts),
                   (str(base / "dist/main/index.cjs"),), artifacts, runtime.digest),
    )
