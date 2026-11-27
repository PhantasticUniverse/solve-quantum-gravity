#!/usr/bin/env python3
"""
Strict Python pytest runner + Layer 1 witness execution gate for solvequantumgravity.com.

Discovers every Python audit suite under `audits/*/` (requiring at least one `test_*.py`
for every suite containing any `.py` file), runs pytest with `-p no:cacheprovider`,
FORBIDS any skipped, xfailed, failed, or errored test (closing the pytest exit-0 skip/xfail
bypass), and verifies that EVERY `"symbolic"` and `"numerical"` witness in
`campaigns/*/claims.json` actually appears in the PASSED test set.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest


class StrictWitnessRecorder:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        self.passed: set[tuple[str, str]] = set()
        self.skipped: list[str] = []
        self.xfailed: list[str] = []
        self.failed: list[str] = []

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        # Handle xfail (which pytest marks as skipped with wasxfail or passed+wasxfail for xpass)
        if getattr(report, "wasxfail", None) is not None:
            self.xfailed.append(report.nodeid)
            return
        if report.when == "call":
            if report.passed:
                # Extract repo-relative file path and base function name (ignoring parametrize suffix)
                fspath, _, func_part = report.nodeid.partition("::")
                rel = (Path.cwd() / fspath).resolve().relative_to(self.repo_root).as_posix()
                base_func = func_part.split("[", 1)[0]
                self.passed.add((rel, base_func))
            elif report.skipped:
                self.skipped.append(report.nodeid)
            elif report.failed:
                self.failed.append(report.nodeid)
        elif report.when in {"setup", "teardown"}:
            if report.skipped:
                self.skipped.append(report.nodeid)
            elif report.failed:
                self.failed.append(report.nodeid)


def discover_python_suites(repo_root: Path) -> tuple[list[tuple[Path, list[Path]]], list[str]]:
    audits_dir = repo_root / "audits"
    suites: list[tuple[Path, list[Path]]] = []
    errors: list[str] = []
    for sub in sorted(audits_dir.iterdir()):
        if not sub.is_dir():
            continue
        py_files: list[Path] = []
        test_files: list[Path] = []
        for dirpath, dirnames, filenames in os.walk(sub, followlinks=False):
            dirnames[:] = [d for d in sorted(dirnames) if d not in {".lake", "__pycache__"}]
            dp = Path(dirpath)
            for fn in sorted(filenames):
                if fn.endswith(".py"):
                    fp = dp / fn
                    py_files.append(fp)
                    if fn.startswith("test_"):
                        test_files.append(fp)
        if py_files:
            if not test_files:
                errors.append(f"Python audit directory {sub.name} has .py files but no test_*.py suite!")
            else:
                suites.append((sub, test_files))
    if not suites and not errors:
        errors.append("No Python audit test suites discovered under audits/*/")
    return suites, errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    suites, disc_errors = discover_python_suites(repo_root)
    if disc_errors:
        for err in disc_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    recorder = StrictWitnessRecorder(repo_root)
    for suite_dir, test_files in suites:
        print(f"Running strict pytest in {suite_dir.name} ({len(test_files)} test file(s))...")
        # Ensure the suite directory is importable just as standalone `pytest <file>` does
        suite_str = str(suite_dir.resolve())
        added_sys_path = False
        if suite_str not in sys.path:
            sys.path.insert(0, suite_str)
            added_sys_path = True
        try:
            rc = pytest.main(
                ["-q", "-p", "no:cacheprovider", "--strict-markers", *[str(tf) for tf in test_files]],
                plugins=[recorder],
            )
        finally:
            if added_sys_path:
                sys.path.remove(suite_str)
        if rc != 0:
            print(f"ERROR: pytest failed in {suite_dir.name} (rc={rc})", file=sys.stderr)
            return int(rc)

    if recorder.skipped:
        print(f"ERROR: Skipped tests are forbidden in Layer 1 CI: {recorder.skipped}", file=sys.stderr)
        return 1
    if recorder.xfailed:
        print(f"ERROR: Xfailed/xpassed tests are forbidden in Layer 1 CI: {recorder.xfailed}", file=sys.stderr)
        return 1
    if recorder.failed:
        print(f"ERROR: Failed tests recorded: {recorder.failed}", file=sys.stderr)
        return 1

    # Verify every symbolic/numerical Layer 1 witness in campaigns/*/claims.json actually PASSED
    missing: list[str] = []
    checked_count = 0
    for claims_path in sorted((repo_root / "campaigns").glob("*/claims.json")):
        data = json.loads(claims_path.read_text(encoding="utf-8"))
        for claim in data.get("claims", []):
            cid = claim.get("id", "?")
            for idx, w in enumerate(claim.get("layer1_witnesses", [])):
                if not isinstance(w, dict) or w.get("kind") not in {"symbolic", "numerical"}:
                    continue
                checked_count += 1
                key = (w.get("file", ""), w.get("symbol", ""))
                if key not in recorder.passed:
                    missing.append(
                        f"Claim {cid} layer1_witnesses[{idx}]: ({key[0]}::{key[1]}) did NOT execute and pass in pytest"
                    )
    if missing:
        for err in missing:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"Verified {len(suites)} Python audit suite(s) ({len(recorder.passed)} passed tests, "
        f"0 skipped, 0 xfailed; all {checked_count} symbolic/numerical Layer 1 witnesses executed & passed)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
