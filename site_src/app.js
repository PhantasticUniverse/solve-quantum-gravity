(() => {
  "use strict";

  const PAGE = document.body?.dataset?.page || "";

  // -1. CSP-clean legacy #hash redirects on the Executive Hub (/)
  const resolveLegacyHomeHash = (rawHash) => {
    if (!rawHash || rawHash === "#" || rawHash === "#top") return null;
    if (
      rawHash === "#ledger" ||
      rawHash === "#map" ||
      rawHash === "#obstructions" ||
      rawHash === "#graveyard"
    ) {
      return `/campaigns/001/${rawHash}`;
    }
    let m = rawHash.match(/^#grave-([A-Za-z0-9_-]+)$/);
    if (m) return `/campaigns/001/#grave-${m[1]}`;
    m = rawHash.match(/^#claim-([A-Za-z0-9_-]+)$/);
    if (m) return `/campaigns/001/#claim-${m[1]}`;
    if (rawHash === "#desk" || rawHash === "#tasks") return "/tasks/";
    m = rawHash.match(/^#task-([A-Za-z0-9_-]+)$/);
    if (m) return `/tasks/#task-${m[1]}`;
    if (rawHash === "#external-index" || rawHash === "#siphon") return "/external/";
    if (rawHash === "#siphon-S01") return "/campaigns/001/#ledger";
    m = rawHash.match(/^#siphon-([A-Za-z0-9_-]+)$/);
    if (m) return `/external/#siphon-${m[1]}`;
    if (rawHash === "#commentary") return "/external/#commentary";
    m = rawHash.match(/^#commentary-([A-Za-z0-9_-]+)$/);
    if (m) return `/external/#commentary-${m[1]}`;
    if (rawHash === "#join") return "/participate/#join";
    if (rawHash === "#route-b") return "/participate/#route-b";
    return null;
  };

  if (PAGE === "home") {
    const redirectDest = resolveLegacyHomeHash(window.location.hash);
    if (redirectDest) {
      window.location.replace(redirectDest);
      return;
    }
    window.addEventListener("hashchange", () => {
      const nextDest = resolveLegacyHomeHash(window.location.hash);
      if (nextDest) window.location.replace(nextDest);
    });
  }

  const hasNativePopover = Object.hasOwn(HTMLElement.prototype, "popover");

  // 0. Two-state Theme toggle synced with <meta name="color-scheme">, data-theme, localStorage & cross-tab storage events
  const themeBtn = document.getElementById("theme-toggle");
  const colorSchemeMeta = document.querySelector('meta[name="color-scheme"]');
  const darkMq = window.matchMedia("(prefers-color-scheme: dark)");
  const THEME_STORAGE_KEY = "sqg-theme";
  let savedTheme = null;
  const readStoredTheme = () => {
    try {
      const raw = window.localStorage.getItem(THEME_STORAGE_KEY);
      return raw === "light" || raw === "dark" ? raw : null;
    } catch (_) {
      return null;
    }
  };
  savedTheme = readStoredTheme();

  const systemTheme = () => (darkMq.matches ? "dark" : "light");
  const resolveEffectiveTheme = () => savedTheme || systemTheme();

  const applyTheme = (mode, persist = false) => {
    if (mode === "light" || mode === "dark") {
      document.documentElement.dataset.theme = mode;
      if (colorSchemeMeta) colorSchemeMeta.content = mode;
      savedTheme = mode;
      if (persist) {
        try {
          window.localStorage.setItem(THEME_STORAGE_KEY, mode);
        } catch (_) {}
      }
    } else {
      delete document.documentElement.dataset.theme;
      if (colorSchemeMeta) colorSchemeMeta.content = "light dark";
      savedTheme = null;
      if (persist) {
        try {
          window.localStorage.removeItem(THEME_STORAGE_KEY);
        } catch (_) {}
      }
    }
    const effective = resolveEffectiveTheme();
    if (themeBtn) {
      const nextLabel = effective === "dark" ? "Light" : "Dark";
      const labelEl = themeBtn.querySelector(".theme-toggle-label");
      if (labelEl) labelEl.textContent = nextLabel;
      else themeBtn.textContent = nextLabel;
      themeBtn.setAttribute("aria-pressed", String(effective === "dark"));
      themeBtn.setAttribute("aria-label", `Switch to ${nextLabel.toLowerCase()} color theme`);
    }
  };

  applyTheme(savedTheme, false);
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const target = resolveEffectiveTheme() === "dark" ? "light" : "dark";
      // If target matches system preference, revert to system default rather than invisibly pinning
      applyTheme(target === systemTheme() ? null : target, true);
    });
  }
  if (typeof darkMq.addEventListener === "function") {
    darkMq.addEventListener("change", () => {
      // Never clear an explicit stored override when system preference later changes to match it
      if (!savedTheme) applyTheme(null, false);
    });
  }
  window.addEventListener("storage", (ev) => {
    if (ev.key === THEME_STORAGE_KEY || ev.key === null) {
      applyTheme(readStoredTheme(), false);
    }
  });

  // 1. Responsive Navbar layout sync (ResizeObserver + setAttribute/removeAttribute; server-rendered aria-current="page" preserved)
  const header = document.querySelector(".site-header");
  const inner = header?.querySelector(".header-inner");
  const menu = document.getElementById("site-menu");
  const menuBtn = header?.querySelector(".menu-button");

  if (header && inner && menu) {
    let lastWidth = 0;

    if (!hasNativePopover && menuBtn) {
      menuBtn.addEventListener("click", () => {
        if (!header.classList.contains("is-wide")) {
          menu.classList.toggle("is-open-fallback");
        }
      });
      document.addEventListener("keydown", (ev) => {
        if (ev.key === "Escape") menu.classList.remove("is-open-fallback");
      });
    }

    const syncNavbar = (force = false) => {
      const currentWidth = header.clientWidth;
      const isCurrentlyWide = header.classList.contains("is-wide");
      if (!force && !isCurrentlyWide && currentWidth <= lastWidth) {
        return;
      }
      lastWidth = currentWidth;

      const wasPopoverOpen =
        !isCurrentlyWide &&
        ((hasNativePopover && menu.matches(":popover-open")) ||
          menu.classList.contains("is-open-fallback"));

      header.classList.add("is-measuring", "is-wide");
      menu.removeAttribute("popover");
      const fitsInline = inner.scrollWidth <= inner.clientWidth + 1;

      if (fitsInline) {
        header.classList.add("is-wide");
        menu.removeAttribute("popover");
        menu.classList.remove("is-open-fallback");
      } else {
        header.classList.remove("is-wide");
        menu.setAttribute("popover", "auto");
        if (wasPopoverOpen) {
          if (hasNativePopover && typeof menu.showPopover === "function") {
            try {
              menu.showPopover();
            } catch (_) {}
          } else {
            menu.classList.add("is-open-fallback");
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

    menu.addEventListener("click", (ev) => {
      if (!header.classList.contains("is-wide") && ev.target instanceof Element && ev.target.closest("a")) {
        if (hasNativePopover && typeof menu.hidePopover === "function") {
          try {
            menu.hidePopover();
          } catch (_) {}
        } else {
          menu.classList.remove("is-open-fallback");
        }
      }
    });
  }

  // 2. Copy-to-clipboard buttons (Invoker Commands `command="--copy"` + click fallback + legacy data-copy)
  const copyTimers = new WeakMap();
  let lastCopyAnnouncement = "";

  const reportCopy = (btn, ok) => {
    clearTimeout(copyTimers.get(btn));
    btn.removeAttribute("data-copied");
    btn.removeAttribute("data-failed");
    const liveTip =
      btn.nextElementSibling && btn.nextElementSibling.getAttribute("role") === "status"
        ? btn.nextElementSibling
        : null;
    if (liveTip) {
      let msg = ok ? "Copied" : "Copy failed";
      if (msg === lastCopyAnnouncement) msg += "\u00A0";
      lastCopyAnnouncement = msg;
      liveTip.textContent = "";
      void btn.offsetWidth;
      btn.setAttribute(ok ? "data-copied" : "data-failed", "");
      requestAnimationFrame(() => {
        liveTip.textContent = msg;
      });
      copyTimers.set(
        btn,
        setTimeout(() => {
          btn.removeAttribute("data-copied");
          btn.removeAttribute("data-failed");
          liveTip.textContent = "";
        }, 2000)
      );
      return;
    }
    const original = btn.dataset.origLabel || "Copy";
    btn.setAttribute(ok ? "data-copied" : "data-failed", "");
    btn.textContent = ok ? "Copied" : "Select & copy";
    copyTimers.set(
      btn,
      setTimeout(() => {
        btn.removeAttribute("data-copied");
        btn.removeAttribute("data-failed");
        btn.textContent = original;
      }, ok ? 1600 : 1800)
    );
  };

  const performCopy = async (btn, text) => {
    const clean = String(text || "").trim();
    if (!clean) return;
    try {
      await navigator.clipboard.writeText(clean);
      reportCopy(btn, true);
    } catch (_) {
      reportCopy(btn, false);
    }
  };

  const extractCopySourceText = (target) => {
    if (!target) return "";
    if (target.matches("input, textarea")) return target.value || "";
    return target.textContent || "";
  };

  // Native Invoker Commands (`command="--copy" commandfor="..."`) do not bubble; capture at document
  document.addEventListener(
    "command",
    (ev) => {
      if (ev.command === "--copy" && ev.source instanceof HTMLElement && ev.target instanceof Element) {
        performCopy(ev.source, extractCopySourceText(ev.target));
      }
    },
    true
  );

  // Progressive fallback strictly when native CommandEvent is absent (never double-copy)
  if (!("CommandEvent" in window)) {
    document.addEventListener("click", (ev) => {
      if (ev.defaultPrevented || !(ev.target instanceof Element)) return;
      const btn = ev.target.closest('button[command="--copy"]');
      if (!(btn instanceof HTMLElement)) return;
      const targetId = btn.getAttribute("commandfor");
      const target = targetId ? document.getElementById(targetId) : null;
      if (target) performCopy(btn, extractCopySourceText(target));
    });
  }

  // Legacy data-copy / data-copy-target buttons (exclude Invoker Command buttons so they never double-fire)
  document.querySelectorAll("[data-copy]:not([command]), [data-copy-target]:not([command])").forEach((btn) => {
    btn.dataset.origLabel = btn.textContent || "Copy";
    btn.addEventListener("click", () => {
      let text = btn.getAttribute("data-copy") || "";
      const targetSel = btn.getAttribute("data-copy-target");
      if (targetSel) {
        const el = document.querySelector(targetSel);
        if (el) text = extractCopySourceText(el);
      }
      performCopy(btn, text);
    });
  });

  // 3. Optional lightweight page dataset parsing (feature-detect every page controller without early return)
  const dataEl = document.getElementById("campaign-data");
  let DATA = {};
  if (dataEl) {
    try {
      DATA = JSON.parse(dataEl.textContent || "{}") || {};
    } catch (_) {
      DATA = {};
    }
  }

  const SHORT_CODE = String(DATA.short_code || "001");
  const CAMPAIGN_LABEL = String(DATA.campaign_label || "Campaign 001");
  const CLAIMS_API = String(DATA.claims_api || "");
  const REPO_URL = String(DATA.repo_url || "").replace(/\/+$/, "");
  const REVIEW_EMAIL = String(DATA.review_email || "review@solvequantumgravity.com");
  const RELEASE_TAG = `v${String(DATA.version || "0.8.0")}`;
  const REVIEW_ISSUE_URL = REPO_URL
    ? `${REPO_URL}/issues/new?template=03-correction-or-scope-review.yml`
    : "#";

  const STATUS_LABELS = new Map([
    ["checked_narrow_algebra", "Narrow algebra check"],
    ["acknowledged_obligation", "Acknowledged obligation"],
    ["candidate_derivation_gap", "Candidate derivation gap"],
    ["open_or_blocked", "Open / Blocked"],
  ]);

  const SUBSTATUS_LABELS = new Map([
    ["partial_audit", "Open · partial audit"],
    ["open_obligation", "Open obligation"],
    ["blocked_upstream", "Blocked upstream"],
    ["mixed_open_and_blocked", "Mixed open & blocked"],
    ["narrow_algebra_only", "Narrow algebra only"],
    ["author_flagged_heuristic", "Author-flagged heuristic"],
    ["unestablished_premise", "Unestablished premise"],
  ]);

  const ACTIVE_TASK_STATUSES = new Set([
    "open",
    "claimed",
    "submitted_for_review",
    "partial_evidence_merged",
  ]);

  const TASK_STATUS_LABELS = new Map([
    ["open", "open"],
    ["claimed", "claimed"],
    ["submitted_for_review", "submitted for review"],
    ["partial_evidence_merged", "partial evidence merged"],
    ["verified", "verified"],
    ["closed", "closed"],
  ]);

  const TASK_KIND_LABELS = new Map([
    ["lean", "Lean 4"],
    ["symbolic", "Symbolic"],
    ["numerical", "Numerical"],
    ["analytical_or_numerical", "Analytical / Numerical"],
  ]);

  const HORIZON_LABELS = new Map([
    ["sharp", "Sharp"],
    ["conditional", "Conditional"],
    ["incremental", "Incremental"],
    ["programme", "Programme"],
    ["conceptual", "Conceptual"],
  ]);

  const formatStatusLabel = (st) => STATUS_LABELS.get(st) || String(st || "").replaceAll("_", " ");
  const formatSubstatusLabel = (sub) => SUBSTATUS_LABELS.get(sub) || "";
  const formatHorizonLabel = (h) => HORIZON_LABELS.get(h) || "";

  const lightClaims = Array.isArray(DATA.dag_claims)
    ? DATA.dag_claims
    : Array.isArray(DATA.claims)
    ? DATA.claims
    : [];
  const dagClaimsById = new Map(lightClaims.map((c) => [c.id, c]));
  const siphonsById = new Map((DATA.siphon_sources || []).map((s) => [s.id, s]));
  const tasksById = new Map((DATA.tasks_meta || []).map((t) => [t.id, t]));
  const gravesById = new Map((DATA.graveyard_meta || []).map((g) => [g.id, g]));

  const buildAdjMaps = (claimsList) => {
    const parents = new Map();
    const children = new Map();
    for (const c of claimsList || []) {
      parents.set(c.id, new Set(c.depends_on || []));
      if (!children.has(c.id)) children.set(c.id, new Set());
      for (const dep of c.depends_on || []) {
        if (!children.has(dep)) children.set(dep, new Set());
        children.get(dep).add(c.id);
      }
    }
    return { parents, children };
  };

  const { parents: parentsMap, children: childrenMap } = buildAdjMaps(lightClaims);
  const tasksByClaim = new Map();
  const gravesByClaim = new Map();
  for (const c of lightClaims) {
    tasksByClaim.set(c.id, new Set());
    gravesByClaim.set(c.id, new Set());
  }
  for (const t of DATA.tasks_meta || []) {
    if (ACTIVE_TASK_STATUSES.has(t.status) && tasksByClaim.has(t.claim_id)) {
      tasksByClaim.get(t.claim_id).add(t.id);
    }
  }
  for (const g of DATA.graveyard_meta || []) {
    if (gravesByClaim.has(g.claim_id)) gravesByClaim.get(g.claim_id).add(g.id);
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

  // 4. Explicit single state store + pure setState(patch) reducer across all page controllers
  const obsShell = document.getElementById("observatory-shell");
  const readoutBox = document.getElementById("obs-readout");
  const readoutEl = document.getElementById("obs-readout-text");
  const focusDescEl = document.getElementById("obs-focus-desc");

  const flowNodes = [...document.querySelectorAll(".flow-node")];
  const flowEdges = [...document.querySelectorAll(".flow-edge")];
  const dagNodes = [...document.querySelectorAll(".dag-node")];
  const dagEdges = [...document.querySelectorAll(".dag-edge")];

  const defaultDagReadout =
    (readoutBox && readoutBox.getAttribute("data-dag-readout")) ||
    (readoutEl ? readoutEl.textContent || "" : "") ||
    `${lightClaims.length} claims linked by ${dagEdges.length} directed dependency edges. Hover or focus any claim to trace; click to inspect.`;
  const defaultFlowReadout =
    (readoutBox && readoutBox.getAttribute("data-flow-readout")) ||
    `${(DATA.siphon_sources || []).length} indexed repos linked across ${lightClaims.length} claims. Hover or focus any node to trace; click to inspect.`;

  const claimFilterBtns = [...document.querySelectorAll("[data-claim-filter]")];
  const claimRows = [...document.querySelectorAll(".claims-table tbody tr[data-status]")];
  const extTrackBtns = [...document.querySelectorAll("[data-ext-track-filter]")];
  const extClaimBtns = [...document.querySelectorAll("[data-ext-claim-filter]")];
  const extRows = [...document.querySelectorAll(".index-row[data-ext-track]")];
  const extFilterStatus = document.getElementById("ext-filter-status");
  const extEmpty = document.getElementById("ext-empty");

  const taskFilterBtns = [...document.querySelectorAll("[data-task-filter]")];
  const taskSelCampaign = document.getElementById("filter-task-campaign");
  const taskSelHorizon = document.getElementById("filter-task-horizon");
  const taskSelContract = document.getElementById("filter-task-contract");
  const taskSelStatus = document.getElementById("filter-task-status");
  const tasksFilterStatus = document.getElementById("tasks-filter-status");
  const tasksResetBtn = document.getElementById("tasks-reset-filters");
  const taskCards = [...document.querySelectorAll("[data-task-kind]")];
  const tasksEmpty = document.getElementById("tasks-empty");
  const reducedMotionMq = window.matchMedia("(prefers-reduced-motion: reduce)");

  const initialView =
    (obsShell && obsShell.getAttribute("data-active-view")) ||
    (flowNodes.length && !dagNodes.length ? "flow" : "dag");

  const uiState = {
    obsView: initialView,
    flowHover: null,
    flowFocus: null,
    flowSource: null,
    dagHover: null,
    dagFocus: null,
    dagSource: null,
    claimFilter: "all",
    extTrack: "all",
    extClaim: "all",
    taskKind: "all",
    taskCampaign: "all",
    taskHorizon: "all",
    taskContract: "all",
    taskStatus: "all",
    dialogRequestSeq: 0,
  };

  // Support optional ?campaign=<code> pre-filter on /tasks/ when multi-campaign selector exists
  if (taskSelCampaign && window.location.search) {
    try {
      const qCamp = new URLSearchParams(window.location.search).get("campaign");
      if (qCamp && [...taskSelCampaign.options].some((o) => o.value === qCamp)) {
        uiState.taskCampaign = qCamp;
      }
    } catch (_) {}
  }

  const plural = (n, one, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;

  const formatTaskBreakdown = (taskIdSet) => {
    const ids = [...taskIdSet].sort();
    if (!ids.length) return "";
    let nOpen = 0;
    let nPartial = 0;
    for (const tid of ids) {
      const st = tasksById.get(tid)?.status;
      if (st === "open") nOpen += 1;
      else if (st === "partial_evidence_merged") nPartial += 1;
    }
    const parts = [];
    if (nOpen) parts.push(`${nOpen} open`);
    if (nPartial) parts.push(`${nPartial} partial`);
    const other = ids.length - nOpen - nPartial;
    if (other > 0) parts.push(`${other} active`);
    const detail = parts.length ? ` (${parts.join(", ")})` : "";
    return `${plural(ids.length, "active task")}${detail} [${ids.join(", ")}]`;
  };

  const computeFlowHighlight = (target) => {
    if (!target) return null;
    const activeSiphons = new Set();
    const activeClaims = new Set();
    const activeTasks = new Set();
    const activeGraves = new Set();
    let summary = defaultFlowReadout;

    if (target.kind === "siphon") {
      const s = siphonsById.get(target.id);
      if (!s) return null;
      activeSiphons.add(s.id);
      for (const cid of s.claims_touched || []) {
        activeClaims.add(cid);
        for (const tid of tasksByClaim.get(cid) || []) activeTasks.add(tid);
        for (const gid of gravesByClaim.get(cid) || []) activeGraves.add(gid);
      }
      const clickHint = s.is_self
        ? `Click to open ${CAMPAIGN_LABEL} Claim Ledger.`
        : "Click to jump to its External Research Index record below.";
      summary =
        `${s.id} (${s.name}) → links ${plural(activeClaims.size, "claim")} [${[...activeClaims].join(", ")}]` +
        (activeTasks.size ? `, touching ${formatTaskBreakdown(activeTasks)}` : "") +
        `. ${clickHint}`;
    } else if (target.kind === "claim") {
      const c = dagClaimsById.get(target.id);
      if (!c) return null;
      activeClaims.add(c.id);
      for (const sid of c.siphon_refs || []) activeSiphons.add(sid);
      for (const tid of tasksByClaim.get(c.id) || []) activeTasks.add(tid);
      for (const gid of gravesByClaim.get(c.id) || []) activeGraves.add(gid);
      summary =
        `${c.id} (${formatStatusLabel(c.status)}): ${plural(activeSiphons.size, "source")} feeding in` +
        (activeTasks.size ? ` · ${formatTaskBreakdown(activeTasks)}` : "") +
        (activeGraves.size ? ` · ${plural(activeGraves.size, "record")}: ${[...activeGraves].sort().join(", ")}` : "") +
        ". Click to open Claim Inspector.";
    } else if (target.kind === "task") {
      const t = tasksById.get(target.id);
      if (!t) return null;
      activeTasks.add(t.id);
      activeClaims.add(t.claim_id);
      const c = dagClaimsById.get(t.claim_id);
      if (c) {
        for (const sid of c.siphon_refs || []) activeSiphons.add(sid);
        for (const gid of gravesByClaim.get(c.id) || []) activeGraves.add(gid);
      }
      const kindLabel = TASK_KIND_LABELS.get(t.kind) || String(t.kind || "").replaceAll("_", " ");
      const stLabel = TASK_STATUS_LABELS.get(t.status) || String(t.status || "").replaceAll("_", " ");
      summary = `${t.id} (${kindLabel} · ${stLabel} · targets ${t.claim_id}): ${t.title}. Click to open on the Task Desk.`;
    } else if (target.kind === "grave") {
      const g = gravesById.get(target.id);
      if (!g) return null;
      activeGraves.add(g.id);
      activeClaims.add(g.claim_id);
      const c = dagClaimsById.get(g.claim_id);
      if (c) {
        for (const sid of c.siphon_refs || []) activeSiphons.add(sid);
        for (const tid of tasksByClaim.get(c.id) || []) activeTasks.add(tid);
      }
      const kindDesc = g.category === "scope_clarification" ? "scope clarification" : "obstruction";
      summary = `${g.id} (${kindDesc} on ${g.claim_id}): ${g.title}. Click to view on ${CAMPAIGN_LABEL} Obstructions.`;
    }

    return { target, activeSiphons, activeClaims, activeTasks, activeGraves, summary };
  };

  const computeDagSummary = (cid) => {
    if (!cid) return defaultDagReadout;
    const c = dagClaimsById.get(cid);
    if (!c) return defaultDagReadout;
    const ancestors = walk(cid, parentsMap);
    const descendants = walk(cid, childrenMap);
    return `${c.id} (${formatStatusLabel(c.status)}): ${plural(ancestors.size, "upstream dependency", "upstream dependencies")}, ${plural(descendants.size, "downstream dependent")}. Click to inspect.`;
  };

  const renderState = () => {
    // Flow SVG highlight derived cleanly from state (/external/)
    let flowHi = null;
    if (flowNodes.length) {
      const activeFlowTarget =
        uiState.flowSource === "focus"
          ? uiState.flowFocus || uiState.flowHover
          : uiState.flowHover || uiState.flowFocus;
      flowHi = computeFlowHighlight(activeFlowTarget);
      flowNodes.forEach((node) => {
        const kind = node.getAttribute("data-flow-kind");
        const id = node.getAttribute("data-flow-id");
        if (!flowHi) {
          node.classList.remove("is-dim", "is-active", "is-primary");
          return;
        }
        const isPrimary = flowHi.target.kind === kind && flowHi.target.id === id;
        const isActive =
          (kind === "siphon" && flowHi.activeSiphons.has(id)) ||
          (kind === "claim" && flowHi.activeClaims.has(id)) ||
          (kind === "task" && flowHi.activeTasks.has(id)) ||
          (kind === "grave" && flowHi.activeGraves.has(id));
        node.classList.toggle("is-primary", isPrimary);
        node.classList.toggle("is-active", isActive);
        node.classList.toggle("is-dim", !isActive);
      });

      flowEdges.forEach((el) => {
        if (!flowHi) {
          el.classList.remove("is-active", "is-dim");
          return;
        }
        const ek = el.getAttribute("data-edge-kind");
        let active = false;
        if (ek === "sc") {
          active =
            flowHi.activeSiphons.has(el.getAttribute("data-siphon")) &&
            flowHi.activeClaims.has(el.getAttribute("data-claim"));
        } else if (ek === "ct") {
          active =
            flowHi.activeClaims.has(el.getAttribute("data-claim")) &&
            flowHi.activeTasks.has(el.getAttribute("data-task"));
        } else if (ek === "cg") {
          active =
            flowHi.activeClaims.has(el.getAttribute("data-claim")) &&
            flowHi.activeGraves.has(el.getAttribute("data-grave"));
        }
        el.classList.toggle("is-active", active);
        el.classList.toggle("is-dim", !active);
      });
    }

    // DAG SVG highlight derived cleanly from state (/campaigns/<code>/)
    let dagSummary = defaultDagReadout;
    if (dagNodes.length) {
      const activeDagCid =
        uiState.dagSource === "focus"
          ? uiState.dagFocus || uiState.dagHover
          : uiState.dagHover || uiState.dagFocus;
      if (!activeDagCid) {
        dagNodes.forEach((n) => n.classList.remove("is-primary", "is-active", "is-dim"));
        dagEdges.forEach((e) => {
          e.classList.remove("is-dim", "is-upstream", "is-downstream");
          e.setAttribute("marker-end", "url(#arrow)");
        });
      } else {
        const ancestors = walk(activeDagCid, parentsMap);
        const descendants = walk(activeDagCid, childrenMap);
        dagSummary = computeDagSummary(activeDagCid);
        dagNodes.forEach((n) => {
          const nid = n.getAttribute("data-claim-id");
          const isPrimary = nid === activeDagCid;
          const active = isPrimary || ancestors.has(nid) || descendants.has(nid);
          n.classList.toggle("is-primary", isPrimary);
          n.classList.toggle("is-active", active);
          n.classList.toggle("is-dim", !active);
        });
        dagEdges.forEach((e) => {
          const from = e.getAttribute("data-from");
          const to = e.getAttribute("data-to");
          const isUp = (to === activeDagCid || ancestors.has(to)) && ancestors.has(from);
          const isDown = (from === activeDagCid || descendants.has(from)) && descendants.has(to);
          e.classList.toggle("is-upstream", isUp);
          e.classList.toggle("is-downstream", isDown);
          e.classList.toggle("is-dim", !isUp && !isDown);
          e.setAttribute(
            "marker-end",
            isUp ? "url(#arrow-up)" : isDown ? "url(#arrow-down)" : "url(#arrow)"
          );
        });
      }
    }

    if (readoutBox || readoutEl || focusDescEl) {
      const keyboardFocusOwnsReadout =
        (uiState.obsView === "flow" && uiState.flowSource === "focus" && Boolean(uiState.flowFocus)) ||
        (uiState.obsView === "dag" && uiState.dagSource === "focus" && Boolean(uiState.dagFocus));
      if (readoutBox) {
        readoutBox.setAttribute("aria-live", keyboardFocusOwnsReadout ? "off" : "polite");
      }
      if (readoutEl) {
        readoutEl.textContent =
          uiState.obsView === "flow" ? (flowHi ? flowHi.summary : defaultFlowReadout) : dagSummary;
      }

      let focusDescText = "";
      if (uiState.obsView === "flow" && uiState.flowFocus) {
        focusDescText = computeFlowHighlight(uiState.flowFocus)?.summary || "";
      } else if (uiState.obsView === "dag" && uiState.dagFocus) {
        focusDescText = computeDagSummary(uiState.dagFocus);
      }
      if (focusDescEl) {
        focusDescEl.textContent = focusDescText;
      }

      flowNodes.forEach((node) => {
        const isFocusedFlow =
          uiState.obsView === "flow" &&
          Boolean(uiState.flowFocus) &&
          Boolean(focusDescText) &&
          node.getAttribute("data-flow-kind") === uiState.flowFocus.kind &&
          node.getAttribute("data-flow-id") === uiState.flowFocus.id;
        if (isFocusedFlow) node.setAttribute("aria-describedby", "obs-focus-desc");
        else node.removeAttribute("aria-describedby");
      });

      dagNodes.forEach((node) => {
        const isFocusedDag =
          uiState.obsView === "dag" &&
          Boolean(uiState.dagFocus) &&
          Boolean(focusDescText) &&
          node.getAttribute("data-claim-id") === uiState.dagFocus;
        if (isFocusedDag) node.setAttribute("aria-describedby", "obs-focus-desc");
        else node.removeAttribute("aria-describedby");
      });
    }

    // Claim Ledger status filters (/campaigns/<code>/)
    if (claimFilterBtns.length || claimRows.length) {
      claimFilterBtns.forEach((b) =>
        b.setAttribute("aria-pressed", String(b.getAttribute("data-claim-filter") === uiState.claimFilter))
      );
      claimRows.forEach((row) => {
        const st = row.getAttribute("data-status");
        const show = uiState.claimFilter === "all" || st === uiState.claimFilter;
        row.hidden = !show;
      });
    }

    // External Research Index track + claim filters (/external/)
    if (extRows.length || extTrackBtns.length || extClaimBtns.length) {
      extTrackBtns.forEach((b) =>
        b.setAttribute("aria-pressed", String(b.getAttribute("data-ext-track-filter") === uiState.extTrack))
      );
      extClaimBtns.forEach((b) =>
        b.setAttribute("aria-pressed", String(b.getAttribute("data-ext-claim-filter") === uiState.extClaim))
      );
      let shownExt = 0;
      extRows.forEach((row) => {
        const trackMatch = uiState.extTrack === "all" || row.getAttribute("data-ext-track") === uiState.extTrack;
        const claimsAttr = (row.getAttribute("data-ext-claims") || "").split(",").filter(Boolean);
        const claimMatch = uiState.extClaim === "all" || claimsAttr.includes(uiState.extClaim);
        const visible = trackMatch && claimMatch;
        row.hidden = !visible;
        if (visible) shownExt += 1;
      });
      if (extFilterStatus) {
        const totalExt = Number(extFilterStatus.getAttribute("data-total") || extRows.length);
        extFilterStatus.textContent = `Showing ${shownExt} of ${totalExt} external archives`;
      }
      if (extEmpty) extEmpty.hidden = shownExt > 0;
    }

    // 5-Axis Task Desk filter reducer (/tasks/)
    if (taskCards.length || taskFilterBtns.length || taskSelHorizon || taskSelContract || taskSelStatus || taskSelCampaign) {
      taskFilterBtns.forEach((b) =>
        b.setAttribute("aria-pressed", String(b.getAttribute("data-task-filter") === uiState.taskKind))
      );
      if (taskSelCampaign && taskSelCampaign.value !== uiState.taskCampaign) {
        taskSelCampaign.value = uiState.taskCampaign;
      }
      if (taskSelHorizon && taskSelHorizon.value !== uiState.taskHorizon) {
        taskSelHorizon.value = uiState.taskHorizon;
      }
      if (taskSelContract && taskSelContract.value !== uiState.taskContract) {
        taskSelContract.value = uiState.taskContract;
      }
      if (taskSelStatus && taskSelStatus.value !== uiState.taskStatus) {
        taskSelStatus.value = uiState.taskStatus;
      }

      let shownTasks = 0;
      taskCards.forEach((card) => {
        const visible =
          (uiState.taskKind === "all" || card.getAttribute("data-task-kind") === uiState.taskKind) &&
          (uiState.taskCampaign === "all" || card.getAttribute("data-task-campaign") === uiState.taskCampaign) &&
          (uiState.taskHorizon === "all" || card.getAttribute("data-task-horizon") === uiState.taskHorizon) &&
          (uiState.taskContract === "all" || card.getAttribute("data-task-contract") === uiState.taskContract) &&
          (uiState.taskStatus === "all" || card.getAttribute("data-task-status") === uiState.taskStatus);
        card.hidden = !visible;
        if (visible) shownTasks += 1;
      });

      const hasActiveTaskFilter =
        uiState.taskKind !== "all" ||
        uiState.taskCampaign !== "all" ||
        uiState.taskHorizon !== "all" ||
        uiState.taskContract !== "all" ||
        uiState.taskStatus !== "all";

      if (tasksFilterStatus) {
        const totalTasks = Number(tasksFilterStatus.getAttribute("data-total") || taskCards.length);
        tasksFilterStatus.textContent = `Showing ${shownTasks} of ${totalTasks} active tasks`;
      }
      if (tasksResetBtn) {
        if (hasActiveTaskFilter) tasksResetBtn.setAttribute("data-active", "true");
        else tasksResetBtn.removeAttribute("data-active");
      }
      if (tasksEmpty) tasksEmpty.hidden = shownTasks > 0;
    }
  };

  const setState = (patch) => {
    Object.assign(uiState, patch);
    renderState();
  };

  const flashElement = (el, focusTarget = el) => {
    if (!el) return;
    const target = focusTarget || el;
    if (target.tagName !== "DETAILS" && !target.hasAttribute("tabindex") && target.tabIndex < 0) {
      target.setAttribute("tabindex", "-1");
    }
    const scrollTarget = target.tagName === "DETAILS" ? el : target;
    scrollTarget.scrollIntoView({
      behavior: reducedMotionMq.matches ? "auto" : "smooth",
      block: "start",
      inline: "nearest",
    });
    if (target.tagName !== "DETAILS") target.focus({ preventScroll: true });
    el.classList.remove("is-target-flash");
    void el.offsetWidth;
    el.classList.add("is-target-flash");
  };

  const ensureSvgNodeVisible = (node) => {
    const scroller = node.closest(".map-scroll");
    if (!scroller || scroller.scrollWidth <= scroller.clientWidth + 1) return;
    const sRect = scroller.getBoundingClientRect();
    const nRect = node.getBoundingClientRect();
    if (!nRect.width) return;
    const pad = Math.min(24, Math.floor(sRect.width * 0.08));
    const visLeft = sRect.left + pad;
    const visRight = sRect.right - pad;
    let targetLeft = scroller.scrollLeft;
    if (nRect.width >= sRect.width - 2 * pad) {
      targetLeft = scroller.scrollLeft + (nRect.left - visLeft);
    } else if (nRect.left < visLeft || nRect.right > visRight) {
      const nodeCenter = nRect.left + nRect.width / 2;
      const scrollerCenter = sRect.left + sRect.width / 2;
      targetLeft = scroller.scrollLeft + (nodeCenter - scrollerCenter);
    } else {
      return;
    }
    const maxScroll = Math.max(0, scroller.scrollWidth - scroller.clientWidth);
    const clamped = Math.max(0, Math.min(maxScroll, Math.round(targetLeft)));
    if (Math.abs(clamped - scroller.scrollLeft) > 1) {
      scroller.scrollLeft = clamped;
    }
  };

  const resetTaskFilters = () => {
    setState({
      taskKind: "all",
      taskCampaign: "all",
      taskHorizon: "all",
      taskContract: "all",
      taskStatus: "all",
    });
  };

  const focusTaskCard = (taskId) => {
    const el = document.getElementById(`task-${taskId}`);
    if (!el) return;
    if (el.hasAttribute("data-task-kind")) {
      resetTaskFilters();
    } else {
      const drawer = el.closest("details");
      if (drawer) drawer.open = true;
    }
    flashElement(el);
  };

  const focusSiphonCard = (sid) => {
    const el = document.getElementById(`siphon-${sid}`);
    if (el) {
      if (el.hidden) {
        setState({ extTrack: "all", extClaim: "all" });
      }
      flashElement(el);
      return;
    }
    if (sid === "S01") {
      window.location.assign(`/campaigns/${SHORT_CODE}/#ledger`);
    }
  };

  const focusGraveItem = (gid) => {
    const el = document.getElementById(`grave-${gid}`);
    if (!el) return;
    if (el.tagName === "DETAILS") el.open = true;
    const summary = el.querySelector(":scope > summary");
    flashElement(el, summary || el);
  };

  const activateFlowNode = (kind, id) => {
    if (kind === "claim") {
      openClaimDialog(id);
    } else if (kind === "siphon") {
      if (id === "S01") {
        window.location.assign(`/campaigns/${SHORT_CODE}/#ledger`);
      } else {
        history.replaceState(null, "", `#siphon-${id}`);
        focusSiphonCard(id);
      }
    } else if (kind === "task") {
      window.location.assign(`/tasks/#task-${id}`);
    } else if (kind === "grave") {
      window.location.assign(`/campaigns/${SHORT_CODE}/#grave-${id}`);
    }
  };

  let spaceKeyOwner = null;
  let pointerPressed = false;
  let pointerClearTimer = null;

  if (flowNodes.length || dagNodes.length) {
    const markPointerDown = () => {
      if (pointerClearTimer) {
        clearTimeout(pointerClearTimer);
        pointerClearTimer = null;
      }
      pointerPressed = true;
    };
    const schedulePointerClear = () => {
      if (pointerClearTimer) clearTimeout(pointerClearTimer);
      pointerClearTimer = setTimeout(() => {
        pointerPressed = false;
        pointerClearTimer = null;
      }, 50);
    };
    document.addEventListener("pointerdown", markPointerDown, true);
    document.addEventListener("mousedown", markPointerDown, true);
    document.addEventListener("touchstart", markPointerDown, { capture: true, passive: true });
    document.addEventListener("pointerup", schedulePointerClear, true);
    document.addEventListener("pointercancel", schedulePointerClear, true);
    document.addEventListener("mouseup", schedulePointerClear, true);
    document.addEventListener("touchend", schedulePointerClear, { capture: true, passive: true });
    document.addEventListener("touchcancel", schedulePointerClear, { capture: true, passive: true });
    document.addEventListener(
      "keydown",
      () => {
        if (pointerClearTimer) {
          clearTimeout(pointerClearTimer);
          pointerClearTimer = null;
        }
        pointerPressed = false;
      },
      true
    );
  }

  flowNodes.forEach((node) => {
    const kind = node.getAttribute("data-flow-kind");
    const id = node.getAttribute("data-flow-id");
    node.addEventListener("pointerenter", () => setState({ flowHover: { kind, id }, flowSource: "hover" }));
    node.addEventListener("pointerleave", () =>
      setState({ flowHover: null, flowSource: uiState.flowFocus ? "focus" : null })
    );
    node.addEventListener("focus", () => {
      if (!pointerPressed) ensureSvgNodeVisible(node);
      setState({ flowFocus: { kind, id }, flowSource: "focus" });
    });
    node.addEventListener("blur", () => {
      if (spaceKeyOwner === node) spaceKeyOwner = null;
      setState({ flowFocus: null, flowSource: uiState.flowHover ? "hover" : null });
    });
    node.addEventListener("click", () => activateFlowNode(kind, id));
    node.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") {
        ev.preventDefault();
        activateFlowNode(kind, id);
      } else if (ev.key === " ") {
        ev.preventDefault();
        spaceKeyOwner = node;
      }
    });
    node.addEventListener("keyup", (ev) => {
      if (ev.key === " " && spaceKeyOwner === node) {
        ev.preventDefault();
        spaceKeyOwner = null;
        activateFlowNode(kind, id);
      }
    });
  });

  dagNodes.forEach((node) => {
    const cid = node.getAttribute("data-claim-id");
    node.addEventListener("pointerenter", () => setState({ dagHover: cid, dagSource: "hover" }));
    node.addEventListener("pointerleave", () =>
      setState({ dagHover: null, dagSource: uiState.dagFocus ? "focus" : null })
    );
    node.addEventListener("focus", () => {
      if (!pointerPressed) ensureSvgNodeVisible(node);
      setState({ dagFocus: cid, dagSource: "focus" });
    });
    node.addEventListener("blur", () => {
      if (spaceKeyOwner === node) spaceKeyOwner = null;
      setState({ dagFocus: null, dagSource: uiState.dagHover ? "hover" : null });
    });
    node.addEventListener("click", () => openClaimDialog(cid));
    node.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") {
        ev.preventDefault();
        openClaimDialog(cid);
      } else if (ev.key === " ") {
        ev.preventDefault();
        spaceKeyOwner = node;
      }
    });
    node.addEventListener("keyup", (ev) => {
      if (ev.key === " " && spaceKeyOwner === node) {
        ev.preventDefault();
        spaceKeyOwner = null;
        openClaimDialog(cid);
      }
    });
  });

  // 5. Lazy-Fetched, Cached, Race-Safe Native Modal Claim Inspector (<dialog closedby="any"> + Safari fallback)
  const dialog = document.getElementById("claim-dialog");
  const dialogIdBadge = document.getElementById("dialog-claim-id");
  const dialogStatusBadge = document.getElementById("dialog-claim-status");
  const dialogSubstatusBadge = document.getElementById("dialog-claim-substatus");
  const dialogHorizonBadge = document.getElementById("dialog-claim-horizon");
  const dialogTitle = document.getElementById("claim-dialog-title");
  const dialogBody = document.getElementById("dialog-claim-body");

  if (dialog) {
    dialog.addEventListener("close", () => {
      dialog.returnValue = "";
      uiState.dialogRequestSeq += 1;
    });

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

  const claimsCache = new Map();

  const isSafeApiPath = (apiUrl) =>
    typeof apiUrl === "string" &&
    /^\/api\/[A-Za-z0-9._/-]+\.json$/.test(apiUrl) &&
    !apiUrl.includes("..") &&
    !apiUrl.includes("//");

  const loadFullCampaignData = (apiUrl) => {
    if (!isSafeApiPath(apiUrl)) {
      return Promise.reject(new Error("Missing or invalid claims API path."));
    }
    if (!claimsCache.has(apiUrl)) {
      const p = fetch(apiUrl, { headers: { Accept: "application/json" } })
        .then((resp) => {
          if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
          return resp.json();
        })
        .then((json) => {
          if (!json || !Array.isArray(json.claims)) {
            throw new Error("Malformed claims payload");
          }
          return json;
        })
        .catch((err) => {
          claimsCache.delete(apiUrl);
          throw err;
        });
      claimsCache.set(apiUrl, p);
    }
    return claimsCache.get(apiUrl);
  };

  const escapeHtml = (s) =>
    String(s)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");

  const formatInlineMath = (raw) => {
    const parts = String(raw || "").split(/(`[^`]+`)/g);
    return parts
      .map((part) => {
        if (part.startsWith("`") && part.endsWith("`")) {
          return `<code>${escapeHtml(part.slice(1, -1))}</code>`;
        }
        let s = escapeHtml(part);
        s = s.replace(/\^\{([^{}]+)\}/g, "<sup>$1</sup>");
        s = s.replace(/_\{([^{}]+)\}/g, "<sub>$1</sub>");
        s = s.replace(/(?<![A-Za-z0-9_])([A-Za-zΩωΨψΦφσρλθΞ])_([A-Za-z0-9ωβDVA012]{1,4})\b/g, "$1<sub>$2</sub>");
        s = s.replace(/(?<![A-Za-z0-9])([A-Za-z0-9)‖])\^([0-9n*†]+)\b/g, "$1<sup>$2</sup>");
        return s;
      })
      .join("");
  };

  const formatReplayStatus = (val) => {
    const s = String(val || "indexed").trim();
    if (s === "sandbox_replayed") return "Operator-directed sandbox replay (Lean/prover + tests, Team Grok Route C)";
    if (s === "numerics_replayed") return "Operator-directed sandbox run (scripts/numerics, Team Grok Route C; see full scope for per-script outcomes)";
    if (s === "in_repo_ci_verified") return "In-repo CI verified";
    let formatted = s.replace(/^[A-Za-z0-9_]+/, (m) => m.replaceAll("_", " "));
    if (formatted.startsWith("in repo ci ")) {
      formatted = `in-repo CI ${formatted.slice("in repo ci ".length)}`;
    }
    return formatted;
  };

  const safeHttpsUrl = (url) => {
    const s = String(url || "");
    if (!s || !s.startsWith("https://") || /[\s\x00-\x1f\x7f-\x9f\\<>"']/.test(s)) return "#";
    const authority = s.slice(8).split(/[/?#]/, 1)[0];
    if (!authority || authority.includes("@") || authority.endsWith(":")) return "#";
    try {
      const parsed = new URL(s);
      if (parsed.protocol !== "https:" || !parsed.hostname || parsed.username || parsed.password || parsed.port === "0") {
        return "#";
      }
      return parsed.href;
    } catch (_) {
      return "#";
    }
  };

  const safeAuditRef = (ref) => {
    const s = String(ref || "");
    if (!/^audits\/[A-Za-z0-9._/-]+$/.test(s)) return null;
    const parts = s.split("/");
    if (parts.length < 3 || parts.some((p) => !p || p.startsWith("."))) return null;
    if (!/\.(lean|py|md|txt|toml|json|csv)$/i.test(s)) return null;
    return s;
  };

  const renderClaimJumpChips = (ids, emptyText) => {
    if (!ids.length) return `<span>${escapeHtml(emptyText)}</span>`;
    return `<span class="dep-chips">${ids
      .map(
        (id) =>
          `<button type="button" class="btn btn-chip" data-jump-claim="${escapeHtml(id)}">${escapeHtml(id)}</button>`
      )
      .join("")}</span>`;
  };

  const renderWitnessItem = (w) => {
    const validRel = safeAuditRef(w.file);
    const fileHtml = validRel
      ? `<a href="/${escapeHtml(validRel)}" target="_blank" rel="noopener noreferrer"><code>${escapeHtml(validRel)}</code></a>`
      : `<code>${escapeHtml(w.file || "")}</code>`;
    return `<li><span class="badge badge-neutral">${escapeHtml(w.kind || "")}</span> <code>${escapeHtml(
      w.symbol || ""
    )}</code> in ${fileHtml} &mdash; ${formatInlineMath(w.scope || "")}</li>`;
  };

  const renderClaimModalBody = (c, fullData) => {
    const fullClaims = fullData.claims || [];
    const fullClaimsById = new Map(fullClaims.map((item) => [item.id, item]));
    const fullSiphonsById = new Map((fullData.siphon_sources || []).map((s) => [s.id, s]));
    const { parents: fullParents, children: fullChildren } = buildAdjMaps(fullClaims);
    const repoBase = String(fullData.repo_url || REPO_URL || "").replace(/\/+$/, "");
    const relTag = `v${String(fullData.version || DATA.version || "0.8.0")}`;
    const revIssueBase = repoBase
      ? `${repoBase}/issues/new?template=03-correction-or-scope-review.yml`
      : REVIEW_ISSUE_URL;

    dialogIdBadge.textContent = c.id;
    dialogStatusBadge.className = `badge badge-${c.status}`;
    dialogStatusBadge.textContent = formatStatusLabel(c.status);
    if (dialogSubstatusBadge) {
      const redundantSub =
        (c.status === "checked_narrow_algebra" && c.substatus === "narrow_algebra_only") ||
        (c.status === "acknowledged_obligation" && c.substatus === "open_obligation");
      const subText = redundantSub ? "" : formatSubstatusLabel(c.substatus);
      dialogSubstatusBadge.textContent = subText;
      dialogSubstatusBadge.hidden = !subText;
    }
    if (dialogHorizonBadge) {
      const hLabel = formatHorizonLabel(c.horizon);
      dialogHorizonBadge.textContent = hLabel ? `Horizon: ${hLabel}` : "";
      dialogHorizonBadge.hidden = !hLabel;
    }
    dialogTitle.innerHTML = formatInlineMath(c.title);

    const ev = c.evidence || {};
    const l2 = c.layer2_review || {};
    const specReviews = [...(c.specialist_reviews || [])].sort(
      (a, b) =>
        String(b.date || "").localeCompare(String(a.date || "")) ||
        String(b.id || "").localeCompare(String(a.id || ""))
    );
    const witnesses = c.layer1_witnesses || [];
    const deps = [...(c.depends_on || [])];
    const downstream = [...walk(c.id, fullChildren)].sort();
    const propagating = new Set(["acknowledged_obligation", "candidate_derivation_gap", "open_or_blocked"]);
    const upstreamFlags = [...walk(c.id, fullParents)]
      .filter((aid) => propagating.has(fullClaimsById.get(aid)?.status))
      .sort();

    let witnessesHtml = `<p class="dialog-muted">No Layer 1 automated witness symbols recorded yet.</p>`;
    if (witnesses.length > 0 && witnesses.length <= 4) {
      witnessesHtml = `<ul class="dialog-list">${witnesses.map(renderWitnessItem).join("")}</ul>`;
    } else if (witnesses.length > 4) {
      const preview = witnesses.slice(0, 3).map(renderWitnessItem).join("");
      const rest = witnesses.slice(3).map(renderWitnessItem).join("");
      witnessesHtml =
        `<ul class="dialog-list">${preview}</ul>` +
        `<details class="witness-drawer"><summary>Show all ${witnesses.length} Layer 1 witnesses (+${
          witnesses.length - 3
        } more)</summary><ul class="dialog-list">${rest}</ul></details>`;
    }

    const l2StatusLabel =
      l2.status === "maintainer_reviewed"
        ? `Operator / AI triage log (${escapeHtml(l2.date || "")} — non-physicist coordination note, not specialist peer review)`
        : "Pending operator / AI triage";

    const arxivId = fullData.source?.arxiv_id || DATA.source?.arxiv_id || "2611.34924v1";
    const targetReviewUrl = safeHttpsUrl(`${revIssueBase}&target=${encodeURIComponent(c.id)}`);
    const targetMailto = `mailto:${REVIEW_EMAIL}?subject=${encodeURIComponent(
      `${CAMPAIGN_LABEL} Review — ${c.id} (arXiv:${arxivId})`
    )}`;

    const specReviewsHtml = specReviews.length
      ? `<ul class="dialog-list">${specReviews
          .map(
            (r) =>
              `<li><span class="badge badge-neutral">${escapeHtml(String(r.verdict || "").replaceAll("_", " "))}</span> <strong>${escapeHtml(
                r.reviewer || ""
              )}</strong> (${escapeHtml(r.affiliation || "")}, ${escapeHtml(r.date || "")}) &mdash; ${formatInlineMath(
                r.scope || ""
              )} (<a href="${escapeHtml(safeHttpsUrl(r.url))}" target="_blank" rel="noopener noreferrer">review record</a>): ${formatInlineMath(
                r.rationale || ""
              )}</li>`
          )
          .join("")}</ul>`
      : `<p class="dialog-p"><strong>Independent specialist physics review:</strong> None yet.</p>`;

    const reviewCtasHtml = `
      <div class="dialog-review-ctas">
        <a class="btn btn-primary" href="${escapeHtml(targetMailto)}">Email Critique (${escapeHtml(REVIEW_EMAIL)})</a>
        <a class="btn" href="${escapeHtml(targetReviewUrl)}" target="_blank" rel="noopener noreferrer">Submit GitHub Specialist Review &nearr;</a>
      </div>`;

    const epistemicHtml = c.epistemic_note
      ? `<div><p class="dialog-section-label">Epistemic Scope Boundary</p><p class="dialog-p">${formatInlineMath(
          c.epistemic_note
        )}</p></div>`
      : "";

    const condAssumptions = c.conditional_assumptions || [];
    const condHtml = condAssumptions.length
      ? `<div><p class="dialog-section-label">Conditional Assumptions &amp; Caveats</p><ul class="dialog-list">${condAssumptions
          .map((item) => `<li>${formatInlineMath(item)}</li>`)
          .join("")}</ul></div>`
      : "";

    const obligations = c.open_obligations || [];
    const obligationsHtml = obligations.length
      ? `<ul class="dialog-list">${obligations.map((item) => `<li>${formatInlineMath(item)}</li>`).join("")}</ul>`
      : `<p class="dialog-muted">No open obligations recorded.</p>`;

    const auditsHtml = (c.audit_refs || []).length
      ? `<ul class="dialog-list">${c.audit_refs
          .map((r) => {
            const validRel = safeAuditRef(r);
            if (!validRel) return "";
            const safeRel = escapeHtml(validRel);
            const ghLink = repoBase
              ? ` &middot; <a href="${escapeHtml(
                  safeHttpsUrl(`${repoBase}/blob/main/${validRel}`)
                )}" target="_blank" rel="noopener noreferrer">GitHub (main)</a>`
              : "";
            return `<li><a href="/${safeRel}" target="_blank" rel="noopener noreferrer"><code>${safeRel}</code></a>${ghLink}</li>`;
          })
          .join("")}</ul>`
      : `<p class="dialog-muted">No in-repo machine check yet. See <a href="/tasks/">Open Task Desk</a>.</p>`;

    const siphonHtml = (c.siphon_refs || []).length
      ? `<ul class="dialog-list">${c.siphon_refs
          .map((sid) => {
            const s = fullSiphonsById.get(sid);
            if (!s) return "";
            const rawUrl = safeHttpsUrl(s.repo_url);
            const url =
              s.resolved_commit && rawUrl.includes("/releases/tag/")
                ? safeHttpsUrl(`${rawUrl.split("/releases/tag/")[0]}/commit/${s.resolved_commit}`)
                : rawUrl;
            const linkLabel = s.is_self ? `repo (${relTag})` : "pinned source";
            const sourceTail = s.upstream_unavailable_utc
              ? `<span class="dialog-muted">upstream unavailable (HTTP 404 on ${escapeHtml(s.upstream_unavailable_utc)})</span>`
              : `<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(linkLabel)}</a>`;
            return `<li><strong>${escapeHtml(s.id)}: ${escapeHtml(s.name)}</strong> (${escapeHtml(
              formatReplayStatus(s.replay_status)
            )}) &mdash; ${sourceTail}</li>`;
          })
          .join("")}</ul>`
      : `<p class="dialog-muted">No ecosystem sources linked yet.</p>`;

    const arxivLabel = arxivId ? `arXiv:${arxivId}` : "Primary Source";

    dialogBody.innerHTML = `
      <div>
        <p class="dialog-section-label">Primary Source Anchor (<span class="no-upper">${escapeHtml(arxivLabel)}</span>)</p>
        <p class="dialog-mono">${escapeHtml(c.location)}</p>
      </div>
      <div>
        <p class="dialog-section-label">Claim Statement</p>
        <p class="dialog-p">${formatInlineMath(c.statement)}</p>
      </div>
      ${epistemicHtml}
      ${condHtml}
      <div>
        <p class="dialog-section-label">Layer 2 &middot; Operator / AI Triage Log &amp; Independent Specialist Review</p>
        <div class="dialog-layer2-box">
          <div class="dialog-layer2-part">
            <p class="dialog-p-gap"><strong>Operator / AI triage log (not physics review):</strong> ${l2StatusLabel}</p>
            <p class="dialog-p"><strong>Triage rationale:</strong> ${formatInlineMath(l2.rationale || "No rationale recorded.")}</p>
          </div>
          <div class="dialog-layer2-part">
            ${specReviewsHtml}
            ${reviewCtasHtml}
          </div>
        </div>
      </div>
      <div>
        <p class="dialog-section-label">Layer 1 &middot; Automated In-Repo CI Checks &amp; Verified Witnesses (${witnesses.length})</p>
        <div class="ev-dots dialog-ev-dots">
          <span class="ev-pill ${ev.lean_checked ? "on" : ""}">Lean 4: ${ev.lean_checked ? "YES" : "NO"}</span>
          <span class="ev-pill ${ev.symbolic_checked ? "on" : ""}">Symbolic: ${ev.symbolic_checked ? "YES" : "NO"}</span>
          <span class="ev-pill ${ev.numerical_tested ? "on" : ""}">Numerical: ${ev.numerical_tested ? "YES" : "NO"}</span>
        </div>
        ${witnessesHtml}
      </div>
      <div>
        <p class="dialog-section-label">Dependency Graph Position (click any ID to jump)</p>
        <p class="dialog-p-sm-gap">Depends on: ${renderClaimJumpChips(deps, "None (root)")}</p>
        <p class="dialog-p-sm-gap">Downstream dependents: ${renderClaimJumpChips(downstream, "None (leaf)")}</p>
        <p class="dialog-p-sm">Upstream unresolved flags: ${renderClaimJumpChips(upstreamFlags, "None")}</p>
      </div>
      <div>
        <p class="dialog-section-label">Open Obligations &amp; Audit Findings</p>
        ${obligationsHtml}
      </div>
      <div>
        <p class="dialog-section-label">In-Repo Machine Audits (Mirrored &amp; GitHub main)</p>
        ${auditsHtml}
      </div>
      <div>
        <p class="dialog-section-label">Linked Sources (External Research Index)</p>
        ${siphonHtml}
      </div>
    `;

    dialogBody.querySelectorAll("[data-jump-claim]").forEach((btn) => {
      btn.addEventListener("click", () => {
        openClaimDialog(btn.getAttribute("data-jump-claim"));
        dialogTitle.focus();
      });
    });
    dialogBody.scrollTop = 0;
  };

  async function openClaimDialog(cid) {
    if (!dialog || !cid) return;
    const reqSeq = uiState.dialogRequestSeq + 1;
    uiState.dialogRequestSeq = reqSeq;

    const preview = dagClaimsById.get(cid);
    dialogIdBadge.textContent = cid;
    if (preview && preview.status) {
      dialogStatusBadge.className = `badge badge-${preview.status}`;
      dialogStatusBadge.textContent = formatStatusLabel(preview.status);
    } else {
      dialogStatusBadge.className = "badge badge-neutral";
      dialogStatusBadge.textContent = "Loading";
    }
    if (dialogSubstatusBadge) {
      dialogSubstatusBadge.textContent = "";
      dialogSubstatusBadge.hidden = true;
    }
    if (dialogHorizonBadge) {
      dialogHorizonBadge.textContent = "";
      dialogHorizonBadge.hidden = true;
    }
    dialogTitle.textContent = `Loading ${cid}…`;
    dialogBody.innerHTML = `<div class="dialog-state" role="status" aria-live="polite"><p class="dialog-muted">Loading full claim record from <code>${escapeHtml(
      CLAIMS_API || "/api/claims.json"
    )}</code>…</p></div>`;
    dialogBody.scrollTop = 0;
    if (!dialog.open) dialog.showModal();

    try {
      const fullData = await loadFullCampaignData(CLAIMS_API);
      if (reqSeq !== uiState.dialogRequestSeq || !dialog.open) return;
      const fullClaim = (fullData.claims || []).find((item) => item.id === cid);
      if (!fullClaim) {
        throw new Error(`Claim ${cid} not found in ${CLAIMS_API}`);
      }
      renderClaimModalBody(fullClaim, fullData);
    } catch (err) {
      if (reqSeq !== uiState.dialogRequestSeq || !dialog.open) return;
      const errMsg = err instanceof Error ? err.message : "Network or fetch error";
      dialogTitle.textContent = `Could not load ${cid}`;
      const apiLink = isSafeApiPath(CLAIMS_API)
        ? `<a class="btn" href="${escapeHtml(CLAIMS_API)}" target="_blank" rel="noopener noreferrer">Open raw JSON &nearr;</a>`
        : "";
      dialogBody.innerHTML = `
        <div class="dialog-state dialog-state-error" role="alert">
          <p class="dialog-p-gap"><strong>Failed to fetch claim details for <code>${escapeHtml(cid)}</code>.</strong></p>
          <p class="dialog-muted">${escapeHtml(errMsg)}</p>
          <div class="dialog-review-ctas">
            <button type="button" class="btn btn-primary" data-retry-claim="${escapeHtml(cid)}">Retry loading ${escapeHtml(cid)}</button>
            ${apiLink}
          </div>
        </div>
      `;
      const retryBtn = dialogBody.querySelector("[data-retry-claim]");
      if (retryBtn) {
        retryBtn.addEventListener("click", () => openClaimDialog(cid));
      }
    }
  }

  document.querySelectorAll("[data-inspect-claim]").forEach((btn) => {
    btn.addEventListener("click", () => openClaimDialog(btn.getAttribute("data-inspect-claim")));
  });

  // 6. Wire Claim Ledger, External Index, 5-Axis Task Desk & Hash Deep-Links through pure setState
  claimFilterBtns.forEach((btn) => {
    btn.addEventListener("click", () => setState({ claimFilter: btn.getAttribute("data-claim-filter") || "all" }));
  });

  extTrackBtns.forEach((btn) => {
    btn.addEventListener("click", () => setState({ extTrack: btn.getAttribute("data-ext-track-filter") || "all" }));
  });

  extClaimBtns.forEach((btn) => {
    btn.addEventListener("click", () => setState({ extClaim: btn.getAttribute("data-ext-claim-filter") || "all" }));
  });

  taskFilterBtns.forEach((btn) => {
    btn.addEventListener("click", () => setState({ taskKind: btn.getAttribute("data-task-filter") || "all" }));
  });

  if (taskSelCampaign) {
    taskSelCampaign.addEventListener("change", () =>
      setState({ taskCampaign: taskSelCampaign.value || "all" })
    );
  }
  if (taskSelHorizon) {
    taskSelHorizon.addEventListener("change", () =>
      setState({ taskHorizon: taskSelHorizon.value || "all" })
    );
  }
  if (taskSelContract) {
    taskSelContract.addEventListener("change", () =>
      setState({ taskContract: taskSelContract.value || "all" })
    );
  }
  if (taskSelStatus) {
    taskSelStatus.addEventListener("change", () =>
      setState({ taskStatus: taskSelStatus.value || "all" })
    );
  }
  if (tasksResetBtn) {
    tasksResetBtn.addEventListener("click", resetTaskFilters);
  }

  document.querySelectorAll("[data-focus-task]").forEach((link) => {
    link.addEventListener("click", (ev) => {
      const tid = link.getAttribute("data-focus-task");
      if (tid && document.getElementById(`task-${tid}`)) {
        ev.preventDefault();
        history.replaceState(null, "", `#task-${tid}`);
        focusTaskCard(tid);
      }
    });
  });

  document.querySelectorAll("[data-focus-siphon]").forEach((link) => {
    link.addEventListener("click", (ev) => {
      const sid = link.getAttribute("data-focus-siphon");
      if (sid && document.getElementById(`siphon-${sid}`)) {
        ev.preventDefault();
        history.replaceState(null, "", `#siphon-${sid}`);
        focusSiphonCard(sid);
      }
    });
  });

  const syncHash = () => {
    const rawHash = window.location.hash;
    if (!rawHash) return;

    const mClaim = rawHash.match(/^#claim-([A-Za-z0-9_-]+)$/);
    if (mClaim) {
      const cid = mClaim[1];
      const row = document.getElementById(`claim-${cid}`);
      if (row) {
        if (row.hidden) setState({ claimFilter: "all" });
        row.scrollIntoView({ behavior: reducedMotionMq.matches ? "auto" : "smooth", block: "center" });
      }
      if (dialog && (dagClaimsById.has(cid) || CLAIMS_API)) {
        openClaimDialog(cid);
      }
      return;
    }
    const mTask = rawHash.match(/^#task-([A-Za-z0-9_-]+)$/);
    if (mTask) {
      focusTaskCard(mTask[1]);
      return;
    }
    const mSiph = rawHash.match(/^#siphon-([A-Za-z0-9_-]+)$/);
    if (mSiph) {
      focusSiphonCard(mSiph[1]);
      return;
    }
    const mGrave = rawHash.match(/^#grave-([A-Za-z0-9_-]+)$/);
    if (mGrave) {
      focusGraveItem(mGrave[1]);
    }
  };

  window.addEventListener("hashchange", syncHash);
  renderState();
  syncHash();
})();
