/* flyalign: the opening view (WebGL 1, no libraries).
   The real cell-body positions of a sample of neurons from FlyWire and the male CNS (window.FLYALIGN_BRAIN3D, the
   same file the 3D comparison below uses), drawn superimposed and then, as the page scrolls, separated and handed
   to the comparison view, whose camera and stimulus they follow. Bright points are the neurons that fired in the
   simulation of the stimulus the comparison shows; their flicker speed follows the simulated rate (not spike timing).
   The two brains are scaled separately and not registered: superimposing them is for display only.
   Motion: assembles over 1.5 s, turns slowly, separates on scroll. With prefers-reduced-motion one still frame is
   drawn; below 700 px wide there is no scroll choreography and fewer points. Nothing is drawn while hidden. */
(function () {
  "use strict";
  const B = window.FLYALIGN_BRAIN3D, D = window.FLYALIGN_DATA;
  const hx = document.getElementById("hx");
  if (!hx) return;
  const $ = (id) => document.getElementById(id);

  /* ---- text: the title, and the key numbers quoted from the lede claim (no number is typed here) ---- */
  const title = ($("hx-title").textContent || "").trim();  /* the headline is the page's own; the citation keeps the paper title */
  if (title) {
    const h1 = $("hx-title"), m = /[:?] /.exec(title), i = m ? m.index : -1;
    if (i > 0) { const s = document.createElement("span"); s.className = "hx-title-2"; s.textContent = title.slice(i + 2); h1.textContent = title.slice(0, i + 1) + " "; h1.append(s); }
    else h1.textContent = title;
  }
  const lede = D && D.claims && (D.claims.claims.find((c) => c.id === "lede") || {}).text;
  const m = lede && lede.match(/matched cell types respond differently \(pattern correlation (\d\.\d+ to \d\.\d+), where two runs of one connectome agree at (\d\.\d+)\)/);
  if (m) {
    const k = $("hx-key"), b = (t) => { const e = document.createElement("b"); e.textContent = t; return e; };
    const input = /same simulated touch and taste input/.test(lede) ? "the same simulated touch and taste input" : "the same simulated input";
    k.append(`One model, two connectomes, ${input}: matched cell types respond differently (pattern correlation `, b(m[1]), ", where two runs of one connectome agree at ", b(m[2]), ").");
    k.hidden = false;
  }

  /* ---- mode ---- */
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const narrow = () => innerWidth < 700;
  let scrollMode = !reduced && !narrow();
  const setMode = () => { document.documentElement.classList.toggle("hx-scroll", scrollMode); document.documentElement.classList.toggle("hx-static", !scrollMode); };
  setMode();

  const layer = hx.querySelector(".hx-layer"), canvas = layer.querySelector("canvas");
  const gl = B && canvas.getContext("webgl", { antialias: false, premultipliedAlpha: false, alpha: true, powerPreference: "low-power" });
  if (!B || !gl) { document.documentElement.classList.add("hx-nogl"); return; }
  let lost = false;
  canvas.addEventListener("webglcontextlost", () => { lost = true; document.documentElement.classList.add("hx-nogl"); });

  const VS = `
    attribute vec3 aPos; attribute float aT; attribute float aSeed;
    uniform mat4 uMVP; uniform vec4 uRect; uniform float uSize; uniform float uDpr; uniform float uDist;
    uniform float uTime; uniform float uAge; uniform float uAsm; uniform float uActive;
    varying float vA; varying float vT; varying float vG;
    float h(float n) { return fract(sin(n) * 43758.5453); }
    void main() {
      float l = clamp((uAsm - aSeed * 0.45) / 0.55, 0.0, 1.0), e = 1.0 - pow(1.0 - l, 3.0);   // staggered ease-out
      vec3 dir = normalize(vec3(h(aSeed * 91.7) - 0.5, h(aSeed * 37.3 + 1.0) - 0.5, h(aSeed * 13.1 + 2.0) - 0.5) + 1e-4);
      vec3 p3 = mix(dir * (1.8 + 2.6 * h(aSeed * 7.9 + 3.0)), aPos, e);
      vec4 p = uMVP * vec4(p3, 1.0);
      p.xy = p.xy * uRect.zw + uRect.xy * p.w;                                              // into this brain's screen rect
      gl_Position = p;
      float depth = clamp(uDist / p.w, 0.6, 1.5);
      vG = clamp(aPos.y * 0.55 + 0.5, 0.0, 1.0);
      if (uActive > 0.5) {
        float on = smoothstep(aSeed * 0.9, aSeed * 0.9 + 0.35, uAge) * e;
        float flick = 0.6 + 0.4 * sin(uTime * (1.5 + 9.0 * aT) + aSeed * 40.0);
        vA = on * flick; vT = aT;
        gl_PointSize = uDpr * uSize * (0.9 + 2.6 * aT) * depth * (0.6 + 0.4 * on);
      } else { vA = 0.8 * depth * (0.25 + 0.75 * e); vT = -1.0; gl_PointSize = uDpr * uSize * depth; }
    }`;
  const FS = `
    precision mediump float; varying float vA; varying float vT; varying float vG;
    uniform vec3 uC0; uniform vec3 uC1; uniform float uSat; uniform float uGain;
    void main() {
      vec2 q = gl_PointCoord * 2.0 - 1.0; float r2 = dot(q, q); if (r2 > 1.0) discard;
      vec3 c = mix(vec3(0.62, 0.68, 1.0), mix(uC0, uC1, vG), uSat);
      if (vT < 0.0) { gl_FragColor = vec4(c, vA * (1.0 - r2) * 0.42 * uGain); return; }
      float core = exp(-r2 * 7.0), halo = exp(-r2 * 2.2) * 0.35;
      gl_FragColor = vec4(mix(c, vec3(1.0, 0.97, 0.9), 0.1 + 0.3 * vT), vA * 0.36 * (core + halo));
    }`;
  function shader(type, src) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; }
  const prog = gl.createProgram();
  try { gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS)); } catch (e) { document.documentElement.classList.add("hx-nogl"); return; }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { document.documentElement.classList.add("hx-nogl"); return; }
  gl.useProgram(prog);
  const A = { pos: gl.getAttribLocation(prog, "aPos"), t: gl.getAttribLocation(prog, "aT"), seed: gl.getAttribLocation(prog, "aSeed") };
  const U = {}; ["uMVP", "uRect", "uSize", "uDpr", "uDist", "uTime", "uAge", "uAsm", "uActive", "uC0", "uC1", "uSat", "uGain"].forEach((k) => (U[k] = gl.getUniformLocation(prog, k)));

  /* ---- data: the same decoding as brain3d_view.js ---- */
  const u16 = (b64) => { const s = atob(b64), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return new Uint16Array(a.buffer); };
  const deq = (q, n) => { const f = new Float32Array(n); for (let i = 0; i < n; i++) f[i] = q[i] * B.quant.scale + B.quant.offset; return f; };
  const rnd = (n, k) => { const a = new Float32Array(n); let s = k * 9301 + 49297; for (let i = 0; i < n; i++) { s = (s * 9301 + 49297) % 233280; a[i] = s / 233280; } return a; };
  const mk = (arr) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, arr, gl.STATIC_DRAW); return b; };
  const buffers = (pos, t, seed) => ({ n: pos.length / 3, pos: mk(pos), t: mk(t), seed: mk(seed) });
  // per connectome: 16,000 of the 24,000 outline neurons (6,000 on narrow screens), so the hero stays under about 40,000 points
  const PER = narrow() ? 6000 : 16000;
  const BR = [
    { key: "flywire", gain: 1.3, c0: [0.52, 0.34, 1.0], c1: [0.80, 0.70, 1.0] },    // violet, #8557FF to #CCB3FF (--glow-a lifted to read on the night ground)
    { key: "male", gain: 1.0, c0: [1.0, 0.55, 0.26], c1: [1.0, 0.90, 0.45] },     // orange to gold, --glow-c to --glow-d
  ];
  for (const [k, b] of BR.entries()) {
    const q = u16(B.brains[b.key].outline), n = Math.min(PER, q.length / 3);
    b.outline = buffers(deq(q, n * 3), new Float32Array(n), rnd(n, k + 2));
  }
  const LOGMAX = Math.log1p(200), cache = new Map();
  function active(rec, b) {
    const key = `${rec.channel}|${rec.side}|${b}`;
    if (!cache.has(key)) {
      const q = u16(rec[b].pos), hz = u16(rec[b].hz), n = hz.length, t = new Float32Array(n), seed = new Float32Array(n);
      for (let i = 0; i < n; i++) { t[i] = Math.min(1, Math.log1p(hz[i] / 10) / LOGMAX); seed[i] = (i / Math.max(n, 1)) * 0.6 + 0.4 * ((i * 0.618034) % 1); }
      cache.set(key, buffers(deq(q, q.length), t, seed));
    }
    return cache.get(key);
  }
  // the stimulus: whatever the comparison view below shows; if it is missing, the one it would open on
  const fallback = (() => { let best = null, v = -1; for (const s of B.stimuli) { const x = s.flywire.n_active + s.male.n_active; if (s.side === "left" && !s.flywire.switched && !s.male.switched && x > v) { v = x; best = s; } } return best; })();
  const T0 = performance.now();
  const view = () => (window.FLYALIGN_B3_STATE ? window.FLYALIGN_B3_STATE() : { yaw: 0, pitch: 0.18, t0: T0, rec: fallback });

  /* ---- matrices (as in brain3d_view.js) ---- */
  function persp(f, asp, n, fa) { const t = 1 / Math.tan(f / 2); return [t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (fa + n) / (n - fa), -1, 0, 0, (2 * fa * n) / (n - fa), 0]; }
  function mul(a, b) { const o = new Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; }
  const rotY = (a) => [Math.cos(a), 0, -Math.sin(a), 0, 0, 1, 0, 0, Math.sin(a), 0, Math.cos(a), 0, 0, 0, 0, 1];
  const rotX = (a) => [1, 0, 0, 0, 0, Math.cos(a), Math.sin(a), 0, 0, -Math.sin(a), Math.cos(a), 0, 0, 0, 0, 1];
  const trans = (z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, z, 1];
  function bind(buf) {
    gl.bindBuffer(gl.ARRAY_BUFFER, buf.pos); gl.enableVertexAttribArray(A.pos); gl.vertexAttribPointer(A.pos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, buf.t); gl.enableVertexAttribArray(A.t); gl.vertexAttribPointer(A.t, 1, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, buf.seed); gl.enableVertexAttribArray(A.seed); gl.vertexAttribPointer(A.seed, 1, gl.FLOAT, false, 0, 0);
  }

  /* ---- layout ---- */
  let CW = 0, CH = 0, dpr = 1;
  function resize() {
    const was = scrollMode; scrollMode = !reduced && !narrow(); if (was !== scrollMode) setMode();
    dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    if (bar) document.documentElement.style.setProperty("--bar", bar.offsetHeight + "px");
    const r = layer.getBoundingClientRect(); CW = r.width; CH = r.height;
    canvas.width = Math.round(CW * dpr); canvas.height = Math.round(CH * dpr);
  }
  const clamp01 = (x) => Math.max(0, Math.min(1, x));
  const sstep = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const lerpR = (a, b, t) => ({ x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), w: lerp(a.w, b.w, t), h: lerp(a.h, b.h, t) });
  const bar = document.querySelector("header.bar"), stage = document.querySelector("#brains3d .b3-stage");
  const labels = [layer.querySelector(".hx-label-fw"), layer.querySelector(".hx-label-m")];
  const cue = $("hx-cue"), pin = hx.querySelector(".hx-pin"), note = hx.querySelector(".hx-note");

  // Scroll state -> where each brain is drawn, how the text and the comparison view fade. Returns null when nothing shows.
  function layout() {
    const vh = innerHeight, top = bar ? bar.getBoundingClientRect().bottom : 0;
    if (!scrollMode) {
      stage.style.opacity = ""; note.style.opacity = ""; pin.style.removeProperty("--p");
      const r = hx.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return null;
      const big = narrow() ? { x: 0, y: CW * 0.04, w: CW, h: CW * 0.66 } : { x: CW * 0.32, y: CH * 0.06, w: CW * 0.68, h: CH * 0.8 };
      return { rects: [big, big], zoom: narrow() ? 0.84 : 1, sat: 0.62, cam: 0, op: 1 };
    }
    const tr = hx.getBoundingClientRect(), P = clamp01(-tr.top / Math.max(1, tr.height - vh));
    const s = sstep(0.1, 0.78, P);
    const sr = stage.getBoundingClientRect(), hH = sr.height, sy = top + Math.max(0, (vh - top - hH) / 2);
    const big = { x: CW * 0.06, y: top, w: CW, h: vh - top };
    const split = [0, 1].map((k) => ({ x: k * CW / 2, y: sy, w: CW / 2, h: hH }));
    const d = sr.top - sy;                       // the comparison canvas, still below its meeting point while d > 0
    const y = Math.min(sy, sr.top);              // once it arrives the brains ride with it
    const meet = clamp01(-d / (0.14 * vh));      // cross-fade after they coincide
    const cam = sstep(0.75 * vh, 0, d);          // camera and stimulus converge on the comparison's as it approaches
    const rects = split.map((r, k) => { const v = lerpR(big, r, s); if (s >= 1) v.y = y; else v.y = lerp(big.y, y, s); return v; });
    pin.style.setProperty("--p", P.toFixed(4));
    if (cue) cue.style.opacity = String(1 - sstep(0.02, 0.1, P));
    note.style.opacity = String(Math.min(sstep(0.04 * vh, 0.3 * vh, d), 1 - sstep(0, 0.18 * vh, vh - tr.bottom)));   // the caption leaves before the comparison arrives
    stage.style.opacity = String(meet);
    const lab = sstep(0.5, 0.75, P) * sstep(0.04 * vh, 0.2 * vh, d);   // gone before the comparison's own labels appear
    labels.forEach((e, k) => { e.style.opacity = String(lab); e.style.transform = `translate3d(0, ${(rects[k].y).toFixed(1)}px, 0)`; });
    if (meet >= 1) return null;
    return { rects, zoom: lerp(1.08, 1, s), sat: lerp(0.62, 1, s), cam, op: 1 - meet };
  }

  /* ---- draw ---- */
  let running = false, shownStim = "";
  function draw(now) {
    if (lost) return null;
    const L = layout();
    layer.style.visibility = L ? "visible" : "hidden";
    if (!L) return null;
    layer.style.opacity = String(L.op);
    const V = view(), tt = now / 1000;
    const heroYaw = reduced ? -0.25 : -0.15 + Math.sin(tt * 0.13) * 0.5, heroPitch = 0.22;
    const yaw = lerp(heroYaw, V.yaw, L.cam), pitch = lerp(heroPitch, V.pitch, L.cam);
    const rec = V.rec || fallback, age = reduced ? 9 : (now - (V.t0 || T0)) / 1000;
    if (rec && rec.channel + rec.side !== shownStim) { shownStim = rec.channel + rec.side; $("hx-stim").textContent = `${rec.channel} (${rec.side} side), the stimulus shown in the comparison below`; }
    gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE, gl.ONE, gl.ONE); gl.disable(gl.DEPTH_TEST);
    gl.uniform1f(U.uTime, reduced ? 0 : tt); gl.uniform1f(U.uAge, age); gl.uniform1f(U.uDpr, dpr);
    gl.uniform1f(U.uAsm, reduced ? 1 : Math.min(1, (now - T0) / 1500)); gl.uniform1f(U.uSat, L.sat);
    // superimposed, the two clouds add up; dim each so the overlap does not burn out
    const overlap = 1 - sstep(0, 0.5, Math.abs(L.rects[0].x - L.rects[1].x) / Math.max(1, CW * 0.25));
    const gain = 1.7 - 0.5 * overlap;   // fewer points than the comparison view (16,000 against 24,000), so each a little brighter
    BR.forEach((b, k) => {
      const r = L.rects[k], asp = r.w / r.h, fit = Math.max(1.0, 1.25 / asp), dist = 2.75 * fit * L.zoom;
      gl.uniform1f(U.uDist, dist);
      gl.uniformMatrix4fv(U.uMVP, false, new Float32Array(mul(persp(0.62, asp, 0.1, 20), mul(trans(-dist), mul(rotX(pitch), rotY(yaw))))));
      gl.uniform4f(U.uRect, ((r.x + r.w / 2) / CW) * 2 - 1, 1 - ((r.y + r.h / 2) / CH) * 2, r.w / CW, r.h / CH);
      gl.uniform3fv(U.uC0, b.c0); gl.uniform3fv(U.uC1, b.c1); gl.uniform1f(U.uGain, gain * b.gain);   // violet reads darker than gold
      gl.uniform1f(U.uActive, 0); gl.uniform1f(U.uSize, Math.max(scrollMode ? 1.6 : 2.0, r.h / 260)); bind(b.outline); gl.drawArrays(gl.POINTS, 0, b.outline.n);
      if (rec) { const a = active(rec, b.key); gl.uniform1f(U.uActive, 1); gl.uniform1f(U.uSize, Math.max(2.2, r.h / 170)); bind(a); gl.drawArrays(gl.POINTS, 0, a.n); }
    });
    return L;
  }
  function loop(now) {
    if (!running) return;
    const L = draw(now);
    if (!L || reduced || document.hidden) { running = false; return; }   // stop when nothing is on screen; wake() restarts
    requestAnimationFrame(loop);
  }
  function wake() { if (running || lost || document.hidden) return; running = true; requestAnimationFrame(loop); }
  addEventListener("scroll", () => { if (reduced) { if (!running) requestAnimationFrame((t) => draw(t)); } else wake(); }, { passive: true });
  addEventListener("resize", () => { resize(); if (reduced) requestAnimationFrame((t) => draw(t)); else wake(); });
  document.addEventListener("visibilitychange", wake);
  // after leaving the hero, the comparison view must be fully visible even when no frame runs
  addEventListener("pagehide", () => { stage.style.opacity = ""; });
  resize(); wake();
  if (reduced) setTimeout(() => requestAnimationFrame((t) => draw(t)), 300);   // redraw once the comparison view has set its stimulus
})();
