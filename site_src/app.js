(() => {
  "use strict";

  // 1. Conditional Popover API polyfill (only if native support is missing)
  if (!Object.hasOwn(HTMLElement.prototype, "popover")) {
    import("https://unpkg.com/@oddbird/popover-polyfill@latest/dist/popover.min.js").catch(() => {});
  }

  // 2. Responsive Navbar layout sync (navbar guide: ResizeObserver + setAttribute/removeAttribute)
  const header = document.querySelector(".site-header");
  const inner = header?.querySelector(".header-inner");
  const menu = document.getElementById("site-menu");

  if (header && inner && menu) {
    let lastWidth = 0;

    const syncNavbar = (force = false) => {
      const currentWidth = header.clientWidth;
      const isCurrentlyWide = header.classList.contains("is-wide");
      if (!force && !isCurrentlyWide && currentWidth <= lastWidth) {
        return;
      }
      lastWidth = currentWidth;

      const wasPopoverOpen =
        !isCurrentlyWide &&
        (menu.matches(":popover-open") || menu.classList.contains(":popover-open"));

      header.classList.add("is-measuring", "is-wide");
      menu.removeAttribute("popover");
      const fitsInline = inner.scrollWidth <= inner.clientWidth + 1;

      if (fitsInline) {
        header.classList.add("is-wide");
        menu.removeAttribute("popover");
      } else {
        header.classList.remove("is-wide");
        menu.setAttribute("popover", "auto");
        if (wasPopoverOpen && typeof menu.showPopover === "function") {
          try {
            menu.showPopover();
          } catch (_) {
            // ignore if already open
          }
        }
      }

      requestAnimationFrame(() => header.classList.remove("is-measuring"));
    };

    let rafId = 0;
    const scheduleSync = () => {
      if (rafId) cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(() => {
        rafId = 0;
        syncNavbar(false);
      });
    };

    const ro = new ResizeObserver(scheduleSync);
    ro.observe(header);
    ro.observe(menu);
    syncNavbar(true);

    // Close collapsed popover after clicking an anchor link
    menu.addEventListener("click", (ev) => {
      if (
        !header.classList.contains("is-wide") &&
        ev.target instanceof Element &&
        ev.target.closest("a") &&
        typeof menu.hidePopover === "function"
      ) {
        try {
          menu.hidePopover();
        } catch (_) {}
      }
    });
  }

  // 3. Copy-to-clipboard button for /join.txt command
  document.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const text = btn.getAttribute("data-copy") || "";
      const original = btn.textContent;
      try {
        await navigator.clipboard.writeText(text);
        btn.textContent = "Copied";
        setTimeout(() => {
          btn.textContent = original;
        }, 1600);
      } catch (_) {
        btn.textContent = "Select & copy";
        setTimeout(() => {
          btn.textContent = original;
        }, 1800);
      }
    });
  });

  // 4. Parse embedded canonical campaign dataset
  const dataEl = document.getElementById("campaign-data");
  if (!dataEl) return;
  const DATA = JSON.parse(dataEl.textContent || "{}");
  const claimsById = new Map((DATA.claims || []).map((c) => [c.id, c]));
  const siphonsById = new Map((DATA.siphon_sources || []).map((s) => [s.id, s]));

  // Precompute ancestors and descendants for SVG hover/focus highlighting
  const parentsMap = new Map();
  const childrenMap = new Map();
  for (const c of DATA.claims || []) {
    parentsMap.set(c.id, new Set(c.depends_on || []));
    if (!childrenMap.has(c.id)) childrenMap.set(c.id, new Set());
    for (const dep of c.depends_on || []) {
      if (!childrenMap.has(dep)) childrenMap.set(dep, new Set());
      childrenMap.get(dep).add(c.id);
    }
  }

  const walk = (start, adj) => {
    const visited = new Set();
    const stack = [...(adj.get(start) || [])];
    while (stack.length) {
      const curr = stack.pop();
      if (visited.has(curr)) continue;
      visited.add(curr);
      for (const nxt of adj.get(curr) || []) stack.push(nxt);
    }
    return visited;
  };

  // 5. Interactive DAG hover/focus highlighting
  const dagNodes = document.querySelectorAll(".dag-node");
  const dagEdges = document.querySelectorAll(".dag-edge");

  const clearHighlight = () => {
    dagNodes.forEach((n) => n.classList.remove("is-dim"));
    dagEdges.forEach((e) => e.classList.remove("is-dim", "is-upstream", "is-downstream"));
  };

  const highlightClaim = (cid) => {
    const ancestors = walk(cid, parentsMap);
    const descendants = walk(cid, childrenMap);
    dagNodes.forEach((n) => {
      const nid = n.getAttribute("data-claim-id");
      const active = nid === cid || ancestors.has(nid) || descendants.has(nid);
      n.classList.toggle("is-dim", !active);
    });
    dagEdges.forEach((e) => {
      const from = e.getAttribute("data-from");
      const to = e.getAttribute("data-to");
      const isUp = (to === cid || ancestors.has(to)) && ancestors.has(from);
      const isDown = (from === cid || descendants.has(from)) && descendants.has(to);
      e.classList.toggle("is-upstream", isUp);
      e.classList.toggle("is-downstream", isDown);
      e.classList.toggle("is-dim", !isUp && !isDown);
    });
  };

  dagNodes.forEach((node) => {
    const cid = node.getAttribute("data-claim-id");
    node.addEventListener("pointerenter", () => highlightClaim(cid));
    node.addEventListener("pointerleave", clearHighlight);
    node.addEventListener("focus", () => highlightClaim(cid));
    node.addEventListener("blur", clearHighlight);
    node.addEventListener("click", () => openClaimDialog(cid));
    node.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        openClaimDialog(cid);
      }
    });
  });

  // 6. Native Modal Claim Inspector (<dialog closedby="any"> + Safari light-dismiss fallback)
  const dialog = document.getElementById("claim-dialog");
  const dialogIdBadge = document.getElementById("dialog-claim-id");
  const dialogStatusBadge = document.getElementById("dialog-claim-status");
  const dialogTitle = document.getElementById("claim-dialog-title");
  const dialogBody = document.getElementById("dialog-claim-body");

  if (dialog) {
    dialog.addEventListener("close", () => {
      dialog.returnValue = "";
    });

    // Mandatory fallback for browsers without native <dialog closedby="any"> (e.g. Safari)
    if (!("closedBy" in HTMLDialogElement.prototype)) {
      const outside = (ev, el) => {
        const r = el.getBoundingClientRect();
        return ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom;
      };
      let pressedOutside = false;
      dialog.addEventListener("pointerdown", (ev) => {
        pressedOutside = outside(ev, dialog);
      });
      dialog.addEventListener("pointerup", (ev) => {
        if (pressedOutside && outside(ev, dialog)) dialog.close();
      });
    }
  }

  const escapeHtml = (s) =>
    String(s)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");

  function openClaimDialog(cid) {
    const c = claimsById.get(cid);
    if (!c || !dialog) return;

    dialogIdBadge.textContent = c.id;
    dialogStatusBadge.className = `badge badge-${c.status}`;
    dialogStatusBadge.textContent = c.status.replaceAll("_", " ");
    dialogTitle.textContent = c.title;

    const ev = c.evidence || {};
    const deps = (c.depends_on || []).length ? c.depends_on.join(", ") : "None (root claim)";
    const downstream = [...walk(cid, childrenMap)].sort();
    const downStr = downstream.length ? downstream.join(", ") : "None (leaf claim)";

    const obligationsHtml = (c.open_obligations || [])
      .map((item) => `<li>${escapeHtml(item)}</li>`)
      .join("");

    const auditsHtml = (c.audit_refs || []).length
      ? `<ul class="dialog-list">${c.audit_refs
          .map((r) => `<li><code>${escapeHtml(r)}</code></li>`)
          .join("")}</ul>`
      : `<p style="margin:0;color:var(--ink-muted)">No in-repo machine check yet. See open Task Desk below.</p>`;

    const siphonHtml = (c.siphon_refs || []).length
      ? `<ul class="dialog-list">${c.siphon_refs
          .map((sid) => {
            const s = siphonsById.get(sid);
            if (!s) return "";
            return `<li><strong>${escapeHtml(s.id)}: ${escapeHtml(s.name)}</strong> (${escapeHtml(
              s.stack
            )}) — <a href="${escapeHtml(s.repo_url)}" target="_blank" rel="noopener">source</a></li>`;
          })
          .join("")}</ul>`
      : `<p style="margin:0;color:var(--ink-muted)">No external siphon records linked yet.</p>`;

    dialogBody.innerHTML = `
      <div>
        <p class="dialog-section-label">Primary Source Anchor</p>
        <p style="margin:0;font-family:var(--font-mono);font-size:0.84rem">${escapeHtml(c.location)}</p>
      </div>
      <div>
        <p class="dialog-section-label">Claim Statement</p>
        <p style="margin:0">${escapeHtml(c.statement)}</p>
      </div>
      <div>
        <p class="dialog-section-label">4-Axis Verification Scope</p>
        <div class="ev-dots">
          <span class="ev-pill ${ev.lean_checked ? "on" : ""}">Lean 4: ${ev.lean_checked ? "YES" : "NO"}</span>
          <span class="ev-pill ${ev.symbolic_checked ? "on" : ""}">Symbolic: ${ev.symbolic_checked ? "YES" : "NO"}</span>
          <span class="ev-pill ${ev.numerical_tested ? "on" : ""}">Numerical: ${ev.numerical_tested ? "YES" : "NO"}</span>
          <span class="ev-pill ${ev.physical_scope_reviewed ? "on" : ""}">Scope Reviewed: ${ev.physical_scope_reviewed ? "YES" : "NO"}</span>
        </div>
      </div>
      <div>
        <p class="dialog-section-label">Dependency Graph Position</p>
        <p style="margin:0;font-family:var(--font-mono);font-size:0.84rem">
          Depends on: <strong>${escapeHtml(deps)}</strong> &nbsp;|&nbsp; Downstream blast radius: <strong>${escapeHtml(downStr)}</strong>
        </p>
      </div>
      <div>
        <p class="dialog-section-label">Open Obligations &amp; Findings</p>
        <ul class="dialog-list">${obligationsHtml}</ul>
      </div>
      <div>
        <p class="dialog-section-label">In-Repo Machine Audits</p>
        ${auditsHtml}
      </div>
      <div>
        <p class="dialog-section-label">Linked Ecosystem Siphon Sources</p>
        ${siphonHtml}
      </div>
    `;

    dialog.showModal();
  }

  document.querySelectorAll("[data-inspect-claim]").forEach((btn) => {
    btn.addEventListener("click", () => {
      openClaimDialog(btn.getAttribute("data-inspect-claim"));
    });
  });

  // 7. Filter chips for Claim Ledger table
  const claimFilterBtns = document.querySelectorAll("[data-claim-filter]");
  const claimRows = document.querySelectorAll(".claims-table tbody tr[data-status]");
  claimFilterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const group = btn.getAttribute("data-claim-filter");
      claimFilterBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      claimRows.forEach((row) => {
        const st = row.getAttribute("data-status");
        const show =
          group === "all" ||
          (group === "gaps" && (st === "gap_identified" || st === "refuted")) ||
          (group === "blocked" && st === "blocked_by_upstream") ||
          (group === "open" &&
            (st === "open_obligation" || st === "unverified_assumption" || st === "unverified")) ||
          (group === "checked" && (st === "verified_within_scope" || st === "partially_checked"));
        row.hidden = !show;
      });
    });
  });

  // 8. Filter chips for Task Desk cards
  const taskFilterBtns = document.querySelectorAll("[data-task-filter]");
  const taskCards = document.querySelectorAll("[data-task-kind]");
  taskFilterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const kind = btn.getAttribute("data-task-filter");
      taskFilterBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      taskCards.forEach((card) => {
        const ck = card.getAttribute("data-task-kind");
        card.hidden = !(kind === "all" || ck === kind);
      });
    });
  });
})();
