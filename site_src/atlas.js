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
