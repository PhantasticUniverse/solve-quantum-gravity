#!/usr/bin/env python3
"""
Strict isolated Python pytest runner + Layer 1 witness execution gate for solvequantumgravity.com.

Security & integrity invariants:
  1. Discovers every Python audit suite under `audits/*/` (requiring at least one `test_*.py`
     for every suite containing any `.py` file) and FORBIDS `conftest.py`, `pytest.ini`,
     `tox.ini`, `setup.cfg`, or `pyproject.toml` anywhere under `audits/`.
  2. Executes EACH suite in a fresh isolated Python subprocess with `--noconftest`,
     `--import-mode=append`, `-o addopts=`, `-c /dev/null`, `-p no:cacheprovider`,
     `PYTHONDONTWRITEBYTECODE=1`, and `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, stripping
     `PYTHONPATH`/`PYTHONSTARTUP`/`PYTEST_ADDOPTS`/`PYTEST_PLUGINS`, pruning repo paths
     before importing `pytest`, and appending `suite_dir` after stdlib & site-packages
     so suite helpers cannot shadow installed frameworks or collide across suites.
  3. Hooks `pytest_collectreport`, `pytest_deselected`, `pytest_collection_finish`, and
     `pytest_runtest_logreport` to FORBID collection-stage skips/errors (`allow_module_level`,
     `importorskip`), deselections, empty `test_*.py` files, runtime skips/xfails/failures,
     and early `pytest.exit(..., returncode=0)` aborts — verifying exact collected-vs-passed
     parity over full parametrized case IDs.
  4. Verifies that EVERY `"symbolic"` and `"numerical"` Layer 1 witness in
     `campaigns/*/claims.json` actually executed and passed.
"""

from __future__ import annotations

import ast
import inspect
import json
import os
import site
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

FORBIDDEN_PYTEST_FILES = {
    "conftest.py",
    "pytest.ini",
    ".pytest.ini",
    "pytest.toml",
    ".pytest.toml",
    "tox.ini",
    "setup.cfg",
    "pyproject.toml",
    "sitecustomize.py",
    "usercustomize.py",
    "pyvenv.cfg",
    "pytest.py",
    "_pytest.py",
    "pluggy.py",
}
FORBIDDEN_PYTEST_DIRS = {"_pytest", "pytest", "pluggy", ".venv", "__pycache__", "sitecustomize", "usercustomize"}
FORBIDDEN_COMPILED_SUFFIXES = (".pyc", ".pyo", ".so", ".pyd", ".dylib", ".dll", ".pth")


class StrictWitnessRecorder:
    def __init__(self, repo_root: Path, allowed_plugin_roots: list[Path]) -> None:
        self.repo_root = repo_root.resolve()
        self.allowed_plugin_roots = [r.resolve() for r in allowed_plugin_roots]
        self.rootpath = self.repo_root
        self.collected_nodeids: list[str] = []
        self.collected_files: dict[str, int] = {}
        self.nodeid_to_rel: dict[str, str] = {}
        self.setup_passed: set[str] = set()
        self.call_passed: set[str] = set()
        self.teardown_passed: set[str] = set()
        self.passed_nodeids: list[str] = []
        self.passed_witnesses: set[tuple[str, str]] = set()
        self.collect_skipped: list[str] = []
        self.collect_failed: list[str] = []
        self.deselected: list[str] = []
        self.skipped: list[str] = []
        self.xfailed: list[str] = []
        self.failed: list[str] = []
        self.forbidden_plugins: list[str] = []
        self.skipped_plugins: list[str] = []
        self.plugins_frozen: bool = False
        self.initial_plugin_ids: set[int] = set()
        self.session_finished: bool = False
        self.session_exitstatus: int | None = None
        self.session_shouldstop: bool = False

    def _rel_from_fspath(self, fspath: str) -> str:
        p = Path(fspath)
        resolved = p.resolve() if p.is_absolute() else (self.rootpath / p).resolve()
        return resolved.relative_to(self.repo_root).as_posix()

    def _check_plugin_origin(self, plugin: object, name: str | None = None) -> None:
        if plugin is self:
            return
        label = name or getattr(plugin, "__name__", None) or type(plugin).__name__
        if self.plugins_frozen and id(plugin) not in self.initial_plugin_ids:
            self.forbidden_plugins.append(f"post-configure plugin {label}")
            return
        target = plugin if inspect.ismodule(plugin) or inspect.isclass(plugin) or inspect.isroutine(plugin) else type(plugin)
        try:
            src = inspect.getsourcefile(target) or getattr(target, "__file__", None)
        except (TypeError, OSError):
            src = getattr(target, "__file__", None)
        if not src:
            self.forbidden_plugins.append(f"unlocated plugin {label}")
            return
        try:
            p = Path(src).resolve()
        except OSError:
            self.forbidden_plugins.append(f"unresolvable plugin {label}")
            return
        if not any(p.is_relative_to(root) for root in self.allowed_plugin_roots):
            display = p.relative_to(self.repo_root).as_posix() if p.is_relative_to(self.repo_root) else str(p)
            self.forbidden_plugins.append(f"{label} ({display})")

    def _audit_plugin_manager(self, pluginmanager) -> None:
        for plugin in pluginmanager.get_plugins():
            self._check_plugin_origin(plugin, pluginmanager.get_name(plugin))
        for item in getattr(pluginmanager, "skipped_plugins", ()) or ():
            self.skipped_plugins.append(str(item))

    def pytest_plugin_registered(self, plugin, plugin_name, manager) -> None:
        self._check_plugin_origin(plugin, plugin_name)

    def pytest_configure(self, config) -> None:
        self.rootpath = Path(config.rootpath).resolve()
        self._audit_plugin_manager(config.pluginmanager)

    def pytest_sessionstart(self, session) -> None:
        # Runs after all built-in configure/sessionstart plugins register and BEFORE any test file is imported.
        self._audit_plugin_manager(session.config.pluginmanager)
        self.initial_plugin_ids = {id(p) for p in session.config.pluginmanager.get_plugins()}
        self.plugins_frozen = True

    def pytest_collectreport(self, report) -> None:
        if report.skipped:
            self.collect_skipped.append(report.nodeid)
        elif report.failed:
            self.collect_failed.append(report.nodeid)

    def pytest_deselected(self, items) -> None:
        for item in items:
            self.deselected.append(item.nodeid)

    def pytest_collection_finish(self, session) -> None:
        self._audit_plugin_manager(session.config.pluginmanager)
        self.collected_nodeids = [item.nodeid for item in session.items]
        counts: dict[str, int] = {}
        for item in session.items:
            rel = Path(item.path).resolve().relative_to(self.repo_root).as_posix()
            self.nodeid_to_rel[item.nodeid] = rel
            counts[rel] = counts.get(rel, 0) + 1
        self.collected_files = counts

    def pytest_sessionfinish(self, session, exitstatus) -> None:
        self._audit_plugin_manager(session.config.pluginmanager)
        self.session_finished = True
        self.session_exitstatus = int(exitstatus)
        self.session_shouldstop = bool(getattr(session, "shouldstop", False))

    def pytest_runtest_logreport(self, report) -> None:
        # Handle xfail/xpass (pytest marks xfail as skipped+wasxfail and xpass as passed+wasxfail)
        if getattr(report, "wasxfail", None) is not None:
            self.xfailed.append(report.nodeid)
            return
        if report.when == "call":
            if report.passed:
                self.call_passed.add(report.nodeid)
                self.passed_nodeids.append(report.nodeid)
                fspath, _, func_part = report.nodeid.partition("::")
                rel = self.nodeid_to_rel.get(report.nodeid) or self._rel_from_fspath(fspath)
                base_func = func_part.split("[", 1)[0]
                self.passed_witnesses.add((rel, base_func))
            elif report.skipped:
                self.skipped.append(report.nodeid)
            elif report.failed:
                self.failed.append(report.nodeid)
        elif report.when == "setup":
            if report.passed:
                self.setup_passed.add(report.nodeid)
            elif report.skipped:
                self.skipped.append(report.nodeid)
            elif report.failed:
                self.failed.append(report.nodeid)
        elif report.when == "teardown":
            if report.passed:
                self.teardown_passed.add(report.nodeid)
            elif report.skipped:
                self.skipped.append(report.nodeid)
            elif report.failed:
                self.failed.append(report.nodeid)


_REPO_SOURCE_SUBTREES = ("audits", "scripts", "campaigns", "site", "site_src", "protocol", ".github", ".git")
_FORBIDDEN_TRACKED_SEGMENTS = {
    ".venv",
    "__pycache__",
    "pyvenv.cfg",
    "sitecustomize",
    "sitecustomize.py",
    "usercustomize",
    "usercustomize.py",
}


def _forbidden_tracked_venv_files(repo_resolved: Path) -> list[str]:
    """Return any git-tracked venv, bytecode/compiled extension, pyvenv.cfg, *.pth, or sitecustomize/usercustomize path at any depth/casing."""
    bad: list[str] = []
    for tracked in _git_tracked_files(repo_resolved):
        parts = [seg.lower() for seg in tracked.split("/") if seg]
        if not parts:
            continue
        if any(seg in _FORBIDDEN_TRACKED_SEGMENTS for seg in parts) or parts[-1].endswith(FORBIDDEN_COMPILED_SUFFIXES):
            bad.append(tracked)
    return bad


def _is_same_or_under_icase(path: Path, root: Path) -> bool:
    """Case-insensitive path containment with exact segment boundary (handles macOS APFS & Linux)."""
    p_lc = path.as_posix().rstrip("/").lower()
    r_lc = root.as_posix().rstrip("/").lower()
    return p_lc == r_lc or p_lc.startswith(r_lc + "/")


def _rel_icase(path: Path, root: Path) -> str | None:
    p_lc = path.as_posix().rstrip("/").lower()
    r_lc = root.as_posix().rstrip("/").lower()
    if p_lc == r_lc:
        return ""
    if p_lc.startswith(r_lc + "/"):
        return p_lc[len(r_lc) + 1 :]
    return None


def _git_tracked_files(repo_resolved: Path, *pathspecs: str) -> list[str]:
    """Return any git-tracked paths matching pathspecs via NUL-delimited `git ls-files -z` (zero C-quoting)."""
    if not (repo_resolved / ".git").exists():
        return []
    cmd = ["git", "-C", str(repo_resolved), "ls-files", "-z"]
    if pathspecs:
        cmd.extend(["--", *pathspecs])
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git ls-files -z check failed: {err}")
    raw = proc.stdout.decode("utf-8", errors="surrogateescape")
    return [entry for entry in raw.split("\0") if entry]


def _has_tracked_prefix_icase(repo_resolved: Path, rel_prefix_lc: str) -> bool:
    """Return True if any git-tracked path equals or lives under rel_prefix_lc (case-insensitively)."""
    norm = rel_prefix_lc.strip("/").lower()
    if not norm:
        return True
    for tracked in _git_tracked_files(repo_resolved):
        t_lc = tracked.lower()
        if t_lc == norm or t_lc.startswith(norm + "/"):
            return True
    return False


def _has_symlink_component_in_repo(
    raw_path: Path,
    repo_resolved: Path,
    *,
    allowed_venv_root: Path | None = None,
) -> bool:
    """
    Walk `raw_path` using physical POSIX namei() semantics (never collapsing `symlink/..`
    lexically) and return True if ANY symlink component resides strictly inside `repo_resolved`
    (its physical parent is at or under `repo_resolved`), while allowing symlinks strictly
    outside the repository (including `/tmp` or a symlinked repository root) and standard
    Linux venv `<venv>/lib64 -> lib` self-links.
    """
    raw_str = str(raw_path)
    if os.path.isabs(raw_str):
        cur_phys = Path("/")
        queue = [seg for seg in raw_str.split("/") if seg and seg != "."]
    else:
        cwd_env = os.environ.get("PWD")
        if cwd_env and os.path.isabs(cwd_env) and _has_symlink_component_in_repo(Path(cwd_env), repo_resolved):
            return True
        cur_phys = Path.cwd().resolve()
        queue = [seg for seg in raw_str.split("/") if seg and seg != "."]

    hops = 0
    while queue:
        seg = queue.pop(0)
        if not seg or seg == ".":
            continue
        if seg == "..":
            cur_phys = cur_phys.parent
            continue
        nxt = cur_phys / seg
        if _is_same_or_under_icase(cur_phys, repo_resolved) and nxt.is_symlink():
            if allowed_venv_root is not None and _rel_icase(cur_phys, allowed_venv_root) == "" and seg == "lib64":
                try:
                    t_lib64 = os.readlink(nxt)
                except OSError:
                    return True
                if t_lib64 not in {"lib", "./lib"}:
                    return True
            else:
                return True
        if nxt.is_symlink():
            hops += 1
            if hops > 40:
                return True
            try:
                target = os.readlink(nxt)
            except OSError:
                return True
            t_segs = [s for s in target.split("/") if s and s != "."]
            if os.path.isabs(target):
                cur_phys = Path("/")
                queue = t_segs + queue
            else:
                queue = t_segs + queue
            continue
        cur_phys = nxt
    return False


def _trusted_interpreter_dirs(repo_resolved: Path) -> list[Path]:
    """
    Return the active Python interpreter's own stdlib / site-packages directories so a
    genuine untracked repo-local virtual environment (such as `.venv` created locally by
    README / join.txt) works cleanly while strictly excluding:
      - any in-repo virtual environment in CI (`CI=true`/`CI=1`/`GITHUB_ACTIONS=true`),
      - any git-tracked (case-insensitively) or symlinked `pyvenv.cfg` / venv directory inside the repo,
      - the repository root and all source/audit/config subtrees (case-insensitively).
    """
    forbidden_subtrees = [(repo_resolved / sub).resolve() for sub in _REPO_SOURCE_SUBTREES]
    raw_prefix = Path(sys.prefix)
    prefix_resolved = raw_prefix.resolve()
    pyvenv_cfg = prefix_resolved / "pyvenv.cfg"
    in_ci = os.environ.get("CI") in {"true", "1"} or os.environ.get("GITHUB_ACTIONS") == "true"

    in_repo_venv = False
    rel_prefix_lc = _rel_icase(prefix_resolved, repo_resolved)
    if (
        not in_ci
        and rel_prefix_lc
        and not any(_is_same_or_under_icase(prefix_resolved, f) for f in forbidden_subtrees)
        and not _has_symlink_component_in_repo(raw_prefix, repo_resolved)
        and pyvenv_cfg.is_file()
        and not pyvenv_cfg.is_symlink()
        and not _has_tracked_prefix_icase(repo_resolved, rel_prefix_lc)
    ):
        in_repo_venv = True

    candidates: list[str] = []
    sc_paths = sysconfig.get_paths()
    for key in ("stdlib", "platstdlib", "purelib", "platlib"):
        val = sc_paths.get(key)
        if val:
            candidates.append(val)
    if hasattr(site, "getsitepackages"):
        candidates.extend(site.getsitepackages())
    if hasattr(site, "getusersitepackages"):
        usp = site.getusersitepackages()
        if isinstance(usp, str):
            candidates.append(usp)

    venv_root_opt = prefix_resolved if in_repo_venv else None
    trusted: list[Path] = []
    seen: set[Path] = set()
    for raw in candidates:
        if not raw:
            continue
        if _has_symlink_component_in_repo(Path(raw), repo_resolved, allowed_venv_root=venv_root_opt):
            raise RuntimeError(f"Refusing interpreter path containing an in-repo symlink component: {raw}")
        try:
            p = Path(raw).resolve()
        except OSError:
            continue
        if p in seen or not p.is_dir():
            continue
        if _rel_icase(p, repo_resolved) == "" or any(_is_same_or_under_icase(p, f) for f in forbidden_subtrees):
            continue
        if _is_same_or_under_icase(p, repo_resolved):
            if not (in_repo_venv and _rel_icase(p, prefix_resolved)):
                continue
        seen.add(p)
        trusted.append(p)
    return trusted


def _path_in_any_root(path: Path, roots: list[Path]) -> bool:
    return any(_is_same_or_under_icase(path, root) for root in roots)


def _validate_sys_path_no_repo_symlinks(repo_resolved: Path) -> None:
    """Fail closed if any active sys.path entry traverses a symlink component residing inside the repo."""
    prefix_resolved = Path(sys.prefix).resolve()
    venv_root_opt = prefix_resolved if _rel_icase(prefix_resolved, repo_resolved) else None
    for entry in sys.path:
        if not entry:
            continue
        if _has_symlink_component_in_repo(Path(entry), repo_resolved, allowed_venv_root=venv_root_opt):
            raise RuntimeError(f"Refusing sys.path entry containing an in-repo symlink component: {entry}")


def _run_suite_worker(repo_root: Path, suite_dir: Path, report_path: Path, test_files: list[Path]) -> int:
    if sys.flags.optimize != 0:
        raise RuntimeError("Refusing to execute Layer 1 pytest worker under Python optimize mode (-O / PYTHONOPTIMIZE)")
    if sys.pycache_prefix is not None:
        raise RuntimeError(f"Refusing to execute Layer 1 pytest worker with PYTHONPYCACHEPREFIX set: {sys.pycache_prefix!r}")
    # Remove any repo-local source/audit directories from sys.path BEFORE importing pytest so a
    # suite-local pytest.py / pluggy.py / sitecustomize.py can NEVER shadow the real test framework,
    # while preserving the active interpreter's own site-packages (including an untracked in-repo `.venv`).
    repo_resolved = repo_root.resolve()
    _validate_sys_path_no_repo_symlinks(repo_resolved)
    trusted_dirs = _trusted_interpreter_dirs(repo_resolved)
    forbidden_subtrees = [(repo_resolved / sub).resolve() for sub in _REPO_SOURCE_SUBTREES]

    filtered_path: list[str] = []
    for entry in sys.path:
        if not entry:
            continue
        try:
            ep = Path(entry).resolve()
        except OSError:
            continue
        if _is_same_or_under_icase(ep, repo_resolved) and not _path_in_any_root(ep, trusted_dirs):
            continue
        filtered_path.append(entry)
    sys.path[:] = filtered_path

    import _pytest
    import pluggy
    import pytest

    allowed_roots: list[Path] = []
    for mod in (pytest, _pytest, pluggy):
        mf = getattr(mod, "__file__", None)
        if not mf:
            raise RuntimeError(f"Installed test framework module {mod.__name__} missing __file__")
        mp = Path(mf).resolve()
        if any(_is_same_or_under_icase(mp, f) for f in forbidden_subtrees):
            raise RuntimeError(f"Refusing to execute shadowed {mod.__name__} inside repo source tree: {mp}")
        if _is_same_or_under_icase(mp, repo_resolved) and not _path_in_any_root(mp, trusted_dirs):
            raise RuntimeError(f"Refusing to execute shadowed {mod.__name__} inside repository: {mp}")
        allowed_roots.append(mp.parent)

    # Append suite_dir AFTER stdlib & site-packages so suite helpers import cleanly without shadowing frameworks
    suite_str = str(suite_dir.resolve())
    if suite_str not in sys.path:
        sys.path.append(suite_str)

    # Mark pytest_sessionstart trylast so built-in fixtures/session plugins register first,
    # while freezing strictly BEFORE any test file is imported or collected.
    StrictWitnessRecorder.pytest_sessionstart = pytest.hookimpl(trylast=True)(StrictWitnessRecorder.pytest_sessionstart)
    recorder = StrictWitnessRecorder(repo_resolved, allowed_roots)
    rc = 1
    try:
        rc = int(
            pytest.main(
                [
                    "-q",
                    "-p",
                    "no:cacheprovider",
                    "--noconftest",
                    "--import-mode=append",
                    "--rootdir",
                    str(repo_resolved),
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
            "setup_passed": sorted(recorder.setup_passed),
            "call_passed": sorted(recorder.call_passed),
            "teardown_passed": sorted(recorder.teardown_passed),
            "passed_nodeids": recorder.passed_nodeids,
            "passed_witnesses": sorted([list(k) for k in recorder.passed_witnesses]),
            "collect_skipped": recorder.collect_skipped,
            "collect_failed": recorder.collect_failed,
            "deselected": recorder.deselected,
            "skipped": recorder.skipped,
            "xfailed": recorder.xfailed,
            "failed": recorder.failed,
            "forbidden_plugins": sorted(set(recorder.forbidden_plugins)),
            "skipped_plugins": sorted(set(recorder.skipped_plugins)),
            "session_finished": recorder.session_finished,
            "session_exitstatus": recorder.session_exitstatus,
            "session_shouldstop": recorder.session_shouldstop,
        }
        report_path.write_text(json.dumps(payload), encoding="utf-8", newline="\n")
    return rc


def _check_for_pytest_plugins_decl(py_path: Path, repo_root: Path) -> str | None:
    """AST-scan audit Python files to forbid any `pytest_plugins` binding (assign, unpack, walrus, loop, def, import)."""
    rel = py_path.relative_to(repo_root).as_posix()
    try:
        tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=rel)
    except SyntaxError as exc:
        return f"Python syntax error in {rel}: {exc}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id == "pytest_plugins":
            return f"Forbidden `pytest_plugins` binding in {rel}:{node.lineno}"
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler)) and node.name == "pytest_plugins":
            return f"Forbidden `pytest_plugins` definition in {rel}:{node.lineno}"
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                bound = alias.asname or alias.name.split(".", 1)[0]
                if bound == "pytest_plugins":
                    return f"Forbidden `pytest_plugins` import binding in {rel}:{node.lineno}"
    return None


def discover_python_suites(repo_root: Path) -> tuple[list[tuple[Path, list[Path]]], list[str]]:
    audits_dir = repo_root / "audits"
    scripts_dir = repo_root / "scripts"
    suites: list[tuple[Path, list[Path]]] = []
    errors: list[str] = []
    tracked_venv = _forbidden_tracked_venv_files(repo_root.resolve())
    if tracked_venv:
        errors.append(
            f"Forbidden git-tracked virtual environment / bytecode / extension / pyvenv.cfg / .pth / sitecustomize files: {tracked_venv}"
        )
    if audits_dir.is_symlink():
        return [], errors + ["Forbidden symlink at audits/"]
    if not audits_dir.is_dir():
        return [], errors + ["Missing audits/ directory"]

    # Reject pre-existing bytecode, compiled extensions, symlinks, or site hooks in scripts/ or top-level repo root
    for top_repo_entry in sorted(repo_root.iterdir()):
        nm_lc = top_repo_entry.name.lower()
        if (
            nm_lc in {"__pycache__", "sitecustomize", "usercustomize", "sitecustomize.py", "usercustomize.py", "pyvenv.cfg"}
            or nm_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES)
        ):
            errors.append(
                f"Forbidden top-level bytecode/extension/hook artifact in repo root: {top_repo_entry.name}"
            )
    if scripts_dir.is_symlink():
        errors.append("Forbidden symlink at scripts/")
    elif scripts_dir.is_dir():
        for dirpath, dirnames, filenames in os.walk(scripts_dir, followlinks=False):
            dp = Path(dirpath)
            for d in sorted(dirnames):
                full_d = dp / d
                if full_d.is_symlink():
                    errors.append(f"Forbidden symlink directory under scripts/: {full_d.relative_to(repo_root).as_posix()}")
                if d.lower() in FORBIDDEN_PYTEST_DIRS:
                    errors.append(f"Forbidden bytecode/venv/shadow directory under scripts/: {full_d.relative_to(repo_root).as_posix()}")
            dirnames[:] = [d for d in sorted(dirnames) if d.lower() not in FORBIDDEN_PYTEST_DIRS and not (dp / d).is_symlink()]
            for fn in sorted(filenames):
                full_f = dp / fn
                if full_f.is_symlink():
                    errors.append(f"Forbidden symlink file under scripts/: {full_f.relative_to(repo_root).as_posix()}")
                fn_lc = fn.lower()
                if fn_lc in {"sitecustomize.py", "usercustomize.py", "pyvenv.cfg"} or fn_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES):
                    errors.append(f"Forbidden bytecode/extension/hook file under scripts/: {full_f.relative_to(repo_root).as_posix()}")

    for top_entry in sorted(audits_dir.iterdir()):
        if top_entry.is_file() and top_entry.suffix.lower() == ".py":
            errors.append(
                f"Stray top-level Python file under audits/ is forbidden (use audits/<suite>/): "
                f"{top_entry.relative_to(repo_root).as_posix()}"
            )

    for dirpath, dirnames, filenames in os.walk(audits_dir, followlinks=False):
        dp = Path(dirpath)
        next_dirs: list[str] = []
        for d in sorted(dirnames):
            full_d = dp / d
            if full_d.is_symlink():
                errors.append(f"Forbidden symlink directory under audits/: {full_d.relative_to(repo_root).as_posix()}")
                continue
            d_lc = d.lower()
            if d_lc in FORBIDDEN_PYTEST_DIRS:
                rel_d = full_d.relative_to(repo_root).as_posix()
                errors.append(f"Forbidden pytest/pluggy/venv/bytecode directory under audits/: {rel_d}")
                continue
            if d_lc == ".lake":
                if d != ".lake" or not (dp / "lakefile.toml").is_file():
                    errors.append(f"Forbidden .lake directory outside a Lean package: {full_d.relative_to(repo_root).as_posix()}")
                    continue
                for sub_root, sub_dirs, sub_files in os.walk(full_d, followlinks=False):
                    sr = Path(sub_root)
                    for sd in sorted(sub_dirs):
                        if (sr / sd).is_symlink():
                            errors.append(f"Forbidden symlink directory inside .lake/: {(sr / sd).relative_to(repo_root).as_posix()}")
                        if sd.lower() in FORBIDDEN_PYTEST_DIRS:
                            errors.append(f"Forbidden directory inside .lake/: {(sr / sd).relative_to(repo_root).as_posix()}")
                    for sf in sorted(sub_files):
                        if (sr / sf).is_symlink():
                            errors.append(f"Forbidden symlink file inside .lake/: {(sr / sf).relative_to(repo_root).as_posix()}")
                        sf_lc = sf.lower()
                        if sf_lc.endswith(".py") or sf_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES):
                            errors.append(f"Forbidden Python/bytecode/extension file inside .lake/: {(sr / sf).relative_to(repo_root).as_posix()}")
                continue
            next_dirs.append(d)
        dirnames[:] = next_dirs
        for fn in sorted(filenames):
            full_f = dp / fn
            if full_f.is_symlink():
                errors.append(f"Forbidden symlink file under audits/: {full_f.relative_to(repo_root).as_posix()}")
            fn_lc = fn.lower()
            if fn_lc.endswith(".py") and not fn.endswith(".py"):
                rel = full_f.relative_to(repo_root).as_posix()
                errors.append(f"Forbidden non-lowercase .py extension under audits/ (must end with lowercase .py): {rel}")
            if fn_lc in FORBIDDEN_PYTEST_FILES or fn_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES):
                rel = full_f.relative_to(repo_root).as_posix()
                errors.append(f"Forbidden pytest hook/config/shadowing/bytecode/extension file under audits/: {rel}")

    for sub in sorted(audits_dir.iterdir()):
        if not sub.is_dir():
            continue
        py_files: list[Path] = []
        test_files: list[Path] = []
        for dirpath, dirnames, filenames in os.walk(sub, followlinks=False):
            dp = Path(dirpath)
            dirnames[:] = [
                d
                for d in sorted(dirnames)
                if d.lower() not in FORBIDDEN_PYTEST_DIRS and d.lower() != ".lake" and not (dp / d).is_symlink()
            ]
            for fn in sorted(filenames):
                if fn.endswith(".py"):
                    fp = dp / fn
                    perr = _check_for_pytest_plugins_decl(fp, repo_root)
                    if perr:
                        errors.append(perr)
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
    if sys.flags.optimize != 0:
        print("ERROR: Refusing to run Layer 1 pytest witness gate under Python optimize mode (-O / PYTHONOPTIMIZE).", file=sys.stderr)
        return 1
    args = sys.argv[1:] if argv is None else argv
    if len(args) >= 5 and args[0] == "--suite-worker":
        repo_root = Path(args[1]).resolve()
        suite_dir = Path(args[2]).resolve()
        report_path = Path(args[3]).resolve()
        test_files = [Path(p).resolve() for p in args[4:]]
        return _run_suite_worker(repo_root, suite_dir, report_path, test_files)

    repo_root = Path(__file__).resolve().parent.parent
    try:
        repo_resolved = repo_root.resolve()
        _validate_sys_path_no_repo_symlinks(repo_resolved)
        _trusted_interpreter_dirs(repo_resolved)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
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
            for bad_env in (
                "PYTHONPATH",
                "PYTHONSTARTUP",
                "PYTHONUSERBASE",
                "PYTHONHOME",
                "PYTHONPLATLIBDIR",
                "PYTHONINSPECT",
                "PYTHONPYCACHEPREFIX",
                "PYTHONOPTIMIZE",
                "PYTHONBREAKPOINT",
                "PYTHON_FROZEN_MODULES",
                "PYTHONPROFILEIMPORTTIME",
                "PYTHONEXECUTABLE",
                "__PYVENV_LAUNCHER__",
                "PYTEST_ADDOPTS",
                "PYTEST_PLUGINS",
            ):
                env.pop(bad_env, None)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

            proc = subprocess.run(
                [
                    sys.executable,
                    script_self,
                    "--suite-worker",
                    str(repo_root),
                    str(suite_dir.resolve()),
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
            if rep.get("forbidden_plugins"):
                print(
                    f"ERROR: Disallowed/post-configure pytest plugin(s) forbidden in Layer 1 CI ({suite_dir.name}): {rep['forbidden_plugins']}",
                    file=sys.stderr,
                )
                return 1
            if rep.get("skipped_plugins"):
                print(
                    f"ERROR: Skipped pytest plugin(s) forbidden in Layer 1 CI ({suite_dir.name}): {rep['skipped_plugins']}",
                    file=sys.stderr,
                )
                return 1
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
            if rep.get("session_finished") is not True or rep.get("session_exitstatus") != 0 or rep.get("session_shouldstop"):
                print(
                    f"ERROR: Pytest session in {suite_dir.name} did not finish cleanly "
                    f"(finished={rep.get('session_finished')}, exitstatus={rep.get('session_exitstatus')}, "
                    f"shouldstop={rep.get('session_shouldstop')})",
                    file=sys.stderr,
                )
                return 1

            collected = rep.get("collected_nodeids", [])
            collected_set = set(collected)
            passed = rep.get("passed_nodeids", [])
            setup_passed = set(rep.get("setup_passed", []))
            call_passed = set(rep.get("call_passed", []))
            teardown_passed = set(rep.get("teardown_passed", []))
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
            if (
                len(passed) != len(collected)
                or len(collected_set) != len(collected)
                or setup_passed != collected_set
                or call_passed != collected_set
                or teardown_passed != collected_set
            ):
                missing_setup = sorted(collected_set - setup_passed)
                missing_call = sorted(collected_set - call_passed)
                missing_teardown = sorted(collected_set - teardown_passed)
                print(
                    f"ERROR: Incomplete test-phase completion in {suite_dir.name} "
                    f"(collected={len(collected)}, missing setup={missing_setup}, "
                    f"missing call={missing_call}, missing teardown={missing_teardown})",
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
