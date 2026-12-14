"""Prove each book lab fails on its starter, passes privately, and rejects a mutant."""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "docs" / "book" / "labs"
PRIVATE = LABS / "_reference"


def check_lab(lab: Path, reference: Path, mutant: Path, python: str = sys.executable) -> dict[str, int]:
    results = {}
    for case, implementation, expected_pass in (("starter", lab / "starter.py", False), ("reference", reference, True), ("mutant", mutant, False)):
        with tempfile.TemporaryDirectory(prefix=f"booklab-{lab.name}-") as temp:
            target = Path(temp) / lab.name
            shutil.copytree(lab, target)
            shutil.copy(implementation, target / "lab_solution.py")
            env = dict(os.environ)
            env["PYTHONPATH"] = str(target)
            run = subprocess.run([python, "-m", "pytest", "-q", str(target / "test_lab.py")], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
            passed = run.returncode == 0
            if passed != expected_pass:
                raise RuntimeError(f"{lab.name} {case} had unexpected pytest exit {run.returncode}\n{run.stdout}\n{run.stderr}")
            summary = f"{run.stdout}\n{run.stderr}"
            if expected_pass and not re.search(r"\b\d+ passed\b", summary):
                raise RuntimeError(f"{lab.name} {case} did not report passing tests\n{summary}")
            if not expected_pass and not re.search(r"\b\d+ failed\b", summary):
                raise RuntimeError(f"{lab.name} {case} did not fail an assertion (collection errors do not count)\n{summary}")
            results[case] = run.returncode
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("lab", nargs="?", help="one lab directory name; default checks all complete labs")
    parser.add_argument("--python", dest="python_executable", default=sys.executable, help="Python executable for an isolated lab environment")
    args = parser.parse_args()
    targets = [LABS / args.lab] if args.lab else [p for p in sorted(LABS.glob("lab*")) if p.is_dir()]
    if not targets:
        raise SystemExit("no book labs found")
    for lab in targets:
        prefix = lab.name.removeprefix("lab").split("_", 1)[0]
        reference = PRIVATE / f"{lab.name}.py"
        mutant = PRIVATE / f"{lab.name}_wrong.py"
        if not (lab / "starter.py").exists() or not (lab / "test_lab.py").exists() or not reference.exists() or not mutant.exists():
            raise SystemExit(f"{lab.name}: missing starter/tests/private reference/deliberate mutant")
        print(f"{lab.name}: {check_lab(lab, reference, mutant, args.python_executable)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
