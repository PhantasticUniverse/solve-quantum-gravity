#!/usr/bin/env python3
"""Deterministic single-source loader for sharded Campaign manifests and per-audit audit.json files."""

from __future__ import annotations

import json
import re
from pathlib import Path

COMMIT_SHA_URL_RE = re.compile(r"/commit/([0-9a-f]{40})/?$")
CAMPAIGN_ID_PARSE_RE = re.compile(r"^(\d{3})-([a-z0-9._-]+)$")


def parse_campaign_id(campaign_id: str) -> tuple[str, str, str]:
    """Validate and parse `<short_code>-<slug>` campaign_id into `(short_code, slug, campaign_label)`."""
    if not isinstance(campaign_id, str):
        raise ValueError(f"campaign_id must be a string, got {type(campaign_id).__name__}")
    m = CAMPAIGN_ID_PARSE_RE.fullmatch(campaign_id)
    if not m:
        raise ValueError(
            f"Invalid campaign_id {campaign_id!r} (must match ^(\\d{{3}})-([a-z0-9._-]+)$, e.g. '001-chandrasekaran-2611.34924')"
        )
    short_code, slug = m.group(1), m.group(2)
    return short_code, slug, f"Campaign {short_code}"

BIDI_CONTROL_CHARS = frozenset(
    "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
)

VALID_HORIZONS = {
    "sharp",
    "conditional",
    "incremental",
    "programme",
    "conceptual",
}

VALID_VERIFICATION_CONTRACTS = {
    "lean_proof",
    "certified_computation",
    "reproducible_computation",
    "specialist_review",
}

VALID_ASSUMPTION_STATUSES = {
    "unestablished",
    "proposed_sufficient",
    "narrowed_in_v2",
    "refuted_in_general",
    "discharged_finite_model",
    "discharged_continuum",
}

VALID_JUNCTION_TYPES = {
    "reconciled_independently",
    "shared_bottleneck",
    "composable_gap",
    "incompatible_assumptions",
}

VALID_JUNCTION_STATUSES = {
    "verified_reconciliation",
    "open_synthesis_target",
    "narrowed_by_upstream_v2",
}

VALID_JUNCTION_SOURCE_KINDS = {
    "audit",
    "siphon",
    "commentary",
}

VALID_JUNCTION_SOURCE_RELATIONSHIPS = {
    "derived_from",
    "replicates",
    "alternative_proof",
    "contradicts",
    "composes_with",
}

VALID_REVISION_DISPOSITIONS = {
    "re_anchored",
    "substantially_revised",
    "superseded_v1_audit_archived",
    "removed_in_revision",
}

VALID_TRANSITION_TYPES = {
    "gap_isolated",
    "gap_narrowed",
    "reconciled",
    "counterexample_found",
    "upstream_revision",
    "independent_convergence",
    "specialist_review",
}

VALID_QUESTION_STANCES = {
    "paper_reading",
    "audit_concern",
}

ALLOWED_AUDIT_MANIFEST_KEYS = {
    "audit_id",
    "campaign_id",
    "title",
    "claim_ids",
    "task_id",
    "date",
    "provenance",
    "summary",
    "files",
    "layer1_witnesses",
    "contract_tier",
    "acknowledges",
    "paper_version",
    "revision_disposition",
}

ALLOWED_WITNESS_KEYS = {
    "claim_id",
    "kind",
    "file",
    "symbol",
    "scope",
}

ALLOWED_REVIEW_KEYS = {
    "id",
    "claim_id",
    "reviewer",
    "affiliation",
    "date",
    "verdict",
    "scope",
    "url",
    "rationale",
    "paper_version",
    "revision_disposition",
}

ALLOWED_CLAIM_SHARD_KEYS = {
    "id",
    "title",
    "short_label",
    "location",
    "statement",
    "depends_on",
    "status",
    "substatus",
    "horizon",
    "epistemic_note",
    "conditional_assumptions",
    "open_obligations",
    "maintainer_note",
    "paper_version",
    "revision_disposition",
    "resolution_routes",
}

ALLOWED_ASSUMPTION_KEYS = {
    "id",
    "title",
    "statement",
    "status",
    "paper_anchors",
    "required_by_claims",
    "disputed_in_claims",
    "tested_by",
    "obstruction_refs",
    "task_refs",
}

ALLOWED_JUNCTION_KEYS = {
    "id",
    "title",
    "junction_type",
    "status",
    "claims_linked",
    "assumptions_linked",
    "sources",
    "synthesis_statement",
    "what_becomes_possible",
    "target_task_id",
    "secondary_task_ids",
}

ALLOWED_JUNCTION_SOURCE_KEYS = {
    "kind",
    "id",
    "role",
    "relationship",
    "result_anchor",
}

ALLOWED_REVISION_KEYS = {
    "id",
    "from_arxiv_id",
    "to_arxiv_id",
    "from_date_utc",
    "to_date_utc",
    "page_delta",
    "author_summary",
    "claims",
}

ALLOWED_REVISION_CLAIM_KEYS = {
    "claim_id",
    "disposition",
    "from_anchor",
    "to_anchor",
    "what_changed",
    "carried_forward_audits",
    "prior_only_audits",
    "new_audits",
}

ALLOWED_CHANGELOG_KEYS = {
    "campaign_id",
    "entries",
}

ALLOWED_CHANGELOG_ENTRY_KEYS = {
    "id",
    "date_utc",
    "transition_type",
    "headline",
    "detail",
    "claims",
    "assumptions",
    "refs",
}

ALLOWED_QUESTION_KEYS = {
    "id",
    "title",
    "estimated_minutes",
    "claim_ids",
    "assumption_ids",
    "question",
    "anchors",
    "minimal_witness_or_countermodel",
    "competing_interpretations",
    "consequence_if_yes",
    "consequence_if_no",
    "audit_refs",
    "siphon_or_commentary_refs",
}

ALLOWED_SIPHON_KEYS = {
    "id",
    "is_self",
    "name",
    "repo_url",
    "resolved_commit",
    "license",
    "date",
    "replay_status",
    "stack",
    "model_provenance",
    "claims_touched",
    "summary",
    "paper_version",
    "revision_disposition",
    "upstream_unavailable_utc",
}

ALLOWED_TASK_KEYS = {
    "id",
    "claim_id",
    "title",
    "kind",
    "difficulty",
    "status",
    "horizon",
    "verification_contract",
    "route",
    "reviewer",
    "acceptance_gate",
    "resolution_gate",
    "gate",
    "target",
    "known_dead_ends",
    "claimed_by",
    "issue_url",
}

ALLOWED_OBSTRUCTION_KEYS = {
    "id",
    "claim_id",
    "category",
    "title",
    "verdict",
    "summary",
    "evidence_ref",
    "date",
    "reconsideration_criterion",
    "paper_version",
    "revision_disposition",
}

ALLOWED_COMMENTARY_KEYS = {
    "id",
    "author",
    "affiliation",
    "title",
    "venue",
    "date",
    "url",
    "summary",
    "claims_touched",
    "paper_version",
    "revision_disposition",
}

ALLOWED_CAMPAIGN_META_KEYS = {
    "campaign_id",
    "title",
    "repo_url",
    "version",
    "updated_utc",
    "siphon_cutoff_utc",
    "schema_version",
    "source",
    "latest_detected_arxiv_id",
    "revision_status",
    "revisions",
    "lead_pdf_anchor",
}


def _reject_json_constant(token: str) -> None:
    raise ValueError(f"Non-standard JSON constant forbidden: {token!r}")


def _no_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON object key forbidden: {k!r}")
        out[k] = v
    return out


def require_regular_repo_entry(path: Path, repo_root: Path, *, expect_dir: bool = False) -> Path:
    """Reject any symlink component inside `repo_root` and require a regular in-repo file or directory."""
    repo_real = repo_root.resolve()
    full_path = path if path.is_absolute() else (repo_real / path)
    rel = full_path.relative_to(repo_real)
    cur = repo_real
    for seg in rel.parts:
        cur = cur / seg
        if cur.is_symlink():
            raise ValueError(f"Forbidden symlink in repository path: {cur.relative_to(repo_real).as_posix()}")
    resolved = full_path.resolve()
    if not resolved.is_relative_to(repo_real):
        raise ValueError(f"Path escapes repository root: {path}")
    if expect_dir:
        if not resolved.is_dir():
            raise ValueError(f"Expected regular directory at {rel.as_posix()}")
    else:
        if not resolved.is_file():
            raise ValueError(f"Expected regular file at {rel.as_posix()}")
    return resolved


def load_strict_json(path: Path, repo_root: Path | None = None) -> dict:
    if repo_root is not None:
        path = require_regular_repo_entry(path, repo_root, expect_dir=False)
    raw = path.read_text(encoding="utf-8")
    if any(ch in BIDI_CONTROL_CHARS for ch in raw):
        raise ValueError(f"Forbidden Unicode bidi control character in {path.name}")
    data = json.loads(
        raw,
        parse_constant=_reject_json_constant,
        object_pairs_hook=_no_duplicate_json_keys,
    )
    if not isinstance(data, dict):
        raise ValueError(f"Expected top-level JSON object in {path.name}, got {type(data).__name__}")
    return data


def _load_json_dir(dir_path: Path, repo_root: Path, *, required: bool = True) -> list[tuple[Path, dict]]:
    if not dir_path.exists():
        if required:
            raise ValueError(f"Missing required directory: {dir_path.relative_to(repo_root.resolve()).as_posix()}")
        return []
    dir_real = require_regular_repo_entry(dir_path, repo_root, expect_dir=True)
    items: list[tuple[Path, dict]] = []
    for entry in sorted(dir_real.iterdir()):
        if entry.name.startswith("."):
            if entry.is_symlink():
                raise ValueError(f"Forbidden symlink: {entry.relative_to(repo_root.resolve()).as_posix()}")
            continue
        if entry.is_symlink():
            raise ValueError(f"Forbidden symlink: {entry.relative_to(repo_root.resolve()).as_posix()}")
        if not entry.is_file() or entry.suffix != ".json":
            if entry.name == "README.md":
                continue
            raise ValueError(f"Unexpected non-JSON file in {dir_real.relative_to(repo_root.resolve()).as_posix()}: {entry.name}")
        items.append((entry, load_strict_json(entry, repo_root)))
    return items


def discover_campaign_dirs(repo_root: Path) -> list[Path]:
    """Return sorted regular campaign directories under campaigns/ containing campaign.json."""
    repo_real = repo_root.resolve()
    campaigns_dir = require_regular_repo_entry(repo_real / "campaigns", repo_real, expect_dir=True)
    out: list[Path] = []
    for entry in sorted(campaigns_dir.iterdir()):
        if entry.is_symlink():
            raise ValueError(f"Forbidden symlink in campaigns/: {entry.name}")
        if entry.is_dir():
            meta = entry / "campaign.json"
            if meta.is_symlink() or meta.exists():
                require_regular_repo_entry(meta, repo_real, expect_dir=False)
                out.append(entry)
    return out


def discover_audit_manifests(repo_root: Path, campaign_id: str | None = None) -> list[tuple[Path, dict]]:
    """Load all audits/<suite>/audit.json manifests (optionally filtered by campaign_id)."""
    repo_real = repo_root.resolve()
    audits_dir = require_regular_repo_entry(repo_real / "audits", repo_real, expect_dir=True)
    found: list[tuple[Path, dict]] = []
    for suite_dir in sorted(audits_dir.iterdir()):
        if suite_dir.is_symlink():
            raise ValueError(f"Forbidden symlink in audits/: {suite_dir.name}")
        if not suite_dir.is_dir():
            continue
        manifest_path = suite_dir / "audit.json"
        if manifest_path.is_symlink():
            raise ValueError(f"Forbidden symlink: audits/{suite_dir.name}/audit.json")
        if not manifest_path.exists():
            continue
        data = load_strict_json(manifest_path, repo_real)
        if campaign_id is None or data.get("campaign_id") == campaign_id:
            found.append((manifest_path, data))
    return found


def _require_nonempty_str(obj: dict, key: str, ctx: str) -> str:
    val = obj.get(key)
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"{ctx} missing required non-empty string field {key!r}")
    return val


def _require_str_list(obj: dict, key: str, ctx: str, *, allow_empty: bool = True) -> list[str]:
    if key not in obj:
        raise ValueError(f"{ctx} missing required list field {key!r}")
    val = obj[key]
    if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
        raise ValueError(f"{ctx} field {key!r} must be a list of strings")
    if not allow_empty and len(val) == 0:
        raise ValueError(f"{ctx} field {key!r} must be a non-empty list")
    return list(val)


def valid_anchor_keys(anchors: object) -> bool:
    """Check key format here. The campaign validator also enforces the current version."""
    return (isinstance(anchors, dict)
            and {"v1", "v2"} <= set(anchors)
            and all(isinstance(k, str) and re.fullmatch(r"v[1-9][0-9]*", k) for k in anchors))


def compile_campaign(cdir: Path, repo_root: Path) -> dict:
    """
    Deterministically compile sharded campaign files + audits/*/audit.json into unified
    `claims_data`, `tasks_data`, `graveyard_data`, `audit_manifests`, and `specialist_reviews`.

    Single source of truth:
      - `audits/<suite>/audit.json` owns audit files, Layer 1 witnesses, and task `merged_audits`.
      - `siphon/S*.json` owns external repo -> claim links (`S01` claims_touched is derived canonically).
      - `reviews/R*.json` owns signed independent specialist Layer 2 reviews (sorted chronologically by date).
    """
    repo_real = repo_root.resolve()
    cdir_real = require_regular_repo_entry(cdir, repo_real, expect_dir=True)
    meta_rel = (cdir_real / "campaign.json").relative_to(repo_real).as_posix()
    meta = load_strict_json(cdir_real / "campaign.json", repo_real)
    extra_meta = set(meta.keys()) - ALLOWED_CAMPAIGN_META_KEYS
    if extra_meta:
        raise ValueError(f"Disallowed key(s) in {meta_rel}: {sorted(extra_meta)}")
    for req_meta in ("campaign_id", "title", "repo_url", "version", "updated_utc", "siphon_cutoff_utc"):
        _require_nonempty_str(meta, req_meta, meta_rel)
    if not isinstance(meta.get("schema_version"), int) or isinstance(meta.get("schema_version"), bool):
        raise ValueError(f"{meta_rel} missing required integer field 'schema_version'")
    if not isinstance(meta.get("source"), dict):
        raise ValueError(f"{meta_rel} missing required object field 'source'")
    camp_id = meta["campaign_id"]
    short_code, slug, campaign_label = parse_campaign_id(camp_id)

    claim_shards = _load_json_dir(cdir_real / "claims", repo_real, required=True)
    siphon_shards = _load_json_dir(cdir_real / "siphon", repo_real, required=True)
    commentary_shards = _load_json_dir(cdir_real / "commentary", repo_real, required=False)
    task_shards = _load_json_dir(cdir_real / "tasks", repo_real, required=True)
    obstruction_shards = _load_json_dir(cdir_real / "obstructions", repo_real, required=True)
    review_shards = _load_json_dir(cdir_real / "reviews", repo_real, required=False)
    assumption_shards = _load_json_dir(cdir_real / "assumptions", repo_real, required=False)
    junction_shards = _load_json_dir(cdir_real / "junctions", repo_real, required=False)
    revision_shards = _load_json_dir(cdir_real / "revisions", repo_real, required=False)
    question_shards = _load_json_dir(cdir_real / "questions", repo_real, required=False)
    changelog_path = cdir_real / "changelog.json"
    changelog_raw: dict | None = None
    if changelog_path.is_symlink() or changelog_path.exists():
        changelog_raw = load_strict_json(changelog_path, repo_real)
    audit_shards = discover_audit_manifests(repo_real, campaign_id=camp_id)

    # Validate shard filename <-> id parity, required fields (fail-fast), and closed key allowlists
    claims_raw: list[dict] = []
    for p, rec in claim_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_CLAIM_SHARD_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Claim shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_c in ("id", "title", "short_label", "location", "statement", "status", "horizon"):
            _require_nonempty_str(rec, req_c, rel_p)
        _require_str_list(rec, "depends_on", rel_p, allow_empty=True)
        c_horizon = rec["horizon"]
        if c_horizon not in VALID_HORIZONS:
            raise ValueError(
                f"Claim shard {rel_p} invalid horizon {c_horizon!r} (allowed: {sorted(VALID_HORIZONS)})"
            )
        mn = rec.get("maintainer_note")
        if not isinstance(mn, dict):
            raise ValueError(f"Claim shard {rel_p} missing required object field 'maintainer_note'")
        for req_mn in ("status", "reviewer", "date", "rationale"):
            if req_mn not in mn:
                raise ValueError(f"Claim shard {rel_p} maintainer_note missing required key {req_mn!r}")
        _require_nonempty_str(mn, "status", f"{rel_p}.maintainer_note")
        _require_nonempty_str(mn, "rationale", f"{rel_p}.maintainer_note")
        claims_raw.append(rec)

    siphons_raw: list[dict] = []
    for p, rec in siphon_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_SIPHON_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Siphon shard filename {p.name} does not match id {rec.get('id')!r}")
        if not isinstance(rec.get("is_self"), bool):
            raise ValueError(f"Siphon shard {rel_p} missing required boolean field 'is_self'")
        for req_s in ("id", "name", "repo_url", "license", "date", "replay_status", "stack", "model_provenance", "summary"):
            _require_nonempty_str(rec, req_s, rel_p)
        siphons_raw.append(rec)

    commentary_raw: list[dict] = []
    for p, rec in commentary_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_COMMENTARY_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Commentary shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_pc in ("id", "author", "affiliation", "title", "venue", "date", "url", "summary"):
            _require_nonempty_str(rec, req_pc, rel_p)
        commentary_raw.append(rec)

    tasks_raw: list[dict] = []
    for p, rec in task_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        if "merged_audits" in rec:
            raise ValueError(
                f"Task shard {rel_p} must omit 'merged_audits' (derived canonically from audits/*/audit.json task_id)"
            )
        extra = set(rec.keys()) - ALLOWED_TASK_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Task shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_t in (
            "id",
            "claim_id",
            "title",
            "kind",
            "difficulty",
            "status",
            "horizon",
            "verification_contract",
            "acceptance_gate",
            "resolution_gate",
            "target",
        ):
            _require_nonempty_str(rec, req_t, rel_p)
        t_horizon = rec["horizon"]
        if t_horizon not in VALID_HORIZONS:
            raise ValueError(
                f"Task shard {rel_p} invalid horizon {t_horizon!r} (allowed: {sorted(VALID_HORIZONS)})"
            )
        t_contract = rec["verification_contract"]
        if t_contract not in VALID_VERIFICATION_CONTRACTS:
            raise ValueError(
                f"Task shard {rel_p} invalid verification_contract {t_contract!r} "
                f"(allowed: {sorted(VALID_VERIFICATION_CONTRACTS)})"
            )
        tasks_raw.append(rec)

    obstructions_raw: list[dict] = []
    for p, rec in obstruction_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_OBSTRUCTION_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Obstruction shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_g in ("id", "claim_id", "title", "verdict", "summary", "evidence_ref", "date", "reconsideration_criterion"):
            _require_nonempty_str(rec, req_g, rel_p)
        obstructions_raw.append(rec)

    reviews_raw: list[dict] = []
    for p, rec in review_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_REVIEW_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Review shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_r in ("id", "claim_id", "reviewer", "affiliation", "date", "verdict", "scope", "url", "rationale"):
            _require_nonempty_str(rec, req_r, rel_p)
        reviews_raw.append(rec)

    assumptions_raw: list[dict] = []
    for p, rec in assumption_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_ASSUMPTION_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Assumption shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_a in ("id", "title", "statement", "status"):
            _require_nonempty_str(rec, req_a, rel_p)
        if rec["status"] not in VALID_ASSUMPTION_STATUSES:
            raise ValueError(
                f"Assumption shard {rel_p} invalid status {rec['status']!r} "
                f"(allowed: {sorted(VALID_ASSUMPTION_STATUSES)})"
            )
        pa = rec.get("paper_anchors")
        if not valid_anchor_keys(pa):
            raise ValueError(f"Assumption shard {rel_p} paper_anchors must include v1 and v2 and use only numbered version keys")
        for ak in pa:
            _require_nonempty_str(pa, ak, f"{rel_p}.paper_anchors")
        if rec["status"] == "refuted_in_general":
            req_list = _require_str_list(rec, "required_by_claims", rel_p, allow_empty=True)
            if req_list:
                raise ValueError(
                    f"Assumption shard {rel_p} with status='refuted_in_general' must have empty required_by_claims"
                )
            _require_str_list(rec, "disputed_in_claims", rel_p, allow_empty=False)
        else:
            _require_str_list(rec, "required_by_claims", rel_p, allow_empty=False)
            if "disputed_in_claims" in rec:
                _require_str_list(rec, "disputed_in_claims", rel_p, allow_empty=True)
        tb = rec.get("tested_by")
        if not isinstance(tb, dict) or set(tb.keys()) != {"audits", "siphons", "commentaries"}:
            raise ValueError(
                f"Assumption shard {rel_p} tested_by must be an object with exact keys ['audits', 'siphons', 'commentaries']"
            )
        for tk in ("audits", "siphons", "commentaries"):
            _require_str_list(tb, tk, f"{rel_p}.tested_by", allow_empty=True)
        _require_str_list(rec, "obstruction_refs", rel_p, allow_empty=True)
        _require_str_list(rec, "task_refs", rel_p, allow_empty=True)
        assumptions_raw.append(rec)

    junctions_raw: list[dict] = []
    for p, rec in junction_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_JUNCTION_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Junction shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_j in ("id", "title", "junction_type", "status", "synthesis_statement", "what_becomes_possible"):
            _require_nonempty_str(rec, req_j, rel_p)
        if rec["junction_type"] not in VALID_JUNCTION_TYPES:
            raise ValueError(
                f"Junction shard {rel_p} invalid junction_type {rec['junction_type']!r} "
                f"(allowed: {sorted(VALID_JUNCTION_TYPES)})"
            )
        if rec["status"] not in VALID_JUNCTION_STATUSES:
            raise ValueError(
                f"Junction shard {rel_p} invalid status {rec['status']!r} "
                f"(allowed: {sorted(VALID_JUNCTION_STATUSES)})"
            )
        _require_str_list(rec, "claims_linked", rel_p, allow_empty=False)
        _require_str_list(rec, "assumptions_linked", rel_p, allow_empty=False)
        if "target_task_id" not in rec:
            raise ValueError(f"Junction shard {rel_p} missing required field 'target_task_id'")
        ttid = rec.get("target_task_id")
        if ttid is not None and (not isinstance(ttid, str) or not ttid.strip()):
            raise ValueError(f"Junction shard {rel_p} target_task_id must be null or a non-empty string")
        if "secondary_task_ids" in rec:
            _require_str_list(rec, "secondary_task_ids", rel_p, allow_empty=True)
        srcs = rec.get("sources")
        if not isinstance(srcs, list) or len(srcs) < 2:
            raise ValueError(f"Junction shard {rel_p} sources must be a list of at least 2 source objects")
        for s_idx, src_obj in enumerate(srcs):
            s_ctx = f"{rel_p}.sources[{s_idx}]"
            if not isinstance(src_obj, dict):
                raise ValueError(f"{s_ctx} must be an object")
            extra_s = set(src_obj.keys()) - ALLOWED_JUNCTION_SOURCE_KEYS
            if extra_s:
                raise ValueError(f"Disallowed key(s) in {s_ctx}: {sorted(extra_s)}")
            for rk in ("kind", "id", "role", "relationship", "result_anchor"):
                _require_nonempty_str(src_obj, rk, s_ctx)
            if src_obj["kind"] not in VALID_JUNCTION_SOURCE_KINDS:
                raise ValueError(
                    f"{s_ctx} invalid kind {src_obj['kind']!r} (allowed: {sorted(VALID_JUNCTION_SOURCE_KINDS)})"
                )
            if src_obj["relationship"] not in VALID_JUNCTION_SOURCE_RELATIONSHIPS:
                raise ValueError(
                    f"{s_ctx} invalid relationship {src_obj['relationship']!r} "
                    f"(allowed: {sorted(VALID_JUNCTION_SOURCE_RELATIONSHIPS)})"
                )
        junctions_raw.append(rec)

    revisions_raw: list[dict] = []
    for p, rec in revision_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_REVISION_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Revision shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_rv in ("id", "from_arxiv_id", "to_arxiv_id", "from_date_utc", "to_date_utc", "page_delta", "author_summary"):
            _require_nonempty_str(rec, req_rv, rel_p)
        if not re.fullmatch(r"v[1-9][0-9]*-to-v[1-9][0-9]*", rec["id"]):
            raise ValueError(f"Invalid revision transition in {rel_p}")
        rv_claims = rec.get("claims")
        if not isinstance(rv_claims, list) or not rv_claims:
            raise ValueError(f"Revision shard {rel_p} claims must be a non-empty list")
        for r_idx, r_item in enumerate(rv_claims):
            r_ctx = f"{rel_p}.claims[{r_idx}]"
            if not isinstance(r_item, dict):
                raise ValueError(f"{r_ctx} must be an object")
            extra_rc = set(r_item.keys()) - ALLOWED_REVISION_CLAIM_KEYS
            if extra_rc:
                raise ValueError(f"Disallowed key(s) in {r_ctx}: {sorted(extra_rc)}")
            for rck in ("claim_id", "disposition", "from_anchor", "to_anchor", "what_changed"):
                _require_nonempty_str(r_item, rck, r_ctx)
            if r_item["disposition"] not in VALID_REVISION_DISPOSITIONS:
                raise ValueError(
                    f"{r_ctx} invalid disposition {r_item['disposition']!r} "
                    f"(allowed: {sorted(VALID_REVISION_DISPOSITIONS)})"
                )
            for ak in ("carried_forward_audits", "prior_only_audits", "new_audits"):
                _require_str_list(r_item, ak, r_ctx, allow_empty=True)
        revisions_raw.append(rec)
    # Lexical filename order would put v10 before v2.
    revisions_raw.sort(key=lambda row: int(row["id"].split("-")[0][1:]))

    changelog_entries_raw: list[dict] = []
    if changelog_raw is not None:
        cl_rel = changelog_path.relative_to(repo_real).as_posix()
        extra_cl = set(changelog_raw.keys()) - ALLOWED_CHANGELOG_KEYS
        if extra_cl:
            raise ValueError(f"Disallowed key(s) in {cl_rel}: {sorted(extra_cl)}")
        _require_nonempty_str(changelog_raw, "campaign_id", cl_rel)
        if changelog_raw["campaign_id"] != camp_id:
            raise ValueError(f"{cl_rel} campaign_id {changelog_raw['campaign_id']!r} != {camp_id!r}")
        raw_ents = changelog_raw.get("entries")
        if not isinstance(raw_ents, list) or not raw_ents:
            raise ValueError(f"{cl_rel} entries must be a non-empty list")
        for e_idx, ent in enumerate(raw_ents):
            e_ctx = f"{cl_rel}.entries[{e_idx}]"
            if not isinstance(ent, dict):
                raise ValueError(f"{e_ctx} must be an object")
            extra_e = set(ent.keys()) - ALLOWED_CHANGELOG_ENTRY_KEYS
            if extra_e:
                raise ValueError(f"Disallowed key(s) in {e_ctx}: {sorted(extra_e)}")
            for rek in ("id", "date_utc", "transition_type", "headline", "detail"):
                _require_nonempty_str(ent, rek, e_ctx)
            if ent["transition_type"] not in VALID_TRANSITION_TYPES:
                raise ValueError(
                    f"{e_ctx} invalid transition_type {ent['transition_type']!r} "
                    f"(allowed: {sorted(VALID_TRANSITION_TYPES)})"
                )
            _require_str_list(ent, "claims", e_ctx, allow_empty=True)
            _require_str_list(ent, "assumptions", e_ctx, allow_empty=True)
            _require_str_list(ent, "refs", e_ctx, allow_empty=False)
            changelog_entries_raw.append(ent)

    questions_raw: list[dict] = []
    for p, rec in question_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(rec.keys()) - ALLOWED_QUESTION_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        if rec.get("id") != p.stem:
            raise ValueError(f"Question shard filename {p.name} does not match id {rec.get('id')!r}")
        for req_q in (
            "id",
            "title",
            "question",
            "anchors",
            "minimal_witness_or_countermodel",
            "consequence_if_yes",
            "consequence_if_no",
        ):
            _require_nonempty_str(rec, req_q, rel_p)
        em = rec.get("estimated_minutes")
        if not isinstance(em, int) or isinstance(em, bool) or not (1 <= em <= 60):
            raise ValueError(f"Question shard {rel_p} estimated_minutes must be an integer in [1, 60], got {em!r}")
        _require_str_list(rec, "claim_ids", rel_p, allow_empty=False)
        _require_str_list(rec, "assumption_ids", rel_p, allow_empty=False)
        _require_str_list(rec, "audit_refs", rel_p, allow_empty=False)
        _require_str_list(rec, "siphon_or_commentary_refs", rel_p, allow_empty=True)
        ci = rec.get("competing_interpretations")
        if not isinstance(ci, list) or len(ci) != 2:
            raise ValueError(f"Question shard {rel_p} competing_interpretations must contain exactly 2 entries")
        for c_idx, c_obj in enumerate(ci):
            c_ctx = f"{rel_p}.competing_interpretations[{c_idx}]"
            if not isinstance(c_obj, dict) or set(c_obj.keys()) != {"stance", "summary"}:
                raise ValueError(f"{c_ctx} must be an object with exact keys ['stance', 'summary']")
            _require_nonempty_str(c_obj, "stance", c_ctx)
            _require_nonempty_str(c_obj, "summary", c_ctx)
            if c_obj["stance"] not in VALID_QUESTION_STANCES:
                raise ValueError(f"{c_ctx} invalid stance {c_obj['stance']!r}")
        questions_raw.append(rec)

    # Index audits by claim_id and task_id; reject duplicate witnesses across & within manifests
    audits_meta: list[dict] = []
    audit_refs_by_claim: dict[str, list[str]] = {}
    witnesses_by_claim: dict[str, list[dict]] = {}
    merged_audits_by_task: dict[str, list[str]] = {}
    seen_witness_tuples: dict[tuple[str, str, str, str], str] = {}

    for p, aman in audit_shards:
        rel_p = p.relative_to(repo_real).as_posix()
        extra = set(aman.keys()) - ALLOWED_AUDIT_MANIFEST_KEYS
        if extra:
            raise ValueError(f"Disallowed key(s) in {rel_p}: {sorted(extra)}")
        suite_name = p.parent.name
        if aman.get("audit_id") != suite_name:
            raise ValueError(f"Audit manifest {rel_p} audit_id {aman.get('audit_id')!r} != folder {suite_name!r}")
        for req_a in ("audit_id", "campaign_id", "title", "date", "provenance", "summary"):
            _require_nonempty_str(aman, req_a, rel_p)
        rel_files = _require_str_list(aman, "files", rel_p, allow_empty=False)
        expected_prefix = f"audits/{suite_name}/"
        for rf in rel_files:
            if not rf.startswith(expected_prefix):
                raise ValueError(f"Audit manifest {suite_name} file {rf!r} must live under {expected_prefix!r}")
        if "layer1_witnesses" not in aman or not isinstance(aman["layer1_witnesses"], list):
            raise ValueError(f"Audit manifest {suite_name} missing required list field 'layer1_witnesses'")
        raw_wits = aman["layer1_witnesses"]
        cids = _require_str_list(aman, "claim_ids", rel_p, allow_empty=False)
        for cid in cids:
            bucket = audit_refs_by_claim.setdefault(cid, [])
            for rf in rel_files:
                if rf not in bucket:
                    bucket.append(rf)
        for idx_w, w in enumerate(raw_wits):
            w_ctx = f"{rel_p} layer1_witnesses[{idx_w}]"
            if not isinstance(w, dict):
                raise ValueError(f"{w_ctx} must be an object")
            extra_w = set(w.keys()) - ALLOWED_WITNESS_KEYS
            if extra_w:
                raise ValueError(f"Disallowed key(s) in {w_ctx}: {sorted(extra_w)}")
            wcid = _require_nonempty_str(w, "claim_id", w_ctx)
            if wcid not in cids:
                raise ValueError(f"Audit manifest {suite_name} witness claim_id {wcid!r} not in audit claim_ids {cids!r}")
            wkind = _require_nonempty_str(w, "kind", w_ctx)
            wfile = _require_nonempty_str(w, "file", w_ctx)
            wsym = _require_nonempty_str(w, "symbol", w_ctx)
            wscope = _require_nonempty_str(w, "scope", w_ctx)
            if not wfile.startswith(expected_prefix):
                raise ValueError(f"Audit manifest {suite_name} witness file {wfile!r} must live under {expected_prefix!r}")
            if wfile not in rel_files:
                raise ValueError(f"Audit manifest {suite_name} witness file {wfile!r} must be listed in audit.json `files`")
            wtuple = (wcid, wkind, wfile, wsym)
            if wtuple in seen_witness_tuples:
                prev_suite = seen_witness_tuples[wtuple]
                raise ValueError(
                    f"Duplicate Layer 1 witness ({wcid}, {wkind}, {wfile}, {wsym}) "
                    f"in audit {suite_name!r} (already registered in {prev_suite!r})"
                )
            seen_witness_tuples[wtuple] = suite_name
            witnesses_by_claim.setdefault(wcid, []).append(
                {
                    "kind": wkind,
                    "file": wfile,
                    "symbol": wsym,
                    "scope": wscope,
                    "audit_id": suite_name,
                }
            )
        tid = aman.get("task_id")
        if tid is not None and (not isinstance(tid, str) or not tid.strip()):
            raise ValueError(f"Audit manifest {suite_name} task_id must be null or a non-empty string, got {tid!r}")
        if isinstance(tid, str) and tid:
            merged_audits_by_task.setdefault(tid, []).append(suite_name)
        if "contract_tier" in aman and aman["contract_tier"] is not None:
            ct = aman["contract_tier"]
            if not isinstance(ct, str) or ct not in VALID_VERIFICATION_CONTRACTS:
                raise ValueError(
                    f"Audit manifest {suite_name} invalid contract_tier {ct!r} "
                    f"(allowed: {sorted(VALID_VERIFICATION_CONTRACTS)})"
                )
        if "acknowledges" in aman:
            acks = aman["acknowledges"]
            if not isinstance(acks, list) or not all(isinstance(x, str) and x.strip() for x in acks):
                raise ValueError(
                    f"Audit manifest {suite_name} acknowledges must be a list of non-empty obstruction ID strings"
                )
            known_obs = {str(o["id"]) for o in obstructions_raw}
            unknown_acks = [x for x in acks if x not in known_obs]
            if unknown_acks:
                raise ValueError(
                    f"Audit manifest {suite_name} acknowledges unknown obstruction ID(s): {unknown_acks}"
                )
        audit_entry: dict[str, object] = {
            "audit_id": suite_name,
            "title": aman["title"],
            "claim_ids": list(cids),
            "task_id": tid,
            "date": aman["date"],
            "provenance": aman["provenance"],
            "summary": aman["summary"],
            "files": list(rel_files),
            "witness_count": len(raw_wits),
        }
        for opt_k in ("contract_tier", "acknowledges", "paper_version", "revision_disposition"):
            if opt_k in aman:
                audit_entry[opt_k] = list(aman[opt_k]) if opt_k == "acknowledges" else aman[opt_k]
        audits_meta.append(audit_entry)

    # Derive S01.claims_touched canonically from all claims with >=1 Layer 1 witness.
    # Retain raw S01.json claims_touched only if someone explicitly hardcoded it so
    # validate_claims.py enforces single-source derivation without breaking Route A PRs
    # that add the first witness to a new claim (Route A PRs cannot touch siphon/).
    in_repo_claims_touched = sorted(
        cid for cid, wits in witnesses_by_claim.items() if len(wits) > 0
    )
    raw_self_claims_touched: object = None
    compiled_siphons: list[dict] = []
    siphon_refs_by_claim: dict[str, list[str]] = {}
    for s in siphons_raw:
        s_copy = dict(s)
        if s_copy["is_self"] is True:
            if "claims_touched" in s:
                raw_self_claims_touched = s.get("claims_touched")
            s_copy["claims_touched"] = list(in_repo_claims_touched)
        elif not s_copy.get("resolved_commit"):
            m_sha = COMMIT_SHA_URL_RE.search(s_copy["repo_url"])
            if m_sha:
                s_copy["resolved_commit"] = m_sha.group(1)
        compiled_siphons.append(s_copy)
        for cid in s_copy.get("claims_touched", []) if isinstance(s_copy.get("claims_touched"), list) else []:
            bucket = siphon_refs_by_claim.setdefault(cid, [])
            if s_copy["id"] not in bucket:
                bucket.append(s_copy["id"])

    # Sort specialist reviews chronologically by date (with id tie-breaker) so latest is deterministic
    reviews_sorted = sorted(
        (dict(r) for r in reviews_raw),
        key=lambda r: (str(r["date"]), str(r["id"])),
    )
    reviews_by_claim: dict[str, list[dict]] = {}
    for rev in reviews_sorted:
        reviews_by_claim.setdefault(rev["claim_id"], []).append(dict(rev))

    compiled_claims: list[dict] = []
    for c in claims_raw:
        cid = c["id"]
        wits = witnesses_by_claim.get(cid, [])
        arefs = audit_refs_by_claim.get(cid, [])
        srefs = siphon_refs_by_claim.get(cid, [])
        spec_revs = reviews_by_claim.get(cid, [])
        mnote = dict(c["maintainer_note"])
        mn_status = mnote["status"]
        l2_obj = {
            "status": mn_status,
            "reviewer": mnote["reviewer"],
            "date": mnote["date"],
            "rationale": mnote["rationale"],
            "specialist_peer_review": "reviewed" if spec_revs else "pending",
        }
        if spec_revs:
            latest = spec_revs[-1]
            l2_obj["specialist_reviewer"] = latest["reviewer"]
            l2_obj["specialist_date"] = latest["date"]
            l2_obj["specialist_scope"] = latest["scope"]
            l2_obj["specialist_review_url"] = latest["url"]
        ev = {
            "lean_checked": any(w["kind"] == "lean" for w in wits),
            "symbolic_checked": any(w["kind"] == "symbolic" for w in wits),
            "numerical_tested": any(w["kind"] == "numerical" for w in wits),
            "maintainer_scope_reviewed": mn_status == "maintainer_reviewed",
        }
        claim_entry: dict[str, object] = {
            "id": cid,
            "title": c["title"],
            "short_label": c["short_label"],
            "location": c["location"],
            "statement": c["statement"],
            "depends_on": list(c["depends_on"]),
            "status": c["status"],
            "substatus": c.get("substatus", ""),
            "horizon": c["horizon"],
            "epistemic_note": c.get("epistemic_note", ""),
            "conditional_assumptions": list(c.get("conditional_assumptions", [])),
            "evidence": ev,
            "audit_refs": list(arefs),
            "layer1_witnesses": list(wits),
            "layer2_review": l2_obj,
            "specialist_reviews": list(spec_revs),
            "siphon_refs": list(srefs),
            "open_obligations": list(c.get("open_obligations", [])),
        }
        for opt_k in ("paper_version", "revision_disposition"):
            if opt_k in c:
                claim_entry[opt_k] = c[opt_k]
        if "resolution_routes" in c:
            claim_entry["resolution_routes"] = [
                {"label": r["label"], "requires": list(r["requires"])}
                for r in c["resolution_routes"]
                if isinstance(r, dict) and isinstance(r.get("label"), str) and isinstance(r.get("requires"), list)
            ] if isinstance(c["resolution_routes"], list) else c["resolution_routes"]
        compiled_claims.append(claim_entry)

    compiled_tasks: list[dict] = []
    for t in tasks_raw:
        t_copy = dict(t)
        tid = t_copy["id"]
        # Single source of truth: derive merged_audits strictly from audits/*/audit.json task_id
        t_copy["merged_audits"] = sorted(set(merged_audits_by_task.get(tid, [])))
        t_copy["agent_brief_url"] = f"/tasks/{short_code}/{tid}/agent.txt"
        # Preserve backwards-compatible `gate` string derived cleanly from acceptance_gate + resolution_gate
        if "gate" not in t_copy:
            t_copy["gate"] = (
                f"Partial acceptance: {t_copy['acceptance_gate']} | "
                f"Full resolution: {t_copy['resolution_gate']}"
            )
        compiled_tasks.append(t_copy)

    claims_data: dict[str, object] = {
        "campaign_id": camp_id,
        "title": meta["title"],
        "repo_url": meta["repo_url"],
        "license": "MIT",
        "version": meta["version"],
        "updated_utc": meta["updated_utc"],
        "siphon_cutoff_utc": meta["siphon_cutoff_utc"],
        "schema_version": meta["schema_version"],
        "source": dict(meta["source"]),
        "audits": audits_meta,
        "siphon_sources": compiled_siphons,
        "published_commentary": commentary_raw,
        "specialist_reviews": reviews_sorted,
        "claims": compiled_claims,
    }
    for opt_meta in ("latest_detected_arxiv_id", "revision_status", "revisions", "lead_pdf_anchor"):
        if opt_meta in meta:
            claims_data[opt_meta] = meta[opt_meta]

    tasks_data = {
        "campaign_id": camp_id,
        "license": "MIT",
        "version": meta["version"],
        "updated_utc": meta["updated_utc"],
        "schema_version": meta["schema_version"],
        "reservations_source": f"{meta['repo_url'].rstrip('/')}/issues?q=is%3Aissue+is%3Aopen+label%3Atask-reservation",
        "reservations_feed": "/api/reservations.json",
        "tasks": compiled_tasks,
    }
    graveyard_data = {
        "campaign_id": camp_id,
        "license": "MIT",
        "version": meta["version"],
        "updated_utc": meta["updated_utc"],
        "schema_version": meta["schema_version"],
        "entries": obstructions_raw,
    }
    assumptions_data = {
        "campaign_id": camp_id,
        "license": "MIT",
        "version": meta["version"],
        "updated_utc": meta["updated_utc"],
        "schema_version": meta["schema_version"],
        "assumptions": assumptions_raw,
    }
    junctions_data = {
        "campaign_id": camp_id,
        "license": "MIT",
        "version": meta["version"],
        "updated_utc": meta["updated_utc"],
        "schema_version": meta["schema_version"],
        "junctions": junctions_raw,
    }
    revisions_data = {
        "campaign_id": camp_id,
        "license": "MIT",
        "version": meta["version"],
        "updated_utc": meta["updated_utc"],
        "schema_version": meta["schema_version"],
        "revisions": revisions_raw,
    }
    changelog_data = {
        "campaign_id": camp_id,
        "license": "MIT",
        "version": meta["version"],
        "updated_utc": meta["updated_utc"],
        "schema_version": meta["schema_version"],
        "entries": changelog_entries_raw,
    }
    questions_data = {
        "campaign_id": camp_id,
        "license": "MIT",
        "version": meta["version"],
        "updated_utc": meta["updated_utc"],
        "schema_version": meta["schema_version"],
        "questions": questions_raw,
    }
    return {
        "campaign_id": camp_id,
        "short_code": short_code,
        "slug": slug,
        "campaign_label": campaign_label,
        "campaign_dir": cdir_real,
        "campaign_meta": meta,
        "claims_data": claims_data,
        "tasks_data": tasks_data,
        "graveyard_data": graveyard_data,
        "assumptions_data": assumptions_data,
        "junctions_data": junctions_data,
        "revisions_data": revisions_data,
        "changelog_data": changelog_data,
        "questions_data": questions_data,
        "audit_manifests": [m for _, m in audit_shards],
        "specialist_reviews": reviews_sorted,
        "raw_self_claims_touched": raw_self_claims_touched,
        "derived_self_claims_touched": in_repo_claims_touched,
    }


def compile_all_campaigns(repo_root: Path) -> list[dict]:
    """Deterministically compile all discovered `campaigns/*/` bundles and reject duplicate 3-digit short codes."""
    repo_real = repo_root.resolve()
    campaign_dirs = discover_campaign_dirs(repo_real)
    bundles: list[dict] = []
    seen_codes: dict[str, str] = {}
    for cdir in campaign_dirs:
        bundle = compile_campaign(cdir, repo_real)
        code = bundle["short_code"]
        cid = bundle["campaign_id"]
        if code in seen_codes:
            raise ValueError(
                f"Duplicate campaign 3-digit short_code {code!r}: {seen_codes[code]!r} vs {cid!r}"
            )
        seen_codes[code] = cid
        bundles.append(bundle)
    return bundles
