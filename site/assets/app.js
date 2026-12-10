/* flyalign site: renders the live scatter, the findings figures, the detector mixer, the response explorer and the command builder from window.FLYALIGN_DATA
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
    { key: "alike", field: "source_hz", score: "assume_alike", med: "r0_anatomical", label: "Copy the source's rates", short: "Copy source", shape: "circle" },
    { key: "wiring", field: "wiring_model_hz", score: "wiring_model", med: "W_diff", label: "Reduction + source activity (W-diff)", short: "W-diff", shape: "diamond" },
    { key: "stim", field: "stimulus_only_hz", score: "stimulus_only", med: "S_forward", label: "Reduction (stimulus + target wiring)", short: "Reduction", shape: "square" },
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

  /* ---- shared helpers for the interactive figures ---- */
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const r2 = (v) => fmt(v, 2), r3 = (v) => fmt(v, 3);
  const span = (vals, d = 3) => { const a = Math.min(...vals).toFixed(d), b = Math.max(...vals).toFixed(d); return a === b ? a : `${a} to ${b}`; };
  const sspan = (vals, d = 3) => { const s = (v) => (+v.toFixed(d) === 0 ? (0).toFixed(d) : (v > 0 ? "+" : "−") + Math.abs(v).toFixed(d)); const a = Math.min(...vals), b = Math.max(...vals); return a.toFixed(d) === b.toFixed(d) ? s(a) : `${s(a)} to ${s(b)}`; };
  const clear = (svg) => [...svg.childNodes].forEach((n) => { if (n.nodeName !== "title" && n.nodeName !== "desc") svg.removeChild(n); });
  const move = (g, x, y) => { g.style.transform = `translate(${x}px, ${y}px)`; };
  const h = (tag, attrs = {}, kids = []) => { const e = document.createElement(tag); for (const k in attrs) { if (k === "text") e.textContent = attrs[k]; else e.setAttribute(k, attrs[k]); } for (const c of [].concat(kids)) if (c) e.append(c); return e; };

  /* a row of mutually exclusive switches; returns a setter */
  function seg(box, label, options, current, onChange) {
    const id = "seg" + Math.random().toString(36).slice(2, 8);
    const wrap = h("div", { class: "field" }, [h("span", { id, text: label })]);
    const g = h("div", { class: "seg", role: "group", "aria-labelledby": id });
    const btns = options.map((o) => {
      const b = h("button", { type: "button", "aria-pressed": String(o.value === current) });
      if (o.icon) b.append(o.icon()); b.append(document.createTextNode(o.label));
      b.addEventListener("click", () => { set(o.value); onChange(o.value); }); g.append(b); return b;
    });
    const set = (v) => options.forEach((o, i) => btns[i].setAttribute("aria-pressed", String(o.value === v)));
    wrap.append(g); box.append(wrap); return set;
  }
  const icon = (shape, cls) => () => legendIcon(shape, cls);
  const the = (b) => (b === "male CNS" ? "the male CNS" : b);
  const dirLabel = (d) => `${d.source} → ${d.target}, ${d.side}`;

  /* four directions on a shared 0..1 axis; static references, moving marks */
  function strip(box, { lo = 0.5, hi = 1, rows, label = dirLabel, right = null }) {
    const svg = el("svg", { class: "chart", role: "img" }, box);
    const W = Math.max(300, box.clientWidth || 520), narrow = W < 460, L = narrow ? 0 : Math.min(210, Math.round(W * 0.38)), Rr = W - (right ? 82 : 12);
    const rh = narrow ? 50 : 38, top = 26, H = top + rows.length * rh + 6;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const X = (v) => (narrow ? 8 : L) + ((Math.max(lo, Math.min(hi, v)) - lo) / (hi - lo)) * (Rr - (narrow ? 8 : L));
    for (const v of ticks(lo, hi, 5)) { el("line", { x1: X(v), x2: X(v), y1: top - 4, y2: H - 4, class: "grid" }, svg); el("text", { x: X(v), y: top - 10, "text-anchor": "middle", class: "muted", "font-size": 11.5 }, svg, v.toFixed(1)); }
    const Y = rows.map((_, i) => top + i * rh + (narrow ? rh - 16 : rh / 2));
    const rightText = [];
    rows.forEach((d, i) => {
      if (narrow) el("text", { x: 0, y: Y[i] - 15, "font-size": 12 }, svg, label(d));
      else el("text", { x: 0, y: Y[i] + 4 }, svg, label(d));
      if (right) rightText.push(el("text", { x: W, y: Y[i] + 4, "text-anchor": "end", class: "muted", "font-size": 12 }, svg, ""));
    });
    const mark = (shape, cls, size = 6, extra = {}) => rows.map((_, i) => { const g = el("g", { class: "mv" }, svg); marker(g, shape, 0, 0, cls, size, Object.assign({ stroke: "var(--wing)", "stroke-width": 1.5 }, extra)); move(g, X(lo), Y[i]); return g; });
    const tick = (vals, cls = "ceil") => vals.forEach((v, i) => { if (v != null) el("line", { x1: X(v), x2: X(v), y1: Y[i] - 9, y2: Y[i] + 9, class: cls }, svg); });
    return { svg, X, Y, mark, tick, rightText, place: (gs, vals) => gs.forEach((g, i) => move(g, X(vals[i]), Y[i])) };
  }
  function keyList(box, items) {
    const ul = h("ul", { class: "legend" });
    for (const [shape, cls, text] of items) {
      let ic; if (shape === "tick") { ic = el("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" }); el("line", { x1: 8, x2: 8, y1: 2, y2: 14, class: "ceil" }, ic); }
      else if (shape === "dot") { ic = el("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" }); el("circle", { cx: 8, cy: 8, r: 5.5, fill: "var(--ink)" }, ic); }
      else if (shape === "maleref") { ic = el("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" }); el("circle", { cx: 8, cy: 8, r: 5, class: "maleref" }, ic); }
      else ic = legendIcon(shape, cls);
      ul.append(h("li", {}, [ic, document.createTextNode(text)]));
    }
    box.append(ul);
  }

  /* ---- hero: predicted against simulated, one dot per cell type ---- */
  const R = D.responses;
  const PRED = [
    { value: "alike", label: "Copy source", field: "source_hz", score: "assume_alike", med: "r0_anatomical", cls: "alike", shape: "circle" },
    { value: "stim", label: "Reduction", field: "stimulus_only_hz", score: "stimulus_only", med: "S_forward", cls: "stim", shape: "square" },
    { value: "wiring", label: "W-diff", field: "wiring_model_hz", score: "wiring_model", med: "W_diff", cls: "wiring", shape: "diamond" },
  ];
  const H0 = { dir: 0, stim: 0, pred: "alike", dots: new Map(), demo: null, setPred: null };
  const heroStimuli = () => R.directions[H0.dir].stimuli.filter((s) => !s.excluded && s.scores && PRED.every((p) => s.scores[p.score] != null));
  function initHero() {
    if (!R) { $("scope").hidden = true; return; }
    const sel = $("h-dir");
    R.directions.forEach((d, i) => sel.add(new Option(`${the(d.target)} from ${the(d.source)} (${d.side} side)`, i)));
    sel.addEventListener("change", () => { stopDemo(); const c = heroStimuli()[H0.stim]?.channel; H0.dir = +sel.value; const k = heroStimuli().findIndex((s) => s.channel === c); H0.stim = k >= 0 ? k : 0; H0.dots.clear(); drawHero(); });
    H0.setPred = seg($("h-pred"), "", PRED.map((p) => ({ value: p.value, label: p.label, icon: icon(p.shape, p.cls) })), H0.pred, (v) => { stopDemo(); H0.pred = v; updateHero(); });
    $("h-pred").querySelector(".field > span").remove();
    // seg() made its own wrapper; unwrap so the group sits directly in the panel field
    const inner = $("h-pred").querySelector(".seg"); $("h-pred").replaceWith(inner); inner.id = "h-pred"; inner.setAttribute("aria-labelledby", "h-pred-label");
    $("h-prev").addEventListener("click", () => { stopDemo(); stepHero(-1); });
    $("h-next").addEventListener("click", () => { stopDemo(); stepHero(1); });
    $("h-auto").addEventListener("click", () => (H0.demo ? stopDemo() : startDemo()));
    // open on a typical stimulus: among channels that drive similar numbers of sensory neurons in both connectomes
    // (ratio 0.8 to 1.25, the count rule of the match-confidence grade), the one with the median gain of the reduction
    const dir0 = R.directions[H0.dir], cand = heroStimuli().map((s, i) => [s, i]).filter(([s]) => { const [a, b] = drivenPair(dir0, s); return a && b && b / a >= 0.8 && b / a <= 1.25; });
    const gains = (cand.length ? cand : heroStimuli().map((s, i) => [s, i])).map(([s, i]) => [s.scores.stimulus_only - s.scores.assume_alike, i]).sort((a, b) => a[0] - b[0]);
    H0.stim = gains.length ? gains[Math.floor((gains.length - 1) / 2)][1] : 0;
    drawHero();
    if (!reduced) startDemo();
  }
  const BKEY = { FlyWire: "flywire", "male CNS": "male" };
  function drivenPair(dir, s) {
    const g = (b) => (D.driven.by_brain_side[`${BKEY[b]}_${dir.side}`] || {})[`${s.channel}@${s.rate_hz}`];
    return [g(dir.source), g(dir.target)];
  }
  function stepHero(k) { const n = heroStimuli().length; H0.stim = (H0.stim + k + n) % n; drawHero(); }
  function startDemo() {
    $("h-auto").setAttribute("aria-pressed", "true"); $("h-auto").textContent = "Stop";
    let phase = 0;
    const tick = () => {
      if (phase % 2 === 0) { if (phase > 0) stepHero(1); H0.pred = "alike"; } else H0.pred = "stim";
      H0.setPred(H0.pred); updateHero(); phase++;
      H0.demo = setTimeout(tick, phase % 2 === 1 ? 1700 : 3000);
    };
    tick();
  }
  function stopDemo() { if (H0.demo) clearTimeout(H0.demo); H0.demo = null; $("h-auto").setAttribute("aria-pressed", "false"); $("h-auto").textContent = "Auto-play"; }
  function drawHero() {
    const svg = $("scatter"), dir = R.directions[H0.dir], s = heroStimuli()[H0.stim];
    clear(svg); H0.dots.clear();
    const W = Math.max(300, svg.parentNode.clientWidth || 640), H = Math.round(Math.min(Math.max(W * 0.66, 300), 520)), L = 50, B = 40, T = 12, Rr = W - 12;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    let vmax = 1; s.target_hz.forEach((v, i) => { vmax = Math.max(vmax, v, ...PRED.map((p) => s[p.field][i])); });
    const sq = (v) => Math.sqrt(Math.max(0, v) / vmax), X = (v) => L + sq(v) * (Rr - L), Y = (v) => H - B - sq(v) * (H - B - T);
    const tv = [0, 5, 20, 50, 100, 200, 300, 500].filter((v) => v <= vmax * 1.001);
    for (const v of tv) {
      el("line", { x1: X(v), x2: X(v), y1: T, y2: H - B, class: "grid" }, svg); el("text", { x: X(v), y: H - B + 16, "text-anchor": "middle", class: "muted", "font-size": 11.5 }, svg, String(v));
      el("line", { x1: L, x2: Rr, y1: Y(v), y2: Y(v), class: "grid" }, svg); el("text", { x: L - 6, y: Y(v) + 4, "text-anchor": "end", class: "muted", "font-size": 11.5 }, svg, String(v));
    }
    el("line", { x1: X(0), y1: Y(0), x2: X(vmax), y2: Y(vmax), class: "diag" }, svg);
    el("text", { x: X(vmax) - 4, y: Y(vmax) + 16, "text-anchor": "end", class: "muted", "font-size": 12 }, svg, "perfect prediction");
    el("text", { x: Rr, y: H - 4, "text-anchor": "end", class: "muted", "font-size": 12 }, svg, "predicted rate (Hz, square-root axis)");
    el("text", { x: 0, y: 0, transform: `translate(13 ${T + 2}) rotate(-90)`, "text-anchor": "end", class: "muted", "font-size": 12 }, svg, `${dir.target} simulated rate (Hz)`);
    s.units.forEach((u, i) => {
      const [t, side] = u.split("|"); const g = el("g", { class: "mv", tabindex: 0 }, svg);
      const c = el("circle", { r: 7, cx: 0, cy: 0, stroke: "var(--wing)", "stroke-width": 1.5 }, g);
      const info = () => { const p = PRED.find((q) => q.value === H0.pred); return `<strong>${t}</strong>, ${side === "stim" ? "stimulated side" : "other side"}<br>${dir.target} simulated: ${fmt(s.target_hz[i], 1)} Hz<br>${p.label}: ${fmt(s[p.field][i], 1)} Hz`; };
      g.addEventListener("mousemove", (e) => showTip(e, info())); g.addEventListener("mouseleave", hideTip); g.addEventListener("focus", (e) => showTip(e, info())); g.addEventListener("blur", hideTip);
      H0.dots.set(i, { g, c, y: Y(s.target_hz[i]), x: (f) => X(s[f][i]) });
      move(g, X(s.source_hz[i]), Y(s.target_hz[i]));
    });
    $("h-stim").textContent = `${s.channel} (${R.channels[s.channel]?.cell_class || "sensory"}), ${s.rate_hz} Hz`;
    $("h-dir").value = H0.dir;
    $("h-note").textContent = `Dots: the ${s.units.length} most active cell types for this stimulus in either connectome or prediction, on both sides of the brain. ` +
      `Horizontal: predicted rate. Vertical: the ${dir.target}'s simulated rate. The correlation is over all ${dir.n_units.toLocaleString("en")} cell-type units, not only the dots. ` +
      `This channel was not used for fitting. Two repeated runs of the ${dir.target} agree at ${r3(s.scores.trial_to_trial)}. Simulated activity, not recordings.`;
    requestAnimationFrame(updateHero);
  }
  function updateHero() {
    const dir = R.directions[H0.dir], s = heroStimuli()[H0.stim], p = PRED.find((q) => q.value === H0.pred);
    for (const d of H0.dots.values()) { d.c.setAttribute("class", p.cls); move(d.g, d.x(p.field), d.y); }
    const big = $("h-r"); big.textContent = r2(s.scores[p.score]); big.style.color = `var(--b-${p.cls})`;
    const fd = D.findings.directions.find((x) => x.source === dir.source && x.target === dir.target && x.side === dir.side);
    $("h-med").textContent = `${p.label}: median ${r2(dir.medians[p.med])} over ${fd ? `all ${fd.n_stimuli}` : "all"} held-out stimuli in this direction.`;
    $("scatter-desc").textContent = `${p.label} for ${s.channel}; match ${r2(s.scores[p.score])}.`;
    // caption: input sizes, and how many of the dots shown sit on an axis (silent in one of the two)
    const [na, nb] = drivenPair(dir, s), pv = s[p.field], tv = s.target_hz, src = p.value === "alike" ? dir.source : "the prediction";
    const offT = tv.filter((t, i) => t < 0.5 && pv[i] >= 0.5).length, offP = tv.filter((t, i) => t >= 0.5 && pv[i] < 0.5).length;
    const parts = [];
    if (na && nb) parts.push(`${s.channel} drives ${na} sensory neurons in ${dir.source} and ${nb} in the ${dir.target}.`);
    if (offT) parts.push(`${offT} of the ${tv.length} cell types shown ${offT === 1 ? "is" : "are"} active in ${src} but silent in the ${dir.target} (bottom axis).`);
    if (offP) parts.push(`${offP} ${offP === 1 ? "fires" : "fire"} in the ${dir.target} but ${offP === 1 ? "is" : "are"} silent in ${src} (left axis).`);
    if (na && nb && nb / na < 0.8) parts.push(`With ${Math.round(100 * (1 - nb / na))} % fewer input neurons, the ${dir.target} leaves more cell types below threshold.`);
    if (na && nb && nb / na > 1.25) parts.push(`With ${Math.round(100 * (nb / na - 1))} % more input neurons, the ${dir.target} drives cell types that stay silent in ${dir.source}.`);
    $("h-cnt").textContent = parts.join(" ");
  }

  /* ---- findings ---- */
  const F = D.findings, FD = F.directions;
  const FIG = {};
  function figTransfer() {
    const box = $("fig-transfer"); box.textContent = ""; FIG.transfer = FIG.transfer || { mode: "across" };
    const st = FIG.transfer, ctl = h("div", { class: "controls" }); box.append(ctl);
    const MODES = { within: ["Fitted on the target", "within"], across: ["Moved across", "across"], wrong: ["Moved, source wiring", "source_wiring"] };
    seg(ctl, "Reduction", Object.entries(MODES).map(([v, [l]]) => ({ value: v, label: l })), st.mode, (v) => { st.mode = v; upd(); });
    const s = strip(box, { rows: FD }); s.tick(FD.map((d) => d.ceiling));
    s.place(s.mark("circle", "alike", 6), FD.map((d) => d.alike));
    const m = s.mark("square", "stim", 6.5);
    const say = h("p", { class: "say", "aria-live": "polite" }); box.append(say);
    keyList(box, [["circle", "alike", "Copy source"], ["square", "stim", "Reduction"], ["tick", "", "Repeat runs of the target"]]);
    box.append(h("p", { class: "note", text: `Median over held-out stimuli (${span(FD.map((d) => d.n_stimuli), 0)} per direction). Source: results/revision/results.json.` }));
    function upd() {
      const k = MODES[st.mode][1]; s.place(m, FD.map((d) => d[k]));
      say.innerHTML = st.mode === "within" ? `Fitted on the target itself: <b>${span(FD.map((d) => d.within))}</b>`
        : st.mode === "across" ? `Fitted on the source, given the target's wiring: <b>${span(FD.map((d) => d.across))}</b>. Difference from fitting on the target: ${sspan(FD.map((d) => d.transfer_loss))}.`
        : `Given the source's own wiring: <b>${span(FD.map((d) => d.source_wiring))}</b>. Copying the source: ${span(FD.map((d) => d.alike))}.`;
    }
    requestAnimationFrame(upd);
  }
  function figThreshold() {
    const box = $("fig-threshold"); box.textContent = ""; FIG.threshold = FIG.threshold || { mode: "thr" };
    const st = FIG.threshold, ctl = h("div", { class: "controls" }); box.append(ctl);
    seg(ctl, "Transfer function", [{ value: "thr", label: "Threshold-linear" }, { value: "lin", label: "Linear" }], st.mode, (v) => { st.mode = v; upd(); });
    const s = strip(box, { rows: FD }); s.tick(FD.map((d) => d.ceiling));
    s.place(s.mark("circle", "alike", 6), FD.map((d) => d.alike));
    const m = s.mark("square", "stim", 6.5);
    const say = h("p", { class: "say", "aria-live": "polite" }); box.append(say);
    keyList(box, [["circle", "alike", "Copy source"], ["square", "stim", "Reduction, moved across"], ["tick", "", "Repeat runs"]]);
    function upd() {
      s.place(m, FD.map((d) => (st.mode === "thr" ? d.across : d.linear)));
      say.innerHTML = st.mode === "thr" ? `With the threshold: <b>${span(FD.map((d) => d.across))}</b>` : `Without it: <b>${span(FD.map((d) => d.linear))}</b>`;
    }
    requestAnimationFrame(upd);
  }
  function figDistance() {
    const box = $("fig-distance"); box.textContent = ""; FIG.distance = FIG.distance || { hop: "1" };
    const st = FIG.distance, ctl = h("div", { class: "controls" }); box.append(ctl);
    seg(ctl, "Synapses from the stimulus", ["1", "2", "3"].map((v) => ({ value: v, label: v === "1" ? "1 synapse" : `${v} synapses` })), st.hop, (v) => { st.hop = v; upd(); });
    const s = strip(box, { rows: FD, lo: -0.2, hi: 1, right: true });
    const a = s.mark("circle", "alike", 6), m = s.mark("square", "stim", 6.5);
    const say = h("p", { class: "say", "aria-live": "polite" }); box.append(say);
    keyList(box, [["circle", "alike", "Copy source"], ["square", "stim", "Reduction, moved across"]]);
    box.append(h("p", { class: "note", text: "Cell types grouped by the fewest synapses between them and the stimulated neurons in the target's wiring. Right: number of stimuli with at least 10 active cell types at that distance." }));
    function upd() {
      const v = FD.map((d) => d.distance[st.hop]);
      s.place(a, v.map((x) => x.alike)); s.place(m, v.map((x) => x.reduction));
      s.rightText.forEach((t, i) => (t.textContent = `${v[i].stimuli} stimuli`));
      say.innerHTML = `Reduction <b>${span(v.map((x) => x.reduction))}</b>. Copying the source: ${span(v.map((x) => x.alike))}.`;
    }
    requestAnimationFrame(upd);
  }
  function figWdiff() {
    const box = $("fig-wdiff"); box.textContent = ""; FIG.wdiff = FIG.wdiff || { mode: "red" };
    const st = FIG.wdiff, ctl = h("div", { class: "controls" }); box.append(ctl);
    const s = strip(box, { rows: FD }); s.tick(FD.map((d) => d.ceiling));
    s.place(s.mark("circle", "alike", 6), FD.map((d) => d.alike));
    const red = s.mark("square", "stim", 6.5), wd = s.mark("diamond", "wiring", 5.5);
    s.place(red, FD.map((d) => d.across)); s.place(wd, FD.map((d) => d.wdiff));
    seg(ctl, "Show", [{ value: "red", label: "Reduction", icon: icon("square", "stim") }, { value: "wd", label: "+ source activity (W-diff)", icon: icon("diamond", "wiring") }], st.mode, (v) => { st.mode = v; upd(); });
    const say = h("p", { class: "say", "aria-live": "polite" }); box.append(say);
    keyList(box, [["circle", "alike", "Copy source"], ["square", "stim", "Reduction"], ["diamond", "wiring", "W-diff"], ["tick", "", "Repeat runs"]]);
    function upd() {
      red.forEach((g) => g.classList.toggle("ghosted", st.mode !== "red")); wd.forEach((g) => g.classList.toggle("ghosted", st.mode !== "wd"));
      say.innerHTML = st.mode === "red" ? `Reduction alone: <b>${span(FD.map((d) => d.across))}</b>`
        : `With the source's simulated activity: <b>${span(FD.map((d) => d.wdiff))}</b>. Median difference from the reduction over channels: ${sspan(FD.map((d) => d.wdiff_minus_reduction))}.`;
    }
    upd();
  }
  function figDetector() {
    const box = $("fig-detector"); box.textContent = ""; FIG.det = FIG.det || { side: "left", w: "P", e: "B", cal: true };
    const st = FIG.det, ctl = h("div", { class: "controls" }); box.append(ctl);
    seg(ctl, "Stimulated side", [{ value: "left", label: "Left" }, { value: "right", label: "Right" }], st.side, (v) => { st.side = v; upd(); });
    const calB = h("button", { type: "button", "aria-pressed": String(st.cal) }, [document.createTextNode("Calibrate weights")]);
    calB.addEventListener("click", () => { st.cal = !st.cal; upd(); });
    ctl.append(h("div", { class: "field" }, [h("span", { text: "Weight calibration" }), calB]));
    const mx = h("div", { class: "mixer", role: "group", "aria-label": "Choose a build: synapse strengths and connections from either detector" });
    mx.append(h("span", { class: "hd" }), h("span", { class: "hd", text: "connections from Buhmann" }), h("span", { class: "hd", text: "connections from Princeton" }));
    const cells = {};
    for (const w of ["B", "P"]) {
      mx.append(h("span", { class: "rh", text: `strengths from ${w === "B" ? "Buhmann" : "Princeton"}` }));
      for (const e of ["B", "P"]) {
        const b = h("button", { type: "button" }, [h("span", { class: "v" }), h("span", { class: "k" })]);
        b.addEventListener("click", () => { st.w = w; st.e = e; upd(); }); mx.append(b); cells[w + e] = b;
      }
    }
    box.append(mx);
    const s = strip(box, { rows: [{ l: "this build" }, { l: "male CNS" }], label: (d) => d.l });
    const mb = s.mark("circle", "", 7, { fill: "var(--ink)" }), mm = s.mark("ring", "maleref", 6.5);
    const ceilLine = el("line", { class: "ceil" }, s.svg);
    const say = h("p", { class: "say", "aria-live": "polite" }); box.append(say);
    keyList(box, [["dot", "", "Agreement with the shipped model"], ["maleref", "", "Male CNS against the shipped model"], ["tick", "", "Shipped model, run twice"]]);
    const note = h("p", { class: "note" }); box.append(note);
    function val(d, k) {
      if (k === "BB") return { score: d.ceiling, share: 0, label: "the shipped model itself, run twice" };
      if (k === "PB") return { score: d.weights_only.score, share: d.weights_only.share, label: "Princeton strengths on Buhmann's connections", n: d.weights_only.n_units };
      if (k === "BP") return { score: d.edges_only.score, share: d.edges_only.share, label: "Princeton's connections with Buhmann strengths", n: d.edges_only.n_units };
      return { score: st.cal ? d.both.score : d.both.uncalibrated, share: 1, label: "the full Princeton build" };
    }
    function upd() {
      const d = F.detector.find((x) => x.side === st.side), k = st.w + st.e;
      calB.disabled = k !== "PP"; if (k !== "PP") st.cal = true; calB.setAttribute("aria-pressed", String(st.cal));
      for (const kk of ["BB", "PB", "BP", "PP"]) {
        const v = val(d, kk), b = cells[kk], q = Math.max(0, Math.min(1, (v.score - 0.7) / 0.3)), pct = q * q * 66;
        b.querySelector(".v").textContent = r3(v.score); b.querySelector(".k").textContent = kk === "BB" ? "shipped model" : kk === "PP" ? (st.cal ? "full Princeton" : "full Princeton, not calibrated") : kk === "PB" ? "strengths changed" : "connections changed";
        b.style.background = `color-mix(in srgb, var(--b-wiring) ${pct.toFixed(0)}%, var(--bench-2))`;
        b.setAttribute("aria-pressed", String(kk === k)); b.setAttribute("aria-label", `${v.label}: agreement ${r3(v.score)}`);
      }
      const v = val(d, k), male = st.cal || k !== "PP" ? d.male.score : d.male.uncalibrated;
      s.place(mb, [v.score, -1]); mb[1].style.opacity = 0; s.place(mm, [-1, male]); mm[0].style.opacity = 0;
      ceilLine.setAttribute("x1", s.X(d.ceiling)); ceilLine.setAttribute("x2", s.X(d.ceiling)); ceilLine.setAttribute("y1", s.Y[0] - 9); ceilLine.setAttribute("y2", s.Y[1] + 9);
      say.innerHTML = k === "BB" ? `The shipped model run twice: <b>${r3(v.score)}</b>, the ceiling for any comparison.`
        : `Agreement of ${v.label} with the shipped model: <b>${r3(v.score)}</b>` + (k === "PP" ? (st.cal ? "." : `, close to the male CNS (${r3(male)}).`) : `. Accounts for ${Math.round(100 * v.share)} % of the change from the full Princeton table.`);
      note.textContent = `Median correlation across cell types over held-out stimuli, no correction. ${k === "PB" || k === "BP" ? `This comparison uses ${v.n.toLocaleString("en")} cell-type units; the unit set differs a little between builds. ` : ""}` +
        `The two hybrid builds were run with calibration only. Sources: results/edgesplit/results.json, results/syndet/results.json.`;
    }
    upd();
  }
  function drawFindings() { figTransfer(); figThreshold(); figDistance(); figWdiff(); figDetector(); }
  /* ---- title ---- */
  function renderTitle() { for (const e of document.querySelectorAll("[data-title]")) e.textContent = D.title.title; }

  /* ---- scoreboard: every planned test ---- */
  const VERD = { held: ["Held", "✓"], failed: ["Did not hold", "✕"], untestable: ["Not testable", "–"], none: ["No single verdict", "○"] };
  function drawScoreboard() {
    const box = $("board"); if (!box) return; box.textContent = "";
    for (const g of D.verdicts.groups) {
      const sec = h("section", { class: "bgroup", "aria-labelledby": `bg-${g.id}` });
      const head = h("div", { class: "bhead" }, [h("h3", { id: `bg-${g.id}`, text: g.title }), h("p", { text: g.sub })]);
      const tally = h("p", { class: "tally" });
      for (const v of ["held", "failed", "untestable", "none"]) if (g.counts[v]) tally.append(h("span", { class: `t-${v}` }, [h("b", { text: String(g.counts[v]) }), document.createTextNode(" " + VERD[v][0].toLowerCase())]));
      head.append(tally); sec.append(head);
      const grid = h("ul", { class: "tiles", role: "list" }); sec.append(grid);
      const detail = h("p", { class: "bdetail", "aria-live": "polite" }); sec.append(detail);
      const describe = (it) => {
        detail.textContent = "";
        detail.append(h("span", { class: `badge t-${it.verdict}`, text: VERD[it.verdict][0] }), h("b", { text: ` ${it.id}: ` }), document.createTextNode(it.text + "."));
        const bits = [it.stat, it.plan && `plan ${it.plan}`, it.null && `permutation null: ${it.null}`, it.equivalence && `equivalence: ${it.equivalence}`].filter(Boolean);
        if (bits.length) detail.append(h("span", { class: "bmeta", text: " " + bits.join("; ") + "." }));
      };
      g.items.forEach((it, i) => {
        const b = h("button", { type: "button", class: `tile t-${it.verdict}`, "aria-label": `${it.id}: ${it.text}. ${VERD[it.verdict][0]}.` }, [h("span", { "aria-hidden": "true", text: VERD[it.verdict][1] })]);
        b.style.setProperty("--i", i);
        b.addEventListener("mouseenter", () => describe(it)); b.addEventListener("focus", () => describe(it)); b.addEventListener("click", () => describe(it));
        grid.append(h("li", {}, [b]));
      });
      describe(g.items.find((x) => x.verdict === "failed") || g.items.find((x) => x.verdict !== "held") || g.items[0]);
      sec.append(h("p", { class: "note", text: `Source: ${g.source}.` }));
      box.append(sec);
    }
  }

  /* ---- recordings: model ranking against recorded ranking (Baker et al. 2022) ---- */
  function figBaker() {
    const box = $("fig-baker"); if (!box) return; box.textContent = "";
    const B = D.negatives.baker, cl = B.classes, n = cl.length;
    const rank = (key) => { const o = cl.map((c, i) => [c[key], i]).sort((a, b) => a[0] - b[0]); const r = new Array(n); let i = 0;
      while (i < n) { let j = i; while (j + 1 < n && o[j + 1][0] === o[i][0]) j++; for (let k = i; k <= j; k++) r[o[k][1]] = (i + j) / 2 + 1; i = j + 1; } return r; };
    const rx = rank("input"), ry = rank("recorded");
    const W = 440, H = 400, L = 46, Rm = 14, T = 16, Bm = 46;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart", role: "img", "aria-label": `Rank of model input against rank of recorded response for ${n} auditory cell types; Spearman ${B.r.toFixed(3)}` }, box);
    const X = (v) => L + ((v - 1) / (n - 1)) * (W - L - Rm), Y = (v) => H - Bm - ((v - 1) / (n - 1)) * (H - T - Bm);
    for (const v of [1, 5, 10, 15, 20, 25]) { el("line", { x1: X(v), x2: X(v), y1: T, y2: H - Bm, class: "grid" }, svg); el("line", { x1: L, x2: W - Rm, y1: Y(v), y2: Y(v), class: "grid" }, svg);
      el("text", { x: X(v), y: H - Bm + 16, "text-anchor": "middle", class: "tick" }, svg, v); el("text", { x: L - 6, y: Y(v) + 4, "text-anchor": "end", class: "tick" }, svg, v); }
    el("line", { x1: X(1), y1: Y(1), x2: X(n), y2: Y(n), class: "diag" }, svg);
    el("text", { x: X(n) - 4, y: Y(n) + 16, "text-anchor": "end", class: "tick" }, svg, "predicted order");
    el("text", { x: (L + W - Rm) / 2, y: H - 8, "text-anchor": "middle", class: "axis" }, svg, "model: net input to the cell type (rank)");
    el("text", { x: 0, y: 0, transform: `translate(13 ${(T + H - Bm) / 2}) rotate(-90)`, "text-anchor": "middle", class: "axis" }, svg, "recorded response to song (rank)");
    cl.forEach((c, i) => {
      const g = el("g", { tabindex: "0", class: "pt" }, svg);
      el("circle", { cx: X(rx[i]), cy: Y(ry[i]), r: 6.5, class: "neg" }, g);
      if (B.top4 && B.top4.some((t) => t.cls === c.cls)) { el("circle", { cx: X(rx[i]), cy: Y(ry[i]), r: 11, class: "ring" }, g); el("text", { x: X(rx[i]) + 14, y: Y(ry[i]) + 4, class: "tick" }, g, c.cls); }
      const info = () => `<strong>${c.cls}</strong><br>model net input ${c.input.toLocaleString("en")} (synapses × Hz)<br>recorded ΔF/F ${c.recorded.toFixed(3)}, ${c.flies} flies`;
      g.addEventListener("mouseenter", (e) => showTip(e, info())); g.addEventListener("focus", (e) => showTip(e, info())); g.addEventListener("mouseleave", hideTip); g.addEventListener("blur", hideTip);
    });
    box.append(h("p", { class: "say" }, [document.createTextNode("Spearman "), h("b", { text: B.r.toFixed(3).replace("-", "−") }), document.createTextNode(` over ${n} cell types (${B.flies} flies). The model predicted points along the dashed line; they fall the other way. Source: ${B.source}.`)]));
  }

  /* ---- BANC: two activity states ---- */
  function figBanc() {
    const box = $("fig-banc"); if (!box) return; box.textContent = "";
    const B = D.negatives.banc, names = { flywire: "FlyWire", male: "male CNS", banc: "BANC" };
    const lab = B.edges.slice(0, -1).map((e, i) => (B.edges[i + 1] === "inf" ? `${e}+` : `${e}`));
    const grid = h("div", { class: "hists" }); box.append(grid);
    for (const b of ["flywire", "male", "banc"]) for (const s of ["left", "right"]) {
      const it = B.instances[`${b}_${s}`], max = Math.max(...it.hist);
      const W = 200, H = 110, bw = W / it.hist.length;
      const fig = h("figure", { class: "hist" }); grid.append(fig);
      const svg = el("svg", { viewBox: `0 0 ${W} ${H + 18}`, class: "chart", role: "img", "aria-label": `${names[b]} ${s}: ${it.on} of ${it.trials} trials above ${B.threshold} active neurons` }, fig);
      it.hist.forEach((v, i) => {
        const hh = (v / max) * (H - 8), on = B.edges[i] >= B.threshold;
        el("rect", { x: i * bw + 1, y: H - hh, width: bw - 2, height: Math.max(hh, v ? 1 : 0), rx: 2, class: on ? "bar-on" : "bar-off" }, svg);
      });
      const tx = (B.edges.indexOf(B.threshold)) * bw; el("line", { x1: tx, x2: tx, y1: 0, y2: H, class: "thr" }, svg);
      el("text", { x: 0, y: H + 14, class: "tick" }, svg, "0"); el("text", { x: tx, y: H + 14, "text-anchor": "middle", class: "tick" }, svg, String(B.threshold)); el("text", { x: W, y: H + 14, "text-anchor": "end", class: "tick" }, svg, lab[lab.length - 1]);
      fig.append(h("figcaption", {}, [h("b", { text: `${names[b]}, ${s}` }), document.createTextNode(` ${it.on} of ${it.trials} trials switched`)]));
    }
    const o = B.own_right;
    box.append(h("p", { class: "say" }, [document.createTextNode("Bars: trials by the number of neurons active; right of the line, the second state. BANC's right side, its own reduction: "),
      h("b", { text: o.usual.toFixed(3) }), document.createTextNode(` on stimuli that stay in the usual state (${o.n_usual}), `), h("b", { text: o.switched.toFixed(3) }),
      document.createTextNode(` where both trials switch (${o.n_switched}). Exploratory diagnosis. Source: ${B.source}.`)]));
  }


  /* ---- the failures: text and figures, all from D.negatives ---- */
  const m3 = (v) => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(3);
  const pf = (p) => (p < 0.001 ? "p < 0.001" : `p = ${p < 0.01 ? p.toPrecision(1) : p.toFixed(p < 0.1 ? 3 : 2)}`);
  const DIR = { flywire_left: "FlyWire left", male_left: "male left", flywire_right: "FlyWire right", male_right: "male right" };
  function fillNeg(key, parts) {
    const dd = document.querySelector(`[data-neg="${key}"]`); if (!dd) return; dd.textContent = "";
    for (const p of parts) dd.append(typeof p === "string" ? document.createTextNode(p) : h("b", { text: p.b }));
  }
  function tipOn(g, info) { g.addEventListener("mouseenter", (e) => showTip(e, info())); g.addEventListener("focus", (e) => showTip(e, info())); g.addEventListener("mouseleave", hideTip); g.addEventListener("blur", hideTip); }
  function scatter(box, pts, o) {
    const W = o.W || 420, H = o.H || 300, L = 46, R = 12, T = 22, Bm = 40;
    const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
    const x0 = o.x0 ?? Math.min(...xs), x1 = o.x1 ?? Math.max(...xs), y0 = o.y0 ?? Math.min(0, ...ys), y1 = o.y1 ?? Math.max(...ys);
    const X = (v) => L + ((v - x0) / (x1 - x0 || 1)) * (W - L - R), Y = (v) => H - Bm - ((v - y0) / (y1 - y0 || 1)) * (H - T - Bm);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart", role: "img", "aria-label": o.aria }, box);
    if (o.title) el("text", { x: L, y: 13, class: "axis" }, svg, o.title);
    for (const t of o.xt) { el("line", { x1: X(t), x2: X(t), y1: T, y2: H - Bm, class: "grid" }, svg); el("text", { x: X(t), y: H - Bm + 15, "text-anchor": "middle", class: "tick" }, svg, String(t)); }
    for (const t of o.yt) { el("line", { x1: L, x2: W - R, y1: Y(t), y2: Y(t), class: "grid" }, svg); el("text", { x: L - 6, y: Y(t) + 4, "text-anchor": "end", class: "tick" }, svg, String(t)); }
    el("text", { x: (L + W - R) / 2, y: H - 6, "text-anchor": "middle", class: "axis" }, svg, o.xlab);
    el("text", { x: 0, y: 0, transform: `translate(12 ${(T + H - Bm) / 2}) rotate(-90)`, "text-anchor": "middle", class: "axis" }, svg, o.ylab);
    for (const p of pts) { const g = el("g", { tabindex: "0", class: "pt" }, svg); el("circle", { cx: X(p.x), cy: Y(p.y), r: 5.5, class: o.cls || "neg" }, g); tipOn(g, () => p.tip); }
    return svg;
  }

  function negText() {
    const N = D.negatives, B = N.baker, P = N.pacheco, S = N.smell, V = N.vision, Dp = N.depth;
    fillNeg("baker-what", ["The order came out reversed: Spearman ", { b: m3(B.r) }, ` over ${B.n} cell types (${B.flies} flies). The four strongest responders in the recordings (${B.top4.map((t) => t.cls).join(", ")}) all receive net inhibition in the model. ${B.silent} of the ${B.n} types barely fire in the model (below 1 Hz).`]);
    fillNeg("baker-checked", [`The test is not broken: on 1,000 shuffles of the flies' labels it gave p < 0.05 in ${(B.dry_share05 * 100).toFixed(1)}% of cases, as it should. Anatomy alone (share of input within two synapses of the ear) does not rank the responses either (${m3(B.anatomy_r)}). The recordings come from female flies, but the female FlyWire model fits them no better than the male CNS model (${m3(B.female_rho)} against ${m3(B.male_rho)}). And the two connectomes disagree on whether a cell type's input is net excitatory or net inhibitory for `, { b: `${B.sign_opposite} of ${B.sign_pairs}` }, " types."]);
    fillNeg("pacheco-what", ["Where: Spearman ", { b: m3(P.p1.r) }, ` (one-sided ${pf(P.p1.p_one_sided)}, ${P.p1.n} regions): missed the bar of 0.01. Between connectomes: the regions where the two simulations differ most are, if anything, those where real flies differ least (`, { b: m3(P.v1.r) }, `, ${P.v1.n} regions).`]);
    fillNeg("pacheco-checked", [`Anatomy alone, the region's input within two synapses, already gets ${m3(P.anatomy.r)}; with anatomy controlled for, the simulation adds ${m3(P.p2.r)} (one-sided ${pf(P.p2.p_one_sided)}), not distinguishable from nothing. Real flies differ more in regions further from the ear (${m3(P.var_hop.r)}, ${P.var_hop.n} regions); the difference between the two simulated connectomes does not follow distance (${m3(P.diff_hop.r)}, ${P.diff_hop.n} regions).`]);
    const pw = S.power.filter((r) => r.glomeruli === 20).map((r) => r.power);
    fillNeg("smell-what", ["No relation detected: Spearman ", { b: m3(S.p1.rho) }, ` (one-sided ${pf(S.p1.p_one_sided)}) over ${S.p1.n} glomeruli, ${S.n_flies} flies. This is uninformative rather than negative: in the plan's power calculation, even a strong true relation (0.7) would be detected in only ${Math.round(Math.min(...pw) * 100)}% to ${Math.round(Math.max(...pw) * 100)}% of studies with 20 glomeruli.`]);
    const hold = (d, k) => (k === "V1" ? d.v1.holds : d.tests[k].holds);
    const keys = ["V1", ...Object.keys(V.directions[0].tests)];
    const allHold = keys.filter((k) => V.directions.every((d) => hold(d, k))), worst = V.directions.slice().sort((a, b) => keys.filter((k) => !hold(a, k)).length - keys.filter((k) => !hold(b, k)).length).pop();
    fillNeg("vision-what", [`Only ${allHold.length === 1 ? "the transfer (V1)" : allHold.join(", ")} held in all four directions. Most failures are in one direction, `, { b: `${DIR[worst.src]} → ${DIR[worst.tgt]}` }, `, where ${keys.filter((k) => !hold(worst, k)).length} of ${keys.length} predictions failed. With three channels a prediction holds only if every channel agrees. Point at a square in the grid for each channel's value.`]);
    const ch = Dp.directions.map((d) => d.channels), h3 = Dp.directions.map((d) => d.by_hop["3"]);
    fillNeg("depth-what", [`The plan needed ${Dp.min_channels} input channels whose activity reaches three synapses; only ${Math.min(...ch)} to ${Math.max(...ch)} did, and no stimulus reached four. So no planned test ran. Described only: the reduction's median score falls from about `, { b: Math.min(...Dp.directions.map((d) => d.by_hop["1"])).toFixed(2) }, " at one synapse to between ", { b: m3(Math.min(...h3)) }, " and ", { b: m3(Math.max(...h3)) }, " at three."]);
    const st = (window.FLYALIGN_BRAIN3D || {}).stimuli || [], sw = st.filter((s) => s.male.switched), swf = st.filter((s) => s.flywire.switched);
    fillNeg("banc-male", [`The male CNS does the same on a smaller scale. Of the ${st.length} single-channel stimuli in the 3D view, `, { b: String(sw.length) }, ` switched in the male CNS (${sw.map((s) => `${s.channel} ${s.side}`).join(", ")}) and ${swf.length} in FlyWire. The 3D view marks them.`]);
  }

  function figPacheco() {
    const box = $("fig-pacheco"); if (!box) return; box.textContent = "";
    const P = D.negatives.pacheco, wrap = h("div", { class: "pair2" }); box.append(wrap);
    const a = h("div"), b = h("div"); wrap.append(a, b);
    const rv = P.neuropils.filter((t) => t.recorded_var != null), md = P.neuropils.filter((t) => t.model_diff != null);
    const xt = [1, 2, 3, 4];
    scatter(a, rv.map((t) => ({ x: t.hop, y: t.recorded_var, tip: `<strong>${t.np}</strong><br>${t.hop.toFixed(2)} synapses from the ear<br>recorded variability between flies ${t.recorded_var.toFixed(3)}` })),
      { W: 260, H: 240, x0: 1, x1: 4, y0: 0, xt, yt: [0, 0.5, 1], xlab: "synapses from the ear", ylab: "between flies", title: "Real flies", cls: "pos", aria: `Recorded variability against distance, ${rv.length} regions` });
    scatter(b, md.map((t) => ({ x: t.hop, y: t.model_diff, tip: `<strong>${t.np}</strong><br>${t.hop.toFixed(2)} synapses from the ear<br>difference between the simulated connectomes ${t.model_diff.toFixed(3)}` })),
      { W: 260, H: 240, x0: 1, x1: 4, y0: 0, xt, yt: [0, 0.5, 1], xlab: "synapses from the ear", ylab: "between connectomes", title: "Two simulated connectomes", aria: `Model difference against distance, ${md.length} regions` });
    box.append(h("p", { class: "say" }, [document.createTextNode("Real flies differ more further from the ear ("), h("b", { text: m3(P.var_hop.r) }), document.createTextNode("); the simulations do not ("), h("b", { text: m3(P.diff_hop.r) }), document.createTextNode(`). Source: ${P.source}.`)]));
  }

  function figSmell() {
    const box = $("fig-smell"); if (!box) return; box.textContent = "";
    const S = D.negatives.smell, g = S.glomeruli;
    scatter(box, g.map((t) => ({ x: t.wiring, y: t.recorded, tip: `<strong>${t.g}</strong><br>wiring spread across 3 connectomes ${t.wiring.toFixed(2)}<br>recorded spread between flies ${t.recorded.toFixed(2)} (${t.flies} flies)` })),
      { x0: 0, x1: 1.2, y0: 0, y1: 0.8, xt: [0, 0.4, 0.8, 1.2], yt: [0, 0.4, 0.8], xlab: "wiring spread across FlyWire, male CNS, BANC", ylab: "recorded spread between flies", aria: `Wiring spread against recorded spread, ${g.length} glomeruli` });
    box.append(h("p", { class: "say" }, [document.createTextNode("Spearman "), h("b", { text: m3(S.p1.rho) }), document.createTextNode(` over ${g.length} glomeruli; ${pf(S.p1.p_one_sided)}. Source: ${S.source}.`)]));
  }

  function figVision() {
    const box = $("fig-vision"); if (!box) return; box.textContent = "";
    const V = D.negatives.vision, keys = ["V1", ...Object.keys(V.directions[0].tests)];
    const plain = { V1: "carries over", V2: "target wiring beats source wiring", V3: "wiring correction beats none", V4: "beats the best learned model", V5: "beats the source's other side", V6: "predicts which cell types change", V7: "right wiring beats other wiring", V8: "reduction beats a linear model" };
    const t = h("table", { class: "vgrid" }); box.append(t);
    const hr = h("tr", {}, [h("th", { text: "" })]); keys.forEach((k) => hr.append(h("th", { scope: "col", text: k, title: plain[k] || "" }))); t.append(hr);
    for (const d of V.directions) {
      const tr = h("tr", {}, [h("th", { scope: "row", text: `${DIR[d.src]} → ${DIR[d.tgt]}` })]); t.append(tr);
      for (const k of keys) {
        const ok = k === "V1" ? d.v1.holds : d.tests[k].holds;
        const td = h("td", { class: ok ? "held" : "failed", tabindex: "0", text: ok ? "✓" : "✕" }); tr.append(td);
        tipOn(td, () => k === "V1" ? `<strong>V1 ${plain.V1}</strong><br>transfer loss ${d.v1.transfer_loss_median.toFixed(3)} (needs ≤ 0.03)` :
          `<strong>${k} ${plain[k]}</strong><br>${Object.entries(d.tests[k].per_channel).map(([c, v]) => `${c}: ${m3(v)}`).join("<br>")}<br><span class="muted">holds only if every channel is positive</span>`);
      }
    }
    const leg = h("p", { class: "say" }, [document.createTextNode("Columns: " + keys.map((k) => `${k} ${plain[k]}`).join("; ") + `. Source: ${V.source}.`)]); box.append(leg);
  }

  function figDepth() {
    const box = $("fig-depth"); if (!box) return; box.textContent = "";
    const Dp = D.negatives.depth, W = 440, H = 300, L = 46, R = 120, T = 16, Bm = 40;
    const X = (v) => L + ((v - 1) / 2) * (W - L - R), Y = (v) => H - Bm - ((v + 0.1) / 1.1) * (H - T - Bm);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart", role: "img", "aria-label": "Median score of the reduction at one, two and three synapses from the input, four directions" }, box);
    for (const v of [0, 0.5, 1]) { el("line", { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: "grid" }, svg); el("text", { x: L - 6, y: Y(v) + 4, "text-anchor": "end", class: "tick" }, svg, String(v)); }
    for (const v of [1, 2, 3]) el("text", { x: X(v), y: H - Bm + 16, "text-anchor": "middle", class: "tick" }, svg, String(v));
    el("text", { x: (L + W - R) / 2, y: H - 6, "text-anchor": "middle", class: "axis" }, svg, "synapses from the stimulated neurons");
    el("text", { x: 0, y: 0, transform: `translate(12 ${(T + H - Bm) / 2}) rotate(-90)`, "text-anchor": "middle", class: "axis" }, svg, "reduction's score (median)");
    const ends = [];
    Dp.directions.forEach((d) => {
      const side = d.src.endsWith("left") ? "left" : "right", fw = d.src.startsWith("flywire");
      const pts = [1, 2, 3].map((k) => [X(k), Y(d.by_hop[String(k)])]);
      const g = el("g", { tabindex: "0", class: `dline ${side}${fw ? "" : " dash"}` }, svg);
      el("path", { d: "M" + pts.map((p) => p.join(",")).join("L") }, g); pts.forEach(([x, y]) => el("circle", { cx: x, cy: y, r: 4.5 }, g));
      tipOn(g, () => `<strong>${DIR[d.src]} → ${DIR[d.tgt]}</strong><br>${[1, 2, 3].map((k) => `${k} synapse${k > 1 ? "s" : ""}: ${m3(d.by_hop[String(k)])}`).join("<br>")}<br>${d.channels} channels reach 3 synapses`);
      ends.push({ y: pts[2][1], t: `${DIR[d.src]} → ${DIR[d.tgt].replace(/ (left|right)$/, "")}`, cls: side });
    });
    ends.sort((a, b) => a.y - b.y); for (let i = 1; i < ends.length; i++) ends[i].y = Math.max(ends[i].y, ends[i - 1].y + 14);
    ends.forEach((e) => el("text", { x: X(3) + 10, y: e.y + 4, class: "tick" }, svg, e.t));
    box.append(h("p", { class: "say" }, [document.createTextNode(`Descriptive only: the plan needed ${Dp.min_channels} channels at three synapses and had at most ${Math.max(...Dp.directions.map((d) => d.channels))}. Solid lines start from FlyWire, dashed from the male CNS. Source: ${Dp.source}.`)]));
  }

  /* ---- command builder ---- */
  function initBuilder() {
    const stim = $("b-stim"), pair = $("b-pair");
    const fill = () => {
      const syn = pair.value === "synthetic", cur = stim.value; stim.textContent = "";
      const names = syn ? ["S0", "S1", "S2", "S3", "S4", "S5"] : Object.keys(R ? R.channels : {});
      for (const n of names) stim.add(new Option(syn ? n : `${n} (${R.channels[n].cell_class})`, n));
      if (names.includes(cur)) stim.value = cur; else stim.value = syn ? "S2" : names.includes("JO-EV1") ? "JO-EV1" : names[0];
    };
    const upd = () => {
      const p = pair.value, syn = p === "synthetic";
      const fw = "flywire783:data/flywire783", ml = "malecns1.0:data/malecns1.0";
      const [src, tgt] = syn ? ["synthetic:a", "synthetic:b"] : p === "fw-male" ? [fw, ml] : [ml, fw];
      const parts = [`flyalign predict --source ${src}`, `--target ${tgt}`, `--stimulus ${stim.value}@${Math.max(1, +$("b-rate").value || 80)}`, `--side ${$("b-side").value}`];
      if ($("b-eval").checked) parts.push("--evaluate");
      if ($("b-sides").checked) parts.push("--fix-sides");
      if ($("b-conf").checked) parts.push("--confidence");
      if ($("b-gpu").checked) parts.push("--backend torch --device cuda");
      parts.push("--out change.csv");
      const pre = syn ? [] : ["flyalign download flywire783 --dest data", "flyalign download malecns1.0 --dest data"];
      if ($("b-gpu").checked) pre.push("flyalign validate --device cuda");
      $("b-cmd").textContent = [...pre, parts.join(" \\\n  ")].join("\n");
      const help = [syn ? "The synthetic pair runs in seconds on a CPU." : "The downloads are about 1.2 GB, fetched once and checked against pinned SHA-256 sums. Loading the male CNS needs 16 GB of RAM or more."];
      if ($("b-eval").checked && !syn) help.push("With --evaluate both whole brains are simulated: minutes per stimulus on a CPU.");
      if ($("b-gpu").checked) help.push("Trust GPU results only after validate prints VALIDATION PASSED.");
      help.push("Output: change.csv, every cell type with its predicted rate in each connectome, sorted by the size of the difference.");
      $("b-help").textContent = help.join(" "); $("b-copied").textContent = "";
    };
    pair.addEventListener("change", () => { fill(); upd(); });
    $("builder").addEventListener("input", upd); $("builder").addEventListener("change", upd);
    $("builder").addEventListener("submit", (e) => e.preventDefault());
    $("b-copy").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText($("b-cmd").textContent); $("b-copied").textContent = "Copied."; }
      catch (e) { const r = document.createRange(); r.selectNodeContents($("b-cmd")); const s = getSelection(); s.removeAllRanges(); s.addRange(r); $("b-copied").textContent = "Selected: press Ctrl+C."; }
    });
    fill(); upd();
  }

  /* ---- text from the generated claims ---- */
  function renderText() {
    const byId = Object.fromEntries(D.claims.claims.map((c) => [c.id, c.text]));
    for (const e of document.querySelectorAll("[data-claim]")) e.textContent = byId[e.dataset.claim] || "";
    const lim = $("limits-list"); lim.textContent = "";
    for (const t of D.claims.limits) lim.append(h("li", { text: t }));
    const mc = D.qc.match_confidence;
    for (const s of document.querySelectorAll('[data-q="match"]'))
      s.textContent = `between FlyWire and the male CNS, ${mc.n_high_confidence.toLocaleString("en")} of ${mc.n_types_eligible.toLocaleString("en")} eligible types were graded high confidence`;
  }

  /* ---- response explorer ---- */
  let dirI = 0, chanI = 0, timer = null;
  const dirSel = $("dir"), chanSel = $("chan");

  function stimuli() { return R.directions[dirI].stimuli; }
  function initExplorer() {
    if (!R) { $("explore").querySelector(".chartbox").innerHTML = '<p class="note">The per-cell-type data (data/responses.json) have not been generated. Run site/build/extract_responses.py where the connectome files are available.</p>'; return; }
    R.directions.forEach((d, i) => dirSel.add(new Option(`${the(d.target)} from ${the(d.source)}, ${d.side} side stimulated`, i)));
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
    const [na, nb] = drivenPair(dir, s);
    note.textContent = `${s.channel}, ${s.rate_hz} Hz per sensory neuron, ${dir.side} side` + (na && nb ? ` (${na} neurons driven in ${dir.source}, ${nb} in the ${dir.target}).` : ".") + ` Showing the ${rows.length} most active of ${s.n_active_units} responding cell-type units` +
      ` (${dir.n_units.toLocaleString("en")} units analysed in this direction). Not used for fitting.`;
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
    if (s && s.scores.trial_to_trial !== null) el("text", { x: X(s.scores.trial_to_trial) - 4, y: H - 1, "text-anchor": "end", class: "muted", "font-size": 10.5 }, svg, `repeat runs ${s.scores.trial_to_trial.toFixed(3)}`);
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
      `Copy source ${rng("assume_alike")}; reduction ${rng("stimulus_only")}; W-diff ${rng("wiring_model")}; ` +
      `the same reduction fitted on the target itself (hollow square) ${span(dirs.map((d) => d.within_target))}; ` +
      `repeat runs of the target (tick) ${span(dirs.map((d) => d.ceiling))}. Source: ${D.scores.source}.`;
  }

  if (!D) { document.body.insertAdjacentHTML("afterbegin", '<p class="note">data/site_data.js is missing: run site/build/build_site_data.py.</p>'); return; }
  renderText(); renderTitle(); drawScoreboard(); figBaker(); figBanc(); negText(); figPacheco(); figSmell(); figVision(); figDepth(); initHero(); drawFindings(); initExplorer(); drawSummary(); initBuilder();
  let rt = null, lastW = innerWidth;
  addEventListener("resize", () => { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rt); rt = setTimeout(() => { if (R) { drawHero(); draw(); } drawFindings(); drawSummary(); }, 150); });
})();
