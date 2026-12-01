#!/usr/bin/env python3
"""
Read-only local maintainer PR triage CLI (GOVERNANCE.md §3.2 Pre-Approval Scorecard).

Usage:
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/triage_pr.py <PR#> [--repo owner/repo]
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/triage_pr.py --all-open [--repo owner/repo]

Strictly read-only: queries GitHub via `gh api` and NEVER checks out or executes fork code.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

DEFAULT_REPO = "PhantasticUniverse/solve-quantum-gravity"
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

INFRA_PREFIXES = (".github/", "scripts/", "schemas/", "site_src/", "site/")
INFRA_EXACT = {"requirements.txt", "GOVERNANCE.md", "SECURITY.md", ".gitignore"}
AUDIT_PATH_RE = re.compile(r"^audits/([A-Za-z0-9_-]+)/(.+)$")
AUDIT_JSON_RE = re.compile(r"^audits/[A-Za-z0-9_-]+/audit\.json$")
SIPHON_PATH_RE = re.compile(r"^campaigns/[A-Za-z0-9._-]+/siphon/S[A-Za-z0-9_-]+\.json$")
BIDI_RE = re.compile(r"[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]")

FORBIDDEN_BASENAMES = {
    ".gitattributes",
    ".gitmodules",
    "conftest.py",
    "sitecustomize.py",
    "usercustomize.py",
    "pytest.ini",
    "pyproject.toml",
    "setup.cfg",
    "lakefile.lean",
    "_worker.js",
    "_redirects",
    "wrangler.toml",
    "wrangler.json",
    "wrangler.jsonc",
}
FORBIDDEN_SUFFIXES = (".pth", ".so", ".pyd", ".dylib", ".dll", ".pyc", ".pyo")

RED_FLAG_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Lean sorry", re.compile(r"\bsorry\b")),
    ("Lean custom axiom", re.compile(r"\baxiom\b")),
    ("Lean native_decide", re.compile(r"\bnative_decide\b")),
    ("Lean `by decide`", re.compile(r"\bby\s+decide\b")),
    ("Lean #eval", re.compile(r"#eval\b")),
    ("Lean run_cmd", re.compile(r"\brun_cmd\b")),
    ("Lean include_str", re.compile(r"\binclude_str\b")),
    ("Lean extern/implemented_by", re.compile(r"\b(?:extern|implemented_by)\b")),
    ("Lean unsafe/partial", re.compile(r"\b(?:unsafe|partial)\b")),
    ("Python eval(", re.compile(r"\beval\s*\(")),
    ("Python exec(", re.compile(r"\bexec\s*\(")),
    ("Python __import__", re.compile(r"\b__import__\b")),
    ("Python importlib", re.compile(r"\bimportlib\b")),
    ("Python builtins", re.compile(r"\bbuiltins\b")),
    ("Python os.environ", re.compile(r"\bos\.environ\b")),
    ("Python open(", re.compile(r"\bopen\s*\(")),
    ("Python shutil", re.compile(r"\bshutil\b")),
    ("subprocess", re.compile(r"\bsubprocess\b")),
    ("socket", re.compile(r"\bsocket\b")),
    ("urllib", re.compile(r"\burllib\b")),
    ("requests", re.compile(r"\brequests\b")),
    ("os.system/popen", re.compile(r"\bos\.(?:system|popen|exec\w*|spawn\w*)\b")),
    ("ctypes/gc/frame", re.compile(r"\b(?:ctypes|_getframe|tb_frame)\b")),
    ("http.client", re.compile(r"\bhttp\.client\b")),
]

DELETED_ASSERT_RE = re.compile(r"\bassert\b")


def _gh_api_json(endpoint: str) -> object:
    proc = subprocess.run(
        ["gh", "api", endpoint],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"gh api {endpoint} failed (rc={proc.returncode}): {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def _fetch_all_pr_files(repo: str, pr_num: int) -> list[dict]:
    files: list[dict] = []
    for page in range(1, 21):
        batch = _gh_api_json(f"repos/{repo}/pulls/{pr_num}/files?per_page=100&page={page}")
        if not isinstance(batch, list) or not batch:
            break
        files.extend(batch)
        if len(batch) < 100:
            break
    return files


def _fetch_open_prs(repo: str) -> list[int]:
    nums: list[int] = []
    for page in range(1, 11):
        batch = _gh_api_json(f"repos/{repo}/pulls?state=open&per_page=100&page={page}")
        if not isinstance(batch, list) or not batch:
            break
        for pr in batch:
            if isinstance(pr, dict) and isinstance(pr.get("number"), int):
                nums.append(int(pr["number"]))
        if len(batch) < 100:
            break
    return nums


def is_hidden_or_forbidden_cfg(filename: str) -> bool:
    parts = [seg.lower() for seg in filename.split("/") if seg]
    if not parts:
        return False
    if "functions" in parts:
        return True
    base = parts[-1]
    if base in FORBIDDEN_BASENAMES:
        return True
    if base.endswith(FORBIDDEN_SUFFIXES):
        return True
    return False


def classify_surface(files: list[dict]) -> tuple[str, list[str]]:
    filenames = sorted(str(f.get("filename", "")) for f in files)
    infra_hits = [f for f in filenames if f.startswith(INFRA_PREFIXES) or f in INFRA_EXACT]
    if infra_hits:
        return "INFRA-SENSITIVE", infra_hits
    all_added = bool(files) and all(f.get("status") == "added" for f in files)
    audit_suites = {m.group(1) for f in filenames if (m := AUDIT_PATH_RE.fullmatch(f))}
    if filenames and len(audit_suites) == 1 and all(AUDIT_PATH_RE.fullmatch(f) for f in filenames):
        return ("CLEAN ROUTE A" if all_added else "MODIFIES EXISTING AUDIT/SHARD — REVIEW REQUIRED"), []
    if len(filenames) == 1 and SIPHON_PATH_RE.fullmatch(filenames[0]):
        return ("CLEAN ROUTE B" if all_added else "MODIFIES EXISTING AUDIT/SHARD — REVIEW REQUIRED"), []
    return "MIXED / OTHER", []


def scan_patch_lines(files: list[dict]) -> list[tuple[str, str, str]]:
    """Scan added patch lines for §3.2 red flags and deleted lines for removed Python assertions."""
    findings: list[tuple[str, str, str]] = []
    for f in files:
        fname = str(f.get("filename", ""))
        patch = f.get("patch")
        if not isinstance(patch, str) or not patch:
            continue
        is_audit = fname.startswith("audits/")
        is_code = fname.endswith((".py", ".lean", ".sh", ".yml", ".yaml"))
        for raw_line in patch.splitlines():
            if raw_line.startswith("+") and not raw_line.startswith("+++"):
                added = raw_line[1:]
                if BIDI_RE.search(added):
                    findings.append((fname, "Unicode bidi control char (Trojan Source)", added.strip()[:100]))
                if not (is_audit or is_code):
                    continue
                for label, pat in RED_FLAG_PATTERNS:
                    if label.startswith("Lean ") and not fname.endswith(".lean"):
                        continue
                    if label.startswith("Python ") and not fname.endswith(".py"):
                        continue
                    if pat.search(added):
                        findings.append((fname, label, added.strip()[:100]))
            elif raw_line.startswith("-") and not raw_line.startswith("---"):
                removed = raw_line[1:]
                if fname.endswith(".py") and DELETED_ASSERT_RE.search(removed):
                    findings.append((fname, "Removed Python assert", removed.strip()[:100]))
    return findings


def triage_single_pr(repo: str, pr_num: int) -> int:
    try:
        pr = _gh_api_json(f"repos/{repo}/pulls/{pr_num}")
        files = _fetch_all_pr_files(repo, pr_num)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if not isinstance(pr, dict):
        print("ERROR: Unexpected PR response format", file=sys.stderr)
        return 1

    filenames = sorted(str(f.get("filename", "")) for f in files)
    surface, infra_hits = classify_surface(files)
    red_flags = scan_patch_lines(files)

    site_files = [f for f in filenames if f.startswith("site/")]
    hidden_cfg = [f for f in filenames if is_hidden_or_forbidden_cfg(f)]
    has_audit_json = any(AUDIT_JSON_RE.fullmatch(f) for f in filenames)
    truncated_patches = [str(f.get("filename", "")) for f in files if not f.get("patch")]

    author = ((pr.get("user") or {}).get("login")) or "unknown"
    base_ref = ((pr.get("base") or {}).get("ref")) or "?"
    head_repo = (((pr.get("head") or {}).get("repo") or {}).get("full_name")) or "deleted-fork"
    is_fork = head_repo.lower() != repo.lower()
    draft = bool(pr.get("draft"))
    state = str(pr.get("state", "?"))
    title = " ".join(str(pr.get("title", "")).split())[:100]

    print("=" * 76)
    print(f"SQG READ-ONLY PR TRIAGE SCORECARD (§3.2) — {repo}#{pr_num}")
    print("=" * 76)
    print(f"Title     : {title}")
    print(f"Author    : {author} | State: {state} | Draft: {draft}")
    print(f"Branch    : {head_repo} -> base `{base_ref}` ({'FORK' if is_fork else 'same-repo'})")
    print(f"Diff size : {len(files)} file(s), +{pr.get('additions', 0)} / -{pr.get('deletions', 0)}")
    print(f"Surface   : {surface}")
    print("")
    print("Files touched:")
    for f in sorted(files, key=lambda item: str(item.get("filename", ""))):
        print(f"  - [{f.get('status', '?')}] {f.get('filename', '')}")
    print("")

    checks: list[tuple[str, str, str]] = []
    checks.append(
        (
            "Base branch is `main`",
            "PASS" if base_ref == "main" else "BLOCK",
            f"base={base_ref}",
        )
    )
    checks.append(
        (
            "No committed `site/` files",
            "PASS" if not site_files else "BLOCK",
            f"{len(site_files)} site/ file(s)",
        )
    )
    checks.append(
        (
            "No forbidden/hidden config or binary files",
            "PASS" if not hidden_cfg else "BLOCK",
            ", ".join(hidden_cfg) or "clean",
        )
    )
    checks.append(
        (
            "No infra/workflow/script edits",
            "PASS" if not infra_hits else "REVIEW REQUIRED",
            ", ".join(infra_hits) or "none",
        )
    )
    if surface == "MODIFIES EXISTING AUDIT/SHARD — REVIEW REQUIRED":
        checks.append(
            (
                "Only adds new files (does not edit/delete existing audit/shard)",
                "REVIEW REQUIRED",
                "modifies or deletes existing audit/shard file(s)",
            )
        )
    if surface == "CLEAN ROUTE A":
        checks.append(
            (
                "Route A includes `audits/<suite>/audit.json`",
                "PASS" if has_audit_json else "REVIEW REQUIRED",
                "present" if has_audit_json else "missing audit.json",
            )
        )
    checks.append(
        (
            "Patch red-flag scan (added code & removed asserts)",
            "PASS" if not red_flags else "REVIEW REQUIRED",
            f"{len(red_flags)} hit(s)",
        )
    )
    if truncated_patches:
        checks.append(
            (
                "All patches returned by GitHub API",
                "REVIEW REQUIRED",
                f"{len(truncated_patches)} large/binary file(s) without inline patch — inspect in browser UI",
            )
        )

    print("§3.2 Pre-Approval Scorecard:")
    for label, status, detail in checks:
        print(f"  [{status:15s}] {label} ({detail})")

    if red_flags:
        print("\nRed-Flag Line Hits (inspect manually in GitHub diff UI before CI approval):")
        for fn, lbl, snippet in red_flags[:40]:
            print(f"  - {fn} [{lbl}]: {snippet}")
        if len(red_flags) > 40:
            print(f"  ... ({len(red_flags) - 40} more)")

    has_block = any(s == "BLOCK" for _, s, _ in checks)
    has_review = any(s == "REVIEW REQUIRED" for _, s, _ in checks)
    verdict = "BLOCK (do not approve CI yet)" if has_block else (
        "MANUAL DIFF AUDIT REQUIRED before CI approval" if has_review else "CLEAN SURFACE — proceed with manual §3.2 diff check & CI approval"
    )
    print("")
    print(f"Recommendation: {verdict}")
    print("(Reminder: never check out or execute fork code on a credentialed workstation.)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only maintainer PR triage scorecard (GOVERNANCE.md §3.2).")
    parser.add_argument("pr_number", nargs="?", type=int, help="GitHub Pull Request number to inspect via gh api")
    parser.add_argument("--all-open", action="store_true", help="Inspect all open Pull Requests in batch mode")
    parser.add_argument("--repo", default=DEFAULT_REPO, help=f"Repository owner/name (default: {DEFAULT_REPO})")
    args = parser.parse_args(argv)

    if not REPO_RE.fullmatch(args.repo) or ".." in args.repo:
        print(f"ERROR: Invalid --repo value {args.repo!r} (expected owner/repo).", file=sys.stderr)
        return 1

    if args.all_open and args.pr_number is not None:
        print("ERROR: Specify either a PR number or --all-open, not both.", file=sys.stderr)
        return 1
    if not args.all_open and args.pr_number is None:
        parser.error("provide a PR number or pass --all-open")

    if args.all_open:
        try:
            pr_nums = _fetch_open_prs(args.repo)
        except Exception as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        if not pr_nums:
            print(f"No open Pull Requests in {args.repo}.")
            return 0
        rc = 0
        for idx, num in enumerate(pr_nums):
            if idx > 0:
                print("")
            if triage_single_pr(args.repo, num) != 0:
                rc = 1
        return rc

    return triage_single_pr(args.repo, int(args.pr_number))


if __name__ == "__main__":
    raise SystemExit(main())
