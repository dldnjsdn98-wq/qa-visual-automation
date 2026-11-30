"""Unified CLI router: ``python -m agent <command> ...``.

- ``screenshot-upload`` forwards to ``agent.screenshot_upload.__main__.main``.
- Visual automation commands forward to ``agent.visual_automation.cli.main``.
"""

from __future__ import annotations

import sys
from typing import Sequence

UPLOAD_COMMAND = "screenshot-upload"
VISUAL_COMMANDS = frozenset(
    {
        "devices",
        "screenshot",
        "detect-state",
        "validate-scenario",
        "run",
        "run-scenario",
        "record",
        "replay",
        "generate-draft",
        "goto-state",
    }
)

_USAGE = (
    "usage: python -m agent <command> [args...]\n"
    f"  {UPLOAD_COMMAND}   Phase 2 offline spool uploader (init|run|requeue)\n"
    "  " + "|".join(sorted(VISUAL_COMMANDS)) + "\n"
    "                      Phase 4+ visual automation commands\n"
)


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in {"-h", "--help"}:
        print(_USAGE, file=sys.stderr if not args else sys.stdout)
        return 2 if not args else 0

    command, rest = args[0], args[1:]
    if command == UPLOAD_COMMAND:
        from agent.screenshot_upload.__main__ import main as upload_main

        return int(upload_main(rest))
    if command in VISUAL_COMMANDS:
        from agent.visual_automation.cli import main as visual_main

        return int(visual_main([command, *rest]))

    print(f"unknown command: {command!r}\n{_USAGE}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
