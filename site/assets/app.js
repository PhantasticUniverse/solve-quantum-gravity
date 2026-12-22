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

  // 0. Two-state Theme toggle synced with <meta name="color-scheme">, data-theme, localStorage, storage & pageshow (bfcache)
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
      themeBtn.removeAttribute("aria-pressed");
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

  // 1. Responsive Navbar layout sync (ResizeObserver + setAttribute/removeAttribute; server-rendered aria-current="page")
  const header = document.querySelector(".site-header");
  const inner = header?.querySelector(".header-inner");
  const menu = document.getElementById("site-menu");
  const menuBtn = header?.querySelector(".menu-button");

  if (header && inner && menu) {
    let lastHeaderWidth = 0;
    let measureRequiredWidth = 0;

    const isMenuOpen = () => {
      if (header.classList.contains("is-wide")) return false;
      if (hasNativePopover) {
        try {
          return menu.matches(":popover-open");
        } catch (_) {
          return false;
        }
      }
      return menu.classList.contains("is-open-fallback");
    };

    const setFallbackMenuOpen = (open, { restoreFocus = false } = {}) => {
      menu.classList.toggle("is-open-fallback", open);
      if (menuBtn) {
        menuBtn.setAttribute("aria-expanded", String(open));
        if (!open && restoreFocus && !header.classList.contains("is-wide")) {
          menuBtn.focus({ preventScroll: true });
        }
      }
    };

    if (menuBtn) {
      menuBtn.setAttribute("aria-expanded", "false");
    }

    if (hasNativePopover) {
      menu.addEventListener("toggle", (ev) => {
        if (menuBtn) menuBtn.setAttribute("aria-expanded", String(ev.newState === "open"));
      });
    } else if (menuBtn) {
      menuBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        if (!header.classList.contains("is-wide")) {
          setFallbackMenuOpen(!menu.classList.contains("is-open-fallback"));
        }
      });
      document.addEventListener("click", (ev) => {
        if (
          !header.classList.contains("is-wide") &&
          menu.classList.contains("is-open-fallback") &&
          ev.target instanceof Node &&
          !menu.contains(ev.target) &&
          !menuBtn.contains(ev.target)
        ) {
          setFallbackMenuOpen(false);
        }
      });
      document.addEventListener("keydown", (ev) => {
        if (ev.key === "Escape" && menu.classList.contains("is-open-fallback")) {
          const focusInside = menu.contains(document.activeElement);
          setFallbackMenuOpen(false, { restoreFocus: focusInside });
        }
      });
    }

    const syncNavbar = (source = "force") => {
      const currentWidth = header.clientWidth;
      const isCurrentlyWide = header.classList.contains("is-wide");
      const wasOpen = isMenuOpen();

      // Avoid churning an open popover while remaining narrow below the measured inline threshold
      if (source !== "force" && !isCurrentlyWide) {
        if (source === "header" && currentWidth <= lastHeaderWidth) return;
        if (wasOpen && measureRequiredWidth > 0 && currentWidth < measureRequiredWidth - 1) {
          lastHeaderWidth = currentWidth;
          return;
        }
      }
      lastHeaderWidth = currentWidth;

      const hadFocusInsideMenu = wasOpen && menu.contains(document.activeElement);

      header.classList.add("is-measuring", "is-wide");
      menu.removeAttribute("popover");
      const neededWidth = inner.scrollWidth;
      const fitsInline = neededWidth <= inner.clientWidth;
      measureRequiredWidth = neededWidth;

      if (fitsInline) {
        header.classList.add("is-wide");
        menu.removeAttribute("popover");
        menu.classList.remove("is-open-fallback");
        if (menuBtn) menuBtn.setAttribute("aria-expanded", "false");
        if (hadFocusInsideMenu) {
          const activeTarget =
            menu.querySelector('a[aria-current="page"]') || menu.querySelector("a");
          if (activeTarget instanceof HTMLElement) {
            activeTarget.focus({ preventScroll: true });
          }
        }
      } else {
        header.classList.remove("is-wide");
        menu.setAttribute("popover", "auto");
        if (wasOpen) {
          if (hasNativePopover && typeof menu.showPopover === "function") {
            try {
              menu.showPopover();
            } catch (_) {}
          } else {
            setFallbackMenuOpen(true);
          }
        } else if (menuBtn) {
          menuBtn.setAttribute("aria-expanded", "false");
        }
      }

      requestAnimationFrame(() => header.classList.remove("is-measuring"));
    };

    let navRafId = 0;
    let pendingNavSource = "header";
    const scheduleSync = (source) => {
      if (source === "force" || (source === "menu" && pendingNavSource !== "force")) {
        pendingNavSource = source;
      }
      if (navRafId) cancelAnimationFrame(navRafId);
      navRafId = requestAnimationFrame(() => {
        const src = pendingNavSource;
        navRafId = 0;
        pendingNavSource = "header";
        syncNavbar(src);
      });
    };

    const roHeader = new ResizeObserver(() => scheduleSync("header"));
    roHeader.observe(header);
    const roMenu = new ResizeObserver(() => {
      // Only re-measure on menu size changes when inline or collapsed-and-closed (never churn open popover)
      if (header.classList.contains("is-wide") || !isMenuOpen()) {
        scheduleSync("menu");
      }
    });
    roMenu.observe(menu);
    if (document.fonts && typeof document.fonts.ready?.then === "function") {
      document.fonts.ready.then(() => {
        if (!isMenuOpen()) scheduleSync("force");
      });
    }
    syncNavbar("force");

    menu.addEventListener("click", (ev) => {
      if (!header.classList.contains("is-wide") && ev.target instanceof Element && ev.target.closest("a")) {
        if (hasNativePopover && typeof menu.hidePopover === "function") {
          try {
            menu.hidePopover();
          } catch (_) {}
        } else {
          setFallbackMenuOpen(false);
        }
      }
    });
  }

  // 2. Copy-to-clipboard buttons (Invoker Commands `command="--copy"` + click fallback; race-safe per-button seq)
  const copyEntries = new WeakMap();
  let lastCopyAnnouncement = "";

  const getCopyEntry = (btn) => {
    let entry = copyEntries.get(btn);
    if (!entry) {
      entry = { timerId: 0, rafId: 0, seq: 0 };
      copyEntries.set(btn, entry);
    }
    return entry;
  };

  const cancelCopyPending = (entry) => {
    if (entry.timerId) {
      clearTimeout(entry.timerId);
      entry.timerId = 0;
    }
    if (entry.rafId) {
      cancelAnimationFrame(entry.rafId);
      entry.rafId = 0;
    }
  };

  const reportCopy = (btn, ok, reqSeq) => {
    const entry = getCopyEntry(btn);
    if (entry.seq !== reqSeq) return;
    cancelCopyPending(entry);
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
      entry.rafId = requestAnimationFrame(() => {
        entry.rafId = 0;
        if (entry.seq !== reqSeq) return;
        liveTip.textContent = msg;
      });
      entry.timerId = setTimeout(() => {
        entry.timerId = 0;
        if (entry.seq !== reqSeq) return;
        btn.removeAttribute("data-copied");
        btn.removeAttribute("data-failed");
        liveTip.textContent = "";
      }, 2000);
      return;
    }
    const original = btn.dataset.origLabel || (btn.dataset.origLabel = btn.textContent || "Copy");
    btn.setAttribute(ok ? "data-copied" : "data-failed", "");
    btn.textContent = ok ? "Copied" : "Select & copy";
    entry.timerId = setTimeout(() => {
      entry.timerId = 0;
      if (entry.seq !== reqSeq) return;
      btn.removeAttribute("data-copied");
      btn.removeAttribute("data-failed");
      btn.textContent = original;
    }, ok ? 1600 : 1800);
  };

  const performCopy = async (btn, text) => {
    const clean = String(text || "").trim();
    if (!clean) return;
    const entry = getCopyEntry(btn);
    entry.seq += 1;
    const reqSeq = entry.seq;
    cancelCopyPending(entry);
    try {
      await navigator.clipboard.writeText(clean);
      reportCopy(btn, true, reqSeq);
    } catch (_) {
      reportCopy(btn, false, reqSeq);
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
    ["open", "Open"],
    ["claimed", "Claimed"],
    ["submitted_for_review", "Submitted for review"],
    ["partial_evidence_merged", "Partial evidence merged"],
    ["verified", "Verified"],
    ["closed", "Closed"],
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

  const ASSUMPTION_STATUS_LABELS = new Map([
    ["unestablished", "Unestablished"],
    ["proposed_sufficient", "Proposed sufficient"],
    ["narrowed_in_v2", "Narrowed in v2"],
    ["refuted_in_general", "Refuted in general"],
    ["discharged_finite_model", "Finite model checked"],
    ["discharged_continuum", "Discharged (continuum)"],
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
  const readoutBox = document.getElementById("obs-readout");
  const readoutEl = document.getElementById("obs-readout-text");
  const focusDescEl = document.getElementById("obs-focus-desc");

  const flowNodes = [...document.querySelectorAll(".flow-node")];
  const flowEdges = [...document.querySelectorAll(".flow-edge")];
  const dagNodes = [...document.querySelectorAll(".dag-node")];
  const dagEdges = [...document.querySelectorAll(".dag-edge")];
  const HAS_FLOW = flowNodes.length > 0;
  const HAS_DAG = dagNodes.length > 0;

  const defaultDagReadout =
    (readoutBox && readoutBox.getAttribute("data-dag-readout")) ||
    (readoutEl ? readoutEl.textContent || "" : "") ||
    `${lightClaims.length} claims linked by ${dagEdges.length} directed dependency edges. Hover or focus any claim to trace; click to inspect.`;
  const defaultFlowReadout =
    (readoutBox && readoutBox.getAttribute("data-flow-readout")) ||
    `${(DATA.siphon_sources || []).length} indexed repos linked across ${lightClaims.length} claims. Hover or focus any node to trace; click to inspect.`;

  const claimFilterBtns = [...document.querySelectorAll("[data-claim-filter]")];
  const claimRows = [...document.querySelectorAll("#ledger .record[data-status]")];
  const frontierNodes = [...dagNodes, ...document.querySelectorAll(".guide-workbench [data-node]")];
  const frontierPanel = document.getElementById("frontier");
  const frontierToggleBtn = document.getElementById("frontier-toggle-btn");
  const frontierBody = document.getElementById("frontier-body");
  const frontierResetBtn = document.getElementById("frontier-reset-btn");
  const frontierReadout = document.getElementById("frontier-readout");
  const frontierPills = [...document.querySelectorAll("[data-frontier-assumption]")];
  const HAS_FRONTIER = Boolean(frontierPanel && frontierPills.length > 0);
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

  const HAS_TASK_DESK =
    PAGE === "tasks" ||
    taskCards.length > 0 ||
    taskFilterBtns.length > 0 ||
    Boolean(taskSelHorizon || taskSelContract || taskSelStatus || taskSelCampaign);

  const uiState = {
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
    openClaimId: null,
    modalPhase: "idle",
    dialogRequestSeq: 0,
    lastTriggerEl: null,
    highlightedTargetId: null,
    frontierOpen: false,
    frontierDischarged: new Set(),
  };

  const validTaskKinds = new Set(
    taskFilterBtns.map((b) => b.getAttribute("data-task-filter")).filter(Boolean)
  );
  const selectHasValue = (sel, val) =>
    Boolean(sel && val && [...sel.options].some((o) => o.value === val));

  const readTaskFiltersFromSearch = () => {
    const out = {
      taskKind: "all",
      taskCampaign: "all",
      taskHorizon: "all",
      taskContract: "all",
      taskStatus: "all",
    };
    if (!HAS_TASK_DESK || !window.location.search) return out;
    try {
      const qs = new URLSearchParams(window.location.search);
      const kind = qs.get("kind");
      if (kind && validTaskKinds.has(kind)) out.taskKind = kind;
      const camp = qs.get("campaign");
      if (camp && selectHasValue(taskSelCampaign, camp)) out.taskCampaign = camp;
      const horizon = qs.get("horizon");
      if (horizon && selectHasValue(taskSelHorizon, horizon)) out.taskHorizon = horizon;
      const contract = qs.get("contract");
      if (contract && selectHasValue(taskSelContract, contract)) out.taskContract = contract;
      const status = qs.get("status");
      if (status && selectHasValue(taskSelStatus, status)) out.taskStatus = status;
    } catch (_) {}
    return out;
  };

  const syncTaskFiltersToUrl = () => {
    if (PAGE !== "tasks") return;
    const params = new URLSearchParams();
    if (uiState.taskKind !== "all") params.set("kind", uiState.taskKind);
    if (uiState.taskCampaign !== "all" && taskSelCampaign) {
      params.set("campaign", uiState.taskCampaign);
    }
    if (uiState.taskHorizon !== "all") params.set("horizon", uiState.taskHorizon);
    if (uiState.taskContract !== "all") params.set("contract", uiState.taskContract);
    if (uiState.taskStatus !== "all") params.set("status", uiState.taskStatus);
    const queryStr = params.toString();
    const nextUrl = `${window.location.pathname}${queryStr ? `?${queryStr}` : ""}${window.location.hash}`;
    const currentUrl = `${window.location.pathname}${window.location.search}${window.location.hash}`;
    if (nextUrl !== currentUrl) {
      try {
        history.replaceState(null, "", nextUrl);
      } catch (_) {}
    }
  };

  if (HAS_TASK_DESK) {
    Object.assign(uiState, readTaskFiltersFromSearch());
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

  const computeFrontierState = (dischargedSet) => {
    const localCleared = new Set();
    const narrowChecked = new Set();
    const matchedRouteByClaim = new Map();
    for (const c of lightClaims) {
      if (c.status === "checked_narrow_algebra") {
        narrowChecked.add(c.id);
        continue;
      }
      const routes = Array.isArray(c.resolution_routes) ? c.resolution_routes : [];
      const hit = routes.find(
        (r) =>
          Array.isArray(r.requires) &&
          r.requires.length > 0 &&
          r.requires.every((a) => dischargedSet.has(a))
      );
      if (hit) {
        localCleared.add(c.id);
        matchedRouteByClaim.set(c.id, hit.label);
      }
    }
    const fullyCleared = new Set();
    const locallyClearedBlocked = new Map();
    const stillOpen = [];
    for (const c of lightClaims) {
      if (narrowChecked.has(c.id)) {
        continue;
      }
      if (!localCleared.has(c.id)) {
        stillOpen.push(c.id);
        continue;
      }
      const blockers = [...walk(c.id, parentsMap)]
        .filter((anc) => !localCleared.has(anc) && !narrowChecked.has(anc))
        .sort();
      if (blockers.length === 0) {
        fullyCleared.add(c.id);
      } else {
        locallyClearedBlocked.set(c.id, blockers);
      }
    }
    return { localCleared, narrowChecked, matchedRouteByClaim, fullyCleared, locallyClearedBlocked, stillOpen };
  };

  let reducedFlashTimer = 0;

  const renderState = () => {
    // Clear any stale target highlight whose id != uiState.highlightedTargetId
    document.querySelectorAll(".is-target-flash").forEach((el) => {
      if (el.id !== uiState.highlightedTargetId) {
        el.classList.remove("is-target-flash");
      }
    });

    // Flow SVG highlight derived cleanly from state (/external/)
    let flowHi = null;
    if (HAS_FLOW) {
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
    if (HAS_DAG) {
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
        (HAS_FLOW && uiState.flowSource === "focus" && Boolean(uiState.flowFocus)) ||
        (HAS_DAG && uiState.dagSource === "focus" && Boolean(uiState.dagFocus));
      if (readoutBox) {
        readoutBox.setAttribute("aria-live", keyboardFocusOwnsReadout ? "off" : "polite");
      }
      if (readoutEl) {
        readoutEl.textContent = HAS_FLOW
          ? flowHi
            ? flowHi.summary
            : defaultFlowReadout
          : dagSummary;
      }

      let focusDescText = "";
      if (HAS_FLOW && uiState.flowFocus) {
        focusDescText = computeFlowHighlight(uiState.flowFocus)?.summary || "";
      } else if (HAS_DAG && uiState.dagFocus) {
        focusDescText = computeDagSummary(uiState.dagFocus);
      }
      if (focusDescEl) {
        focusDescEl.textContent = focusDescText;
      }

      flowNodes.forEach((node) => {
        const isFocusedFlow =
          HAS_FLOW &&
          Boolean(uiState.flowFocus) &&
          Boolean(focusDescText) &&
          node.getAttribute("data-flow-kind") === uiState.flowFocus.kind &&
          node.getAttribute("data-flow-id") === uiState.flowFocus.id;
        if (isFocusedFlow) node.setAttribute("aria-describedby", "obs-focus-desc");
        else node.removeAttribute("aria-describedby");
      });

      dagNodes.forEach((node) => {
        const isFocusedDag =
          HAS_DAG &&
          Boolean(uiState.dagFocus) &&
          Boolean(focusDescText) &&
          node.getAttribute("data-claim-id") === uiState.dagFocus;
        if (isFocusedDag) node.setAttribute("aria-describedby", "obs-focus-desc");
        else node.removeAttribute("aria-describedby");
      });
    }

    // Interactive Hypothetical Frontier Explorer (pure reducer derived from uiState.frontierDischarged)
    if (HAS_FRONTIER) {
      const discharged = uiState.frontierDischarged;
      const hasAny = discharged.size > 0;
      if (frontierToggleBtn && frontierBody) {
        frontierToggleBtn.setAttribute("aria-expanded", String(uiState.frontierOpen));
        frontierToggleBtn.textContent = uiState.frontierOpen
          ? "Hide choices"
          : "Choose assumptions";
        frontierBody.hidden = !uiState.frontierOpen;
      }
      if (frontierResetBtn) {
        frontierResetBtn.disabled = !hasAny;
      }
      frontierPills.forEach((btn) => {
        const aid = btn.getAttribute("data-frontier-assumption");
        const on = Boolean(aid && discharged.has(aid));
        btn.setAttribute("aria-pressed", String(on));
        const mark = btn.querySelector(".frontier-pill-mark");
        if (mark) mark.textContent = on ? "✓" : "○";
      });
      if (!hasAny || !uiState.frontierOpen) {
        frontierNodes.forEach((n) =>
          n.classList.remove("is-frontier-cleared", "is-frontier-local", "is-frontier-open")
        );
        if (frontierReadout) {
          frontierReadout.innerHTML =
            "Try <code>A02</code> alone, then add <code>A05</code>. Watch how the two choices affect C07." +
            `<div class="frontier-narrow-note">C04 covers an algebraic step conditional on C03. We track that check separately.</div>`;
        }
      } else {
        const fState = computeFrontierState(discharged);
        frontierNodes.forEach((n) => {
          const cid = n.getAttribute("data-claim-id");
          const isNarrow = fState.narrowChecked.has(cid);
          n.classList.toggle("is-frontier-cleared", !isNarrow && fState.fullyCleared.has(cid));
          n.classList.toggle("is-frontier-local", !isNarrow && fState.locallyClearedBlocked.has(cid));
          n.classList.toggle(
            "is-frontier-open",
            !isNarrow && !fState.fullyCleared.has(cid) && !fState.locallyClearedBlocked.has(cid)
          );
        });
        if (frontierReadout) {
          const activeList = [...discharged].sort().map((a) => `<code>${escapeHtml(a)}</code>`).join(", ");
          const fullIds = [...fState.fullyCleared].sort();
          const narrowIds = [...fState.narrowChecked].sort();
          const localPairs = [...fState.locallyClearedBlocked.entries()]
            .sort((a, b) => a[0].localeCompare(b[0]))
            .map(([cid, blockers]) => {
              const rLbl = fState.matchedRouteByClaim.get(cid);
              const routeNote = rLbl ? ` (${escapeHtml(rLbl)})` : "";
              return `<code>${escapeHtml(cid)}</code>${routeNote} &larr; upstream open: ${blockers.map((b) => `<code>${escapeHtml(b)}</code>`).join(", ")}`;
            });
          const fullHtml = fullIds.length
            ? fullIds.map((c) => `<code>${escapeHtml(c)}</code>`).join(", ")
            : "none yet";
          const localHtml = localPairs.length ? localPairs.join("; ") : "none";
          const openHtml = fState.stillOpen.length
            ? fState.stillOpen.map((c) => `<code>${escapeHtml(c)}</code>`).join(", ")
            : "none";
          const narrowHtml = narrowIds.length
            ? `<span class="frontier-stat frontier-stat-narrow"><strong>◇ Algebraic step only (${narrowIds.length}):</strong> ${narrowIds
                .map((c) => `<code>${escapeHtml(c)}</code>`)
                .join(", ")} depends on <code>C03</code></span>`
            : "";
          frontierReadout.innerHTML =
            `<div class="frontier-readout-row"><strong>Assumed here (${discharged.size}):</strong> ${activeList}</div>` +
            `<div class="frontier-readout-grid">` +
            `<span class="frontier-stat frontier-stat-full"><strong>✓ All listed conditions met (${fullIds.length}):</strong> ${fullHtml}</span>` +
            `<span class="frontier-stat frontier-stat-local"><strong>◐ Still depends on earlier claims (${localPairs.length}):</strong> ${localHtml}</span>` +
            narrowHtml +
            `<span class="frontier-stat frontier-stat-open"><strong>○ Conditions still open (${fState.stillOpen.length}):</strong> ${openHtml}</span>` +
            `</div>`;
        }
      }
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
    if (HAS_TASK_DESK) {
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
      syncTaskFiltersToUrl();
    }
  };

  const setState = (patch) => {
    Object.assign(uiState, patch);
    renderState();
  };

  const flashElement = (el, focusTarget = el) => {
    if (!el) return;
    if (reducedFlashTimer) {
      clearTimeout(reducedFlashTimer);
      reducedFlashTimer = 0;
    }
    const targetId = el.id || null;
    setState({ highlightedTargetId: targetId });

    const target = focusTarget || el;
    if (target.tagName !== "DETAILS" && !target.hasAttribute("tabindex") && target.tabIndex < 0) {
      target.setAttribute("tabindex", "-1");
    }
    const scrollTarget = target.tagName === "DETAILS" ? el : target;
    scrollTarget.scrollIntoView({
      behavior: reducedMotionMq.matches || document.readyState !== "complete" ? "instant" : "smooth",
      block: "start",
      inline: "nearest",
    });
    if (target.tagName !== "DETAILS") target.focus({ preventScroll: true });

    el.classList.remove("is-target-flash");
    void el.offsetWidth;
    el.classList.add("is-target-flash");

    if (reducedMotionMq.matches) {
      reducedFlashTimer = setTimeout(() => {
        reducedFlashTimer = 0;
        if (uiState.highlightedTargetId === targetId) {
          setState({ highlightedTargetId: null });
        } else {
          el.classList.remove("is-target-flash");
        }
      }, 1800);
    } else {
      el.addEventListener(
        "animationend",
        (ev) => {
          if (ev.target !== el) return;
          if (uiState.highlightedTargetId === targetId) {
            setState({ highlightedTargetId: null });
          } else {
            el.classList.remove("is-target-flash");
          }
        },
        { once: true }
      );
    }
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

  const activateFlowNode = (kind, id, triggerEl = null) => {
    if (kind === "claim") {
      openClaimDialog(id, { triggerEl });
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

  if (HAS_FLOW || HAS_DAG) {
    const clearPointerImmediate = () => {
      if (pointerClearTimer) {
        clearTimeout(pointerClearTimer);
        pointerClearTimer = null;
      }
      pointerPressed = false;
    };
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
    document.addEventListener("keydown", clearPointerImmediate, true);
    window.addEventListener("blur", clearPointerImmediate);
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
    node.addEventListener("click", () => activateFlowNode(kind, id, node));
    node.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") {
        ev.preventDefault();
        activateFlowNode(kind, id, node);
      } else if (ev.key === " ") {
        ev.preventDefault();
        spaceKeyOwner = node;
      }
    });
    node.addEventListener("keyup", (ev) => {
      if (ev.key === " " && spaceKeyOwner === node) {
        ev.preventDefault();
        spaceKeyOwner = null;
        activateFlowNode(kind, id, node);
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
    node.addEventListener("click", () => openClaimDialog(cid, { triggerEl: node }));
    node.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") {
        ev.preventDefault();
        openClaimDialog(cid, { triggerEl: node });
      } else if (ev.key === " ") {
        ev.preventDefault();
        spaceKeyOwner = node;
      }
    });
    node.addEventListener("keyup", (ev) => {
      if (ev.key === " " && spaceKeyOwner === node) {
        ev.preventDefault();
        spaceKeyOwner = null;
        openClaimDialog(cid, { triggerEl: node });
      }
    });
  });

  // 5. Lazy-Fetched, Cached, Race-Safe Native Modal Claim Inspector (<dialog closedby="any"> + Safari fallback)
  const dialog = document.getElementById("claim-dialog");
  const dialogIdBadge = document.getElementById("dialog-claim-id");
  const dialogStatusBadge = document.getElementById("dialog-claim-status");
  const dialogSubstatusBadge = document.getElementById("dialog-claim-substatus");
  const dialogBadgeSep = document.getElementById("dialog-badge-sep");
  const dialogHorizonBadge = document.getElementById("dialog-claim-horizon");
  const dialogTitle = document.getElementById("claim-dialog-title");
  const dialogBody = document.getElementById("dialog-claim-body");

  const clearClaimHashIfPresent = () => {
    if (/^#claim-[A-Za-z0-9_-]+$/.test(window.location.hash)) {
      try {
        history.replaceState(null, "", `${window.location.pathname}${window.location.search}`);
      } catch (_) {}
    }
  };

  const findFallbackClaimTrigger = (cid) => {
    if (!cid) return null;
    const escId = typeof CSS !== "undefined" && typeof CSS.escape === "function" ? CSS.escape(cid) : cid;
    return (
      document.querySelector(`#claim-${escId} [data-inspect-claim]`) ||
      document.querySelector(`[data-claim-id="${escId}"]`) ||
      document.querySelector(`[data-flow-kind="claim"][data-flow-id="${escId}"]`) ||
      document.querySelector(`[data-inspect-claim="${escId}"]`)
    );
  };

  let pressedOutside = false;

  if (dialog) {
    dialog.addEventListener("close", () => {
      dialog.returnValue = "";
      pressedOutside = false;
      const prevClaimId = uiState.openClaimId;
      const restoreEl = uiState.lastTriggerEl;
      setState({
        openClaimId: null,
        modalPhase: "idle",
        dialogRequestSeq: uiState.dialogRequestSeq + 1,
        lastTriggerEl: null,
      });
      clearClaimHashIfPresent();
      const targetFocus =
        restoreEl && restoreEl.isConnected && restoreEl !== document.body
          ? restoreEl
          : findFallbackClaimTrigger(prevClaimId);
      if (targetFocus && typeof targetFocus.focus === "function") {
        targetFocus.focus({ preventScroll: true });
      }
    });

    if (!("closedBy" in HTMLDialogElement.prototype)) {
      const outside = (ev, el) => {
        const r = el.getBoundingClientRect();
        return ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom;
      };
      dialog.addEventListener("pointerdown", (ev) => {
        pressedOutside = outside(ev, dialog);
      });
      dialog.addEventListener("pointercancel", () => {
        pressedOutside = false;
      });
      dialog.addEventListener("pointerup", (ev) => {
        const wasOutside = pressedOutside;
        pressedOutside = false;
        if (wasOutside && outside(ev, dialog)) dialog.close();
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

  // Unified inline math typography aligned with scripts/build_site.py
  const formatInlineMath = (raw) => {
    const parts = String(raw || "").split(/(`[^`]+`|https:\/\/[^\s),;"'<>]+)/g);
    return parts
      .map((part) => {
        if (!part) return "";
        if (part.startsWith("`") && part.endsWith("`") && part.length >= 2) {
          return `<code>${escapeHtml(part.slice(1, -1))}</code>`;
        }
        if (part.startsWith("https://")) {
          const trail = part.endsWith(".") ? "." : "";
          const clean = safeHttpsUrl(trail ? part.slice(0, -1) : part);
          if (clean !== "#") {
            return `<a href="${escapeHtml(clean)}" target="_blank" rel="noopener noreferrer">${escapeHtml(clean)}</a>${trail}`;
          }
          return escapeHtml(part);
        }
        let s = escapeHtml(part);
        // LaTeX-style symbols & common math typography
        s = s
          .replaceAll("\\hbar", "&hbar;")
          .replaceAll("\\ell", "&#8467;")
          .replaceAll("\\leq", "&le;")
          .replaceAll("\\geq", "&ge;")
          .replaceAll("\\le", "&le;")
          .replaceAll("\\ge", "&ge;")
          .replaceAll("\\to", "&rarr;")
          .replaceAll("O(hbar^2)", "<i>O</i>(&hbar;<sup>2</sup>)")
          .replaceAll("O(ℏ²)", "<i>O</i>(&hbar;<sup>2</sup>)")
          .replaceAll("O(ℏ^n)", "<i>O</i>(&hbar;<sup><i>n</i></sup>)")
          .replaceAll("ell^2", "&#8467;<sup>2</sup>")
          .replaceAll("ℓ_P", "&#8467;<sub>P</sub>")
          .replaceAll("Li_2", "Li<sub>2</sub>")
          .replaceAll("Li₂", "Li<sub>2</sub>")
          .replaceAll("4^{-m}", "4<sup>&minus;<i>m</i></sup>")
          .replaceAll("phi^-5", "&phi;<sup>&minus;5</sup>");
        // General braced exponents/subscripts (normalizing leading ASCII minus to Unicode minus)
        s = s.replace(/\^\{([^{}]+)\}/g, (_, innerExpr) => `<sup>${innerExpr.replace(/^-/, "&minus;")}</sup>`);
        s = s.replace(/_\{([^{}]+)\}/g, "<sub>$1</sub>");
        s = s.replace(/(?<![A-Za-z0-9_])([A-Za-zΩωΨψΦφσρλθΞ])_([A-Za-z0-9ωβDVA012*]{1,4})\b/g, "$1<sub>$2</sub>");
        s = s.replace(/(?<![A-Za-z0-9])([A-Za-z0-9)‖])\^(-?[0-9n*†]+)\b/g, (_, base, exp) => `${base}<sup>${exp.replace(/^-/, "&minus;")}</sup>`);
        // Clean ASCII arrows & comparisons outside tags
        s = s
          .replaceAll("&lt;=&gt;", "&hArr;")
          .replaceAll("=&gt;", "&rArr;")
          .replaceAll("-&gt;", "&rarr;")
          .replaceAll(" &lt;= ", " &le; ")
          .replaceAll(" &gt;= ", " &ge; ")
          .replaceAll(" != ", " &ne; ")
          .replaceAll("(&lt;=", "(&le;")
          .replaceAll("(&gt;=", "(&ge;");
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
    const revIssueBase = repoBase
      ? `${repoBase}/issues/new?template=03-correction-or-scope-review.yml`
      : REVIEW_ISSUE_URL;

    dialogIdBadge.textContent = c.id;
    dialogStatusBadge.className = `badge badge-${c.status}`;
    dialogStatusBadge.textContent = formatStatusLabel(c.status);
    let hasSub = false;
    let hasHorizon = false;
    if (dialogSubstatusBadge) {
      const redundantSub =
        (c.status === "checked_narrow_algebra" && c.substatus === "narrow_algebra_only") ||
        (c.status === "acknowledged_obligation" && c.substatus === "open_obligation");
      const subText = redundantSub ? "" : formatSubstatusLabel(c.substatus);
      dialogSubstatusBadge.textContent = subText;
      dialogSubstatusBadge.hidden = !subText;
      hasSub = Boolean(subText);
    }
    if (dialogHorizonBadge) {
      const hLabel = formatHorizonLabel(c.horizon);
      dialogHorizonBadge.textContent = hLabel ? `Horizon: ${hLabel}` : "";
      dialogHorizonBadge.hidden = !hLabel;
      hasHorizon = Boolean(hLabel);
    }
    if (dialogBadgeSep) {
      dialogBadgeSep.hidden = !(hasSub && hasHorizon);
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

    const arxivId = c.paper_version?.replace(/^arXiv:/, "") || fullData.latest_detected_arxiv_id || DATA.latest_detected_arxiv_id || fullData.source?.arxiv_id || DATA.source?.arxiv_id;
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
        <a class="btn btn-primary" href="${escapeHtml(targetMailto)}">Email a critique</a>
        <a class="btn" href="${escapeHtml(targetReviewUrl)}" target="_blank" rel="noopener noreferrer">Review on GitHub &nearr;</a>
      </div>`;

    const epistemicHtml = c.epistemic_note
      ? `<div><p class="dialog-section-label">What the checks show</p><p class="dialog-p">${formatInlineMath(
          c.epistemic_note
        )}</p></div>`
      : "";

    const condAssumptions = c.conditional_assumptions || [];
    const condHtml = condAssumptions.length
      ? `<div><p class="dialog-section-label">Assumptions</p><ul class="dialog-list">${condAssumptions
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
              s.is_self ? safeHttpsUrl(repoBase) : s.resolved_commit && rawUrl.includes("/releases/tag/")
                ? safeHttpsUrl(`${rawUrl.split("/releases/tag/")[0]}/commit/${s.resolved_commit}`)
                : rawUrl;
            const linkLabel = s.is_self ? "project repository" : "pinned source";
            const sourceTail = s.upstream_unavailable_utc
              ? `<span class="dialog-muted">upstream unavailable (HTTP 404 on ${escapeHtml(s.upstream_unavailable_utc)})</span>`
              : `<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(linkLabel)}</a>`;
            return `<li><strong>${escapeHtml(s.id)}: ${escapeHtml(s.name)}</strong> (${escapeHtml(
              formatReplayStatus(s.replay_status)
            )}) &mdash; ${sourceTail}</li>`;
          })
          .join("")}</ul>`
      : `<p class="dialog-muted">No ecosystem sources linked yet.</p>`;

    const arxivLabel = `arXiv:${arxivId}`;
    const paperUrl = safeHttpsUrl(`https://arxiv.org/html/${arxivId}`);

    const nLeanW = witnesses.filter((w) => w.kind === "lean").length;
    const nSymW = witnesses.filter((w) => w.kind === "symbolic").length;
    const nNumW = witnesses.filter((w) => w.kind === "numerical").length;
    const kernelPolicy = fullData.lean_kernel_policy || DATA.lean_kernel_policy || null;
    const allowedAxioms = Array.isArray(kernelPolicy?.allowed_axioms)
      ? kernelPolicy.allowed_axioms
      : ["Classical.choice", "Quot.sound", "propext"];
    const axiomText = ev.lean_checked
      ? `${allowedAxioms.map((a) => `<code>${escapeHtml(a)}</code>`).join(", ")} (standard Lean 4.36.0 core only; <code>leanchecker</code>-verified)`
      : "No in-repo Lean 4 proof yet (symbolic/numerical checks only)";
    const specStandingText = specReviews.length
      ? `${specReviews.length} signed specialist review${specReviews.length === 1 ? "" : "s"} recorded`
      : "0 recorded (independent theoretical-physics review open)";
    const standingHtml = `
      <section class="standing-box" aria-label="Where this claim stands">
        <div class="standing-head">
          <p class="dialog-section-label">Where This Claim Stands</p>
        </div>
        <dl class="standing-grid">
          <div>
            <dt>Layer 1 Machine Checks</dt>
            <dd>${nLeanW} Lean 4 &middot; ${nSymW} SymPy &middot; ${nNumW} Numerical (${witnesses.length} witnesses)</dd>
          </div>
          <div>
            <dt>Verified Lean Kernel Axioms</dt>
            <dd>${axiomText}</dd>
          </div>
          <div>
            <dt>Statement-Anchor Audit</dt>
            <dd>Tracked against ${escapeHtml(arxivLabel)}; continuum physical equivalence not machine-certified</dd>
          </div>
          <div>
            <dt>Layer 2 Specialist Review</dt>
            <dd>${escapeHtml(specStandingText)}</dd>
          </div>
        </dl>
        <p class="standing-authority"><strong>Authority rule:</strong> Where prose and executable Lean proofs or tests differ, the machine-checked artifact is the authority and the prose is corrected.</p>
      </section>`;

    const linksForClaim = (DATA.claim_links && DATA.claim_links[c.id]) || null;
    const renderModalLinkChip = (item, cls, href) => {
      const lbl = item.title ? `${item.id}: ${item.title}` : item.id;
      return `<a class="${cls}" href="${escapeHtml(href)}" title="${escapeHtml(lbl)}" aria-label="${escapeHtml(lbl)}" data-dialog-nav="1">${escapeHtml(item.id)}</a>`;
    };
    let linkedSynthHtml = "";
    if (linksForClaim) {
      const rows = [];
      const campBase = PAGE === "campaign" ? "" : `/campaigns/${SHORT_CODE}/`;
      const aItems = linksForClaim.assumptions || [];
      const dispItems = linksForClaim.disputed_assumptions || [];
      if (aItems.length || dispItems.length) {
        const chips = [
          ...aItems.map((it) => renderModalLinkChip(it, "assumption-pill-link", `${campBase}#assumption-${it.id}`)),
          ...dispItems.map((it) =>
            `<span class="disputed-label">Disputed:</span>${renderModalLinkChip(it, "dead-end-pill", `${campBase}#assumption-${it.id}`)}`
          ),
        ].join(" ");
        rows.push(`<div class="dialog-links-row"><strong>Assumptions:</strong> ${chips}</div>`);
      }
      const jItems = linksForClaim.junctions || [];
      if (jItems.length) {
        const chips = jItems
          .map((it) => renderModalLinkChip(it, "junction-pill-link", `/external/#junction-${it.id}`))
          .join(" ");
        rows.push(`<div class="dialog-links-row"><strong>Junctions:</strong> ${chips}</div>`);
      }
      const qItems = linksForClaim.questions || [];
      if (qItems.length) {
        const chips = qItems
          .map((it) => renderModalLinkChip(it, "rev-audit-chip", `/notes/#question-${it.id}`))
          .join(" ");
        rows.push(`<div class="dialog-links-row"><strong>Specialist Questions:</strong> ${chips}</div>`);
      }
      const tItems = linksForClaim.tasks || [];
      if (tItems.length) {
        const chips = tItems
          .map((it) => renderModalLinkChip(it, "rev-audit-chip", `/tasks/#task-${it.id}`))
          .join(" ");
        rows.push(`<div class="dialog-links-row"><strong>Tasks:</strong> ${chips}</div>`);
      }
      if (rows.length) {
        linkedSynthHtml = `
      <div>
        <p class="dialog-section-label">Related work</p>
        <div class="dialog-links-grid">${rows.join("")}</div>
      </div>`;
      }
    }

    dialogBody.innerHTML = `
      <div>
        <p class="dialog-section-label">The claim</p>
        <p class="dialog-p">${formatInlineMath(c.statement)}</p>
        <p class="dialog-mono"><a href="${escapeHtml(paperUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(arxivLabel)} ↗</a> · ${escapeHtml(c.location)}</p>
      </div>
      ${epistemicHtml}
      <div>
        <p class="dialog-section-label">What remains open</p>
        ${obligationsHtml}
      </div>
      ${condHtml}
      ${linkedSynthHtml}
      <div>
        <p class="dialog-section-label">Independent review</p>
        ${specReviewsHtml}
        ${reviewCtasHtml}
      </div>
      <details>
        <summary>Machine checks (${witnesses.length}) and proof scope</summary>
        ${standingHtml}
        ${witnessesHtml}
      </details>
      <details>
        <summary>Dependencies and unresolved assumptions</summary>
        <p class="dialog-p-sm-gap">Depends on ${renderClaimJumpChips(deps, "no earlier claims")}</p>
        <p class="dialog-p-sm-gap">Used by ${renderClaimJumpChips(downstream, "no later claims")}</p>
        <p class="dialog-p-sm">Unresolved upstream flags · ${renderClaimJumpChips(upstreamFlags, "None")}</p>
      </details>
      <details>
        <summary>Audit files and external sources</summary>
        ${auditsHtml}
        ${siphonHtml}
      </details>
      <details>
        <summary>Historical triage log</summary>
        <p class="dialog-p-gap"><strong>${l2StatusLabel}</strong></p>
        <p class="dialog-p">This record may refer to an earlier version of the paper.</p>
        <p class="dialog-p">${formatInlineMath(l2.rationale || "No rationale recorded.")}</p>
      </details>
    `;

    dialogBody.querySelectorAll("[data-jump-claim]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextCid = btn.getAttribute("data-jump-claim");
        if (!nextCid) return;
        if (/^#claim-[A-Za-z0-9_-]+$/.test(window.location.hash)) {
          try {
            history.replaceState(null, "", `#claim-${nextCid}`);
          } catch (_) {}
        }
        openClaimDialog(nextCid, { focusTitleOnResolve: true });
      });
    });
    dialogBody.querySelectorAll("[data-dialog-nav]").forEach((link) => {
      link.addEventListener("click", (ev) => {
        const href = link.getAttribute("href") || "";
        if (href.startsWith("#") && dialog.open) {
          ev.preventDefault();
          dialog.close();
          if (window.location.hash !== href) {
            window.location.hash = href;
          } else {
            syncHash();
          }
        }
      });
    });
    dialogBody.scrollTop = 0;
  };

  async function openClaimDialog(cid, { triggerEl = null, focusTitleOnResolve = false } = {}) {
    if (!dialog || !cid) return;
    const wasOpen = dialog.open;
    const savedTrigger = !wasOpen
      ? triggerEl ||
        (document.activeElement &&
        document.activeElement !== document.body &&
        !dialog.contains(document.activeElement)
          ? document.activeElement
          : null)
      : uiState.lastTriggerEl;
    const reqSeq = uiState.dialogRequestSeq + 1;
    setState({
      openClaimId: cid,
      modalPhase: "loading",
      dialogRequestSeq: reqSeq,
      lastTriggerEl: savedTrigger,
    });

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
    if (dialogBadgeSep) {
      dialogBadgeSep.hidden = true;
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
    if (focusTitleOnResolve || !dialog.contains(document.activeElement)) {
      dialogTitle.focus({ preventScroll: true });
    }

    try {
      const fullData = await loadFullCampaignData(CLAIMS_API);
      if (reqSeq !== uiState.dialogRequestSeq || !dialog.open) return;
      const fullClaim = (fullData.claims || []).find((item) => item.id === cid);
      if (!fullClaim) {
        throw new Error(`Claim ${cid} not found in ${CLAIMS_API}`);
      }
      setState({ openClaimId: cid, modalPhase: "ready" });
      renderClaimModalBody(fullClaim, fullData);
      if (focusTitleOnResolve || !dialog.contains(document.activeElement)) {
        dialogTitle.focus({ preventScroll: true });
      }
    } catch (err) {
      if (reqSeq !== uiState.dialogRequestSeq || !dialog.open) return;
      const errMsg = err instanceof Error ? err.message : "Network or fetch error";
      setState({ openClaimId: cid, modalPhase: "error" });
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
        retryBtn.addEventListener("click", () =>
          openClaimDialog(cid, { focusTitleOnResolve: true })
        );
      }
      dialogTitle.focus({ preventScroll: true });
    }
  }

  document.querySelectorAll("[data-inspect-claim]").forEach((btn) => {
    btn.addEventListener("click", () =>
      openClaimDialog(btn.getAttribute("data-inspect-claim"), { triggerEl: btn })
    );
  });

  // 6. Wire Claim Ledger, Frontier Explorer, External Index, 5-Axis Task Desk & Hash Deep-Links through pure setState
  if (HAS_FRONTIER) {
    if (frontierToggleBtn) {
      frontierToggleBtn.addEventListener("click", () =>
        setState({ frontierOpen: !uiState.frontierOpen })
      );
    }
    if (frontierResetBtn) {
      frontierResetBtn.addEventListener("click", () =>
        setState({ frontierDischarged: new Set() })
      );
    }
    frontierPills.forEach((btn) => {
      btn.addEventListener("click", () => {
        const aid = btn.getAttribute("data-frontier-assumption");
        if (!aid) return;
        const next = new Set(uiState.frontierDischarged);
        if (next.has(aid)) next.delete(aid);
        else next.add(aid);
        setState({ frontierDischarged: next });
      });
    });
  }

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
    const mClaim = rawHash ? rawHash.match(/^#claim-([A-Za-z0-9_-]+)$/) : null;
    if (mClaim) {
      const cid = mClaim[1];
      const row = document.getElementById(`claim-${cid}`);
      if (row) {
        if (row.hidden) setState({ claimFilter: "all" });
        row.scrollIntoView({ behavior: reducedMotionMq.matches || document.readyState !== "complete" ? "instant" : "smooth", block: "center" });
      }
      if (dialog && (dagClaimsById.has(cid) || CLAIMS_API)) {
        if (!dialog.open || uiState.openClaimId !== cid) {
          openClaimDialog(cid, { triggerEl: findFallbackClaimTrigger(cid) });
        }
      }
      return;
    }

    // Leaving #claim-* via Back/Forward or another anchor closes any open claim modal cleanly
    if (dialog && dialog.open) {
      dialog.close();
    }
    if (!rawHash) return;

    if (rawHash === "#frontier" && frontierToggleBtn && !uiState.frontierOpen) {
      setState({ frontierOpen: true });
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
      return;
    }
    const mSynth = rawHash.match(/^#(assumption|junction|event|question|commentary)-([A-Za-z0-9_-]+)$/);
    if (mSynth) {
      const targetEl = document.getElementById(`${mSynth[1]}-${mSynth[2]}`);
      if (targetEl) {
        let ancestor = targetEl.parentElement;
        while (ancestor) {
          if (ancestor.tagName === "DETAILS") ancestor.open = true;
          ancestor = ancestor.parentElement;
        }
        const innerDetails = targetEl.querySelector("details");
        if (mSynth[1] === "assumption" && innerDetails) innerDetails.open = true;
        flashElement(targetEl);
      }
    }
  };

  // Mirror the section just below the sticky navigation for all input methods.
  const jumpBar = document.querySelector(".jump-bar");
  if (jumpBar) {
    const pairs = [...jumpBar.querySelectorAll('a[href^="#"]')]
      .map(link => ({ link, section: document.getElementById(link.hash.slice(1)) }))
      .filter(({ section }) => section);
    let active;
    let frame;
    const updateJump = () => {
      frame = 0;
      const bottom = getComputedStyle(jumpBar).position === "sticky"
        ? jumpBar.getBoundingClientRect().bottom : header.offsetHeight;
      let current = pairs[0];
      for (const pair of pairs) {
        if (pair.section.getBoundingClientRect().top <= bottom + 40) current = pair;
      }
      if (!current || active === current) return;
      active?.link.removeAttribute("aria-current");
      active?.link.classList.remove("is-active");
      active = current;
      active.link.setAttribute("aria-current", "location");
      active.link.classList.add("is-active");
    };
    const scheduleJump = () => { if (!frame) frame = requestAnimationFrame(updateJump); };
    window.addEventListener("scroll", scheduleJump, { passive: true });
    new ResizeObserver(scheduleJump).observe(document.body);
    scheduleJump();
  }

  document.querySelector(".guide-workbench .guide-detail .ink-link")?.addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const trigger = event.currentTarget;
    openClaimDialog(trigger.hash.slice("#claim-".length), { triggerEl: trigger });
  });
  window.addEventListener("hashchange", syncHash);

  // Sync theme, query-param filters, and modal state cleanly on bfcache back/forward restore
  window.addEventListener("pageshow", (ev) => {
    applyTheme(readStoredTheme(), false);
    if (ev.persisted) {
      if (HAS_TASK_DESK) {
        setState(readTaskFiltersFromSearch());
      }
      syncHash();
    }
  });

  renderState();
  syncHash();
})();

// Original spacetime illustration. In units c = 1 a flat diamond of duration 2
// has sections r <= 1 - |t|. Orthographic projection, one spatial axis suppressed.
(() => {
  "use strict";
  const element = (parent, name, attrs, content) => {
    const el = document.createElementNS("http://www.w3.org/2000/svg", name);
    for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
    if (content) el.textContent = content;
    parent.appendChild(el);
    return el;
  };

  function drawDiamond(frame) {
    const slider = document.getElementById("slice");
    const play = document.getElementById("slice-play");
    const amount = document.getElementById("slice-amount");
    const svg = element(frame, "svg", {viewBox: "0 0 560 416", "aria-hidden": true});
    const defs = element(svg, "defs", {});
    const cx = 279, cy = 207, r = 166, depth = 55, h = 174;
    const line = (parent, d, attrs = {}) => element(parent, "path", {d, ...attrs});
    const circle = (x,y,rad,fill) => element(svg,"circle",{cx:x,cy:y,r:rad,fill});
    const grid = element(defs, "pattern", {id:"dots", patternUnits:"userSpaceOnUse", width:16,height:16});
    element(grid, "circle", {cx:7,cy:15,r:.78,fill:"currentColor"});
    element(svg, "rect", {x:7,y:12,width:546,height:392,fill:"url(#dots)",opacity:.31});
    const skeleton = element(svg,"g",{fill:"none",stroke:"currentColor","stroke-width":.8});
    for (const x of [23,535]) for (const y of [31,383]) {
      line(skeleton, `M${x-5} ${y}h10m-5 -5v10`, {opacity:.76});
    }
    line(skeleton, "M279 9V402 M46 207H514 M69 143L489 271 M69 271L489 143", {"stroke-dasharray":"3 5",opacity:.67});
    const ring = (parent, radius, y, attrs) => element(parent, "ellipse", {
      cx, cy:y, rx:radius, ry:radius*depth/r, ...attrs
    });
    for (const radius of [193,222]) ring(skeleton,radius,cy,{"stroke-dasharray":"2 4",opacity:.6});
    const fill = element(defs,"linearGradient",{id:"wash",x1:"0%",y1:"0%",x2:"100%",y2:"19%"});
    for (const [offset,alpha] of [[0,.27],[.24,.04],[.59,.12],[.89,.29],[1,.11]]) {
      element(fill,"stop",{offset,"stop-color":"currentColor","stop-opacity":alpha});
    }
    const cone = element(svg,"g",{stroke:"currentColor",fill:"none"});
    const sides = Math.sqrt(1-Math.pow(depth/h,2))*r;
    const offset = depth*depth/h;
    for (const sign of [-1,1]) {
      const y = cy + h*sign;
      const ey = cy + offset*sign;
      line(cone, `M${cx} ${y}L${cx-sides} ${ey}A${r} ${depth} 0 1 ${sign===1?1:0} ${cx+sides} ${ey}Z`,
        {fill:"url(#wash)",stroke:"none"});
      // The rear halves of the rings and generators show through the surface.
      for (let face=0;face<=1;face++) {
        const family = element(cone,"g",{"stroke-width":face?.84:.6,opacity:face?.82:.4});
        for(let i=1;i<=25;i++) {
          const s=i/25, dy=y-sign*h*s;
          line(family,`M${cx-r*s} ${dy}a${r*s} ${depth*s} 0 0 ${face} ${2*r*s} 0`);
        }
        for(let i=0;i<44;i++) {
          const a=(i/44 + face)*Math.PI;
          line(family, `M${cx} ${y}L${cx+r*Math.cos(a)} ${cy-depth*Math.sin(a)}`,{"stroke-width":.63});
        }
      }
      line(cone,`M${cx-sides} ${ey}L${cx} ${y} ${cx+sides} ${ey}`,{"stroke-width":1.45});
    }
    ring(cone,r,cy,{"stroke-width":1.6});
    line(svg,"M279 33V381", {stroke:"var(--ink)","stroke-dasharray":"3 4",opacity:.62});
    const active = element(svg,"g",{stroke:"var(--slice-ink)","stroke-width":1.85,fill:"var(--slice-ink)"});
    ring(active,r,cy,{"fill-opacity":.16});
    for(let i=1;i<=9;i++) ring(active,r*i/10,cy,{fill:"none","stroke-width":.48,opacity:.6});
    const label = (x,y,text,cls) => element(svg,"text",{x,y,class:cls},text);
    for (const [y,name,symbol] of [[cy-h,"Future tip","q"],[cy+h,"Past tip","p"]]) {
      line(svg,`M279 ${y}H382`, {stroke:"var(--ink)","stroke-width":.85});
      circle(cx,y,4.1,"var(--ink)");
      label(393,y+5,name,"tip-label");
      label(261, y+(y<cy?0:7),symbol,"tip-symbol");
    }
    const callout = element(svg,"g", {});
    const leader = line(callout, "", {stroke:"var(--slice-ink)",fill:"none","stroke-width":1.15});
    const dot = element(callout,"circle",{r:3.3,fill:"var(--slice-ink)"});
    element(callout,"text",{x:22,y:0,class:"slice-label"},"Spatial slice");
    const sliceSymbol = element(callout,"text",{x:22,y:25,class:"slice-symbol"},"Σ");
    element(sliceSymbol,"tspan",{dy:4.5,dx:0.5,"font-size":"13.5px"},"t");
    const show = (t) => {
      const s = 1-Math.abs(t);
      const y = cy-h*t;
      const tx = cx-r*s*.89, ty=y+depth*s*.456;
      active.setAttribute("transform",`translate(${cx},${y}) scale(${s}) translate(${-cx},${-cy})`);
      callout.setAttribute("transform", `translate(0,${Math.min(348,Math.max(64,ty-15))})`);
      const dy=ty-Math.min(348,Math.max(64,ty-15));
      leader.setAttribute("d",`M22 7H105L${tx} ${dy}`);
      dot.setAttribute("cx",tx);
      dot.setAttribute("cy",dy);
      amount.value="t = "+t.toFixed(2);
      slider.setAttribute("aria-valuetext",`Time ${t.toFixed(2)}, slice radius ${s.toFixed(2)}`);
    };
    let request = 0;
    const stop = () => {
      cancelAnimationFrame(request);
      request = 0;
      play.classList.remove("playing");
      play.title = "Play time slices";
      play.setAttribute("aria-label",play.title);
    };
    slider.addEventListener("input",()=>{stop();show(slider.valueAsNumber/100);});
    play.addEventListener("click",()=>{
      if(request) {stop();return;}
      play.classList.add("playing");
      play.title="Pause time slices";
      play.setAttribute("aria-label",play.title);
      const start=performance.now(), phase=Math.asin(slider.valueAsNumber/100);
      const run=(now)=>{
        const angle=phase+Math.max(0,now-start)*Math.PI/4300;
        const t=angle>=Math.PI*2 ? 0 : Math.sin(angle);
        slider.value=Math.round(t*100);
        show(slider.valueAsNumber/100);
        if(angle>=Math.PI*2) stop();
        else request=requestAnimationFrame(run);
      };
      request=requestAnimationFrame(run);
    });
    document.addEventListener("visibilitychange",()=>{if(document.hidden)stop();});
    slider.hidden=amount.hidden=play.hidden=false;
    show(0);
  }
  const plate = document.getElementById("diamond-plate");
  if (plate) drawDiamond(plate);

  const cutoff = document.getElementById("sum-n");
  if (cutoff) {
    const update = () => {
      const n = cutoff.valueAsNumber;
      const partial = 1 - 2 ** -n;
      document.getElementById("count-n").value = n;
      document.getElementById("open-sum").value = Number(partial.toFixed(5));
      document.getElementById("open-bar").value = partial;
      document.getElementById("closed-sum").value = n;
      document.getElementById("closed-bar").value = n;
    };
    cutoff.hidden = false;
    cutoff.addEventListener("input", update);
    update();
  }

  function initGuide(field) {
    const nodes = [...field.querySelectorAll("[data-node]")];
    const panel = document.querySelector(".guide-detail");
    const swap = document.getElementById("swap-guide");
    const byID = new Map(nodes.map(n=>[n.dataset.node,n]));
    const parents = el=>el.dataset.parents.split(" ").filter(Boolean);
    const children = el => nodes.filter(b => parents(b).includes(el.dataset.node)).map(b => b.dataset.node);
    const trace = document.getElementById("trace-chain");
    const workbench = document.getElementById("open-workbench");
    const counts = panel.querySelector(".guide-counts");
    const reach = (node, adjacent) => {
      const seen = new Set(adjacent(node));
      if (trace?.checked) {
        for (const id of seen) {
          for (const next of adjacent(byID.get(id))) seen.add(next);
        }
      }
      return seen;
    };
    let upstream, downstream;
    const graph = element(field,"svg",{"aria-hidden":"true"});
    const defs = element(graph, "defs", {});
    // The path ends just inside the base of a fixed-size head. Highlighting a
    // dependency changes its stroke weight without moving or stretching its tip.
    const headLength = 7;
    const tipGap = 4;
    for (const color of ["quiet", "lit"]) {
      const marker = element(defs, "marker", {
        id:color, viewBox:"0 0 8 8", refX:1, refY:4,
        markerWidth:8, markerHeight:8, markerUnits:"userSpaceOnUse", orient:"auto"
      });
      element(marker, "path", {
        d:"M0 .5L8 4 0 7.5Z", fill:color==="lit"?"var(--accent)":"var(--border-control)"
      });
    }
    const lines = element(graph, "g", {fill:"none"});
    let current;
    const draw = () => {
      lines.replaceChildren();
      if (!field.classList.contains("is-graph")) return;
      const origin = graph.getBoundingClientRect();
      const boxes = new Map(nodes.map(n => {
        const rect = n.getBoundingClientRect();
        const left = rect.left - origin.left, top = rect.top - origin.top;
        return [n.dataset.node, {
          left, right:left + rect.width, bottom:top + rect.height,
          cx:left + rect.width / 2, cy:top + rect.height / 2
        }];
      }));
      for (const n of nodes) for (const id of parents(n)) {
        const target = n.dataset.node;
        const from = boxes.get(id), to = boxes.get(target);
        const lit = byID.get(id) === current || n === current ||
          (trace?.checked && (upstream.has(target) || downstream.has(id)));
        const end = to.left - tipGap - headLength;
        const direction = Math.sign(to.cy - from.cy);
        let d;
        if (target === "C10" && id !== "C04") {
          // Route the two long dependencies below C04 on distinct lanes.
          const lane = to.cy + (id === "C01" ? 22 : 8);
          d = `M${from.cx} ${from.bottom}V${lane-9}q0 9 9 9H${end}`;
        } else if (!direction) {
          d = `M${from.right} ${from.cy}H${end}`;
        } else {
          // Separate branches at both ends and leave a straight shank before
          // every arrowhead, even at the narrowest desktop grid width.
          const startY = from.cy + 16 * direction;
          const endY = to.cy - (parents(n).length > 1 ? 16 * direction : 0);
          const bend = (from.right + end - 3) / 2;
          const r = Math.min(8, bend - from.right, Math.abs(endY - startY) / 2);
          d = `M${from.right} ${startY}H${bend-r}` +
              `Q${bend} ${startY} ${bend} ${startY + direction*r}` +
              `V${endY - direction*r}Q${bend} ${endY} ${bend+r} ${endY}H${end}`;
        }
        element(lines, "path", {
          d, stroke:lit?"var(--accent)":"var(--border-control)",
          "stroke-width":lit?1.7:1.2, "marker-end":lit?"url(#lit)":"url(#quiet)"
        });
      }
    };
    const select=(n)=>{
      current=n;
      const cid=n.dataset.node;
      upstream = reach(n, parents);
      downstream = reach(n, children);
      for (const b of nodes) {
        b.setAttribute("aria-pressed", String(b === n));
        b.classList.toggle("on-path", Boolean(trace?.checked &&
          (upstream.has(b.dataset.node) || downstream.has(b.dataset.node))));
      }
      if (workbench) {
        const url = new URL(n.href);
        url.searchParams.set("claim", cid);
        url.hash = "map";
        workbench.href = url.href;
      }
      if (counts) {
        counts.textContent = n.dataset.checks + " · View evidence →";
        counts.dataset.forClaim = cid;
      }
      panel.querySelector(".eyeline").textContent=cid+" · "+n.dataset.label;
      panel.querySelector("h3").textContent=n.dataset.title || n.lastChild.textContent;
      panel.querySelector("p").textContent=n.dataset.summary;
      const more=panel.querySelector(".ink-link");
      more.href=n.href;
      more.textContent="Inspect "+cid+" →";
      const links=panel.querySelector(".related");
      links.replaceChildren();
      for(const [name,ids] of [[trace?.checked?"Upstream":"Depends on",upstream],[trace?.checked?"Downstream":"Used by",downstream]]) {
        if(!ids.size)continue;
        const row=document.createElement("div");
        row.append(name+" ");
        for(const id of ids) {
          const b=document.createElement("button");
          b.type="button";
          b.textContent=id;
          b.title=byID.get(id).dataset.title || byID.get(id).lastChild.textContent;
          b.setAttribute("aria-label", id + " · " + b.title);
          b.addEventListener("click",()=>{select(byID.get(id));more.focus({preventScroll:true});});
          row.append(b);
        }
        links.append(row);
      }
      draw();
    };
    const narrow=matchMedia("(max-width: 940px)");
    for (const n of nodes) {
      n.setAttribute("role","button");
      n.addEventListener("click",ev=>{
        if(ev.ctrlKey||ev.metaKey||ev.shiftKey)return;
        ev.preventDefault();
        select(n);
        if(narrow.matches)panel.scrollIntoView({block:"nearest"});
      });
      n.addEventListener("keydown",ev=>{if(ev.key===" "){ev.preventDefault(); n.click();}});
    }
    let list=false;
    const layout=()=>{
      swap.hidden=narrow.matches;
      field.classList.toggle("is-graph",!narrow.matches&&!list);
      swap.textContent=list?"Map view":"List view";
      draw();
    };
    swap.addEventListener("click",()=>{list=!list;layout();});
    narrow.addEventListener("change",layout);
    panel.hidden=false;
    if (trace) {
      trace.parentElement.hidden = false;
      trace.addEventListener("change", () => select(current));
      counts.addEventListener("click", ev => {
        if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
        const search = document.getElementById("audit-search");
        document.getElementById("audit-scope").value = "";
        search.value = counts.dataset.forClaim;
        search.dispatchEvent(new Event("input"));
      });
    }
    const initial = trace && new URLSearchParams(location.search).get("claim");
    select(byID.get(initial) || byID.get("C07") || nodes[0]);
    layout();
    new ResizeObserver(draw).observe(field);
  }
  const field=document.querySelector(".guide-field");
  if(field) initGuide(field);
})();

(() => {
  const controls = document.querySelector(".audit-controls");
  const showLinkedDetails = () => {
    const panel = document.getElementById(location.hash.slice(1));
    if(panel?.matches("details.version-panel, details.sum-demo")) panel.open=true;
  };
  showLinkedDetails();
  window.addEventListener("hashchange",showLinkedDetails);
  if(!controls) return;
  const search = document.getElementById("audit-search");
  const type = document.getElementById("audit-scope");
  const results = document.getElementById("audit-results");
  const rows = Array.from(document.querySelectorAll("#audit-list article"));
  const more = document.getElementById("more-audits");
  const limit=4;
  let expanded=false;
  const update=()=>{
    const query = search.value.toLowerCase().trim();
    let n=0;
    for(const row of rows){
      const hit=(!type.value||row.dataset.scope===type.value)&&row.textContent.toLowerCase().includes(query);
      if(hit)n++;
      row.hidden=!hit||(!expanded && n>limit);
    }
    more.hidden=n<=limit;
    more.textContent=expanded?"Show fewer audits":`Show all ${n} audits`;
    more.setAttribute("aria-expanded",String(expanded));
    results.value=n?`Showing ${expanded?n:Math.min(n,limit)} of ${n}`:"No matches. Try another claim or topic.";
  };
  const visit=()=>{
    const row=rows.find(row=>"#"+row.id===location.hash);
    if(!row)return;
    search.value=type.value="";
    expanded=true;
    update();
    row.scrollIntoView({block:"start",behavior:"instant"});
  };
  controls.hidden=false;
  more.addEventListener("click",()=>{
    expanded=!expanded;
    update();
    if(!expanded) controls.scrollIntoView({block:"start"});
    else rows.filter(row=>!row.hidden)[limit]?.querySelector("a")?.focus({preventScroll:true});
  });
  for(const control of [search,type])control.addEventListener("input",()=>{expanded=false;update();});
  window.addEventListener("hashchange",visit);
  update();
  visit();
})();
