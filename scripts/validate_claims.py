#!/usr/bin/env python3
"""Validate Campaign 001 claim dependency graph and compute impact propagation."""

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


def load_campaign(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def validate_graph(data: dict, repo_root: Path) -> tuple[list[str], dict[str, set[str]]]:
    errors: list[str] = []
    claims = data.get("claims", [])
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
        "| ID | Status | Evidence (Lean / Sym / Num / Scope) | Upstream Flags | Claim |",
        "| :--- | :--- | :---: | :--- | :--- |",
    ]
    for c in data["claims"]:
        ev = c["evidence"]
        ev_str = " / ".join(
            "Y" if ev[k] else "-"
            for k in ("lean_checked", "symbolic_checked", "numerical_tested", "physical_scope_reviewed")
        )
        up = ", ".join(sorted(upstream_issues[c["id"]])) or "none"
        lines.append(f"| `{c['id']}` | `{c['status']}` | `{ev_str}` | {up} | {c['title']} |")
    return "\n".join(lines)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    claims_path = repo_root / "campaigns" / "001-chandrasekaran-2611.34924" / "claims.json"
    data = load_campaign(claims_path)
    errors, upstream_issues = validate_graph(data, repo_root)
    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(format_report(data, upstream_issues))
    print(f"\nValidated {len(data['claims'])} claims (acyclic DAG, all audit_refs verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
