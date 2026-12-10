"""Exploratory diagnosis of the Baker inversion, docs/analysis_plan_diag_baker.md (frozen, commit 0832ef0):
step 0 and candidates 1 to 7 and 9.  Local, CPU, no brain simulation (2e runs the project's simulator on a
three-neuron toy network only).
  python -I scripts/bd_anatomy.py [--out results/baker_diag]
Environment: FLYALIGN_FW_DATA (folder with the Shiu v783 files), FLYALIGN_FW_ANNOT (Schlegel et al. supplemental file 1)."""
import sys, os, json, hashlib, argparse, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'src')); sys.path.insert(0, str(ROOT / 'scripts'))
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy import stats
import xa_common as X
from bd_common import stat, spear, pspear

ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results/baker_diag'); ap.add_argument('--skip-toy', action='store_true'); a = ap.parse_args()
os.chdir(ROOT); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); RES = {}
SIM = Path('results/pacheco/sim'); BK = json.load(open('results/baker/results.json')); MP = json.load(open('results/baker/mapping.json'))
tab = BK['table']; ncls = len(tab); R = np.array([r['R'] for r in tab]); names = [r['cls'] for r in tab]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- load ----------------------------------------------
meta = json.load(open(SIM / 'meta_flywire.json')); fwd = Path(X.FW_DATA)
RES['sha256'] = dict(comp_ok=sha(fwd / 'Completeness_783.csv') == meta['connectome']['sha256_comp'], con_ok=sha(fwd / 'Connectivity_783.parquet') == meta['connectome']['sha256_con'])
fw = X.load('flywire')['flywire']; N = fw.n; C = fw.con.counts.tocsr(); C.sort_indices(); Cc = C.tocsc(); Ca = abs(C).astype(float); Cac = Ca.tocsc()
ids = np.asarray(fw.con.ids).astype(np.int64); pos = {int(r): i for i, r in enumerate(ids)}
ann = pd.read_csv(X.FW_ANNOT, sep='\t', dtype=str, low_memory=False).drop_duplicates('root_id')
ann['rid'] = ann['root_id'].astype(np.int64); ann = ann.set_index('rid').reindex(ids)
top_nt = ann['top_nt'].fillna('').to_numpy(str); conf = pd.to_numeric(ann['top_nt_conf'], errors='coerce').to_numpy(float); known = ann['known_nt'].fillna('').to_numpy(str)
ctype = ann['cell_type'].fillna('').to_numpy(str); htype = ann['hemibrain_type'].fillna('').to_numpy(str); syn = ann['synonyms'].fillna('').to_numpy(str)
cclass = ann['cell_class'].fillna('').to_numpy(str); csub = ann['cell_sub_class'].fillna('').to_numpy(str)
rows = np.repeat(np.arange(N), np.diff(C.indptr)); sg = np.zeros(N, int)
rmin = np.full(N, 0); rmax = np.full(N, 0)
if C.nnz:
    s = np.sign(C.data); np.minimum.at(rmin, rows, s); np.maximum.at(rmax, rows, s)
sg = np.where(rmax > 0, 1, np.where(rmin < 0, -1, 0)); RES['rows_with_mixed_sign'] = int(((rmin < 0) & (rmax > 0)).sum())


def rates(rate_hz, path=SIM / 'counts_flywire.npz', m=meta):
    k0 = m['rates'].index(rate_hz) * m['trials']; return np.asarray(sp.load_npz(path)[k0:k0 + m['trials']].mean(0)).ravel() / m['seconds']


r80, r40, r20 = rates(80.0), rates(40.0), rates(20.0)
cls_ix = [np.array([pos[int(x)] for x in next(c for c in MP['classes'] if c['line'] == t['line'])['roots']]) for t in tab]


def contrib(ix, r):
    """Class-level contribution of every presynaptic neuron: a_i = r_i * mean_j C_ij (sparse: idx, vals)."""
    v = np.asarray(Cc[:, ix].sum(1)).ravel() / len(ix) * r; k = np.flatnonzero(v); return k, v[k]


A = [contrib(ix, r80) for ix in cls_ix]
I = np.array([v.sum() for _, v in A]); E = np.array([v[v > 0].sum() for _, v in A]); H = np.array([-v[v < 0].sum() for _, v in A])
rate_cls = np.array([r80[ix].mean() for ix in cls_ix])
# anatomy share and hops, as scripts/bk_analyze.py
driven = np.load(SIM / 'driven_flywire.npy'); AT = (abs(C) >= 5).astype(np.int32).T.tocsr(); dist = np.full(N, 6); cur = np.zeros(N, bool); cur[driven] = True; dist[cur] = 0; seen = cur.copy()
for h in range(1, 6):
    nxt = (np.asarray(AT @ cur.astype(np.int32)).ravel() > 0) & ~seen
    if not nxt.any(): break
    dist[nxt] = h; seen |= nxt; cur = nxt
tot_in = np.asarray(Ca.sum(0)).ravel(); near_in = np.asarray(Ca.T @ (dist <= 1).astype(float)).ravel(); share = near_in / np.maximum(tot_in, 1)
anat = np.array([share[ix].mean() for ix in cls_ix])


def rho_of(I_): return spear(I_, R)


def variant(mult):
    """First-order recomputation: class net input with per-presynaptic multipliers (rates fixed)."""
    return np.array([(v * mult[k]).sum() for k, v in A])


# ---------------------------------------------------------------- step 0 --------------------------------------------
rho0 = rho_of(I); old = BK['tests']['P1']['r']
dI = float(np.max(np.abs(I - np.array([t['I_root'] for t in tab])))); dr = float(np.max(np.abs(rate_cls - np.array([t['rate_root'] for t in tab]))))
dA = float(np.max(np.abs(anat - np.array([t['anatomy'] for t in tab]))))
act = np.unique(np.concatenate([k for k, _ in A]))                                       # active presynaptic partners (r > 0, C != 0)
ann_sign = np.where(np.isin(top_nt, ['gaba', 'glutamate']), -1, 1)
RES['step0'] = dict(rho0=round(rho0, 6), rho0_results_json=old, max_abs_diff_I=dI, max_abs_diff_rate=dr, max_abs_diff_anatomy=dA,
                    passed=bool(dI <= 0.1 and abs(rho0 - old) <= 1e-4 and dr < 1e-9 and dA < 1e-9 and RES['sha256']['comp_ok'] and RES['sha256']['con_ok']),
                    active_presynaptic_partners=int(len(act)), sign_disagree_with_top_nt=int((sg[act] != ann_sign[act]).sum()),
                    sign_disagree_share=round(float((sg[act] != ann_sign[act]).mean()), 4), partners_without_top_nt=int((top_nt[act] == '').sum()),
                    partners_without_conf=int(np.isnan(conf[act]).sum()))
print('step0', RES['step0'], RES['sha256'])
if not RES['step0']['passed']:
    json.dump(RES, open(out / 'anatomy.json', 'w'), indent=1); raise SystemExit('STEP 0 FAILED: reproduction does not match; nothing else computed')
neg = I < 0; posc = I > 0; RES['n_negative'] = int(neg.sum()); RES['n_positive'] = int(posc.sum())
ONE = np.ones(N)


def flipped(mask): m = ONE.copy(); m[mask] = -1; return m


def judge_sign(rho_new, low_share):
    if rho_new >= 0: return 'SUPPORTED'
    if rho_new - rho0 < 0.15 and low_share < 0.20: return 'REFUTED'
    return 'NOT DECIDED'


def Hshare(mask, classes=neg):
    """Share of the summed inhibitory input of the given classes carried by presynaptic neurons in mask."""
    num = sum(-v[(v < 0) & mask[k]].sum() for (k, v), c in zip(A, classes) if c); den = sum(-v[v < 0].sum() for (k, v), c in zip(A, classes) if c); return float(num / den)


# ---------------------------------------------------------------- candidate 1 ---------------------------------------
c1 = {}; low = {t: np.nan_to_num(conf, nan=1.0) < t for t in (0.5, 0.7)}
for t in (0.5, 0.7):
    c1[f'1a_low_conf_share_of_H_below_{t}'] = round(Hshare(low[t]), 4)
    c1[f'1a_per_class_below_{t}'] = {names[i]: round(float(-v[(v < 0) & low[t][k]].sum() / max(-v[v < 0].sum(), 1e-12)), 4) for i, (k, v) in enumerate(A) if neg[i]}
    Ib = variant(flipped(low[t] & (sg < 0))); c1[f'1b_flip_low_inhibitory_{t}'] = dict(stat(Ib, R), neurons_flipped_among_partners=int((low[t] & (sg < 0))[act].sum()))
    Ic = variant(flipped(low[t])); c1[f'1c_flip_all_low_{t}'] = dict(stat(Ic, R), neurons_flipped_among_partners=int(low[t][act].sum()))
CLASSICAL = {'acetylcholine', 'gaba', 'glutamate', 'dopamine', 'serotonin', 'octopamine', 'histamine'}


def known_sign(s):
    toks = {x.strip() for x in re.split(r'[;,]', s) if x.strip()}; cl = {x for x in toks if x in CLASSICAL}
    if len(cl) != 1: return 0, ('ambiguous' if len(cl) > 1 else 'none')
    x = cl.pop(); return (-1 if x in ('gaba', 'glutamate') else 1), x


ks = np.zeros(N, int); kinfo = {}
for i in act:
    s_, w = known_sign(known[i]); ks[i] = s_; kinfo[w] = kinfo.get(w, 0) + 1
mult = ONE.copy(); ch = (ks != 0) & (ks != sg); mult[ch] = -1; Id = variant(mult)
c1['1d_known_nt'] = dict(stat(Id, R), partners_by_known_nt=kinfo, partners_sign_changed=int(ch[act].sum()), note='known_nt with exactly one classical transmitter; gaba and glutamate negative, all else positive (the model convention)')
c1['verdict_1b_0.5'] = judge_sign(c1['1b_flip_low_inhibitory_0.5']['rho'], c1['1a_low_conf_share_of_H_below_0.5'])
c1['verdict_1b_0.7_secondary'] = judge_sign(c1['1b_flip_low_inhibitory_0.7']['rho'], c1['1a_low_conf_share_of_H_below_0.5'])
c1['verdict_1c_0.5'] = judge_sign(c1['1c_flip_all_low_0.5']['rho'], c1['1a_low_conf_share_of_H_below_0.5'])
c1['verdict_1c_0.7_secondary'] = judge_sign(c1['1c_flip_all_low_0.7']['rho'], c1['1a_low_conf_share_of_H_below_0.5'])
c1['verdict_1d'] = judge_sign(c1['1d_known_nt']['rho'], c1['1a_low_conf_share_of_H_below_0.5'])
c1['rho_rises_0.3_but_negative'] = {k: bool(v['rho'] < 0 and v['rho'] - rho0 >= 0.3) for k, v in c1.items() if isinstance(v, dict) and 'rho' in v}
RES['c1'] = c1; print('c1 done')

# ---------------------------------------------------------------- candidate 2 ---------------------------------------
c2 = {}; order = np.argsort(-R); top12, bot13 = order[:12], order[12:]
c2['2a'] = dict(top12_below_1Hz=int((rate_cls[top12] < 1).sum()), top12_zero=int((rate_cls[top12] == 0).sum()), bottom13_below_1Hz=int((rate_cls[bot13] < 1).sum()), bottom13_zero=int((rate_cls[bot13] == 0).sum()))
sil = rate_cls < 1; c2['2b_within_below_1Hz'] = stat(I[sil], R[sil]); c2['2b_within_spiking_n5'] = stat(I[~sil], R[~sil])
U = stats.mannwhitneyu(R[neg], R[posc], alternative='two-sided'); rrb = 2 * U.statistic / (neg.sum() * posc.sum()) - 1
c2['2c'] = dict(U=float(U.statistic), p_two_sided=float(U.pvalue), r_rb=round(float(rrb), 4), within_negative=stat(I[neg], R[neg]), within_positive=stat(I[posc], R[posc]),
                median_R_negative=float(np.median(R[neg])), median_R_positive=float(np.median(R[posc])))
c2['2d_rectified'] = stat(np.maximum(I, 0), R)
wn, wp = c2['2c']['within_negative']['rho'], c2['2c']['within_positive']['rho']
c2['verdict'] = 'SUPPORTED' if (rrb >= 0.5 and abs(wn) < 0.3 and abs(wp) < 0.3) else ('REFUTED' if (rrb < 0.2 or wn <= -0.4) else 'NOT DECIDED')
from flyalign import LIFParams
p = LIFParams(); c2['2e_threshold_I'] = round((p.v_th - p.v_0) / (p.w_syn * p.tau), 1)
if not a.skip_toy:
    import torch
    from flyalign import MultiStimulus
    from flyalign.sim_torch import TorchLIF, events_to_tensors
    K = 20; lv = [(+3, 'exc_A'), (+6, 'exc_B'), (-10, 'inh')]; Nt = K * len(lv) + len(lv); rr, cc, vv = [], [], []
    for g_, (w_, _) in enumerate(lv):
        for k in range(K): rr.append(g_ * K + k); cc.append(K * len(lv) + g_); vv.append(w_)
    Ct = sp.csr_matrix((np.array(vv, np.int32), (rr, cc)), shape=(Nt, Nt)); T = int(round(2.0 / p.dt)); tgt = np.arange(K * len(lv))
    ms = MultiStimulus([dict(targets=tgt, rate_hz=np.full(len(tgt), 20.0), key=1)], T, p.dt, seed=0)
    sim = TorchLIF(Ct, p.w_syn, p, n_batch=1, no_refractory_idx=ms.driven_per_instance, device='cpu'); posts = torch.arange(K * len(lv), Nt)
    acc = torch.zeros(len(lv), dtype=torch.float64); nacc = [0]; t0 = int(round(0.1 / p.dt))
    def ctl(s, n):
        if n >= t0: acc.add_(s.v[0, posts].double()); nacc[0] += 1
        return {}
    o = sim.run(T, events_to_tensors(ms, T, 'cpu'), controller=ctl); cnt = o['counts'][0].numpy()
    toy = []
    for g_, (w_, nm) in enumerate(lv):
        Ii = w_ * cnt[g_ * K:(g_ + 1) * K].sum() / 2.0; pred = p.w_syn * p.tau * Ii; obs = float(acc[g_] / nacc[0] - p.v_0)
        toy.append(dict(level=nm, I=float(Ii), predicted_mV=round(pred * 1e3, 4), observed_mV=round(obs * 1e3, 4), ratio=round(obs / pred, 4), post_spikes=int(cnt[K * len(lv) + g_])))
    c2['2e_toy'] = dict(levels=toy, window='0.1 to 2.0 s of a 2.0 s run (excludes the onset edge)', all_within_5pct=bool(all(abs(t['ratio'] - 1) <= 0.05 for t in toy) and all(t['post_spikes'] == 0 for t in toy)))
    print('toy', toy)
# 2f: largest inhibitory presynaptic type of each negative class; is it one of the recorded classes' FlyWire types?
rec_types = {}
for t in tab:
    for ty in next(c for c in MP['classes'] if c['line'] == t['line'])['flywire_cell_types']:
        if ty: rec_types.setdefault(ty, []).append(t['cls'])
f2 = {}
for i, (k, v) in enumerate(A):
    if not neg[i]: continue
    m = v < 0; s_ = pd.Series(-v[m]).groupby([ctype[x] or f'untyped:{ids[x]}' for x in k[m]]).sum().sort_values(ascending=False); ty = s_.index[0]
    f2[names[i]] = dict(top_inhibitory_type=ty, share_of_H=round(float(s_.iloc[0] / s_.sum()), 4), recorded_as=rec_types.get(ty, []), R_of_that_class=[float(R[names.index(c)]) for c in rec_types.get(ty, [])])
c2['2f'] = f2; RES['c2'] = c2; print('c2', c2['verdict'])

# ---------------------------------------------------------------- candidate 3 ---------------------------------------
c3 = {}; mn = pd.read_csv('results/baker/mapping_neurons.csv', dtype=str)
rootset = set(mn.loc[mn['how'].fillna('').str.startswith('root'), 'root783'].dropna())
I3a, k3a = [], []
for i, ix in enumerate(cls_ix):
    keep = np.array([str(ids[x]) in rootset for x in ix])
    if keep.any(): I3a.append(contrib(ix[keep], r80)[1].sum()); k3a.append(i)
c3['3a_root_only'] = dict(stat(I3a, R[k3a]), classes_kept=len(k3a))
pure = [i for i, ix in enumerate(cls_ix) if len(set(ctype[ix])) == 1 and ctype[ix][0] != '']
c3['3b_pure'] = dict(stat(I[pure], R[pure]), classes_kept=len(pure), classes=[names[i] for i in pure])
ALIASES = {'AVLP_pr05': ['AVLP-PN1'], 'WED-VLP': ['IVLP-VLP'], 'IPS_pr01': ['WED-PN1'], 'B1': ['aPN1'], 'AVLP_pr23': ['AV2']}   # Table S2 (supplement text, read 2026-12-09)


def tokens(i):
    t = {ctype[i], htype[i]}
    for part in syn[i].split(';'):
        part = part.strip(); t.add(part.split(':', 1)[1].strip() if ':' in part else part)
    return t - {''}


tok_all = {}
for i in range(N):
    if syn[i] or ctype[i] or htype[i]:
        for x in tokens(i): tok_all.setdefault(x, set()).add(i)
name_check = {}; incons = []
for i, nm in enumerate(names):
    al = [nm] + ALIASES.get(nm, []); mapped = set(cls_ix[i].tolist()); e = {}
    for x in al:
        hold = tok_all.get(x, set()); e[x] = dict(flywire_neurons_with_name=len(hold), of_them_mapped=len(hold & mapped), other=len(hold - mapped))
    bad = any(v['other'] > 0 and v['of_them_mapped'] == 0 for v in e.values())
    baker_syn = sorted({p.split(':', 1)[1].strip() for x in cls_ix[i] for p in syn[x].split(';') if p.strip().startswith('Baker 2022')})
    name_check[nm] = dict(names=e, inconsistent=bool(bad), flywire_types=sorted(set(ctype[cls_ix[i]]) - {''}), hemibrain_types=sorted(set(htype[cls_ix[i]]) - {''}), baker2022_synonyms_of_mapped=baker_syn)
    if bad: incons.append(i)
k3c = [i for i in range(ncls) if i not in incons]
c3['3c_name_check'] = dict(stat(I[k3c], R[k3c]), classes_kept=len(k3c), inconsistent=[names[i] for i in incons], per_class=name_check)
loo = [spear(np.delete(I, i), np.delete(R, i)) for i in range(ncls)]; rem = []; cur_ = list(range(ncls))
while spear(I[cur_], R[cur_]) < 0 and len(cur_) > 3:
    best = max(cur_, key=lambda i: spear(I[[j for j in cur_ if j != i]], R[[j for j in cur_ if j != i]])); cur_.remove(best); rem.append(names[best])
c3['3d'] = dict(loo_min=round(min(loo), 4), loo_max=round(max(loo), 4), loo={names[i]: round(loo[i], 4) for i in range(ncls)}, removals_to_reach_rho_ge_0=len(rem), removed_in_order=rem)
r3 = [c3['3a_root_only'], c3['3b_pure'], c3['3c_name_check']]
sup3 = any(x['rho'] is not None and x['rho'] >= 0 and x['classes_kept'] >= 15 for x in r3)
ref3 = all(x['rho'] is not None and x['rho'] <= -0.4 for x in r3) and len(rem) >= 5
c3['verdict'] = 'SUPPORTED' if sup3 else ('REFUTED' if ref3 else 'NOT DECIDED'); RES['c3'] = c3; print('c3', c3['verdict'])

# ---------------------------------------------------------------- candidate 4 ---------------------------------------
c4 = {}; jo = np.char.startswith(ctype, 'JO-') | (np.char.find(np.char.lower(cclass), 'johnston') >= 0) | (np.char.find(np.char.lower(csub), 'johnston') >= 0)
isdrv = np.zeros(N, bool); isdrv[driven] = True; und = jo & ~isdrv
c4['4a'] = dict(jo_neurons=int(jo.sum()), driven=int((jo & isdrv).sum()), driven_not_jo=int((isdrv & ~jo).sum()), undriven=int(und.sum()),
                by_type={t: dict(n=int((ctype[jo] == t).sum()), driven=int(((ctype == t) & isdrv).sum())) for t in sorted(set(ctype[jo]))},
                cell_class_values=sorted(set(cclass[jo])), cell_sub_class_values=sorted(set(csub[jo])))
nons = ~np.asarray(fw.sensory, bool); inn = np.maximum(tot_in, 1)


def s2(Z):
    d = np.asarray(Ca.T @ Z.astype(float)).ravel() / inn; return d + np.asarray(Ca.T @ (d * nons)).ravel() / inn


sD, sU = s2(isdrv), s2(und); SD = np.array([sD[ix].mean() for ix in cls_ix]); SU = np.array([sU[ix].mean() for ix in cls_ix])
u = np.where(SD + SU > 0, SU / np.where(SD + SU > 0, SD + SU, 1), np.nan)
top8, bot8 = order[:8], order[-8:]
c4['4b_per_class'] = {names[i]: dict(s_D=round(float(SD[i]), 5), s_U=round(float(SU[i]), 5), u=None if np.isnan(u[i]) else round(float(u[i]), 4)) for i in range(ncls)}
c4['4c'] = dict(sU_R=stat(SU, R), sD_R=stat(SD, R), u_R=stat(u, R), median_u_top8=float(np.nanmedian(u[top8])), median_u_bottom8=float(np.nanmedian(u[bot8])))
nz = lambda x: float('nan') if x is None else x; a_, b_, c_ = nz(c4['4c']['sU_R']['rho']), nz(c4['4c']['sD_R']['rho']), c4['4c']['median_u_top8']
c4['verdict'] = 'SUPPORTED' if (a_ >= 0.4 and b_ <= 0 and c_ >= 0.5) else ('REFUTED' if (a_ <= 0.1 or c_ < 0.2) else 'NOT DECIDED')
IA = np.array([t['I_A'] for t in tab]); IB = np.array([t['I_B'] for t in tab]); Rp = np.array([t['R_pulse'] for t in tab]); Rs = np.array([t['R_sine'] for t in tab])
# check the stored single-zone inputs against a recomputation
zm = json.load(open('results/baker/sim/meta_flywire_zones.json')); Z = sp.load_npz('results/baker/sim/counts_flywire_zones.npz'); nt_ = zm['trials']
rA = np.asarray(Z[:nt_].mean(0)).ravel() / zm['seconds']; rB = np.asarray(Z[nt_:2 * nt_].mean(0)).ravel() / zm['seconds']
IA2 = np.array([contrib(ix, rA)[1].sum() for ix in cls_ix]); IB2 = np.array([contrib(ix, rB)[1].sum() for ix in cls_ix])
c4['4d_zone'] = dict(recompute_max_abs_diff=float(max(np.abs(IA2 - IA).max(), np.abs(IB2 - IB).max())), IA_R=stat(IA, R), IB_R=stat(IB, R), IA_Rpulse=stat(IA, Rp), IB_Rsine=stat(IB, Rs))
za, zb = nz(c4['4d_zone']['IA_R']['rho']), nz(c4['4d_zone']['IB_R']['rho'])
c4['verdict_zone_balance'] = 'SUPPORTED' if (za >= 0 or zb >= 0) else ('REFUTED' if (za <= -0.4 and zb <= -0.4) else 'NOT DECIDED')
I20 = np.array([contrib(ix, r20)[1].sum() for ix in cls_ix]); I40 = np.array([contrib(ix, r40)[1].sum() for ix in cls_ix])
c4['4e_drive'] = dict(I20_R=stat(I20, R), I40_R=stat(I40, R), zero_classes_20=int((I20 == 0).sum()), zero_classes_40=int((I40 == 0).sum()))
d20, d40 = c4['4e_drive']['I20_R']['rho'], c4['4e_drive']['I40_R']['rho']
c4['verdict_drive_level'] = 'SUPPORTED' if ((d20 is not None and d20 >= 0) or (d40 is not None and d40 >= 0)) else ('REFUTED' if (d20 is not None and d40 is not None and d20 <= -0.4 and d40 <= -0.4) else 'NOT DECIDED')
RES['c4'] = c4; print('c4', c4['verdict'], c4['verdict_zone_balance'], c4['verdict_drive_level'])

# ---------------------------------------------------------------- candidate 5 ---------------------------------------
c5 = {}; per = {}; t3n = []
for i, (k, v) in enumerate(A):
    if not neg[i]: continue
    m = v < 0; hv = -v[m]; hk = k[m]; o_ = np.argsort(-hv); Hs = hv.sum()
    tys = pd.Series(hv).groupby([ctype[x] or f'untyped:{ids[x]}' for x in hk]).sum().sort_values(ascending=False)
    n80 = int(np.searchsorted(np.cumsum(hv[o_]) / Hs, 0.8) + 1); t3 = float(hv[o_][:3].sum() / Hs); t3n.append(t3)
    tops = []
    for ty in tys.index[:3]:
        mm = np.array([(ctype[x] or f'untyped:{ids[x]}') == ty for x in hk]); xs = hk[mm]
        tops.append(dict(type=ty, share=round(float(tys[ty] / Hs), 4), nt=pd.Series(top_nt[xs]).mode().iloc[0], mean_conf=round(float(np.nanmean(conf[xs])), 3),
                         mean_rate_hz=round(float(r80[xs].mean()), 2), neurons=int(len(xs)), min_hop=int(dist[xs].min())))
    per[names[i]] = dict(H=round(float(Hs), 1), top3_neuron_share=round(t3, 4), top3_type_share=round(float(tys.iloc[:3].sum() / Hs), 4), neurons_for_80pct=n80, top_types=tops,
                         gaba_share=round(float(hv[top_nt[hk] == 'gaba'].sum() / Hs), 4), glutamate_share=round(float(hv[top_nt[hk] == 'glutamate'].sum() / Hs), 4))
c5['5a'] = per; c5['median_top3_neuron_share'] = round(float(np.median(t3n)), 4)
allH = {}
for i, (k, v) in enumerate(A):
    m = v < 0
    for x, val in zip(k[m], -v[m]):
        ty = ctype[x] or f'untyped:{ids[x]}'; allH.setdefault(ty, [0.0, set()]); allH[ty][0] += val
        if neg[i]: allH[ty][1].add(i)
hub = sorted(allH, key=lambda t: -allH[t][0])
c5['5b_hubs'] = [dict(type=t, summed_H=round(allH[t][0], 1), negative_classes_reached=len(allH[t][1])) for t in hub[:5]]
for kk in (1, 3):
    sel = set(hub[:kk]); m = ONE.copy()
    for x in act:
        if (ctype[x] or f'untyped:{ids[x]}') in sel: m[x] = 0
    c5[f'5c_remove_top{kk}'] = dict(stat(variant(m), R), types=hub[:kk])
bal = np.asarray(C.sum(0)).ravel() / inn; BAL = np.array([bal[ix].mean() for ix in cls_ix]); c5['5d_synapse_balance'] = dict(stat(BAL, R), per_class={names[i]: round(float(BAL[i]), 4) for i in range(ncls)})
mt, r5 = c5['median_top3_neuron_share'], c5['5c_remove_top3']['rho']
c5['verdict'] = 'SUPPORTED' if (mt >= 0.5 and r5 >= 0) else ('REFUTED' if (mt < 0.25 and r5 - rho0 < 0.15) else 'NOT DECIDED'); RES['c5'] = c5; print('c5', c5['verdict'])

# ---------------------------------------------------------------- candidate 6 ---------------------------------------
fr = np.where(E + H > 0, E / np.where(E + H > 0, E + H, 1), np.nan)
c6 = dict(absI_R=stat(np.abs(I), R), E_R=stat(E, R), H_R=stat(H, R), EH_R=stat(E + H, R), Efrac_R=stat(fr, R))
eh, hh, ee = c6['EH_R']['rho'], c6['H_R']['rho'], c6['E_R']['rho']
c6['verdict'] = 'SUPPORTED' if (eh >= 0.4 or hh >= 0.4) else ('REFUTED' if (eh <= 0.1 and ee <= 0.1) else 'NOT DECIDED'); RES['c6'] = c6; print('c6', c6['verdict'])

# ---------------------------------------------------------------- candidate 7 ---------------------------------------
glu = top_nt == 'glutamate'; gaba = top_nt == 'gaba'; m7 = ONE.copy(); m7[glu & (sg < 0)] = -1
c7 = dict(glutamate_share_of_H=round(Hshare(glu), 4), gaba_share_of_H=round(Hshare(gaba), 4), other_share_of_H=round(1 - Hshare(glu) - Hshare(gaba), 4), glu_excitatory=stat(variant(m7), R))
c7['verdict'] = judge_sign(c7['glu_excitatory']['rho'], c7['glutamate_share_of_H']); RES['c7'] = c7; print('c7', c7['verdict'])

# ---------------------------------------------------------------- candidate 9 ---------------------------------------
TI = np.array([tot_in[ix].mean() for ix in cls_ix]); hop = np.array([t['mean_hop'] for t in tab])
c9 = dict(total_input_R=stat(TI, R), mean_hop_R=stat(hop, R), partial_I_R_given_total_input=pspear(I, R, (TI,)), n_neurons_R=stat([len(ix) for ix in cls_ix], R))
pr_ = c9['partial_I_R_given_total_input']['r']
c9['verdict'] = 'SUPPORTED' if (abs(pr_) < 0.2 and c9['total_input_R']['rho'] <= -0.4) else ('REFUTED' if pr_ <= -0.5 else 'NOT DECIDED'); RES['c9'] = c9; print('c9', c9['verdict'])

RES['per_class'] = {names[i]: dict(R=float(R[i]), I=float(I[i]), E=float(E[i]), H=float(H[i]), rate=float(rate_cls[i]), I20=float(I20[i]), I40=float(I40[i]), total_input=float(TI[i])) for i in range(ncls)}
RES['rho0'] = rho0
json.dump(RES, open(out / 'anatomy.json', 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)); print('written', out / 'anatomy.json')
