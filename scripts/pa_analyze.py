"""Analysis for docs/analysis_plan_pacheco.md, exactly as frozen there.
  python scripts/pa_analyze.py --h5 FILE --neuropil DIR [--sim results/pacheco/sim] [--out results/pacheco]
-> <out>/results.json   (nothing is printed before the file is written)
The recorded file is untrusted data: it is read in place, nothing in it is executed."""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp, h5py
from scipy import stats
import x3_common as C3

ap = argparse.ArgumentParser(); ap.add_argument('--h5', required=True); ap.add_argument('--neuropil', required=True)
ap.add_argument('--sim', default='results/pacheco/sim'); ap.add_argument('--out', default='results/pacheco'); a = ap.parse_args(); sim = Path(a.sim); out = Path(a.out)
meta = {b: json.load(open(sim / f'meta_{b}.json')) for b in ('flywire', 'male')}; rates = meta['flywire']['rates']; ntr = meta['flywire']['trials']; sec = meta['flywire']['seconds']
trip = {str(r): {b: int(sum(row['ignited_at_step'] is not None for row in meta[b]['rows'] if row['rate'] == r)) for b in meta} for r in rates}
usable = [r for r in rates if not any(trip[str(r)].values())]
res = dict(plan='docs/analysis_plan_pacheco.md', rates=rates, trials_tripping_guard=trip, driven={b: meta[b]['driven_per_zone_left_right'] for b in meta})
if not usable:
    res.update(testable=False); json.dump(res, open(out / 'results.json', 'w'), indent=1); print('not testable: every rate trips the guard'); raise SystemExit(0)
r_use = max(usable); k0 = rates.index(r_use) * ntr
rate = {b: np.asarray(sp.load_npz(sim / f'counts_{b}.npz')[k0:k0 + ntr].mean(0)).ravel() / sec for b in meta}
B = C3.load3(('flywire', 'male'), rule='none'); fw, ma = B['flywire'], B['male']; N = fw.n; driven = np.load(sim / 'driven_flywire.npy')

# ---- recorded file: labels only (counts of regions, response-type labels) -----------------------------------------
with h5py.File(a.h5, 'r') as f:
    g = f['dataset']; fly = np.asarray(g['fly_index_per_roi'][()]).ravel().astype(int); npl = np.asarray(g['neuropil_index_per_roi'][()]).ravel().astype(int)
    lab = np.asarray(g['response_type_label_per_roi'][()]).ravel().astype(int); pnames = [v.decode() for v in g['neuropil_full_names'][()]]

# ---- neuropil weights of FlyWire neurons ---------------------------------------------------------------------------
norm = lambda s: s.replace('_', '').upper(); base = lambda n: n.rsplit('_', 1)[0] if n.rsplit('_', 1)[-1] in ('L', 'R') else n
pos = pd.Series(np.arange(N), index=np.asarray(fw.con.ids)); tabs = []
for kind in ('pre', 'post'):
    t = pd.read_feather(f'{a.neuropil}/per_neuron_neuropil_count_{kind}_783.feather'); idc = [c for c in t.columns if 'root' in c][0]
    t = t[t[idc].isin(pos.index)]; tabs.append(pd.DataFrame(dict(i=pos.loc[t[idc].values].values, b=t['neuropil'].astype(str).map(base).map(norm).values, c=t['count'].values)))
t = pd.concat(tabs); fw_bases = set(t['b'])
names = [p for p in pnames if norm(p) in fw_bases]; col = {norm(p): j for j, p in enumerate(names)}; J = len(names)
t = t[t['b'].isin(col)]; W = sp.coo_matrix((t['c'].values.astype(float), (t['i'].values, t['b'].map(col).values)), shape=(N, J)).tocsr()
size = np.asarray(W.sum(0)).ravel()

# ---- hop distance from the stimulated neurons through connections of at least five synapses, capped at 6 ----------
AT = (abs(fw.con.counts) >= 5).astype(np.int32).T.tocsr(); dist = np.full(N, 6); cur = np.zeros(N, bool); cur[driven] = True; dist[cur] = 0; seen = cur.copy()
for h in range(1, 6):
    nxt = (np.asarray(AT @ cur.astype(np.int32)).ravel() > 0) & ~seen
    if not nxt.any(): break
    dist[nxt] = h; seen |= nxt; cur = nxt

active = rate['flywire'] >= 1.0; und = np.ones(N, bool); und[driven] = False
m_where = np.asarray(W.T @ active.astype(float)).ravel(); m_where_nostim = np.asarray(W.T @ (active & und).astype(float)).ravel()
anat = np.asarray(W.T @ (dist <= 2).astype(float)).ravel(); meanhop = np.asarray(W.T @ dist.astype(float)).ravel() / np.maximum(size, 1)
pidx = {p: i + 1 for i, p in enumerate(pnames)}; roi = np.array([int((npl == pidx[p]).sum()) for p in names])

# ---- recorded variability between flies: one minus the mean cosine between flies' response-type distributions -----
nlab = int(lab.max()); v_rec = np.full(J, np.nan); n_flies = np.zeros(J, int); med_rois = np.full(J, np.nan)
for j, p in enumerate(names):
    m = npl == pidx[p]; H = []; cnt = []
    for k in np.unique(fly[m]):
        l = lab[m & (fly == k)]
        if len(l) >= 5: H.append(np.bincount(l, minlength=nlab + 1)[1:] / len(l)); cnt.append(len(l))
    n_flies[j] = len(H)
    if len(H) >= 10:
        H = np.array(H); Hn = H / np.linalg.norm(H, axis=1, keepdims=True); C = Hn @ Hn.T; iu = np.triu_indices(len(H), 1)
        v_rec[j] = 1 - float(C[iu].mean()); med_rois[j] = float(np.median(cnt))

# ---- model difference between the two connectomes, per neuropil ---------------------------------------------------
def type_rates(b, r):
    ct = np.asarray(b.cell_type, dtype=str); ok = (ct != '') & ~np.asarray(b.sensory, bool)
    return pd.Series(r[ok]).groupby(ct[ok]).mean()
tf, tm = type_rates(fw, rate['flywire']), type_rates(ma, rate['male']); shared = np.array(sorted(set(tf.index) & set(tm.index))); xf, xm = tf.loc[shared].values, tm.loc[shared].values
ctf = np.asarray(fw.cell_type, dtype=str); tl = {s: i for i, s in enumerate(shared)}; okf = np.array([c in tl for c in ctf]) & ~np.asarray(fw.sensory, bool); ii = np.flatnonzero(okf)
P = sp.coo_matrix((np.ones(len(ii)), (ii, [tl[c] for c in ctf[ii]])), shape=(N, len(shared))).tocsr(); Wt = np.asarray((P.T @ W).todense())
d_mod = np.full(J, np.nan); n_types = np.zeros(J, int)
for j in range(J):
    w = Wt[:, j]; k = (w > 0) & ((xf > 0) | (xm > 0)); n_types[j] = int(k.sum())
    if k.sum() >= 20:
        w_, x, y = w[k] / w[k].sum(), xf[k], xm[k]; mx, my = (w_ * x).sum(), (w_ * y).sum(); vx, vy = (w_ * (x - mx) ** 2).sum(), (w_ * (y - my) ** 2).sum()
        if vx > 0 and vy > 0: d_mod[j] = 1 - float((w_ * (x - mx) * (y - my)).sum() / np.sqrt(vx * vy))


def pspear(x, y, covs=()):
    """Spearman correlation of x and y, partial on covs; one-sided p for a positive correlation."""
    k = np.isfinite(x) & np.isfinite(y)
    for c in covs: k &= np.isfinite(c)
    n = int(k.sum()); df = n - 2 - len(covs)
    if df < 3: return dict(n=n, r=None, p_one_sided=None, df=df)
    R = [stats.rankdata(np.asarray(v, float)[k]) for v in (x, y) + tuple(covs)]; C = np.column_stack([np.ones(n)] + R[2:])
    rx = R[0] - C @ np.linalg.lstsq(C, R[0], rcond=None)[0]; ry = R[1] - C @ np.linalg.lstsq(C, R[1], rcond=None)[0]
    r = float((rx @ ry) / np.sqrt((rx @ rx) * (ry @ ry))); tt = r * np.sqrt(df / max(1 - r * r, 1e-12))
    return dict(n=n, r=round(r, 4), p_one_sided=float(stats.t.sf(tt, df)), df=df)

roi_f, lsize = roi.astype(float), np.log(np.maximum(size, 1)); lmed = np.log(med_rois)
T = dict(P1=pspear(roi_f, m_where, (lsize,)), P2=pspear(roi_f, m_where, (lsize, anat)), anatomy_alone=pspear(roi_f, anat, (lsize,)),
         P1_stimulated_neurons_excluded=pspear(roi_f, m_where_nostim, (lsize,)), raw_spearman_where=pspear(roi_f, m_where),
         V1=pspear(d_mod, v_rec), V2=pspear(d_mod, v_rec, (meanhop, lmed)), variability_vs_hop=pspear(v_rec, meanhop), model_difference_vs_hop=pspear(d_mod, meanhop))
hold = lambda e, a_: bool(e['r'] is not None and e['r'] > 0 and e['p_one_sided'] < a_)
res.update(testable=True, rate_used=r_use, n_neuropils=J, neuropils_unmatched=[p for p in pnames if p not in names], model=dict(
               flywire_neurons_active=int(active.sum()), flywire_neurons=N, male_neurons_active=int((rate['male'] >= 1.0).sum()), male_neurons=int(ma.n),
               reached_within_2_hops=int((dist <= 2).sum()), shared_types=int(len(shared))),
           tests=T, verdicts=dict(P1=hold(T['P1'], 0.01), P2=hold(T['P2'], 0.05), V1=hold(T['V1'], 0.05), V2=hold(T['V2'], 0.05)),
           table=[dict(neuropil=p, regions=int(roi[j]), size=float(size[j]), model_where=float(m_where[j]), model_share=round(float(m_where[j] / max(size[j], 1)), 4),
                       anatomy_share=round(float(anat[j] / max(size[j], 1)), 4), mean_hop=round(float(meanhop[j]), 3), flies=int(n_flies[j]),
                       recorded_variability=None if not np.isfinite(v_rec[j]) else round(float(v_rec[j]), 4), median_regions_per_fly=None if not np.isfinite(med_rois[j]) else float(med_rois[j]),
                       model_difference=None if not np.isfinite(d_mod[j]) else round(float(d_mod[j]), 4), types=int(n_types[j])) for j, p in enumerate(names)])
json.dump(res, open(out / 'results.json', 'w'), indent=1)
print('written', out / 'results.json', '| rate used', r_use)
