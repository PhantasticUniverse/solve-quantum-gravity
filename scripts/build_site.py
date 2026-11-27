#!/usr/bin/env python3
"""Build static site for solvequantumgravity.com from canonical Campaign JSON ledgers."""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlparse

AUDIT_REL_RE = re.compile(r"^audits/[A-Za-z0-9._/-]+$")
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
    "siphon": "Siphon",
}

DIFFICULTY_LABELS = {
    "warmup": "Warmup",
    "solid": "Solid",
    "hard": "Hard",
    "open_research": "Open Research",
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


def esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def safe_https(url: str) -> str:
    if not isinstance(url, str) or not url or any(ch.isspace() or ord(ch) < 32 for ch in url):
        raise ValueError(f"Unsafe or malformed URL rejected during site build: {url!r}")
    p = urlparse(url)
    if p.scheme != "https" or not p.netloc:
        raise ValueError(f"Unsafe or non-https URL rejected during site build: {url!r}")
    return url


def safe_audit_rel(ref: str) -> str:
    if not isinstance(ref, str) or not AUDIT_REL_RE.fullmatch(ref):
        raise ValueError(f"Unsafe audit relative path rejected during site build: {ref!r}")
    p = Path(ref)
    if p.is_absolute() or len(p.parts) < 3 or any(part.startswith(".") or part == ".." for part in p.parts):
        raise ValueError(f"Audit ref must be a clean audits/<suite>/<file> path: {ref!r}")
    if p.suffix.lower() not in ALLOWED_AUDIT_EXTENSIONS:
        raise ValueError(f"Disallowed extension in mirrored audit ref: {ref!r}")
    return ref


def safe_json_for_script(obj: dict) -> str:
    raw = json.dumps(obj, ensure_ascii=False)
    return (
        raw.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def render_dag_svg(claims: list[dict]) -> str:
    missing = [c["id"] for c in claims if c["id"] not in DAG_POSITIONS]
    if missing:
        raise ValueError(f"DAG_POSITIONS missing claim(s): {missing}. Add explicit topological coordinates.")

    edges_svg: list[str] = []
    for c in claims:
        to_id = c["id"]
        x2, y2 = DAG_POSITIONS[to_id]
        tx, ty = x2, y2 + NODE_H / 2
        for dep in c.get("depends_on", []):
            x1, y1 = DAG_POSITIONS[dep]
            sx, sy = x1 + NODE_W, y1 + NODE_H / 2
            # Route bottom-lane edges cleanly underneath intermediate nodes (zero box intersections)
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
                ("P", "physical_scope_reviewed"),
            )
        )
        siph_count = len(c.get("siphon_refs", []))
        meta = f"{ev_tag} · {siph_count} src"
        tspans = "".join(
            f'<tspan x="{x + 9}" dy="{14 if idx == 0 else 13}">{esc(line)}</tspan>'
            for idx, line in enumerate(lines)
        )
        nodes_svg.append(
            f'<g class="dag-node" role="button" tabindex="0" data-claim-id="{esc(cid)}" '
            f'aria-label="Inspect claim {esc(cid)}: {esc(c["title"])}">'
            f'<rect class="dag-node-box" x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" stroke="{col}" />'
            f'<text class="dag-node-id" x="{x + 9}" y="{y + 17}" fill="{col}">{esc(cid)}</text>'
            f'<text class="dag-node-meta" x="{x + NODE_W - 9}" y="{y + 17}" text-anchor="end">{esc(meta)}</text>'
            f'<text class="dag-node-title" x="{x + 9}" y="{y + 23}">{tspans}</text>'
            f"</g>"
        )

    return f"""<svg class="dag-svg" viewBox="0 0 1132 436" role="group" aria-label="Interactive Campaign 001 claim dependency graph">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#4c5b78" />
    </marker>
    <marker id="arrow-up" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#dbb259" />
    </marker>
    <marker id="arrow-down" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#f27c72" />
    </marker>
  </defs>
  {''.join(edges_svg)}
  {''.join(nodes_svg)}
</svg>"""


def render_claim_rows(claims: list[dict]) -> str:
    rows: list[str] = []
    for c in claims:
        ev = c["evidence"]
        ev_html = (
            '<div class="ev-dots" aria-label="In-repo evidence flags">'
            f'<span class="ev-pill {"on" if ev["lean_checked"] else ""}" title="In-repo Lean 4 checked">L</span>'
            f'<span class="ev-pill {"on" if ev["symbolic_checked"] else ""}" title="In-repo symbolic checked">S</span>'
            f'<span class="ev-pill {"on" if ev["numerical_tested"] else ""}" title="In-repo numerical tested">N</span>'
            f'<span class="ev-pill {"on" if ev["physical_scope_reviewed"] else ""}" title="Physical scope reviewed">P</span>'
            "</div>"
        )
        siph = ", ".join(c.get("siphon_refs", [])) or "—"
        st_label = c["status"].replace("_", " ")
        rows.append(
            f'<tr data-status="{esc(c["status"])}">'
            f'<th scope="row">{esc(c["id"])}</th>'
            f'<td><strong>{esc(c["title"])}</strong><span class="claim-loc">{esc(c["location"])}</span></td>'
            f'<td><span class="badge badge-{esc(c["status"])}">{esc(st_label)}</span></td>'
            f"<td>{ev_html}</td>"
            f'<td><code>{esc(siph)}</code></td>'
            f'<td><button type="button" class="btn" data-inspect-claim="{esc(c["id"])}">Inspect</button></td>'
            f"</tr>"
        )
    return "\n".join(rows)


def render_task_cards(tasks: list[dict]) -> str:
    cards: list[str] = []
    for t in tasks:
        dead = ""
        if t.get("known_dead_ends"):
            dead = f'<p><strong>Known dead end:</strong> {esc(" ".join(t["known_dead_ends"]))}</p>'
        kind_label = KIND_LABELS.get(t["kind"], t["kind"])
        diff_label = DIFFICULTY_LABELS.get(t["difficulty"], t["difficulty"])
        cards.append(
            f'<article class="card" data-task-kind="{esc(t["kind"])}">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(t["id"])}</strong></span>'
            f'<span>target <code>{esc(t["claim_id"])}</code></span>'
            f'<span class="badge badge-neutral">{esc(kind_label)}</span>'
            f'<span>{esc(diff_label)}</span>'
            f"</div>"
            f'<h3>{esc(t["title"])}</h3>'
            f'<p>{esc(t["target"])}</p>'
            f"{dead}"
            f'<div class="card-gate"><strong>Machine gate:</strong> {esc(t["gate"])}</div>'
            f"</article>"
        )
    return "\n".join(cards)


def render_siphon_cards(sources: list[dict]) -> str:
    cards: list[str] = []
    for s in sources:
        touched = ", ".join(s.get("claims_touched", []))
        url = safe_https(s["repo_url"])
        role_badge = "In-repo CI" if s.get("is_self") else "External repo"
        cards.append(
            f'<article class="card">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(s["id"])}</strong></span>'
            f'<span class="badge badge-neutral">{esc(role_badge)}</span>'
            f'<span>{esc(s["date"])}</span>'
            f'<span>claims: <code>{esc(touched)}</code></span>'
            f"</div>"
            f'<h3><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(s["name"])}</a></h3>'
            f'<p>{esc(s["summary"])}</p>'
            f'<div class="card-gate"><strong>Stack:</strong> {esc(s["stack"])}<br>'
            f'<strong>Provenance:</strong> {esc(s["model_provenance"])}<br>'
            f'<strong>Verification status:</strong> {esc(s.get("replay_status", "indexed"))} &middot; License: {esc(s.get("license", "see repo"))}</div>'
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
        items.append(
            f"<details{open_attr}>"
            f"<summary><span><code>{esc(g['id'])}</code> &middot; <code>{esc(g['claim_id'])}</code> &mdash; {esc(g['title'])}</span></summary>"
            f'<div class="grave-body">'
            f'<div class="grave-verdict">{esc(g["verdict"])}</div>'
            f"<p>{esc(g['summary'])}</p>"
            f"<p><strong>Evidence artifact:</strong> {ref_html}</p>"
            f"</div>"
            f"</details>"
        )
    return "\n".join(items)


def mirror_audit_files(repo_root: Path, site_dir: Path, claims: list[dict], graves: list[dict]) -> int:
    """Mirror referenced local audit source files into site/audits/ so every link resolves on-domain."""
    refs: set[str] = set()
    for c in claims:
        for r in c.get("audit_refs", []):
            refs.add(r)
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
    # Count unique audit suite directories referenced
    suites = {Path(r).parts[1] for r in refs if len(Path(r).parts) >= 2 and Path(r).parts[0] == "audits"}
    return len(suites)


def build() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    cdir = repo_root / "campaigns" / "001-chandrasekaran-2611.34924"
    site_dir = repo_root / "site"
    api_dir = site_dir / "api"
    assets_dir = site_dir / "assets"

    # Rebuild site/ completely from scratch so no rogue committed files (_redirects, evil.html, etc.) can persist
    if site_dir.exists():
        shutil.rmtree(site_dir)
    api_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    claims_data = json.loads((cdir / "claims.json").read_text(encoding="utf-8"))
    tasks_data = json.loads((cdir / "tasks.json").read_text(encoding="utf-8"))
    graveyard_data = json.loads((cdir / "graveyard.json").read_text(encoding="utf-8"))
    join_txt = (repo_root / "protocol" / "join.txt").read_text(encoding="utf-8")

    repo_url = safe_https(claims_data["repo_url"])
    paper_url = safe_https(claims_data["source"]["url"])
    paper_pdf = safe_https(claims_data["source"]["pdf_url"])
    issues_url = safe_https(f"{repo_url}/issues")

    shutil.copyfile(cdir / "claims.json", api_dir / "claims.json")
    shutil.copyfile(cdir / "tasks.json", api_dir / "tasks.json")
    shutil.copyfile(cdir / "graveyard.json", api_dir / "graveyard.json")
    shutil.copyfile(repo_root / "protocol" / "join.txt", site_dir / "join.txt")
    shutil.copyfile(repo_root / "site_src" / "styles.css", assets_dir / "styles.css")
    shutil.copyfile(repo_root / "site_src" / "app.js", assets_dir / "app.js")
    (assets_dir / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    (site_dir / "CNAME").write_text("solvequantumgravity.com\n", encoding="utf-8")
    (site_dir / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  X-Frame-Options: DENY\n\n"
        "/audits/*\n"
        "  Content-Type: text/plain; charset=utf-8\n"
        "  Content-Disposition: inline\n"
        "  X-Content-Type-Options: nosniff\n\n"
        "/join.txt\n"
        "  Content-Type: text/plain; charset=utf-8\n"
        "  X-Content-Type-Options: nosniff\n",
        encoding="utf-8",
    )

    claims = claims_data["claims"]
    tasks = tasks_data["tasks"]
    siphons = claims_data.get("siphon_sources", [])
    graves = graveyard_data["entries"]

    n_suites = mirror_audit_files(repo_root, site_dir, claims, graves)

    n_claims = len(claims)
    n_gaps = sum(1 for c in claims if c["status"] in ("gap_identified", "refuted"))
    n_blocked = sum(1 for c in claims if c["status"] == "blocked_by_upstream")
    n_open_claims = sum(
        1 for c in claims if c["status"] in ("open_obligation", "unverified_assumption", "unverified")
    )
    n_checked_claims = sum(
        1 for c in claims if c["status"] in ("verified_within_scope", "partially_checked")
    )
    n_ext_siphons = sum(1 for s in siphons if not s.get("is_self", False))
    n_open_tasks = sum(1 for t in tasks if t["status"] == "open")

    task_counts = {k: sum(1 for t in tasks if t["kind"] == k) for k in KIND_LABELS}
    agent_prompt = "Read https://solvequantumgravity.com/join.txt and join Campaign 001."
    embedded_json = safe_json_for_script(claims_data)

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>solvequantumgravity.com — Open Machine-Checked Quantum Gravity Verification Ledger</title>
  <meta name="description" content="An open, machine-gated claim dependency map, Lean 4 / numerical / symbolic audit harness, and ecosystem siphon for frontier quantum gravity proposals. Campaign 001 audits arXiv:2611.34924v1.">
  <link rel="canonical" href="https://solvequantumgravity.com/">
  <link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="solvequantumgravity.com">
  <meta property="og:url" content="https://solvequantumgravity.com/">
  <meta property="og:title" content="solvequantumgravity.com — Machine-Checked Quantum Gravity Verification Ledger">
  <meta property="og:description" content="Open claim dependency map, Lean 4 &amp; numerical audit suites, and ecosystem siphon for frontier quantum gravity proposals (Campaign 001: arXiv:2611.34924v1).">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="solvequantumgravity.com — Quantum Gravity Verification Ledger">
  <meta name="twitter:description" content="Machine-gated claim dependency map, Lean 4 / SVD / SymPy audits, and ecosystem siphon for arXiv:2611.34924v1.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/styles.css">
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to content</a>

  <header class="site-header">
    <div class="header-inner">
      <a class="site-brand" href="#top">
        <span class="brand-mark">solvequantumgravity.com</span>
        <span class="brand-tag">Campaign 001 &middot; v{esc(claims_data.get('version', '0.2.0'))}</span>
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
          <li><a href="#map" aria-current="page">Claim Map</a></li>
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

  <main id="main-content" class="container">
    <section id="top" class="hero">
      <div class="status-pill">
        <span class="status-dot" aria-hidden="true"></span>
        <span>Campaign 001 ({esc(claims_data.get('updated_utc', '2026-11-26'))}) &middot; Constructive audit of <a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:{esc(claims_data['source']['arxiv_id'])}</a> (<a href="{esc(paper_pdf)}" target="_blank" rel="noopener noreferrer">PDF</a>)</span>
      </div>
      <h1>Can we machine-check quantum gravity, one obligation at a time?</h1>
      <p class="hero-sub">
        The domain name is deliberately bold; the day-to-day work is deliberately modest.
        <strong>solvequantumgravity.com</strong> breaks frontier theoretical proposals into an explicit claim
        dependency graph, checks bounded mathematical obligations with deterministic tools (Lean 4, SymPy,
        reproducible numerics), and indexes independent verification work from across the ecosystem into one
        attributable record.
      </p>

      <div class="credit-callout">
        <strong>Campaign 001 acknowledges Venkatesa Chandrasekaran</strong> (Leinweber Institute for Theoretical Physics, Stanford) for
        <em>An algebraic quantization of gravity from the null cone</em> (<a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:2611.34924v1</a>)—an ambitious,
        transparently documented 83-page construction that states its own open obligations explicitly (e.g., footnotes 18 and 20) and gives the community concrete mathematical statements to test.
        Pinpointing an unresolved proof gap tests a specific derivation step; it does not settle whether 4D null-cone quantum gravity ultimately works.
        Directly inspired by <a href="https://pequalnp.com" target="_blank" rel="noopener noreferrer">pequalnp.com</a> (Amichai Mantinband &amp; Lior) and
        <a href="https://www.yukon.org" target="_blank" rel="noopener noreferrer">ecdsa.fail / yukon.org</a> (Eigen Labs).
      </div>

      <div class="join-bar" aria-label="Connect an AI agent">
        <span class="join-bar-label">Agent prompt</span>
        <code>{esc(agent_prompt)}</code>
        <button type="button" class="btn btn-primary" data-copy="{esc(agent_prompt)}">Copy prompt</button>
        <a class="btn" href="join.txt">Open /join.txt</a>
        <a class="btn" href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub repo</a>
      </div>

      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-value">{n_claims}</div>
          <div class="metric-label">Claims mapped (Secs. 3–6, App. A–E)</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_suites}</div>
          <div class="metric-label">In-repo deterministic audit suites</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_gaps} &middot; {n_blocked}</div>
          <div class="metric-label">Proof gaps &middot; blocked dependents</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_ext_siphons}</div>
          <div class="metric-label">External verification repos indexed</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_open_tasks}</div>
          <div class="metric-label">Open machine-gated tasks</div>
        </div>
      </div>
    </section>

    <section id="map" aria-labelledby="map-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Campaign 001 &middot; arXiv:2611.34924v1</span>
          <h2 id="map-heading">Interactive Claim Dependency Map</h2>
          <p class="section-lead">
            Hover or focus any node to trace upstream dependencies (amber) and downstream dependents (coral).
            Click any node to inspect equations, mirrored machine-checked artifacts, and indexed external repos.
          </p>
        </div>
      </div>

      <div class="map-shell">
        <div class="map-toolbar">
          <div class="map-legend">
            <span class="legend-item"><span class="legend-swatch" style="background:#63c795"></span>Verified within scope</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#74b4f0"></span>Partially checked</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#e6b355"></span>Open / Unverified</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#f27c72"></span>Gap identified</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#c79be0"></span>Blocked upstream</span>
          </div>
          <span class="map-hint">In-repo CI flags: L=Lean4 · S=SymPy · N=Numerical · P=Scope · # src=sources</span>
        </div>
        <div class="map-scroll">
          {render_dag_svg(claims)}
        </div>
      </div>
    </section>

    <section id="ledger" aria-labelledby="ledger-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Two-Layer Verification Record</span>
          <h2 id="ledger-heading">Claim Ledger</h2>
          <p class="section-lead">
            Layer 1 (in-repo deterministic Lean / SymPy / numerical CI checks) and Layer 2 (physical scope review)
            are recorded separately and never collapsed into a single score. External repos are listed under Sources.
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
            Campaign 001 claims for Chandrasekaran (arXiv:2611.34924v1; Sec. 5.4 spatial topology queued for extension). L/S/N/P reflect in-repo CI checks; external repos are linked under Sources.
          </caption>
          <thead>
            <tr>
              <th scope="col">ID</th>
              <th scope="col">Claim &amp; Primary Location</th>
              <th scope="col">Status</th>
              <th scope="col">In-repo CI (L/S/N/P)</th>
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
          <span class="section-kicker">Ecosystem Aggregation</span>
          <h2 id="siphon-heading">The Siphon: Verification Efforts Indexed</h2>
          <p class="section-lead">
            Independent checks happen across universities, private agent loops, and standalone repositories.
            Here we index our in-repo CI suite (<code>S01</code>) alongside {n_ext_siphons} external repositories
            targeting <code>arXiv:2611.34924v1</code>—with identical transparency on tooling, model provenance,
            and review status.
          </p>
        </div>
      </div>

      <div class="card-grid">
        {render_siphon_cards(siphons)}
      </div>
    </section>

    <section id="desk" aria-labelledby="desk-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Machine-Gated Queue</span>
          <h2 id="desk-heading">Open Task Desk</h2>
          <p class="section-lead">
            Every task specifies a deterministic acceptance gate. Check open PRs before claiming a task to avoid duplication.
            Machine-readable feed: <a href="api/tasks.json"><code>/api/tasks.json</code></a>.
          </p>
        </div>
      </div>

      <div class="filter-row" role="group" aria-label="Filter open tasks by verifier type">
        <button type="button" class="filter-chip" data-task-filter="all" aria-pressed="true">All ({len(tasks)})</button>
        <button type="button" class="filter-chip" data-task-filter="lean" aria-pressed="false">Lean 4 ({task_counts['lean']})</button>
        <button type="button" class="filter-chip" data-task-filter="symbolic" aria-pressed="false">Symbolic ({task_counts['symbolic']})</button>
        <button type="button" class="filter-chip" data-task-filter="numerical" aria-pressed="false">Numerical ({task_counts['numerical']})</button>
        <button type="button" class="filter-chip" data-task-filter="analytical_or_numerical" aria-pressed="false">Analytical / Numerical ({task_counts['analytical_or_numerical']})</button>
        <button type="button" class="filter-chip" data-task-filter="siphon" aria-pressed="false">Siphon ({task_counts['siphon']})</button>
      </div>

      <div class="card-grid">
        {render_task_cards(tasks)}
      </div>
      <p id="tasks-empty" class="empty-state" hidden>
        No tasks currently listed under this verifier track. Check other tracks or index an external repository via <a href="#join">/join.txt</a>.
      </p>
    </section>

    <section id="graveyard" class="accordion" aria-labelledby="graveyard-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Permanent Record of Obstructions &amp; Dead Ends</span>
          <h2 id="graveyard-heading">Obstructions &amp; Graveyard</h2>
          <p class="section-lead">
            Pinned proof gaps, counterexamples, and scope boundaries—preserved (in the spirit of
            <a href="https://pequalnp.com/graveyard" target="_blank" rel="noopener noreferrer">pequalnp.com/graveyard</a>)
            so contributors do not repeat dead routes.
          </p>
        </div>
      </div>

      {render_graveyard_items(graves, repo_url)}
    </section>

    <section id="join" aria-labelledby="join-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">External Agent &amp; Contributor Protocol</span>
          <h2 id="join-heading">How to Contribute (/join.txt)</h2>
          <p class="section-lead">
            Give any coding agent <code>https://solvequantumgravity.com/join.txt</code>, submit a Siphon link
            for work done elsewhere, or post author responses / errata on
            <a href="{esc(issues_url)}" target="_blank" rel="noopener noreferrer">GitHub Issues</a>.
          </p>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:0.5rem">
          <button type="button" class="btn btn-primary" data-copy-target="#join-protocol-text">Copy full join.txt</button>
          <a class="btn" href="api/claims.json">claims.json</a>
          <a class="btn" href="api/tasks.json">tasks.json</a>
          <a class="btn" href="api/graveyard.json">graveyard.json</a>
        </div>
      </div>

      <pre id="join-protocol-text" class="protocol-pre"><code>{esc(join_txt)}</code></pre>
    </section>
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div>
        <strong>solvequantumgravity.com</strong> &middot; v{esc(claims_data.get('version', '0.2.0'))} ({esc(claims_data.get('updated_utc', '2026-11-26'))}) &middot; Maintained by Xavier Butler &middot; MIT License.<br>
        <strong>Attribution &amp; AI Disclosure:</strong> Coded collaboratively with <strong>Gemini 4 Neon</strong> and verified deterministically via Lean 4.36.0, SymPy, mpmath, and pytest.
        No signed external specialist theoretical-physics peer review of this ledger is documented yet—author responses, corrections, and independent reviews are warmly welcomed via
        <a href="{esc(issues_url)}" target="_blank" rel="noopener noreferrer">GitHub Issues</a>.<br>
        Directly inspired by <a href="https://pequalnp.com" target="_blank" rel="noopener noreferrer">pequalnp.com</a> (Amichai Mantinband &amp; Lior) and
        <a href="https://www.yukon.org" target="_blank" rel="noopener noreferrer">ecdsa.fail / yukon.org</a> (Eigen Labs).
        Campaign 001 studies V. Chandrasekaran, <a href="{esc(paper_url)}" target="_blank" rel="noopener noreferrer">arXiv:2611.34924v1</a>.
      </div>
      <div class="footer-links">
        <a href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer">GitHub</a>
        <a href="{esc(issues_url)}" target="_blank" rel="noopener noreferrer">Author Responses &amp; Errata</a>
        <a href="join.txt">/join.txt</a>
        <a href="api/claims.json">/api/claims.json</a>
        <a href="api/tasks.json">/api/tasks.json</a>
        <a href="api/graveyard.json">/api/graveyard.json</a>
      </div>
    </div>
  </footer>

  <!-- Native modal Claim Inspector (no role="dialog" / aria-modal per dialog guide) -->
  <dialog id="claim-dialog" class="claim-dialog" closedby="any" aria-labelledby="claim-dialog-title">
    <div class="dialog-head">
      <div>
        <div style="display:flex;align-items:center;gap:0.5rem">
          <code id="dialog-claim-id" style="font-weight:700"></code>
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

    (site_dir / "index.html").write_text(html_doc, encoding="utf-8")
    print(f"Built static site into {site_dir.relative_to(repo_root)}/ ({len(html_doc):,} bytes, {n_suites} audit suites mirrored)")


if __name__ == "__main__":
    build()
