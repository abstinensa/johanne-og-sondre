#!/usr/bin/env python3
"""Fail if the current tree contains secrets or unsafe browser sinks.

Does not print secret values. Git history is not scanned and is not rewritten.
"""

from __future__ import annotations

import base64
import sys
import tempfile
from pathlib import Path

from page_guard import ROOT, load_denylist, scan_text, scan_tree, write_csp


def main(argv: list[str]) -> int:
    if "--write-csp" in argv:
        write_csp()
        print("Updated Content-Security-Policy hashes in index.html.")
        return 0
    if "--self-test" in argv:
        return self_test()
    findings = scan_tree(ROOT)
    if not findings:
        print("security-scan: current tree is clean.")
        return 0
    print(f"security-scan: {len(findings)} problem(s). Fix the cause named on each line.", file=sys.stderr)
    for finding in findings:
        print(finding.format(), file=sys.stderr)
    return 1


def self_test() -> int:
    denylist = load_denylist()
    # Decoded only at runtime so this file does not contain the patterns it detects.
    bad = base64.b64decode(
        "PGEgaHJlZj0idGVsOis0NzAwMDAwMDAwIj4wMDAgMDAgMDAwPC9hPgpjb25zdCBQQVNTT1JEID0gImV4YW1wbGUtdmFsdWUiOwpwYXNzb3JkZXQgZXIgc2V0dCB0aWwgYGFiY2RlZmA7Cmh0dHBzOi8vZG9jcy5nb29nbGUuY29tL3NwcmVhZHNoZWV0cy9kL2FiYy9lZGl0P3VzcD1zaGFyaW5nCmVsZW1lbnQuaW5uZXJIVE1MID0gaW5wdXQ7CmV2YWwoaW5wdXQpOwp2YXIgUEFTU09SRF9IQVNIID0gJ2IwZjdmZjQ2MGQxOGY0NjY5MmY5YjNhMGFmMTAzZTBmYTEzOTY4MTQyOGQ2ZjJkNDg3NjcxYTU2NDkzN2FkNDAnOw=="
    ).decode()
    found = {item.rule for item in scan_text("fixture.html", bad, denylist)}
    expected = {
        "phone-number",
        "plaintext-password",
        "google-edit-link",
        "innerHTML",
        "eval",
        "compromised-gate-hash",
    }
    missing = expected - found
    if missing:
        print(f"self-test: scanner missed {sorted(missing)}", file=sys.stderr)
        return 1
    clean = scan_text("fixture.html", "<p>Vielse kl. 14.30 i Vålerenga kirke.</p>", denylist)
    if clean:
        print("self-test: clean fixture was flagged.", file=sys.stderr)
        for item in clean:
            print(item.format(), file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "index.html").write_text("<p>ok</p>\n", encoding="utf-8")
        leaked = root / ".env"
        leaked.write_text("TOKEN=example\n", encoding="utf-8")
        env_hits = [item for item in scan_tree(root) if item.rule == "env-file"]
        if len(env_hits) != 1:
            print("self-test: .env file was not flagged.", file=sys.stderr)
            return 1
    repo_findings = scan_tree(ROOT)
    if repo_findings:
        print("self-test: repository tree is not clean.", file=sys.stderr)
        for finding in repo_findings:
            print(finding.format(), file=sys.stderr)
        return 1
    print("security-scan: self-test passed.")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main(sys.argv[1:]))
