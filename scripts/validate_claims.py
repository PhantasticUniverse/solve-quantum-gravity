#!/usr/bin/env python3
"""Validate all campaign claim graphs, siphon sources, AST/comment-stripped Layer 1 witnesses, Layer 2 reviews, tasks, and graveyard."""

from __future__ import annotations

import ast
import datetime
import json
import os
import re
import subprocess
import sys
import types
from collections import deque
from pathlib import Path
from urllib.parse import urlparse


def _load_local_script_module(mod_name: str, filename: str) -> types.ModuleType:
    """Load a sibling script directly from source text (never .pyc) and reject bytecode/symlinks under scripts/."""
    scripts_dir = Path(__file__).resolve().parent
    bad_exts = (".pyc", ".pyo", ".so", ".pyd", ".dylib", ".dll", ".pth")
    for dirpath, dirnames, filenames in os.walk(scripts_dir, followlinks=False):
        dp = Path(dirpath)
        for d in sorted(dirnames):
            if d.lower() == "__pycache__" or (dp / d).is_symlink():
                raise RuntimeError(f"Forbidden bytecode or symlink directory under scripts/: {(dp / d).relative_to(scripts_dir.parent)}")
        for fn in sorted(filenames):
            if fn.lower().endswith(bad_exts) or (dp / fn).is_symlink():
                raise RuntimeError(f"Forbidden bytecode/extension or symlink file under scripts/: {(dp / fn).relative_to(scripts_dir.parent)}")
    src_path = scripts_dir / filename
    if not src_path.is_file() or src_path.is_symlink():
        raise RuntimeError(f"Missing or symlinked {filename}: {src_path}")
    mod = types.ModuleType(mod_name)
    mod.__file__ = str(src_path)
    exec(compile(src_path.read_text(encoding="utf-8"), str(src_path), "exec"), mod.__dict__)
    return mod


strip_lean_comments = _load_local_script_module("check_lean_policy", "check_lean_policy.py").strip_lean_comments
load_campaign = _load_local_script_module("load_campaign", "load_campaign.py")

VALID_STATUSES = {
    "checked_narrow_algebra",
    "acknowledged_obligation",
    "candidate_derivation_gap",
    "open_or_blocked",
}

VALID_SUBSTATUSES = {
    "partial_audit",
    "open_obligation",
    "narrow_algebra_only",
    "author_flagged_heuristic",
    "unestablished_premise",
    "blocked_upstream",
    "mixed_open_and_blocked",
}

VALID_STATUS_SUBSTATUS_MAP = {
    "checked_narrow_algebra": {"narrow_algebra_only"},
    "acknowledged_obligation": {"author_flagged_heuristic", "open_obligation", "partial_audit"},
    "candidate_derivation_gap": {"unestablished_premise", "partial_audit"},
    "open_or_blocked": {"partial_audit", "open_obligation", "blocked_upstream", "mixed_open_and_blocked"},
}

PROPAGATING_STATUSES = {
    "acknowledged_obligation",
    "candidate_derivation_gap",
    "open_or_blocked",
}

VALID_TASK_KINDS = {"lean", "symbolic", "numerical", "analytical_or_numerical"}
VALID_TASK_STATUSES = {
    "open",
    "claimed",
    "submitted_for_review",
    "partial_evidence_merged",
    "verified",
    "closed",
}
VALID_TASK_DIFFICULTIES = {"warmup", "solid", "hard", "open_research"}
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
VALID_WITNESS_KINDS = {"lean", "symbolic", "numerical"}
VALID_LAYER2_STATUSES = {"maintainer_reviewed", "pending"}
VALID_SPECIALIST_STATUSES = {"pending", "reviewed"}
VALID_REVIEW_VERDICTS = {
    "confirmed_faithful",
    "scope_narrowed",
    "flagged_mismatched",
    "known_prior_art",
}
VALID_OBSTRUCTION_CATEGORIES = {"obstruction", "scope_clarification"}
EVIDENCE_KEYS = ("lean_checked", "symbolic_checked", "numerical_tested", "maintainer_scope_reviewed")
ALLOWED_CLAIMS_TOP_KEYS = {
    "campaign_id",
    "title",
    "repo_url",
    "license",
    "version",
    "updated_utc",
    "siphon_cutoff_utc",
    "source",
    "schema_version",
    "audits",
    "siphon_sources",
    "published_commentary",
    "specialist_reviews",
    "claims",
    "latest_detected_arxiv_id",
    "revision_status",
    "revisions",
    "lead_pdf_anchor",
}
ALLOWED_TASKS_TOP_KEYS = {
    "campaign_id",
    "license",
    "version",
    "updated_utc",
    "schema_version",
    "reservations_source",
    "reservations_feed",
    "tasks",
}
ALLOWED_GRAVEYARD_TOP_KEYS = {"campaign_id", "license", "version", "updated_utc", "schema_version", "entries"}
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
ALLOWED_TASK_COMPILED_KEYS = ALLOWED_TASK_KEYS | {"merged_audits", "agent_brief_url"}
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
ALLOWED_WITNESS_COMPILED_KEYS = {"kind", "file", "symbol", "scope", "audit_id"}
CLOUDFLARE_FORBIDDEN_NAMES = {
    "functions",
    "_worker.js",
    "_redirects",
    "wrangler.toml",
    "wrangler.json",
    "wrangler.jsonc",
}
LAYER1_FLAG_TO_KIND = {
    "lean_checked": "lean",
    "symbolic_checked": "symbolic",
    "numerical_tested": "numerical",
}
ALLOWED_AUDIT_EXTENSIONS = {".lean", ".py", ".md", ".txt", ".toml", ".json", ".csv"}

AUDIT_REL_RE = re.compile(r"^audits/[A-Za-z0-9._/-]+$")
HOST_LABEL_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
TAG_PATH_RE = re.compile(r"/releases/tag/[^/\s]+/?$", re.IGNORECASE)
SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ISO_UTC_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:T(\d{2}):(\d{2})(?::(\d{2}))?Z)?$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
CAMPAIGN_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
BIDI_CONTROL_CHARS = frozenset(
    "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
)


def is_valid_iso_date(val: object, *, require_time: bool = False, allow_future: bool = False) -> bool:
    """Validate a real calendar ISO-8601 date (`YYYY-MM-DD`) or UTC timestamp (`YYYY-MM-DDTHH:MM[:SS]Z`), rejecting future dates by default."""
    if not isinstance(val, str):
        return False
    m = ISO_UTC_RE.fullmatch(val)
    if not m:
        return False
    date_part, hh, mm, ss = m.groups()
    if require_time and hh is None:
        return False
    try:
        parsed_date = datetime.date.fromisoformat(date_part)
        if hh is not None:
            h_i, m_i, s_i = int(hh), int(mm), int(ss or "0")
            if not (0 <= h_i <= 23 and 0 <= m_i <= 59 and 0 <= s_i <= 59):
                return False
    except ValueError:
        return False
    if not allow_future:
        max_allowed = datetime.datetime.now(datetime.timezone.utc).date() + datetime.timedelta(days=1)
        if parsed_date > max_allowed:
            return False
    return True


def _reject_json_constant(token: str) -> None:
    raise ValueError(f"Non-standard JSON constant forbidden: {token!r}")


def _no_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON object key forbidden: {k!r}")
        out[k] = v
    return out


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(
            fh,
            parse_constant=_reject_json_constant,
            object_pairs_hook=_no_duplicate_json_keys,
        )
    if not isinstance(data, dict):
        raise ValueError(f"Expected top-level JSON object in {path.name}, got {type(data).__name__}")
    return data


def is_safe_https_url(url: object) -> bool:
    if not isinstance(url, str) or not url:
        return False
    if any(
        ch.isspace() or ord(ch) < 32 or ord(ch) == 127 or (0x80 <= ord(ch) <= 0x9F) or ch in '\\<>"\''
        for ch in url
    ):
        return False
    if not url.startswith("https://"):
        return False
    try:
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port
        if parsed.username is not None or parsed.password is not None:
            return False
        if port == 0 or parsed.netloc.endswith(":"):
            return False
    except ValueError:
        return False
    if parsed.scheme != "https" or not host:
        return False
    labels = host.rstrip(".").split(".")
    if len(labels) < 2 or not all(HOST_LABEL_RE.fullmatch(lbl) for lbl in labels):
        return False
    return True


def is_pinned_repo_url(url: object) -> bool:
    """Require a canonical <owner>/<repo>/commit/<40-hex>, <owner>/<repo>/releases/tag/<tag>, or immutable Zenodo /records/<digits> path (no dot segments, query, or fragment)."""
    if not isinstance(url, str) or not is_safe_https_url(url):
        return False
    if any(ch in url for ch in ("?", "#", ";")):
        return False
    parsed = urlparse(url)
    if parsed.params or parsed.query or parsed.fragment:
        return False
    raw_path = parsed.path
    if "//" in raw_path:
        return False
    segs = [s for s in raw_path.split("/") if s]
    if any(s in {".", ".."} for s in segs):
        return False
    if len(segs) >= 4 and segs[-2] == "commit" and SHA40_RE.fullmatch(segs[-1]):
        return True
    if len(segs) >= 5 and segs[-3].lower() == "releases" and segs[-2].lower() == "tag" and segs[-1]:
        return True
    if (parsed.hostname or "").lower() == "zenodo.org" and len(segs) == 2 and segs[0] == "records" and segs[1].isdigit():
        return True
    return False


def _is_str_list(val: object) -> bool:
    return isinstance(val, list) and all(isinstance(x, str) for x in val)


def validate_audit_relative_path(ref: object, repo_root: Path) -> str | None:
    if not isinstance(ref, str) or "//" in ref or ref.endswith("/") or not AUDIT_REL_RE.fullmatch(ref):
        return f"Audit ref must match ^audits/[A-Za-z0-9._/-]+$ with no double slashes, trailing slash, colons, or whitespace: {ref!r}"
    raw_parts = ref.split("/")
    if len(raw_parts) < 3:
        return f"Audit ref must live inside a suite directory (audits/<suite>/<file>): {ref!r}"
    if not ID_RE.fullmatch(raw_parts[1]):
        return f"Audit suite directory {raw_parts[1]!r} must match ^[A-Za-z0-9_-]+$ (dots forbidden): {ref!r}"
    if any(not part or part in {".", ".."} or part.startswith(".") for part in raw_parts):
        return f"Forbidden empty, dot, or hidden segment in audit ref: {ref!r}"
    p = Path(ref)
    if p.is_absolute():
        return f"Audit ref must be relative: {ref!r}"
    if p.suffix.lower() not in ALLOWED_AUDIT_EXTENSIONS:
        return (
            f"Disallowed audit file extension {p.suffix!r} in {ref!r} "
            f"(allowed: {sorted(ALLOWED_AUDIT_EXTENSIONS)})"
        )
    cur = repo_root
    for part in raw_parts:
        try:
            entries = os.listdir(cur)
        except OSError:
            return f"Missing directory component in audit ref: {ref!r}"
        if part not in entries:
            return f"Missing or wrong-case audit path component {part!r} in {ref!r}"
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


_LEAN_CMD_STARTERS = {
    "import",
    "namespace",
    "section",
    "end",
    "open",
    "variable",
    "universe",
    "attribute",
    "theorem",
    "def",
    "abbrev",
    "structure",
    "class",
    "inductive",
    "instance",
    "example",
    "private",
    "protected",
    "public",
    "local",
    "scoped",
    "noncomputable",
    "nonrec",
    "deriving",
    "where",
}


def _is_lean_id_first(ch: str) -> bool:
    """Match Lean 4 `isIdFirst` characters (letters, `_`, and letterlike Unicode symbols such as `℘`)."""
    cp = ord(ch)
    return ch == "_" or ch.isalpha() or (0x2100 <= cp <= 0x214F) or (0x2150 <= cp <= 0x218F)


def _is_lean_id_rest(ch: str) -> bool:
    return _is_lean_id_first(ch) or ch.isdigit() or ch in {"_", "'", "?", "!"} or (0x2070 <= ord(ch) <= 0x209F)


def _is_lean_ident_token(tok: str) -> bool:
    """Match valid dot-separated Lean 4 identifiers (including Unicode letters & letterlike symbols like Ω/α/℘)."""
    if not tok or tok.startswith(".") or tok.endswith(".") or ".." in tok:
        return False
    for seg in tok.split("."):
        if not seg or not _is_lean_id_first(seg[0]):
            return False
        if not all(_is_lean_id_rest(ch) for ch in seg[1:]):
            return False
    return True


def _tokenize_lean_top_level(stripped: str) -> list[str]:
    """
    Tokenize comment-stripped Lean source at bracket depth 0 (skipping balanced `(...)`, `[...]`,
    `{...}`, `@[...]`, and string/char literals) so multiline declarations (`private\\ntheorem\\n  foo`)
    and `noncomputable section` parse identically to Lean 4's command grammar.
    """
    tokens: list[str] = []
    i = 0
    n = len(stripped)
    depth = 0
    while i < n:
        ch = stripped[i]
        if ch.isspace():
            i += 1
            continue
        if ch == '"':
            i += 1
            while i < n:
                if stripped[i] == "\\" and i + 1 < n:
                    i += 2
                elif stripped[i] == '"':
                    i += 1
                    break
                else:
                    i += 1
            continue
        if ch in "([{":
            depth += 1
            i += 1
            continue
        if ch in ")]}":
            depth = max(0, depth - 1)
            i += 1
            continue
        if ch == "@" and i + 1 < n and stripped[i + 1] == "[":
            depth += 1
            i += 2
            continue
        if depth > 0:
            i += 1
            continue
        if ch == "'" and (i == 0 or not _is_lean_id_rest(stripped[i - 1])):
            if i + 3 < n and stripped[i + 1] == "\\" and stripped[i + 3] == "'":
                i += 4
                continue
            if i + 2 < n and stripped[i + 1] not in {"'", "\\", "\n"} and stripped[i + 2] == "'":
                i += 3
                continue
        if _is_lean_id_first(ch):
            j = i + 1
            while j < n:
                cj = stripped[j]
                if _is_lean_id_rest(cj):
                    j += 1
                elif cj == "." and j + 1 < n and _is_lean_id_first(stripped[j + 1]):
                    # Only consume '.' inside qualified identifiers (stops before universe binders like `polyId.{u}`)
                    j += 1
                else:
                    break
            tokens.append(stripped[i:j])
            i = j
            continue
        # Record punctuation tokens (e.g. `:`, `:=`, `|`) so optional `section`/`end` name detection stops cleanly
        tokens.append(ch)
        i += 1
    return tokens


def _extract_authored_public_lean_theorems(stripped: str) -> set[str]:
    """
    Extract namespace-qualified names of authored public `theorem` declarations from
    comment-stripped Lean source using a whitespace/multiline-agnostic token parser that
    matches Lean 4.36.0's `namespace`, `section` (including `noncomputable section`),
    multi-level `end Outer.Inner`, and `private`/`protected`/`_root_` semantics.
    Exact kernel + CST parity is additionally verified by `check_lean_policy.py`.
    """
    tokens = _tokenize_lean_top_level(stripped)
    scopes: list[tuple[str, list[str]]] = []
    public_thms: set[str] = set()
    pending_private = False
    i = 0
    n = len(tokens)
    while i < n:
        tok = tokens[i]
        if tok == "private":
            pending_private = True
            i += 1
            continue
        if tok in {"protected", "noncomputable", "nonrec"}:
            i += 1
            continue
        if tok == "namespace":
            pending_private = False
            if i + 1 < n and _is_lean_ident_token(tokens[i + 1]):
                scopes.append(("ns", tokens[i + 1].split(".")))
                i += 2
            else:
                i += 1
            continue
        if tok == "section":
            pending_private = False
            if i + 1 < n and tokens[i + 1] not in _LEAN_CMD_STARTERS and _is_lean_ident_token(tokens[i + 1]):
                scopes.append(("sec", tokens[i + 1].split(".")))
                i += 2
            else:
                scopes.append(("sec", []))
                i += 1
            continue
        if tok == "end":
            pending_private = False
            end_segs: list[str] | None = None
            if i + 1 < n and tokens[i + 1] not in _LEAN_CMD_STARTERS and _is_lean_ident_token(tokens[i + 1]):
                end_segs = tokens[i + 1].split(".")
                i += 2
            else:
                i += 1
            if not scopes:
                continue
            if end_segs is None:
                scopes.pop()
            else:
                rem = list(end_segs)
                while rem and scopes:
                    sk, ss = scopes[-1]
                    if ss and len(ss) <= len(rem) and rem[-len(ss) :] == ss:
                        rem = rem[: -len(ss)]
                        scopes.pop()
                    elif len(rem) < len(ss) and ss[-len(rem) :] == rem:
                        scopes[-1] = (sk, ss[: -len(rem)])
                        rem = []
                    else:
                        break
            continue
        if tok == "theorem":
            is_priv = pending_private
            pending_private = False
            if i + 1 < n and _is_lean_ident_token(tokens[i + 1]):
                if not is_priv:
                    decl_name = tokens[i + 1]
                    if decl_name.startswith("_root_."):
                        full_name = decl_name[len("_root_.") :]
                    else:
                        ns_parts: list[str] = []
                        for sk, ss in scopes:
                            if sk == "ns":
                                ns_parts.extend(ss)
                        full_name = ".".join(ns_parts + [decl_name]) if ns_parts else decl_name
                    public_thms.add(full_name)
                i += 2
            else:
                i += 1
            continue
        # Any non-modifier, non-theorem token (e.g., `def`, `class`, `private mk ::`, `where private g`)
        # terminates a pending `private` modifier so it can never leak onto a later public `theorem`.
        pending_private = False
        i += 1
    return public_thms


def validate_witness_symbol(kind: str, rel_file: str, symbol: str, repo_root: Path) -> str | None:
    """
    Verify that a claimed Layer 1 witness symbol is a REAL executable proof/test (unspoofable via comments):
      - `lean`: comment-stripped .lean file containing a unique authored public `theorem` matching `symbol`
        (exact qualified name, or unique leaf name when unqualified).
      - `symbolic`/`numerical`: AST-parsed `test_*.py` file containing a top-level `def test_*` matching `symbol`.
    """
    perr = validate_audit_relative_path(rel_file, repo_root)
    if perr:
        return perr
    path = (repo_root / rel_file).resolve()
    text = path.read_text(encoding="utf-8")
    if kind == "lean":
        if not rel_file.endswith(".lean"):
            return f"Lean witness must point to a .lean file, got {rel_file!r}"
        if not _is_lean_ident_token(symbol):
            return f"Invalid Lean theorem symbol syntax: {symbol!r}"
        try:
            stripped = strip_lean_comments(text)
        except ValueError as exc:
            return f"Lean witness file failed comment stripping ({rel_file}): {exc}"
        authored = _extract_authored_public_lean_theorems(stripped)
        # Collect ALL exact AND suffix matches so a `_root_` theorem cannot silently capture
        # an unqualified witness symbol over a namespaced theorem in the same file.
        matches = sorted(name for name in authored if name == symbol or name.endswith("." + symbol))
        if len(matches) == 0:
            return f"Authored public Lean theorem `{symbol}` not found in comment-stripped {rel_file}"
        if len(matches) > 1:
            return f"Lean theorem `{symbol}` is ambiguous in {rel_file} (matches {matches}); use full qualified name"
    elif kind in {"symbolic", "numerical"}:
        if not (path.name.startswith("test_") and rel_file.endswith(".py")):
            return f"{kind} witness must point to an executed pytest file `test_*.py`, got {rel_file!r}"
        if not symbol.startswith("test_"):
            return f"{kind} witness symbol must be a collected pytest test function (`test_*`), got {symbol!r}"
        try:
            tree = ast.parse(text, filename=rel_file)
        except SyntaxError as exc:
            return f"Python syntax error in {rel_file}: {exc}"
        def _is_test_sym(nm: str) -> bool:
            return nm == "__test__" or nm.startswith("test_") or nm.startswith("Test") or nm == "runTest"

        def _is_noncanonical_test_fn(nm: str) -> bool:
            return (nm.startswith("test") and not nm.startswith("test_")) or nm == "runTest"

        def _is_allowed_test_dec(dec: ast.expr) -> bool:
            if not isinstance(dec, ast.Call):
                return False
            fn = dec.func
            if not isinstance(fn, ast.Attribute) or fn.attr != "parametrize":
                return False
            mark = fn.value
            if not isinstance(mark, ast.Attribute) or mark.attr != "mark":
                return False
            root = mark.value
            if not (isinstance(root, ast.Name) and root.id == "pytest"):
                return False
            for arg_node in [*dec.args, *(kw.value for kw in dec.keywords)]:
                for sub in ast.walk(arg_node):
                    if isinstance(sub, ast.Attribute) and sub.attr in {"mark", "parametrize", "pytestmark"}:
                        return False
                    if isinstance(sub, ast.Name) and sub.id == "pytestmark":
                        return False
            return True

        def _hdr_nodes(nd: ast.FunctionDef | ast.AsyncFunctionDef) -> list[ast.AST]:
            roots: list[ast.AST] = list(nd.decorator_list)
            roots.extend(getattr(nd, "type_params", ()))
            roots.extend(nd.args.defaults)
            roots.extend(d for d in nd.args.kw_defaults if d is not None)
            if nd.returns is not None:
                roots.append(nd.returns)
            all_a = [*nd.args.posonlyargs, *nd.args.args, *nd.args.kwonlyargs]
            if nd.args.vararg is not None:
                all_a.append(nd.args.vararg)
            if nd.args.kwarg is not None:
                all_a.append(nd.args.kwarg)
            for a in all_a:
                if a.annotation is not None:
                    roots.append(a.annotation)
            return roots

        def _check_enclosing(roots: list[ast.AST], scope_lbl: str, fallback_ln: int) -> str | None:
            def _prot(nm: str) -> bool:
                return _is_test_sym(nm) or nm == "pytest"

            stack: list[ast.AST] = list(roots)
            while stack:
                cur = stack.pop()
                if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if _prot(cur.name) or _is_noncanonical_test_fn(cur.name):
                        return f"Forbidden conditional/compound-block test definition `{cur.name}` in {scope_lbl} of {rel_file}:{cur.lineno}"
                    stack.extend(_hdr_nodes(cur))
                    continue
                if isinstance(cur, ast.ClassDef):
                    return f"Forbidden class definition `{cur.name}` in test file {rel_file}:{cur.lineno} (use flat top-level def test_* functions)"
                if isinstance(cur, ast.ExceptHandler):
                    if cur.name and _prot(cur.name):
                        return f"Forbidden test exception binding `{cur.name}` in {scope_lbl} of {rel_file}:{cur.lineno}"
                elif isinstance(cur, ast.Name) and isinstance(cur.ctx, (ast.Store, ast.Del)):
                    if _prot(cur.id):
                        return f"Forbidden test/pytest rebinding/deletion `{cur.id}` in {scope_lbl} of {rel_file}:{getattr(cur, 'lineno', fallback_ln)}"
                elif isinstance(cur, ast.Import):
                    for alias in cur.names:
                        bound = alias.asname or alias.name.split(".", 1)[0]
                        if bound == "pytest" and alias.name == "pytest" and alias.asname is None:
                            continue
                        if _prot(bound):
                            return f"Forbidden test/pytest import binding `{bound}` in {scope_lbl} of {rel_file}:{cur.lineno}"
                elif isinstance(cur, ast.ImportFrom):
                    for alias in cur.names:
                        if alias.name == "*":
                            return f"Forbidden wildcard import in {scope_lbl} of {rel_file}:{cur.lineno}"
                        bound = alias.asname or alias.name.split(".", 1)[0]
                        if _prot(bound):
                            return f"Forbidden test/pytest import binding `{bound}` in {scope_lbl} of {rel_file}:{cur.lineno}"
                elif isinstance(cur, (ast.MatchAs, ast.MatchStar)):
                    if cur.name and _prot(cur.name):
                        return f"Forbidden test/pytest pattern binding `{cur.name}` in {scope_lbl} of {rel_file}:{fallback_ln}"
                elif isinstance(cur, ast.MatchMapping):
                    if cur.rest and _prot(cur.rest):
                        return f"Forbidden test/pytest mapping binding `{cur.rest}` in {scope_lbl} of {rel_file}:{fallback_ln}"
                stack.extend(ast.iter_child_nodes(cur))
            return None

        seen_defs: set[str] = set()
        for stmt in tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if stmt.name == "__test__" or stmt.name == "pytest" or stmt.name.startswith("Test"):
                    return f"Forbidden cross-kind/suppression function definition `{stmt.name}` in module of {rel_file}:{stmt.lineno}"
                if isinstance(stmt, ast.AsyncFunctionDef) and stmt.name.startswith("test"):
                    return f"Forbidden async test definition `{stmt.name}` in {rel_file}:{stmt.lineno}"
                if _is_test_sym(stmt.name) and stmt.name in seen_defs:
                    return f"Duplicate test definition `{stmt.name}` in module of {rel_file}:{stmt.lineno}"
                herr = _check_enclosing(_hdr_nodes(stmt), "module", stmt.lineno)
                if herr:
                    return herr
                seen_defs.add(stmt.name)
            elif isinstance(stmt, ast.ClassDef):
                return f"Forbidden class definition `{stmt.name}` in test file {rel_file}:{stmt.lineno} (use flat top-level def test_* functions)"
            else:
                serr = _check_enclosing([stmt], "module", stmt.lineno)
                if serr:
                    return serr

        def _attr_root(nd: ast.AST) -> str | None:
            c: ast.AST = nd
            while isinstance(c, (ast.Attribute, ast.Subscript)):
                c = c.value
            return c.id if isinstance(c, ast.Name) else None

        def _is_pure_literal(expr: ast.expr) -> bool:
            if isinstance(expr, ast.Constant):
                return True
            if isinstance(expr, (ast.List, ast.Tuple, ast.Set)):
                return all(_is_pure_literal(e) for e in expr.elts)
            if isinstance(expr, ast.Dict):
                return all((k is None or _is_pure_literal(k)) and _is_pure_literal(v) for k, v in zip(expr.keys, expr.values))
            return False

        def _expr_refs(expr: ast.expr, names: set[str]) -> bool:
            for sub in ast.walk(expr):
                if isinstance(sub, ast.Name) and sub.id in names:
                    return True
                if isinstance(sub, ast.Attribute) and sub.attr in names:
                    return True
            return False

        def _collect_local_aliases(seeds: set[str], *, import_mod: str | None = None) -> set[str]:
            als: set[str] = set(seeds)
            if import_mod is not None:
                for nd in ast.walk(tree):
                    if isinstance(nd, ast.Import):
                        for al in nd.names:
                            if al.name == import_mod:
                                als.add(al.asname or al.name)
            ch = True
            while ch:
                ch = False
                for nd in ast.walk(tree):
                    if isinstance(nd, ast.Assign) and _expr_refs(nd.value, als):
                        for tgt in nd.targets:
                            for sub in ast.walk(tgt):
                                if isinstance(sub, ast.Name) and sub.id not in als:
                                    als.add(sub.id)
                                    ch = True
                    elif isinstance(nd, ast.AnnAssign) and nd.value is not None and _expr_refs(nd.value, als):
                        if isinstance(nd.target, ast.Name) and nd.target.id not in als:
                            als.add(nd.target.id)
                            ch = True
                    elif isinstance(nd, ast.NamedExpr) and _expr_refs(nd.value, als) and nd.target.id not in als:
                        als.add(nd.target.id)
                        ch = True
                    elif isinstance(nd, (ast.For, ast.AsyncFor)) and _expr_refs(nd.iter, als):
                        for sub in ast.walk(nd.target):
                            if isinstance(sub, ast.Name) and sub.id not in als:
                                als.add(sub.id)
                                ch = True
                    elif isinstance(nd, (ast.With, ast.AsyncWith)):
                        for witem in nd.items:
                            if witem.optional_vars is not None and _expr_refs(witem.context_expr, als):
                                for sub in ast.walk(witem.optional_vars):
                                    if isinstance(sub, ast.Name) and sub.id not in als:
                                        als.add(sub.id)
                                        ch = True
                    elif isinstance(nd, ast.comprehension) and _expr_refs(nd.iter, als):
                        for sub in ast.walk(nd.target):
                            if isinstance(sub, ast.Name) and sub.id not in als:
                                als.add(sub.id)
                                ch = True
                    elif isinstance(nd, ast.Match) and _expr_refs(nd.subject, als):
                        for mc in nd.cases:
                            for sub in ast.walk(mc.pattern):
                                if isinstance(sub, (ast.MatchAs, ast.MatchStar)) and sub.name and sub.name not in als:
                                    als.add(sub.name)
                                    ch = True
                                elif isinstance(sub, ast.MatchMapping) and sub.rest and sub.rest not in als:
                                    als.add(sub.rest)
                                    ch = True
            return als

        pytest_aliases = _collect_local_aliases({"pytest"})
        sys_aliases = _collect_local_aliases({"sys"}, import_mod="sys")

        # Check enclosing module scope (including def headers & compound blocks) for non-canonical test* bindings
        mod_stack: list[ast.AST] = list(tree.body)
        while mod_stack:
            cur_m = mod_stack.pop()
            if isinstance(cur_m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                mod_stack.extend(_hdr_nodes(cur_m))
                continue
            if isinstance(cur_m, ast.ClassDef):
                continue
            if isinstance(cur_m, ast.Assign) and not _is_pure_literal(cur_m.value):
                for tgt in cur_m.targets:
                    for sub in ast.walk(tgt):
                        if isinstance(sub, ast.Name) and _is_noncanonical_test_fn(sub.id):
                            return f"Forbidden non-canonical test callable binding `{sub.id}` in {rel_file}:{cur_m.lineno}"
            elif isinstance(cur_m, ast.AnnAssign) and cur_m.value is not None and not _is_pure_literal(cur_m.value):
                if isinstance(cur_m.target, ast.Name) and _is_noncanonical_test_fn(cur_m.target.id):
                    return f"Forbidden non-canonical test callable binding `{cur_m.target.id}` in {rel_file}:{cur_m.lineno}"
            elif isinstance(cur_m, ast.NamedExpr) and not _is_pure_literal(cur_m.value):
                if _is_noncanonical_test_fn(cur_m.target.id):
                    return f"Forbidden non-canonical test walrus binding `{cur_m.target.id}` in {rel_file}:{cur_m.lineno}"
            elif isinstance(cur_m, (ast.For, ast.AsyncFor)):
                for sub in ast.walk(cur_m.target):
                    if isinstance(sub, ast.Name) and _is_noncanonical_test_fn(sub.id):
                        return f"Forbidden non-canonical test loop binding `{sub.id}` in {rel_file}:{cur_m.lineno}"
            elif isinstance(cur_m, (ast.With, ast.AsyncWith)):
                for witem in cur_m.items:
                    if witem.optional_vars is not None:
                        for sub in ast.walk(witem.optional_vars):
                            if isinstance(sub, ast.Name) and _is_noncanonical_test_fn(sub.id):
                                return f"Forbidden non-canonical test context binding `{sub.id}` in {rel_file}:{cur_m.lineno}"
            elif isinstance(cur_m, ast.ExceptHandler):
                if cur_m.name and _is_noncanonical_test_fn(cur_m.name):
                    return f"Forbidden non-canonical test exception binding `{cur_m.name}` in {rel_file}:{cur_m.lineno}"
            elif isinstance(cur_m, (ast.MatchAs, ast.MatchStar)):
                if cur_m.name and _is_noncanonical_test_fn(cur_m.name):
                    return f"Forbidden non-canonical test pattern binding `{cur_m.name}` in {rel_file}:{getattr(cur_m, 'lineno', 1)}"
            elif isinstance(cur_m, ast.MatchMapping):
                if cur_m.rest and _is_noncanonical_test_fn(cur_m.rest):
                    return f"Forbidden non-canonical test mapping binding `{cur_m.rest}` in {rel_file}:{getattr(cur_m, 'lineno', 1)}"
            elif isinstance(cur_m, (ast.Import, ast.ImportFrom)):
                for alias in cur_m.names:
                    bound = alias.asname or alias.name.split(".", 1)[0]
                    if _is_noncanonical_test_fn(bound):
                        return f"Forbidden non-canonical test import binding `{bound}` in {rel_file}:{cur_m.lineno}"
            mod_stack.extend(ast.iter_child_nodes(cur_m))

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                return f"Forbidden class definition `{node.name}` in test file {rel_file}:{node.lineno} (use flat top-level def test_* functions)"
            if isinstance(node, ast.Name):
                if node.id == "pytestmark":
                    return f"Forbidden `pytestmark` reference/binding in {rel_file}:{node.lineno}"
                if isinstance(node.ctx, ast.Store) and node.id == "__test__":
                    return f"Forbidden `__test__` binding in {rel_file}:{node.lineno}"
            if isinstance(node, ast.Attribute):
                rnm = _attr_root(node) or ""
                if node.attr == "pytestmark":
                    return f"Forbidden `.pytestmark` access/modification in {rel_file}:{node.lineno}"
                if node.attr == "modules" and rnm in sys_aliases:
                    return f"Forbidden `sys.modules` access/modification in {rel_file}:{node.lineno}"
                if node.attr == "__dict__" and (rnm in pytest_aliases or _is_test_sym(rnm)):
                    return f"Forbidden `.__dict__` access on `{rnm}` in {rel_file}:{node.lineno}"
                if isinstance(node.ctx, (ast.Store, ast.Del)):
                    if (
                        _is_test_sym(node.attr)
                        or _is_noncanonical_test_fn(node.attr)
                        or node.attr.startswith("pytest_")
                        or node.attr in {"mark", "parametrize", "pytestmark"}
                        or rnm in pytest_aliases
                        or _is_test_sym(rnm)
                    ):
                        return f"Forbidden test/pytest attribute modification `.{node.attr}` in {rel_file}:{node.lineno}"
            if isinstance(node, ast.Subscript) and isinstance(node.ctx, (ast.Store, ast.Del)):
                rnm = _attr_root(node) or ""
                if rnm in pytest_aliases or _is_test_sym(rnm):
                    return f"Forbidden test/pytest subscript modification on `{rnm}` in {rel_file}:{node.lineno}"
            if isinstance(node, ast.Import):
                for alias in node.names:
                    rpkg = alias.name.split(".", 1)[0]
                    if rpkg in {"unittest", "_pytest", "pluggy"}:
                        return f"Forbidden `{rpkg}` import in {rel_file}:{node.lineno}"
                    if rpkg == "pytest" and (alias.name != "pytest" or alias.asname is not None):
                        return f"Forbidden aliased/submodule `pytest` import in {rel_file}:{node.lineno} (use plain `import pytest`)"
            if isinstance(node, ast.ImportFrom):
                mroot = (node.module or "").split(".", 1)[0]
                if mroot in {"unittest", "_pytest", "pytest", "pluggy"}:
                    return f"Forbidden `from {node.module} import ...` in {rel_file}:{node.lineno}"
                if mroot == "sys" and any(alias.name == "modules" for alias in node.names):
                    return f"Forbidden `from sys import modules` in {rel_file}:{node.lineno}"
                if any(alias.name == "*" for alias in node.names):
                    return f"Forbidden wildcard import in {rel_file}:{node.lineno}"
            if isinstance(node, ast.Call):
                is_dyn_imp = (
                    (isinstance(node.func, ast.Name) and node.func.id == "__import__")
                    or (isinstance(node.func, ast.Attribute) and node.func.attr == "import_module")
                )
                if is_dyn_imp and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                    imp_root = node.args[0].value.split(".", 1)[0]
                    if imp_root in {"unittest", "_pytest", "pytest", "pluggy"}:
                        return f"Forbidden dynamic import of `{node.args[0].value}` in {rel_file}:{node.lineno}"
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ExceptHandler)):
                if (node.name or "") == "__test__":
                    return f"Forbidden `__test__` definition in {rel_file}:{node.lineno}"
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if _is_noncanonical_test_fn(node.name):
                        return f"Forbidden non-canonical test function `{node.name}` (must use `test_*` naming) in {rel_file}:{node.lineno}"
                    if node.name.startswith("test_"):
                        if isinstance(node, ast.AsyncFunctionDef):
                            return f"Forbidden async test function `{node.name}` in {rel_file}:{node.lineno}"
                        if node not in tree.body:
                            return f"Forbidden nested/non-top-level test function `{node.name}` in {rel_file}:{node.lineno}"
                        if (
                            node.args.defaults
                            or any(d is not None for d in node.args.kw_defaults)
                            or node.args.vararg is not None
                            or node.args.kwarg is not None
                        ):
                            return (
                                f"Forbidden default argument or *args/**kwargs on test function `{node.name}` in {rel_file}:{node.lineno} "
                                "(use fixtures or @pytest.mark.parametrize instead)"
                            )
                        for dec in node.decorator_list:
                            if not _is_allowed_test_dec(dec):
                                return (
                                    f"Forbidden decorator on `{node.name}` in {rel_file}:{node.lineno} "
                                    "(only `@pytest.mark.parametrize(...)` is permitted on `def test_*`)"
                                )
            if isinstance(node, (ast.Global, ast.Nonlocal)):
                for gname in node.names:
                    if _is_test_sym(gname) or gname == "pytest":
                        return f"Forbidden test/pytest scope declaration `{gname}` in {rel_file}:{node.lineno}"
        top_level_tests = {
            node.name
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        }
        if symbol not in top_level_tests:
            return f"Top-level sync pytest function `{symbol}` not found in AST of {rel_file}"
    else:
        return f"Unknown witness kind: {kind!r}"
    return None


def validate_campaign(
    claims_data: dict,
    tasks_data: dict | None,
    graveyard_data: dict | None,
    repo_root: Path,
    expected_campaign_id: str | None = None,
    *,
    raw_self_claims_touched: object = None,
    derived_self_claims_touched: list[str] | None = None,
    assumptions_data: dict | None = None,
    junctions_data: dict | None = None,
    revisions_data: dict | None = None,
    changelog_data: dict | None = None,
    questions_data: dict | None = None,
) -> tuple[list[str], dict[str, set[str]]]:
    errors: list[str] = []

    if not isinstance(claims_data, dict):
        return ["claims.json root must be a JSON object"], {}
    if tasks_data is not None and not isinstance(tasks_data, dict):
        return ["tasks.json root must be a JSON object"], {}
    if graveyard_data is not None and not isinstance(graveyard_data, dict):
        return ["graveyard.json root must be a JSON object"], {}

    extra_claims_keys = set(claims_data.keys()) - ALLOWED_CLAIMS_TOP_KEYS
    if extra_claims_keys:
        errors.append(f"Disallowed top-level key(s) in claims.json: {sorted(extra_claims_keys)}")
    for req_key in ("campaign_id", "title", "repo_url", "version", "source", "claims"):
        if req_key not in claims_data:
            errors.append(f"Missing top-level key in claims.json: {req_key}")
    if errors:
        return errors, {}

    camp_id = claims_data["campaign_id"]
    if not isinstance(camp_id, str) or not CAMPAIGN_ID_RE.fullmatch(camp_id):
        errors.append(f"Invalid campaign_id in claims.json: {camp_id!r} (must match ^[A-Za-z0-9._-]+$)")
    else:
        try:
            load_campaign.parse_campaign_id(camp_id)
        except ValueError as exc:
            errors.append(str(exc))
        if expected_campaign_id is not None and camp_id != expected_campaign_id:
            errors.append(f"claims.json campaign_id {camp_id!r} does not match directory name {expected_campaign_id!r}")
    if not isinstance(claims_data["title"], str) or not claims_data["title"].strip():
        errors.append("claims.json field `title` must be a non-empty string")

    ver = claims_data["version"]
    if not isinstance(ver, str) or not SEMVER_RE.fullmatch(ver):
        errors.append(f"Invalid semantic version in claims.json: {ver!r} (expected X.Y.Z)")

    if "updated_utc" in claims_data and not is_valid_iso_date(claims_data["updated_utc"]):
        errors.append(
            f"Invalid ISO-8601 date/UTC timestamp (YYYY-MM-DD or YYYY-MM-DDTHH:MMZ) in claims.json updated_utc: {claims_data['updated_utc']!r}"
        )
    if "siphon_cutoff_utc" in claims_data and not is_valid_iso_date(claims_data["siphon_cutoff_utc"], require_time=True):
        errors.append(f"Invalid ISO-8601 UTC timestamp in claims.json siphon_cutoff_utc: {claims_data['siphon_cutoff_utc']!r}")
    for opt_str_k in ("latest_detected_arxiv_id", "revision_status"):
        if opt_str_k in claims_data and (
            not isinstance(claims_data[opt_str_k], str) or not claims_data[opt_str_k].strip()
        ):
            errors.append(f"claims.json optional field `{opt_str_k}` must be a non-empty string")
    if "lead_pdf_anchor" in claims_data:
        lpa = claims_data["lead_pdf_anchor"]
        if not isinstance(lpa, str) or not lpa.startswith("#") or any(ch.isspace() for ch in lpa):
            errors.append(f"claims.json optional field `lead_pdf_anchor` must start with '#' and contain no whitespace: {lpa!r}")
    if "revisions" in claims_data and not isinstance(claims_data["revisions"], list):
        errors.append("claims.json optional field `revisions` must be a list")

    repo_url = claims_data["repo_url"]
    if not is_safe_https_url(repo_url):
        errors.append(f"Invalid https repo_url: {repo_url!r}")
    repo_base = repo_url.rstrip("/") if isinstance(repo_url, str) else ""

    src = claims_data["source"]
    if not isinstance(src, dict):
        errors.append("claims.json field `source` must be an object")
        return errors, {}
    for req_src in ("title", "author", "arxiv_id", "url", "pdf_url"):
        if not isinstance(src.get(req_src), str) or not src[req_src].strip():
            errors.append(f"Missing or empty source.{req_src}")
    if "submitted_utc" in src and not is_valid_iso_date(src["submitted_utc"], require_time=True):
        errors.append(
            f"Invalid ISO-8601 UTC timestamp (YYYY-MM-DDTHH:MM[:SS]Z) in source.submitted_utc: {src['submitted_utc']!r}"
        )
    for url_key in ("url", "pdf_url"):
        if url_key in src and not is_safe_https_url(src[url_key]):
            errors.append(f"Invalid https URL in source.{url_key}: {src[url_key]!r}")

    claims = claims_data.get("claims")
    if not isinstance(claims, list) or not claims:
        errors.append("claims.json field `claims` must be a non-empty list")
        return errors, {}

    raw_siphons = claims_data.get("siphon_sources", [])
    if not isinstance(raw_siphons, list):
        errors.append("claims.json field `siphon_sources` must be a list")
        return errors, {}

    siphons: dict[str, dict] = {}
    self_siphon_count = 0
    for s in raw_siphons:
        if not isinstance(s, dict):
            errors.append("Every siphon_sources entry must be an object")
            continue
        extra_sk = set(s.keys()) - ALLOWED_SIPHON_KEYS
        if extra_sk:
            errors.append(f"Siphon {s.get('id', '?')} contains disallowed key(s): {sorted(extra_sk)}")
        sid = s.get("id")
        if not isinstance(sid, str) or not sid:
            errors.append("Siphon source missing string id")
            continue
        if not ID_RE.fullmatch(sid):
            errors.append(f"Invalid siphon id {sid!r} (must match ^[A-Za-z0-9_-]+$)")
            continue
        if sid in siphons:
            errors.append(f"Duplicate siphon id: {sid}")
        siphons[sid] = s
        for req_s in (
            "name",
            "date",
            "summary",
            "stack",
            "model_provenance",
            "repo_url",
            "license",
            "replay_status",
        ):
            if not isinstance(s.get(req_s), str) or not s[req_s].strip():
                errors.append(f"Siphon {sid} missing required field {req_s}")
        if isinstance(s.get("date"), str) and not is_valid_iso_date(s["date"]):
            errors.append(
                f"Siphon {sid} date must be a valid YYYY-MM-DD or YYYY-MM-DDTHH:MMZ timestamp, got {s['date']!r}"
            )
        if "upstream_unavailable_utc" in s:
            u_ts = s["upstream_unavailable_utc"]
            if not isinstance(u_ts, str) or not is_valid_iso_date(u_ts):
                errors.append(
                    f"Siphon {sid} upstream_unavailable_utc must be a valid YYYY-MM-DD or YYYY-MM-DDTHH:MMZ timestamp, got {u_ts!r}"
                )
            elif s.get("is_self"):
                errors.append(f"Self siphon {sid} must not set upstream_unavailable_utc")
        if not _is_str_list(s.get("claims_touched", [])):
            errors.append(f"Siphon {sid} claims_touched must be a list of strings")
        rurl = s.get("repo_url", "")
        raw_is_self = s.get("is_self", False)
        if not isinstance(raw_is_self, bool):
            errors.append(f"Siphon {sid} is_self must be a boolean, got {raw_is_self!r}")
            is_self = False
        else:
            is_self = raw_is_self
        if not is_safe_https_url(rurl):
            errors.append(f"Siphon {sid} has non-https repo_url: {rurl!r}")
        elif is_self:
            self_siphon_count += 1
            if sid != "S01":
                errors.append(f"Self siphon entry must use literal id 'S01', got {sid!r}")
            if self_siphon_count > 1:
                errors.append(f"Multiple is_self=true siphon sources forbidden ({sid})")
            expected_self_url = f"{repo_base}/tree/v{ver}" if (repo_base and isinstance(ver, str)) else ""
            if expected_self_url and rurl != expected_self_url:
                errors.append(f"Self siphon {sid} repo_url must equal {expected_self_url!r}, got {rurl!r}")
        elif not is_pinned_repo_url(rurl):
            errors.append(
                f"External siphon {sid} repo_url must pin /commit/<40-char-lowercase-sha>, /releases/tag/<tag>, or zenodo.org/records/<digits> (no query/fragment): {rurl!r}"
            )
        else:
            parsed_path = urlparse(rurl).path
            if TAG_PATH_RE.search(parsed_path):
                rc = s.get("resolved_commit")
                if not isinstance(rc, str) or not SHA40_RE.fullmatch(rc):
                    errors.append(
                        f"External siphon {sid} uses a /releases/tag/ URL and MUST supply a 40-char lowercase hex resolved_commit"
                    )
        if "resolved_commit" in s and s["resolved_commit"] is not None:
            if not isinstance(s["resolved_commit"], str) or not SHA40_RE.fullmatch(s["resolved_commit"]):
                errors.append(f"Siphon {sid} resolved_commit must be a 40-char lowercase hex SHA")
            elif not is_self and isinstance(rurl, str):
                m_csha = re.search(r"/commit/([0-9a-f]{40})/?$", urlparse(rurl).path)
                if m_csha and m_csha.group(1) != s["resolved_commit"]:
                    errors.append(
                        f"Siphon {sid} resolved_commit {s['resolved_commit']!r} disagrees with repo_url commit {m_csha.group(1)!r}"
                    )

    if self_siphon_count != 1:
        errors.append(f"Campaign must declare exactly one is_self=true siphon entry (S01), found {self_siphon_count}")
    if raw_self_claims_touched is not None:
        if not isinstance(raw_self_claims_touched, list) or len(raw_self_claims_touched) > 0:
            errors.append(
                f"Raw S01.json must omit claims_touched (derived canonically from audits/*/audit.json so Route A PRs never drift), got {raw_self_claims_touched!r}"
            )

    by_id: dict[str, dict] = {}
    seen_witness_tuples: set[tuple[str, str, str, str]] = set()
    for claim in claims:
        if not isinstance(claim, dict):
            errors.append("Every claims.json `claims` entry must be an object")
            continue
        for req in ("id", "title", "short_label", "location", "statement", "depends_on", "status", "horizon", "evidence", "layer2_review"):
            if req not in claim:
                errors.append(f"Claim {claim.get('id', '?')} missing required field {req}")
        cid_raw = claim.get("id")
        cid = cid_raw if isinstance(cid_raw, str) else repr(cid_raw)
        for req_str in ("id", "title", "short_label", "location", "statement", "status", "horizon"):
            if req_str in claim and (not isinstance(claim[req_str], str) or not claim[req_str].strip()):
                errors.append(f"Claim {cid} field {req_str} must be a non-empty string")
        if not isinstance(cid_raw, str) or not cid_raw:
            continue
        if not ID_RE.fullmatch(cid_raw):
            errors.append(f"Invalid claim id {cid_raw!r} (must match ^[A-Za-z0-9_-]+$)")
        if cid_raw in by_id:
            errors.append(f"Duplicate claim id: {cid_raw}")
        by_id[cid_raw] = claim

        for list_key in ("depends_on", "audit_refs", "siphon_refs", "open_obligations"):
            if list_key in claim and not _is_str_list(claim[list_key]):
                errors.append(f"Claim {cid} field {list_key} must be a list of strings")

        status = claim.get("status")
        if not isinstance(status, str) or status not in VALID_STATUSES:
            errors.append(f"Invalid status on {cid}: {status!r}")

        substatus = claim.get("substatus", "")
        if not isinstance(substatus, str):
            errors.append(f"Claim {cid} substatus must be a string, got {substatus!r}")
        elif substatus and substatus not in VALID_SUBSTATUSES:
            errors.append(f"Invalid substatus on {cid}: {substatus!r} (allowed: {sorted(VALID_SUBSTATUSES)})")
        elif substatus and isinstance(status, str) and status in VALID_STATUS_SUBSTATUS_MAP:
            allowed_subs = VALID_STATUS_SUBSTATUS_MAP[status]
            if substatus not in allowed_subs:
                errors.append(
                    f"Claim {cid} illegal status x substatus pair ({status!r}, {substatus!r}); "
                    f"allowed substatuses for {status!r}: {sorted(allowed_subs)}"
                )

        horizon = claim.get("horizon")
        if not isinstance(horizon, str) or horizon not in VALID_HORIZONS:
            errors.append(f"Invalid horizon on {cid}: {horizon!r} (allowed: {sorted(VALID_HORIZONS)})")

        ev = claim.get("evidence", {})
        if not isinstance(ev, dict):
            errors.append(f"Claim {cid} evidence must be an object")
            ev = {}
        for ek in EVIDENCE_KEYS:
            if not isinstance(ev.get(ek), bool):
                errors.append(f"Claim {cid} evidence.{ek} must be a boolean")

        # Validate Layer 2 manual review record separately from Layer 1 CI
        l2 = claim.get("layer2_review")
        if not isinstance(l2, dict):
            errors.append(f"Claim {cid} layer2_review must be an object")
        else:
            l2_status = l2.get("status")
            if not isinstance(l2_status, str) or l2_status not in VALID_LAYER2_STATUSES:
                errors.append(f"Claim {cid} layer2_review.status invalid: {l2_status!r}")
            spec_status = l2.get("specialist_peer_review")
            if not isinstance(spec_status, str) or spec_status not in VALID_SPECIALIST_STATUSES:
                errors.append(f"Claim {cid} layer2_review.specialist_peer_review invalid: {spec_status!r}")
            if not isinstance(l2.get("rationale"), str) or not l2["rationale"].strip():
                errors.append(f"Claim {cid} layer2_review.rationale must be a non-empty string")
            if l2_status == "maintainer_reviewed":
                if not isinstance(l2.get("reviewer"), str) or not l2["reviewer"].strip():
                    errors.append(f"Claim {cid} maintainer_reviewed layer2_review requires reviewer")
                if not is_valid_iso_date(l2.get("date")):
                    errors.append(
                        f"Claim {cid} maintainer_reviewed layer2_review requires valid YYYY-MM-DD or YYYY-MM-DDTHH:MMZ date"
                    )
            elif l2_status == "pending":
                if l2.get("reviewer") is not None or l2.get("date") is not None:
                    errors.append(f"Claim {cid} pending layer2_review must have null reviewer and date")
            if spec_status == "reviewed":
                if not isinstance(l2.get("specialist_reviewer"), str) or not l2["specialist_reviewer"].strip():
                    errors.append(f"Claim {cid} specialist_peer_review='reviewed' requires specialist_reviewer")
                if not is_valid_iso_date(l2.get("specialist_date")):
                    errors.append(
                        f"Claim {cid} specialist_peer_review='reviewed' requires valid YYYY-MM-DD or YYYY-MM-DDTHH:MMZ specialist_date"
                    )
                if not isinstance(l2.get("specialist_scope"), str) or not l2["specialist_scope"].strip():
                    errors.append(f"Claim {cid} specialist_peer_review='reviewed' requires specialist_scope")
                if not is_safe_https_url(l2.get("specialist_review_url", "")):
                    errors.append(f"Claim {cid} specialist_peer_review='reviewed' requires https specialist_review_url")
            elif spec_status == "pending":
                for skey in ("specialist_reviewer", "specialist_date", "specialist_scope", "specialist_review_url"):
                    if l2.get(skey) is not None:
                        errors.append(f"Claim {cid} pending specialist_peer_review must not set stale {skey}")
            expected_bool = l2_status == "maintainer_reviewed"
            if isinstance(ev.get("maintainer_scope_reviewed"), bool) and ev["maintainer_scope_reviewed"] != expected_bool:
                errors.append(
                    f"Claim {cid} evidence.maintainer_scope_reviewed ({ev['maintainer_scope_reviewed']}) "
                    f"disagrees with layer2_review.status ({l2_status!r})"
                )

        has_layer1 = any(ev.get(k) is True for k in LAYER1_FLAG_TO_KIND)
        audit_refs = claim.get("audit_refs", []) if _is_str_list(claim.get("audit_refs", [])) else []
        if ev.get("lean_checked") is True and not any(r.endswith(".lean") for r in audit_refs):
            errors.append(f"Claim {cid} sets lean_checked=true without a .lean file in audit_refs")

        for ref in audit_refs:
            perr = validate_audit_relative_path(ref, repo_root)
            if perr:
                errors.append(f"Claim {cid} audit_ref error: {perr}")

        # Validate Layer 1 witness records (comment-stripped Lean theorems & AST-parsed pytest tests)
        witnesses = claim.get("layer1_witnesses", [])
        if not isinstance(witnesses, list):
            errors.append(f"Claim {cid} layer1_witnesses must be a list")
            witnesses = []
        witness_kinds_seen: set[str] = set()
        valid_witness_count = 0
        for idx, w in enumerate(witnesses):
            if not isinstance(w, dict):
                errors.append(f"Claim {cid} layer1_witnesses[{idx}] must be an object")
                continue
            extra_wk = set(w.keys()) - ALLOWED_WITNESS_COMPILED_KEYS
            if extra_wk:
                errors.append(f"Claim {cid} layer1_witnesses[{idx}] contains disallowed key(s): {sorted(extra_wk)}")
            wkind = w.get("kind")
            wfile = w.get("file")
            wsym = w.get("symbol")
            wscope = w.get("scope")
            if not isinstance(wkind, str) or wkind not in VALID_WITNESS_KINDS:
                errors.append(f"Claim {cid} layer1_witnesses[{idx}] invalid kind: {wkind!r}")
                continue
            if not isinstance(wfile, str) or not isinstance(wsym, str) or not wsym.strip():
                errors.append(f"Claim {cid} layer1_witnesses[{idx}] requires string file and symbol")
                continue
            if not isinstance(wscope, str) or not wscope.strip():
                errors.append(f"Claim {cid} layer1_witnesses[{idx}] requires non-empty scope")
            wtuple = (cid_raw, wkind, wfile, wsym)
            if wtuple in seen_witness_tuples:
                errors.append(
                    f"Duplicate Layer 1 witness on {cid}: ({wkind}, {wfile}, {wsym})"
                )
            else:
                seen_witness_tuples.add(wtuple)
            if wfile not in audit_refs:
                errors.append(
                    f"Claim {cid} layer1_witnesses[{idx}] file {wfile!r} is not listed in claim audit_refs"
                )
            werr = validate_witness_symbol(wkind, wfile, wsym, repo_root)
            if werr:
                errors.append(f"Claim {cid} layer1_witnesses[{idx}] error: {werr}")
            else:
                witness_kinds_seen.add(wkind)
                valid_witness_count += 1

        if status == "checked_narrow_algebra" and (not has_layer1 or valid_witness_count < 1 or not audit_refs):
            errors.append(
                f"Claim {cid} marked checked_narrow_algebra requires >=1 verified Layer 1 witness and non-empty audit_refs"
            )

        for flag_key, wkind in LAYER1_FLAG_TO_KIND.items():
            if ev.get(flag_key) is True and wkind not in witness_kinds_seen:
                errors.append(
                    f"Claim {cid} sets evidence.{flag_key}=true without a verified {wkind!r} entry in layer1_witnesses"
                )

        for sref in (claim.get("siphon_refs", []) if _is_str_list(claim.get("siphon_refs", [])) else []):
            if sref not in siphons:
                errors.append(f"Unknown siphon_ref {sref} on claim {cid}")

    # Enforce bidirectional symmetry AND exact bidirectional S01-to-Layer-1 parity
    self_siphons = [sid for sid, s in siphons.items() if s.get("is_self") is True]
    for sid, s in siphons.items():
        touched = set(s.get("claims_touched", [])) if _is_str_list(s.get("claims_touched", [])) else set()
        for cid in touched:
            if cid not in by_id:
                errors.append(f"Siphon source {sid} references unknown claim {cid}")
            else:
                claim_srefs = by_id[cid].get("siphon_refs", [])
                if not _is_str_list(claim_srefs) or sid not in claim_srefs:
                    errors.append(f"Asymmetry: {sid}.claims_touched includes {cid}, but {cid}.siphon_refs lacks {sid}")
                if s.get("is_self") is True:
                    ev = by_id[cid].get("evidence")
                    if not isinstance(ev, dict) or not any(ev.get(k) is True for k in LAYER1_FLAG_TO_KIND):
                        errors.append(
                            f"Self siphon {sid} (in_repo_ci_verified) references {cid}, which has no Layer 1 CI check"
                        )
    for cid, claim in by_id.items():
        srefs = claim.get("siphon_refs", []) if _is_str_list(claim.get("siphon_refs", [])) else []
        for sid in srefs:
            s_touched = siphons[sid].get("claims_touched", []) if sid in siphons else []
            if sid in siphons and (not _is_str_list(s_touched) or cid not in s_touched):
                errors.append(f"Asymmetry: {cid}.siphon_refs includes {sid}, but {sid}.claims_touched lacks {cid}")
        ev = claim.get("evidence")
        if self_siphons and isinstance(ev, dict) and any(ev.get(k) is True for k in LAYER1_FLAG_TO_KIND):
            if self_siphons[0] not in srefs:
                errors.append(
                    f"Claim {cid} has Layer 1 CI evidence true, so {self_siphons[0]} must be linked in {cid}.siphon_refs and {self_siphons[0]}.claims_touched"
                )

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

    # Validate published_commentary if present (explicitly separate from Layer 2 signed peer reviews)
    raw_commentary = claims_data.get("published_commentary", [])
    if not isinstance(raw_commentary, list):
        errors.append("claims.json field `published_commentary` must be a list")
        raw_commentary = []
    seen_pc: set[str] = set()
    for pc in raw_commentary:
        if not isinstance(pc, dict):
            errors.append("Every published_commentary entry must be an object")
            continue
        extra_pc = set(pc.keys()) - ALLOWED_COMMENTARY_KEYS
        if extra_pc:
            errors.append(f"published_commentary {pc.get('id', '?')} contains disallowed key(s): {sorted(extra_pc)}")
        pcid = pc.get("id")
        if not isinstance(pcid, str) or not ID_RE.fullmatch(pcid):
            errors.append(f"Invalid published_commentary id: {pcid!r}")
        elif pcid in seen_pc:
            errors.append(f"Duplicate published_commentary id: {pcid}")
        else:
            seen_pc.add(pcid)
        for req_pc in ("id", "author", "affiliation", "title", "venue", "date", "url", "summary"):
            if not isinstance(pc.get(req_pc), str) or not pc[req_pc].strip():
                errors.append(f"published_commentary {pcid!r} missing required field {req_pc}")
        if isinstance(pc.get("date"), str) and not is_valid_iso_date(pc["date"]):
            errors.append(
                f"published_commentary {pcid!r} invalid date (expected YYYY-MM-DD or YYYY-MM-DDTHH:MMZ): {pc['date']!r}"
            )
        if not is_safe_https_url(pc.get("url", "")):
            errors.append(f"published_commentary {pcid!r} non-https url: {pc.get('url')!r}")
        pc_claims = pc.get("claims_touched", [])
        if not _is_str_list(pc_claims):
            errors.append(f"published_commentary {pcid!r} claims_touched must be a list of strings")
        else:
            for cid in pc_claims:
                if cid not in by_id:
                    errors.append(f"published_commentary {pcid!r} references unknown claim {cid!r}")

    # Collect known task IDs and obstruction IDs upfront so audit metadata can be cross-checked
    known_task_ids: set[str] = set()
    if tasks_data is not None and isinstance(tasks_data.get("tasks"), list):
        for t_item in tasks_data["tasks"]:
            if isinstance(t_item, dict) and isinstance(t_item.get("id"), str) and t_item["id"].strip():
                known_task_ids.add(t_item["id"])
    known_obstruction_ids: set[str] = set()
    if graveyard_data is not None and isinstance(graveyard_data.get("entries"), list):
        for g_item in graveyard_data["entries"]:
            if isinstance(g_item, dict) and isinstance(g_item.get("id"), str) and g_item["id"].strip():
                known_obstruction_ids.add(g_item["id"])

    # Collect witness kinds per audit_id from compiled claims so contract_tier can be verified against actual witnesses
    witness_kinds_by_audit: dict[str, set[str]] = {}
    for c_item in claims:
        if isinstance(c_item, dict) and isinstance(c_item.get("layer1_witnesses"), list):
            for w_item in c_item["layer1_witnesses"]:
                if isinstance(w_item, dict):
                    waid = w_item.get("audit_id")
                    wk = w_item.get("kind")
                    if isinstance(waid, str) and isinstance(wk, str):
                        witness_kinds_by_audit.setdefault(waid, set()).add(wk)

    # Validate audit manifests metadata compiled from audits/*/audit.json
    raw_audits = claims_data.get("audits", [])
    if not isinstance(raw_audits, list):
        errors.append("claims_data field `audits` must be a list")
        raw_audits = []
    seen_audits: set[str] = set()
    for a in raw_audits:
        if not isinstance(a, dict):
            errors.append("Every audits entry must be an object")
            continue
        aid = a.get("audit_id")
        if not isinstance(aid, str) or not ID_RE.fullmatch(aid):
            errors.append(f"Invalid audit_id: {aid!r}")
        elif aid in seen_audits:
            errors.append(f"Duplicate audit_id: {aid}")
        else:
            seen_audits.add(aid)
        for req_a in ("title", "summary", "provenance"):
            if not isinstance(a.get(req_a), str) or not a[req_a].strip():
                errors.append(f"Audit {aid!r} missing required non-empty field {req_a}")
        atask = a.get("task_id")
        if atask is not None:
            if not isinstance(atask, str) or not atask.strip():
                errors.append(f"Audit {aid!r} task_id must be null or a non-empty string, got {atask!r}")
            elif tasks_data is not None and atask not in known_task_ids:
                errors.append(f"Audit {aid!r} task_id {atask!r} does not match any known task id")
        if "contract_tier" in a and a["contract_tier"] is not None:
            act = a["contract_tier"]
            if not isinstance(act, str) or act not in VALID_VERIFICATION_CONTRACTS:
                errors.append(
                    f"Audit {aid!r} invalid contract_tier {act!r} "
                    f"(allowed: {sorted(VALID_VERIFICATION_CONTRACTS)})"
                )
            elif isinstance(aid, str):
                wkinds = witness_kinds_by_audit.get(aid, set())
                if act == "lean_proof" and "lean" not in wkinds:
                    errors.append(
                        f"Audit {aid!r} declares contract_tier='lean_proof' without any 'lean' Layer 1 witness (found: {sorted(wkinds)})"
                    )
                elif act == "certified_computation" and not (wkinds & {"symbolic", "numerical"}):
                    errors.append(
                        f"Audit {aid!r} declares contract_tier='certified_computation' without symbolic/numerical Layer 1 witnesses (found: {sorted(wkinds)})"
                    )
                elif act == "reproducible_computation" and not wkinds:
                    errors.append(
                        f"Audit {aid!r} declares contract_tier='reproducible_computation' without any Layer 1 witnesses"
                    )
        if "acknowledges" in a:
            acks = a["acknowledges"]
            if not _is_str_list(acks) or any(not x.strip() for x in acks):
                errors.append(f"Audit {aid!r} acknowledges must be a list of non-empty obstruction ID strings")
            else:
                for gid in acks:
                    if gid not in known_obstruction_ids:
                        errors.append(f"Audit {aid!r} acknowledges unknown obstruction id {gid!r}")
        if not is_valid_iso_date(a.get("date")):
            errors.append(
                f"Audit {aid!r} invalid or future ISO date (YYYY-MM-DD or YYYY-MM-DDTHH:MMZ): {a.get('date')!r}"
            )
        for acid in (a.get("claim_ids", []) if _is_str_list(a.get("claim_ids", [])) else []):
            if acid not in by_id:
                errors.append(f"Audit {aid!r} references unknown claim {acid!r}")
        for af in (a.get("files", []) if _is_str_list(a.get("files", [])) else []):
            perr = validate_audit_relative_path(af, repo_root)
            if perr:
                errors.append(f"Audit {aid!r} file error: {perr}")

    # Validate signed independent specialist reviews (campaigns/<id>/reviews/*.json)
    raw_reviews = claims_data.get("specialist_reviews", [])
    if not isinstance(raw_reviews, list):
        errors.append("claims_data field `specialist_reviews` must be a list")
        raw_reviews = []
    seen_rev: set[str] = set()
    for rev in raw_reviews:
        if not isinstance(rev, dict):
            errors.append("Every specialist_reviews entry must be an object")
            continue
        rid = rev.get("id")
        if not isinstance(rid, str) or not ID_RE.fullmatch(rid):
            errors.append(f"Invalid specialist review id: {rid!r}")
        elif rid in seen_rev:
            errors.append(f"Duplicate specialist review id: {rid}")
        else:
            seen_rev.add(rid)
        rcid = rev.get("claim_id")
        if not isinstance(rcid, str) or rcid not in by_id:
            errors.append(f"Specialist review {rid!r} targets unknown claim {rcid!r}")
        for req_r in ("id", "claim_id", "reviewer", "affiliation", "date", "verdict", "scope", "url", "rationale"):
            if not isinstance(rev.get(req_r), str) or not rev[req_r].strip():
                errors.append(f"Specialist review {rid!r} missing required field {req_r}")
        if rev.get("verdict") not in VALID_REVIEW_VERDICTS:
            errors.append(
                f"Specialist review {rid!r} invalid verdict {rev.get('verdict')!r} "
                f"(allowed: {sorted(VALID_REVIEW_VERDICTS)})"
            )
        if isinstance(rev.get("date"), str) and not is_valid_iso_date(rev["date"]):
            errors.append(f"Specialist review {rid!r} invalid or future ISO date: {rev['date']!r}")
        if not is_safe_https_url(rev.get("url", "")):
            errors.append(f"Specialist review {rid!r} non-https url: {rev.get('url')!r}")

    # Validate tasks data if present
    if tasks_data is not None:
        extra_t_keys = set(tasks_data.keys()) - ALLOWED_TASKS_TOP_KEYS
        if extra_t_keys:
            errors.append(f"Disallowed top-level key(s) in tasks data: {sorted(extra_t_keys)}")
        if tasks_data.get("campaign_id") != camp_id:
            errors.append(
                f"tasks data campaign_id {tasks_data.get('campaign_id')!r} does not match claims data {camp_id!r}"
            )
        if "version" in tasks_data and tasks_data["version"] != ver:
            errors.append(f"tasks data version {tasks_data['version']!r} does not match claims data {ver!r}")
        if "updated_utc" in tasks_data and not is_valid_iso_date(tasks_data["updated_utc"]):
            errors.append(f"Invalid or future ISO updated_utc in tasks data: {tasks_data['updated_utc']!r}")
        if "reservations_source" in tasks_data and not is_safe_https_url(tasks_data["reservations_source"]):
            errors.append(f"Invalid https reservations_source in tasks data: {tasks_data['reservations_source']!r}")
        if "reservations_feed" in tasks_data and tasks_data["reservations_feed"] != "/api/reservations.json":
            errors.append(f"Invalid reservations_feed in tasks data: {tasks_data['reservations_feed']!r}")
        raw_tasks = tasks_data.get("tasks", [])
        if not isinstance(raw_tasks, list):
            errors.append("tasks data field `tasks` must be a list")
            raw_tasks = []
        seen_t: set[str] = set()
        for t in raw_tasks:
            if not isinstance(t, dict):
                errors.append("Every tasks entry must be an object")
                continue
            extra_tk = set(t.keys()) - ALLOWED_TASK_COMPILED_KEYS
            if extra_tk:
                errors.append(f"Task {t.get('id', '?')} contains disallowed key(s): {sorted(extra_tk)}")
            tid_raw = t.get("id")
            tid = tid_raw if isinstance(tid_raw, str) else repr(tid_raw)
            if isinstance(tid_raw, str) and tid_raw:
                if not ID_RE.fullmatch(tid_raw):
                    errors.append(f"Invalid task id {tid_raw!r} (must match ^[A-Za-z0-9_-]+$)")
                if tid_raw in seen_t:
                    errors.append(f"Duplicate task id: {tid_raw}")
                seen_t.add(tid_raw)
            for req_t in (
                "id",
                "claim_id",
                "title",
                "target",
                "acceptance_gate",
                "resolution_gate",
                "gate",
                "kind",
                "difficulty",
                "status",
                "horizon",
                "verification_contract",
            ):
                if not isinstance(t.get(req_t), str) or not t[req_t].strip():
                    errors.append(f"Task {tid} missing required field {req_t}")
            if "known_dead_ends" in t and not _is_str_list(t["known_dead_ends"]):
                errors.append(f"Task {tid} known_dead_ends must be a list of strings")
            if "merged_audits" in t:
                if not _is_str_list(t["merged_audits"]):
                    errors.append(f"Task {tid} merged_audits must be a list of strings")
                else:
                    for ma in t["merged_audits"]:
                        if ma not in seen_audits:
                            errors.append(f"Task {tid} merged_audits references unknown audit {ma!r}")
            if "agent_brief_url" in t:
                abu = t["agent_brief_url"]
                if not isinstance(abu, str) or not re.fullmatch(r"/tasks/\d{3}/[A-Za-z0-9_-]+/agent\.txt", abu):
                    errors.append(f"Task {tid} invalid agent_brief_url: {abu!r}")
            t_claim_id = t.get("claim_id")
            if not isinstance(t_claim_id, str) or t_claim_id not in by_id:
                errors.append(f"Task {tid} targets unknown claim {t_claim_id!r}")
            t_kind = t.get("kind")
            if not isinstance(t_kind, str) or t_kind not in VALID_TASK_KINDS:
                errors.append(f"Task {tid} has invalid kind {t_kind!r}")
            t_diff = t.get("difficulty")
            if not isinstance(t_diff, str) or t_diff not in VALID_TASK_DIFFICULTIES:
                errors.append(f"Task {tid} has invalid difficulty {t_diff!r}")
            tstatus = t.get("status")
            if not isinstance(tstatus, str) or tstatus not in VALID_TASK_STATUSES:
                errors.append(f"Task {tid} has invalid status {tstatus!r}")
            t_horizon = t.get("horizon")
            if not isinstance(t_horizon, str) or t_horizon not in VALID_HORIZONS:
                errors.append(
                    f"Task {tid} has invalid horizon {t_horizon!r} (allowed: {sorted(VALID_HORIZONS)})"
                )
            t_contract = t.get("verification_contract")
            if not isinstance(t_contract, str) or t_contract not in VALID_VERIFICATION_CONTRACTS:
                errors.append(
                    f"Task {tid} has invalid verification_contract {t_contract!r} "
                    f"(allowed: {sorted(VALID_VERIFICATION_CONTRACTS)})"
                )
            if t.get("claimed_by") is not None:
                if tstatus == "open":
                    errors.append(f"Task {tid} has status='open' but sets non-null claimed_by={t['claimed_by']!r}")
                elif not isinstance(t["claimed_by"], str) or not t["claimed_by"].strip():
                    errors.append(f"Task {tid} claimed_by must be null/omitted or a non-empty string")
            if t.get("issue_url") is not None and not is_safe_https_url(t["issue_url"]):
                errors.append(f"Task {tid} has invalid https issue_url: {t['issue_url']!r}")
            if t.get("reviewer") is not None and (not isinstance(t["reviewer"], str) or not t["reviewer"].strip()):
                errors.append(f"Task {tid} reviewer must be null or a non-empty string")

    # Validate graveyard.json if present
    if graveyard_data is not None:
        extra_g_keys = set(graveyard_data.keys()) - ALLOWED_GRAVEYARD_TOP_KEYS
        if extra_g_keys:
            errors.append(f"Disallowed top-level key(s) in graveyard.json: {sorted(extra_g_keys)}")
        if graveyard_data.get("campaign_id") != camp_id:
            errors.append(
                f"graveyard.json campaign_id {graveyard_data.get('campaign_id')!r} does not match claims.json {camp_id!r}"
            )
        if "version" in graveyard_data and graveyard_data["version"] != ver:
            errors.append(f"graveyard.json version {graveyard_data['version']!r} does not match claims.json {ver!r}")
        if "updated_utc" in graveyard_data and not is_valid_iso_date(graveyard_data["updated_utc"]):
            errors.append(
                f"Invalid updated_utc (expected YYYY-MM-DD or YYYY-MM-DDTHH:MMZ) in graveyard.json: {graveyard_data['updated_utc']!r}"
            )
        raw_graves = graveyard_data.get("entries", [])
        if not isinstance(raw_graves, list):
            errors.append("graveyard.json field `entries` must be a list")
            raw_graves = []
        seen_g: set[str] = set()
        for g in raw_graves:
            if not isinstance(g, dict):
                errors.append("Every graveyard.json entry must be an object")
                continue
            extra_gk = set(g.keys()) - ALLOWED_OBSTRUCTION_KEYS
            if extra_gk:
                errors.append(f"Graveyard entry {g.get('id', '?')} contains disallowed key(s): {sorted(extra_gk)}")
            gid_raw = g.get("id")
            gid = gid_raw if isinstance(gid_raw, str) else repr(gid_raw)
            if isinstance(gid_raw, str) and gid_raw:
                if not ID_RE.fullmatch(gid_raw):
                    errors.append(f"Invalid graveyard id {gid_raw!r} (must match ^[A-Za-z0-9_-]+$)")
                if gid_raw in seen_g:
                    errors.append(f"Duplicate graveyard id: {gid_raw}")
                seen_g.add(gid_raw)
            for req_g in ("id", "claim_id", "title", "verdict", "summary", "evidence_ref", "date", "reconsideration_criterion"):
                if not isinstance(g.get(req_g), str) or not g[req_g].strip():
                    errors.append(f"Graveyard entry {gid} missing required field {req_g}")
            if "category" in g:
                gcat = g.get("category")
                if not isinstance(gcat, str) or gcat not in VALID_OBSTRUCTION_CATEGORIES:
                    errors.append(
                        f"Graveyard entry {gid} invalid category {gcat!r} (allowed: {sorted(VALID_OBSTRUCTION_CATEGORIES)})"
                    )
            if isinstance(g.get("date"), str) and not is_valid_iso_date(g["date"]):
                errors.append(
                    f"Graveyard entry {gid} date must be a valid YYYY-MM-DD or YYYY-MM-DDTHH:MMZ date, got {g['date']!r}"
                )
            g_claim_id = g.get("claim_id")
            if not isinstance(g_claim_id, str) or g_claim_id not in by_id:
                errors.append(f"Graveyard entry {gid} targets unknown claim {g_claim_id!r}")
            eref = g.get("evidence_ref", "")
            if isinstance(eref, str) and eref:
                if eref.startswith("http://") or eref.startswith("https://") or ":" in eref:
                    if not is_safe_https_url(eref):
                        errors.append(f"Graveyard entry {gid} has non-https evidence_ref URL: {eref!r}")
                else:
                    perr = validate_audit_relative_path(eref, repo_root)
                    if perr:
                        errors.append(f"Graveyard entry {gid} evidence_ref error: {perr}")

    # Validate synthesis layers (optional per campaign; fail-closed when present)
    audits_by_id: dict[str, dict] = {
        a["audit_id"]: a for a in raw_audits if isinstance(a, dict) and isinstance(a.get("audit_id"), str)
    }
    assumptions_by_id: dict[str, dict] = {}
    if assumptions_data is not None:
        raw_assumptions = assumptions_data.get("assumptions", [])
        if not isinstance(raw_assumptions, list):
            errors.append("assumptions_data field `assumptions` must be a list")
            raw_assumptions = []
        for a_item in raw_assumptions:
            if not isinstance(a_item, dict):
                errors.append("Every assumption entry must be an object")
                continue
            extra_ak = set(a_item.keys()) - load_campaign.ALLOWED_ASSUMPTION_KEYS
            if extra_ak:
                errors.append(f"Assumption {a_item.get('id', '?')} contains disallowed key(s): {sorted(extra_ak)}")
            aid_raw = a_item.get("id")
            if not isinstance(aid_raw, str) or not re.fullmatch(r"^A\d{2,}$", aid_raw):
                errors.append(f"Invalid assumption id {aid_raw!r} (must match ^A\\d{{2,}}$)")
                continue
            if aid_raw in assumptions_by_id:
                errors.append(f"Duplicate assumption id: {aid_raw}")
            assumptions_by_id[aid_raw] = a_item
            for req_a in ("title", "statement", "status"):
                if not isinstance(a_item.get(req_a), str) or not a_item[req_a].strip():
                    errors.append(f"Assumption {aid_raw} missing required field {req_a}")
            astat = a_item.get("status")
            if not isinstance(astat, str) or astat not in VALID_ASSUMPTION_STATUSES:
                errors.append(
                    f"Assumption {aid_raw} invalid status {astat!r} (allowed: {sorted(VALID_ASSUMPTION_STATUSES)})"
                )
            pa = a_item.get("paper_anchors")
            if not load_campaign.valid_anchor_keys(pa):
                errors.append(f"Assumption {aid_raw} paper_anchors must include v1 and v2 and use only numbered version keys")
            else:
                for pv in pa:
                    if not isinstance(pa.get(pv), str) or not pa[pv].strip():
                        errors.append(f"Assumption {aid_raw} paper_anchors.{pv} must be a non-empty string")
            req_claims = a_item.get("required_by_claims", [])
            disp_claims = a_item.get("disputed_in_claims")
            if astat == "refuted_in_general":
                if not isinstance(req_claims, list) or len(req_claims) != 0:
                    errors.append(
                        f"Assumption {aid_raw} has status='refuted_in_general' and must have required_by_claims == []"
                    )
                if not _is_str_list(disp_claims) or not disp_claims:
                    errors.append(
                        f"Assumption {aid_raw} has status='refuted_in_general' and must declare non-empty disputed_in_claims"
                    )
                else:
                    if len(set(disp_claims)) != len(disp_claims):
                        errors.append(f"Assumption {aid_raw} disputed_in_claims contains duplicate claim IDs")
                    for dc in disp_claims:
                        if dc not in by_id:
                            errors.append(f"Assumption {aid_raw} disputed_in_claims references unknown claim {dc!r}")
            else:
                if not _is_str_list(req_claims) or not req_claims:
                    errors.append(f"Assumption {aid_raw} required_by_claims must be a non-empty list of claim IDs")
                else:
                    if len(set(req_claims)) != len(req_claims):
                        errors.append(f"Assumption {aid_raw} required_by_claims contains duplicate claim IDs")
                    for rc in req_claims:
                        if rc not in by_id:
                            errors.append(f"Assumption {aid_raw} required_by_claims references unknown claim {rc!r}")
                if disp_claims is not None:
                    if not _is_str_list(disp_claims):
                        errors.append(f"Assumption {aid_raw} disputed_in_claims must be a list of claim IDs")
                    else:
                        if len(set(disp_claims)) != len(disp_claims):
                            errors.append(f"Assumption {aid_raw} disputed_in_claims contains duplicate claim IDs")
                        for dc in disp_claims:
                            if dc not in by_id:
                                errors.append(f"Assumption {aid_raw} disputed_in_claims references unknown claim {dc!r}")
            tb = a_item.get("tested_by")
            if not isinstance(tb, dict) or set(tb.keys()) != {"audits", "siphons", "commentaries"}:
                errors.append(f"Assumption {aid_raw} tested_by must have exact keys ['audits', 'siphons', 'commentaries']")
            else:
                for t_aid in (tb.get("audits", []) if _is_str_list(tb.get("audits", [])) else []):
                    if t_aid not in seen_audits:
                        errors.append(f"Assumption {aid_raw} tested_by.audits references unknown audit {t_aid!r}")
                for t_sid in (tb.get("siphons", []) if _is_str_list(tb.get("siphons", [])) else []):
                    if t_sid not in siphons:
                        errors.append(f"Assumption {aid_raw} tested_by.siphons references unknown siphon {t_sid!r}")
                for t_pid in (tb.get("commentaries", []) if _is_str_list(tb.get("commentaries", [])) else []):
                    if t_pid not in seen_pc:
                        errors.append(f"Assumption {aid_raw} tested_by.commentaries references unknown commentary {t_pid!r}")
            for g_ref in (a_item.get("obstruction_refs", []) if _is_str_list(a_item.get("obstruction_refs", [])) else []):
                if g_ref not in known_obstruction_ids:
                    errors.append(f"Assumption {aid_raw} obstruction_refs references unknown obstruction {g_ref!r}")
            for t_ref in (a_item.get("task_refs", []) if _is_str_list(a_item.get("task_refs", [])) else []):
                if t_ref not in known_task_ids:
                    errors.append(f"Assumption {aid_raw} task_refs references unknown task {t_ref!r}")

    # Validate claim resolution_routes DNF invariants against assumptions_by_id
    for cid, claim in by_id.items():
        if "resolution_routes" not in claim:
            continue
        routes = claim.get("resolution_routes")
        if not isinstance(routes, list):
            errors.append(f"Claim {cid} resolution_routes must be a list")
            continue
        for r_idx, route in enumerate(routes):
            if not isinstance(route, dict) or set(route.keys()) != {"label", "requires"}:
                errors.append(f"Claim {cid} resolution_routes[{r_idx}] must be an object with exact keys ['label', 'requires']")
                continue
            if not isinstance(route.get("label"), str) or not route["label"].strip():
                errors.append(f"Claim {cid} resolution_routes[{r_idx}].label must be a non-empty string")
            reqs = route.get("requires")
            if not _is_str_list(reqs) or not reqs:
                errors.append(f"Claim {cid} resolution_routes[{r_idx}].requires must be a non-empty list of assumption IDs")
                continue
            for aid in reqs:
                if aid not in assumptions_by_id:
                    errors.append(f"Claim {cid} resolution_routes[{r_idx}] references unknown assumption {aid!r}")
                    continue
                a_rec = assumptions_by_id[aid]
                if a_rec.get("status") == "refuted_in_general":
                    errors.append(
                        f"Claim {cid} resolution_routes[{r_idx}] forbids refuted_in_general assumption {aid!r}"
                    )
                if cid not in a_rec.get("required_by_claims", []):
                    errors.append(
                        f"Asymmetry: Claim {cid} resolution_routes references {aid}, "
                        f"but {aid}.required_by_claims lacks {cid}"
                    )

    # Validate cross-repository research junctions (strict anti-slop invariants)
    seen_junctions: set[str] = set()
    if junctions_data is not None:
        raw_junctions = junctions_data.get("junctions", [])
        if not isinstance(raw_junctions, list):
            errors.append("junctions_data field `junctions` must be a list")
            raw_junctions = []
        for j_item in raw_junctions:
            if not isinstance(j_item, dict):
                errors.append("Every junction entry must be an object")
                continue
            extra_jk = set(j_item.keys()) - load_campaign.ALLOWED_JUNCTION_KEYS
            if extra_jk:
                errors.append(f"Junction {j_item.get('id', '?')} contains disallowed key(s): {sorted(extra_jk)}")
            jid = j_item.get("id")
            if not isinstance(jid, str) or not re.fullmatch(r"^J\d{2,}$", jid):
                errors.append(f"Invalid junction id {jid!r} (must match ^J\\d{{2,}}$)")
                continue
            if jid in seen_junctions:
                errors.append(f"Duplicate junction id: {jid}")
            seen_junctions.add(jid)
            jtype = j_item.get("junction_type")
            if not isinstance(jtype, str) or jtype not in VALID_JUNCTION_TYPES:
                errors.append(f"Junction {jid} invalid junction_type {jtype!r}")
            jstat = j_item.get("status")
            if not isinstance(jstat, str) or jstat not in VALID_JUNCTION_STATUSES:
                errors.append(f"Junction {jid} invalid status {jstat!r}")
            for req_js in ("title", "synthesis_statement", "what_becomes_possible"):
                if not isinstance(j_item.get(req_js), str) or not j_item[req_js].strip():
                    errors.append(f"Junction {jid} missing required non-empty field {req_js}")
            j_claims = j_item.get("claims_linked", [])
            if not _is_str_list(j_claims) or not j_claims:
                errors.append(f"Junction {jid} claims_linked must be a non-empty list")
            else:
                for jc in j_claims:
                    if jc not in by_id:
                        errors.append(f"Junction {jid} claims_linked references unknown claim {jc!r}")
            j_assumps = j_item.get("assumptions_linked", [])
            if not _is_str_list(j_assumps) or not j_assumps:
                errors.append(f"Junction {jid} assumptions_linked must be a non-empty list")
            else:
                for ja in j_assumps:
                    if ja not in assumptions_by_id:
                        errors.append(f"Junction {jid} assumptions_linked references unknown assumption {ja!r}")
            srcs = j_item.get("sources")
            if not isinstance(srcs, list) or len(srcs) < 2:
                errors.append(f"Junction {jid} must compose at least 2 distinct sources (got {len(srcs) if isinstance(srcs, list) else type(srcs).__name__})")
            else:
                seen_src_pairs: set[tuple[str, str]] = set()
                for s_idx, src_obj in enumerate(srcs):
                    if not isinstance(src_obj, dict):
                        errors.append(f"Junction {jid} sources[{s_idx}] must be an object")
                        continue
                    extra_sk = set(src_obj.keys()) - load_campaign.ALLOWED_JUNCTION_SOURCE_KEYS
                    if extra_sk:
                        errors.append(f"Junction {jid} sources[{s_idx}] contains disallowed key(s): {sorted(extra_sk)}")
                    skind = src_obj.get("kind")
                    sid_ref = src_obj.get("id")
                    srole = src_obj.get("role")
                    srel = src_obj.get("relationship")
                    sanchor = src_obj.get("result_anchor")
                    if skind not in VALID_JUNCTION_SOURCE_KINDS:
                        errors.append(f"Junction {jid} sources[{s_idx}] invalid kind {skind!r}")
                        continue
                    if not isinstance(sid_ref, str) or not sid_ref.strip() or not isinstance(srole, str) or not srole.strip():
                        errors.append(f"Junction {jid} sources[{s_idx}] requires non-empty id and role")
                        continue
                    if not isinstance(srel, str) or srel not in VALID_JUNCTION_SOURCE_RELATIONSHIPS:
                        errors.append(
                            f"Junction {jid} sources[{s_idx}] invalid relationship {srel!r} "
                            f"(allowed: {sorted(VALID_JUNCTION_SOURCE_RELATIONSHIPS)})"
                        )
                    if not isinstance(sanchor, str) or not sanchor.strip():
                        errors.append(f"Junction {jid} sources[{s_idx}] requires non-empty result_anchor")
                    if (skind, sid_ref) in seen_src_pairs:
                        errors.append(f"Junction {jid} lists duplicate source ({skind}, {sid_ref})")
                    seen_src_pairs.add((skind, sid_ref))
                    if skind == "audit" and sid_ref not in seen_audits:
                        errors.append(f"Junction {jid} references unknown audit source {sid_ref!r}")
                    elif skind == "siphon" and sid_ref not in siphons:
                        errors.append(f"Junction {jid} references unknown siphon source {sid_ref!r}")
                    elif skind == "commentary" and sid_ref not in seen_pc:
                        errors.append(f"Junction {jid} references unknown commentary source {sid_ref!r}")
                if len(seen_src_pairs) < 2:
                    errors.append(f"Junction {jid} must span at least 2 distinct validated sources")
            ttid = j_item.get("target_task_id")
            if jstat == "open_synthesis_target":
                if not isinstance(ttid, str) or ttid not in known_task_ids:
                    errors.append(
                        f"Junction {jid} with status='open_synthesis_target' requires valid target_task_id, got {ttid!r}"
                    )
            elif ttid is not None:
                if not isinstance(ttid, str) or ttid not in known_task_ids:
                    errors.append(f"Junction {jid} target_task_id references unknown task {ttid!r}")
            sec_tids = j_item.get("secondary_task_ids", [])
            if "secondary_task_ids" in j_item:
                if not _is_str_list(sec_tids):
                    errors.append(f"Junction {jid} secondary_task_ids must be a list of task IDs")
                else:
                    for stid in sec_tids:
                        if stid not in known_task_ids:
                            errors.append(f"Junction {jid} secondary_task_ids references unknown task {stid!r}")
                        elif stid == ttid:
                            errors.append(f"Junction {jid} secondary_task_ids duplicates target_task_id {stid!r}")

    # Adjacent diffs share the same source, date and scientific anchor.
    # Historical dispositions can differ from the current claim.
    latest = claims_data.get("latest_detected_arxiv_id")
    revision_status = claims_data.get("revision_status")
    if revisions_data and revisions_data.get("revisions") and not latest:
        errors.append("Revision history requires latest_detected_arxiv_id")
    if isinstance(revision_status, str) and revision_status.endswith(("_detected", "_triage_in_progress")):
        # During intake, a detected paper may be newer than the last completed diff.
        rows = revisions_data.get("revisions", []) if revisions_data else []
        if isinstance(rows, list) and rows and isinstance(rows[-1], dict):
            latest = rows[-1].get("to_arxiv_id")
        else:
            latest = src.get("arxiv_id")
    latest_tag = re.search(r"v[1-9][0-9]*$", latest) if isinstance(latest, str) else None
    if latest and not latest_tag:
        errors.append("latest_detected_arxiv_id must identify a numbered arXiv revision")
    if latest_tag:
        for cid, claim in by_id.items():
            if claim.get("paper_version") != f"arXiv:{latest}":
                errors.append(f"Claim {cid} paper_version must be arXiv:{latest}")
        for aid, assumption in assumptions_by_id.items():
            anchors = assumption.get("paper_anchors")
            if isinstance(anchors, dict) and latest_tag.group() not in anchors:
                errors.append(f"Assumption {aid} has no anchor for {latest_tag.group()}")

    # Validate revisions/*.json (1:1 exhaustive claim diff coverage)
    if revisions_data is not None:
        raw_revs = revisions_data.get("revisions", [])
        if not isinstance(raw_revs, list):
            errors.append("revisions_data field `revisions` must be a list")
            raw_revs = []
        prior_id = src.get("arxiv_id")
        prior_date = src.get("submitted_utc")
        prior_anchors: dict[str, str] = {}
        seen_rev_ids: set[str] = set()
        for rv in raw_revs:
            if not isinstance(rv, dict):
                errors.append("Every revision diff entry must be an object")
                continue
            rvid = rv.get("id")
            if not isinstance(rvid, str) or not rvid.strip():
                errors.append("Revision diff missing string id")
                continue
            if rvid in seen_rev_ids:
                errors.append(f"Duplicate revision diff id: {rvid}")
            seen_rev_ids.add(rvid)
            for dt_k in ("from_date_utc", "to_date_utc"):
                if not is_valid_iso_date(rv.get(dt_k), require_time=True):
                    errors.append(f"Revision {rvid} {dt_k} must be a valid ISO-8601 UTC timestamp, got {rv.get(dt_k)!r}")
            source_id, target_id = rv.get("from_arxiv_id"), rv.get("to_arxiv_id")
            version = re.fullmatch(r"(.+)v([1-9][0-9]*)", str(source_id))
            if source_id != prior_id or (prior_date and rv.get("from_date_utc") != prior_date):
                errors.append(f"Revision {rvid} does not continue from {prior_id} at {prior_date}")
            if not version:
                errors.append(f"Revision {rvid} invalid from_arxiv_id {source_id!r}")
            else:
                n = int(version.group(2))
                if rvid != f"v{n}-to-v{n+1}" or target_id != f"{version.group(1)}v{n+1}":
                    errors.append(f"Revision {rvid} must compare consecutive versions of one paper")
            if all(is_valid_iso_date(rv.get(k), require_time=True) for k in ("from_date_utc", "to_date_utc")):
                if datetime.datetime.fromisoformat(rv["to_date_utc"]) <= datetime.datetime.fromisoformat(rv["from_date_utc"]):
                    errors.append(f"Revision {rvid} timestamps must increase")
            prior_id, prior_date = target_id, rv.get("to_date_utc")
            rv_claims = rv.get("claims")
            if not isinstance(rv_claims, list):
                errors.append(f"Revision {rvid} claims must be a list")
                continue
            covered_cids: list[str] = []
            for r_idx, rc_obj in enumerate(rv_claims):
                if not isinstance(rc_obj, dict):
                    errors.append(f"Revision {rvid} claims[{r_idx}] must be an object")
                    continue
                rcid = rc_obj.get("claim_id")
                if not isinstance(rcid, str) or rcid not in by_id:
                    errors.append(f"Revision {rvid} claims[{r_idx}] references unknown claim {rcid!r}")
                    continue
                covered_cids.append(rcid)
                rdisp = rc_obj.get("disposition")
                if rdisp not in VALID_REVISION_DISPOSITIONS:
                    errors.append(f"Revision {rvid} claim {rcid} invalid disposition {rdisp!r}")
                if rcid in prior_anchors and rc_obj.get("from_anchor") != prior_anchors[rcid]:
                    errors.append(f"Revision {rvid} claim {rcid} from_anchor disagrees with the preceding to_anchor")
                prior_anchors[rcid] = rc_obj.get("to_anchor", "")
                if latest_tag and target_id == latest:
                    if by_id[rcid].get("revision_disposition") != rdisp:
                        errors.append(f"Revision {rvid} claim {rcid} disposition differs from the current claim")
                    if by_id[rcid].get("location") != f"{latest_tag.group()} {prior_anchors[rcid]}":
                        errors.append(f"Revision {rvid} claim {rcid} to_anchor differs from its current location")
                seen_claim_audits: set[str] = set()
                for bucket_k in ("carried_forward_audits", "prior_only_audits", "new_audits"):
                    alist = rc_obj.get(bucket_k, [])
                    if not _is_str_list(alist):
                        errors.append(f"Revision {rvid} claim {rcid} {bucket_k} must be a list of audit IDs")
                        continue
                    for a_ref in alist:
                        if a_ref not in audits_by_id:
                            errors.append(f"Revision {rvid} claim {rcid} {bucket_k} references unknown audit {a_ref!r}")
                            continue
                        if a_ref in seen_claim_audits:
                            errors.append(f"Revision {rvid} claim {rcid} lists audit {a_ref!r} in multiple buckets")
                        seen_claim_audits.add(a_ref)
                        if rcid not in audits_by_id[a_ref].get("claim_ids", []):
                            errors.append(
                                f"Revision {rvid} claim {rcid} {bucket_k} audit {a_ref!r} does not target {rcid}"
                            )
            if len(covered_cids) != len(set(covered_cids)):
                errors.append(f"Revision {rvid} contains duplicate claim_id entries")
            missing_rc = sorted(set(by_id.keys()) - set(covered_cids))
            if missing_rc:
                errors.append(f"Revision {rvid} must cover all campaign claims 1:1; missing: {missing_rc}")

        if latest and prior_id != latest:
            errors.append(f"Revision history ends at {prior_id}, expected {latest}")

    # Validate changelog.json (reverse-chronological ISO UTC epistemic transitions)
    if changelog_data is not None:
        raw_cl = changelog_data.get("entries", [])
        if not isinstance(raw_cl, list):
            errors.append("changelog_data field `entries` must be a list")
            raw_cl = []
        valid_cl_refs = (
            seen_audits
            | set(siphons.keys())
            | seen_pc
            | known_obstruction_ids
            | seen_junctions
            | known_task_ids
            | {"v2", "2611.34924v2", "v3", "2611.34924v3", "v4", "2611.34924v4", "v5", "2611.34924v5"}
        )
        seen_eids: set[str] = set()
        prev_ts: str | None = None
        for idx_e, ent in enumerate(raw_cl):
            if not isinstance(ent, dict):
                errors.append(f"Changelog entry[{idx_e}] must be an object")
                continue
            eid = ent.get("id")
            if not isinstance(eid, str) or not re.fullmatch(r"^E\d{2,}$", eid):
                errors.append(f"Invalid changelog entry id {eid!r} (must match ^E\\d{{2,}}$)")
                continue
            if eid in seen_eids:
                errors.append(f"Duplicate changelog entry id: {eid}")
            seen_eids.add(eid)
            dts = ent.get("date_utc")
            if not is_valid_iso_date(dts, require_time=True):
                errors.append(
                    f"Changelog entry {eid} date_utc must be a valid non-future YYYY-MM-DDTHH:MM[:SS]Z timestamp, got {dts!r}"
                )
            else:
                if prev_ts is not None and dts > prev_ts:
                    errors.append(
                        f"Changelog entries must be reverse-chronological: {eid} ({dts}) appears after older entry ({prev_ts})"
                    )
                prev_ts = dts
            ttype = ent.get("transition_type")
            if ttype not in VALID_TRANSITION_TYPES:
                errors.append(f"Changelog entry {eid} invalid transition_type {ttype!r}")
            hl = ent.get("headline", "")
            if not isinstance(hl, str) or not hl.strip() or len(hl) > 110:
                errors.append(f"Changelog entry {eid} headline must be 1..110 chars (got {len(hl) if isinstance(hl, str) else type(hl).__name__})")
            for ec in (ent.get("claims", []) if _is_str_list(ent.get("claims", [])) else []):
                if ec not in by_id:
                    errors.append(f"Changelog entry {eid} references unknown claim {ec!r}")
            for ea in (ent.get("assumptions", []) if _is_str_list(ent.get("assumptions", [])) else []):
                if ea not in assumptions_by_id:
                    errors.append(f"Changelog entry {eid} references unknown assumption {ea!r}")
            erefs = ent.get("refs", [])
            if not _is_str_list(erefs) or not erefs:
                errors.append(f"Changelog entry {eid} refs must be a non-empty list")
            else:
                for er in erefs:
                    if er not in valid_cl_refs:
                        errors.append(f"Changelog entry {eid} references unknown ref {er!r}")

    # Validate specialist review question packets (questions/Q*.json)
    if questions_data is not None:
        raw_qs = questions_data.get("questions", [])
        if not isinstance(raw_qs, list):
            errors.append("questions_data field `questions` must be a list")
            raw_qs = []
        seen_qids: set[str] = set()
        for q_item in raw_qs:
            if not isinstance(q_item, dict):
                errors.append("Every question entry must be an object")
                continue
            qid = q_item.get("id")
            if not isinstance(qid, str) or not re.fullmatch(r"^Q\d{2,}$", qid):
                errors.append(f"Invalid question id {qid!r} (must match ^Q\\d{{2,}}$)")
                continue
            if qid in seen_qids:
                errors.append(f"Duplicate question id: {qid}")
            seen_qids.add(qid)
            if latest_tag and not str(q_item.get("anchors", "")).startswith(latest_tag.group() + " "):
                errors.append(f"Question {qid} must reference current paper {latest_tag.group()} first")
            for qc in (q_item.get("claim_ids", []) if _is_str_list(q_item.get("claim_ids", [])) else []):
                if qc not in by_id:
                    errors.append(f"Question {qid} claim_ids references unknown claim {qc!r}")
            for qa in (q_item.get("assumption_ids", []) if _is_str_list(q_item.get("assumption_ids", [])) else []):
                if qa not in assumptions_by_id:
                    errors.append(f"Question {qid} assumption_ids references unknown assumption {qa!r}")
            for qaud in (q_item.get("audit_refs", []) if _is_str_list(q_item.get("audit_refs", [])) else []):
                if qaud not in seen_audits:
                    errors.append(f"Question {qid} audit_refs references unknown audit {qaud!r}")
            for qsc in (q_item.get("siphon_or_commentary_refs", []) if _is_str_list(q_item.get("siphon_or_commentary_refs", [])) else []):
                if qsc not in siphons and qsc not in seen_pc:
                    errors.append(f"Question {qid} siphon_or_commentary_refs references unknown id {qsc!r}")
            ci = q_item.get("competing_interpretations", [])
            if not isinstance(ci, list) or len(ci) != 2:
                errors.append(f"Question {qid} competing_interpretations must contain exactly 2 items")
            else:
                stances = {c_obj.get("stance") for c_obj in ci if isinstance(c_obj, dict)}
                if stances != VALID_QUESTION_STANCES:
                    errors.append(
                        f"Question {qid} competing_interpretations must contain both 'paper_reading' and 'audit_concern', got {sorted(map(str, stances))}"
                    )

    # Compute transitive upstream risk/gap ancestors for every claim
    upstream_issues: dict[str, set[str]] = {}
    for cid in by_id:
        issues: set[str] = set()
        raw_deps = by_id[cid].get("depends_on", [])
        stack = list(raw_deps) if _is_str_list(raw_deps) else []
        seen: set[str] = set()
        while stack:
            anc = stack.pop()
            if not isinstance(anc, str) or anc in seen or anc not in by_id:
                continue
            seen.add(anc)
            anc_st = by_id[anc].get("status")
            if isinstance(anc_st, str) and anc_st in PROPAGATING_STATUSES:
                issues.add(f"{anc}({anc_st})")
            anc_deps = by_id[anc].get("depends_on", [])
            if _is_str_list(anc_deps):
                stack.extend(anc_deps)
        upstream_issues[cid] = issues

    return errors, upstream_issues


def format_report(data: dict, upstream_issues: dict[str, set[str]]) -> str:
    lines = [
        f"# {data['title']}",
        "",
        f"Source: {data['source']['author']}, *{data['source']['title']}* (`arXiv:{data['source']['arxiv_id']}`)",
        "",
        "| ID | Status | Layer 1 CI (L / S / N) | Layer 2 Scope | Siphon | Upstream Flags | Claim |",
        "| :--- | :--- | :---: | :--- | :---: | :--- | :--- |",
    ]
    for c in data["claims"]:
        ev = c["evidence"]
        ev_str = " / ".join("Y" if ev[k] else "-" for k in ("lean_checked", "symbolic_checked", "numerical_tested"))
        l2 = c.get("layer2_review", {})
        l2_str = f"{l2.get('status', 'pending')} ({l2.get('specialist_peer_review', 'pending')} spec.)"
        siph = ", ".join(c.get("siphon_refs", [])) or "-"
        up = ", ".join(sorted(upstream_issues[c["id"]])) or "none"
        lines.append(f"| `{c['id']}` | `{c['status']}` | `{ev_str}` | `{l2_str}` | `{siph}` | {up} | {c['title']} |")
    return "\n".join(lines)


def _require_regular_repo_entry(path: Path, repo_root: Path, *, expect_dir: bool = False) -> Path:
    """Reject any symlink component inside `repo_root` and require a regular in-repo file or directory."""
    repo_real = repo_root.resolve()
    rel = path.relative_to(repo_real)
    cur = repo_real
    for seg in rel.parts:
        cur = cur / seg
        if cur.is_symlink():
            raise ValueError(f"Forbidden symlink in campaign path: {cur.relative_to(repo_real).as_posix()}")
    resolved = path.resolve()
    if not resolved.is_relative_to(repo_real):
        raise ValueError(f"Campaign path escapes repository root: {path}")
    if expect_dir:
        if not resolved.is_dir():
            raise ValueError(f"Expected regular directory at {rel.as_posix()}")
    else:
        if not resolved.is_file():
            raise ValueError(f"Expected regular file at {rel.as_posix()}")
    return resolved


def validate_tracked_tree(repo_root: Path) -> list[str]:
    """Fail closed on hidden-diff primitives, symlinks, submodules, case collisions, non-UTF-8 blobs, bidi Trojan Source, and tracked/untracked Cloudflare worker configs."""
    errors: list[str] = []
    # Scan repository entries unconditionally (even without .git) for forbidden Cloudflare server-side markers
    for dirpath, dirnames, filenames in os.walk(repo_root, followlinks=False):
        dp = Path(dirpath)
        keep_dirs: list[str] = []
        for d in sorted(dirnames):
            if d in {".git", ".venv", ".lake"}:
                continue
            rel_d = (dp / d).relative_to(repo_root).as_posix()
            if d.lower() in CLOUDFLARE_FORBIDDEN_NAMES:
                errors.append(f"Forbidden Cloudflare Pages Functions/Worker/Redirects/Wrangler directory: {rel_d!r}")
                continue
            keep_dirs.append(d)
        dirnames[:] = keep_dirs
        for fn in sorted(filenames):
            if fn.lower() in CLOUDFLARE_FORBIDDEN_NAMES:
                rel_f = (dp / fn).relative_to(repo_root).as_posix()
                errors.append(f"Forbidden Cloudflare Pages Functions/Worker/Redirects/Wrangler file: {rel_f!r}")
    if not (repo_root / ".git").exists():
        return errors
    git_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    proc = subprocess.run(
        ["git", "-C", str(repo_root), "ls-files", "-s", "-z"],
        capture_output=True,
        check=False,
        env=git_env,
    )
    if proc.returncode != 0:
        return [f"Failed to enumerate git-tracked files: {proc.stderr.decode('utf-8', errors='replace').strip()}"]
    seen_lc: dict[str, str] = {}
    seen_dirs_lc: dict[str, str] = {}
    for rec in proc.stdout.split(b"\0"):
        if not rec:
            continue
        meta_b, sep, path_b = rec.partition(b"\t")
        if not sep:
            continue
        mode = meta_b.split(b" ", 1)[0].decode("ascii", errors="replace")
        rel = path_b.decode("utf-8", errors="surrogateescape")
        if mode in {"160000", "120000"}:
            errors.append(f"Forbidden git mode {mode} on tracked path: {rel!r}")
            continue
        rel_lc = rel.lower()
        if rel_lc in seen_lc:
            errors.append(f"Case-colliding tracked paths forbidden: {seen_lc[rel_lc]!r} vs {rel!r}")
        elif rel_lc in seen_dirs_lc:
            errors.append(f"Case-colliding tracked file/directory forbidden: {seen_dirs_lc[rel_lc]!r} vs {rel!r}")
        else:
            seen_lc[rel_lc] = rel
        raw_parts = rel.split("/")
        for depth in range(1, len(raw_parts)):
            dprefix = "/".join(raw_parts[:depth])
            dprefix_lc = dprefix.lower()
            if dprefix_lc in seen_dirs_lc and seen_dirs_lc[dprefix_lc] != dprefix:
                errors.append(f"Case-colliding tracked directories forbidden: {seen_dirs_lc[dprefix_lc]!r} vs {dprefix!r}")
            elif dprefix_lc in seen_lc:
                errors.append(f"Case-colliding tracked directory/file forbidden: {dprefix!r} vs {seen_lc[dprefix_lc]!r}")
            else:
                seen_dirs_lc[dprefix_lc] = dprefix
        segs_lc = [seg.lower() for seg in rel.split("/") if seg]
        if any(seg in {".gitattributes", ".gitmodules"} for seg in segs_lc):
            errors.append(f"Forbidden tracked git config file: {rel!r}")
        if any(seg in CLOUDFLARE_FORBIDDEN_NAMES for seg in segs_lc):
            errors.append(f"Forbidden Cloudflare Pages Functions/Worker/Redirects/Wrangler file: {rel!r}")
        fpath = repo_root / rel
        if fpath.is_symlink():
            errors.append(f"Forbidden symlink on tracked path: {rel!r}")
            continue
        if not fpath.is_file():
            continue
        raw = fpath.read_bytes()
        if b"\x00" in raw:
            errors.append(f"Forbidden binary (NUL-containing) tracked file: {rel!r}")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(f"Forbidden non-UTF-8 tracked file: {rel!r}")
            continue
        for idx, ch in enumerate(text):
            if ch in BIDI_CONTROL_CHARS:
                line_no = text[:idx].count("\n") + 1
                errors.append(
                    f"Forbidden Unicode bidirectional control character U+{ord(ch):04X} in {rel}:{line_no}"
                )
                break
    return errors


def _walk_yaml_uses(obj: object, wf_name: str, pinned_re: re.Pattern[str], errors: list[str]) -> None:
    """Recursively inspect parsed YAML objects for every `uses` key at any nesting depth."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and k == "uses":
                if not isinstance(v, str) or not pinned_re.fullmatch(v.strip()):
                    errors.append(
                        f"Unpinned GitHub Action in .github/workflows/{wf_name}: {v!r} "
                        "(must pin to a 40-char lowercase hex commit SHA)"
                    )
            else:
                _walk_yaml_uses(v, wf_name, pinned_re, errors)
    elif isinstance(obj, list):
        for item in obj:
            _walk_yaml_uses(item, wf_name, pinned_re, errors)


FORBIDDEN_WORKFLOW_TRIGGERS = {"pull_request_target", "issue_comment"}


def _check_yaml_forbidden_triggers(parsed: object, wf_name: str, errors: list[str]) -> None:
    """Reject dangerous GitHub Actions triggers (`pull_request_target`, `issue_comment`) in parsed YAML `on` blocks."""
    if not isinstance(parsed, dict):
        return
    # Note: PyYAML 1.1 parses unquoted `on:` as boolean True.
    on_blocks: list[object] = []
    for k, v in parsed.items():
        if k == "on" or k is True:
            on_blocks.append(v)
    for on_val in on_blocks:
        found: list[str] = []
        if isinstance(on_val, str):
            if on_val.strip() in FORBIDDEN_WORKFLOW_TRIGGERS:
                found.append(on_val.strip())
        elif isinstance(on_val, list):
            for item in on_val:
                if isinstance(item, str) and item.strip() in FORBIDDEN_WORKFLOW_TRIGGERS:
                    found.append(item.strip())
        elif isinstance(on_val, dict):
            for k in on_val:
                if isinstance(k, str) and k.strip() in FORBIDDEN_WORKFLOW_TRIGGERS:
                    found.append(k.strip())
        for trig in sorted(set(found)):
            msg = f"Forbidden GitHub Actions trigger `{trig}` in .github/workflows/{wf_name}"
            if msg not in errors:
                errors.append(msg)


def validate_workflow_supply_chain(repo_root: Path) -> list[str]:
    """
    Verify supply-chain pinning & YAML hygiene across ALL `.github/workflows/*.yml` and `*.yaml` files:
      - PyYAML MUST be importable (fail closed — never silently fall back to regex-only parsing).
      - Every `uses` action reference (block style, flow mapping `{uses: ...}`, multiline, or quoted `"uses": ...`)
        MUST be pinned to a 40-char lowercase hex commit SHA.
      - Dangerous triggers (`pull_request_target`, `issue_comment`) are FORBIDDEN (checked via both
        parsed YAML `on` keys and regex over non-comment lines).
      - Single-line unquoted `run:` scalars MUST NOT contain `:` followed by whitespace
        (which is a YAML mapping-value syntax error in GitHub Actions, e.g. `--only-binary=:all: -r`).
      - EVERY workflow invoking `elan-init` (and `verify.yml` unconditionally) MUST verify the pinned
        `elan v4.4.0` Linux x86_64 archive against its SHA-256 digest via `sha256sum -c -`.
    """
    errors: list[str] = []
    wf_dir = repo_root / ".github" / "workflows"
    if not wf_dir.is_dir():
        return errors
    try:
        import yaml  # type: ignore[import-untyped]
    except Exception as exc:
        errors.append(
            f"PyYAML is required for workflow supply-chain verification (install pinned requirements.txt): {exc}"
        )
        return errors
    # Defense-in-depth regex matching block-style, flow-style ({name: x, uses: ...}), and quoted ("uses": / 'uses':) keys
    uses_token_re = re.compile(
        r"""(?:^|[\s{,\[-])(?:["']uses["']|uses)\s*:\s*(?:"([^"\r\n]+)"|'([^'\r\n]+)'|([^\s#,}\]]+))"""
    )
    pinned_re = re.compile(r"^[^@\s]+@[0-9a-f]{40}$")
    single_run_re = re.compile(r"^\s*-?\s*(?:[\"']run[\"']|run)\s*:\s*(.+?)\s*$")
    forbidden_trigger_re = re.compile(r"\b(pull_request_target|issue_comment)\b")
    elan_sha256 = "0e8250aa2be86c7af929ade68db617af9edc8b9ccf6eaf5ece228250d0d032e2"
    for wf in sorted(wf_dir.iterdir()):
        if wf.is_symlink():
            errors.append(f"Forbidden symlink in workflows: {wf.name}")
            continue
        if not wf.is_file():
            continue
        if wf.suffix.lower() not in {".yml", ".yaml"}:
            errors.append(f"Unexpected non-YAML file in .github/workflows/: {wf.name}")
            continue
        text = wf.read_text(encoding="utf-8")
        try:
            parsed = yaml.safe_load(text)
        except Exception as exc:
            errors.append(f"Invalid YAML in .github/workflows/{wf.name}: {exc}")
        else:
            _walk_yaml_uses(parsed, wf.name, pinned_re, errors)
            _check_yaml_forbidden_triggers(parsed, wf.name, errors)
        for line_no, line in enumerate(text.splitlines(), start=1):
            stripped_line = line.lstrip()
            if stripped_line.startswith("#"):
                continue
            # Strip trailing unquoted `#` comments before regex checks
            code_part = line
            in_sq = False
            in_dq = False
            for idx_c, ch_c in enumerate(line):
                if ch_c == "'" and not in_dq:
                    in_sq = not in_sq
                elif ch_c == '"' and not in_sq:
                    in_dq = not in_dq
                elif ch_c == "#" and not in_sq and not in_dq:
                    code_part = line[:idx_c]
                    break
            for tm in forbidden_trigger_re.finditer(code_part):
                msg = (
                    f"Forbidden GitHub Actions trigger `{tm.group(1)}` in "
                    f".github/workflows/{wf.name}:{line_no}"
                )
                if msg not in errors:
                    errors.append(msg)
            for m in uses_token_re.finditer(code_part):
                ref = (m.group(1) or m.group(2) or m.group(3) or "").strip()
                if not pinned_re.fullmatch(ref):
                    msg = (
                        f"Unpinned GitHub Action in .github/workflows/{wf.name}:{line_no}: {ref!r} "
                        "(must pin to a 40-char lowercase hex commit SHA)"
                    )
                    if msg not in errors:
                        errors.append(msg)
            rm = single_run_re.match(line)
            if rm:
                val = rm.group(1)
                if val and val[0] not in ("|", ">", "'", '"') and re.search(r":\s", val):
                    errors.append(
                        f"Unquoted ': ' inside single-line YAML `run:` scalar in "
                        f".github/workflows/{wf.name}:{line_no} (use `run: |` block scalar or quotes)"
                    )
        if wf.name == "verify.yml" or "elan-init" in text:
            if elan_sha256 not in text or "sha256sum -c -" not in text:
                errors.append(
                    f"Workflow .github/workflows/{wf.name} must verify pinned elan v4.4.0 Linux x86_64 SHA-256 via sha256sum -c -"
                )
    return errors


def validate_schemas(repo_root: Path) -> list[str]:
    """Verify Draft 2020-12 JSON Schemas under schemas/ stay 1:1 synced with load_campaign.ALLOWED_*_KEYS and enums."""
    errors: list[str] = []
    if load_campaign.VALID_HORIZONS != VALID_HORIZONS:
        errors.append("load_campaign.VALID_HORIZONS drifted from validate_claims.VALID_HORIZONS")
    if load_campaign.VALID_VERIFICATION_CONTRACTS != VALID_VERIFICATION_CONTRACTS:
        errors.append("load_campaign.VALID_VERIFICATION_CONTRACTS drifted from validate_claims.VALID_VERIFICATION_CONTRACTS")
    if load_campaign.ALLOWED_TASK_KEYS != ALLOWED_TASK_KEYS:
        errors.append("load_campaign.ALLOWED_TASK_KEYS drifted from validate_claims.ALLOWED_TASK_KEYS")
    if load_campaign.ALLOWED_SIPHON_KEYS != ALLOWED_SIPHON_KEYS:
        errors.append("load_campaign.ALLOWED_SIPHON_KEYS drifted from validate_claims.ALLOWED_SIPHON_KEYS")
    if load_campaign.ALLOWED_OBSTRUCTION_KEYS != ALLOWED_OBSTRUCTION_KEYS:
        errors.append("load_campaign.ALLOWED_OBSTRUCTION_KEYS drifted from validate_claims.ALLOWED_OBSTRUCTION_KEYS")
    if load_campaign.ALLOWED_COMMENTARY_KEYS != ALLOWED_COMMENTARY_KEYS:
        errors.append("load_campaign.ALLOWED_COMMENTARY_KEYS drifted from validate_claims.ALLOWED_COMMENTARY_KEYS")
    if load_campaign.VALID_ASSUMPTION_STATUSES != VALID_ASSUMPTION_STATUSES:
        errors.append("load_campaign.VALID_ASSUMPTION_STATUSES drifted from validate_claims.VALID_ASSUMPTION_STATUSES")
    if load_campaign.VALID_JUNCTION_TYPES != VALID_JUNCTION_TYPES:
        errors.append("load_campaign.VALID_JUNCTION_TYPES drifted from validate_claims.VALID_JUNCTION_TYPES")
    if load_campaign.VALID_JUNCTION_STATUSES != VALID_JUNCTION_STATUSES:
        errors.append("load_campaign.VALID_JUNCTION_STATUSES drifted from validate_claims.VALID_JUNCTION_STATUSES")
    if load_campaign.VALID_JUNCTION_SOURCE_KINDS != VALID_JUNCTION_SOURCE_KINDS:
        errors.append("load_campaign.VALID_JUNCTION_SOURCE_KINDS drifted from validate_claims.VALID_JUNCTION_SOURCE_KINDS")
    if load_campaign.VALID_JUNCTION_SOURCE_RELATIONSHIPS != VALID_JUNCTION_SOURCE_RELATIONSHIPS:
        errors.append(
            "load_campaign.VALID_JUNCTION_SOURCE_RELATIONSHIPS drifted from validate_claims.VALID_JUNCTION_SOURCE_RELATIONSHIPS"
        )
    if load_campaign.VALID_REVISION_DISPOSITIONS != VALID_REVISION_DISPOSITIONS:
        errors.append("load_campaign.VALID_REVISION_DISPOSITIONS drifted from validate_claims.VALID_REVISION_DISPOSITIONS")
    if load_campaign.VALID_TRANSITION_TYPES != VALID_TRANSITION_TYPES:
        errors.append("load_campaign.VALID_TRANSITION_TYPES drifted from validate_claims.VALID_TRANSITION_TYPES")
    if load_campaign.VALID_QUESTION_STANCES != VALID_QUESTION_STANCES:
        errors.append("load_campaign.VALID_QUESTION_STANCES drifted from validate_claims.VALID_QUESTION_STANCES")

    schemas_dir = repo_root / "schemas"
    try:
        schemas_real = load_campaign.require_regular_repo_entry(schemas_dir, repo_root, expect_dir=True)
    except ValueError as exc:
        return [f"Missing or invalid schemas/ directory: {exc}"]

    expected_schemas: dict[str, tuple[set[str], dict[str, set[object]]]] = {
        "claim.schema.json": (
            load_campaign.ALLOWED_CLAIM_SHARD_KEYS,
            {
                "status": set(VALID_STATUSES),
                "substatus": set(VALID_SUBSTATUSES),
                "horizon": set(VALID_HORIZONS),
                "revision_disposition": set(VALID_REVISION_DISPOSITIONS),
            },
        ),
        "task.schema.json": (
            load_campaign.ALLOWED_TASK_KEYS,
            {
                "kind": set(VALID_TASK_KINDS),
                "difficulty": set(VALID_TASK_DIFFICULTIES),
                "status": set(VALID_TASK_STATUSES),
                "horizon": set(VALID_HORIZONS),
                "verification_contract": set(VALID_VERIFICATION_CONTRACTS),
            },
        ),
        "obstruction.schema.json": (
            load_campaign.ALLOWED_OBSTRUCTION_KEYS,
            {
                "category": set(VALID_OBSTRUCTION_CATEGORIES),
            },
        ),
        "siphon.schema.json": (
            load_campaign.ALLOWED_SIPHON_KEYS,
            {},
        ),
        "audit.schema.json": (
            load_campaign.ALLOWED_AUDIT_MANIFEST_KEYS,
            {
                "contract_tier": set(VALID_VERIFICATION_CONTRACTS) | {None},
            },
        ),
        "assumption.schema.json": (
            load_campaign.ALLOWED_ASSUMPTION_KEYS,
            {
                "status": set(VALID_ASSUMPTION_STATUSES),
            },
        ),
        "junction.schema.json": (
            load_campaign.ALLOWED_JUNCTION_KEYS,
            {
                "junction_type": set(VALID_JUNCTION_TYPES),
                "status": set(VALID_JUNCTION_STATUSES),
            },
        ),
        "revision.schema.json": (
            load_campaign.ALLOWED_REVISION_KEYS,
            {},
        ),
        "changelog.schema.json": (
            load_campaign.ALLOWED_CHANGELOG_KEYS,
            {},
        ),
        "question.schema.json": (
            load_campaign.ALLOWED_QUESTION_KEYS,
            {},
        ),
    }

    actual_files: set[str] = set()
    for entry in sorted(schemas_real.iterdir()):
        if entry.name == ".DS_Store":
            continue
        if entry.is_symlink():
            errors.append(f"Forbidden symlink in schemas/: {entry.name}")
            continue
        if not entry.is_file():
            errors.append(f"Unexpected non-file entry in schemas/: {entry.name}")
            continue
        actual_files.add(entry.name)

    missing_files = sorted(set(expected_schemas.keys()) - actual_files)
    extra_files = sorted(actual_files - set(expected_schemas.keys()))
    if missing_files:
        errors.append(f"Missing required JSON Schema file(s) in schemas/: {missing_files}")
    if extra_files:
        errors.append(f"Unexpected extra file(s) in schemas/: {extra_files}")

    for fname, (allowed_keys, expected_enums) in expected_schemas.items():
        if fname not in actual_files:
            continue
        spath = schemas_real / fname
        try:
            schema = load_campaign.load_strict_json(spath, repo_root)
        except ValueError as exc:
            errors.append(f"Failed to parse schemas/{fname}: {exc}")
            continue
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            errors.append(f"schemas/{fname} must declare Draft 2020-12 $schema")
        expected_id = f"https://solvequantumgravity.com/schemas/{fname}"
        if schema.get("$id") != expected_id:
            errors.append(f"schemas/{fname} $id must equal {expected_id!r}, got {schema.get('$id')!r}")
        if schema.get("type") != "object" or schema.get("additionalProperties") is not False:
            errors.append(f"schemas/{fname} must set type='object' and additionalProperties=false")
        props = schema.get("properties")
        if not isinstance(props, dict):
            errors.append(f"schemas/{fname} missing object `properties`")
            continue
        prop_keys = set(props.keys())
        if prop_keys != allowed_keys:
            missing_k = sorted(allowed_keys - prop_keys)
            extra_k = sorted(prop_keys - allowed_keys)
            errors.append(
                f"schemas/{fname} properties drifted from load_campaign.py allowlist "
                f"(missing={missing_k}, extra={extra_k})"
            )
        for field_name, exp_enum in expected_enums.items():
            fspec = props.get(field_name)
            if not isinstance(fspec, dict) or not isinstance(fspec.get("enum"), list):
                errors.append(f"schemas/{fname} property {field_name!r} missing `enum` list")
                continue
            if set(fspec["enum"]) != exp_enum:
                errors.append(
                    f"schemas/{fname} property {field_name!r} enum {sorted(map(str, fspec['enum']))} "
                    f"drifted from {sorted(map(str, exp_enum))}"
                )
        if fname == "audit.schema.json":
            w_items = (props.get("layer1_witnesses") or {}).get("items") if isinstance(props.get("layer1_witnesses"), dict) else None
            if not isinstance(w_items, dict) or not isinstance(w_items.get("properties"), dict):
                errors.append("schemas/audit.schema.json layer1_witnesses.items missing `properties`")
            else:
                w_keys = set(w_items["properties"].keys())
                if w_keys != load_campaign.ALLOWED_WITNESS_KEYS:
                    errors.append(
                        f"schemas/audit.schema.json layer1_witnesses.items.properties drifted from "
                        f"load_campaign.ALLOWED_WITNESS_KEYS ({sorted(w_keys)} vs {sorted(load_campaign.ALLOWED_WITNESS_KEYS)})"
                    )
                w_kind_spec = w_items["properties"].get("kind")
                if not isinstance(w_kind_spec, dict) or set(w_kind_spec.get("enum", [])) != VALID_WITNESS_KINDS:
                    errors.append("schemas/audit.schema.json layer1_witnesses.items.properties.kind enum drifted")
        if fname == "claim.schema.json":
            mn_spec = props.get("maintainer_note")
            mn_st = ((mn_spec.get("properties") or {}).get("status") or {}).get("enum", []) if isinstance(mn_spec, dict) else []
            if set(mn_st) != VALID_LAYER2_STATUSES:
                errors.append("schemas/claim.schema.json maintainer_note.status enum drifted from VALID_LAYER2_STATUSES")
        if fname == "junction.schema.json":
            s_items = (props.get("sources") or {}).get("items") if isinstance(props.get("sources"), dict) else None
            s_props = s_items.get("properties") if isinstance(s_items, dict) and isinstance(s_items.get("properties"), dict) else {}
            if set(s_props.keys()) != load_campaign.ALLOWED_JUNCTION_SOURCE_KEYS:
                errors.append(
                    f"schemas/junction.schema.json sources.items.properties drifted from "
                    f"load_campaign.ALLOWED_JUNCTION_SOURCE_KEYS ({sorted(s_props.keys())} vs {sorted(load_campaign.ALLOWED_JUNCTION_SOURCE_KEYS)})"
                )
            s_kind = (s_props.get("kind") or {}).get("enum", []) if isinstance(s_props.get("kind"), dict) else []
            if set(s_kind) != VALID_JUNCTION_SOURCE_KINDS:
                errors.append("schemas/junction.schema.json sources.items.properties.kind enum drifted")
            s_rel = (s_props.get("relationship") or {}).get("enum", []) if isinstance(s_props.get("relationship"), dict) else []
            if set(s_rel) != VALID_JUNCTION_SOURCE_RELATIONSHIPS:
                errors.append("schemas/junction.schema.json sources.items.properties.relationship enum drifted")
            if set(s_items.get("required", []) if isinstance(s_items, dict) else []) != load_campaign.ALLOWED_JUNCTION_SOURCE_KEYS:
                errors.append("schemas/junction.schema.json sources.items.required drifted from ALLOWED_JUNCTION_SOURCE_KEYS")
        if fname == "revision.schema.json":
            rc_items = (props.get("claims") or {}).get("items") if isinstance(props.get("claims"), dict) else None
            rc_disp = ((rc_items.get("properties") or {}).get("disposition") or {}).get("enum", []) if isinstance(rc_items, dict) else []
            if (not isinstance(rc_items, dict)
                    or set(rc_items.get("properties", {})) != load_campaign.ALLOWED_REVISION_CLAIM_KEYS
                    or set(rc_items.get("required", [])) != load_campaign.ALLOWED_REVISION_CLAIM_KEYS):
                errors.append("schemas/revision.schema.json claim fields disagree with the loader")
            if set(rc_disp) != VALID_REVISION_DISPOSITIONS:
                errors.append("schemas/revision.schema.json claims.items.properties.disposition enum drifted")
        if fname == "changelog.schema.json":
            ce_items = (props.get("entries") or {}).get("items") if isinstance(props.get("entries"), dict) else None
            ce_type = ((ce_items.get("properties") or {}).get("transition_type") or {}).get("enum", []) if isinstance(ce_items, dict) else []
            if set(ce_type) != VALID_TRANSITION_TYPES:
                errors.append("schemas/changelog.schema.json entries.items.properties.transition_type enum drifted")
        if fname == "question.schema.json":
            ci_items = (props.get("competing_interpretations") or {}).get("items") if isinstance(props.get("competing_interpretations"), dict) else None
            ci_st = ((ci_items.get("properties") or {}).get("stance") or {}).get("enum", []) if isinstance(ci_items, dict) else []
            if set(ci_st) != VALID_QUESTION_STANCES:
                errors.append("schemas/question.schema.json competing_interpretations.items.properties.stance enum drifted")

    # Cross-registry parity gate: verify scripts/build_site.py, scripts/preflight.py, and site_src/app.js
    # keep their enum label registries 1:1 synchronized with schemas/*.schema.json
    def _extract_py_dict_keys(py_path: Path) -> dict[str, set[str]]:
        tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
        found: dict[str, set[str]] = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                if isinstance(node.value, ast.Dict):
                    keys: set[str] = set()
                    ok_all = True
                    for k in node.value.keys:
                        if isinstance(k, ast.Constant) and isinstance(k.value, str):
                            keys.add(k.value)
                        else:
                            ok_all = False
                            break
                    if ok_all:
                        found[node.targets[0].id] = keys
        return found

    def _extract_js_map_keys(js_text: str, const_name: str) -> set[str] | None:
        m = re.search(rf"const\s+{re.escape(const_name)}\s*=\s*new\s+Map\(\s*\[(.*?)\]\s*\);", js_text, flags=re.S)
        if not m:
            return None
        return set(re.findall(r'\[\s*"([^"]+)"\s*,', m.group(1)))

    try:
        bs_path = load_campaign.require_regular_repo_entry(repo_root / "scripts" / "build_site.py", repo_root)
        bs_dicts = _extract_py_dict_keys(bs_path)
        bs_expected = {
            "HORIZON_LABELS": VALID_HORIZONS,
            "HORIZON_DESCRIPTIONS": VALID_HORIZONS,
            "VERIFICATION_CONTRACT_LABELS": VALID_VERIFICATION_CONTRACTS,
            "VERIFICATION_CONTRACT_CEILINGS": VALID_VERIFICATION_CONTRACTS,
            "STATUS_LABELS": VALID_STATUSES,
            "SUBSTATUS_LABELS": VALID_SUBSTATUSES,
            "SUBSTATUS_KPI_SHORT": VALID_SUBSTATUSES,
            "KIND_LABELS": VALID_TASK_KINDS,
            "DIFFICULTY_LABELS": VALID_TASK_DIFFICULTIES,
            "TASK_STATUS_LABELS": VALID_TASK_STATUSES,
            "ASSUMPTION_STATUS_LABELS": VALID_ASSUMPTION_STATUSES,
            "JUNCTION_TYPE_LABELS": VALID_JUNCTION_TYPES,
            "JUNCTION_STATUS_LABELS": VALID_JUNCTION_STATUSES,
            "JUNCTION_RELATIONSHIP_LABELS": VALID_JUNCTION_SOURCE_RELATIONSHIPS,
            "REVISION_DISPOSITION_LABELS": VALID_REVISION_DISPOSITIONS,
            "TRANSITION_TYPE_LABELS": VALID_TRANSITION_TYPES,
        }
        for name, exp_keys in bs_expected.items():
            actual = bs_dicts.get(name)
            if actual is None:
                errors.append(f"scripts/build_site.py missing expected enum registry dict {name}")
            elif actual != exp_keys:
                errors.append(
                    f"scripts/build_site.py {name} keys {sorted(actual)} drifted from schema enum {sorted(exp_keys)}"
                )
    except Exception as exc:
        errors.append(f"Failed cross-registry check on scripts/build_site.py: {exc}")

    try:
        pf_path = load_campaign.require_regular_repo_entry(repo_root / "scripts" / "preflight.py", repo_root)
        pf_dicts = _extract_py_dict_keys(pf_path)
        pf_expected = {
            "HORIZON_DESCRIPTIONS": VALID_HORIZONS,
            "CONTRACT_CEILINGS": VALID_VERIFICATION_CONTRACTS,
        }
        for name, exp_keys in pf_expected.items():
            actual = pf_dicts.get(name)
            if actual is None:
                errors.append(f"scripts/preflight.py missing expected enum registry dict {name}")
            elif actual != exp_keys:
                errors.append(
                    f"scripts/preflight.py {name} keys {sorted(actual)} drifted from schema enum {sorted(exp_keys)}"
                )
    except Exception as exc:
        errors.append(f"Failed cross-registry check on scripts/preflight.py: {exc}")

    try:
        js_path = load_campaign.require_regular_repo_entry(repo_root / "site_src" / "app.js", repo_root)
        js_text = js_path.read_text(encoding="utf-8")
        js_expected = {
            "STATUS_LABELS": VALID_STATUSES,
            "SUBSTATUS_LABELS": VALID_SUBSTATUSES,
            "TASK_STATUS_LABELS": VALID_TASK_STATUSES,
            "TASK_KIND_LABELS": VALID_TASK_KINDS,
            "HORIZON_LABELS": VALID_HORIZONS,
            "ASSUMPTION_STATUS_LABELS": VALID_ASSUMPTION_STATUSES,
        }
        for name, exp_keys in js_expected.items():
            actual = _extract_js_map_keys(js_text, name)
            if actual is None:
                errors.append(f"site_src/app.js missing expected enum registry Map {name}")
            elif actual != exp_keys:
                errors.append(
                    f"site_src/app.js {name} keys {sorted(actual)} drifted from schema enum {sorted(exp_keys)}"
                )
    except Exception as exc:
        errors.append(f"Failed cross-registry check on site_src/app.js: {exc}")

    return errors


def validate_cross_campaign(campaign_dirs: list[Path], repo_root: Path) -> list[str]:
    """Enforce cross-campaign invariants: unique 3-digit short_code prefixes and zero orphan audits/*/audit.json manifests."""
    errors: list[str] = []
    repo_real = repo_root.resolve()
    seen_codes: dict[str, str] = {}
    valid_campaign_ids: set[str] = set()
    for cdir in campaign_dirs:
        cname = cdir.name
        try:
            short_code, _, _ = load_campaign.parse_campaign_id(cname)
        except ValueError as exc:
            errors.append(f"Invalid campaign directory name {cname!r}: {exc}")
            continue
        if short_code in seen_codes:
            errors.append(
                f"Duplicate 3-digit campaign short_code {short_code!r}: "
                f"{seen_codes[short_code]!r} vs {cname!r}"
            )
        else:
            seen_codes[short_code] = cname
        valid_campaign_ids.add(cname)

    try:
        all_audits = load_campaign.discover_audit_manifests(repo_real, campaign_id=None)
    except ValueError as exc:
        errors.append(f"Failed to scan audits/*/audit.json manifests: {exc}")
        return errors

    for mp, aman in all_audits:
        rel = mp.relative_to(repo_real).as_posix()
        acamp = aman.get("campaign_id")
        if not isinstance(acamp, str) or acamp not in valid_campaign_ids:
            errors.append(
                f"Orphan audit manifest {rel} references nonexistent campaign_id {acamp!r} "
                f"(discovered campaigns: {sorted(valid_campaign_ids)})"
            )
    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    tree_errors = validate_tracked_tree(repo_root)
    if tree_errors:
        for err in tree_errors:
            print(f"ERROR (tree): {err}", file=sys.stderr)
        return 1
    wf_errors = validate_workflow_supply_chain(repo_root)
    if wf_errors:
        for err in wf_errors:
            print(f"ERROR (workflow): {err}", file=sys.stderr)
        return 1
    schema_errors = validate_schemas(repo_root)
    if schema_errors:
        for err in schema_errors:
            print(f"ERROR (schemas): {err}", file=sys.stderr)
        return 1
    try:
        campaign_dirs = load_campaign.discover_campaign_dirs(repo_root)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if not campaign_dirs:
        print("No campaigns found under campaigns/*/campaign.json", file=sys.stderr)
        return 1

    cross_errors = validate_cross_campaign(campaign_dirs, repo_root)
    if cross_errors:
        for err in cross_errors:
            print(f"ERROR (cross-campaign): {err}", file=sys.stderr)
        return 1

    for cdir in campaign_dirs:
        try:
            compiled = load_campaign.compile_campaign(cdir, repo_root)
        except ValueError as exc:
            print(f"ERROR ({cdir.name}): {exc}", file=sys.stderr)
            return 1

        claims_data = compiled["claims_data"]
        tasks_data = compiled["tasks_data"]
        graveyard_data = compiled["graveyard_data"]
        assumptions_data = compiled["assumptions_data"]
        junctions_data = compiled["junctions_data"]
        revisions_data = compiled["revisions_data"]
        changelog_data = compiled["changelog_data"]
        questions_data = compiled["questions_data"]

        errors, upstream = validate_campaign(
            claims_data,
            tasks_data,
            graveyard_data,
            repo_root,
            expected_campaign_id=cdir.name,
            raw_self_claims_touched=compiled.get("raw_self_claims_touched"),
            derived_self_claims_touched=compiled.get("derived_self_claims_touched"),
            assumptions_data=assumptions_data,
            junctions_data=junctions_data,
            revisions_data=revisions_data,
            changelog_data=changelog_data,
            questions_data=questions_data,
        )
        if errors:
            for err in errors:
                print(f"ERROR ({cdir.name}): {err}", file=sys.stderr)
            return 1

        print(format_report(claims_data, upstream))
        n_ext_siphon = sum(1 for s in claims_data.get("siphon_sources", []) if not s.get("is_self", False))
        n_audits = len(claims_data.get("audits", []))
        n_wits = sum(len(c.get("layer1_witnesses", [])) for c in claims_data.get("claims", []))
        n_tasks = len(tasks_data.get("tasks", [])) if tasks_data else 0
        n_graves = len(graveyard_data.get("entries", [])) if graveyard_data else 0
        n_revs = len(claims_data.get("specialist_reviews", []))
        n_assumps = len(assumptions_data.get("assumptions", []))
        n_juncs = len(junctions_data.get("junctions", []))
        n_revdiffs = len(revisions_data.get("revisions", []))
        n_cl = len(changelog_data.get("entries", []))
        n_qs = len(questions_data.get("questions", []))
        print(
            f"\nValidated {cdir.name}: {len(claims_data['claims'])} claims, {n_audits} audit suites ({n_wits} witnesses), "
            f"{n_ext_siphon} external repos, {n_tasks} desk tasks, {n_graves} obstructions, {n_revs} specialist reviews, "
            f"{n_assumps} assumptions, {n_juncs} junctions, {n_revdiffs} revision diffs, {n_cl} changelog transitions, {n_qs} specialist questions "
            "(acyclic DAG, symmetric refs, AST/comment-stripped Layer 1 witnesses, separated Layer 2 reviews, "
            "strict audits/<suite>/<file> allowlist, synthesis invariants, non-future dates & pinned https URLs verified)."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
