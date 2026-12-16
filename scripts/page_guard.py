"""Checks and helpers for the static wedding page.

Scans the current tree. Git history is not scanned: secrets already
published there stay until the owner rewrites history.
"""

from __future__ import annotations

import base64
import hashlib
import re
import secrets
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DENYLIST_PATH = ROOT / "scripts" / "compromised-gate-hashes.txt"
PAGE_PATH = ROOT / "index.html"

SKIP_DIRS = {".git"}
SCAN_SUFFIXES = {".html", ".md", ".js", ".mjs", ".cjs", ".css", ".json", ".yml", ".yaml", ".txt", ".toml", ".example", ""}

PHONE_PATTERNS = (
    re.compile(r"tel:\s*\+?\d", re.I),
    re.compile(r"\+47[\s-]?\d(?:[\s-]?\d){7}"),
    re.compile(r"(?<!\d)\d{3}\s\d{2}\s\d{3}(?!\d)"),
)
PLAINTEXT_PASSORD = re.compile(
    r"(?i)\b(?:const|let|var)\s+PASSORD\s*=\s*(['\"])(?![a-f0-9]{64}\1).{0,80}\1"
)
PASSORD_BACKTICK = re.compile(r"(?i)passord")
BACKTICK_TOKEN = re.compile(r"`([A-Za-z0-9]{3,20})`")
PROSE_PASSWORD = re.compile(r"(?i)passordet er sett\s+til")
PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
AWS_KEY = re.compile(r"AKIA[0-9A-Z]{16}")
GITHUB_TOKEN = re.compile(r"(?:ghp_|gho_|ghu_|ghs_|github_pat_)[A-Za-z0-9_]{20,}")
SLACK_TOKEN = re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")
GOOGLE_API_KEY = re.compile(r"AIza[0-9A-Za-z_\-]{20,}")
CONNECTION_STRING = re.compile(
    r"(?:mongodb(?:\+srv)?|postgres(?:ql)?|mysql|redis|amqp)://[^\s'\"]+",
    re.I,
)
GOOGLE_EDIT = re.compile(
    r"https?://(?:docs|drive)\.google\.com/[^\s'\"<>]*/edit",
    re.I,
)
SINKS = (
    (re.compile(r"\.innerHTML\s*="), "innerHTML",
     "Assigning to innerHTML parses the string as HTML. Use textContent for text. Query parameters and form input must not be written as HTML."),
    (re.compile(r"\.outerHTML\s*="), "outerHTML",
     "Assigning to outerHTML parses the string as HTML. Build the node with DOM APIs instead."),
    (re.compile(r"insertAdjacentHTML\s*\("), "insertAdjacentHTML",
     "insertAdjacentHTML parses a string as HTML. Use DOM APIs, or textContent when the value is text."),
    (re.compile(r"document\.write\s*\("), "document.write",
     "document.write injects HTML into the page. Use DOM APIs."),
    (re.compile(r"\beval\s*\("), "eval",
     "eval runs a string as code. Call the function directly."),
    (re.compile(r"\bnew\s+Function\s*\("), "new Function",
     "new Function runs a string as code. Call the function directly."),
    (re.compile(r"set(?:Timeout|Interval)\s*\(\s*['\"]"), "timer-string",
     "A string passed to setTimeout or setInterval is evaluated as code. Pass a function."),
)
BASE64_IMAGE = re.compile(r"data:image/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+")
PINNED_ACTION = re.compile(r"uses:\s*\S+@[0-9a-f]{40}\b")
ACTION_USE = re.compile(r"uses:\s*\S+")
BROAD_PERMISSION = re.compile(r"(?i)permissions:\s*write-all|contents:\s*write")
STYLE_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.I | re.S)
SCRIPT_RE = re.compile(r"<script\b(?![^>]*\bsrc\s*=)[^>]*>(.*?)</script>", re.I | re.S)
CSP_META_RE = re.compile(
    r'<meta\s+http-equiv="Content-Security-Policy"\s+content="([^"]*)"\s*>',
    re.I,
)
SALT_RE = re.compile(r"var SITE_SALT = '([^']*)'")
HASH_RE = re.compile(r"var PASSORD_HASH = '([^']*)'")


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    message: str

    def format(self) -> str:
        return f"{self.path}:{self.line}: {self.rule}: {self.message}"


def load_denylist() -> set[str]:
    hashes: set[str] = set()
    if not DENYLIST_PATH.exists():
        return hashes
    for line in DENYLIST_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        hashes.add(line.lower())
    return hashes


def strip_embedded_images(text: str) -> str:
    return BASE64_IMAGE.sub("[base64]", text)


def _phone_message() -> str:
    return (
        "Phone number in the tree. This repository is public, and the guest "
        "gate does not hide source on GitHub or in view-source. Remove the "
        "number. Guests get contact details by SMS or email. Do not put it "
        "back in index.html or _internal/CLAUDE.md."
    )


def _password_message() -> str:
    return (
        "Plaintext guest-gate password. The comparison runs in the browser "
        "and this repository is public, so the value is the password. Remove "
        "it. Choose a new password and run python3 scripts/set-gate-hash.py "
        "with WEDDING_GATE_PASSWORD set in the environment. The old password "
        "must be rotated by the owner."
    )


def scan_text(rel: str, text: str, denylist: set[str]) -> list[Finding]:
    findings: list[Finding] = []
    stripped = strip_embedded_images(text)
    is_denylist = rel.replace("\\", "/") == "scripts/compromised-gate-hashes.txt"
    for lineno, line in enumerate(stripped.splitlines(), 1):
        if any(pattern.search(line) for pattern in PHONE_PATTERNS):
            findings.append(Finding(rel, lineno, "phone-number", _phone_message()))
        if PLAINTEXT_PASSORD.search(line) or PROSE_PASSWORD.search(line):
            findings.append(Finding(rel, lineno, "plaintext-password", _password_message()))
        elif PASSORD_BACKTICK.search(line):
            for token in BACKTICK_TOKEN.findall(line):
                if token.lower() in {"sha", "sha256"}:
                    continue
                findings.append(Finding(rel, lineno, "plaintext-password", _password_message()))
                break
        if PRIVATE_KEY.search(line):
            findings.append(Finding(
                rel, lineno, "private-key",
                "Private key material. Remove the file from the tree. The owner must rotate the key. Put replacement credentials in the environment, not in git.",
            ))
        if AWS_KEY.search(line) or GITHUB_TOKEN.search(line) or SLACK_TOKEN.search(line) or GOOGLE_API_KEY.search(line):
            findings.append(Finding(
                rel, lineno, "api-token",
                "API token. Remove it from the tree. The owner must rotate it. Read the replacement from an environment variable on a server. Do not call a paid API from this static page.",
            ))
        if CONNECTION_STRING.search(line):
            findings.append(Finding(
                rel, lineno, "connection-string",
                "Database connection string. Remove it. The owner must rotate the password in that string. This site has no server; do not commit a replacement.",
            ))
        if GOOGLE_EDIT.search(line):
            findings.append(Finding(
                rel, lineno, "google-edit-link",
                "Google link with edit access. Anyone who opens it can change the document. Use a viewform or a read-only link. See _internal/CLAUDE.md.",
            ))
        for pattern, rule, message in SINKS:
            if pattern.search(line):
                findings.append(Finding(rel, lineno, rule, message))
                break
        if not is_denylist:
            lowered = line.lower()
            for blocked in denylist:
                if blocked and blocked in lowered:
                    findings.append(Finding(
                        rel, lineno, "compromised-gate-hash",
                        "This SHA-256 is a guest-gate verifier that was already published in git. It does not protect the old password. Generate a new verifier with python3 scripts/set-gate-hash.py after the owner picks a new password.",
                    ))
                    break
        if rel.startswith(".github/workflows/"):
            if "pull_request_target" in line:
                findings.append(Finding(
                    rel, lineno, "pull-request-target",
                    "pull_request_target runs workflow code with the base repository's secrets in the context of a fork pull request. Use pull_request, and do not check out the fork with a privileged token.",
                ))
            if ACTION_USE.search(line) and not PINNED_ACTION.search(line):
                findings.append(Finding(
                    rel, lineno, "unpinned-action",
                    "GitHub Action is not pinned to a 40-character commit SHA. A moving tag can be repointed at malicious code. Pin the action with the full SHA and keep the version in a trailing comment.",
                ))
            if BROAD_PERMISSION.search(line):
                findings.append(Finding(
                    rel, lineno, "broad-permissions",
                    "Workflow permission is broader than this static site needs. Set permissions: contents: read at the top of the workflow.",
                ))
    return findings


def iter_tracked_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if path.name.startswith(".env") and path.name != ".env.example":
            files.append(path)
            continue
        if path.suffix.lower() in SCAN_SUFFIXES or path.name.startswith("."):
            files.append(path)
    return files


def scan_tree(root: Path = ROOT) -> list[Finding]:
    denylist = load_denylist()
    findings: list[Finding] = []
    for path in iter_tracked_files(root):
        rel = path.relative_to(root).as_posix()
        if path.name.startswith(".env") and path.name != ".env.example":
            findings.append(Finding(
                rel, 1, "env-file",
                "Environment file in the tree. Remove it and rely on .env.example plus real variables outside git.",
            ))
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(Finding(
                rel, 1, "binary-file",
                "Binary file in a text site. Unexpected binaries make secret scanning unreliable. Remove it or store images as files you intend to publish.",
            ))
            continue
        findings.extend(scan_text(rel, text, denylist))
    page = root / "index.html"
    if page.exists():
        findings.extend(csp_findings(page.read_text(encoding="utf-8"), "index.html"))
    return findings


def sha256_b64(source: str) -> str:
    digest = hashlib.sha256(source.encode("utf-8")).digest()
    return base64.b64encode(digest).decode("ascii")


def content_security_policy(html: str) -> str:
    styles = [sha256_b64(chunk) for chunk in STYLE_RE.findall(html)]
    scripts = [sha256_b64(chunk) for chunk in SCRIPT_RE.findall(html)]
    if not styles or not scripts:
        raise ValueError("index.html is missing an inline style or inline script, so a hash-based Content-Security-Policy cannot be built.")
    style_src = " ".join(f"'sha256-{item}'" for item in styles)
    script_src = " ".join(f"'sha256-{item}'" for item in scripts)
    return (
        "default-src 'self'; "
        "base-uri 'none'; "
        "object-src 'none'; "
        "frame-ancestors 'none'; "
        "form-action 'self'; "
        "img-src 'self' data:; "
        "font-src 'self'; "
        "connect-src 'none'; "
        f"style-src {style_src}; "
        f"script-src {script_src}"
    )


def csp_findings(html: str, rel: str) -> list[Finding]:
    match = CSP_META_RE.search(html)
    try:
        expected = content_security_policy(html)
    except ValueError as exc:
        return [Finding(rel, 1, "csp", str(exc))]
    if not match:
        return [Finding(
            rel, 1, "csp",
            "Missing Content-Security-Policy. Without it, a later HTML injection is not blocked, and the password form can be framed. Run python3 scripts/security-scan.py --write-csp.",
        )]
    if match.group(1) != expected:
        return [Finding(
            rel, 1, "csp",
            "Content-Security-Policy hashes do not match the inline style and scripts. The browser will block the guest gate or allow an unexpected inline script. Run python3 scripts/security-scan.py --write-csp and commit index.html.",
        )]
    if "unsafe-inline" in expected or "unsafe-eval" in expected:
        return [Finding(rel, 1, "csp", "Content-Security-Policy allows unsafe-inline or unsafe-eval.")]
    return []


def write_csp(page: Path = PAGE_PATH) -> None:
    html = page.read_text(encoding="utf-8")
    policy = content_security_policy(html)
    meta = f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
    if CSP_META_RE.search(html):
        html = CSP_META_RE.sub(meta, html, count=1)
    else:
        needle = '<meta name="viewport" content="width=device-width, initial-scale=1">'
        if needle not in html:
            raise ValueError("viewport meta tag not found; CSP was not inserted.")
        html = html.replace(needle, needle + "\n  " + meta, 1)
    page.write_text(html, encoding="utf-8")


def set_gate_hash(page: Path, password: str, salt: str | None) -> None:
    password = password.strip()
    if len(password) < 10:
        raise ValueError(
            "WEDDING_GATE_PASSWORD is shorter than 10 characters. The verifier "
            "is shipped to every visitor and a short password can be guessed "
            "offline. Choose a longer password."
        )
    if any(ord(ch) < 32 for ch in password):
        raise ValueError("WEDDING_GATE_PASSWORD contains a control character.")
    if salt is None or salt.strip() == "":
        salt = secrets.token_hex(16)
    else:
        salt = salt.strip().lower()
    if not re.fullmatch(r"[a-f0-9]{32}", salt):
        raise ValueError("WEDDING_GATE_SALT must be 32 hex characters (16 bytes). Leave it empty to generate one.")
    digest = hashlib.sha256((salt + password.lower()).encode("utf-8")).hexdigest()
    if digest in load_denylist():
        raise ValueError(
            "That password still produces a verifier that was already published "
            "in this repository. Choose a different password. The old one must "
            "be rotated by the owner."
        )
    html = page.read_text(encoding="utf-8")
    if not SALT_RE.search(html) or not HASH_RE.search(html):
        raise ValueError(
            f"{page} has no SITE_SALT or PASSORD_HASH assignment. Refusing to guess where the verifier goes."
        )
    html = SALT_RE.sub(f"var SITE_SALT = '{salt}'", html, count=1)
    html = HASH_RE.sub(f"var PASSORD_HASH = '{digest}'", html, count=1)
    page.write_text(html, encoding="utf-8")
    write_csp(page)
