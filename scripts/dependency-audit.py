#!/usr/bin/env python3
"""Run the ecosystem audit when this repo has a dependency manifest.

The wedding page is static and currently has no package manifest. The script
still fails if a manifest appears and its audit tool reports vulnerabilities
or is missing, so a later dependency cannot skip review.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Manifest filename -> (executable, arguments). The executable must be on PATH.
AUDITS = (
    ("package-lock.json", "npm", ["audit", "--audit-level=high"]),
    ("pnpm-lock.yaml", "pnpm", ["audit", "--audit-level", "high"]),
    ("yarn.lock", "yarn", ["npm", "audit", "--level", "high"]),
    ("requirements.txt", "pip-audit", ["-r", "requirements.txt"]),
    ("Pipfile.lock", "pip-audit", []),
    ("poetry.lock", "pip-audit", []),
    ("go.sum", "govulncheck", ["./..."]),
    ("Cargo.lock", "cargo", ["audit"]),
    ("Gemfile.lock", "bundle", ["audit", "--update"]),
)


def main() -> int:
    found = False
    for name, program, args in AUDITS:
        manifest = ROOT / name
        if not manifest.exists():
            continue
        found = True
        if shutil.which(program) is None:
            print(
                f"Found {name} but {program} is not installed, so the vulnerability "
                f"audit did not run. Install {program} and re-run python3 scripts/dependency-audit.py.",
                file=sys.stderr,
            )
            return 1
        print(f"Running {program} {' '.join(args)} because {name} is present.")
        completed = subprocess.run([program, *args], cwd=ROOT, check=False)
        if completed.returncode != 0:
            print(
                f"{program} reported vulnerable dependencies in {name}, or the audit failed. "
                "Upgrade the packages to versions the audit accepts and keep the build working.",
                file=sys.stderr,
            )
            return completed.returncode
    if not found:
        print(
            "No dependency manifest (npm, pnpm, yarn, pip, Go, Cargo, or Bundler). "
            "Dependency audit is not applicable to this static site."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
