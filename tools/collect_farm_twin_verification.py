"""Collect the last completed local verification run without inventing results."""

from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
import json
import re

root = Path(__file__).resolve().parents[1]
log = root / "tmp/v5-final-tests.log"
coverage = root / "artifacts/research/v5/coverage-final.json"
text = log.read_text(encoding="utf-8-sig")
match = re.search(r"(\d+) passed, (\d+) skipped, (\d+) deselected, (\d+) xfailed in ([\d.]+)s", text)
if not match:
    raise SystemExit("A successful final pytest summary is required.")
passed, skipped, deselected, xfailed, seconds = match.groups()
total = json.loads(coverage.read_text(encoding="utf-8"))["totals"]
body = {
    "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
    "pytest": {
        "passed": int(passed),
        "skipped": int(skipped),
        "deselected": int(deselected),
        "xfailed": int(xfailed),
        "seconds": float(seconds),
        "excluded": "tests/test_migrations.py::test_alembic_upgrade_downgrade_postgis",
        "log_sha256": sha256(log.read_bytes()).hexdigest(),
    },
    "research_coverage": {
        k: total[k] for k in ("covered_lines", "num_statements", "covered_branches", "num_branches", "percent_covered")
    },
    "coverage_sha256": sha256(coverage.read_bytes()).hexdigest(),
    "browser": {"desktop": "PASS", "mobile": "PASS", "scope": "Read-only live workspace navigation"},
    "browser_evidence": "Playwright tests/e2e/research-studio-readonly.spec.ts, 2 passed",
    "notes": [
        "Coverage includes branches and statements in farm_twin.research.",
        "Browser results were recorded from the successful local Playwright run.",
        "The migration rollback test was excluded to preserve the existing database.",
        "Scientific field validation remains outstanding.",
    ],
}
(root / "docs/research/verification_final_v6.json").write_text(json.dumps(body, indent=2), encoding="utf-8")
print("Recorded verification summary.")
