"""Per-neuron activity in 3D for the site's brain view.

For each single-channel stimulus of the official rerun (the highest-rate instance per channel, as in
extract_responses.py) and each simulated side, writes the neurons that spiked in FlyWire and in the male CNS, with
their soma positions and their rate (mean of the trials, spikes per second). Also writes a random sample of all
neurons as the brain's outline.

Inputs: results/crossanimal_official/{library,meta_*}.json and counts_*.npz (rows = mixture * trials + trial,
columns = neurons in model order); FlyWire annotations (Schlegel et al., soma_x/y/z) and the male CNS body
annotations (somaLocation). Neuron order is rebuilt the way flyalign.brains builds it and checked against the
column count of the counts matrices. No connectome weights are loaded.

Output: site/data/brain3d.js (window.FLYALIGN_BRAIN3D). Positions are quantised to 0..4095 per axis after each
brain is centred and scaled on its own; the two brains are in different coordinate systems and are not registered
to each other, so only their overall shape is comparable, not exact positions.
"""
import argparse, base64, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--fw", required=True, help="folder with Completeness_783.csv and Supplemental_file1_neuron_annotations.tsv")
ap.add_argument("--male", required=True, help="folder with body-annotations-male-cns-v1.0-minconf-0.5.feather")
ap.add_argument("--outline", type=int, default=24000, help="neurons sampled per brain for the outline")
ap.add_argument("--out", default=str(ROOT / "site/data/brain3d.js"))
a = ap.parse_args()
res = ROOT / "results/crossanimal_official"
rng = np.random.default_rng(783)

# ---- FlyWire: model order = Completeness_783.csv rows; positions from the annotation table by root id
comp = pd.read_csv(Path(a.fw) / "Completeness_783.csv")
fw_ids = comp.iloc[:, 0].to_numpy(np.int64)
ann = pd.read_csv(Path(a.fw) / "Supplemental_file1_neuron_annotations.tsv", sep="\t", usecols=["root_id", "soma_x", "soma_y", "soma_z", "side"],
                  dtype={"root_id": np.int64}, low_memory=False).drop_duplicates("root_id").set_index("root_id")
ann = ann.reindex(fw_ids)
fw_xyz = np.stack([ann.soma_x, ann.soma_y, ann.soma_z], 1).astype(float)          # cell bodies only; see the partner rule below
fw_xyz *= [4, 4, 40]                                                # FlyWire voxels: 4 x 4 x 40 nm
fw_left = (ann.side == "left").to_numpy()

# ---- male CNS: model order as Brain.malecns_official (annotated bodies with a superclass, by bodyId, no vnc*/ENS)
m = pd.read_feather(Path(a.male) / "body-annotations-male-cns-v1.0-minconf-0.5.feather", columns=["bodyId", "superclass", "somaLocation", "tosomaLocation", "somaSide", "rootSide"])
m = m[m["superclass"].fillna("") != ""].drop_duplicates("bodyId").sort_values("bodyId")
sc = m["superclass"].astype(str)
m = m[~(sc.str.startswith("vnc") | (sc == "ENS"))]
loc = m["somaLocation"].where(m["somaLocation"].notna(), m["tosomaLocation"])
ma_xyz = np.array([np.asarray(v, float) if v is not None and len(v) == 3 else [np.nan] * 3 for v in loc])
ma_xyz *= 8                                                         # male CNS voxels: 8 nm isotropic
ma_left = (m["somaSide"].fillna(m["rootSide"]) == "L").to_numpy()
ma_brain = ~m["superclass"].astype(str).str.contains("ascending").to_numpy()   # ascending neurons have somata in the cord

N = {"flywire": len(fw_ids), "male": len(m)}
for b in N:
    shp = sp.load_npz(res / f"counts_{b}_left.npz").shape
    if shp[1] != N[b]:
        sys.exit(f"neuron order mismatch for {b}: {N[b]} rebuilt, {shp[1]} in counts")


def normalise(xyz, left, core):
    """Scale so the 1st..99th percentile box of the core neurons fits [-1, 1]; brain's left at negative x.
    Points more than 15 % outside that box on any axis (somata in the neck or cord) are dropped from the view."""
    ok = np.isfinite(xyz).all(1)
    lo, hi = np.percentile(xyz[ok & core], 1, 0), np.percentile(xyz[ok & core], 99, 0)
    c = (lo + hi) / 2; s = (hi - lo).max() / 2
    p = (xyz - c) / s
    if np.nanmean(p[ok & left, 0]) > np.nanmean(p[ok & ~left, 0]):
        p[:, 0] *= -1
    lim = 1.15 * np.maximum(np.abs(lo - c), np.abs(hi - c)) / s          # per-axis box, 15 % beyond the core
    ok &= (np.abs(p) <= lim).all(1)
    return p, ok


P = {}; OK = {}
P["flywire"], OK["flywire"] = normalise(fw_xyz, fw_left, np.ones(len(fw_left), bool))
P["male"], OK["male"] = normalise(ma_xyz, ma_left, ma_brain)

# Neurons with no cell body in the brain (sensory neurons: none recorded; ascending neurons: body in the cord) are
# drawn at the synapse-weighted centre of the cell bodies of their postsynaptic partners, by the same rule in both
# brains. Only neurons that fire for some single-channel stimulus are placed this way; the outline uses cell bodies only.
ever = {}
for b in N:
    e = np.zeros(N[b], bool)
    for side in ("left", "right"):
        e[np.unique(sp.load_npz(res / f"counts_{b}_{side}.npz").tocsr().indices)] = True
    ever[b] = e
SOMA = {b: OK[b].copy() for b in N}
placed = {}


def place(b, pre, post, w):
    need = ever[b] & ~SOMA[b]
    k = need[pre] & SOMA[b][post]
    pre, post, w = pre[k], post[k], w[k].astype(float)
    acc = np.zeros((N[b], 3)); tot = np.zeros(N[b])
    for d in range(3):
        acc[:, d] = np.bincount(pre, w * P[b][post, d], minlength=N[b])
    tot = np.bincount(pre, w, minlength=N[b])
    got = need & (tot > 0)
    P[b][got] = acc[got] / tot[got, None]; OK[b][got] = True
    placed[b] = int(got.sum())


import pyarrow.parquet as pq, pyarrow.feather as feather, pyarrow.compute as pc
t = pq.read_table(Path(a.fw) / "Connectivity_783.parquet", columns=["Presynaptic_ID", "Postsynaptic_ID", "Presynaptic_Index", "Postsynaptic_Index", "Connectivity"])
pi, qi = t.column("Presynaptic_Index").to_numpy(), t.column("Postsynaptic_Index").to_numpy()
assert (fw_ids[pi[:1000]] == t.column("Presynaptic_ID").to_numpy()[:1000]).all() and (fw_ids[qi[:1000]] == t.column("Postsynaptic_ID").to_numpy()[:1000]).all()
place("flywire", pi, qi, t.column("Connectivity").to_numpy()); del t, pi, qi

ma_ids = m["bodyId"].to_numpy(np.int64)
need_ids = ma_ids[ever["male"] & ~SOMA["male"]]
import pyarrow as pa
vs = pa.array(need_ids)
parts = []
for batch in feather.read_table(Path(a.male) / "connectome-weights-male-cns-v1.0-minconf-0.5.feather", memory_map=True).to_batches(max_chunksize=5_000_000):
    k = pc.is_in(batch.column(0), value_set=vs)
    f = batch.filter(k)
    if f.num_rows:
        parts.append((f.column(0).to_numpy(), f.column(1).to_numpy(), f.column(2).to_numpy()))
pre = np.concatenate([x[0] for x in parts]); post = np.concatenate([x[1] for x in parts]); w = np.concatenate([x[2] for x in parts])
ip = np.searchsorted(ma_ids, pre); iq = np.searchsorted(ma_ids, post); ip[ip == len(ma_ids)] = 0; iq[iq == len(ma_ids)] = 0
ok = (ma_ids[ip] == pre) & (ma_ids[iq] == post)
place("male", ip[ok], iq[ok], w[ok])
print("placed at partner centre:", placed)

# FlyWire image axes: x lateral, y ventral-down, z anterior-posterior. Display: y up, so flip y in both.
for b in P:
    P[b][:, 1] *= -1

q = lambda p: np.clip(np.rint((p + 1.15) / 2.3 * 4095), 0, 4095).astype(np.uint16)
b64 = lambda arr: base64.b64encode(np.ascontiguousarray(arr).tobytes()).decode()

lib = json.load(open(res / "library.json")); mixtures = lib["mixtures"]
# a trial is in the second (busy) state when more than this many neurons spike: the rule of docs/banc_diagnosis.md
SWITCH = json.load(open(ROOT / "results/banc_diag/diag.json"))["on_threshold_active_neurons"]
singles = {}
for i, x in enumerate(mixtures):
    if x["kind"] == "single" and (x["channels"][0] not in singles or x["rates"][0] > mixtures[singles[x["channels"][0]]]["rates"][0]):
        singles[x["channels"][0]] = i

out = dict(generated_by="site/build/extract_brain3d.py",
           note="Simulated activity (Shiu et al. 2024 LIF model), spikes per second per neuron, mean of the trials. "
                "Soma positions from the FlyWire and male CNS annotations; neurons without a cell body in the brain (sensory, ascending) are placed at the synapse-weighted centre of their targets' cell bodies. Each brain is scaled on its own and the two are not registered.",
           quant=dict(offset=-1.15, scale=2.3 / 4095), brains={}, stimuli=[])
for b in ("flywire", "male"):
    idx = np.flatnonzero(SOMA[b]); pick = np.sort(rng.choice(idx, size=min(a.outline, len(idx)), replace=False))
    out["brains"][b] = dict(n_neurons=int(N[b]), n_outline=int(len(pick)), outline=b64(q(P[b][pick])))

for side in ("left", "right"):
    M = {}; T = {}
    for b in ("flywire", "male"):
        meta = json.load(open(res / f"meta_{b}_{side}.json")); assert [x["id"] for x in meta["items"]] == [x["id"] for x in mixtures]
        M[b] = sp.load_npz(res / f"counts_{b}_{side}.npz").tocsr(); T[b] = (meta["trials"], meta["seconds"])
        M[b + "_ign"] = [x["ignited_at_step"] is not None for x in meta["items"]]
    for ch in sorted(singles):
        i = singles[ch]; rec = dict(channel=ch, side=side, rate_hz=mixtures[i]["rates"][0])
        for b in ("flywire", "male"):
            tr, sec = T[b]
            r = np.asarray(M[b][i * tr:(i + 1) * tr].mean(0)).ravel() / sec
            act = np.flatnonzero((r > 0) & OK[b])
            act = act[np.argsort(-r[act])]
            per_trial = np.diff(M[b][i * tr:(i + 1) * tr].indptr)                  # neurons with a spike, each trial
            rec[b] = dict(n_active=int((r > 0).sum()), ignited=bool(M[b + "_ign"][i]), trial_active=[int(v) for v in per_trial],
                          switched=bool((per_trial > SWITCH).any()),
                          pos=b64(q(P[b][act])), hz=b64(np.clip(np.rint(r[act] * 10), 0, 65535).astype(np.uint16)))
        out["stimuli"].append(rec)

Path(a.out).parent.mkdir(parents=True, exist_ok=True)
Path(a.out).write_text("// generated by site/build/extract_brain3d.py from results/crossanimal_official; do not edit\nwindow.FLYALIGN_BRAIN3D = "
                       + json.dumps(out, separators=(",", ":")) + ";\n", encoding="utf-8", newline="\n")
act = [(s["channel"], s["side"], s["flywire"]["n_active"], s["male"]["n_active"]) for s in out["stimuli"]]
print("switched records:", [(x["channel"], x["side"], b) for x in out["stimuli"] for b in ("flywire", "male") if x[b]["switched"]])
print("wrote", a.out, Path(a.out).stat().st_size // 1024, "KB;", len(act), "stimulus records; active neurons median",
      int(np.median([x[2] for x in act])), "FlyWire,", int(np.median([x[3] for x in act])), "male CNS")
