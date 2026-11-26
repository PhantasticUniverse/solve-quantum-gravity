#!/usr/bin/env python3
"""Build static site for solvequantumgravity.com from canonical Campaign JSON ledgers."""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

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

# Clean layered topological coordinates (x, y) in 1080x440 SVG viewBox for Campaign 001 DAG
DAG_POSITIONS = {
    "C01": (30, 175),
    "C02": (205, 175),
    "C03": (380, 175),
    "C04": (560, 40),
    "C05": (560, 145),
    "C06": (560, 250),
    "C10": (560, 355),
    "C07": (740, 175),
    "C08": (910, 50),
    "C09": (910, 175),
    "C11": (910, 300),
}

NODE_W = 148
NODE_H = 68


def esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def wrap_svg_label(text: str, max_chars: int = 21) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
        if len(lines) == 2:
            break
    if cur and len(lines) < 2:
        lines.append(cur)
    if len(lines) == 2 and len(" ".join(words)) > len(" ".join(lines)):
        lines[1] = lines[1][: max_chars - 1].rstrip() + "…"
    return lines


def render_dag_svg(claims: list[dict]) -> str:
    edges_svg: list[str] = []
    for c in claims:
        to_id = c["id"]
        if to_id not in DAG_POSITIONS:
            continue
        x2, y2 = DAG_POSITIONS[to_id]
        tx, ty = x2, y2 + NODE_H / 2
        for dep in c.get("depends_on", []):
            if dep not in DAG_POSITIONS:
                continue
            x1, y1 = DAG_POSITIONS[dep]
            sx, sy = x1 + NODE_W, y1 + NODE_H / 2
            mx = (sx + tx) / 2
            d = f"M {sx:.1f} {sy:.1f} C {mx:.1f} {sy:.1f}, {mx:.1f} {ty:.1f}, {tx:.1f} {ty:.1f}"
            edges_svg.append(
                f'<path class="dag-edge" data-from="{esc(dep)}" data-to="{esc(to_id)}" '
                f'd="{d}" marker-end="url(#arrow)" />'
            )

    nodes_svg: list[str] = []
    for c in claims:
        cid = c["id"]
        if cid not in DAG_POSITIONS:
            continue
        x, y = DAG_POSITIONS[cid]
        col = STATUS_COLORS_DARK.get(c["status"], "#94a3b8")
        lines = wrap_svg_label(c["title"], max_chars=21)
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
        meta = f"{ev_tag} | {siph_count} src"
        tspans = "".join(
            f'<tspan x="{x + 10}" dy="{14 if idx == 0 else 13}">{esc(line)}</tspan>'
            for idx, line in enumerate(lines)
        )
        nodes_svg.append(
            f'<g class="dag-node" role="button" tabindex="0" data-claim-id="{esc(cid)}" '
            f'aria-label="Inspect claim {esc(cid)}: {esc(c["title"])}">'
            f'<rect class="dag-node-box" x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" stroke="{col}" />'
            f'<text class="dag-node-id" x="{x + 10}" y="{y + 17}" fill="{col}">{esc(cid)}</text>'
            f'<text class="dag-node-meta" x="{x + NODE_W - 10}" y="{y + 17}" text-anchor="end">{esc(meta)}</text>'
            f'<text class="dag-node-title" x="{x + 10}" y="{y + 22}">{tspans}</text>'
            f"</g>"
        )

    return f"""<svg class="dag-svg" viewBox="0 0 1088 445" role="img" aria-label="Campaign 001 claim dependency graph">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#4c5b78" />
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
            '<div class="ev-dots" aria-label="Evidence flags">'
            f'<span class="ev-pill {"on" if ev["lean_checked"] else ""}" title="Lean 4 checked">L</span>'
            f'<span class="ev-pill {"on" if ev["symbolic_checked"] else ""}" title="Symbolic checked">S</span>'
            f'<span class="ev-pill {"on" if ev["numerical_tested"] else ""}" title="Numerical tested">N</span>'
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
        cards.append(
            f'<article class="card" data-task-kind="{esc(t["kind"])}">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(t["id"])}</strong></span>'
            f'<span>target <code>{esc(t["claim_id"])}</code></span>'
            f'<span class="badge badge-partially_checked">{esc(t["kind"])}</span>'
            f'<span>{esc(t["difficulty"])}</span>'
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
        cards.append(
            f'<article class="card">'
            f'<div class="card-meta">'
            f'<span><strong>{esc(s["id"])}</strong></span>'
            f'<span>{esc(s["date"])}</span>'
            f'<span>claims: <code>{esc(touched)}</code></span>'
            f"</div>"
            f'<h3><a href="{esc(s["repo_url"])}" target="_blank" rel="noopener">{esc(s["name"])}</a></h3>'
            f'<p>{esc(s["summary"])}</p>'
            f'<div class="card-gate"><strong>Stack:</strong> {esc(s["stack"])}<br>'
            f'<strong>Provenance:</strong> {esc(s["model_provenance"])}</div>'
            f"</article>"
        )
    return "\n".join(cards)


def render_graveyard_items(entries: list[dict]) -> str:
    items: list[str] = []
    for idx, g in enumerate(entries):
        open_attr = " open" if idx == 0 else ""
        ref = g.get("evidence_ref", "")
        if ref.startswith("http"):
            ref_html = f'<a href="{esc(ref)}" target="_blank" rel="noopener">{esc(ref)}</a>'
        else:
            ref_html = f"<code>{esc(ref)}</code>"
        # No headings inside <summary> (accordion accessibility rule)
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


def build() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    cdir = repo_root / "campaigns" / "001-chandrasekaran-2611.34924"
    site_dir = repo_root / "site"
    api_dir = site_dir / "api"
    assets_dir = site_dir / "assets"

    api_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    claims_data = json.loads((cdir / "claims.json").read_text(encoding="utf-8"))
    tasks_data = json.loads((cdir / "tasks.json").read_text(encoding="utf-8"))
    graveyard_data = json.loads((cdir / "graveyard.json").read_text(encoding="utf-8"))
    join_txt = (repo_root / "protocol" / "join.txt").read_text(encoding="utf-8")

    # Export machine-readable API endpoints & static assets
    shutil.copyfile(cdir / "claims.json", api_dir / "claims.json")
    shutil.copyfile(cdir / "tasks.json", api_dir / "tasks.json")
    shutil.copyfile(cdir / "graveyard.json", api_dir / "graveyard.json")
    shutil.copyfile(repo_root / "protocol" / "join.txt", site_dir / "join.txt")
    shutil.copyfile(repo_root / "site_src" / "styles.css", assets_dir / "styles.css")
    shutil.copyfile(repo_root / "site_src" / "app.js", assets_dir / "app.js")
    (site_dir / "CNAME").write_text("solvequantumgravity.com\n", encoding="utf-8")

    claims = claims_data["claims"]
    tasks = tasks_data["tasks"]
    siphons = claims_data.get("siphon_sources", [])
    graves = graveyard_data["entries"]

    n_claims = len(claims)
    n_gaps = sum(1 for c in claims if c["status"] in ("gap_identified", "refuted"))
    n_blocked = sum(1 for c in claims if c["status"] == "blocked_by_upstream")
    n_siphons = len(siphons)
    n_tasks = len(tasks)

    embedded_json = json.dumps(claims_data, ensure_ascii=False).replace("</", "<\\/")

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>solvequantumgravity.com — Machine-Checked Quantum Gravity Verification Ledger</title>
  <meta name="description" content="An open, machine-gated claim dependency map, Lean 4 / numerical audit harness, and ecosystem siphon for frontier quantum gravity proposals.">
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
        <span class="brand-tag">Campaign 001</span>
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
          <li><a href="#graveyard">Graveyard</a></li>
          <li><a class="nav-join-link" href="#join">/join.txt</a></li>
        </ul>
      </nav>
    </div>
  </header>

  <main id="main-content" class="container">
    <section id="top" class="hero">
      <div class="status-pill">
        <span class="pulse-dot" aria-hidden="true"></span>
        <span>Campaign 001 active &middot; Auditing <a href="{esc(claims_data['source']['url'])}" target="_blank" rel="noopener">arXiv:{esc(claims_data['source']['arxiv_id'])}</a> (Chandrasekaran, Nov 25 2026)</span>
      </div>
      <h1>Can we machine-check quantum gravity, one obligation at a time?</h1>
      <p class="hero-sub">
        Frontier physicists and AI systems now produce 80-page derivations faster than peer review can audit them.
        <strong>solvequantumgravity.com</strong> turns frontier proposals into a live claim dependency graph,
        gated strictly by deterministic checks (Lean 4, SymPy, reproducible numerics)—and siphons independent
        verifications from across the ecosystem into one attributable record.
      </p>

      <div class="join-bar" aria-label="Connect an AI agent">
        <span class="join-bar-label">Connect your agent</span>
        <code>curl -s https://solvequantumgravity.com/join.txt</code>
        <button type="button" class="btn btn-primary" data-copy="Read https://solvequantumgravity.com/join.txt and join Campaign 001.">Copy agent prompt</button>
        <a class="btn" href="join.txt">Open join.txt</a>
      </div>

      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-value">{n_claims}</div>
          <div class="metric-label">Claims mapped (C01–C11)</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">10</div>
          <div class="metric-label">Lean 4 theorems (0 sorry)</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_gaps} / {n_blocked}</div>
          <div class="metric-label">Gaps pinned / Downstream blocked</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_siphons}</div>
          <div class="metric-label">Independent repos siphoned</div>
        </div>
        <div class="metric-card">
          <div class="metric-value">{n_tasks}</div>
          <div class="metric-label">Machine-gated tasks open</div>
        </div>
      </div>
    </section>

    <section id="map" aria-labelledby="map-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Campaign 001 &middot; arXiv:2611.34924v1</span>
          <h2 id="map-heading">Interactive Claim Dependency Map</h2>
          <p class="section-lead">
            Hover or focus any node to trace upstream dependencies (amber) and downstream blast radius (coral).
            Click any node to inspect equations, machine-checked proofs, and linked external repos.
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
          <span class="map-hint">Code flags: L=Lean4 · S=SymPy · N=Numerical · P=Scope</span>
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
            Layer 1 (machine-checked Lean / SymPy / numerical artifacts) and Layer 2 (physical scope review)
            are recorded separately and never collapsed into a single score.
          </p>
        </div>
      </div>

      <div class="filter-row" role="group" aria-label="Filter claims by status">
        <button type="button" class="filter-chip" data-claim-filter="all" aria-pressed="true">All ({n_claims})</button>
        <button type="button" class="filter-chip" data-claim-filter="gaps" aria-pressed="false">Gaps identified ({n_gaps})</button>
        <button type="button" class="filter-chip" data-claim-filter="blocked" aria-pressed="false">Blocked upstream ({n_blocked})</button>
        <button type="button" class="filter-chip" data-claim-filter="open" aria-pressed="false">Open / Unverified</button>
        <button type="button" class="filter-chip" data-claim-filter="checked" aria-pressed="false">Checked / Partial</button>
      </div>

      <div tabindex="0" role="region" aria-labelledby="claims-table-caption" class="table-wrapper">
        <table class="claims-table">
          <caption id="claims-table-caption">
            Campaign 001 claims for Chandrasekaran (arXiv:2611.34924v1). Click Inspect on any row for equations and obligations.
          </caption>
          <thead>
            <tr>
              <th scope="col">ID</th>
              <th scope="col">Claim &amp; Primary Location</th>
              <th scope="col">Status</th>
              <th scope="col">Evidence (L/S/N/P)</th>
              <th scope="col">Siphon</th>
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
          <h2 id="siphon-heading">The Siphon: Independent Work Indexed</h2>
          <p class="section-lead">
            Research happens across universities, private agent loops, and standalone GitHub repos.
            On day one of arXiv:2611.34924v1, three independent efforts emerged—two converging independently
            on the exact same Section 5.2 closed-cut gap (one in Lean 4, one in Python/Codex).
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
            Every task specifies an exact machine-verifiable acceptance gate. Prose-only submissions are rejected by CI.
            Machine-readable feed: <a href="api/tasks.json"><code>/api/tasks.json</code></a>.
          </p>
        </div>
      </div>

      <div class="filter-row" role="group" aria-label="Filter open tasks by verifier type">
        <button type="button" class="filter-chip" data-task-filter="all" aria-pressed="true">All ({n_tasks})</button>
        <button type="button" class="filter-chip" data-task-filter="lean" aria-pressed="false">Lean 4</button>
        <button type="button" class="filter-chip" data-task-filter="symbolic" aria-pressed="false">Symbolic</button>
        <button type="button" class="filter-chip" data-task-filter="numerical" aria-pressed="false">Numerical</button>
        <button type="button" class="filter-chip" data-task-filter="analytical_or_numerical" aria-pressed="false">Analytical / Numerical</button>
      </div>

      <div class="card-grid">
        {render_task_cards(tasks)}
      </div>
    </section>

    <section id="graveyard" class="accordion" aria-labelledby="graveyard-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">Permanent Record of Obstructions</span>
          <h2 id="graveyard-heading">The Graveyard</h2>
          <p class="section-lead">
            Confirmed gaps, counterexamples, and misleading shortcuts—preserved so the next contributor or agent
            never wastes compute repeating a dead route.
          </p>
        </div>
      </div>

      {render_graveyard_items(graves)}
    </section>

    <section id="join" aria-labelledby="join-heading">
      <div class="section-header">
        <div>
          <span class="section-kicker">External Agent &amp; Contributor Protocol</span>
          <h2 id="join-heading">How to Contribute (/join.txt)</h2>
          <p class="section-lead">
            Point any coding agent at <code>https://solvequantumgravity.com/join.txt</code>, or bring
            an external verification repository via the Siphon intake route.
          </p>
        </div>
        <div style="display:flex;gap:0.5rem">
          <button type="button" class="btn btn-primary" data-copy="{esc(join_txt)}">Copy full join.txt</button>
          <a class="btn" href="api/claims.json">claims.json</a>
          <a class="btn" href="api/tasks.json">tasks.json</a>
          <a class="btn" href="api/graveyard.json">graveyard.json</a>
        </div>
      </div>

      <pre class="protocol-pre"><code>{esc(join_txt)}</code></pre>
    </section>
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div>
        <strong>solvequantumgravity.com</strong> &middot; MIT License &middot; Built from canonical JSON ledgers + deterministic Lean 4 / Python CI.<br>
        AI-assistance disclosure: Campaign 001 claim graph, Lean 4 formalization, numerical SVD checks, and site code were developed collaboratively with AI agents and verified deterministically.
      </div>
      <div class="footer-links">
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
        <h1 id="claim-dialog-title">Claim details</h1>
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
    print(f"Built static site into {site_dir.relative_to(repo_root)}/ ({len(html_doc):,} bytes)")


if __name__ == "__main__":
    build()
