## Summary

- **Target Claim / Task / External Index ID:** (e.g., `C07` / `T03` / `S17`)
- **Task Reservation Issue URL (or maintainer waiver reference):** (required for Route A tasks)
- **Primary Paper Anchor (`arXiv:2611.34924v1`):** (exact section, page, equation, or footnote verified directly against the PDF)
- **Contribution Route:** [ ] Route A (`audits/<nn>-<slug>/` + `audit.json` ONLY) · [ ] Route B (`campaigns/001-.../siphon/S<nn>.json` ONLY) · [ ] Route C (Replay / Attribution / Docs)

## Layer 1 Machine-Checkable Witnesses

List every authored public Lean `theorem` or sync top-level `test_*.py` function registered in `audits/<nn>-<slug>/audit.json` (using separate `claim_id`, `kind`, `file`, `symbol`, and `scope` fields):
- `audits/...` — `<symbol>` (exact scope)

## Layer 2 Physical Scope Boundary

- **What this contribution DOES establish:**
- **What this contribution DOES NOT establish:**

## Attribution & AI-Assistance Disclosure

- **Authors / AI models used:**
- **Intellectual lineage / prior repos credited (if any):**

## Formalization Fidelity, Citation & Pre-Merge Checklist

- [ ] **Primary-source citation check:** Every cited section, page, equation, footnote, or external theorem/commit SHA was checked directly against the primary PDF or pinned source (zero memory-only citations)
- [ ] **Formalization fidelity:** Every Lean theorem / Python assertion matches the exact hypotheses and scope stated in `PROOF.md` and `audit.json` (no silently weakened hypotheses, tautologies, or overclaimed physical equivalence)
- [ ] **Clean file surface:** Route A PRs touch ONLY `audits/<nn>-<slug>/` (including `audit.json`); Route B PRs touch ONLY `campaigns/001-.../siphon/S<nn>.json`; zero committed `site/` files
- [ ] **Full verification passed:** `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh` passed locally with 0 errors, 0 skips, and 0 warnings (including `build_site.py --check`)
- [ ] **Repo hygiene:** No symlinks, `.lake/` caches, `__pycache__`, `.DS_Store`, absolute local workstation paths, future dates, or unpinned dependencies introduced
- [ ] **External pins (if Route B):** Every external URL pins an immutable `/commit/<40-char-sha>` (or `/releases/tag/<tag>` + 40-char `resolved_commit`) and declares `license` & `replay_status`
- [ ] **Human review gate:** I understand external fork PRs await maintainer §3.2 diff review before GitHub Actions CI runs, and passing Layer 1 CI never auto-merges without maintainer Layer 2 review
