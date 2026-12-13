"""Conservative scanner for common committed credential patterns.

Scans tracked and non-ignored working-tree source files but never prints matched
credential text. This complements, and does not replace, a managed secret scanner.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

TEXT_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".json", ".yaml", ".yml", ".toml", ".txt", ".md", ".csv", ".sh", ".ps1", ".sql", ".html"}
PATTERNS = {
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "github_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "openai_key": re.compile(r"\bsk-[A-Za-z0-9]{40,}\b"),
    "credential_assignment": re.compile(r"(?i)\b(?:api[_-]?key|client[_-]?secret|password|token)\s*[:=]\s*[\"']?([A-Za-z0-9/+_=.-]{24,})"),
}
PLACEHOLDERS = {"CHANGE_ME_GENERATE_LOCALLY", "NOT_CONFIGURED", "NOT_MEASURED", "REDACTED"}


def find_secrets_in_text(text: str) -> list[str]:
    findings = []
    for kind, pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            captured = match.group(1) if kind == "credential_assignment" else match.group(0)
            if captured not in PLACEHOLDERS:
                findings.append(kind)
    return sorted(set(findings))


def tracked_text_paths(root: Path) -> list[Path]:
    result = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root, check=True, capture_output=True)
    paths = []
    for raw in result.stdout.split(b"\0"):
        if not raw:
            continue
        relative = Path(raw.decode("utf-8", errors="strict"))
        if relative.name in {".env", ".env.local-credentials"} or relative.suffix.lower() not in TEXT_SUFFIXES:
            continue
        absolute = root / relative
        if absolute.is_file():
            paths.append(absolute)
    return paths


def scan_repository(root: Path) -> list[tuple[str, str]]:
    findings = []
    for path in tracked_text_paths(root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        findings.extend((path.relative_to(root).as_posix(), kind) for kind in find_secrets_in_text(text))
    return findings


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    findings = scan_repository(root)
    if findings:
        for path, kind in findings:
            print(f"POTENTIAL_SECRET {kind} in {path}; value suppressed")
        return 1
    print("No common credential patterns detected in tracked/non-ignored text files; scanner scope is heuristic.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
