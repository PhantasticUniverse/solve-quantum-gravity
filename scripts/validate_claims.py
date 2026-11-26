#!/usr/bin/env python3
"""Validate Campaign 001 claims, siphon sources, task desk, and graveyard ledgers."""

from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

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
}

VALID_TASK_KINDS = {"lean", "symbolic", "numerical", "analytical_or_numerical", "siphon"}
VALID_TASK_STATUSES = {"open", "claimed", "verified", "closed"}


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def validate_campaign(
    claims_data: dict,
    tasks_data: dict | None,
    graveyard_data: dict | None,
    repo_root: Path,
) -> tuple[list[str], dict[str, set[str]]]:
    errors: list[str] = []
    claims = claims_data.get("claims", [])
    siphons = {s["id"]: s for s in claims_data.get("siphon_sources", [])}
    by_id: dict[str, dict] = {}

    for claim in claims:
        cid = claim["id"]
        if cid in by_id:
            errors.append(f"Duplicate claim id: {cid}")
        by_id[cid] = claim
        status = claim.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"Invalid status on {cid}: {status!r}")
        for ref in claim.get("audit_refs", []):
            if not (repo_root / ref).exists():
                errors.append(f"Missing audit_ref on {cid}: {ref}")
        for sref in claim.get("siphon_refs", []):
            if sref not in siphons:
                errors.append(f"Unknown siphon_ref {sref} on claim {cid}")

    for sid, s in siphons.items():
        for cid in s.get("claims_touched", []):
            if cid not in by_id:
                errors.append(f"Siphon source {sid} references unknown claim {cid}")

    # Check dependency references and acyclicity (Kahn's algorithm)
    indegree: dict[str, int] = {cid: 0 for cid in by_id}
    children: dict[str, list[str]] = {cid: [] for cid in by_id}
    for cid, claim in by_id.items():
        for dep in claim.get("depends_on", []):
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
            tid = t["id"]
            if tid in seen_t:
                errors.append(f"Duplicate task id: {tid}")
            seen_t.add(tid)
            if t.get("claim_id") not in by_id:
                errors.append(f"Task {tid} targets unknown claim {t.get('claim_id')}")
            if t.get("kind") not in VALID_TASK_KINDS:
                errors.append(f"Task {tid} has invalid kind {t.get('kind')!r}")
            if t.get("status") not in VALID_TASK_STATUSES:
                errors.append(f"Task {tid} has invalid status {t.get('status')!r}")

    # Validate graveyard.json if present
    if graveyard_data is not None:
        seen_g: set[str] = set()
        for g in graveyard_data.get("entries", []):
            gid = g["id"]
            if gid in seen_g:
                errors.append(f"Duplicate graveyard id: {gid}")
            seen_g.add(gid)
            if g.get("claim_id") not in by_id:
                errors.append(f"Graveyard entry {gid} targets unknown claim {g.get('claim_id')}")
            eref = g.get("evidence_ref", "")
            if eref and not eref.startswith("http") and not (repo_root / eref).exists():
                errors.append(f"Graveyard entry {gid} missing local evidence_ref: {eref}")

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
        "| ID | Status | Evidence (Lean / Sym / Num / Scope) | Siphon | Upstream Flags | Claim |",
        "| :--- | :--- | :---: | :---: | :--- | :--- |",
    ]
    for c in data["claims"]:
        ev = c["evidence"]
        ev_str = " / ".join(
            "Y" if ev[k] else "-"
            for k in ("lean_checked", "symbolic_checked", "numerical_tested", "physical_scope_reviewed")
        )
        siph = ", ".join(c.get("siphon_refs", [])) or "-"
        up = ", ".join(sorted(upstream_issues[c["id"]])) or "none"
        lines.append(f"| `{c['id']}` | `{c['status']}` | `{ev_str}` | `{siph}` | {up} | {c['title']} |")
    return "\n".join(lines)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    cdir = repo_root / "campaigns" / "001-chandrasekaran-2611.34924"
    claims_data = load_json(cdir / "claims.json")
    tasks_data = load_json(cdir / "tasks.json") if (cdir / "tasks.json").exists() else None
    graveyard_data = load_json(cdir / "graveyard.json") if (cdir / "graveyard.json").exists() else None

    errors, upstream_issues = validate_campaign(claims_data, tasks_data, graveyard_data, repo_root)
    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(format_report(claims_data, upstream_issues))
    n_t = len(tasks_data["tasks"]) if tasks_data else 0
    n_g = len(graveyard_data["entries"]) if graveyard_data else 0
    n_s = len(claims_data.get("siphon_sources", []))
    print(
        f"\nValidated {len(claims_data['claims'])} claims, {n_s} siphon sources, "
        f"{n_t} desk tasks, {n_g} graveyard entries (acyclic DAG, all refs verified)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
