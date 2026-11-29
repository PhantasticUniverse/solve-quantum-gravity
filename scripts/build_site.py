#!/usr/bin/env python3
"""Build static site for solvequantumgravity.com from sharded Campaign manifests & audits/*/audit.json."""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
import tempfile
import types
from pathlib import Path
from urllib.parse import urlparse

AUDIT_REL_RE = re.compile(r"^audits/[A-Za-z0-9._/-]+$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
HOST_LABEL_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
ALLOWED_AUDIT_EXTENSIONS = {".lean", ".py", ".md", ".txt", ".toml", ".json", ".csv"}
REPLAYED_STATUS_TOKENS = {"sandbox_replayed", "numerics_replayed"}

STATUS_COLORS_DARK = {
    "checked_narrow_algebra": "#74b4f0",
    "acknowledged_obligation": "#e6b355",
    "candidate_derivation_gap": "#f27c72",
    "open_or_blocked": "#b99ce0",
}

STATUS_LABELS = {
    "checked_narrow_algebra": "Narrow algebra check",
    "acknowledged_obligation": "Acknowledged obligation",
    "candidate_derivation_gap": "Candidate derivation gap",
    "open_or_blocked": "Open / Blocked",
}

SUBSTATUS_LABELS = {
    "partial_audit": "Open · partial audit",
    "open_obligation": "Open obligation",
    "blocked_upstream": "Blocked upstream",
    "mixed_open_and_blocked": "Mixed open & blocked",
    "narrow_algebra_only": "Narrow algebra only",
    "author_flagged_heuristic": "Author-flagged heuristic",
    "unestablished_premise": "Unestablished premise",
}

SUBSTATUS_KPI_SHORT = {
    "author_flagged_heuristic": "heuristic",
    "unestablished_premise": "premise",
    "partial_audit": "partial",
    "open_obligation": "open",
    "blocked_upstream": "blocked",
    "mixed_open_and_blocked": "mixed",
    "narrow_algebra_only": "narrow",
}

KIND_LABELS = {
    "lean": "Lean 4",
    "symbolic": "Symbolic",
    "numerical": "Numerical",
    "analytical_or_numerical": "Analytical / Numerical",
}

DIFFICULTY_LABELS = {
    "warmup": "Warmup",
    "solid": "Solid",
    "hard": "Hard",
    "open_research": "Open Research",
}

TASK_STATUS_LABELS = {
    "open": "Open",
    "claimed": "Claimed",
    "submitted_for_review": "Submitted for review",
    "partial_evidence_merged": "Partial evidence merged",
    "verified": "Verified",
    "closed": "Closed",
}

ACTIVE_TASK_STATUSES = ("open", "claimed", "submitted_for_review", "partial_evidence_merged")

# Strictly left-to-right 7-column topological DAG layout (1132 x 436 viewBox):
# Zero same-column edges, zero backward cuts or overlaps through nodes.
DAG_POSITIONS = {
    "C01": (16, 175),
    "C02": (176, 175),
    "C03": (336, 175),
    "C04": (496, 36),
    "C05": (496, 146),
    "C06": (496, 256),
    "C07": (656, 146),
    "C10": (656, 336),
    "C08": (818, 46),
    "C09": (818, 226),
    "C11": (980, 136),
}

NODE_W = 136
NODE_H = 68

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#111318"/>
  <path d="M16 14 L32 32 L48 14 M16 50 L32 32 L48 50" stroke="#dbb259" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="32" cy="32" r="5" fill="#f27c72"/>
</svg>
"""

META_CSP = (
    "default-src 'self'; script-src 'self'; "
    "style-src 'self' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; "
    "img-src 'self' data:; object-src 'none'; frame-src 'none'; base-uri 'self'; form-action 'self'"
)


def _load_campaign_module() -> types.ModuleType:
    """Load sibling `load_campaign.py` from source text (never .pyc, safe under PYTHONSAFEPATH=1)."""
    scripts_dir = Path(__file__).resolve().parent
    src_path = scripts_dir / "load_campaign.py"
    if not src_path.is_file() or src_path.is_symlink():
        raise RuntimeError(f"Missing or symlinked load_campaign.py: {src_path}")
    mod = types.ModuleType("load_campaign")
    mod.__file__ = str(src_path)
    exec(compile(src_path.read_text(encoding="utf-8"), str(src_path), "exec"), mod.__dict__)
    return mod


load_campaign = _load_campaign_module()


def esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def safe_https(url: str) -> str:
    if not isinstance(url, str) or not url:
        raise ValueError(f"Unsafe or malformed URL rejected during site build: {url!r}")
    if any(
        ch.isspace() or ord(ch) < 32 or ord(ch) == 127 or (0x80 <= ord(ch) <= 0x9F) or ch in '\\<>"\''
        for ch in url
    ):
        raise ValueError(f"Unsafe or malformed URL rejected during site build: {url!r}")
    if not url.startswith("https://"):
        raise ValueError(f"Unsafe or non-https URL rejected during site build: {url!r}")
    try:
        p = urlparse(url)
        host = p.hostname
        port = p.port
    except ValueError as exc:
        raise ValueError(f"Malformed URL rejected during site build: {url!r}") from exc
    if p.scheme != "https" or not host or p.username is not None or p.password is not None or port == 0 or p.netloc.endswith(":"):
        raise ValueError(f"Unsafe or non-https URL rejected during site build: {url!r}")
    labels = host.rstrip(".").split(".")
    if len(labels) < 2 or not all(HOST_LABEL_RE.fullmatch(lbl) for lbl in labels):
        raise ValueError(f"Unsafe or malformed hostname rejected during site build: {url!r}")
    return url


def _format_replay_status(val: str) -> str:
    """Format snake_case replay_status token prefixes into human-readable prose while preserving parenthetical notes."""
    s = str(val or "").strip()
    if s == "sandbox_replayed":
        return "Independently sandbox-replayed (Lean + Python, Team Grok Route C)"
    if s == "numerics_replayed":
        return "Independently sandbox-replayed (numerics/tests, Team Grok Route C)"
    if s == "in_repo_ci_verified":
        return "In-repo CI verified"
    formatted = re.sub(r"^[A-Za-z0-9_]+", lambda m: m.group(0).replace("_", " "), s)
    if formatted.startswith("in repo ci "):
        formatted = "in-repo CI " + formatted[len("in repo ci ") :]
    return formatted


def _is_replayed_external(s: dict) -> bool:
    tok = str(s.get("replay_status", "")).strip().split()[0] if str(s.get("replay_status", "")).strip() else ""
    return (not s.get("is_self", False)) and tok in REPLAYED_STATUS_TOKENS


def _require_regular_repo_file(path: Path, repo_root: Path) -> Path:
    """Reject symlinks along any path component and ensure the input stays inside repo_root."""
    rel = path.relative_to(repo_root)
    cur = repo_root
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            raise ValueError(f"Symlink forbidden in static site build input: {rel.as_posix()!r}")
    resolved = path.resolve()
    if not resolved.is_relative_to(repo_root.resolve()) or not resolved.is_file():
        raise FileNotFoundError(f"Required site build input missing or outside repository: {rel.as_posix()!r}")
    return resolved


def safe_audit_rel(ref: str) -> str:
    if not isinstance(ref, str) or "//" in ref or ref.endswith("/") or not AUDIT_REL_RE.fullmatch(ref):
        raise ValueError(f"Unsafe audit relative path rejected during site build: {ref!r}")
    raw_parts = ref.split("/")
    if len(raw_parts) < 3 or any(not part or part in {".", ".."} or part.startswith(".") for part in raw_parts):
        raise ValueError(f"Audit ref must be a clean canonical audits/<suite>/<file> path: {ref!r}")
    p = Path(ref)
    if p.is_absolute() or p.suffix.lower() not in ALLOWED_AUDIT_EXTENSIONS:
        raise ValueError(f"Disallowed extension in mirrored audit ref: {ref!r}")
    return ref


def safe_json_for_script(obj: dict) -> str:
    raw = json.dumps(obj, ensure_ascii=False, allow_nan=False)
    return (
        raw.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _dump_deterministic_json(obj: dict) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def _short_siphon_label(s: dict) -> str:
    if s.get("is_self"):
        return "this repo (CI)"
    name = s["name"]
    owner, _, repo = name.partition("/")
    if owner == "lluiseriksson":
        return "lluiseriksson / sharp" if "sharp" in repo else "lluiseriksson / certs"
    if owner == "mik-tf":
        return "mik-tf / affine" if "affine" in repo else "mik-tf / ordering"
    if owner == "the-omega-institute":
        return "omega / trureturing"
    if owner == "GravitonR":
        return "GravitonR / cert"
    if owner == "12alexanderbell-graham":
        return "12alexanderbell / ang"
    if owner == "vixhal-baraiya":
        return "baraiya / null-clock"
    if owner == "nousentllc":
        return "nousentllc / sec52"
    if owner == "konard":
        return "konard / issue-119"
    if owner == "rajaga":
        return "rajaga / ncg-notes"
    return owner


def _short_siphon_ref(s: dict, n_suites: int) -> str:
    if s.get("is_self"):
        return f"{n_suites} CI"
    rc = s.get("resolved_commit")
    if isinstance(rc, str) and len(rc) >= 7:
        return rc[:7]
    m = re.search(r"/commit/([0-9a-f]{7,40})", s.get("repo_url", ""), flags=re.IGNORECASE)
    if m:
        return m.group(1)[:7]
    return "pinned"


def _siphon_accent(s: dict) -> str:
    if s.get("is_self"):
        return "#63c795"
    if "Lean" in s.get("stack", ""):
        return "#74b4f0"
    return "#dbb259"


def _truncate(text: str, max_len: int) -> str:
    clean = " ".join(text.split())
    return clean if len(clean) <= max_len else clean[: max_len - 1].rstrip() + "…"


def render_ecosystem_flow_svg(
    claims: list[dict],
    siphons: list[dict],
    tasks: list[dict],
    graves: list[dict],
    n_suites: int,
) -> tuple[str, int]:
    """
    Render a 3-column reality-backed Ecosystem Flow SVG:
      Left   : External Research Index repositories (all entries in siphon_sources)
      Center : Campaign 001 claims (C01..C11)
      Right  : Active machine-gated tasks + Obstructions (G01..G04)
    """
    claim_order = {c["id"]: idx for idx, c in enumerate(claims)}
    active_tasks = [t for t in tasks if t["status"] in ACTIVE_TASK_STATUSES]
    ordered_tasks = sorted(active_tasks, key=lambda t: (claim_order.get(t["claim_id"], 99), t["id"]))
    ordered_graves = sorted(graves, key=lambda g: (claim_order.get(g["claim_id"], 99), g["id"]))

    s_x, s_w, s_h, s_step = 18, 250, 31, 38
    c_x, c_w, c_h, c_step = 448, 256, 38, 45
    r_x, r_w = 876, 266

    left_bottom = 48 + max(len(siphons), 1) * s_step
    mid_bottom = 48 + max(len(claims), 1) * c_step
    t_h, t_step = 35, 42
    g_h, g_step = 28, 34
    tasks_bottom = 48 + len(ordered_tasks) * t_step
    graves_top = tasks_bottom + 24
    right_bottom = graves_top + max(len(ordered_graves), 1) * g_step
    vb_h = max(left_bottom, mid_bottom, right_bottom, 540) + 18

    s_pos = {s["id"]: (s_x, 48 + i * s_step) for i, s in enumerate(siphons)}
    c_pos = {c["id"]: (c_x, 48 + i * c_step) for i, c in enumerate(claims)}
    t_pos = {t["id"]: (r_x, 48 + i * t_step) for i, t in enumerate(ordered_tasks)}
    g_pos = {g["id"]: (r_x, graves_top + i * g_step) for i, g in enumerate(ordered_graves)}

    base_edges: list[str] = []
    pulse_edges: list[str] = []
    edge_count = 0

    for s in siphons:
        sid = s["id"]
        sx, sy = s_pos[sid]
        x1, y1 = sx + s_w, sy + s_h / 2
        is_self = bool(s.get("is_self"))
        for cid in s.get("claims_touched", []):
            if cid not in c_pos:
                continue
            cx, cy = c_pos[cid]
            x2, y2 = cx, cy + c_h / 2
            mx1 = x1 + (x2 - x1) * 0.44
            mx2 = x1 + (x2 - x1) * 0.56
            d = f"M {x1:.1f} {y1:.1f} C {mx1:.1f} {y1:.1f}, {mx2:.1f} {y2:.1f}, {x2:.1f} {y2:.1f}"
            cls_extra = " is-ci-edge" if is_self else ""
            base_edges.append(
                f'<path class="flow-edge flow-edge-sc{cls_extra}" data-edge-kind="sc" '
                f'data-siphon="{esc(sid)}" data-claim="{esc(cid)}" d="{d}" />'
            )
            pulse_edges.append(
                f'<path class="flow-pulse flow-pulse-sc{cls_extra}" data-edge-kind="sc" '
                f'data-siphon="{esc(sid)}" data-claim="{esc(cid)}" d="{d}" />'
            )
            edge_count += 1

    for t in ordered_tasks:
        tid = t["id"]
        cid = t["claim_id"]
        if cid not in c_pos:
            continue
        cx, cy = c_pos[cid]
        tx, ty = t_pos[tid]
        x1, y1 = cx + c_w, cy + c_h / 2
        x2, y2 = tx, ty + t_h / 2
        mx1 = x1 + (x2 - x1) * 0.44
        mx2 = x1 + (x2 - x1) * 0.56
        d = f"M {x1:.1f} {y1:.1f} C {mx1:.1f} {y1:.1f}, {mx2:.1f} {y2:.1f}, {x2:.1f} {y2:.1f}"
        base_edges.append(
            f'<path class="flow-edge flow-edge-ct" data-edge-kind="ct" '
            f'data-claim="{esc(cid)}" data-task="{esc(tid)}" d="{d}" />'
        )
        pulse_edges.append(
            f'<path class="flow-pulse flow-pulse-ct" data-edge-kind="ct" '
            f'data-claim="{esc(cid)}" data-task="{esc(tid)}" d="{d}" />'
        )
        edge_count += 1

    for g in ordered_graves:
        gid = g["id"]
        cid = g["claim_id"]
        if cid not in c_pos:
            continue
        cx, cy = c_pos[cid]
        gx, gy = g_pos[gid]
        x1, y1 = cx + c_w, cy + c_h / 2
        x2, y2 = gx, gy + g_h / 2
        mx1 = x1 + (x2 - x1) * 0.48
        mx2 = x1 + (x2 - x1) * 0.52
        d = f"M {x1:.1f} {y1:.1f} C {mx1:.1f} {y1:.1f}, {mx2:.1f} {y2:.1f}, {x2:.1f} {y2:.1f}"
        base_edges.append(
            f'<path class="flow-edge flow-edge-cg" data-edge-kind="cg" '
            f'data-claim="{esc(cid)}" data-grave="{esc(gid)}" d="{d}" />'
        )
        pulse_edges.append(
            f'<path class="flow-pulse flow-pulse-cg" data-edge-kind="cg" '
            f'data-claim="{esc(cid)}" data-grave="{esc(gid)}" d="{d}" />'
        )
        edge_count += 1

    siphon_nodes: list[str] = []
    for s in siphons:
        sid = s["id"]
        x, y = s_pos[sid]
        col = _siphon_accent(s)
        short = _short_siphon_label(s)
        pin = _short_siphon_ref(s, n_suites)
        n_touched = len(s.get("claims_touched", []))
        claim_word = "claim" if n_touched == 1 else "claims"
        short_trunc = _truncate(short, 21)
        vis_siphon = f"{sid} {short_trunc} {pin}"
        siphon_nodes.append(
            f'<g class="flow-node flow-node-siphon" role="button" tabindex="0" '
            f'data-flow-kind="siphon" data-flow-id="{esc(sid)}" '
            f'aria-label="{esc(vis_siphon)} — Inspect repository {esc(s["name"])} ({n_touched} {claim_word} linked)">'
            f'<rect class="flow-box" x="{x}" y="{y}" width="{s_w}" height="{s_h}" rx="7" stroke="{col}" stroke-opacity="0.62" />'
            f'<circle cx="{x + 13}" cy="{y + s_h / 2:.1f}" r="3.4" fill="{col}" />'
            f'<text class="flow-id" x="{x + 23}" y="{y + 19.5:.1f}" fill="{col}">{esc(sid)}</text> '
            f'<text class="flow-label" x="{x + 51}" y="{y + 19.5:.1f}">{esc(short_trunc)}</text> '
            f'<text class="flow-meta" x="{x + s_w - 9}" y="{y + 19.5:.1f}" text-anchor="end">{esc(pin)}</text>'
            f"</g>"
        )

    claim_nodes: list[str] = []
    for c in claims:
        cid = c["id"]
        x, y = c_pos[cid]
        col = STATUS_COLORS_DARK.get(c["status"], "#94a3b8")
        ev = c["evidence"]
        ev_tag = "".join(
            ch if ev[k] else "·"
            for ch, k in (("L", "lean_checked"), ("S", "symbolic_checked"), ("N", "numerical_tested"))
        )
        short_one = " ".join(ln.strip() for ln in c["short_label"].splitlines() if ln.strip())
        short_trunc = _truncate(short_one, 32)
        c_meta = f"{ev_tag} · {len(c.get('siphon_refs', []))} src"
        vis_claim = f"{cid} {c_meta} {short_trunc}"
        claim_nodes.append(
            f'<g class="flow-node flow-node-claim" role="button" tabindex="0" '
            f'data-flow-kind="claim" data-flow-id="{esc(cid)}" '
            f'aria-label="{esc(vis_claim)} — Inspect claim {esc(c["title"])}">'
            f'<rect class="flow-box flow-box-claim" x="{x}" y="{y}" width="{c_w}" height="{c_h}" rx="8" stroke="{col}" />'
            f'<rect x="{x + 1}" y="{y + 6}" width="3.5" height="{c_h - 12}" rx="2" fill="{col}" />'
            f'<text class="flow-id" x="{x + 12}" y="{y + 16}" fill="{col}">{esc(cid)}</text> '
            f'<text class="flow-meta" x="{x + c_w - 10}" y="{y + 16}" text-anchor="end">{esc(c_meta)}</text> '
            f'<text class="flow-label" x="{x + 12}" y="{y + 30}">{esc(short_trunc)}</text>'
            f"</g>"
        )

    task_nodes: list[str] = []
    for t in ordered_tasks:
        tid = t["id"]
        x, y = t_pos[tid]
        col = "#74b4f0" if t["status"] in ("claimed", "partial_evidence_merged", "submitted_for_review") else "#e6b355"
        k_short = {"lean": "Lean 4", "symbolic": "SymPy", "numerical": "Num", "analytical_or_numerical": "Analyt/Num"}.get(t["kind"], t["kind"])
        t_meta = f"{t['claim_id']} · {k_short}"
        t_trunc = _truncate(t["title"], 35)
        vis_task = f"{tid} {t_meta} {t_trunc}"
        task_nodes.append(
            f'<g class="flow-node flow-node-task" role="button" tabindex="0" '
            f'data-flow-kind="task" data-flow-id="{esc(tid)}" '
            f'aria-label="{esc(vis_task)} — Jump to task: {esc(t["title"])}">'
            f'<rect class="flow-box" x="{x}" y="{y}" width="{r_w}" height="{t_h}" rx="7" stroke="{col}" stroke-opacity="0.65" />'
            f'<text class="flow-id" x="{x + 10}" y="{y + 14.5:.1f}" fill="{col}">{esc(tid)}</text> '
            f'<text class="flow-meta" x="{x + r_w - 9}" y="{y + 14.5:.1f}" text-anchor="end">{esc(t_meta)}</text> '
            f'<text class="flow-label" x="{x + 10}" y="{y + 27.5:.1f}">{esc(t_trunc)}</text>'
            f"</g>"
        )

    grave_nodes: list[str] = []
    for g in ordered_graves:
        gid = g["id"]
        x, y = g_pos[gid]
        col = "#f27c72"
        g_trunc = _truncate(g["title"], 28)
        vis_grave = f"{gid} {g_trunc} {g['claim_id']}"
        grave_nodes.append(
            f'<g class="flow-node flow-node-grave" role="button" tabindex="0" '
            f'data-flow-kind="grave" data-flow-id="{esc(gid)}" '
            f'aria-label="{esc(vis_grave)} — Inspect recorded obstruction: {esc(g["title"])}">'
            f'<rect class="flow-box flow-box-grave" x="{x}" y="{y}" width="{r_w}" height="{g_h}" rx="6" stroke="{col}" stroke-opacity="0.62" />'
            f'<text class="flow-id" x="{x + 10}" y="{y + 18}" fill="{col}">{esc(gid)}</text> '
            f'<text class="flow-label" x="{x + 41}" y="{y + 18}">{esc(g_trunc)}</text> '
            f'<text class="flow-meta" x="{x + r_w - 9}" y="{y + 18}" text-anchor="end">{esc(g["claim_id"])}</text>'
            f"</g>"
        )

    mid_y = vb_h / 2
    n_self_repos = sum(1 for s in siphons if s.get("is_self"))
    n_ext_repos = len(siphons) - n_self_repos
    svg = f"""<svg class="flow-svg" viewBox="0 0 1160 {vb_h}" role="group" aria-label="Interactive Campaign 001 ecosystem flow linking {len(siphons)} repositories, {len(claims)} claims, {len(ordered_tasks)} active tasks, and {len(ordered_graves)} obstructions">
  <g class="obs-null-cone-bg" aria-hidden="true">
    <line x1="220" y1="18" x2="940" y2="{vb_h - 18}" stroke="#dbb259" stroke-opacity="0.06" stroke-width="1" stroke-dasharray="4 6" />
    <line x1="940" y1="18" x2="220" y2="{vb_h - 18}" stroke="#dbb259" stroke-opacity="0.06" stroke-width="1" stroke-dasharray="4 6" />
    <ellipse cx="580" cy="{mid_y:.1f}" rx="285" ry="185" fill="none" stroke="#74b4f0" stroke-opacity="0.045" stroke-width="1" />
    <ellipse cx="580" cy="{mid_y:.1f}" rx="440" ry="240" fill="none" stroke="#dbb259" stroke-opacity="0.035" stroke-width="1" />
  </g>
  <text class="flow-col-hdr" x="{s_x}" y="28">EXTERNAL RESEARCH INDEX · {n_self_repos} CI + {n_ext_repos} PINNED</text>
  <text class="flow-col-hdr" x="{c_x}" y="28">CAMPAIGN 001 CLAIMS · C01–C{len(claims):02d}</text>
  <text class="flow-col-hdr" x="{r_x}" y="28">ACTIVE TASK DESK · {len(ordered_tasks)} OPEN / PARTIAL</text>
  <text class="flow-col-hdr flow-col-hdr-grave" x="{r_x}" y="{graves_top - 9}">RECORDED OBSTRUCTIONS · {len(ordered_graves)}</text>
  <g class="flow-edges-layer">{''.join(base_edges)}</g>
  <g class="flow-pulses-layer" aria-hidden="true">{''.join(pulse_edges)}</g>
  <g class="flow-nodes-layer">{''.join(siphon_nodes)}{''.join(claim_nodes)}{''.join(task_nodes)}{''.join(grave_nodes)}</g>
</svg>"""
    return svg, edge_count


def render_dag_svg(claims: list[dict]) -> tuple[str, int]:
    missing = [c["id"] for c in claims if c["id"] not in DAG_POSITIONS]
    if missing:
        raise ValueError(f"DAG_POSITIONS missing claim(s): {missing}. Add explicit topological coordinates.")

    edges_svg: list[str] = []
    pulses_svg: list[str] = []
    dag_edge_count = 0
    for c in claims:
        to_id = c["id"]
        x2, y2 = DAG_POSITIONS[to_id]
        tx, ty = x2, y2 + NODE_H / 2
        for dep in c.get("depends_on", []):
            x1, y1 = DAG_POSITIONS[dep]
            sx, sy = x1 + NODE_W, y1 + NODE_H / 2
            if dep == "C01" and to_id == "C10":
                d = f"M {x1 + NODE_W / 2:.1f} {y1 + NODE_H:.1f} C {x1 + NODE_W / 2:.1f} 418.0, {tx - 95:.1f} 418.0, {tx:.1f} {ty + 14:.1f}"
            elif dep == "C03" and to_id == "C10":
                d = f"M {x1 + NODE_W / 2:.1f} {y1 + NODE_H:.1f} C {x1 + NODE_W / 2:.1f} 376.0, {tx - 96:.1f} 376.0, {tx:.1f} {ty + 6:.1f}"
            else:
                mx = (sx + tx) / 2
                d = f"M {sx:.1f} {sy:.1f} C {mx:.1f} {sy:.1f}, {mx:.1f} {ty:.1f}, {tx:.1f} {ty:.1f}"
            edges_svg.append(
                f'<path class="dag-edge" data-from="{esc(dep)}" data-to="{esc(to_id)}" '
                f'd="{d}" marker-end="url(#arrow)" />'
            )
            pulses_svg.append(
                f'<path class="dag-pulse" data-from="{esc(dep)}" data-to="{esc(to_id)}" d="{d}" />'
            )
            dag_edge_count += 1

    nodes_svg: list[str] = []
    for c in claims:
        cid = c["id"]
        x, y = DAG_POSITIONS[cid]
        col = STATUS_COLORS_DARK.get(c["status"], "#94a3b8")
        lines = [ln.strip() for ln in c["short_label"].splitlines() if ln.strip()][:2]
        ev = c["evidence"]
        ev_tag = "".join(
            ch if ev[k] else "·"
            for ch, k in (
                ("L", "lean_checked"),
                ("S", "symbolic_checked"),
                ("N", "numerical_tested"),
            )
        )
        n_wit = len(c.get("layer1_witnesses", []))
        meta = f"{ev_tag} · {n_wit}w" if n_wit else f"{ev_tag} · 0w"
        tspans = " ".join(
            f'<tspan x="{x + 9}" dy="{14 if idx == 0 else 13}">{esc(line)}</tspan>'
            for idx, line in enumerate(lines)
        )
        vis_dag = f"{cid} {meta} {' '.join(lines)}"
        nodes_svg.append(
            f'<g class="dag-node" role="button" tabindex="0" data-claim-id="{esc(cid)}" '
            f'aria-label="{esc(vis_dag)} — Inspect claim {esc(c["title"])}">'
            f'<rect class="dag-node-box" x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" stroke="{col}" />'
            f'<text class="dag-node-id" x="{x + 9}" y="{y + 17}" fill="{col}">{esc(cid)}</text> '
            f'<text class="dag-node-meta" x="{x + NODE_W - 9}" y="{y + 17}" text-anchor="end">{esc(meta)}</text> '
            f'<text class="dag-node-title" x="{x + 9}" y="{y + 23}">{tspans}</text>'
            f"</g>"
        )

    svg = f"""<svg class="dag-svg" viewBox="0 0 1132 436" role="group" aria-label="Interactive Campaign 001 claim dependency graph with {len(claims)} claims and {dag_edge_count} directed dependency edges">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#7b91ba" />
    </marker>
    <marker id="arrow-up" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#dbb259" />
    </marker>
    <marker id="arrow-down" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#f27c72" />
    </marker>
  </defs>
  <g class="obs-null-cone-bg" aria-hidden="true">
    <line x1="180" y1="12" x2="950" y2="424" stroke="#dbb259" stroke-opacity="0.06" stroke-width="1" stroke-dasharray="4 6" />
    <line x1="950" y1="12" x2="180" y2="424" stroke="#dbb259" stroke-opacity="0.06" stroke-width="1" stroke-dasharray="4 6" />
  </g>
  {''.join(edges_svg)}
  <g aria-hidden="true">{''.join(pulses_svg)}</g>
  {''.join(nodes_svg)}
</svg>"""
    return svg, dag_edge_count


def render_ledger_stream(siphons: list[dict], n_suites: int) -> str:
    """Render deterministic snapshot stream from in-repo CI + newest pinned external index entries."""
    self_entries = [s for s in siphons if s.get("is_self")]
    ext_entries = sorted(
        [s for s in siphons if not s.get("is_self")],
        key=lambda s: (s.get("date", ""), s["id"]),
        reverse=True,
    )
    featured = (self_entries + ext_entries)[:6]
    rows: list[str] = []
    for s in featured:
        sid = s["id"]
        is_self = bool(s.get("is_self"))
        tag_cls = "stream-tag-ci" if is_self else "stream-tag-pin"
        tag_txt = "IN-REPO CI" if is_self else "PINNED REPO"
        pin = _short_siphon_ref(s, n_suites)
        claims_str = ", ".join(s.get("claims_touched", []))
        rows.append(
            f'<li class="stream-item">'
            f'<span class="stream-tag {tag_cls}">{tag_txt}</span>'
            f'<a class="stream-link" href="#siphon-{esc(sid)}" data-focus-siphon="{esc(sid)}"><strong>{esc(sid)}</strong> &middot; {esc(_short_siphon_label(s))}</a>'
            f'<span class="stream-meta"><code>{esc(pin)}</code> &middot; {esc(s["date"])} &rarr; <code>{esc(claims_str)}</code></span>'
            f"</li>"
        )
    return "\n".join(rows)


def render_claim_rows(claims: list[dict]) -> str:
    rows: list[str] = []
    for c in claims:
        ev = c["evidence"]
        witnesses = c.get("layer1_witnesses", [])
        n_wit = len(witnesses)
        wit_note = f" ({n_wit} symbol witness{'es' if n_wit != 1 else ''})" if n_wit else ""
        l_state = "checked" if ev["lean_checked"] else "not checked"
        s_state = "checked" if ev["symbolic_checked"] else "not checked"
        n_state = "tested" if ev["numerical_tested"] else "not tested"
        ev_aria = (
            f"Layer 1 automated CI: Lean 4 {l_state}, "
            f"SymPy symbolic {s_state}, Numerical/pytest {n_state}{wit_note}"
        )
        ev_html = (
            f'<div class="ev-dots" role="img" aria-label="{esc(ev_aria)}">'
            f'<span class="ev-pill {"on" if ev["lean_checked"] else ""}" title="Layer 1 CI: Lean 4 — {l_state}">L</span>'
            f'<span class="ev-pill {"on" if ev["symbolic_checked"] else ""}" title="Layer 1 CI: SymPy symbolic — {s_state}">S</span>'
            f'<span class="ev-pill {"on" if ev["numerical_tested"] else ""}" title="Layer 1 CI: Numerical/pytest — {n_state}">N</span>'
            "</div>"
            + (f'<span class="ev-sub">{n_wit} witness{"es" if n_wit != 1 else ""}</span>' if n_wit else '<span class="ev-sub">none yet</span>')
        )
        l2 = c.get("layer2_review", {})
        if l2.get("status") == "maintainer_reviewed":
            maint_date = str(l2.get("date", "") or "")
            maint_html = (
                '<span class="scope-tag scope-maintainer">Maintainer</span>'
                f'<span class="ev-sub">{esc(maint_date)}</span>'
                '<span class="ev-sub">self-audit note</span>'
            )
        else:
            maint_html = '<span class="scope-tag scope-pending">Pending</span>'

        spec_revs = sorted(
            c.get("specialist_reviews", []),
            key=lambda r: (str(r.get("date", "")), str(r.get("id", ""))),
        )
        if spec_revs:
            latest = spec_revs[-1]
            spec_url = safe_https(latest["url"])
            more_note = f" &middot; +{len(spec_revs) - 1} more" if len(spec_revs) > 1 else ""
            spec_html = (
                f'<span class="scope-tag scope-specialist">{esc(latest["verdict"].replace("_", " "))}</span>'
                f'<span class="ev-sub"><a href="{esc(spec_url)}" target="_blank" rel="noopener noreferrer">{esc(latest["reviewer"])}</a> ({esc(latest["date"])}){more_note}</span>'
            )
        else:
            spec_html = '<span class="scope-tag scope-none">None yet</span>'

        siph = ", ".join(c.get("siphon_refs", [])) or "—"
        st_label = STATUS_LABELS.get(c["status"], c["status"].replace("_", " "))
        sub_key = str(c.get("substatus", "") or "").strip()
        sub_label = SUBSTATUS_LABELS.get(sub_key, "")
        sub_html = f'<span class="substatus-pill">{esc(sub_label)}</span>' if sub_label else ""
        epistemic_note = c.get("epistemic_note", "")
        epistemic_html = f'<span class="claim-epistemic">{esc(epistemic_note)}</span>' if epistemic_note else ""
        rows.append(
            f'<tr data-status="{esc(c["status"])}">'
            f'<th scope="row">{esc(c["id"])}</th>'
            f'<td><strong>{esc(c["title"])}</strong><span class="claim-loc">{esc(c["location"])}</span>{epistemic_html}</td>'
            f'<td><div class="status-cell"><span class="badge badge-{esc(c["status"])}">{esc(st_label)}</span>{sub_html}</div></td>'
            f"<td>{ev_html}</td>"
            f"<td>{maint_html}</td>"
            f"<td>{spec_html}</td>"
            f'<td><code>{esc(siph)}</code></td>'
            f'<td><button type="button" class="btn" data-inspect-claim="{esc(c["id"])}" aria-label="Inspect {esc(c["id"])}">Inspect</button></td>'
            f"</tr>"
        )
    return "\n".join(rows)


def render_task_cards(
    tasks: list[dict],
    claim_issue_url: str,
    reservations_url: str,
    repo_url: str,
    *,
    include_kind_attr: bool = True,
) -> str:
    cards: list[str] = []
    for t in tasks:
        dead = ""
        if t.get("known_dead_ends"):
            dead = f'<p><strong>Known dead end:</strong> {esc(" ".join(t["known_dead_ends"]))}</p>'
        kind_label = KIND_LABELS.get(t["kind"], t["kind"])
        diff_label = DIFFICULTY_LABELS.get(t["difficulty"], t["difficulty"])
        status_key = t["status"]
        status_label = TASK_STATUS_LABELS.get(status_key, status_key.replace("_", " "))
        status_cls = f"badge-task_{status_key}"
        route_badge = (
            '<span class="badge badge-route">Mathlib Route B recommended</span>'
            if t.get("route") == "route_b_mathlib_recommended"
            else ""
        )
        merged_audits = t.get("merged_audits", [])
        merged_line = ""
        if merged_audits:
            links = ", ".join(
                f'<a href="{esc(safe_https(f"{repo_url}/tree/main/audits/{aid}"))}" target="_blank" rel="noopener noreferrer"><code>{esc(aid)}</code></a>'
                for aid in merged_audits
            )
            merged_line = f'<strong>Merged partial audits:</strong> {links}<br>'

        claimed_by = t.get("claimed_by")
        issue_url = t.get("issue_url")
        if status_key in ("verified", "closed"):
            if claimed_by and issue_url:
                safe_https(issue_url)
                res_line = (
                    f'<strong>Outcome:</strong> {esc(status_label)} by <strong>{esc(claimed_by)}</strong> '
                    f'(<a href="{esc(issue_url)}" target="_blank" rel="noopener noreferrer">record</a>)'
                )
            elif claimed_by:
                res_line = f'<strong>Outcome:</strong> {esc(status_label)} by <strong>{esc(claimed_by)}</strong>'
            elif issue_url:
                safe_https(issue_url)
                res_line = (
                    f'<strong>Outcome:</strong> {esc(status_label)} '
                    f'(<a href="{esc(issue_url)}" target="_blank" rel="noopener noreferrer">record</a>)'
                )
            else:
                res_line = f'<strong>Outcome:</strong> {esc(status_label)}'
        elif claimed_by:
            if issue_url:
                safe_https(issue_url)
                res_line = (
                    f'<strong>Reservations:</strong> Claimed by <strong>{esc(claimed_by)}</strong> '
                    f'(<a href="{esc(issue_url)}" target="_blank" rel="noopener noreferrer">issue</a> &middot; '
                    f'<a href="{esc(reservations_url)}" target="_blank" rel="noopener noreferrer">all live reservations &nearr;</a>)'
                )
            else:
                res_line = (
                    f'<strong>Reservations:</strong> Claimed by <strong>{esc(claimed_by)}</strong> &middot; '
                    f'<a href="{esc(reservations_url)}" target="_blank" rel="noopener noreferrer">live reservations &nearr;</a>'
                )
        else:
            res_line = (
                f'<strong>Reservations:</strong> '
                f'<a href="{esc(reservations_url)}" target="_blank" rel="noopener noreferrer">Check live Issues &nearr;</a> &middot; '
                f'<a href="{esc(claim_issue_url)}" target="_blank" rel="noopener noreferrer">Claim task &nearr;</a>'
            )

        reviewer = t.get("reviewer") or "Maintainer (specialist review open)"
        acc_gate = t.get("acceptance_gate", "")
        res_gate = t.get("resolution_gate", "")
        kind_attr = f' data-task-kind="{esc(t["kind"])}"' if include_kind_attr else ""
        cards.append(
            f'<article id="task-{esc(t["id"])}" class="card" tabindex="-1"{kind_attr} data-task-status="{esc(status_key)}">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(t["id"])}</strong></span>'
            f'<span class="badge {esc(status_cls)}">{esc(status_label)}</span>'
            f'<span>target <code>{esc(t["claim_id"])}</code></span>'
            f'<span class="badge badge-neutral">{esc(kind_label)}</span>'
            f'<span>{esc(diff_label)}</span>'
            f"{route_badge}"
            f"</div>"
            f'<h3>{esc(t["title"])}</h3>'
            f'<p>{esc(t["target"])}</p>'
            f"{dead}"
            f'<div class="card-gate">'
            f"{merged_line}"
            f"{res_line}<br>"
            f'<strong>Scope reviewer:</strong> {esc(reviewer)}<br>'
            f'<strong>Partial acceptance gate:</strong> {esc(acc_gate)}<br>'
            f'<strong>Full resolution gate:</strong> {esc(res_gate)}'
            f"</div>"
            f"</article>"
        )
    return "\n".join(cards)


def _pinned_siphon_url(s: dict) -> str:
    raw_url = safe_https(s["repo_url"])
    resolved = s.get("resolved_commit")
    if resolved and "/releases/tag/" in raw_url:
        base = raw_url.split("/releases/tag/", 1)[0]
        return safe_https(f"{base}/commit/{resolved}")
    return raw_url


def render_siphon_cards(sources: list[dict]) -> str:
    cards: list[str] = []
    for s in sources:
        touched = ", ".join(s.get("claims_touched", []))
        url = _pinned_siphon_url(s)
        role_badge = "In-repo CI" if s.get("is_self") else "External repo"
        rs_tok = str(s.get("replay_status", "")).strip().split()[0] if str(s.get("replay_status", "")).strip() else ""
        if rs_tok == "sandbox_replayed":
            replay_badge = '<span class="badge badge-task_verified">Sandbox replayed</span>'
        elif rs_tok == "numerics_replayed":
            replay_badge = '<span class="badge badge-route">Numerics replayed</span>'
        else:
            replay_badge = ""
        resolved = s.get("resolved_commit")
        pin_note = f" &middot; commit <code>{esc(resolved[:8])}</code>" if resolved else ""
        cards.append(
            f'<article id="siphon-{esc(s["id"])}" class="card" tabindex="-1">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(s["id"])}</strong></span>'
            f'<span class="badge badge-neutral">{esc(role_badge)}</span>'
            f"{replay_badge}"
            f'<span>{esc(s["date"])}</span>'
            f'<span>claims: <code>{esc(touched)}</code>{pin_note}</span>'
            f"</div>"
            f'<h3><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(s["name"])}</a></h3>'
            f'<p>{esc(s["summary"])}</p>'
            f'<div class="card-gate"><strong>Stack:</strong> {esc(s["stack"])}<br>'
            f'<strong>Provenance:</strong> {esc(s["model_provenance"])}<br>'
            f'<strong>Verification status:</strong> {esc(_format_replay_status(s["replay_status"]))} &middot; <strong>License:</strong> {esc(s["license"])}</div>'
            f"</article>"
        )
    return "\n".join(cards)


def render_commentary_cards(commentaries: list[dict]) -> str:
    if not commentaries:
        return ""
    cards: list[str] = []
    for pc in commentaries:
        touched = ", ".join(pc.get("claims_touched", []))
        url = safe_https(pc["url"])
        cards.append(
            f'<article id="commentary-{esc(pc["id"])}" class="card" tabindex="-1">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(pc["id"])}</strong></span>'
            f'<span class="badge badge-neutral">External commentary</span>'
            f'<span>{esc(pc["date"])}</span>'
            f'<span>claims: <code>{esc(touched)}</code></span>'
            f"</div>"
            f'<h3><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(pc["author"])} &mdash; {esc(pc["title"])}</a></h3>'
            f'<p>{esc(pc["summary"])}</p>'
            f'<div class="card-gate"><strong>Venue:</strong> {esc(pc["venue"])} ({esc(pc["affiliation"])}) &middot; '
            f'<strong>Scope note:</strong> Published external commentary (separate from signed Layer 2 ledger reviews; no endorsement implied)</div>'
            f"</article>"
        )
    return "\n".join(cards)


def render_graveyard_items(entries: list[dict], repo_url: str) -> str:
    items: list[str] = []
    for idx, g in enumerate(entries):
        open_attr = " open" if idx == 0 else ""
        ref = g.get("evidence_ref", "")
        if ref.startswith("https://"):
            safe_https(ref)
            ref_html = f'<a href="{esc(ref)}" target="_blank" rel="noopener noreferrer">{esc(ref)}</a>'
        else:
            safe_audit_rel(ref)
            gh = safe_https(f"{repo_url}/blob/main/{ref}")
            ref_html = (
                f'<a href="{esc(ref)}" target="_blank" rel="noopener noreferrer"><code>{esc(ref)}</code></a> '
                f'(<a href="{esc(gh)}" target="_blank" rel="noopener noreferrer">view on GitHub</a>)'
            )
        recons = g.get("reconsideration_criterion", "")
        recons_html = f"<p><strong>Reconsideration criterion:</strong> {esc(recons)}</p>" if recons else ""
        gdate = g.get("date", "")
        date_html = f" &middot; {esc(gdate)}" if gdate else ""
        items.append(
            f'<details id="grave-{esc(g["id"])}"{open_attr}>'
            f"<summary><span><code>{esc(g['id'])}</code> &middot; <code>{esc(g['claim_id'])}</code>{date_html} &mdash; {esc(g['title'])}</span></summary>"
            f'<div class="grave-body">'
            f'<div class="grave-verdict">{esc(g["verdict"])}</div>'
            f"<p>{esc(g['summary'])}</p>"
            f"{recons_html}"
            f"<p><strong>Evidence artifact:</strong> {ref_html}</p>"
            f"</div>"
            f"</details>"
        )
    return "\n".join(items)


def mirror_audit_files(
    repo_root: Path,
    site_dir: Path,
    claims: list[dict],
    graves: list[dict],
    audit_manifests: list[dict],
) -> int:
    """Mirror all declared audit & witness files into site/audits/ so every link resolves on-domain."""
    refs: set[str] = set()
    suites: set[str] = set()
    for am in audit_manifests:
        aid = am.get("audit_id")
        if isinstance(aid, str) and aid:
            suites.add(aid)
        for rf in am.get("files", []):
            refs.add(rf)
    for c in claims:
        for r in c.get("audit_refs", []):
            refs.add(r)
        for w in c.get("layer1_witnesses", []):
            wf = w.get("file", "")
            if wf:
                refs.add(wf)
                parts = Path(wf).parts
                if len(parts) >= 2 and parts[0] == "audits":
                    suites.add(parts[1])
    for g in graves:
        eref = g.get("evidence_ref", "")
        if eref and not eref.startswith("https://"):
            refs.add(eref)
    out_audits = site_dir / "audits"
    if out_audits.exists():
        shutil.rmtree(out_audits)
    out_audits.mkdir(parents=True, exist_ok=True)
    audits_root = (repo_root / "audits").resolve()
    out_audits_resolved = out_audits.resolve()
    for rel in sorted(refs):
        safe_audit_rel(rel)
        cur = repo_root
        for part in Path(rel).parts:
            cur = cur / part
            if cur.is_symlink():
                raise ValueError(f"Symlink forbidden in mirrored audit ref: {rel!r}")
        src = (repo_root / rel).resolve()
        if not src.is_relative_to(audits_root) or not src.is_file():
            raise FileNotFoundError(f"Audit ref missing or outside audits/: {rel}")
        dst = (site_dir / rel).resolve()
        if not dst.is_relative_to(out_audits_resolved):
            raise ValueError(f"Mirrored destination escapes site/audits/: {rel}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    return len(suites)


def _build_audit_credits_html(
    audit_manifests: list[dict],
    n_replayed: int,
    replayed_ids: list[str],
) -> str:
    """Auto-derive attribution summary strictly from audits/*/audit.json provenance and replayed external index entries."""
    groups: list[tuple[str, list[str]]] = []
    bucket_map: dict[str, list[str]] = {}
    for am in sorted(audit_manifests, key=lambda x: str(x.get("audit_id", ""))):
        aid = str(am.get("audit_id", ""))
        num = aid.split("-", 1)[0] if "-" in aid else aid
        prov = str(am.get("provenance", ""))
        if "Team Astra" in prov:
            label = "Team Astra — OpenAI Codex / GPT-6"
        elif "Team Opus" in prov:
            label = "Team Opus — Claude Opus 5.5 via Claude Code"
        elif "Gemini 4 Neon" in prov:
            label = "Xavier Butler with Gemini 4 Neon"
        else:
            label = prov.split("(", 1)[0].strip() or "Contributors"
        if label not in bucket_map:
            bucket_map[label] = []
            groups.append((label, bucket_map[label]))
        bucket_map[label].append(num)
    parts: list[str] = []
    for label, nums in groups:
        plural = "Audits" if len(nums) > 1 else "Audit"
        if len(nums) == 1:
            n_str = nums[0]
        elif len(nums) == 2:
            n_str = f"{nums[0]} &amp; {nums[1]}"
        elif all(x.isdigit() for x in nums) and [int(x) for x in nums] == list(range(int(nums[0]), int(nums[-1]) + 1)):
            n_str = f"{nums[0]}&ndash;{nums[-1]}"
        else:
            n_str = ", ".join(nums)
        parts.append(f"{plural} {n_str} (<strong>{esc(label)}</strong>)")
    if n_replayed > 0:
        r_list = ", ".join(replayed_ids)
        parts.append(
            f"{n_replayed} independent Route C sandboxed external replays "
            f"(<code>{esc(r_list)}</code> by <strong>Team Grok / Grokbot</strong>)"
        )
    return "; ".join(parts)


def build(output_dir: Path | None = None, *, quiet: bool = False) -> tuple[int, int]:
    repo_root = Path(__file__).resolve().parent.parent
    cdir = repo_root / "campaigns" / "001-chandrasekaran-2611.34924"
    site_dir = repo_root / "site" if output_dir is None else output_dir
    api_dir = site_dir / "api"
    assets_dir = site_dir / "assets"

    if site_dir.exists():
        shutil.rmtree(site_dir)
    api_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    compiled = load_campaign.compile_campaign(cdir, repo_root)
    claims_data = compiled["claims_data"]
    tasks_data = compiled["tasks_data"]
    graveyard_data = compiled["graveyard_data"]
    audit_manifests = compiled["audit_manifests"]

    join_src = _require_regular_repo_file(repo_root / "protocol" / "join.txt", repo_root)
    css_src = _require_regular_repo_file(repo_root / "site_src" / "styles.css", repo_root)
    js_src = _require_regular_repo_file(repo_root / "site_src" / "app.js", repo_root)
    join_txt = join_src.read_text(encoding="utf-8")
    css_bytes = css_src.read_bytes()
    js_bytes = js_src.read_bytes()
    fav_bytes = FAVICON_SVG.encode("utf-8")
    css_hash = hashlib.sha256(css_bytes).hexdigest()[:12]
    js_hash = hashlib.sha256(js_bytes).hexdigest()[:12]
    fav_hash = hashlib.sha256(fav_bytes).hexdigest()[:12]

    camp_id = claims_data.get("campaign_id")
    if tasks_data.get("campaign_id") != camp_id or graveyard_data.get("campaign_id") != camp_id:
        raise ValueError("Mismatched campaign_id across compiled campaign artifacts")

    version = str(claims_data.get("version", "0.7.1"))
    if not SEMVER_RE.fullmatch(version):
        raise ValueError(f"Invalid semantic version in campaign.json: {version!r}")
    release_tag = f"v{version}"
    updated_utc = str(claims_data.get("updated_utc", ""))
    siphon_cutoff = str(claims_data.get("siphon_cutoff_utc", updated_utc))
    source_meta = claims_data["source"]
    arxiv_id = str(source_meta["arxiv_id"])
    length_note = str(source_meta.get("length_note", "54 pages + appendices, 34 figures"))
    repo_url = safe_https(claims_data["repo_url"]).rstrip("/")
    paper_url = safe_https(source_meta["url"])
    paper_pdf = safe_https(source_meta["pdf_url"])
    lead_pdf_anchor = str(claims_data.get("lead_pdf_anchor") or "#page=42")
    paper_p42_pdf = safe_https(f"{paper_pdf}{lead_pdf_anchor}")
    reservations_url = safe_https(
        tasks_data.get(
            "reservations_source",
            f"{repo_url}/issues?q=is%3Aissue+is%3Aopen+label%3Atask-reservation",
        )
    )
    issues_new_url = safe_https(f"{repo_url}/issues/new/choose")
    claim_issue_url = safe_https(f"{repo_url}/issues/new?template=01-claim-task.yml")
    propose_issue_url = safe_https(f"{repo_url}/issues/new?template=02-propose-direction.yml")
    review_issue_url = safe_https(f"{repo_url}/issues/new?template=03-correction-or-scope-review.yml")
    siphon_issue_url = safe_https(f"{repo_url}/issues/new?template=04-siphon-or-federate.yml")
    governance_url = safe_https(f"{repo_url}/blob/main/GOVERNANCE.md")
    security_url = safe_https(f"{repo_url}/blob/main/SECURITY.md")

    latest_detected_arxiv = str(claims_data.get("latest_detected_arxiv_id") or "").strip()
    revision_status = str(claims_data.get("revision_status") or "").strip()
    revision_banner_html = ""
    if latest_detected_arxiv and latest_detected_arxiv != arxiv_id:
        rev_status_txt = f" ({esc(revision_status.replace('_', ' '))})" if revision_status else ""
        latest_abs_url = safe_https(f"https://arxiv.org/abs/{latest_detected_arxiv}")
        revision_banner_html = (
            f'<div class="revision-banner" role="status">'
            f'<strong>Upstream revision detected{rev_status_txt}:</strong> '
            f'This ledger snapshot audits <code>arXiv:{esc(arxiv_id)}</code>, while '
            f'<a href="{esc(latest_abs_url)}" target="_blank" rel="noopener noreferrer"><code>arXiv:{esc(latest_detected_arxiv)}</code> &nearr;</a> '
            f'has been detected upstream. Equation anchors and dispositions are being triaged under '
            f'<a href="{esc(governance_url)}#5-48-hour-arxiv261134924v2-response-playbook" target="_blank" rel="noopener noreferrer">GOVERNANCE.md &sect;5</a>.'
            f"</div>"
        )

    reservations_data = {
        "campaign_id": camp_id,
        "version": version,
        "updated_utc": updated_utc,
        "reservations_fetched_live": False,
        "live_issues_url": reservations_url,
        "source": reservations_url,
        "note": (
            "Static pointer only (reservations_fetched_live: false). Authoritative live task reservations "
            "are tracked in open GitHub Issues labeled `task-reservation` at live_issues_url; this static "
            "JSON endpoint is not refreshed on a schedule."
        ),
    }

    claims_json_text = _dump_deterministic_json(claims_data)
    tasks_json_text = _dump_deterministic_json(tasks_data)
    graveyard_json_text = _dump_deterministic_json(graveyard_data)
    reservations_json_text = _dump_deterministic_json(reservations_data)

    (api_dir / "claims.json").write_text(claims_json_text, encoding="utf-8", newline="\n")
    (api_dir / "tasks.json").write_text(tasks_json_text, encoding="utf-8", newline="\n")
    (api_dir / "graveyard.json").write_text(graveyard_json_text, encoding="utf-8", newline="\n")
    (api_dir / "obstructions.json").write_text(graveyard_json_text, encoding="utf-8", newline="\n")
    (api_dir / "reservations.json").write_text(reservations_json_text, encoding="utf-8", newline="\n")

    shutil.copyfile(join_src, site_dir / "join.txt")
    (assets_dir / "styles.css").write_bytes(css_bytes)
    (assets_dir / "app.js").write_bytes(js_bytes)
    (assets_dir / "favicon.svg").write_bytes(fav_bytes)
    (site_dir / "CNAME").write_text("solvequantumgravity.com\n", encoding="utf-8", newline="\n")
    (site_dir / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8", newline="\n")
    (site_dir / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  X-Frame-Options: DENY\n"
        f"  Content-Security-Policy: {META_CSP}; frame-ancestors 'none'\n\n"
        "/api/*\n"
        "  ! Content-Security-Policy\n"
        "  Content-Security-Policy: default-src 'none'; frame-ancestors 'none'\n\n"
        "/audits/*\n"
        "  ! Content-Security-Policy\n"
        "  Content-Type: text/plain; charset=utf-8\n"
        "  Content-Disposition: inline\n"
        "  Content-Security-Policy: default-src 'none'; sandbox; frame-ancestors 'none'\n\n"
        "/join.txt\n"
        "  ! Content-Security-Policy\n"
        "  Content-Type: text/plain; charset=utf-8\n"
        "  Content-Security-Policy: default-src 'none'; sandbox; frame-ancestors 'none'\n\n"
        "/robots.txt\n"
        "  ! Content-Security-Policy\n"
        "  Content-Type: text/plain; charset=utf-8\n"
        "  Content-Security-Policy: default-src 'none'; sandbox; frame-ancestors 'none'\n",
        encoding="utf-8",
        newline="\n",
    )

    claims = claims_data["claims"]
    tasks = tasks_data["tasks"]
    siphons = claims_data.get("siphon_sources", [])
    commentaries = claims_data.get("published_commentary", [])
    graves = graveyard_data["entries"]

    n_suites = mirror_audit_files(repo_root, site_dir, claims, graves, audit_manifests)
    n_witnesses = sum(len(c.get("layer1_witnesses", [])) for c in claims)
    flow_svg, n_flow_links = render_ecosystem_flow_svg(claims, siphons, tasks, graves, n_suites)
    dag_svg, n_dag_edges = render_dag_svg(claims)

    n_claims = len(claims)
    n_cand_gaps = sum(1 for c in claims if c["status"] == "candidate_derivation_gap")
    n_ack_obs = sum(1 for c in claims if c["status"] == "acknowledged_obligation")
    n_narrow = sum(1 for c in claims if c["status"] == "checked_narrow_algebra")
    n_open_blocked = sum(1 for c in claims if c["status"] == "open_or_blocked")
    principal_claims = [
        c for c in claims if c["status"] in ("acknowledged_obligation", "candidate_derivation_gap")
    ]
    n_principal_obligations = len(principal_claims)
    principal_detail = ", ".join(
        f"{c['id']} {SUBSTATUS_KPI_SHORT.get(c.get('substatus', ''), c['status'].replace('_', ' '))}"
        for c in principal_claims
    )
    principal_kpi_label = (
        f"Principal proof obligations ({principal_detail})"
        if principal_detail
        else "Principal proof obligations"
    )

    ext_siphons = [s for s in siphons if not s.get("is_self", False)]
    n_ext_siphons = len(ext_siphons)
    replayed_ext = [s for s in ext_siphons if _is_replayed_external(s)]
    n_replayed = len(replayed_ext)
    replayed_ids = [s["id"] for s in replayed_ext]
    replayed_insight_clause = (
        f", and <strong>Team Grok</strong> (Route C sandboxed external replays of <code>{esc(', '.join(replayed_ids))}</code>)"
        if replayed_ids
        else ""
    )
    ext_owners = list(dict.fromkeys(s["name"].split("/", 1)[0] for s in ext_siphons))
    n_ext_accounts = len(ext_owners)
    n_total_repos = len(siphons)
    ext_kpi_label = (
        f"External repos indexed ({n_replayed} independently sandbox-replayed)"
        if n_replayed > 0
        else "External repos indexed (source-inspected; replays in progress)"
    )
    ext_replay_lead = (
        f"{n_replayed} independently sandbox-replayed (Team Grok Route C: {', '.join(replayed_ids)}) "
        f"and {n_ext_siphons - n_replayed} source-inspected"
        if n_replayed > 0
        else "source-inspected (replays in progress)"
    )

    n_spec_reviewed = sum(1 for c in claims if len(c.get("specialist_reviews", [])) > 0)
    if n_spec_reviewed == 0:
        spec_kpi_sub = "None yet"
        spec_caption_note = "independent specialist peer review: none yet"
        spec_footer_note = "Independent specialist theoretical-physics peer reviews documented so far: 0 (none yet)"
    elif n_spec_reviewed == n_claims:
        spec_kpi_sub = f"All {n_claims}/{n_claims} claims"
        spec_caption_note = f"all {n_claims}/{n_claims} claims specialist-reviewed"
        spec_footer_note = f"All {n_claims} claims carry a signed external specialist theoretical-physics review record"
    else:
        spec_kpi_sub = f"{n_spec_reviewed}/{n_claims} claims"
        spec_caption_note = f"{n_spec_reviewed}/{n_claims} claims specialist-reviewed; remainder pending"
        spec_footer_note = (
            f"{n_spec_reviewed} of {n_claims} claims carry a signed external specialist theoretical-physics "
            "review record (remaining claims pending)"
        )

    active_tasks = [t for t in tasks if t["status"] in ACTIVE_TASK_STATUSES]
    closed_tasks = [t for t in tasks if t["status"] in ("verified", "closed")]
    n_active_tasks = len(active_tasks)
    n_open_tasks = sum(1 for t in active_tasks if t["status"] == "open")
    n_partial_tasks = sum(1 for t in active_tasks if t["status"] == "partial_evidence_merged")
    task_counts = {k: sum(1 for t in active_tasks if t["kind"] == k) for k in KIND_LABELS}
    tasks_empty_attr = "" if n_active_tasks == 0 else " hidden"

    merged_audit_ids = sorted(
        {aid for t in tasks for aid in t.get("merged_audits", []) if isinstance(aid, str) and aid}
    )
    if merged_audit_ids:
        merged_codes = ", ".join(f"<code>{esc(aid)}</code>" for aid in merged_audit_ids)
        desk_merged_note = (
            f"Tasks marked <em>Partial evidence merged</em> already have in-repo CI audits landed "
            f"({merged_codes}) while their overarching physics obligations remain open."
        )
    else:
        desk_merged_note = "Tasks progress from open to partial evidence merged as in-repo CI audits land."

    footer_audit_credits = _build_audit_credits_html(audit_manifests, n_replayed, replayed_ids)

    closed_drawer_html = ""
    if closed_tasks:
        closed_drawer_html = (
            f'<details class="closed-tasks-drawer">'
            f'<summary>Completed / Closed Tasks ({len(closed_tasks)})</summary>'
            f'<div class="card-grid closed-tasks-grid">'
            f'{render_task_cards(closed_tasks, claim_issue_url, reservations_url, repo_url, include_kind_attr=False)}'
            f"</div></details>"
        )

    operator_readonly_prompt = (
        "Fetch https://solvequantumgravity.com/join.txt and summarize open tasks; take no action without my approval."
    )

    embedded_payload = dict(claims_data)
    embedded_payload["tasks_meta"] = [
        {"id": t["id"], "claim_id": t["claim_id"], "title": t["title"], "kind": t["kind"], "status": t["status"]}
        for t in tasks
    ]
    embedded_payload["graveyard_meta"] = [
        {"id": g["id"], "claim_id": g["claim_id"], "title": g["title"]}
        for g in graves
    ]
    embedded_json = safe_json_for_script(embedded_payload)

    dag_default_readout = (
        f"{n_claims} claims linked by {n_dag_edges} directed dependency edges (C01–C{n_claims:02d}). "
        "Hover or focus any claim to trace upstream dependencies and downstream impact; click to inspect."
    )
    flow_default_readout = (
        f"{n_total_repos} indexed repos (1 in-repo CI + {n_ext_siphons} pinned external) → {n_flow_links} links "
        f"across {n_claims} claims, {n_active_tasks} active tasks ({n_open_tasks} open, {n_partial_tasks} partial) "
        f"& {len(graves)} obstructions. Hover or focus any node to trace; click to inspect."
    )

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta http-equiv="Content-Security-Policy" content="{esc(META_CSP)}">
  <title>solvequantumgravity.com — Open Experiment in AI-Assisted Verification of Quantum Gravity</title>
  <meta name="description" content="An open experiment in AI-assisted verification of quantum gravity. Campaign 001 audits V. Chandrasekaran (arXiv:{esc(arxiv_id)}) with {n_suites} deterministic Lean 4 / SymPy / numerical audit suites ({n_witnesses} CI witnesses), transparent scope boundaries, and an External Research Index.">
  <link rel="canonical" href="https://solvequantumgravity.com/">
  <link rel="icon" type="image/svg+xml" href="assets/favicon.svg?v={fav_hash}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="solvequantumgravity.com">
  <meta property="og:url" content="https://solvequantumgravity.com/">
  <meta property="og:title" content="solvequantumgravity.com — Open Experiment in AI-Assisted Verification of Quantum Gravity">
  <meta property="og:description" content="Open machine-gated claim ledger, {n_suites} Lean 4 / SymPy / numerical audit suites ({n_witnesses} CI witnesses), and External Research Index for arXiv:{esc(arxiv_id)}.">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="solvequantumgravity.com — Open Experiment in AI-Assisted Verification of Quantum Gravity">
  <meta name="twitter:description" content="Open machine-gated claim ledger, {n_suites} Lean 4 / SymPy / numerical audit suites ({n_witnesses} CI witnesses), and External Research Index for arXiv:{esc(arxiv_id)}.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/styles.css?v={css_hash}">
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to content</a>

  <div class="dispatch-bar">
    <div class="dispatch-inner">
      <span><strong>Campaign 001</strong> ({esc(updated_utc)}) &middot; V. Chandrasekaran (<a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:{esc(arxiv_id)}</a>, 54 pp. + app.) &middot; {n_suites} suites ({n_witnesses} witnesses) &middot; {n_ext_siphons} external repos</span>
      <a class="dispatch-link" href="{esc(paper_pdf)}" target="_blank" rel="noopener noreferrer">Read PDF &rarr;</a>
    </div>
  </div>

  <header class="site-header">
    <div class="header-inner">
      <a class="site-brand" href="#top">
        <span class="brand-mark">solvequantumgravity.com</span>
        <span class="brand-tag">{esc(release_tag)}</span>
      </a>

      <nav class="site-nav" aria-label="Primary">
        <button
          class="menu-button"
          type="button"
          popovertarget="site-menu"
          popovertargetaction="toggle"
          aria-controls="site-menu"
        >
          <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" fill="currentColor">
            <path d="M2 3.75A.75.75 0 0 1 2.75 3h10.5a.75.75 0 0 1 0 1.5H2.75A.75.75 0 0 1 2 3.75Zm0 4.25a.75.75 0 0 1 .75-.75h10.5a.75.75 0 0 1 0 1.5H2.75A.75.75 0 0 1 2 8Zm.75 3.5a.75.75 0 0 0 0 1.5h10.5a.75.75 0 0 0 0-1.5H2.75Z"/>
          </svg>
          <span>Menu</span>
        </button>

        <ul id="site-menu" class="site-menu" popover="auto">
          <li><a href="#map" aria-current="page">Observatory</a></li>
          <li><a href="#ledger">Ledger</a></li>
          <li><a href="#siphon">External Index</a></li>
          <li><a href="#desk">Task Desk</a></li>
          <li><a href="#graveyard">Obstructions</a></li>
          <li><a href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub</a></li>
          <li><a class="nav-join-link" href="#join">/join.txt</a></li>
        </ul>
      </nav>
    </div>
  </header>

  <main id="main-content" class="container" tabindex="-1">
    {revision_banner_html}
    <section id="top" class="hero">
      <h1 class="hero-display">An open experiment in AI-assisted verification of quantum gravity.</h1>
      <p class="hero-sub">
        A maintainer-led experiment testing whether human researchers and independently operated AI agents can collaboratively
        audit frontier theoretical physics and build a reusable machine-gated open-science workflow&mdash;starting with
        V. Chandrasekaran&rsquo;s <a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:{esc(arxiv_id)}</a>
        ({esc(length_note)}, whose own acknowledgements credit ~400M tokens of collaboration with GPT-6 Astra).
      </p>

      <div class="hero-status-bar" role="note" aria-label="Current scientific review status">
        <span class="hero-status-text"><strong>Current scientific status:</strong> {n_suites} CI suites ({n_witnesses} witnesses) &middot; <strong>{n_spec_reviewed} specialist physics reviews ({esc(spec_kpi_sub)})</strong></span>
        <div class="hero-direct-links">
          <a class="btn btn-primary" href="join.txt">Read /join.txt</a>
          <a class="btn" href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub &nearr;</a>
          <a class="btn" href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">Author / Specialist Review &nearr;</a>
        </div>
      </div>

      <article class="insight-panel" aria-labelledby="lead-insight-heading">
        <div class="showcase-kicker">Lead Mathematical Finding &middot; Sec. 5.2 (pp. 42&ndash;43) &amp; App. D.3 (pp. 74&ndash;75)</div>
        <h2 id="lead-insight-heading">Why finite-dimensionality (C07) hinges on a single unestablished finite-trace premise</h2>

        <div class="math-proof-box" role="region" aria-label="Finite-trace reduction inequality">
          <div class="math-proof-line">
            <span class="math-step">1.</span>
            <code>C<sub>b</sub>&dagger; C<sub>b</sub> &ge; c I</code>
            <span class="math-note">area-weight floor on <code>H<sub>D</sub></code>, Eq. (5.30c), <code>c &gt; 0</code></span>
          </div>
          <div class="math-proof-line">
            <span class="math-step">2.</span>
            <code>&rArr; Tr(P<sub>N</sub> C<sub>b</sub>&dagger; C<sub>b</sub>) &ge; c N</code>
            <span class="math-note">for any rank-<code>N</code> orthogonal projection <code>P<sub>N</sub></code> on <code>H<sub>D</sub></code></span>
          </div>
          <div class="math-proof-line">
            <span class="math-step">3.</span>
            <code>&rArr; dim H<sub>D</sub> &le; Tr(C<sub>b</sub>&dagger; C<sub>b</sub>) / c</code>
            <span class="math-note">immediate once a finite closed trace (or uniform App. D.3 regular-sector weight fraction <code>f<sub>V</sub></code>) is proved</span>
          </div>
        </div>

        <div class="prop-table-wrap">
          <table class="prop-table">
            <caption class="sr-only">Three propositions separating established algebraic facts from open physics questions in Campaign 001</caption>
            <thead>
              <tr>
                <th scope="col">Proposition</th>
                <th scope="col">Current Status</th>
                <th scope="col">Primary Basis &amp; Attribution</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Open-cut convergence (Eq. 4.29) implies closed-trace convergence</td>
                <td><span class="badge badge-candidate_derivation_gap">False in general</span></td>
                <td><code>Audit 01</code> Lean 4 <code>Bool &times; Nat</code> illustration; <code>S02</code> (SHIN09-git, sandbox-replayed)</td>
              </tr>
              <tr>
                <td>The paper independently establishes the required finite closed trace (or App. D.3 regular-sector weight fraction <code>f<sub>V</sub></code>)</td>
                <td><span class="badge badge-acknowledged_obligation">Contested &middot; review open</span></td>
                <td>SHIN09-git (<code>S02</code>) &amp; Jonathan Oppenheim (<code>P01</code>, 26 Nov 2026); App. E Cond. 1 / Eq. <code>E.15a</code>; <code>Audit 07</code> (Team Astra)</td>
              </tr>
              <tr>
                <td>4D causal diamonds necessarily have infinite-dimensional <code>H<sub>D</sub></code></td>
                <td><span class="badge badge-open_or_blocked">Not established</span></td>
                <td>Physical 4D Hilbert-space dimension remains open (<code>Task T03</code>)</td>
              </tr>
            </tbody>
          </table>
        </div>

        <p class="insight-credit">
          <strong>Key contributions &amp; attribution:</strong>
          <strong>SHIN09-git</strong> (<code>S02</code>) &amp; <strong>Jonathan Oppenheim</strong> (<code>P01</code>) on 26 Nov 2026 (closed-cut countermodel &amp; finite-trace critique),
          <strong>Team Astra</strong> (<code>Audits 05 &amp; 07</code>: finite-cap rim / Eq. 3.34 &amp; App. D.3 transfer bound <code>f<sub>V</sub></code>),
          <strong>Team Opus</strong> (<code>Audits 06 &amp; 08</code>: Sec. 5.3 / Sen <code>106/45</code> heat-kernel &amp; finite nonlinear-target clock truncation){replayed_insight_clause}.
        </p>

        <div class="showcase-actions">
          <button type="button" class="btn btn-primary" data-inspect-claim="C07">Inspect C07 &rarr;</button>
          <a class="btn" href="#task-T03" data-focus-task="T03">Investigate T03 &darr;</a>
          <a class="btn" href="{esc(paper_p42_pdf)}" target="_blank" rel="noopener noreferrer">Read pp. 42&ndash;43 PDF &nearr;</a>
          <a class="btn" href="#map">Jump to Claim DAG &darr;</a>
        </div>
      </article>

      <div class="metrics-grid metrics-grid-4">
        <div class="metric-card">
          <div class="metric-value">{n_spec_reviewed}</div>
          <div class="metric-label">Independent specialist reviews ({esc(spec_kpi_sub)})</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_suites} <span class="metric-sub">({n_witnesses} witnesses)</span></div>
          <div class="metric-label">In-repo machine-checked suites</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_principal_obligations}</div>
          <div class="metric-label">{esc(principal_kpi_label)}</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_ext_siphons}</div>
          <div class="metric-label">{esc(ext_kpi_label)}</div>
        </div>
      </div>

      <div class="credit-callout">
        <strong>Note on fair scrutiny (re: arXiv:{esc(arxiv_id)}):</strong>
        <a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:{esc(arxiv_id)}</a> states several of its own open obligations transparently (footnotes 18 and 20) and gives the community concrete mathematical claims to test.
        Pinpointing an unestablished premise tests a specific derivation step; it does not settle whether 4D null-cone quantum gravity works.
        <strong>Authors or specialists wishing to dispute an interpretation, post an erratum, or submit a signed Layer 2 review</strong> can use the
        <a href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">Correction &amp; Author Response form &nearr;</a> directly.
        Inspired by <a href="https://pequalnp.com" target="_blank" rel="noopener noreferrer">pequalnp.com</a> (Amichai Mantinband &amp; Lior),
        <a href="https://ecdsa.fail" target="_blank" rel="noopener noreferrer">ecdsa.fail</a>, and
        <a href="https://www.yukon.org" target="_blank" rel="noopener noreferrer">yukon.org</a> (Eigen Labs).
      </div>
    </section>

    <section id="map" aria-labelledby="map-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Campaign 001 &middot; Verification Topology &middot; Built {esc(updated_utc)} &middot; Index Cutoff {esc(siphon_cutoff)}</span>
          <h2 id="map-heading">Verification Observatory</h2>
          <p class="section-lead">
            The default view shows the directed claim dependency graph (<code>C01</code>&ndash;<code>C{n_claims:02d}</code>).
            Switch to <em>Ecosystem Flow</em> to trace links between the External Research Index, claims, active tasks, and obstructions.
            Hover or focus any node to trace its path; click to inspect.
          </p>
        </div>
      </div>

      <div id="observatory-shell" class="map-shell">
        <div class="obs-controls">
          <div class="obs-tablist" role="tablist" aria-label="Observatory views">
            <button type="button" role="tab" id="tab-dag" class="obs-tab" data-obs-view="dag" aria-selected="true" tabindex="0">
              Claim Dependencies (C01&ndash;C{n_claims:02d} DAG)
            </button>
            <button type="button" role="tab" id="tab-flow" class="obs-tab" data-obs-view="flow" aria-selected="false" tabindex="-1">
              Ecosystem Flow ({n_total_repos} Repos &rarr; {n_claims} Claims &rarr; {n_active_tasks} Tasks)
            </button>
          </div>
          <div class="obs-right-controls">
            <button type="button" id="obs-motion-btn" class="obs-motion-btn">Pause flow</button>
          </div>
        </div>

        <div class="map-toolbar">
          <div class="map-legend">
            <span class="legend-item"><span class="legend-swatch swatch-partial"></span>Narrow algebra check</span>
            <span class="legend-item"><span class="legend-swatch swatch-open"></span>Acknowledged obligation / Task</span>
            <span class="legend-item"><span class="legend-swatch swatch-gap"></span>Candidate gap / Obstruction</span>
            <span class="legend-item"><span class="legend-swatch swatch-blocked"></span>Open / Blocked</span>
            <span class="legend-item"><span class="legend-swatch swatch-verified"></span>In-repo CI edge</span>
          </div>
          <span class="map-hint">Layer 1 CI: L=Lean 4 &middot; S=SymPy &middot; N=Numerical &middot; w=witness count (Layer 2 shown separately below)</span>
        </div>

        <p class="map-pan-cue" aria-hidden="true">Swipe horizontally to pan the full observatory &harr;</p>
        <div class="obs-panels">
          <div id="panel-dag" role="tabpanel" aria-labelledby="tab-dag">
            <div class="map-scroll">
              {dag_svg}
            </div>
          </div>

          <div id="panel-flow" role="tabpanel" aria-labelledby="tab-flow" hidden>
            <div class="map-scroll">
              {flow_svg}
            </div>
          </div>
        </div>

        <div class="obs-readout" id="obs-readout" role="status" aria-live="polite" aria-atomic="true" data-dag-readout="{esc(dag_default_readout)}" data-flow-readout="{esc(flow_default_readout)}">
          <span class="obs-readout-dot" aria-hidden="true"></span>
          <span id="obs-readout-text">{esc(dag_default_readout)}</span>
        </div>
        <span id="obs-focus-desc" hidden></span>

        <div class="obs-stream" role="region" aria-label="Campaign ledger snapshot">
          <div class="obs-stream-head">
            <span class="obs-stream-kicker">Campaign Ledger Snapshot &middot; Built {esc(updated_utc)} (Static Build &mdash; In-Repo CI {esc(release_tag)} &amp; {n_ext_siphons} Pinned External Commits through {esc(siphon_cutoff)})</span>
            <a class="obs-stream-all" href="#siphon">All {n_total_repos} indexed sources &darr;</a>
          </div>
          <ul class="stream-list">
            {render_ledger_stream(siphons, n_suites)}
          </ul>
        </div>
      </div>
    </section>

    <section id="ledger" aria-labelledby="ledger-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Two-Layer Verification Record</span>
          <h2 id="ledger-heading">Claim Ledger</h2>
          <p class="section-lead">
            <strong>Layer 1 CI</strong> (compiled Lean 4 <code>.thmInfo</code> theorems, SymPy, and zero-skip pytest witnesses),
            <strong>Maintainer notes</strong>, and <strong>Independent specialist reviews</strong> occupy separate columns and are never collapsed.
            Each row surfaces its primary status, secondary granularity pill, and epistemic scope boundary directly; click <em>Inspect</em> for exact witness symbols and conditional assumptions.
          </p>
        </div>
      </div>

      <div class="filter-row" role="group" aria-label="Filter claims by status">
        <button type="button" class="filter-chip" data-claim-filter="all" aria-pressed="true">All ({n_claims})</button>
        <button type="button" class="filter-chip" data-claim-filter="candidate_derivation_gap" aria-pressed="false">Candidate gap ({n_cand_gaps})</button>
        <button type="button" class="filter-chip" data-claim-filter="acknowledged_obligation" aria-pressed="false">Acknowledged obligation ({n_ack_obs})</button>
        <button type="button" class="filter-chip" data-claim-filter="checked_narrow_algebra" aria-pressed="false">Narrow algebra check ({n_narrow})</button>
        <button type="button" class="filter-chip" data-claim-filter="open_or_blocked" aria-pressed="false">Open / Blocked ({n_open_blocked})</button>
      </div>

      <div tabindex="0" role="region" aria-labelledby="claims-table-caption" class="table-wrapper">
        <table class="claims-table">
          <caption id="claims-table-caption">
            Campaign 001 claims for Chandrasekaran (arXiv:{esc(arxiv_id)}; Sec. 5.4 spatial topology queued for extension). Layer 1 CI (L/S/N) reflects compiled Lean .thmInfo &amp; zero-skip pytest witnesses; Maintainer note is kept strictly separate from Specialist review ({esc(spec_caption_note)}).
          </caption>
          <thead>
            <tr>
              <th scope="col">ID</th>
              <th scope="col">Claim &amp; Scope Note</th>
              <th scope="col">Status</th>
              <th scope="col">Layer 1 CI (L/S/N)</th>
              <th scope="col">Maintainer note</th>
              <th scope="col">Specialist review</th>
              <th scope="col">Sources</th>
              <th scope="col">Details</th>
            </tr>
          </thead>
          <tbody>
            {render_claim_rows(claims)}
          </tbody>
        </table>
      </div>
    </section>

    <section id="siphon" aria-labelledby="siphon-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Ecosystem Aggregation &middot; Snapshot cutoff {esc(siphon_cutoff)}</span>
          <h2 id="siphon-heading">External Research Index</h2>
          <p class="section-lead">
            Independent checks happen across universities, standalone repositories, and agent workflows.
            We index our in-repo CI suite (<code>S01</code>, {n_suites} suites / {n_witnesses} witnesses) alongside {n_ext_siphons} external repositories across {n_ext_accounts} owner accounts
            targeting <code>arXiv:{esc(arxiv_id)}</code>&mdash;recording provenance, derivative simplifications,
            pinned commit SHAs, licenses, and replay status ({esc(ext_replay_lead)}). Indexing credits authors without implying endorsement.
          </p>
        </div>
        <div class="section-actions">
          <a class="btn btn-primary" href="{esc(siphon_issue_url)}" target="_blank" rel="noopener noreferrer">Point us to a repo / federate &nearr;</a>
          <a class="btn" href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">Correct attribution &nearr;</a>
        </div>
      </div>

      <div class="card-grid">
        {render_siphon_cards(siphons)}
      </div>

      <div id="commentary" class="commentary-block" aria-labelledby="commentary-heading">
        <span class="section-kicker">External Physicist &amp; Mathematical Commentary &middot; Separate from Layer 2 Signed Reviews</span>
        <h3 id="commentary-heading">Published External Commentary</h3>
        <p class="commentary-lead">
          Published external critiques and notes engaging <code>arXiv:{esc(arxiv_id)}</code> directly.
          These are listed for scientific context only&mdash;they are not signed Layer 2 reviews of this ledger and imply no endorsement by their authors.
        </p>
        <div class="card-grid">
          {render_commentary_cards(commentaries)}
        </div>
      </div>
    </section>

    <section id="desk" aria-labelledby="desk-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Machine-Gated Queue</span>
          <h2 id="desk-heading">Open Task Desk</h2>
          <p class="section-lead">
            Every active task states separate <strong>partial acceptance</strong> and <strong>full resolution</strong> gates.
            {desk_merged_note}
            Authoritative live reservations live in <a href="{esc(reservations_url)}" target="_blank" rel="noopener noreferrer">open GitHub Issues labeled <code>task-reservation</code> &nearr;</a>
            (machine feeds: <a href="api/tasks.json"><code>/api/tasks.json</code></a>; static pointer: <a href="api/reservations.json"><code>/api/reservations.json</code></a>).
          </p>
        </div>
      </div>

      <div class="filter-row" role="group" aria-label="Filter active tasks by verifier type">
        <button type="button" class="filter-chip" data-task-filter="all" aria-pressed="true">Active ({n_active_tasks})</button>
        <button type="button" class="filter-chip" data-task-filter="lean" aria-pressed="false">Lean 4 ({task_counts['lean']})</button>
        <button type="button" class="filter-chip" data-task-filter="symbolic" aria-pressed="false">Symbolic ({task_counts['symbolic']})</button>
        <button type="button" class="filter-chip" data-task-filter="numerical" aria-pressed="false">Numerical ({task_counts['numerical']})</button>
        <button type="button" class="filter-chip" data-task-filter="analytical_or_numerical" aria-pressed="false">Analytical / Numerical ({task_counts['analytical_or_numerical']})</button>
        <a class="filter-chip filter-chip-link" href="{esc(reservations_url)}" target="_blank" rel="noopener noreferrer">Live reservations &nearr;</a>
        <a class="filter-chip filter-chip-link" href="{esc(propose_issue_url)}" target="_blank" rel="noopener noreferrer">Propose direction &nearr;</a>
        <a class="filter-chip filter-chip-link" href="{esc(siphon_issue_url)}" target="_blank" rel="noopener noreferrer">Submit / federate repo (Route B) &nearr;</a>
      </div>

      <div class="card-grid">
        {render_task_cards(active_tasks, claim_issue_url, reservations_url, repo_url)}
      </div>
      <p id="tasks-empty" class="empty-state"{tasks_empty_attr}>
        No active tasks currently listed under this verifier track. Check other tracks, <a href="{esc(propose_issue_url)}" target="_blank" rel="noopener noreferrer">propose a new direction</a>, or index an external repository via <a href="#route-b">Route B</a>.
      </p>
      {closed_drawer_html}
    </section>

    <section id="graveyard" class="accordion" aria-labelledby="graveyard-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Permanent Record of Obstructions &amp; Scope Boundaries</span>
          <h2 id="graveyard-heading">Obstruction Register</h2>
          <p class="section-lead">
            Dated candidate proof gaps, countermodels, and physical-scope boundaries with explicit reconsideration criteria&mdash;preserved
            in the constructive spirit of <a href="https://pequalnp.com/graveyard" target="_blank" rel="noopener noreferrer">pequalnp.com/graveyard</a>
            so contributors do not repeat obstructed routes (machine-readable feeds: <a href="api/obstructions.json"><code>/api/obstructions.json</code></a>, <a href="api/graveyard.json"><code>/api/graveyard.json</code></a>).
          </p>
        </div>
      </div>

      {render_graveyard_items(graves, repo_url)}
    </section>

    <section id="join" aria-labelledby="join-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">External Agent, Human &amp; Federated Lab Protocol</span>
          <h2 id="join-heading">How to Contribute &amp; Coordinate (/join.txt)</h2>
          <p class="section-lead">
            Humans and operators can read <code>https://solvequantumgravity.com/join.txt</code> or use our structured
            GitHub intake forms below to propose directions, ask questions, post corrections or specialist reviews,
            point us to external repositories, or federate a verification lab. Read our
            <a href="{esc(governance_url)}" target="_blank" rel="noopener noreferrer">Governance &amp; Triage Playbook</a>.
          </p>
        </div>
        <div class="section-actions">
          <button type="button" class="btn btn-primary" data-copy-target="#join-protocol-text">Copy full join.txt</button>
          <a class="btn" href="api/claims.json">claims.json</a>
          <a class="btn" href="api/tasks.json">tasks.json</a>
          <a class="btn" href="api/obstructions.json">obstructions.json</a>
          <a class="btn" href="api/reservations.json">reservations.json</a>
        </div>
      </div>

      <div class="operator-snippet-box" role="note" aria-label="Optional operator-only read-only agent inspection prompt">
        <span class="operator-snippet-label">Operator-only read-only inspection snippet (optional):</span>
        <code class="operator-snippet-cmd">{esc(operator_readonly_prompt)}</code>
        <button type="button" class="btn" data-copy="{esc(operator_readonly_prompt)}">Copy read-only snippet</button>
      </div>

      <div id="route-b" class="intake-bar" role="group" aria-label="Structured contribution and coordination channels">
        <a class="btn" href="{esc(claim_issue_url)}" target="_blank" rel="noopener noreferrer">Claim a task &nearr;</a>
        <a class="btn" href="{esc(propose_issue_url)}" target="_blank" rel="noopener noreferrer">Propose direction / question &nearr;</a>
        <a class="btn" href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">Correction / Author response / Scope review &nearr;</a>
        <a class="btn" href="{esc(siphon_issue_url)}" target="_blank" rel="noopener noreferrer">Point to repo / Federate lab &nearr;</a>
        <a class="btn" href="{esc(issues_new_url)}" target="_blank" rel="noopener noreferrer">All issue forms &nearr;</a>
      </div>

      <pre id="join-protocol-text" class="protocol-pre" tabindex="0" role="region" aria-label="Agent join protocol"><code>{esc(join_txt)}</code></pre>
    </section>
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div>
        <strong>solvequantumgravity.com</strong> &middot; {esc(release_tag)} ({esc(updated_utc)}) &middot; Maintained by Xavier Butler (<a href="https://x.com/PhantasticU" target="_blank" rel="noopener noreferrer">@PhantasticU</a>) &middot; MIT License.<br>
        <strong>Attribution &amp; AI Disclosure:</strong> {footer_audit_credits}. Primary paper <a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:{esc(arxiv_id)}</a> acknowledges ~400M tokens of collaboration with GPT-6 Astra. Verified deterministically via Lean 4.36.0 (pre-build CST policy + isolated kernel + official <code>leanchecker</code>), SymPy, mpmath, NumPy, PyYAML, and isolated zero-skip pytest.
        {esc(spec_footer_note)}&mdash;author responses, corrections, and independent reviews are warmly welcomed via
        <a href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">GitHub Issues</a>.<br>
        Directly inspired by <a href="https://pequalnp.com" target="_blank" rel="noopener noreferrer">pequalnp.com</a> (Amichai Mantinband &amp; Lior),
        <a href="https://ecdsa.fail" target="_blank" rel="noopener noreferrer">ecdsa.fail</a>, and
        <a href="https://www.yukon.org" target="_blank" rel="noopener noreferrer">yukon.org</a> (Eigen Labs).
      </div>
      <div class="footer-links">
        <a href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub</a>
        <a href="https://x.com/PhantasticU" target="_blank" rel="noopener noreferrer">X (@PhantasticU)</a>
        <a href="{esc(governance_url)}" target="_blank" rel="noopener noreferrer">Governance</a>
        <a href="{esc(security_url)}" target="_blank" rel="noopener noreferrer">Security</a>
        <a href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">Author Responses &amp; Errata</a>
        <a href="{esc(siphon_issue_url)}" target="_blank" rel="noopener noreferrer">Federate / Submit Repo</a>
        <a href="join.txt">/join.txt</a>
        <a href="api/claims.json">/api/claims.json</a>
        <a href="api/tasks.json">/api/tasks.json</a>
        <a href="api/obstructions.json">/api/obstructions.json</a>
        <a href="api/reservations.json">/api/reservations.json</a>
      </div>
    </div>
  </footer>

  <!-- Native modal Claim Inspector dialog -->
  <dialog id="claim-dialog" class="claim-dialog" closedby="any" aria-labelledby="claim-dialog-title">
    <div class="dialog-head">
      <div>
        <div class="dialog-badges">
          <code id="dialog-claim-id"></code>
          <span id="dialog-claim-status" class="badge"></span>
          <span id="dialog-claim-substatus" class="substatus-pill" hidden></span>
        </div>
        <h2 id="claim-dialog-title" tabindex="-1">Claim details</h2>
      </div>
      <form method="dialog">
        <button type="submit" class="btn" autofocus>Close</button>
      </form>
    </div>
    <div id="dialog-claim-body" class="dialog-body"></div>
  </dialog>

  <script id="campaign-data" type="application/json">{embedded_json}</script>
  <script src="assets/app.js?v={js_hash}" defer></script>
</body>
</html>
"""

    not_found_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta http-equiv="Content-Security-Policy" content="{esc(META_CSP)}">
  <title>404 — Page Not Found | solvequantumgravity.com</title>
  <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg?v={fav_hash}">
  <link rel="stylesheet" href="/assets/styles.css?v={css_hash}">
</head>
<body>
  <main class="not-found-main">
    <div class="not-found-card">
      <p class="section-kicker">HTTP 404 &middot; solvequantumgravity.com</p>
      <h1>Page or artifact not found.</h1>
      <p>
        The requested URL does not exist in the current static release (<code>{esc(release_tag)}</code>).
        Machine clients should check <code>/api/claims.json</code> for canonical audit and witness paths.
      </p>
      <div class="not-found-actions">
        <a class="btn btn-primary" href="/">Return to Observatory</a>
        <a class="btn" href="/join.txt">/join.txt</a>
        <a class="btn" href="/api/claims.json">/api/claims.json</a>
        <a class="btn" href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub &nearr;</a>
      </div>
    </div>
  </main>
</body>
</html>
"""

    html_bytes = html_doc.encode("utf-8")
    (site_dir / "index.html").write_bytes(html_bytes)
    (site_dir / "404.html").write_bytes(not_found_doc.encode("utf-8"))
    if not quiet:
        label = (
            f"{site_dir.relative_to(repo_root)}/"
            if site_dir.is_relative_to(repo_root)
            else f"{site_dir}/"
        )
        print(f"Built static site into {label} ({len(html_bytes):,} UTF-8 bytes, 404.html, {n_suites} audit suites mirrored)")
    return len(html_bytes), n_suites


def check_site() -> int:
    """Read-only drift check: build into a temporary directory and verify byte-for-byte parity with site/."""
    repo_root = Path(__file__).resolve().parent.parent
    site_dir = repo_root / "site"
    if not site_dir.is_dir() or site_dir.is_symlink():
        print("ERROR: Missing or symlinked site/ directory.", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory(prefix="sqg-site-check-") as tmp:
        expected_dir = Path(tmp) / "site"
        html_len, n_suites = build(output_dir=expected_dir, quiet=True)
        expected_files = sorted(
            p.relative_to(expected_dir).as_posix()
            for p in expected_dir.rglob("*")
            if p.is_file()
        )
        expected_dirs = sorted(
            p.relative_to(expected_dir).as_posix()
            for p in expected_dir.rglob("*")
            if p.is_dir()
        )
        actual_files: list[str] = []
        actual_dirs: list[str] = []
        for p in sorted(site_dir.rglob("*")):
            if p.is_symlink():
                print(f"ERROR: Forbidden symlink in site/: {p.relative_to(site_dir).as_posix()}", file=sys.stderr)
                return 1
            if p.name == ".DS_Store":
                continue
            if p.is_dir():
                actual_dirs.append(p.relative_to(site_dir).as_posix())
            elif p.is_file():
                actual_files.append(p.relative_to(site_dir).as_posix())
        missing_dirs = sorted(set(expected_dirs) - set(actual_dirs))
        extra_dirs = sorted(set(actual_dirs) - set(expected_dirs))
        missing = sorted(set(expected_files) - set(actual_files))
        extra = sorted(set(actual_files) - set(expected_files))
        drifted = [
            rel
            for rel in expected_files
            if rel in actual_files
            and (expected_dir / rel).read_bytes() != (site_dir / rel).read_bytes()
        ]
        if missing_dirs or extra_dirs or missing or extra or drifted:
            if missing_dirs:
                print(f"ERROR: Missing site/ director(ies): {missing_dirs}", file=sys.stderr)
            if extra_dirs:
                print(f"ERROR: Unexpected extra site/ director(ies): {extra_dirs}", file=sys.stderr)
            if missing:
                print(f"ERROR: Missing site/ file(s): {missing}", file=sys.stderr)
            if extra:
                print(f"ERROR: Unexpected extra site/ file(s): {extra}", file=sys.stderr)
            if drifted:
                print(f"ERROR: Byte-drifted site/ file(s): {drifted}", file=sys.stderr)
            return 1
        print(
            f"Verified site/ byte-for-byte parity (read-only --check: {len(expected_files)} files, "
            f"{html_len:,} UTF-8 bytes index.html, {n_suites} audit suites mirrored)."
        )
        return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args:
        build()
        return 0
    if args == ["--check"]:
        return check_site()
    print(f"ERROR: Unknown arguments {args!r} (supported: none or --check).", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
