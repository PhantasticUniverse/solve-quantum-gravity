#!/usr/bin/env python3
"""
Strict isolated Python pytest runner + Layer 1 witness execution gate for solvequantumgravity.com.

Security & integrity invariants:
  1. Discovers every Python audit suite under `audits/*/` (requiring at least one `test_*.py`
     for every suite containing any `.py` file) and FORBIDS `conftest.py`, `pytest.ini`,
     `tox.ini`, `setup.cfg`, or `pyproject.toml` anywhere under `audits/`.
  2. Executes EACH suite in a fresh isolated Python subprocess with `--noconftest`,
     `-o addopts=`, `-c /dev/null`, `-p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`,
     and suite-scoped `PYTHONPATH`, eliminating cross-suite `sys.modules` filename collisions
     and CWD-dependent path resolution.
  3. Hooks `pytest_collectreport`, `pytest_deselected`, `pytest_collection_finish`, and
     `pytest_runtest_logreport` to FORBID collection-stage skips/errors (`allow_module_level`,
     `importorskip`), deselections, empty `test_*.py` files, runtime skips/xfails/failures,
     and early `pytest.exit(..., returncode=0)` aborts — verifying exact collected-vs-passed
     parity over full parametrized case IDs.
  4. Verifies that EVERY `"symbolic"` and `"numerical"` Layer 1 witness in
     `campaigns/*/claims.json` actually executed and passed.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

FORBIDDEN_PYTEST_FILES = {
    "conftest.py",
    "pytest.ini",
    "tox.ini",
    "setup.cfg",
    "pyproject.toml",
}


class StrictWitnessRecorder:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        self.rootpath = self.repo_root
        self.collected_nodeids: list[str] = []
        self.collected_files: dict[str, int] = {}
        self.nodeid_to_rel: dict[str, str] = {}
        self.passed_nodeids: list[str] = []
        self.passed_witnesses: set[tuple[str, str]] = set()
        self.collect_skipped: list[str] = []
        self.collect_failed: list[str] = []
        self.deselected: list[str] = []
        self.skipped: list[str] = []
        self.xfailed: list[str] = []
        self.failed: list[str] = []

    def _rel_from_fspath(self, fspath: str) -> str:
        p = Path(fspath)
        resolved = p.resolve() if p.is_absolute() else (self.rootpath / p).resolve()
        return resolved.relative_to(self.repo_root).as_posix()

    def pytest_configure(self, config) -> None:
        self.rootpath = Path(config.rootpath).resolve()

    def pytest_collectreport(self, report) -> None:
        if report.skipped:
            self.collect_skipped.append(report.nodeid)
        elif report.failed:
            self.collect_failed.append(report.nodeid)

    def pytest_deselected(self, items) -> None:
        for item in items:
            self.deselected.append(item.nodeid)

    def pytest_collection_finish(self, session) -> None:
        self.collected_nodeids = [item.nodeid for item in session.items]
        counts: dict[str, int] = {}
        for item in session.items:
            rel = Path(item.path).resolve().relative_to(self.repo_root).as_posix()
            self.nodeid_to_rel[item.nodeid] = rel
            counts[rel] = counts.get(rel, 0) + 1
        self.collected_files = counts

    def pytest_runtest_logreport(self, report) -> None:
        # Handle xfail/xpass (pytest marks xfail as skipped+wasxfail and xpass as passed+wasxfail)
        if getattr(report, "wasxfail", None) is not None:
            self.xfailed.append(report.nodeid)
            return
        if report.when == "call":
            if report.passed:
                self.passed_nodeids.append(report.nodeid)
                fspath, _, func_part = report.nodeid.partition("::")
                rel = self.nodeid_to_rel.get(report.nodeid) or self._rel_from_fspath(fspath)
                base_func = func_part.split("[", 1)[0]
                self.passed_witnesses.add((rel, base_func))
            elif report.skipped:
                self.skipped.append(report.nodeid)
            elif report.failed:
                self.failed.append(report.nodeid)
        elif report.when in {"setup", "teardown"}:
            if report.skipped:
                self.skipped.append(report.nodeid)
            elif report.failed:
                self.failed.append(report.nodeid)


def _run_suite_worker(repo_root: Path, report_path: Path, test_files: list[Path]) -> int:
    import pytest

    recorder = StrictWitnessRecorder(repo_root)
    rc = 1
    try:
        rc = int(
            pytest.main(
                [
                    "-q",
                    "-p",
                    "no:cacheprovider",
                    "--noconftest",
                    "--rootdir",
                    str(repo_root),
                    "-o",
                    "addopts=",
                    "-c",
                    os.devnull,
                    "--strict-markers",
                    *[str(tf) for tf in test_files],
                ],
                plugins=[recorder],
            )
        )
    finally:
        payload = {
            "rc": rc,
            "collected_nodeids": recorder.collected_nodeids,
            "collected_files": recorder.collected_files,
            "passed_nodeids": recorder.passed_nodeids,
            "passed_witnesses": sorted([list(k) for k in recorder.passed_witnesses]),
            "collect_skipped": recorder.collect_skipped,
            "collect_failed": recorder.collect_failed,
            "deselected": recorder.deselected,
            "skipped": recorder.skipped,
            "xfailed": recorder.xfailed,
            "failed": recorder.failed,
        }
        report_path.write_text(json.dumps(payload), encoding="utf-8", newline="\n")
    return rc


def discover_python_suites(repo_root: Path) -> tuple[list[tuple[Path, list[Path]]], list[str]]:
    audits_dir = repo_root / "audits"
    suites: list[tuple[Path, list[Path]]] = []
    errors: list[str] = []
    if not audits_dir.is_dir():
        return [], ["Missing audits/ directory"]

    for dirpath, dirnames, filenames in os.walk(audits_dir, followlinks=False):
        dirnames[:] = [d for d in sorted(dirnames) if d not in {".lake", "__pycache__"}]
        dp = Path(dirpath)
        for fn in sorted(filenames):
            if fn in FORBIDDEN_PYTEST_FILES:
                rel = (dp / fn).relative_to(repo_root).as_posix()
                errors.append(f"Forbidden pytest hook/config file under audits/: {rel}")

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


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) >= 4 and args[0] == "--suite-worker":
        repo_root = Path(args[1]).resolve()
        report_path = Path(args[2]).resolve()
        test_files = [Path(p).resolve() for p in args[3:]]
        return _run_suite_worker(repo_root, report_path, test_files)

    repo_root = Path(__file__).resolve().parent.parent
    suites, disc_errors = discover_python_suites(repo_root)
    if disc_errors:
        for err in disc_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    all_passed_nodeids: list[str] = []
    all_passed_witnesses: set[tuple[str, str]] = set()
    script_self = str(Path(__file__).resolve())

    with tempfile.TemporaryDirectory(prefix="sqg-pytest-gate-") as tmpdir:
        for idx, (suite_dir, test_files) in enumerate(suites):
            print(f"Running strict isolated pytest in {suite_dir.name} ({len(test_files)} test file(s))...")
            report_path = Path(tmpdir) / f"suite-{idx}-{suite_dir.name}.json"
            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            suite_str = str(suite_dir.resolve())
            existing_pp = env.get("PYTHONPATH", "")
            env["PYTHONPATH"] = f"{suite_str}{os.pathsep}{existing_pp}" if existing_pp else suite_str

            proc = subprocess.run(
                [
                    sys.executable,
                    script_self,
                    "--suite-worker",
                    str(repo_root),
                    str(report_path),
                    *[str(tf.resolve()) for tf in test_files],
                ],
                cwd=repo_root,
                env=env,
            )

            if not report_path.is_file():
                print(
                    f"ERROR: Isolated pytest worker for {suite_dir.name} failed without producing a report (rc={proc.returncode})",
                    file=sys.stderr,
                )
                return proc.returncode or 1

            rep = json.loads(report_path.read_text(encoding="utf-8"))
            if proc.returncode != 0 or rep.get("rc", 1) != 0:
                print(f"ERROR: pytest failed in {suite_dir.name} (rc={proc.returncode})", file=sys.stderr)
                return proc.returncode or int(rep.get("rc", 1)) or 1
            if rep.get("collect_skipped"):
                print(
                    f"ERROR: Collection-stage skipped modules/tests forbidden in Layer 1 CI ({suite_dir.name}): {rep['collect_skipped']}",
                    file=sys.stderr,
                )
                return 1
            if rep.get("collect_failed"):
                print(
                    f"ERROR: Collection-stage failures in {suite_dir.name}: {rep['collect_failed']}",
                    file=sys.stderr,
                )
                return 1
            if rep.get("deselected"):
                print(
                    f"ERROR: Deselected tests are forbidden in Layer 1 CI ({suite_dir.name}): {rep['deselected']}",
                    file=sys.stderr,
                )
                return 1
            if rep.get("skipped"):
                print(
                    f"ERROR: Skipped tests are forbidden in Layer 1 CI ({suite_dir.name}): {rep['skipped']}",
                    file=sys.stderr,
                )
                return 1
            if rep.get("xfailed"):
                print(
                    f"ERROR: Xfailed/xpassed tests are forbidden in Layer 1 CI ({suite_dir.name}): {rep['xfailed']}",
                    file=sys.stderr,
                )
                return 1
            if rep.get("failed"):
                print(
                    f"ERROR: Failed tests recorded in {suite_dir.name}: {rep['failed']}",
                    file=sys.stderr,
                )
                return 1

            collected = rep.get("collected_nodeids", [])
            passed = rep.get("passed_nodeids", [])
            collected_files = rep.get("collected_files", {})
            if not collected:
                print(f"ERROR: Suite {suite_dir.name} collected zero pytest items", file=sys.stderr)
                return 1
            for tf in test_files:
                rel_tf = tf.resolve().relative_to(repo_root).as_posix()
                if collected_files.get(rel_tf, 0) < 1:
                    print(
                        f"ERROR: Discovered test file {rel_tf} collected zero pytest cases",
                        file=sys.stderr,
                    )
                    return 1
            if len(passed) != len(collected) or set(passed) != set(collected):
                missing_cases = sorted(set(collected) - set(passed))
                print(
                    f"ERROR: Executed-vs-collected mismatch in {suite_dir.name} "
                    f"({len(passed)}/{len(collected)} passed; unexecuted: {missing_cases})",
                    file=sys.stderr,
                )
                return 1

            all_passed_nodeids.extend(f"{suite_dir.name}::{nid}" for nid in passed)
            for rel, base_fn in rep.get("passed_witnesses", []):
                all_passed_witnesses.add((rel, base_fn))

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
                if key not in all_passed_witnesses:
                    missing.append(
                        f"Claim {cid} layer1_witnesses[{idx}]: ({key[0]}::{key[1]}) did NOT execute and pass in pytest"
                    )
    if missing:
        for err in missing:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"Verified {len(suites)} isolated Python audit suite(s) ({len(all_passed_nodeids)} passed test cases, "
        f"0 skipped, 0 deselected, 0 xfailed; all {checked_count} symbolic/numerical Layer 1 witnesses executed & passed)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
