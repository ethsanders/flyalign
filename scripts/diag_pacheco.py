"""Exploratory diagnosis of the Pacheco checks, exactly as frozen in docs/analysis_plan_diag_pacheco.md (d38915d).
  (environment of cluster/job_pacheco.sh)  python scripts/diag_pacheco.py --h5 FILE --neuropil DIR
-> results/diag_pacheco/results.json  (and results/diag_pacheco/repro/results.json, the reproduction of pa_analyze).
Runs scripts/pa_analyze.py unchanged (output redirected) for the shared definitions, then the checks.  No p-values for
modified statistics; every coefficient below is descriptive.  The recorded file is read in place as untrusted data."""
import argparse, hashlib, json, runpy, sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp, h5py
from scipy import stats

ap = argparse.ArgumentParser(); ap.add_argument('--h5', required=True); ap.add_argument('--neuropil', required=True)
ap.add_argument('--b4gpu', default='', help='counts npz of the B4-GPU run (FlyWire, JO subsampled); optional'); a = ap.parse_args()
OUT = Path('results/diag_pacheco'); (OUT / 'repro').mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
inputs = [a.h5, f'{a.neuropil}/per_neuron_neuropil_count_pre_783.feather', f'{a.neuropil}/per_neuron_neuropil_count_post_783.feather',
          'results/pacheco/sim/counts_flywire.npz', 'results/pacheco/sim/counts_male.npz', 'results/pacheco/sim/driven_flywire.npy', 'results/pacheco/sim/driven_male.npy',
          'results/baker/sim/counts_flywire_zones.npz', 'results/baker/mapping.json', 'results/baker/results.json', 'results/pacheco/results.json']
R = dict(plan='docs/analysis_plan_diag_pacheco.md', plan_commit='d38915d', inputs={p: sha(p) for p in inputs})

# ---- check 0: run pa_analyze.py unchanged into results/diag_pacheco/repro --------------------------------------------
sys.argv = ['pa_analyze.py', '--h5', a.h5, '--neuropil', a.neuropil, '--out', str(OUT / 'repro')]
G = runpy.run_path('scripts/pa_analyze.py', run_name='__main__')
ref = json.load(open('results/pacheco/results.json')); new = json.load(open(OUT / 'repro' / 'results.json'))
diff = []
for k, v in ref['tests'].items():
    w = new['tests'][k]
    if v['n'] != w['n'] or (v['r'] is None) != (w['r'] is None) or (v['r'] is not None and round(v['r'], 4) != round(w['r'], 4)): diff.append(k)
for x, y in zip(ref['table'], new['table']):
    if x != y: diff.append('table:' + x['neuropil'])
R['check0'] = dict(passed=not diff and ref['verdicts'] == new['verdicts'], differences=diff,
                   r={k: new['tests'][k]['r'] for k in new['tests']}, n={k: new['tests'][k]['n'] for k in new['tests']})
if not R['check0']['passed']:
    json.dump(R, open(OUT / 'results.json', 'w'), indent=1); print('CHECK 0 FAILED', diff); raise SystemExit(1)

g = lambda k: G[k]
fw, ma, W, size, roi, names = g('fw'), g('ma'), g('W'), g('size'), g('roi').astype(float), g('names')
lsize, meanhop, v_rec, lmed, d_mod0, Wt, shared = g('lsize'), g('meanhop'), g('v_rec'), g('lmed'), g('d_mod'), g('Wt'), g('shared')
pspear, type_rates, N, J, driven, und = g('pspear'), g('type_rates'), g('N'), g('J'), g('driven'), g('und')
fly, npl, lab, pidx, nlab = g('fly'), g('npl'), g('lab'), g('pidx'), g('nlab')
sim = Path('results/pacheco/sim'); meta = g('meta'); rates = meta['flywire']['rates']; ntr = meta['flywire']['trials']; sec = meta['flywire']['seconds']
CNT = {b: sp.load_npz(sim / f'counts_{b}.npz').tocsr() for b in ('flywire', 'male')}
def rate_at(b, r, trials=None):
    k0 = rates.index(r) * ntr; t = range(ntr) if trials is None else trials
    return np.asarray(CNT[b][[k0 + i for i in t]].mean(0)).ravel() / sec
r80 = {b: rate_at(b, 80.0) for b in CNT}; assert np.allclose(r80['flywire'], g('rate')['flywire'])
r_of = lambda x: pspear(roi, np.asarray(x, float), (lsize,))['r']
r_full = r_of(g('m_where')); R['r_full_P1'] = r_full; R['r_crit_P1_p01'] = 0.3916
where = lambda act: np.asarray(W.T @ np.asarray(act, float)).ravel()
rk = stats.rankdata
def rank_resid(y, covs):
    C = np.column_stack([np.ones(len(y))] + [rk(c) for c in covs]); ry = rk(y); return ry - C @ np.linalg.lstsq(C, ry, rcond=None)[0]
sp_r = lambda x, y: pspear(np.asarray(x, float), np.asarray(y, float))['r']
table = {t['neuropil']: t for t in ref['table']}

# ---- A1 leave-one-type-out ------------------------------------------------------------------------------------------
act = r80['flywire'] >= 1.0; ctf = np.asarray(fw.cell_type, dtype=str); ids = np.asarray(fw.con.ids)
grp = np.array([c if c else f'untyped:{ids[i]}' for i, c in enumerate(ctf)], dtype=object)
A1 = []
for t in sorted(set(grp[act])):
    m = act & (grp == t); rr = r_of(where(act & ~m)); wt = np.asarray(W[np.flatnonzero(m)].sum(0)).ravel(); top = np.argsort(-wt)[:3]
    A1.append(dict(group=str(t), neurons=int(m.sum()), driven=int(np.isin(np.flatnonzero(m), driven).sum()), mean_rate=round(float(r80['flywire'][m].mean()), 2),
                   r_without=rr, d=round(rr - r_full, 4), top_neuropils=[names[j] for j in top if wt[j] > 0]))
A1.sort(key=lambda e: -e['d']); dpos = sorted([e['d'] for e in A1 if e['d'] > 0], reverse=True)
a1_sup = (A1[0]['d'] >= 0.026) or (sum(dpos[:3]) >= 0.05); a1_ref = all(abs(e['d']) < 0.01 for e in A1)
R['A1'] = dict(groups=A1, n_groups=len(A1), largest_d=A1[0]['d'], top3_positive_sum=round(sum(dpos[:3]), 4),
               reading='supports' if a1_sup else 'refutes' if a1_ref else 'does not decide')

# ---- A2 leave-one-neuropil-out, residuals ---------------------------------------------------------------------------
mw = g('m_where'); e = rank_resid(roi, (lsize, mw)); A2 = []
for j, p in enumerate(names):
    k = np.arange(J) != j; rr = pspear(roi[k], mw[k], (lsize[k],))['r']
    unr = table[p]['model_share'] < 0.001 and table[p]['mean_hop'] >= 3.0
    A2.append(dict(neuropil=p, d=round(rr - r_full, 4), residual=round(float(e[j]), 3), unreached=bool(unr), regions=int(roi[j]), model_share=table[p]['model_share'], mean_hop=table[p]['mean_hop']))
top5 = sorted(A2, key=lambda x: -x['d'])[:5]; nun = sum(x['unreached'] for x in top5)
R['A2'] = dict(neuropils=A2, top5=[x['neuropil'] for x in top5], top5_unreached=nun, n_unreached=sum(x['unreached'] for x in A2),
               reading='supports' if nun >= 4 else 'refutes' if nun <= 1 else 'does not decide')

# ---- A3 readout thresholds ------------------------------------------------------------------------------------------
rf = r80['flywire']; alts = {'any_spike': where(rf > 0), 'rate_weighted': where(rf), 'rate_ge_2Hz': where(rf >= 2), 'rate_ge_5Hz': where(rf >= 5)}
z0 = int((mw == 0).sum()); A3 = {k: dict(r=r_of(v), d=round(r_of(v) - r_full, 4), zero_ties=int((v == 0).sum())) for k, v in alts.items()}
a3_sup = any(A3[k]['d'] >= 0.05 and z0 - A3[k]['zero_ties'] >= 5 for k in ('any_spike', 'rate_weighted')); a3_ref = all(abs(v['d']) <= 0.02 for v in A3.values())
R['A3'] = dict(zero_ties_1Hz=z0, alternatives=A3, reading='supports' if a3_sup else 'refutes' if a3_ref else 'does not decide')

# ---- recorded responses per ROI (z-scored), for A4, C3 -------------------------------------------------------------
with h5py.File(a.h5, 'r') as f:
    d = f['dataset']; Z = np.asarray(d['median_z_scored_signal_per_roi'][()], float); si = np.asarray(d['stimuli_index_vector'][()]).ravel().astype(int)
    ts = np.asarray(d['timestamps'][()]).ravel().astype(float); sex = np.asarray(d['sex_index_per_roi'][()]).ravel().astype(int)
    sexn = [v.decode() for v in d['sex_full_name_string'][()]]; stimn = [v.decode() for v in d['stimuli_name_string'][()]]
o = np.argsort(ts, kind='stable'); Z, si = Z[o], si[o]; resp = np.zeros((3, Z.shape[1])); win_info = []; fallback = 0
for s in (1, 2, 3):
    idx = np.flatnonzero(si == s); runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1); wv = []
    for rn in runs:
        pre = np.flatnonzero(si[:rn[0]] == 0)[-10:]
        if len(pre) == 0: pre = np.flatnonzero(si == 0); fallback += 1
        wv.append(Z[rn].mean(0) - Z[pre].mean(0)); win_info.append(dict(stimulus=stimn[s - 1], start=int(rn[0]), length=int(len(rn)), baseline_points=int(len(pre))))
    resp[s - 1] = np.mean(wv, 0)
best = np.abs(resp).argmax(0); bval = resp[best, np.arange(resp.shape[1])]; classified = np.abs(bval) >= 1; neg = classified & (bval < 0)
in36 = np.isin(npl, [pidx[p] for p in names])

# ---- A4 inhibition invisible ----------------------------------------------------------------------------------------
Cf = fw.con.counts.tocsr(); I = np.asarray(Cf.T @ rf).ravel(); nd = und
low = nd & (rf >= 1) & (rf < 2)
theta = float(np.median(I[low])) if low.sum() >= 5 else float(np.percentile(I[nd & (rf >= 1)], 10))
mw_inh = where((rf >= 1) | (I <= -theta)); r_inh = r_of(mw_inh)
negshare = np.array([neg[in36 & (npl == pidx[p])].sum() / max(classified[in36 & (npl == pidx[p])].sum(), 1) for p in names])
ncls = np.array([classified[in36 & (npl == pidx[p])].sum() for p in names])
h = where(np.maximum(-I, 0)) / np.maximum(where(np.abs(I)), 1e-12)
fneg = float(neg[in36].sum() / max(classified[in36].sum(), 1))
rec_ref = fneg < 0.10; dr = round(r_inh - r_full, 4)
R['A4'] = dict(recorded=dict(rois_in_36=int(in36.sum()), classified=int(classified[in36].sum()), unclassified=int((~classified & in36).sum()), negative=int(neg[in36].sum()),
                             negative_share=round(fneg, 4), negative_share_all_rois=round(float(neg.sum() / max(classified.sum(), 1)), 4),
                             windows=win_info, windows_baseline_fallback=fallback,
                             per_neuropil={p: dict(classified=int(ncls[j]), negative_share=round(float(negshare[j]), 3)) for j, p in enumerate(names)}),
               model=dict(theta=round(theta, 2), n_neurons_1_to_2Hz=int(low.sum()), inhibited_added=int(((I <= -theta) & (rf < 1)).sum()), r_with_inhibited=r_inh, d=dr,
                          zero_ties=int((mw_inh == 0).sum()), inhibited_share_per_neuropil={p: round(float(h[j]), 3) for j, p in enumerate(names)},
                          spearman_inhibited_share_vs_recorded_negative_share=sp_r(np.where(ncls > 0, h, np.nan), np.where(ncls > 0, negshare, np.nan))),
               reading='refutes (recorded side)' if rec_ref else 'supports' if dr >= 0.05 else 'refutes (model side)' if dr <= 0.01 else 'does not decide')

# ---- B: model difference helpers ------------------------------------------------------------------------------------
def xs(rF, rM):
    tf, tm = type_rates(fw, rF), type_rates(ma, rM); return tf.loc[shared].values, tm.loc[shared].values
def dmod(x, y, keep=None):
    d = np.full(J, np.nan); nt = np.zeros(J, int)
    for j in range(J):
        w = Wt[:, j]; k = (w > 0) & ((x > 0) | (y > 0))
        if keep is not None: k &= keep
        nt[j] = int(k.sum())
        if k.sum() >= 20:
            w_ = w[k] / w[k].sum(); xx, yy = x[k], y[k]; mx, my = (w_ * xx).sum(), (w_ * yy).sum(); vx, vy = (w_ * (xx - mx) ** 2).sum(), (w_ * (yy - my) ** 2).sum()
            if vx > 0 and vy > 0: d[j] = 1 - float((w_ * (xx - mx) * (yy - my)).sum() / np.sqrt(vx * vy))
    return d, nt
xf, xm = xs(r80['flywire'], r80['male']); d0, _ = dmod(xf, xm); assert np.allclose(d0, d_mod0, equal_nan=True)
V1r = lambda d: sp_r(d, v_rec); Vset = np.isfinite(d0) & np.isfinite(v_rec); vn = [names[j] for j in np.flatnonzero(Vset)]
R['V1_full'] = V1r(d0); R['V_neuropils'] = vn

# B0
B0 = {}
for j in np.flatnonzero(Vset):
    dd = d0.copy(); dd[j] = np.nan; B0[names[j]] = V1r(dd)
R['B0'] = dict(without=B0, reading='supports' if any(v >= 0 for v in B0.values()) else 'refutes' if all(v <= -0.3 for v in B0.values()) else 'does not decide')

# B1 signs
from x3_common import channels as chans
def negfrac(b, idx):
    C = b.con.counts.tocsr()[idx]; return float(np.abs(C.data[C.data < 0]).sum() / max(np.abs(C.data).sum(), 1))
jo = {}
for name, b in (('flywire', fw), ('male', ma)):
    ch = chans(b, 5)
    for z in ('JO-A', 'JO-B'):
        for si_, s in enumerate(('left', 'right')): jo[f'{name}|{z}|{s}'] = round(negfrac(b, ch[z][si_]), 4)
jo_diff = {f'{z}|{s}': round(abs(jo[f'flywire|{z}|{s}'] - jo[f'male|{z}|{s}']), 4) for z in ('JO-A', 'JO-B') for s in ('left', 'right')}
def type_sign(b):
    ct = np.asarray(b.cell_type, dtype=str); ok = (ct != '') & ~np.asarray(b.sensory, bool); rs = np.asarray(b.con.counts.tocsr().sum(1)).ravel()
    return pd.Series(rs[ok]).groupby(ct[ok]).sum()
sf_, sm_ = type_sign(fw).loc[shared].values, type_sign(ma).loc[shared].values; dis = np.sign(sf_) != np.sign(sm_)
s_j = np.array([(Wt[:, j] * dis).sum() / max(Wt[:, j].sum(), 1e-12) for j in range(J)])
sm = lambda x: np.where(Vset, x, np.nan)
c_sd, c_sv = sp_r(sm(s_j), sm(d0)), sp_r(sm(s_j), sm(v_rec)); npos = int((s_j[Vset] > 0).sum())
sup_diff = max(jo_diff.values()) >= 0.2 or (c_sd >= 0.5 and npos >= 6); ref = max(jo_diff.values()) <= 0.05 and abs(c_sd) < 0.3
d_nodis, _ = dmod(xf, xm, ~dis)
R['B1'] = dict(jo_negative_fraction=jo, jo_difference=jo_diff, shared_types=int(len(shared)), sign_disagreeing_types=int(dis.sum()),
               s_j={names[j]: round(float(s_j[j]), 4) for j in np.flatnonzero(Vset)}, neuropils_s_positive=npos, spearman_s_dmod=c_sd, spearman_s_variability=c_sv,
               d_mod_without_disagreeing={names[j]: (None if not np.isfinite(d_nodis[j]) else round(float(d_nodis[j]), 4)) for j in np.flatnonzero(Vset)}, V1_type_without_disagreeing=V1r(d_nodis),
               reading=('supports (difference and inversion)' if c_sv <= -0.3 else 'supports (difference)') if sup_diff else 'refutes' if ref else 'does not decide')

# B2 floor
inc = lambda j: (Wt[:, j] > 0) & ((xf > 0) | (xm > 0))
q = np.array([(Wt[inc(j), j] * (np.maximum(xf, xm)[inc(j)] < 1)).sum() / max(Wt[inc(j), j].sum(), 1e-12) for j in range(J)])
noise = {}
for name, b in (('flywire', fw), ('male', ma)):
    ta, tb = type_rates(b, rate_at(name, 80.0, (0, 1))), type_rates(b, rate_at(name, 80.0, (2, 3))); noise[name] = dmod(ta.loc[shared].values, tb.loc[shared].values)[0]
dn = np.nanmean([noise['flywire'], noise['male']], 0)
ratio = np.nanmedian((dn / d0)[Vset]); c_nd = sp_r(sm(dn), sm(d0)); c_nv, c_qv = sp_r(sm(dn), sm(v_rec)), sp_r(sm(q), sm(v_rec))
d_act, nt_act = dmod(xf, xm, np.maximum(xf, xm) >= 1)
sup = ratio >= 0.5 and c_nd >= 0.5; ref = ratio < 0.2 and c_nd < 0.3
R['B2'] = dict(silent_share_q={names[j]: round(float(q[j]), 4) for j in np.flatnonzero(Vset)}, d_noise={names[j]: round(float(dn[j]), 4) for j in np.flatnonzero(Vset)},
               d_noise_flywire={names[j]: round(float(noise['flywire'][j]), 4) for j in np.flatnonzero(Vset)}, d_noise_male={names[j]: round(float(noise['male'][j]), 4) for j in np.flatnonzero(Vset)},
               median_ratio_noise_to_dmod=round(float(ratio), 4), spearman_noise_dmod=c_nd, spearman_noise_variability=c_nv, spearman_q_variability=c_qv,
               d_mod_active_types={names[j]: dict(d=(None if not np.isfinite(d_act[j]) else round(float(d_act[j]), 4)), types=int(nt_act[j])) for j in np.flatnonzero(Vset)},
               neuropils_computable_active=int(np.isfinite(d_act[Vset]).sum()), V1_type_active=(V1r(d_act) if np.isfinite(d_act[Vset]).sum() >= 5 else 'not computable'),
               reading=('supports (floor and inversion)' if min(c_nv, c_qv) <= -0.3 else 'supports (floor)') if sup else 'refutes' if ref else 'does not decide')

# B3 name mapping
def type_n(b):
    ct = np.asarray(b.cell_type, dtype=str); ok = (ct != '') & ~np.asarray(b.sensory, bool); return pd.Series(ct[ok]).value_counts()
nf, nm_ = type_n(fw).reindex(shared).values, type_n(ma).reindex(shared).values; ratio_t = nm_ / nf; susp = (ratio_t < 0.5) | (ratio_t > 2)
m_j = np.array([(Wt[:, j] * susp).sum() / max(Wt[:, j].sum(), 1e-12) for j in range(J)])
male_types = set(type_n(ma).index); okf = (ctf != '') & ~np.asarray(fw.sensory, bool); absent = okf & ~np.isin(ctf, list(male_types))
u_j = where(absent) / np.maximum(where(okf), 1e-12)
c_m, c_u = sp_r(sm(m_j), sm(d0)), sp_r(sm(u_j), sm(d0)); top5 = {}
for j in np.flatnonzero(Vset):
    o_ = np.argsort(-(Wt[:, j] * susp)); top5[names[j]] = [dict(type=str(shared[t]), flywire=int(nf[t]), male=int(nm_[t])) for t in o_[:5] if susp[t] and Wt[t, j] > 0]
R['B3'] = dict(suspect_types=int(susp.sum()), shared_types=int(len(shared)), m_j={names[j]: round(float(m_j[j]), 4) for j in np.flatnonzero(Vset)},
               u_j={names[j]: round(float(u_j[j]), 4) for j in np.flatnonzero(Vset)}, spearman_m_dmod=c_m, spearman_u_dmod=c_u, top5_suspect=top5,
               reading='supports' if (c_m >= 0.5 or c_u >= 0.5) else 'refutes' if (abs(c_m) < 0.3 and abs(c_u) < 0.3) else 'does not decide')

# B4 input asymmetry
nd_ = {b: int(len(np.load(sim / f'driven_{b}.npy'))) for b in CNT}; target = nd_['male'] * 80.0
rF = min(rates, key=lambda r: abs(nd_['flywire'] * r - target)); grid = {}
for a_ in rates:
    for b_ in rates:
        x_, y_ = xs(rate_at('flywire', a_), rate_at('male', b_)); grid[f'fw{a_:g}_male{b_:g}'] = V1r(dmod(x_, y_)[0])
cm = grid[f'fw{rF:g}_male80']
R['B4'] = dict(driven=nd_, matched_flywire_rate=rF, input_flywire=nd_['flywire'] * rF, input_male=target, V1_type_matched=cm, grid=grid,
               reading='supports' if cm >= -0.180 else 'refutes' if abs(cm - R['V1_full']) <= 0.2 else 'does not decide')
if a.b4gpu:
    Mg = sp.load_npz(a.b4gpu).tocsr(); rg = np.asarray(Mg.mean(0)).ravel() / sec; x_, y_ = xs(rg, r80['male']); dg, _ = dmod(x_, y_); cg = V1r(dg)
    R['B4_GPU'] = dict(V1_type=cg, d_mod={names[j]: (None if not np.isfinite(dg[j]) else round(float(dg[j]), 4)) for j in np.flatnonzero(Vset)},
                       reading='supports' if cg >= -0.180 else 'refutes' if abs(cg - R['V1_full']) <= 0.2 else 'does not decide')

# B5 sexes
fs = pd.Series(sex).groupby(fly).nunique(); one = bool((fs == 1).all())
def vrec(mask):
    v = np.full(J, np.nan)
    for j, p in enumerate(names):
        m = (npl == pidx[p]) & mask; H = []
        for k in np.unique(fly[m]):
            l = lab[m & (fly == k)]
            if len(l) >= 5: H.append(np.bincount(l, minlength=nlab + 1)[1:] / len(l))
        if len(H) >= 10:
            H = np.array(H); Hn = H / np.linalg.norm(H, axis=1, keepdims=True); C = Hn @ Hn.T; iu = np.triu_indices(len(H), 1); v[j] = 1 - float(C[iu].mean())
    return v
if one:
    fem, mal = sex == sexn.index('Female') + 1, sex == sexn.index('Male') + 1; vf, vm = vrec(fem), vrec(mal); bj = np.full(J, np.nan)
    for j, p in enumerate(names):
        m = npl == pidx[p]; hf = np.bincount(lab[m & fem], minlength=nlab + 1)[1:]; hm = np.bincount(lab[m & mal], minlength=nlab + 1)[1:]
        if hf.sum() >= 5 and hm.sum() >= 5: bj[j] = 1 - float(hf @ hm / np.linalg.norm(hf) / np.linalg.norm(hm))
    cb = sp_r(d0, bj)
    R['B5'] = dict(one_sex_per_fly=True, flies_female=int(len(np.unique(fly[fem]))), flies_male=int(len(np.unique(fly[mal]))),
                   variability_female={p: round(float(vf[j]), 4) for j, p in enumerate(names) if np.isfinite(vf[j])}, variability_male={p: round(float(vm[j]), 4) for j, p in enumerate(names) if np.isfinite(vm[j])},
                   V1_type_female=sp_r(d0, vf), V1_type_male=sp_r(d0, vm), between_sex={p: round(float(bj[j]), 4) for j, p in enumerate(names) if np.isfinite(bj[j])},
                   n_neuropils=int((np.isfinite(bj) & np.isfinite(d0)).sum()), spearman_dmod_between_sex=cb,
                   reading='supports' if (cb is not None and cb >= 0.3) else 'refutes' if (cb is not None and cb <= -0.3) else 'does not decide')
else: R['B5'] = dict(one_sex_per_fly=False, reading='not computable')

# C1 drive level
C1 = {}
for r in rates:
    rr = rate_at('flywire', r); x_, y_ = xs(rr, rate_at('male', r)); C1[f'{r:g}'] = dict(P1_r=r_of(where(rr >= 1)), V1_type=V1r(dmod(x_, y_)[0]))
rng_ = max(v['P1_r'] for v in C1.values()) - min(v['P1_r'] for v in C1.values())
R['C1'] = dict(by_rate=C1, P1_range=round(rng_, 4), reading='supports' if rng_ >= 0.1 else 'refutes' if rng_ <= 0.03 else 'does not decide')

# C2 zones, C3 recorded stimulus
Zc = sp.load_npz('results/baker/sim/counts_flywire_zones.npz').tocsr(); zm = json.load(open('results/baker/sim/meta_flywire_zones.json')); nt = zm['trials']
rz = {'JO-A': np.asarray(Zc[:nt].mean(0)).ravel() / zm['seconds'], 'JO-B': np.asarray(Zc[nt:2 * nt].mean(0)).ravel() / zm['seconds']}
models = {'both zones': mw, 'JO-A only': where(rz['JO-A'] >= 1), 'JO-B only': where(rz['JO-B'] >= 1)}
R['C2'] = {k: r_of(v) for k, v in models.items() if k != 'both zones'}
recw = {stimn[s]: np.array([((np.abs(resp[s]) >= 1) & (npl == pidx[p])).sum() for p in names], float) for s in range(3)}
C3 = {s: dict(regions_total=int(v.sum()), r=pspear(v, mw, (lsize,))['r']) for s, v in recw.items()}
tab3 = {s: {mname: pspear(v, mv, (lsize,))['r'] for mname, mv in models.items()} for s, v in recw.items()}
rs_ = [v['r'] for v in C3.values()]; span = max(rs_) - min(rs_)
sup = span >= 0.1 or max(rs_) >= 0.416; ref = span <= 0.03 and all(abs(x - r_full) <= 0.03 for x in rs_)
R['C3'] = dict(by_stimulus=C3, span=round(span, 4), table_stimulus_by_drive=tab3, reading='supports' if sup else 'refutes' if ref else 'does not decide')

# D1 Baker
mp = json.load(open('results/baker/mapping.json')); bt = {r['line']: r for r in json.load(open('results/baker/results.json'))['table']}
pos = {int(r): i for i, r in enumerate(ids)}; D1 = []; ej = dict(zip(names, e)); dj = {x['neuropil']: x['d'] for x in A2}
A1d = {x['group']: x['d'] for x in A1}
for c in mp['classes']:
    if c['line'] not in bt: continue
    roots = c['roots'] if isinstance(c['roots'], list) else json.loads(c['roots'].replace("'", '"'))
    ix = np.array([pos[int(r)] for r in roots if int(r) in pos]); wt = np.asarray(W[ix].sum(0)).ravel(); jd = int(np.argmax(wt))
    D1.append(dict(line=c['line'], cls=c['cls'], neurons=int(len(ix)), active=int((rf[ix] >= 1).sum()), I_root=bt[c['line']]['I_root'], R=bt[c['line']]['R'],
                   dominant_neuropil=names[jd], residual=round(float(ej[names[jd]]), 3), neuropil_d=dj[names[jd]],
                   type_influence={t: A1d.get(t) for t in sorted(set(ctf[ix])) if t in A1d}))
gm = [x for x in D1 if x['I_root'] <= 0]; gp = [x for x in D1 if x['I_root'] > 0]
shm = sum(x['residual'] > 0 for x in gm) / max(len(gm), 1); shp = sum(x['residual'] > 0 for x in gp) / max(len(gp), 1)
if len(gm) < 5 or len(gp) < 5: rd = 'does not decide (group under 5)'
elif shm >= 0.7 and shm - shp >= 0.25 and not R['A4']['reading'].startswith('refutes (recorded'): rd = 'supports'
elif shm <= 0.5 or shm <= shp: rd = 'refutes'
else: rd = 'does not decide'
R['D1'] = dict(classes=D1, n_negative=len(gm), n_positive=len(gp), share_negative_in_positive_residual=round(shm, 4), share_positive_in_positive_residual=round(shp, 4), reading=rd)

json.dump(R, open(OUT / 'results.json', 'w'), indent=1, default=float)
print('written', OUT / 'results.json', {k: v.get('reading') for k, v in R.items() if isinstance(v, dict) and 'reading' in v})
