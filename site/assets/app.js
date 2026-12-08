/* flyalign site: renders the claims, the response explorer and the small charts from window.FLYALIGN_DATA
   (data/site_data.js, generated from results/ by site/build/build_site_data.py).  No libraries, no network. */
(function () {
  "use strict";
  const D = window.FLYALIGN_DATA;
  const NS = "http://www.w3.org/2000/svg";
  const $ = (id) => document.getElementById(id);
  const el = (tag, attrs, parent, text) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  };
  const fmt = (v, d = 2) => (v === null || v === undefined || Number.isNaN(v) ? "undefined" : v.toFixed(d));
  const SERIES = [
    { key: "alike", field: "source_hz", score: "assume_alike", med: "r0_anatomical", label: "Assume matched types respond alike", short: "Assume alike", shape: "circle" },
    { key: "wiring", field: "wiring_model_hz", score: "wiring_model", med: "W_diff", label: "Reduction plus source activity (W-diff)", short: "W-diff", shape: "diamond" },
    { key: "stim", field: "stimulus_only_hz", score: "stimulus_only", med: "S_forward", label: "Cell-type reduction (stimulus and target wiring)", short: "Reduction", shape: "square" },
  ];
  const shown = { alike: true, wiring: true, stim: true };

  function marker(g, shape, x, y, cls, size = 5, extra = {}) {
    const a = Object.assign({ class: cls }, extra);
    if (shape === "circle") return el("circle", Object.assign(a, { cx: x, cy: y, r: size }), g);
    if (shape === "square") return el("rect", Object.assign(a, { x: x - size * 0.85, y: y - size * 0.85, width: size * 1.7, height: size * 1.7, rx: 1.5 }), g);
    if (shape === "diamond") { const s = size * 1.25; return el("path", Object.assign(a, { d: `M${x} ${y - s}L${x + s} ${y}L${x} ${y + s}L${x - s} ${y}Z` }), g); }
    if (shape === "ring") return el("circle", Object.assign(a, { cx: x, cy: y, r: size, fill: "none" }), g);
  }
  function legendIcon(shape, cls) {
    const s = el("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" });
    if (shape === "ring") el("circle", { cx: 8, cy: 8, r: 5.5, class: "target", fill: "none" }, s);
    else marker(s, shape, 8, 8, cls, 5);
    return s;
  }
  const ticks = (lo, hi, n) => { const step = niceStep((hi - lo) / n); const out = []; for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(6)); return out; };
  function niceStep(x) { const p = Math.pow(10, Math.floor(Math.log10(x))); const f = x / p; return (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * p; }

  /* ---- tooltip ---- */
  const tip = $("tip");
  function showTip(evt, html) {
    tip.innerHTML = html; tip.style.display = "block";
    const r = evt.target.getBoundingClientRect ? evt.target.getBoundingClientRect() : { left: 0, top: 0 };
    const x = evt.clientX !== undefined && evt.clientX ? evt.clientX : r.left + 40, y = evt.clientY ? evt.clientY : r.top;
    tip.style.left = Math.min(x + 14, window.innerWidth - 300) + "px"; tip.style.top = y + 14 + "px";
  }
  const hideTip = () => { tip.style.display = "none"; };

  /* ---- text blocks ---- */
  function renderText() {
    const c = D.claims;
    if (c.status && /PLACEHOLDER/.test(c.status)) {
      const p = $("pending"); p.hidden = false;
      p.textContent = "These headline numbers are provisional. The paper is being revised after peer review, and this list will be regenerated from the revised result files.";
    }
    const ul = $("claims"); ul.textContent = "";
    for (const k of c.claims) {
      const li = document.createElement("li"); li.textContent = k.text;
      if (k.pending) { li.classList.add("tbd"); li.title = k.pending; }
      ul.appendChild(li);
    }
    const lim = $("limits-list"); lim.textContent = "";
    for (const t of c.limits) { const li = document.createElement("li"); li.textContent = t; lim.appendChild(li); }
    for (const s of document.querySelectorAll("[data-fact]")) s.textContent = D.facts[s.dataset.fact];
    const sl = D.qc.side_labels, mc = D.qc.match_confidence;
    for (const s of document.querySelectorAll('[data-q="side"]'))
      s.textContent = `${sl.n_flipped.toLocaleString("en")} of ${sl.n_types_judged.toLocaleString("en")} judged cell types, ${sl.flipped_by_prefix.AN} of them ascending neurons`;
    for (const s of document.querySelectorAll('[data-q="match"]'))
      s.textContent = `between FlyWire and the male CNS, ${mc.n_high_confidence.toLocaleString("en")} of ${mc.n_types_eligible.toLocaleString("en")} eligible types were graded high confidence`;
  }

  /* ---- ommatidia field in the hero ---- */
  function renderOmmatidia() {
    const svg = $("ommatidia"); if (!svg) return;
    const r = 10, dx = r * 2, dy = r * Math.sqrt(3);
    let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let row = 0, y = 0; y < 410; row++, y += dy) {
      for (let x = (row % 2) * r; x < 410; x += dx) {
        const d = Math.hypot(x - 200, y - 200);
        const c = el("circle", { cx: x, cy: y, r: r - 1.2, class: "o" }, svg);
        if (rnd() < Math.max(0, 0.55 - d / 420)) c.classList.add("lit");
      }
    }
  }

  /* ---- response explorer ---- */
  const R = D.responses;
  let dirI = 0, chanI = 0, timer = null;
  const dirSel = $("dir"), chanSel = $("chan");

  function stimuli() { return R.directions[dirI].stimuli; }
  function initExplorer() {
    if (!R) { $("explore").querySelector(".chartbox").innerHTML = '<p class="note">The per-cell-type data (data/responses.json) have not been generated. Run site/build/extract_responses.py where the connectome files are available.</p>'; return; }
    R.directions.forEach((d, i) => dirSel.add(new Option(`the ${d.target} from ${d.source}, ${d.side} side stimulated`, i)));
    const leg = $("legend");
    const li0 = document.createElement("li"); li0.append(legendIcon("ring"), document.createTextNode("Target's simulated response")); leg.appendChild(li0);
    for (const s of SERIES) {
      const li = document.createElement("li"); const b = document.createElement("button");
      b.type = "button"; b.setAttribute("aria-pressed", "true"); b.append(legendIcon(s.shape, s.key), document.createTextNode(s.label));
      b.addEventListener("click", () => { shown[s.key] = !shown[s.key]; b.setAttribute("aria-pressed", String(shown[s.key])); draw(); });
      li.appendChild(b); leg.appendChild(li);
    }
    const q = new URLSearchParams(location.search);
    if (q.has("dir")) dirI = Math.max(0, Math.min(R.directions.length - 1, +q.get("dir") || 0));
    dirSel.value = dirI; fillChannels();
    if (q.has("chan")) { const k = stimuli().findIndex((s) => s.channel === q.get("chan")); if (k >= 0) chanI = k; }
    chanSel.value = chanI;
    dirSel.addEventListener("change", () => { stop(); dirI = +dirSel.value; const c = stimuli()[chanI] ? stimuli()[chanI].channel : null; fillChannels(); const k = stimuli().findIndex((s) => s.channel === c); chanI = k >= 0 ? k : 0; chanSel.value = chanI; draw(); drawSummary(); });
    chanSel.addEventListener("change", () => { stop(); chanI = +chanSel.value; draw(); });
    $("prev").addEventListener("click", () => { stop(); step(-1); });
    $("next").addEventListener("click", () => { stop(); step(1); });
    $("play").addEventListener("click", () => (timer ? stop() : play()));
    draw();
    if (q.get("play") === "1" && !matchMedia("(prefers-reduced-motion: reduce)").matches) play(+(q.get("ms") || 2600));
  }
  function fillChannels() {
    chanSel.textContent = "";
    stimuli().forEach((s, i) => { const cc = R.channels[s.channel] ? R.channels[s.channel].cell_class : ""; chanSel.add(new Option(`${s.channel} (${cc}, ${s.rate_hz} Hz)`, i)); });
  }
  function step(k) { chanI = (chanI + k + stimuli().length) % stimuli().length; chanSel.value = chanI; draw(); }
  function play(ms = 2600) { $("play").setAttribute("aria-pressed", "true"); $("play").textContent = "Pause"; timer = setInterval(() => step(1), ms); }
  function stop() { if (timer) clearInterval(timer); timer = null; $("play").setAttribute("aria-pressed", "false"); $("play").textContent = "Play"; }

  function draw() {
    const dir = R.directions[dirI], s = stimuli()[chanI], svg = $("resp");
    [...svg.childNodes].forEach((n) => { if (n.nodeName !== "title") svg.removeChild(n); });
    const note = $("resp-note");
    if (s.excluded) {
      svg.setAttribute("viewBox", "0 0 720 60"); el("text", { x: 0, y: 30, class: "muted" }, svg, `Not analysed: ${s.excluded}.`);
      note.textContent = ""; drawScores(dir, null); $("resp-table").textContent = ""; return;
    }
    const rows = s.units.map((u, i) => { const [t, side] = u.split("|"); return { t, side: side === "stim" ? "stimulated side" : "other side",
      target: s.target_hz[i], source_hz: s.source_hz[i], wiring_model_hz: s.wiring_model_hz[i], stimulus_only_hz: s.stimulus_only_hz[i] }; })
      .sort((a, b) => b.target - a.target || b.wiring_model_hz - a.wiring_model_hz);
    const W = Math.max(320, svg.clientWidth || 720), L = W < 560 ? Math.round(W * 0.4) : Math.min(196, Math.round(W * 0.36)), Rr = W - 14, top = 46, rh = 24, H = top + rows.length * rh + 12;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    let vmax = 1; for (const r of rows) { vmax = Math.max(vmax, r.target); for (const se of SERIES) if (shown[se.key]) vmax = Math.max(vmax, r[se.field]); }
    const tk = ticks(0, vmax * 1.04, 5), xmax = tk[tk.length - 1] < vmax ? tk[tk.length - 1] + (tk[1] - tk[0]) : tk[tk.length - 1];
    const X = (v) => L + (v / xmax) * (Rr - L);
    for (const v of ticks(0, xmax, 5)) { el("line", { x1: X(v), x2: X(v), y1: top - 6, y2: H - 8, class: "grid" }, svg); el("text", { x: X(v), y: top - 12, "text-anchor": "middle", class: "muted" }, svg, String(v)); }
    el("text", { x: Rr, y: 12, "text-anchor": "end", class: "muted" }, svg, "spikes per second, per neuron");
    rows.forEach((r, i) => {
      const y = top + i * rh + rh / 2;
      const g = el("g", { class: "row", tabindex: 0, role: "listitem" }, svg);
      el("rect", { x: 0, y: y - rh / 2, width: W, height: rh, class: "band" }, g);
      const narrow = W < 560;
      el("text", { x: 0, y: y + 4, "font-size": narrow ? 12 : 13 }, g, narrow && r.side !== "stimulated side" ? `${r.t} (other)` : r.t);
      if (!narrow) el("text", { x: L - 10, y: y + 4, "text-anchor": "end", class: "muted", "font-size": 11 }, g, r.side === "stimulated side" ? "stim. side" : "other side");
      if (shown.wiring) el("line", { x1: X(r.wiring_model_hz), x2: X(r.target), y1: y, y2: y, class: "err" }, g);
      for (const se of SERIES) if (shown[se.key]) marker(g, se.shape, X(r[se.field]), y, se.key, 4.6, { stroke: "var(--wing)", "stroke-width": 1.5 });
      marker(g, "ring", X(r.target), y, "target", 6.5);
      const html = `<strong>${r.t}</strong>, ${r.side}<br>${dir.target} simulated: ${fmt(r.target, 1)} Hz<br>` +
        SERIES.map((se) => `${se.label}: ${fmt(r[se.field], 1)} Hz`).join("<br>");
      g.setAttribute("aria-label", html.replace(/<br>/g, "; ").replace(/<[^>]+>/g, ""));
      g.addEventListener("mousemove", (e) => showTip(e, html)); g.addEventListener("mouseleave", hideTip);
      g.addEventListener("focus", (e) => showTip(e, html)); g.addEventListener("blur", hideTip);
    });
    note.textContent = `${s.channel}, ${s.rate_hz} Hz per sensory neuron, ${dir.side} side. Showing the ${rows.length} most active of ${s.n_active_units} responding cell-type units` +
      ` (${dir.n_units.toLocaleString("en")} units analysed in this direction). Channel held out of fitting: fold ${s.fold}.`;
    drawScores(dir, s); drawTable(dir, rows);
  }

  function drawScores(dir, s) {
    const svg = $("score"); [...svg.childNodes].forEach((n) => { if (n.nodeName !== "title") svg.removeChild(n); });
    const W = Math.max(240, svg.clientWidth || 300), L = 8, Rr = W - 52, top = 26, rh = 46, H = top + SERIES.length * rh + 14;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const vals = s ? SERIES.map((se) => s.scores[se.score]).filter((v) => v !== null) : [];
    const lo = Math.min(0, ...vals.map((v) => Math.floor(v * 5) / 5)), X = (v) => L + ((v - lo) / (1 - lo)) * (Rr - L);
    for (const v of ticks(lo, 1, 4)) { el("line", { x1: X(v), x2: X(v), y1: top - 4, y2: H - 10, class: "grid" }, svg); el("text", { x: X(v), y: top - 10, "text-anchor": "middle", class: "muted" }, svg, v.toFixed(1)); }
    if (s && s.scores.trial_to_trial !== null) {
      el("line", { x1: X(s.scores.trial_to_trial), x2: X(s.scores.trial_to_trial), y1: top, y2: H - 12, class: "ceil" }, svg);
    }
    SERIES.forEach((se, i) => {
      const y = top + i * rh + 26;
      el("text", { x: L, y: y - 12, "font-size": 12 }, svg, se.short);
      marker(svg, se.shape, X(dir.medians[se.med]), y, se.key, 5, { "fill-opacity": 0.28 });
      const v = s ? s.scores[se.score] : null;
      if (v !== null && v !== undefined) marker(svg, se.shape, X(v), y, se.key, 5.5, { stroke: "var(--wing)", "stroke-width": 1.5 });
      el("text", { x: W, y: y + 4, "text-anchor": "end", "font-weight": 600 }, svg, v === null || v === undefined ? "n/a" : v.toFixed(2));
    });
    if (s && s.scores.trial_to_trial !== null) el("text", { x: X(s.scores.trial_to_trial) - 4, y: H - 1, "text-anchor": "end", class: "muted", "font-size": 10.5 }, svg, `repeat runs ${s.scores.trial_to_trial.toFixed(2)}`);
  }

  function drawTable(dir, rows) {
    const t = document.createElement("table");
    t.innerHTML = `<caption class="note">Rates in Hz; ${dir.target} simulated response and three predictions of it.</caption><thead><tr><th>Cell type</th><th>Side</th><th>${dir.target} simulated</th>` +
      SERIES.map((s) => `<th>${s.label}</th>`).join("") + "</tr></thead>";
    const tb = document.createElement("tbody");
    for (const r of rows) { const tr = document.createElement("tr"); tr.innerHTML = `<td>${r.t}</td><td>${r.side}</td><td>${fmt(r.target, 1)}</td>` + SERIES.map((s) => `<td>${fmt(r[s.field], 1)}</td>`).join(""); tb.appendChild(tr); }
    t.appendChild(tb); const box = $("resp-table"); box.textContent = ""; box.appendChild(t);
  }

  /* ---- all four directions ---- */
  function drawSummary() {
    const svg = $("summary-chart"); [...svg.childNodes].forEach((n) => { if (n.nodeName !== "title") svg.removeChild(n); });
    const dirs = D.scores.directions, W = Math.max(320, svg.clientWidth || 720), L = Math.min(250, Math.round(W * 0.42)), Rr = W - 20, top = 30, rh = 34, H = top + dirs.length * rh + 10;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const lo = 0.5, X = (v) => L + ((v - lo) / (1 - lo)) * (Rr - L);
    for (const v of ticks(lo, 1, 5)) { el("line", { x1: X(v), x2: X(v), y1: top - 4, y2: H - 6, class: "grid" }, svg); el("text", { x: X(v), y: top - 10, "text-anchor": "middle", class: "muted" }, svg, v.toFixed(1)); }
    const key = { alike: "assume_alike", wiring: "wiring_model", stim: "stimulus_only" };
    dirs.forEach((d, i) => {
      const y = top + i * rh + rh / 2, cur = R && R.directions[dirI] && R.directions[dirI].source === d.source && R.directions[dirI].side === d.side;
      el("text", { x: 0, y: y + 4, "font-weight": cur ? 700 : 400 }, svg, `${d.source} → ${d.target}, ${d.side}`);
      el("line", { x1: X(d.ceiling), x2: X(d.ceiling), y1: y - 9, y2: y + 9, class: "ceil" }, svg);
      if (d.within_target != null) el("rect", { x: X(d.within_target) - 6, y: y - 6, width: 12, height: 12, rx: 1.5, fill: "none", class: "within" }, svg);
      for (const se of SERIES) marker(svg, se.shape, X(d.predictors[key[se.key]]), y, se.key, 5, { stroke: "var(--wing)", "stroke-width": 1.5 });
    });
    const span = (v) => { const a = Math.min(...v).toFixed(2), b = Math.max(...v).toFixed(2); return a === b ? a : `${a} to ${b}`; };
    const rng = (k) => span(dirs.map((d) => d.predictors[k]));
    $("sum-note").textContent = `Medians over test stimuli of channels not used for fitting (${D.scores.directions.map((d) => d.n_units.toLocaleString("en")).join(", ")} units). ` +
      `Assume alike ${rng("assume_alike")}; cell-type reduction ${rng("stimulus_only")}; W-diff ${rng("wiring_model")}; ` +
      `the same reduction fitted on the target itself (hollow square) ${span(dirs.map((d) => d.within_target))}; ` +
      `repeat runs of the target (tick) ${span(dirs.map((d) => d.ceiling))}. Source: ${D.scores.source}.`;
  }

  /* ---- synapse detector ---- */
  function drawDetector() {
    const svg = $("det"), det = D.detector, W = Math.max(300, svg.clientWidth || 420), L = Math.min(170, Math.round(W * 0.42)), Rr = W - 16, top = 30, rh = 30;
    [...svg.childNodes].forEach((n) => { if (n.nodeName !== "title") svg.removeChild(n); }); $("det-legend").textContent = "";
    const rows = []; for (const s of det.sides) for (const k of ["detector_uncalibrated", "detector_calibrated", "proofreading"]) rows.push({ side: s.side, k, v: s[k] });
    const H = top + rows.length * rh + 24; svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const lo = 0.5, X = (v) => L + ((v - lo) / (1 - lo)) * (Rr - L);
    for (const v of ticks(lo, 1, 5)) { el("line", { x1: X(v), x2: X(v), y1: top - 4, y2: H - 20, class: "grid" }, svg); el("text", { x: X(v), y: top - 10, "text-anchor": "middle", class: "muted" }, svg, v.toFixed(1)); }
    const name = { detector_uncalibrated: "Detector, not calibrated", detector_calibrated: "Detector, calibrated", proofreading: "Proofreading stage" };
    rows.forEach((r, i) => {
      const y = top + i * rh + rh / 2 + (r.side === "right" ? 14 : 0);
      if (i % 3 === 0) el("text", { x: 0, y: y - 16, class: "muted", "font-size": 11 }, svg, `${r.side} side stimulated`);
      const g = el("g", { tabindex: 0 }, svg);
      el("text", { x: 0, y: y + 4 }, g, name[r.k]);
      el("line", { x1: X(r.v.ceiling), x2: X(r.v.ceiling), y1: y - 8, y2: y + 8, class: "ceil" }, g);
      el("line", { x1: X(r.v.other_connectome), x2: X(r.v.pair), y1: y, y2: y, class: "grid", "stroke-width": 2 }, g);
      el("circle", { cx: X(r.v.other_connectome), cy: y, r: 5.5, fill: "none", stroke: "var(--eye)", "stroke-width": 2 }, g);
      el("circle", { cx: X(r.v.pair), cy: y, r: 5.5, fill: "var(--vein)", stroke: "var(--wing)", "stroke-width": 1.5 }, g);
      const html = `<strong>${r.v.label}</strong>, ${r.side} side<br>two builds agree: ${fmt(r.v.pair, 3)}<br>male CNS vs the same build: ${fmt(r.v.other_connectome, 3)}<br>repeat runs: ${fmt(r.v.ceiling, 3)}`;
      g.setAttribute("aria-label", html.replace(/<br>/g, "; ").replace(/<[^>]+>/g, ""));
      g.addEventListener("mousemove", (e) => showTip(e, html)); g.addEventListener("mouseleave", hideTip); g.addEventListener("focus", (e) => showTip(e, html)); g.addEventListener("blur", hideTip);
    });
    const leg = $("det-legend");
    const add = (svgIcon, t) => { const li = document.createElement("li"); li.append(svgIcon, document.createTextNode(t)); leg.appendChild(li); };
    const i1 = el("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" }); el("circle", { cx: 8, cy: 8, r: 5.5, fill: "var(--vein)" }, i1);
    const i2 = el("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" }); el("circle", { cx: 8, cy: 8, r: 5, fill: "none", stroke: "var(--eye)", "stroke-width": 2 }, i2);
    const i3 = el("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" }); el("line", { x1: 8, x2: 8, y1: 2, y2: 14, class: "ceil" }, i3);
    add(i1, "Two builds of the same neurons"); add(i2, "Male CNS against the same build"); add(i3, "Repeat runs");
    $("det-note").textContent = `Median correlation across cell types between simulated responses, no correction. Calibration scales: Princeton build ${det.scales.princeton_build.toFixed(4)}, male CNS ${det.scales.male_cns.toFixed(4)}. Source: ${det.source}.`;
  }

  if (!D) { document.body.insertAdjacentHTML("afterbegin", '<p class="pending">data/site_data.js is missing: run site/build/build_site_data.py.</p>'); return; }
  renderText(); renderOmmatidia(); initExplorer(); drawSummary(); drawDetector();
  let rt = null, lastW = innerWidth;
  addEventListener("resize", () => { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rt); rt = setTimeout(() => { if (R) draw(); drawSummary(); drawDetector(); }, 150); });
})();
