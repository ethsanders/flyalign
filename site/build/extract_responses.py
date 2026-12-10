"""Per-cell-type responses for the website's visualization, from the study's saved simulations.

Reads the spike counts of the main study (results/crossanimal_official: FlyWire v783 and male CNS v1.0, each
stimulated on the left and on the right with the same 180 stimuli) and the public connectome files, and writes
site/data/responses.json: for every single-channel stimulus (the higher-rate repeat of each of the 25 channels) and
each of the four primary directions, the simulated response of both connectomes per (cell type, side) unit, the
"assume matched types respond alike" prediction (= the source's response), the wiring model (W_diff) and the
reduction (S_forward; stored under the older key name "stimulus_only", though it runs through the target's wiring), each fitted on the folds that do not contain the stimulus, as in scripts/xa_controls.py
(logic copied, not imported, so the frozen analysis scripts are untouched).

Before writing anything it recomputes the controls study's medians over all test stimuli for no correction, W_diff
and S_forward and stops unless they equal results/controls/results.json to 4 decimals: the numbers on the site are
the study's numbers, not new ones.

  python -I site/build/extract_responses.py --fw DATA/flywire783 --male DATA/malecns1.0   (about 10 minutes, 16 GB RAM)
DATA folders as made by `flyalign download`.  Male side labels follow the study's default rule ('wiring_matched':
the types listed in results/sideflip/results.json are relabelled)."""
import argparse, json, sys
from pathlib import Path
import numpy as np, scipy.sparse as sp

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from flyalign.brains import Brain, shared_types, frame_order      # noqa: E402
from flyalign import translate as tr                                # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--fw", required=True); ap.add_argument("--male", required=True)
ap.add_argument("--res", default=str(ROOT / "results/crossanimal_official")); ap.add_argument("--out", default=str(ROOT / "site/data/responses.json"))
ap.add_argument("--top", type=int, default=24, help="units shown per stimulus")
a = ap.parse_args(); res = Path(a.res)

fw = Brain.flywire(a.fw, Path(a.fw) / "Supplemental_file1_neuron_annotations.tsv", "783")
ma = Brain.malecns_official(a.male); ma.calibrate_to(fw, shared_types(fw, ma))
flipped = [r["type"] for r in json.load(open(ROOT / "results/sideflip/results.json"))["flipped"]]
m = np.isin(ma.cell_type, flipped) & (ma.side >= 0); ma.side = ma.side.copy(); ma.side[m] = 1 - ma.side[m]
B = dict(flywire=fw, male=ma); SIDES = ("left", "right")

lib = json.load(open(res / "library.json")); mixtures = lib["mixtures"]; nm = len(mixtures)
fold = np.array([x["fold"] for x in mixtures]); kind = np.array([x["kind"] for x in mixtures]); nfold = len(lib["folds"])
types = np.array(sorted((set(fw.cell_type) | set(ma.cell_type)) - {""})); T = len(types); lut = {t: i for i, t in enumerate(types)}
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, "all")[1].reshape(T, 2); n_ro = b.group_matrix(types, "readout")[1].reshape(T, 2)
    elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])
inst = {}
for bname, b in B.items():
    P, n_all = b.group_matrix(types, "all"); S, _ = b.group_wiring(types); chan = b.sensory_channels(5)
    for si, sname in enumerate(SIDES):
        meta = json.load(open(res / f"meta_{bname}_{sname}.json")); assert [i["id"] for i in meta["items"]] == [x["id"] for x in mixtures]
        M = sp.load_npz(res / f"counts_{bname}_{sname}.npz").tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta["seconds"])[:, o].reshape(nm, meta["trials"], 2 * T)
        nom = np.zeros((nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib["channels"]}
        for mi, x in enumerate(mixtures):
            for c, r in zip(x["channels"], x["rates"]): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
        inst[(bname, sname)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=np.array([i["ignited_at_step"] is not None for i in meta["items"]]))


def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1):
        R = np.where(fixed, gain * nom, sl * np.maximum(tr.drive(R, S, n) - th, 0))
    return R


def r4(v):
    """Rounded score, or None where it is undefined (a correlation with a silent response)."""
    return round(float(v), 4) if np.isfinite(v) else None


def run_pair(src, tgt):
    A, Bt = inst[src], inst[tgt]; ok = ~(A["ign"] | Bt["ign"]); Xf = A["F"].mean(1); Yall = Bt["F"]
    U = elig & ((A["F"][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1)
    Ds = tr.drive(Xf, A["S"], A["n"])[:, U]
    pred = {k: np.full((nm, U.sum()), np.nan) for k in ("W_diff", "S_forward")}; fits = {}
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != "reserved")
        th, sl = tr.fit_transfer(Ds[fit], Xu[fit])
        mk = A["nom"][fit] > 0; gain = float((Xf[fit][mk] * A["nom"][fit][mk]).sum() / max((A["nom"][fit][mk] ** 2).sum(), 1e-30))
        pred["W_diff"][te] = tr.wiring_predict(Xf[te], U, A["S"], A["n"], Bt["S"], Bt["n"], th, sl, 2, "diff")
        pred["S_forward"][te] = s_forward(Bt["nom"][te], Bt["S"], Bt["n"], th, sl, gain, 2)[:, U]
        fits[f] = dict(theta=round(th, 3), slope=round(sl, 6), gain=round(gain, 4))
    sc = dict(r0_anatomical=tr.primary(Xu, Ytr), W_diff=tr.primary(pred["W_diff"], Ytr), S_forward=tr.primary(pred["S_forward"], Ytr))
    ceil = tr.corr_rows(Ytr[:, 0], Ytr[:, 1])
    return dict(ok=ok, U=U, Xu=Xu, Y=Y, Ytr=Ytr, pred=pred, sc=sc, ceil=ceil, fits=fits)


ctrl = json.load(open(ROOT / "results/controls/results.json"))["across_primary"]
PAIRS = [(("flywire", "left"), ("male", "left")), (("flywire", "right"), ("male", "right")), (("male", "left"), ("flywire", "left")), (("male", "right"), ("flywire", "right"))]
label = dict(flywire="FlyWire", male="male CNS"); units_all = np.array([f"{t}|stim" for t in types] + [f"{t}|other" for t in types])
singles = {}
for i, x in enumerate(mixtures):
    if x["kind"] == "single" and (x["channels"][0] not in singles or x["rates"][0] > mixtures[singles[x["channels"][0]]]["rates"][0]):
        singles[x["channels"][0]] = i
out = dict(generated_by="site/build/extract_responses.py", source_results=["results/crossanimal_official", "results/controls/results.json"],
           note="Simulated activity of the Shiu et al. 2024 LIF model; rates in Hz per neuron, mean of two trials. Not recorded activity.",
           directions=[], channels={})
cc = fw.info["cell_class"]; fchan = fw.sensory_channels(5)
for c in sorted(singles):
    out["channels"][c] = dict(cell_class=str(cc[fchan[c][0][0]]), n_left=dict(flywire=int(len(fchan[c][0])), male=int(len(ma.sensory_channels(5)[c][0]))))
for (src, tgt), c in zip(PAIRS, ctrl):
    R = run_pair(src, tgt); ok = R["ok"]
    for k in ("r0_anatomical", "W_diff", "S_forward"):                                     # reproduction check
        mine = tr.summarise(R["sc"][k][ok], R["ceil"][ok])["median"]                       # same masking as the study
        if mine != c["medians"][k]:
            sys.exit(f"REPRODUCTION FAILED {src}->{tgt} {k}: {mine} != {c['medians'][k]}")
    d = dict(source=label[src[0]], target=label[tgt[0]], side=src[1], id=f"{src[0]}_{src[1]}__{tgt[0]}_{tgt[1]}",
             n_units=int(R["U"].sum()), medians={k: c["medians"][k] for k in ("r0_anatomical", "W_diff", "S_forward")},
             transfer_per_fold=R["fits"], stimuli=[])
    names = units_all[R["U"]]
    for ch in sorted(singles):
        i = singles[ch]
        if not ok[i]:
            d["stimuli"].append(dict(channel=ch, rate_hz=mixtures[i]["rates"][0], excluded="runaway activity (ignition guard)")); continue
        src_r, tgt_r, wd, sf = R["Xu"][i], R["Y"][i], R["pred"]["W_diff"][i], R["pred"]["S_forward"][i]
        top = np.argsort(-np.maximum.reduce([src_r, tgt_r, wd, sf]))[:a.top]
        top = top[np.maximum.reduce([src_r, tgt_r, wd, sf])[top] > 0]
        rr = lambda v: [round(float(x), 2) for x in v[top]]
        d["stimuli"].append(dict(channel=ch, rate_hz=mixtures[i]["rates"][0], fold=int(fold[i]),
                                 scores=dict(assume_alike=r4(R["sc"]["r0_anatomical"][i]), wiring_model=r4(R["sc"]["W_diff"][i]),
                                             stimulus_only=r4(R["sc"]["S_forward"][i]), trial_to_trial=r4(R["ceil"][i])),
                                 n_active_units=int(((src_r > 0) | (tgt_r > 0)).sum()),
                                 units=[str(u) for u in names[top]], source_hz=rr(src_r), target_hz=rr(tgt_r), wiring_model_hz=rr(wd), stimulus_only_hz=rr(sf)))
    out["directions"].append(d)
    print(d["id"], "reproduced", d["medians"])
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
json.dump(out, open(a.out, "w"), separators=(",", ":"), allow_nan=False)
print("wrote", a.out, Path(a.out).stat().st_size, "bytes")
