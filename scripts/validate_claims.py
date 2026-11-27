#!/usr/bin/env python3
"""Validate all campaign claim graphs, siphon sources, task desks, and graveyard ledgers."""

from __future__ import annotations

import json
import re
import sys
from collections import deque
from pathlib import Path
from urllib.parse import urlparse

VALID_STATUSES = {
    "verified_within_scope",
    "partially_checked",
    "open_obligation",
    "unverified_assumption",
    "unverified",
    "gap_identified",
    "blocked_by_upstream",
    "refuted",
}

PROPAGATING_STATUSES = {
    "gap_identified",
    "refuted",
    "unverified_assumption",
    "open_obligation",
    "unverified",
}

VALID_TASK_KINDS = {"lean", "symbolic", "numerical", "analytical_or_numerical", "siphon"}
VALID_TASK_STATUSES = {"open", "claimed", "verified", "closed"}
VALID_TASK_DIFFICULTIES = {"warmup", "solid", "hard", "open_research"}
EVIDENCE_KEYS = ("lean_checked", "symbolic_checked", "numerical_tested", "physical_scope_reviewed")
ALLOWED_AUDIT_EXTENSIONS = {".lean", ".py", ".md", ".txt", ".toml", ".json", ".csv"}

AUDIT_REL_RE = re.compile(r"^audits/[A-Za-z0-9._/-]+$")
PINNED_PATH_RE = re.compile(r"(?:/releases/tag/[^/\s]+|/commit/[0-9a-f]{7,40})/?$", re.IGNORECASE)


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def is_safe_https_url(url: str) -> bool:
    if not isinstance(url, str) or not url or any(ch.isspace() or ord(ch) < 32 for ch in url):
        return False
    parsed = urlparse(url)
    return parsed.scheme == "https" and bool(parsed.netloc)


def is_pinned_repo_url(url: str) -> bool:
    """Require a pinned /commit/<7-40-hex-sha> (immutable, preferred) or /releases/tag/<tag> path."""
    if not is_safe_https_url(url):
        return False
    parsed = urlparse(url)
    if parsed.query or parsed.fragment:
        return False
    return bool(PINNED_PATH_RE.search(parsed.path))


def _is_str_list(val: object) -> bool:
    return isinstance(val, list) and all(isinstance(x, str) for x in val)


def validate_audit_relative_path(ref: str, repo_root: Path) -> str | None:
    if not isinstance(ref, str) or not AUDIT_REL_RE.fullmatch(ref):
        return f"Audit ref must match ^audits/[A-Za-z0-9._/-]+$ with no colons or whitespace: {ref!r}"
    p = Path(ref)
    if p.is_absolute() or len(p.parts) < 3:
        return f"Audit ref must live inside a suite directory (audits/<suite>/<file>): {ref!r}"
    if any(part.startswith(".") or part == ".." for part in p.parts):
        return f"Forbidden hidden segment or path traversal in audit ref: {ref!r}"
    if p.suffix.lower() not in ALLOWED_AUDIT_EXTENSIONS:
        return (
            f"Disallowed audit file extension {p.suffix!r} in {ref!r} "
            f"(allowed: {sorted(ALLOWED_AUDIT_EXTENSIONS)})"
        )
    # Reject symlinks along every path component
    cur = repo_root
    for part in p.parts:
        cur = cur / part
        if cur.is_symlink():
            return f"Symlink forbidden in audit ref path: {ref!r}"
    audits_root = (repo_root / "audits").resolve()
    resolved = (repo_root / p).resolve()
    if not resolved.is_relative_to(audits_root):
        return f"Path escapes audits/ directory: {ref!r}"
    if not resolved.is_file():
        return f"Missing audit file: {ref!r}"
    return None


def validate_campaign(
    claims_data: dict,
    tasks_data: dict | None,
    graveyard_data: dict | None,
    repo_root: Path,
) -> tuple[list[str], dict[str, set[str]]]:
    errors: list[str] = []

    for req_key in ("campaign_id", "title", "repo_url", "source", "claims"):
        if req_key not in claims_data:
            errors.append(f"Missing top-level key in claims.json: {req_key}")
    if errors:
        return errors, {}

    repo_url = claims_data["repo_url"]
    if not is_safe_https_url(repo_url):
        errors.append(f"Invalid https repo_url: {repo_url!r}")

    src = claims_data["source"]
    for req_src in ("title", "author", "arxiv_id", "url", "pdf_url"):
        if not isinstance(src.get(req_src), str) or not src[req_src].strip():
            errors.append(f"Missing or empty source.{req_src}")
    for url_key in ("url", "pdf_url"):
        if url_key in src and not is_safe_https_url(src[url_key]):
            errors.append(f"Invalid https URL in source.{url_key}: {src[url_key]!r}")

    claims = claims_data.get("claims", [])
    siphons: dict[str, dict] = {}
    self_siphon_count = 0
    for s in claims_data.get("siphon_sources", []):
        sid = s.get("id")
        if not isinstance(sid, str) or not sid:
            errors.append("Siphon source missing string id")
            continue
        if sid in siphons:
            errors.append(f"Duplicate siphon id: {sid}")
        siphons[sid] = s
        for req_s in ("name", "date", "summary", "stack", "model_provenance", "repo_url"):
            if not isinstance(s.get(req_s), str) or not s[req_s].strip():
                errors.append(f"Siphon {sid} missing required field {req_s}")
        if not _is_str_list(s.get("claims_touched", [])):
            errors.append(f"Siphon {sid} claims_touched must be a list of strings")
        rurl = s.get("repo_url", "")
        is_self = bool(s.get("is_self", False))
        if not is_safe_https_url(rurl):
            errors.append(f"Siphon {sid} has non-https repo_url: {rurl!r}")
        elif is_self:
            self_siphon_count += 1
            if self_siphon_count > 1:
                errors.append(f"Multiple is_self=true siphon sources forbidden ({sid})")
            if isinstance(repo_url, str) and not rurl.startswith(repo_url):
                errors.append(f"Self siphon {sid} repo_url must match canonical repo_url {repo_url!r}")
        elif not is_pinned_repo_url(rurl):
            errors.append(
                f"External siphon {sid} repo_url must pin /commit/<sha> or /releases/tag/<tag> (no query/fragment): {rurl!r}"
            )

    by_id: dict[str, dict] = {}
    for claim in claims:
        for req in ("id", "title", "short_label", "location", "statement", "depends_on", "status", "evidence"):
            if req not in claim:
                errors.append(f"Claim {claim.get('id', '?')} missing required field {req}")
        cid = claim.get("id", "?")
        if cid in by_id:
            errors.append(f"Duplicate claim id: {cid}")
        by_id[cid] = claim

        for list_key in ("depends_on", "audit_refs", "siphon_refs", "open_obligations"):
            if list_key in claim and not _is_str_list(claim[list_key]):
                errors.append(f"Claim {cid} field {list_key} must be a list of strings")

        status = claim.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"Invalid status on {cid}: {status!r}")

        ev = claim.get("evidence", {})
        if not isinstance(ev, dict):
            errors.append(f"Claim {cid} evidence must be an object")
            ev = {}
        for ek in EVIDENCE_KEYS:
            if not isinstance(ev.get(ek), bool):
                errors.append(f"Claim {cid} evidence.{ek} must be a boolean")

        has_layer1 = any(ev.get(k) is True for k in ("lean_checked", "symbolic_checked", "numerical_tested"))
        audit_refs = claim.get("audit_refs", []) if _is_str_list(claim.get("audit_refs", [])) else []
        if status == "verified_within_scope" and (not has_layer1 or not audit_refs):
            errors.append(
                f"Claim {cid} marked verified_within_scope requires >=1 Layer 1 check and non-empty audit_refs"
            )
        if ev.get("lean_checked") is True and not any(r.endswith(".lean") for r in audit_refs):
            errors.append(f"Claim {cid} sets lean_checked=true without a .lean file in audit_refs")

        for ref in audit_refs:
            perr = validate_audit_relative_path(ref, repo_root)
            if perr:
                errors.append(f"Claim {cid} audit_ref error: {perr}")

        for sref in (claim.get("siphon_refs", []) if _is_str_list(claim.get("siphon_refs", [])) else []):
            if sref not in siphons:
                errors.append(f"Unknown siphon_ref {sref} on claim {cid}")

    # Enforce bidirectional symmetry between siphon_sources.claims_touched and claim.siphon_refs
    for sid, s in siphons.items():
        touched = set(s.get("claims_touched", [])) if _is_str_list(s.get("claims_touched", [])) else set()
        for cid in touched:
            if cid not in by_id:
                errors.append(f"Siphon source {sid} references unknown claim {cid}")
            elif sid not in by_id[cid].get("siphon_refs", []):
                errors.append(f"Asymmetry: {sid}.claims_touched includes {cid}, but {cid}.siphon_refs lacks {sid}")
    for cid, claim in by_id.items():
        for sid in (claim.get("siphon_refs", []) if _is_str_list(claim.get("siphon_refs", [])) else []):
            if sid in siphons and cid not in siphons[sid].get("claims_touched", []):
                errors.append(f"Asymmetry: {cid}.siphon_refs includes {sid}, but {sid}.claims_touched lacks {cid}")

    # Check dependency references and acyclicity (Kahn's algorithm)
    indegree: dict[str, int] = {cid: 0 for cid in by_id}
    children: dict[str, list[str]] = {cid: [] for cid in by_id}
    for cid, claim in by_id.items():
        for dep in (claim.get("depends_on", []) if _is_str_list(claim.get("depends_on", [])) else []):
            if dep not in by_id:
                errors.append(f"Claim {cid} depends on unknown id {dep}")
            else:
                children[dep].append(cid)
                indegree[cid] += 1

    q = deque([cid for cid, d in indegree.items() if d == 0])
    visited = 0
    while q:
        u = q.popleft()
        visited += 1
        for v in children[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                q.append(v)

    if visited != len(by_id):
        errors.append("Dependency graph contains a cycle!")

    # Validate tasks.json if present
    if tasks_data is not None:
        seen_t: set[str] = set()
        for t in tasks_data.get("tasks", []):
            tid = t.get("id", "?")
            if tid in seen_t:
                errors.append(f"Duplicate task id: {tid}")
            seen_t.add(tid)
            for req_t in ("id", "claim_id", "title", "target", "gate", "kind", "difficulty", "status"):
                if not isinstance(t.get(req_t), str) or not t[req_t].strip():
                    errors.append(f"Task {tid} missing required field {req_t}")
            if "known_dead_ends" in t and not _is_str_list(t["known_dead_ends"]):
                errors.append(f"Task {tid} known_dead_ends must be a list of strings")
            if t.get("claim_id") not in by_id:
                errors.append(f"Task {tid} targets unknown claim {t.get('claim_id')}")
            if t.get("kind") not in VALID_TASK_KINDS:
                errors.append(f"Task {tid} has invalid kind {t.get('kind')!r}")
            if t.get("difficulty") not in VALID_TASK_DIFFICULTIES:
                errors.append(f"Task {tid} has invalid difficulty {t.get('difficulty')!r}")
            if t.get("status") not in VALID_TASK_STATUSES:
                errors.append(f"Task {tid} has invalid status {t.get('status')!r}")

    # Validate graveyard.json if present
    if graveyard_data is not None:
        seen_g: set[str] = set()
        for g in graveyard_data.get("entries", []):
            gid = g.get("id", "?")
            if gid in seen_g:
                errors.append(f"Duplicate graveyard id: {gid}")
            seen_g.add(gid)
            for req_g in ("id", "claim_id", "title", "verdict", "summary", "evidence_ref"):
                if not isinstance(g.get(req_g), str) or not g[req_g].strip():
                    errors.append(f"Graveyard entry {gid} missing required field {req_g}")
            if g.get("claim_id") not in by_id:
                errors.append(f"Graveyard entry {gid} targets unknown claim {g.get('claim_id')}")
            eref = g.get("evidence_ref", "")
            if isinstance(eref, str) and eref:
                if eref.startswith("http://") or eref.startswith("https://") or ":" in eref:
                    if not is_safe_https_url(eref):
                        errors.append(f"Graveyard entry {gid} has non-https evidence_ref URL: {eref!r}")
                else:
                    perr = validate_audit_relative_path(eref, repo_root)
                    if perr:
                        errors.append(f"Graveyard entry {gid} evidence_ref error: {perr}")

    # Compute transitive upstream risk/gap ancestors for every claim
    upstream_issues: dict[str, set[str]] = {}
    for cid in by_id:
        issues: set[str] = set()
        stack = list(by_id[cid].get("depends_on", []))
        seen: set[str] = set()
        while stack:
            anc = stack.pop()
            if anc in seen or anc not in by_id:
                continue
            seen.add(anc)
            if by_id[anc]["status"] in PROPAGATING_STATUSES:
                issues.add(f"{anc}({by_id[anc]['status']})")
            stack.extend(by_id[anc].get("depends_on", []))
        upstream_issues[cid] = issues

    return errors, upstream_issues


def format_report(data: dict, upstream_issues: dict[str, set[str]]) -> str:
    lines = [
        f"# {data['title']}",
        "",
        f"Source: {data['source']['author']}, *{data['source']['title']}* (`arXiv:{data['source']['arxiv_id']}`)",
        "",
        "| ID | Status | Evidence (L / S / N / P) | Siphon | Upstream Flags | Claim |",
        "| :--- | :--- | :---: | :---: | :--- | :--- |",
    ]
    for c in data["claims"]:
        ev = c["evidence"]
        ev_str = " / ".join("Y" if ev[k] else "-" for k in EVIDENCE_KEYS)
        siph = ", ".join(c.get("siphon_refs", [])) or "-"
        up = ", ".join(sorted(upstream_issues[c["id"]])) or "none"
        lines.append(f"| `{c['id']}` | `{c['status']}` | `{ev_str}` | `{siph}` | {up} | {c['title']} |")
    return "\n".join(lines)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    campaign_dirs = sorted(p.parent for p in (repo_root / "campaigns").glob("*/claims.json"))
    if not campaign_dirs:
        print("No campaigns found under campaigns/*/claims.json", file=sys.stderr)
        return 1

    for cdir in campaign_dirs:
        claims_data = load_json(cdir / "claims.json")
        tasks_data = load_json(cdir / "tasks.json") if (cdir / "tasks.json").exists() else None
        graveyard_data = load_json(cdir / "graveyard.json") if (cdir / "graveyard.json").exists() else None

        errors, upstream = validate_campaign(claims_data, tasks_data, graveyard_data, repo_root)
        if errors:
            for err in errors:
                print(f"ERROR ({cdir.name}): {err}", file=sys.stderr)
            return 1

        print(format_report(claims_data, upstream))
        n_ext_siphon = sum(1 for s in claims_data.get("siphon_sources", []) if not s.get("is_self", False))
        n_tasks = len(tasks_data.get("tasks", [])) if tasks_data else 0
        n_graves = len(graveyard_data.get("entries", [])) if graveyard_data else 0
        print(
            f"\nValidated {cdir.name}: {len(claims_data['claims'])} claims, "
            f"{n_ext_siphon} external siphon repos, {n_tasks} desk tasks, {n_graves} graveyard entries "
            "(acyclic DAG, symmetric refs, strict audits/<suite>/<file> allowlist & pinned https URLs verified)."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
