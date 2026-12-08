"""Short looping animation of the response explorer for a social-media post, from site/data/responses.json and
site/data/scores.json (no number typed here).  Each frame is one held-out stimulus channel: the target connectome's
simulated response per cell type (ring), the "assume alike" prediction and the cell-type reduction given the target's wiring, with the
correlation of each over all analysed units.  The last frame gives the medians over all held-out stimuli.

  python -I site/build/make_gif.py [--direction 0] [--n 8]  -> site/assets/flyalign_loop.gif  (needs matplotlib, Pillow)"""
import argparse, json, io
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(); ap.add_argument("--direction", type=int, default=0); ap.add_argument("--n", type=int, default=8)
ap.add_argument("--out", default=str(ROOT / "site/assets/flyalign_loop.gif")); a = ap.parse_args()
R = json.load(open(ROOT / "site/data/responses.json", encoding="utf-8")); S = json.load(open(ROOT / "site/data/scores.json", encoding="utf-8"))
d = R["directions"][a.direction]
WING, INK, INK2, VEIN, GRID = "#F4F7F6", "#1D2421", "#4A544F", "#6B4F2E", "#CFC3B0"
ALIKE, WIRING, STIM, EYE = "#B07A1E", "#00849E", "#7A52B8", "#A3242B"
plt.rcParams.update({"font.family": ["Candara", "Segoe UI", "DejaVu Sans"], "font.size": 13, "text.color": INK,
                     "axes.edgecolor": VEIN, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK})

# the stimuli with the most active units and a defined score for every predictor, in channel order
ok = [s for s in d["stimuli"] if "scores" in s and all(v is not None for v in s["scores"].values())]
pick = sorted(sorted(ok, key=lambda s: -s["n_active_units"])[:a.n], key=lambda s: s["channel"])


def frame(s):
    fig = plt.figure(figsize=(8, 8), dpi=100, facecolor=WING)
    fig.text(0.05, 0.945, f"Moving a stimulus from the {d['source']} model to the {d['target']} model", fontsize=19, weight="bold")
    fig.text(0.05, 0.905, f"Stimulus: {s['channel']} ({R['channels'][s['channel']]['cell_class']} neurons), {s['rate_hz']} Hz, "
                          f"channel not used for fitting", fontsize=12.5, color=INK2)
    fig.text(0.05, 0.875, "Simulated activity (Shiu et al. 2024 model), not recordings.", fontsize=11, color=INK2)
    ax = fig.add_axes([0.30, 0.22, 0.64, 0.62], facecolor=WING)
    n = min(14, len(s["units"])); idx = np.argsort(-np.array(s["target_hz"]))[:n]
    y = np.arange(n)[::-1]
    names = [s["units"][i].split("|")[0] + ("" if s["units"][i].endswith("|stim") else " (other side)") for i in idx]
    tgt = np.array(s["target_hz"])[idx]; al = np.array(s["source_hz"])[idx]; wm = np.array(s["stimulus_only_hz"])[idx]
    for yy, t, w in zip(y, tgt, wm):
        ax.plot([w, t], [yy, yy], color=STIM, alpha=.35, lw=2, zorder=1)
    ax.scatter(al, y, s=70, color=ALIKE, edgecolor=WING, lw=1.5, zorder=3, label="assume matched cell types respond alike")
    ax.scatter(wm, y, s=70, marker="s", color=STIM, edgecolor=WING, lw=1.5, zorder=3, label="cell-type reduction given the target's wiring")
    ax.scatter(tgt, y, s=150, facecolor="none", edgecolor=INK, lw=2, zorder=4, label=f"{d['target']} simulated response")
    ax.set_yticks(y, names, fontsize=11.5); ax.set_xlabel("spikes per second, per neuron")
    ax.grid(axis="x", color=GRID, lw=1); ax.set_axisbelow(True)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.set_xlim(0, max(1, tgt.max(), al.max(), wm.max()) * 1.08)
    fig.legend(loc="lower left", bbox_to_anchor=(0.02, 0.0), frameon=False, ncol=1, fontsize=11.5)
    sc = s["scores"]
    fig.text(0.68, 0.100, "match across all cell types", fontsize=11.5, color=INK2)
    fig.text(0.68, 0.060, f"assume alike  {sc['assume_alike']:.2f}", fontsize=14, color=ALIKE, weight="bold")
    fig.text(0.68, 0.022, f"reduction  {sc['stimulus_only']:.2f}", fontsize=14, color=STIM, weight="bold")
    return fig


def summary():
    p = next(x for x in S["directions"] if x["source"] == d["source"] and x["side"] == d["side"])["predictors"]
    lo = min(x["predictors"]["assume_alike"] for x in S["directions"]); hi = max(x["predictors"]["assume_alike"] for x in S["directions"])
    wl = min(x["predictors"]["stimulus_only"] for x in S["directions"]); wh = max(x["predictors"]["stimulus_only"] for x in S["directions"])
    il = min(x["within_target"] for x in S["directions"]); ih = max(x["within_target"] for x in S["directions"])
    fig = plt.figure(figsize=(8, 8), dpi=100, facecolor=WING)
    fig.text(0.07, 0.86, "Over all held-out stimuli,\nin all four directions:", fontsize=26, weight="bold", va="top")
    fig.text(0.07, 0.64, f"assume alike  {lo:.2f} to {hi:.2f}", fontsize=24, color=ALIKE, weight="bold")
    fig.text(0.07, 0.55, f"reduction, moved across  {wl:.2f} to {wh:.2f}", fontsize=24, color=STIM, weight="bold")
    fig.text(0.07, 0.48, f"same reduction fitted on the target itself  {il:.2f} to {ih:.2f}", fontsize=15, color=INK)
    fig.text(0.07, 0.41, "Median correlation with the target's simulated response\nacross cell types.", fontsize=14, color=INK2, va="top")
    fig.text(0.07, 0.27, "Simulated only. One pair of connectomes (FlyWire and the male CNS);\na third connectome and tests against recorded activity did not pass.\nWeak three or more synapses from the stimulus.",
             fontsize=13, color=INK, va="top")
    fig.text(0.07, 0.08, "flyalign: open code, tools and data pipeline", fontsize=14, color=EYE)
    return fig


frames = []
for f in [frame(s) for s in pick] + [summary()]:
    buf = io.BytesIO(); f.savefig(buf, format="png", facecolor=WING); plt.close(f)
    frames.append(Image.open(buf).convert("RGB").quantize(colors=64, method=Image.Quantize.MEDIANCUT))
dur = [2200] * (len(frames) - 1) + [4200]
frames[0].save(a.out, save_all=True, append_images=frames[1:], duration=dur, loop=0, optimize=True)
print("wrote", a.out, Path(a.out).stat().st_size // 1024, "KB,", len(frames), "frames:", [s["channel"] for s in pick])
