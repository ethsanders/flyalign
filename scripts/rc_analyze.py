"""Analysis for docs/analysis_plan_recon.md, exactly as frozen there.
  FLYALIGN_MALE_SOURCE=official python scripts/rc_analyze.py  ->  results/recon/results.json
(nothing is printed before the file is written)"""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import Brain, frame_order
from flyalign import translate as tr_
import xa_common as X

OFF, RC = Path('results/crossanimal_official'), Path('results/recon')
lib = json.load(open(OFF / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds']); sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]
B = X.load('both'); fw, ma = B['flywire'], B['male']; v6 = Brain.flywire(X.FW_DATA, X.FW_ANNOT, version='630')
types = np.array(sorted((set(fw.cell_type) | set(ma.cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in (fw, ma):
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
n_elig_official = int(elig_t.sum()); elig_t &= (v6.group_matrix(types, 'readout')[1].reshape(T, 2) > 0).all(1); elig = np.concatenate([elig_t, elig_t])
shared = dict(v630=np.isin(v6.con.ids, fw.con.ids), v783=np.isin(fw.con.ids, v6.con.ids))


def frames(b, tag, folder, si, mask=None):
    """Group activity (nm, trials, 2T) in the stimulus-centred frame; rows of mixtures not run are NaN."""
    P, n = b.group_matrix(types, 'all')
    if mask is not None: P = sp.diags(mask.astype(float)) @ P; n = np.asarray(P.sum(0)).ravel()
    meta = json.load(open(folder / f'meta_{tag}.json')); M = sp.load_npz(folder / f'counts_{tag}.npz').tocsr().astype(float); ntr = meta['trials']; o = frame_order(T, si)
    G = (np.asarray((M @ P).todense()) / np.maximum(n, 1) / meta['seconds'])[:, o].reshape(len(meta['items']), ntr, 2 * T)
    F = np.full((nm, ntr, 2 * T), np.nan); ign = np.zeros(nm, bool); ran = np.zeros(nm, bool)
    for k, it in enumerate(meta['items']):
        i = ids.index(it['id']); F[i] = G[k]; ran[i] = True; ign[i] = it['ignited_at_step'] is not None
    return F, n[o], ran, ign


def set_stat(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) == 0: return dict(n_sets=0, median=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n_sets=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))

S6, _ = v6.group_wiring(types); S7, _ = fw.group_wiring(types); med = lambda v, k: round(float(np.nanmedian(v[k])), 4); sides = []
for si, s in enumerate(X.SIDES):
    o = frame_order(T, si)
    F6, n6, ran6, ig6 = frames(v6, f'flywire630_{s}', RC, si); F7, n7, _, ig7 = frames(fw, f'flywire_{s}', OFF, si); Fm, _, _, igm = frames(ma, f'male_{s}', OFF, si)
    F6m, n6m, _, _ = frames(v6, f'flywire630_{s}', RC, si, shared['v630']); F7m, n7m, _, _ = frames(fw, f'flywire_{s}', OFF, si, shared['v783'])
    ok = ran6 & ~(ig6 | ig7 | igm); act = lambda F: (F[ok] > 0).any((0, 1)); U = elig & (act(F6) | act(F7) | act(Fm)); Um = U & (n6m > 0) & (n7m > 0)
    X6, X7, Xma = F6.mean(1), F7.mean(1), Fm.mean(1); sc = {k: np.full(nm, np.nan) for k in ('recon', 'animal', 'recon_reverse', 'animal_reverse', 'ceiling', 'recon_matched', 'W_diff')}
    sc['recon'][ok] = tr_.primary(X6[ok][:, U], F7[ok][:, :, U]); sc['animal'][ok] = tr_.primary(Xma[ok][:, U], F7[ok][:, :, U])
    sc['recon_reverse'][ok] = tr_.primary(X7[ok][:, U], F6[ok][:, :, U]); sc['animal_reverse'][ok] = tr_.primary(X7[ok][:, U], Fm[ok][:, :, U])
    sc['ceiling'][ok] = tr_.corr_rows(F7[ok][:, 0][:, U], F7[ok][:, 1][:, U]); sc['recon_matched'][ok] = tr_.primary(F6m.mean(1)[ok][:, Um], F7m[ok][:, :, Um])
    Sa, Sb = S6[o][:, o].tocsc(), S7[o][:, o].tocsc(); X6f = np.nan_to_num(X6); Ds = tr_.drive(X6f, Sa, n6)[:, U]
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        th, sl = tr_.fit_transfer(Ds[fit], X6f[fit][:, U]); sc['W_diff'][te] = tr_.primary(tr_.wiring_predict(X6f[te], U, Sa, n6, Sb, n7, th, sl), F7[te][:, :, U])
    with np.errstate(divide='ignore', invalid='ignore'):
        share = (1 - sc['recon']) / (1 - sc['animal']); gap_a = sc['ceiling'] - sc['animal']; share_c = np.where(gap_a > 0, (sc['ceiling'] - sc['recon']) / gap_a, np.nan)
    sides.append(dict(side=s, n_units=int(U.sum()), n_units_matched=int(Um.sum()), n_stimuli=int(ok.sum()), n_channel_sets=len({sets[i] for i in np.flatnonzero(ok)}),
                      not_run_in_v630=int((~ran6).sum()), tripped_guard=dict(v630=int(ig6.sum()), v783=int(ig7.sum()), male=int(igm.sum())),
                      medians={k: med(v, ok) for k, v in sc.items()}, R1_recon_minus_animal=set_stat(sc['recon'] - sc['animal'], ok),
                      R1_reverse_recon_minus_animal=set_stat(sc['recon_reverse'] - sc['animal_reverse'], ok),
                      R2_share_of_shortfall=dict(median=med(share, ok), median_relative_to_ceiling=round(float(np.nanmedian(share_c[ok])), 4)),
                      R3_W_diff_minus_r0=set_stat(sc['W_diff'] - sc['recon'], ok), matched_minus_naive=set_stat(sc['recon_matched'] - sc['recon'], ok)))
res = dict(plan='docs/analysis_plan_recon.md', n_types_eligible_official=n_elig_official, n_types_eligible_with_v630=int(elig_t.sum()),
           neurons=dict(v630=int(v6.n), v783=int(fw.n), shared_ids=int(shared['v630'].sum())), sides=sides, R1_holds=bool(all(x['R1_recon_minus_animal']['holds'] for x in sides)))
json.dump(res, open(RC / 'results.json', 'w'), indent=1)
print('written results/recon/results.json')
