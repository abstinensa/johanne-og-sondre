#!/usr/bin/env python3
"""Write a new guest-gate verifier into index.html.

The password is read from WEDDING_GATE_PASSWORD. It is not accepted as an
argument, and it is not printed. Optional WEDDING_GATE_SALT must be 32 hex
characters; a salt is generated when the variable is empty.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from page_guard import ROOT, set_gate_hash


def page_from_args(argv: list[str]) -> Path:
    page = ROOT / "index.html"
    index = 0
    while index < len(argv):
        arg = argv[index]
        if arg == "--page":
            if index + 1 >= len(argv):
                raise ValueError("Missing path after --page.")
            page = Path(argv[index + 1])
            index += 2
            continue
        raise ValueError(
            "Unexpected argument. Set WEDDING_GATE_PASSWORD in the environment. "
            "Do not pass the password on the command line."
        )
    return page


def main(argv: list[str]) -> int:
    try:
        page = page_from_args(argv)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2
    password = os.environ.get("WEDDING_GATE_PASSWORD")
    if password is None or password.strip() == "":
        print(
            "WEDDING_GATE_PASSWORD is not set. Export it in the environment and run "
            "python3 scripts/set-gate-hash.py again. Do not commit the password.",
            file=sys.stderr,
        )
        return 2
    try:
        set_gate_hash(page, password, os.environ.get("WEDDING_GATE_SALT"))
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"Updated the guest-gate verifier in {page}. The password was not written to disk.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
