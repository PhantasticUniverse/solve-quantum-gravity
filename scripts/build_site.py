#!/usr/bin/env python3
"""Build static site for solvequantumgravity.com from canonical Campaign JSON ledgers."""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

AUDIT_REL_RE = re.compile(r"^audits/[A-Za-z0-9._/-]+$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
HOST_LABEL_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
ALLOWED_AUDIT_EXTENSIONS = {".lean", ".py", ".md", ".txt", ".toml", ".json", ".csv"}

STATUS_COLORS_DARK = {
    "verified_within_scope": "#63c795",
    "partially_checked": "#74b4f0",
    "open_obligation": "#e6b355",
    "unverified_assumption": "#e6b355",
    "unverified": "#e6b355",
    "gap_identified": "#f27c72",
    "refuted": "#f27c72",
    "blocked_by_upstream": "#c79be0",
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
    "verified": "Verified",
    "closed": "Closed",
}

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


def esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def _reject_json_constant(token: str) -> None:
    raise ValueError(f"Non-standard JSON constant forbidden: {token!r}")


def _no_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON object key forbidden: {k!r}")
        out[k] = v
    return out


_BIDI_CHARS = frozenset(
    "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\u200e\u200f\u061c"
)


def _load_strict_json(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    if any(ch in _BIDI_CHARS for ch in raw):
        raise ValueError(f"Trojan Source / Unicode bidi control character forbidden in {path.name}")
    data = json.loads(
        raw,
        parse_constant=_reject_json_constant,
        object_pairs_hook=_no_duplicate_json_keys,
    )
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path.name}, got {type(data).__name__}")
    return data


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
    formatted = re.sub(r"^[A-Za-z0-9_]+", lambda m: m.group(0).replace("_", " "), s)
    if formatted.startswith("in repo ci "):
        formatted = "in-repo CI " + formatted[len("in repo ci ") :]
    return formatted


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
      Left   : Pinned Siphon repositories (all entries in claims.json siphon_sources)
      Center : Campaign 001 claims (C01..C11)
      Right  : Open machine-gated tasks (ordered by target claim for minimal crossings) + Obstructions (G01..G04)
    """
    claim_order = {c["id"]: idx for idx, c in enumerate(claims)}
    active_tasks = [t for t in tasks if t["status"] in ("open", "claimed")]
    ordered_tasks = sorted(active_tasks, key=lambda t: (claim_order.get(t["claim_id"], 99), t["id"]))
    ordered_graves = sorted(graves, key=lambda g: (claim_order.get(g["claim_id"], 99), g["id"]))

    s_x, s_w, s_h, s_step = 18, 250, 31, 38
    c_x, c_w, c_h, c_step = 448, 256, 38, 45
    r_x, r_w = 876, 266

    # Compute dynamic viewBox height so all three columns always fit with clean bottom breathing room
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

    # Left -> Center edges: Siphon repos feeding into Claims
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

    # Center -> Right edges: Claims branching into Open Tasks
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

    # Center -> Right edges: Claims branching into Recorded Obstructions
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

    # Render Left Column Nodes: Siphon Repositories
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

    # Render Center Column Nodes: Claims C01-C11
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

    # Render Right Column Nodes: Open Tasks & Recorded Obstructions
    task_nodes: list[str] = []
    for t in ordered_tasks:
        tid = t["id"]
        x, y = t_pos[tid]
        col = "#74b4f0" if t["status"] == "claimed" else "#e6b355"
        k_short = {"lean": "Lean 4", "symbolic": "SymPy", "numerical": "Num", "analytical_or_numerical": "Analyt/Num"}.get(t["kind"], t["kind"])
        t_meta = f"{t['claim_id']} · {k_short}"
        t_trunc = _truncate(t["title"], 35)
        vis_task = f"{tid} {t_meta} {t_trunc}"
        task_nodes.append(
            f'<g class="flow-node flow-node-task" role="button" tabindex="0" '
            f'data-flow-kind="task" data-flow-id="{esc(tid)}" '
            f'aria-label="{esc(vis_task)} — Jump to open task: {esc(t["title"])}">'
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
    svg = f"""<svg class="flow-svg" viewBox="0 0 1160 {vb_h}" role="group" aria-label="Interactive Campaign 001 ecosystem verification flow linking {len(siphons)} repositories, {len(claims)} claims, {len(ordered_tasks)} open tasks, and {len(ordered_graves)} obstructions">
  <g class="obs-null-cone-bg" aria-hidden="true">
    <line x1="220" y1="18" x2="940" y2="{vb_h - 18}" stroke="#dbb259" stroke-opacity="0.06" stroke-width="1" stroke-dasharray="4 6" />
    <line x1="940" y1="18" x2="220" y2="{vb_h - 18}" stroke="#dbb259" stroke-opacity="0.06" stroke-width="1" stroke-dasharray="4 6" />
    <ellipse cx="580" cy="{mid_y:.1f}" rx="285" ry="185" fill="none" stroke="#74b4f0" stroke-opacity="0.045" stroke-width="1" />
    <ellipse cx="580" cy="{mid_y:.1f}" rx="440" ry="240" fill="none" stroke="#dbb259" stroke-opacity="0.035" stroke-width="1" />
  </g>
  <text class="flow-col-hdr" x="{s_x}" y="28">THE SIPHON · {n_self_repos} CI + {n_ext_repos} PINNED</text>
  <text class="flow-col-hdr" x="{c_x}" y="28">CAMPAIGN 001 CLAIMS · C01–C{len(claims):02d}</text>
  <text class="flow-col-hdr" x="{r_x}" y="28">OPEN TASK DESK · {len(ordered_tasks)} ACTIVE</text>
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
        # Strictly Layer 1 automated CI flags ONLY (L/S/N); Layer 2 manual review is kept separate
        ev_tag = "".join(
            ch if ev[k] else "·"
            for ch, k in (
                ("L", "lean_checked"),
                ("S", "symbolic_checked"),
                ("N", "numerical_tested"),
            )
        )
        siph_count = len(c.get("siphon_refs", []))
        meta = f"{ev_tag} · {siph_count} src"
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
    """Render deterministic, real verification snapshot stream from pinned Siphon + in-repo CI entries."""
    # Show S01 (in-repo CI) first, followed by the 5 newest pinned external snapshots by date & ID descending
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
            l2_html = (
                f'<span class="scope-tag scope-maintainer">Maintainer &middot; {esc(l2.get("date", ""))}</span>'
                f'<span class="ev-sub">Specialist: {esc(l2.get("specialist_peer_review", "pending"))}</span>'
            )
        else:
            l2_html = (
                '<span class="scope-tag scope-pending">Pending</span>'
                f'<span class="ev-sub">Specialist: {esc(l2.get("specialist_peer_review", "pending"))}</span>'
            )
        siph = ", ".join(c.get("siphon_refs", [])) or "—"
        st_label = c["status"].replace("_", " ")
        rows.append(
            f'<tr data-status="{esc(c["status"])}">'
            f'<th scope="row">{esc(c["id"])}</th>'
            f'<td><strong>{esc(c["title"])}</strong><span class="claim-loc">{esc(c["location"])}</span></td>'
            f'<td><span class="badge badge-{esc(c["status"])}">{esc(st_label)}</span></td>'
            f"<td>{ev_html}</td>"
            f"<td>{l2_html}</td>"
            f'<td><code>{esc(siph)}</code></td>'
            f'<td><button type="button" class="btn" data-inspect-claim="{esc(c["id"])}" aria-label="Inspect {esc(c["id"])}">Inspect</button></td>'
            f"</tr>"
        )
    return "\n".join(rows)


def render_task_cards(tasks: list[dict], claim_issue_url: str, *, include_kind_attr: bool = True) -> str:
    cards: list[str] = []
    for t in tasks:
        dead = ""
        if t.get("known_dead_ends"):
            dead = f'<p><strong>Known dead end:</strong> {esc(" ".join(t["known_dead_ends"]))}</p>'
        kind_label = KIND_LABELS.get(t["kind"], t["kind"])
        diff_label = DIFFICULTY_LABELS.get(t["difficulty"], t["difficulty"])
        status_key = t["status"]
        status_label = TASK_STATUS_LABELS.get(status_key, status_key)
        status_cls = "badge-verified_within_scope" if status_key in ("verified", "closed") else (
            "badge-partially_checked" if status_key == "claimed" else "badge-open_obligation"
        )
        route_badge = (
            '<span class="badge badge-route">Mathlib Route B recommended</span>'
            if t.get("route") == "route_b_mathlib_recommended"
            else ""
        )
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
                    f'<strong>Reservation:</strong> Claimed by <strong>{esc(claimed_by)}</strong> '
                    f'(<a href="{esc(issue_url)}" target="_blank" rel="noopener noreferrer">reservation issue</a>)'
                )
            else:
                res_line = f'<strong>Reservation:</strong> Claimed by <strong>{esc(claimed_by)}</strong>'
        else:
            res_line = (
                f'<strong>Reservation:</strong> Unclaimed &mdash; '
                f'<a href="{esc(claim_issue_url)}" target="_blank" rel="noopener noreferrer">claim via GitHub Issue</a>'
            )

        reviewer = t.get("reviewer") or "Maintainer (specialist review open)"
        kind_attr = f' data-task-kind="{esc(t["kind"])}"' if include_kind_attr else ""
        cards.append(
            f'<article id="task-{esc(t["id"])}" class="card" tabindex="-1"{kind_attr} data-task-status="{esc(status_key)}">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(t["id"])}</strong></span>'
            f'<span class="badge {status_cls}">{esc(status_label)}</span>'
            f'<span>target <code>{esc(t["claim_id"])}</code></span>'
            f'<span class="badge badge-neutral">{esc(kind_label)}</span>'
            f'<span>{esc(diff_label)}</span>'
            f"{route_badge}"
            f"</div>"
            f'<h3>{esc(t["title"])}</h3>'
            f'<p>{esc(t["target"])}</p>'
            f"{dead}"
            f'<div class="card-gate">'
            f"{res_line}<br>"
            f'<strong>Scope reviewer:</strong> {esc(reviewer)}<br>'
            f'<strong>Machine gate:</strong> {esc(t["gate"])}'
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
        resolved = s.get("resolved_commit")
        pin_note = f" &middot; commit <code>{esc(resolved[:8])}</code>" if resolved else ""
        cards.append(
            f'<article id="siphon-{esc(s["id"])}" class="card" tabindex="-1">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(s["id"])}</strong></span>'
            f'<span class="badge badge-neutral">{esc(role_badge)}</span>'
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


def render_graveyard_items(entries: list[dict], repo_url: str, release_tag: str) -> str:
    items: list[str] = []
    for idx, g in enumerate(entries):
        open_attr = " open" if idx == 0 else ""
        ref = g.get("evidence_ref", "")
        if ref.startswith("https://"):
            safe_https(ref)
            ref_html = f'<a href="{esc(ref)}" target="_blank" rel="noopener noreferrer">{esc(ref)}</a>'
        else:
            safe_audit_rel(ref)
            gh = safe_https(f"{repo_url}/blob/{release_tag}/{ref}")
            ref_html = (
                f'<a href="{esc(ref)}" target="_blank" rel="noopener noreferrer"><code>{esc(ref)}</code></a> '
                f'(<a href="{esc(gh)}" target="_blank" rel="noopener noreferrer">view {esc(release_tag)} on GitHub</a>)'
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


def mirror_audit_files(repo_root: Path, site_dir: Path, claims: list[dict], graves: list[dict]) -> int:
    """Mirror referenced local audit & witness source files into site/audits/ so every link resolves on-domain."""
    refs: set[str] = set()
    witness_suites: set[str] = set()
    for c in claims:
        for r in c.get("audit_refs", []):
            refs.add(r)
        for w in c.get("layer1_witnesses", []):
            wf = w.get("file", "")
            if wf:
                refs.add(wf)
                parts = Path(wf).parts
                if len(parts) >= 2 and parts[0] == "audits":
                    witness_suites.add(parts[1])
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
    return len(witness_suites)


def build(output_dir: Path | None = None, *, quiet: bool = False) -> tuple[int, int]:
    repo_root = Path(__file__).resolve().parent.parent
    cdir = repo_root / "campaigns" / "001-chandrasekaran-2611.34924"
    site_dir = repo_root / "site" if output_dir is None else output_dir
    api_dir = site_dir / "api"
    assets_dir = site_dir / "assets"

    # Rebuild target directory completely from scratch so no stray or stale files can persist
    if site_dir.exists():
        shutil.rmtree(site_dir)
    api_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    claims_src = _require_regular_repo_file(cdir / "claims.json", repo_root)
    tasks_src = _require_regular_repo_file(cdir / "tasks.json", repo_root)
    graves_src = _require_regular_repo_file(cdir / "graveyard.json", repo_root)
    join_src = _require_regular_repo_file(repo_root / "protocol" / "join.txt", repo_root)
    css_src = _require_regular_repo_file(repo_root / "site_src" / "styles.css", repo_root)
    js_src = _require_regular_repo_file(repo_root / "site_src" / "app.js", repo_root)

    claims_data = _load_strict_json(claims_src)
    tasks_data = _load_strict_json(tasks_src)
    graveyard_data = _load_strict_json(graves_src)
    join_txt = join_src.read_text(encoding="utf-8")

    camp_id = claims_data.get("campaign_id")
    if tasks_data.get("campaign_id") != camp_id or graveyard_data.get("campaign_id") != camp_id:
        raise ValueError("Mismatched campaign_id across claims.json, tasks.json, and graveyard.json")

    version = str(claims_data.get("version", "0.6.0"))
    if not SEMVER_RE.fullmatch(version):
        raise ValueError(f"Invalid semantic version in claims.json: {version!r}")
    release_tag = f"v{version}"
    updated_utc = str(claims_data.get("updated_utc", "2026-11-29T08:56Z"))
    siphon_cutoff = str(claims_data.get("siphon_cutoff_utc", updated_utc))
    repo_url = safe_https(claims_data["repo_url"])
    paper_url = safe_https(claims_data["source"]["url"])
    paper_pdf = safe_https(claims_data["source"]["pdf_url"])
    paper_p42_pdf = safe_https(f"{paper_pdf}#page=42")
    issues_new_url = safe_https(f"{repo_url}/issues/new/choose")
    claim_issue_url = safe_https(f"{repo_url}/issues/new?template=01-claim-task.yml")
    propose_issue_url = safe_https(f"{repo_url}/issues/new?template=02-propose-direction.yml")
    review_issue_url = safe_https(f"{repo_url}/issues/new?template=03-correction-or-scope-review.yml")
    siphon_issue_url = safe_https(f"{repo_url}/issues/new?template=04-siphon-or-federate.yml")
    governance_url = safe_https(f"{repo_url}/blob/{release_tag}/GOVERNANCE.md")
    security_url = safe_https(f"{repo_url}/blob/{release_tag}/SECURITY.md")

    shutil.copyfile(claims_src, api_dir / "claims.json")
    shutil.copyfile(tasks_src, api_dir / "tasks.json")
    shutil.copyfile(graves_src, api_dir / "graveyard.json")
    shutil.copyfile(join_src, site_dir / "join.txt")
    shutil.copyfile(css_src, assets_dir / "styles.css")
    shutil.copyfile(js_src, assets_dir / "app.js")
    (assets_dir / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8", newline="\n")
    (site_dir / "CNAME").write_text("solvequantumgravity.com\n", encoding="utf-8", newline="\n")
    (site_dir / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8", newline="\n")
    # Cloudflare Pages _headers: detach inherited CSP before setting sandbox CSP + frame-ancestors on plain-text & API paths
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

    n_suites = mirror_audit_files(repo_root, site_dir, claims, graves)
    flow_svg, n_flow_links = render_ecosystem_flow_svg(claims, siphons, tasks, graves, n_suites)
    dag_svg, n_dag_edges = render_dag_svg(claims)

    n_claims = len(claims)
    n_gaps = sum(1 for c in claims if c["status"] in ("gap_identified", "refuted"))
    n_blocked = sum(1 for c in claims if c["status"] == "blocked_by_upstream")
    n_open_claims = sum(
        1 for c in claims if c["status"] in ("open_obligation", "unverified_assumption", "unverified")
    )
    n_checked_claims = sum(
        1 for c in claims if c["status"] in ("verified_within_scope", "partially_checked")
    )
    ext_siphons = [s for s in siphons if not s.get("is_self", False)]
    n_ext_siphons = len(ext_siphons)
    owner_first_sid: dict[str, str] = {}
    for s in ext_siphons:
        owner = s["name"].split("/", 1)[0]
        if owner not in owner_first_sid:
            owner_first_sid[owner] = s["id"]
    ext_owners = list(owner_first_sid.keys())
    n_ext_accounts = len(ext_owners)
    n_total_repos = len(siphons)

    n_spec_reviewed = sum(
        1 for c in claims if c.get("layer2_review", {}).get("specialist_peer_review") == "reviewed"
    )
    if n_spec_reviewed == 0:
        spec_caption_note = "specialist peer review pending"
        spec_footer_note = "No signed external specialist theoretical-physics peer review of this ledger is documented yet"
    elif n_spec_reviewed == n_claims:
        spec_caption_note = f"all {n_claims}/{n_claims} claims specialist-reviewed"
        spec_footer_note = (
            f"All {n_claims} claims carry a signed external specialist theoretical-physics review record"
        )
    else:
        spec_caption_note = f"{n_spec_reviewed}/{n_claims} claims specialist-reviewed; remainder pending"
        spec_footer_note = (
            f"{n_spec_reviewed} of {n_claims} claims carry a signed external specialist theoretical-physics "
            "review record (remaining claims pending)"
        )

    # Filter Open Task Desk consistently by active status ("open" or "claimed")
    active_tasks = [t for t in tasks if t["status"] in ("open", "claimed")]
    closed_tasks = [t for t in tasks if t["status"] in ("verified", "closed")]
    n_open_tasks = sum(1 for t in tasks if t["status"] == "open")
    n_claimed_tasks = sum(1 for t in tasks if t["status"] == "claimed")
    n_active_tasks = len(active_tasks)
    task_counts = {k: sum(1 for t in active_tasks if t["kind"] == k) for k in KIND_LABELS}
    tasks_empty_attr = "" if n_active_tasks == 0 else " hidden"
    claimed_sub_html = f' <span class="metric-sub">({n_claimed_tasks} claimed)</span>' if n_claimed_tasks else ""

    closed_drawer_html = ""
    if closed_tasks:
        closed_drawer_html = (
            f'<details class="closed-tasks-drawer">'
            f'<summary>Completed / Closed Tasks ({len(closed_tasks)})</summary>'
            f'<div class="card-grid closed-tasks-grid">'
            f'{render_task_cards(closed_tasks, claim_issue_url, include_kind_attr=False)}'
            f"</div></details>"
        )

    owner_chips_html = "".join(
        f'<a class="eco-chip" href="#siphon-{esc(owner_first_sid[owner])}" data-focus-siphon="{esc(owner_first_sid[owner])}">{esc(owner)}</a>'
        for owner in ext_owners
    )

    agent_prompt = "Read https://solvequantumgravity.com/join.txt and join Campaign 001."
    # Embed claims + lightweight task/grave summaries so the Observatory readout stays 100% synced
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

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta http-equiv="Content-Security-Policy" content="{esc(META_CSP)}">
  <title>solvequantumgravity.com — Open Machine-Checked Quantum Gravity Verification Lab</title>
  <meta name="description" content="An open, maintainer-led verification lab for frontier quantum gravity proposals. Campaign 001 audits Chandrasekaran (arXiv:2611.34924v1) with Lean 4, SymPy, reproducible numerics, and an open ecosystem siphon.">
  <link rel="canonical" href="https://solvequantumgravity.com/">
  <link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="solvequantumgravity.com">
  <meta property="og:url" content="https://solvequantumgravity.com/">
  <meta property="og:title" content="solvequantumgravity.com — The Open Lab for Quantum Gravity">
  <meta property="og:description" content="Open verification flow observatory, Lean 4 &amp; numerical audit suites, and ecosystem siphon for frontier quantum gravity proposals (Campaign 001: arXiv:2611.34924v1).">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="solvequantumgravity.com — The Open Lab for Quantum Gravity">
  <meta name="twitter:description" content="Machine-gated verification flow observatory, Lean 4 / SVD / SymPy audits, and ecosystem siphon for arXiv:2611.34924v1.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/styles.css">
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to content</a>

  <div class="dispatch-bar">
    <div class="dispatch-inner">
      <span><strong>Campaign 001</strong> ({esc(updated_utc)}) &middot; V. Chandrasekaran (<a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:{esc(claims_data['source']['arxiv_id'])}</a>, 83 pp.) &middot; {n_suites} CI suites &middot; {n_ext_siphons} external repos ({n_ext_accounts} accounts)</span>
      <a class="dispatch-link" href="{esc(paper_pdf)}" target="_blank" rel="noopener noreferrer">Read paper PDF &rarr;</a>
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
          <li><a href="#siphon">Siphon</a></li>
          <li><a href="#desk">Task Desk</a></li>
          <li><a href="#graveyard">Obstructions</a></li>
          <li><a href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub</a></li>
          <li><a class="nav-join-link" href="#join">/join.txt</a></li>
        </ul>
      </nav>
    </div>
  </header>

  <main id="main-content" class="container" tabindex="-1">
    <section id="top" class="hero">
      <h1 class="hero-display">The open lab for quantum gravity.</h1>
      <p class="hero-sub">
        An open, maintainer-led verification lab for frontier quantum gravity proposals. Independent physicists,
        formal mathematicians, and AI agents are invited to contribute reproducible checks, counterexamples, and
        constructive reviews across {n_claims} claims in Chandrasekaran&rsquo;s null-cone proposal (Secs. 3&ndash;6, App. A&ndash;E).
      </p>

      <div class="hero-status-bar" role="note" aria-label="Current scientific review status">
        <span><strong>Current scientific status:</strong> Layer 1 computational checks live ({n_suites} CI suites) &middot; <strong>Independent specialist physics review pending</strong></span>
        <a href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">Author response / specialist review &nearr;</a>
      </div>

      <div class="hero-action-pill" role="group" aria-label="Connect an AI agent or browse source">
        <span class="pill-live"><span class="live-dot" aria-hidden="true"></span><strong>{n_total_repos} sources</strong> (incl. this repo) &middot; {n_suites} CI suites</span>
        <code class="pill-cmd">{esc(agent_prompt)}</code>
        <div class="pill-actions">
          <button type="button" class="btn btn-primary" data-copy="{esc(agent_prompt)}">Copy prompt</button>
          <a class="btn" href="join.txt">/join.txt</a>
          <a class="btn" href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub &nearr;</a>
        </div>
      </div>

      <div class="hero-ecosystem" role="group" aria-label="External repositories indexed in The Siphon">
        <span class="eco-label">Indexed accounts:</span>
        {owner_chips_html}
        <a class="eco-chip eco-chip-add" href="{esc(siphon_issue_url)}" target="_blank" rel="noopener noreferrer">+ Point us to a repo / federate</a>
      </div>

      <div class="showcase-grid">
        <article class="showcase-card showcase-finding">
          <div class="showcase-kicker">Lead Scientific Question &middot; Sec. 5.2 (pp. 42&ndash;43) &middot; Abstract Countermodel (Lean 4)</div>
          <h2>Does Eq. (4.29) enforce closed-cut convergence, or is it an unproven gluing step?</h2>
          <p>
            On p. 42 of <em>An algebraic quantization of gravity from the null cone</em> (<a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:2611.34924v1</a>),
            <strong>Venkatesa Chandrasekaran</strong> argues for cut-independence by diffeomorphism invariance (Sec. 3.6, Fig. 28, App. E Cond. 1),
            p. 43 implicitly treats the uncut squared norm as finite, and p. 43 invokes Eq. (4.29) after Eq. (5.38).
            Closed-cut partial-sum convergence is not derived from Eq. (4.29), and once granted for a finite closed trace, Eq. (5.30c) already forces finite rank in one line (<code>Sec52Audit.lean</code> Part II).
            In Lean 4 (Part III), an abstract swap model (without smeared shear energy Eq. 5.36a or uncut <code>Z[X]</code>) gives three nested exhaustions of one basis yielding
            <code>+2N</code>, exact <code>+2</code>, and <code>&le; &minus;36N</code> on cycle-union cuts&mdash;leaving physical 4D dimension open.
          </p>
          <div class="showcase-actions">
            <button type="button" class="btn btn-primary" data-inspect-claim="C07">Inspect C07 &rarr;</button>
            <a class="btn" href="#task-T03" data-focus-task="T03">Investigate T03 &darr;</a>
            <a class="btn" href="{esc(paper_p42_pdf)}" target="_blank" rel="noopener noreferrer">Read pp. 42&ndash;43 PDF &nearr;</a>
          </div>
        </article>

        <article class="showcase-card showcase-siphon">
          <div class="showcase-kicker">The Siphon &middot; {n_ext_siphons} External Repos across {n_ext_accounts} Accounts &middot; {len(commentaries)} Published Commentaries</div>
          <h2>Index external checks with clear lineage, not implied consensus.</h2>
          <p>
            External audits in Lean 4, SymPy, and Python (including AI-assisted and derivative studies) are indexed across GitHub with pinned commits,
            licenses, provenance, and replay status&mdash;alongside published physicist commentary and strictly separated
            <strong>Layer 1 CI</strong> vs. manual <strong>Layer 2 scope review</strong>.
          </p>
          <div class="showcase-actions">
            <a class="btn btn-primary" href="#map">Verification Observatory &darr;</a>
            <a class="btn" href="#siphon">All {n_total_repos} sources &darr;</a>
            <a class="btn" href="#commentary">Published commentary &darr;</a>
          </div>
        </article>
      </div>

      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-value">{n_claims}</div>
          <div class="metric-label">Claims mapped (Secs. 3–6, App. A–E)</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_suites}</div>
          <div class="metric-label">In-repo deterministic CI suites</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_gaps} &middot; {n_blocked}</div>
          <div class="metric-label">Candidate gaps &middot; blocked dependents</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_ext_siphons} <span class="metric-sub">({n_ext_accounts} accounts)</span></div>
          <div class="metric-label">External repos indexed in Siphon</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_open_tasks}{claimed_sub_html}</div>
          <div class="metric-label">Open machine-gated tasks</div>
        </div>
      </div>

      <div class="credit-callout">
        <strong>Author Response &amp; Fair-Scrutiny Notice (V. Chandrasekaran, Stanford):</strong>
        <a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:2611.34924v1</a> states its own open obligations transparently (footnotes 18 and 20) and gives the community concrete mathematical claims to test.
        Pinpointing a missing premise tests a specific derivation step; it does not settle whether 4D null-cone quantum gravity works.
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
          <span class="section-kicker">Campaign 001 &middot; Verification Topology &middot; Built {esc(updated_utc)} &middot; Siphon Cutoff {esc(siphon_cutoff)}</span>
          <h2 id="map-heading">Verification Flow Observatory</h2>
          <p class="section-lead">
            Every node and edge below comes directly from pinned commits, Lean/Python CI witnesses, and open task gates&mdash;zero simulated traffic.
            External Siphon edges reflect <em>indexed, source-inspected external repositories</em> (including AI-assisted and derivative audits), not independent confirmation or locally replayed CI.
            Hover or focus any node to trace its verification path; click to inspect.
          </p>
        </div>
      </div>

      <div id="observatory-shell" class="map-shell">
        <div class="obs-controls">
          <div class="obs-tablist" role="tablist" aria-label="Observatory views">
            <button type="button" role="tab" id="tab-flow" class="obs-tab" data-obs-view="flow" aria-controls="panel-flow" aria-selected="true" tabindex="0">
              Ecosystem Flow ({n_total_repos} Repos &rarr; {n_claims} Claims &rarr; {n_active_tasks} Tasks)
            </button>
            <button type="button" role="tab" id="tab-dag" class="obs-tab" data-obs-view="dag" aria-controls="panel-dag" aria-selected="false" tabindex="-1">
              Claim Dependencies (C01&ndash;C{n_claims:02d} DAG)
            </button>
          </div>
          <div class="obs-right-controls">
            <button type="button" id="obs-motion-btn" class="obs-motion-btn">Pause flow</button>
          </div>
        </div>

        <div class="map-toolbar">
          <div class="map-legend">
            <span class="legend-item"><span class="legend-swatch swatch-verified"></span>Verified / In-repo CI</span>
            <span class="legend-item"><span class="legend-swatch swatch-partial"></span>Partial / Lean repo</span>
            <span class="legend-item"><span class="legend-swatch swatch-open"></span>Open / Task / Py repo</span>
            <span class="legend-item"><span class="legend-swatch swatch-gap"></span>Gap / Obstruction</span>
            <span class="legend-item"><span class="legend-swatch swatch-blocked"></span>Blocked upstream</span>
          </div>
          <span class="map-hint">Layer 1 CI: L=Lean 4 &middot; S=SymPy &middot; N=Numerical (Layer 2 manual review shown separately below)</span>
        </div>

        <p class="map-pan-cue" aria-hidden="true">Swipe horizontally to pan the full observatory &harr;</p>
        <div class="obs-panels">
          <div id="panel-flow" role="tabpanel" aria-labelledby="tab-flow">
            <div class="map-scroll">
              {flow_svg}
            </div>
          </div>

          <div id="panel-dag" role="tabpanel" aria-labelledby="tab-dag" hidden>
            <div class="map-scroll">
              {dag_svg}
            </div>
          </div>
        </div>

        <div class="obs-readout" id="obs-readout" role="status" aria-live="polite" aria-atomic="true" data-dag-readout="{n_claims} claims linked by {n_dag_edges} directed dependency edges (C01–C{n_claims:02d}). Hover or focus any claim to trace upstream dependencies and downstream impact; click to inspect.">
          <span class="obs-readout-dot" aria-hidden="true"></span>
          <span id="obs-readout-text">{n_total_repos} indexed repos (1 in-repo CI + {n_ext_siphons} pinned external) &rarr; {n_flow_links} real links across {n_claims} claims, {n_active_tasks} open tasks &amp; {len(graves)} obstructions. Hover or focus any node to trace; click to inspect.</span>
        </div>
        <span id="obs-focus-desc" hidden></span>

        <div class="obs-stream" role="region" aria-label="Campaign ledger snapshot">
          <div class="obs-stream-head">
            <span class="obs-stream-kicker">Campaign Ledger Snapshot &middot; Built {esc(updated_utc)} (Static Build &mdash; In-Repo CI {esc(release_tag)} &amp; {n_ext_siphons} Pinned External Commits through {esc(siphon_cutoff)})</span>
            <a class="obs-stream-all" href="#siphon">All {n_total_repos} sources &darr;</a>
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
            <strong>Layer 1 CI</strong> (compiled Lean 4 <code>.thmInfo</code> theorems, SymPy, and zero-skip pytest witnesses) and
            <strong>Layer 2 Scope</strong> (manual maintainer assessment &amp; independent specialist peer review)
            occupy separate columns and are never collapsed. Click <em>Inspect</em> on any claim to see exact theorem/test symbols and review rationale.
          </p>
        </div>
      </div>

      <div class="filter-row" role="group" aria-label="Filter claims by status">
        <button type="button" class="filter-chip" data-claim-filter="all" aria-pressed="true">All ({n_claims})</button>
        <button type="button" class="filter-chip" data-claim-filter="gaps" aria-pressed="false">Gaps identified ({n_gaps})</button>
        <button type="button" class="filter-chip" data-claim-filter="blocked" aria-pressed="false">Blocked upstream ({n_blocked})</button>
        <button type="button" class="filter-chip" data-claim-filter="open" aria-pressed="false">Open / Unverified ({n_open_claims})</button>
        <button type="button" class="filter-chip" data-claim-filter="checked" aria-pressed="false">Checked / Partial ({n_checked_claims})</button>
      </div>

      <div tabindex="0" role="region" aria-labelledby="claims-table-caption" class="table-wrapper">
        <table class="claims-table">
          <caption id="claims-table-caption">
            Campaign 001 claims for Chandrasekaran (arXiv:2611.34924v1; Sec. 5.4 spatial topology queued for extension). Layer 1 CI (L/S/N) reflects compiled Lean .thmInfo &amp; zero-skip pytest witnesses; Layer 2 Scope reflects manual maintainer review ({esc(spec_caption_note)}).
          </caption>
          <thead>
            <tr>
              <th scope="col">ID</th>
              <th scope="col">Claim &amp; Primary Location</th>
              <th scope="col">Status</th>
              <th scope="col">Layer 1 CI (L/S/N)</th>
              <th scope="col">Layer 2 Scope</th>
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
          <h2 id="siphon-heading">The Siphon: Verification Efforts Indexed</h2>
          <p class="section-lead">
            Independent checks happen across universities, standalone repositories, and agent workflows.
            We index our in-repo CI suite (<code>S01</code>) alongside {n_ext_siphons} external repositories across {n_ext_accounts} owner accounts
            targeting <code>arXiv:2611.34924v1</code>&mdash;explicitly recording original provenance, derivative simplifications,
            pinned commit SHAs, licenses, and replay status. Indexing credits authors without implying endorsement.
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
          Published external critiques and notes engaging <code>arXiv:2611.34924v1</code> directly.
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
            Every open task names a deterministic acceptance gate, reservation link, and scope reviewer.
            Analysis-heavy Lean tasks (<code>T02</code>, <code>T05</code>, <code>T06</code>, <code>T08</code>) recommend a pinned-Mathlib external repository indexed via Route B.
            Machine-readable feed: <a href="api/tasks.json"><code>/api/tasks.json</code></a>.
          </p>
        </div>
      </div>

      <div class="filter-row" role="group" aria-label="Filter active tasks by verifier type">
        <button type="button" class="filter-chip" data-task-filter="all" aria-pressed="true">Active ({n_active_tasks})</button>
        <button type="button" class="filter-chip" data-task-filter="lean" aria-pressed="false">Lean 4 ({task_counts['lean']})</button>
        <button type="button" class="filter-chip" data-task-filter="symbolic" aria-pressed="false">Symbolic ({task_counts['symbolic']})</button>
        <button type="button" class="filter-chip" data-task-filter="numerical" aria-pressed="false">Numerical ({task_counts['numerical']})</button>
        <button type="button" class="filter-chip" data-task-filter="analytical_or_numerical" aria-pressed="false">Analytical / Numerical ({task_counts['analytical_or_numerical']})</button>
        <a class="filter-chip filter-chip-link" href="{esc(propose_issue_url)}" target="_blank" rel="noopener noreferrer">Propose direction &nearr;</a>
        <a class="filter-chip filter-chip-link" href="{esc(siphon_issue_url)}" target="_blank" rel="noopener noreferrer">Submit / federate repo (Route B) &nearr;</a>
      </div>

      <div class="card-grid">
        {render_task_cards(active_tasks, claim_issue_url)}
      </div>
      <p id="tasks-empty" class="empty-state"{tasks_empty_attr}>
        No open tasks currently listed under this verifier track. Check other tracks, <a href="{esc(propose_issue_url)}" target="_blank" rel="noopener noreferrer">propose a new direction</a>, or index an external repository via <a href="#route-b">Route B</a>.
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
            so contributors do not repeat obstructed routes (machine-readable feed: <a href="api/graveyard.json"><code>/api/graveyard.json</code></a>).
          </p>
        </div>
      </div>

      {render_graveyard_items(graves, repo_url, release_tag)}
    </section>

    <section id="join" aria-labelledby="join-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">External Agent, Human &amp; Federated Lab Protocol</span>
          <h2 id="join-heading">How to Contribute &amp; Coordinate (/join.txt)</h2>
          <p class="section-lead">
            Give any coding agent <code>https://solvequantumgravity.com/join.txt</code>, or use our structured
            GitHub intake forms below to propose directions, ask questions, post corrections or specialist reviews,
            point us to external repositories, or federate a verification lab. Read our
            <a href="{esc(governance_url)}" target="_blank" rel="noopener noreferrer">Governance &amp; Triage Playbook</a>.
          </p>
        </div>
        <div class="section-actions">
          <button type="button" class="btn btn-primary" data-copy-target="#join-protocol-text">Copy full join.txt</button>
          <a class="btn" href="api/claims.json">claims.json</a>
          <a class="btn" href="api/tasks.json">tasks.json</a>
          <a class="btn" href="api/graveyard.json">graveyard.json</a>
        </div>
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
        <strong>solvequantumgravity.com</strong> &middot; {esc(release_tag)} ({esc(updated_utc)}) &middot; Maintained by Xavier Butler &middot; MIT License.<br>
        <strong>Attribution &amp; AI Disclosure:</strong> Coded collaboratively with <strong>Gemini 4 Neon</strong> and verified deterministically via Lean 4.36.0 (pre-build CST policy + isolated kernel + official <code>leanchecker</code>), SymPy, mpmath, and isolated zero-skip pytest.
        {esc(spec_footer_note)}&mdash;author responses, corrections, and independent reviews are warmly welcomed via
        <a href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">GitHub Issues</a>.<br>
        Directly inspired by <a href="https://pequalnp.com" target="_blank" rel="noopener noreferrer">pequalnp.com</a> (Amichai Mantinband &amp; Lior),
        <a href="https://ecdsa.fail" target="_blank" rel="noopener noreferrer">ecdsa.fail</a>, and
        <a href="https://www.yukon.org" target="_blank" rel="noopener noreferrer">yukon.org</a> (Eigen Labs).
        Campaign 001 studies V. Chandrasekaran, <a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:2611.34924v1</a>.
      </div>
      <div class="footer-links">
        <a href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub</a>
        <a href="{esc(governance_url)}" target="_blank" rel="noopener noreferrer">Governance</a>
        <a href="{esc(security_url)}" target="_blank" rel="noopener noreferrer">Security</a>
        <a href="{esc(review_issue_url)}" target="_blank" rel="noopener noreferrer">Author Responses &amp; Errata</a>
        <a href="{esc(siphon_issue_url)}" target="_blank" rel="noopener noreferrer">Federate / Submit Repo</a>
        <a href="join.txt">/join.txt</a>
        <a href="api/claims.json">/api/claims.json</a>
        <a href="api/tasks.json">/api/tasks.json</a>
        <a href="api/graveyard.json">/api/graveyard.json</a>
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
  <script src="assets/app.js" defer></script>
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
  <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
  <link rel="stylesheet" href="/assets/styles.css">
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
