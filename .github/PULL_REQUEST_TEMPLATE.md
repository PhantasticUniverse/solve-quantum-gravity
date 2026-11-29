## Summary

- **Target Claim / Task / Siphon ID:** (e.g., `C07` / `T03` / `S17`)
- **Task Reservation Issue URL (if claiming a task):** (required for Route A task reservations)
- **Primary Paper Anchor (`arXiv:2611.34924v1`):** (exact section, page, equation, or footnote)
- **Contribution Route:** [ ] Route A (In-repo audit) · [ ] Route B (The Siphon metadata) · [ ] Route C (Replay / Attribution / Docs)

## Layer 1 Machine-Checkable Witnesses

List every authored public Lean `theorem` or sync top-level `test_*.py` function registered in `claims.json` (using separate `file` and `symbol` fields):
- `audits/...` — `<symbol>` (exact scope)

## Layer 2 Physical Scope Boundary

- **What this contribution DOES establish:**
- **What this contribution DOES NOT establish:**

## Attribution & AI-Assistance Disclosure

- **Authors / AI models used:**
- **Intellectual lineage / prior repos credited (if any):**

## Pre-Merge Verification Checklist

- [ ] `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh` passed locally with 0 errors and 0 warnings
- [ ] Regenerated `site/` outputs are committed cleanly (`git status --porcelain site/` is empty after build)
- [ ] No symlinks, `.lake/` caches, `.DS_Store`, absolute local workstation paths, or unpinned dependencies introduced
- [ ] All external Siphon URLs pin an immutable `/commit/<sha>` (or `/releases/tag/<tag>` + 40-char `resolved_commit`) and declare `license` & `replay_status`
- [ ] I understand Layer 1 CI passing does not auto-merge; maintainer Layer 2 review is required
