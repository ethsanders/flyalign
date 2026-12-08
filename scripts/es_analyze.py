"""Analysis for docs/analysis_plan_edgesplit.md, exactly as frozen there.
  python scripts/es_analyze.py  ->  results/edgesplit/results.json   (environment as cluster/job_syndet.sbatch)"""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
import sd_common as SD

OFF, SDR, ES = SD.OFF, SD.RES, Path('results/edgesplit')
lib = json.load(open(OFF / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]; chans_of = [tuple(m['channels']) for m in mixtures]
B = SD.load(['fwB', 'fwP', 'maleB', 'fwHw', 'fwHe'])
types = np.array(sorted((set(B['fwB'].cell_type) | set(B['maleB'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in (B['fwB'], B['maleB']):
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])
WHERE = dict(fwB=(OFF, 'flywire'), maleB=(OFF, 'male'), fwP=(SDR, 'fwP'), fwHw=(ES, 'fwHw'), fwHe=(ES, 'fwHe'))
inst = {}; sims = {}
for name, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); folder, tag = WHERE[name]
    for si, s in enumerate(SD.SIDES):
        meta = json.load(open(folder / f'meta_{tag}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
        M = sp.load_npz(folder / f'counts_{tag}_{s}.npz').tocsr().astype(float); o = frame_order(T, si)
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
        sims[f'{name}_{s}'] = dict(w_scale_simulated=meta['w_scale'], w_scale_here=b.w_scale, tripped_guard=int(inst[(name, s)]['ign'].sum()),
                                   connections=meta.get('counts_in_model', {}).get('connections'), synapses=meta.get('counts_in_model', {}).get('sum_abs'))
calib_ok = bool(all(abs(v['w_scale_simulated'] - v['w_scale_here']) < 1e-9 for v in sims.values()))


def chan_stat(d, mask, seed=20261208, nb=10000):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)):
        for c in chans_of[i]: g.setdefault(c, []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) < 3: return dict(n_channels=int(len(v)), median=None, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v)); bs = np.median(v[np.random.default_rng(seed).integers(0, len(v), (nb, len(v)))], axis=1)
    return dict(n_channels=int(len(v)), median=round(med, 4), ci95=[round(float(q), 4) for q in np.quantile(bs, [0.025, 0.975])], wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def wdiff(A, Bt, U, ok):
    out = np.full(nm, np.nan); Xs = A['F'].mean(1); Ds = tr_.drive(Xs, A['S'], A['n'])[:, U]
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        th, sl = tr_.fit_transfer(Ds[fit], Xs[fit][:, U]); out[te] = tr_.primary(tr_.wiring_predict(Xs[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'), Bt['F'][te][:, :, U])
    return out


def side(s):
    Bn, Pn, Mn = inst[('fwB', s)], inst[('fwP', s)], inst[('maleB', s)]; act = lambda I, ok: (I['F'][ok] > 0).any((0, 1))
    # check: syndet's D1 scores on its own stimuli and units
    ok0 = ~(Pn['ign'] | Bn['ign'] | Mn['ign']); U0 = elig & (act(Pn, ok0) | act(Bn, ok0) | act(Mn, ok0))
    det = tr_.primary(Pn['F'][ok0].mean(1)[:, U0], Bn['F'][ok0][:, :, U0]); con = tr_.primary(Mn['F'][ok0].mean(1)[:, U0], Bn['F'][ok0][:, :, U0])
    ref = next(x for x in json.load(open(SDR / 'results.json'))['primary']['sides'] if x['side'] == s)['medians']
    check = dict(detector=[round(float(np.nanmedian(det)), 4), ref['detector']], connectome=[round(float(np.nanmedian(con)), 4), ref['connectome']])
    out = dict(side=s, check=check, reproduces=bool(all(abs(a - b) < 1e-4 for a, b in check.values())), builds={})
    XB = Bn['F'].mean(1)
    for h in ('fwHw', 'fwHe'):
        Hn = inst[(h, s)]; ok = ~(Pn['ign'] | Bn['ign'] | Hn['ign']); U = elig & (act(Pn, ok) | act(Bn, ok) | act(Hn, ok))
        ceil = tr_.corr_rows(Bn['F'][:, 0][:, U], Bn['F'][:, 1][:, U]); sH = np.full(nm, np.nan); sP = np.full(nm, np.nan)
        sH[ok] = tr_.primary(XB[ok][:, U], Hn['F'][ok][:, :, U]); sP[ok] = tr_.primary(XB[ok][:, U], Pn['F'][ok][:, :, U])
        with np.errstate(divide='ignore', invalid='ignore'):
            den = ceil - sP; share = np.where(den > 0, (ceil - sH) / den, np.nan)
        w_fwd = wdiff(Bn, Hn, U, ok); r0_fwd = sH
        sHb = np.full(nm, np.nan); sHb[ok] = tr_.primary(Hn['F'][ok].mean(1)[:, U], Bn['F'][ok][:, :, U]); w_back = wdiff(Hn, Bn, U, ok)
        md = lambda v: round(float(np.nanmedian(v[ok])), 4)
        out['builds'][h] = dict(n_stimuli=int(ok.sum()), n_units=int(U.sum()), ceiling_fwB=md(ceil), score_fwB_to_build=md(sH), score_fwB_to_fwP=md(sP),
                                share_of_detector_change=md(share), W_diff_fwB_to_build=md(w_fwd), W_diff_build_to_fwB=md(w_back),
                                W_diff_minus_r0_fwB_to_build=chan_stat(w_fwd - r0_fwd, ok), W_diff_minus_r0_build_to_fwB=chan_stat(w_back - sHb, ok))
    out['share_sum'] = round(out['builds']['fwHw']['share_of_detector_change'] + out['builds']['fwHe']['share_of_detector_change'], 4)
    return out


rows = [side(s) for s in SD.SIDES]
res = dict(plan='docs/analysis_plan_edgesplit.md', simulations=sims, calibration_matches_simulations=calib_ok,
           builds={h: dict(B[h].con.provenance, calibration=B[h].info.get('calibration')) for h in ('fwHw', 'fwHe')},
           reproduces_syndet=bool(all(r['reproduces'] for r in rows)))
if res['reproduces_syndet'] and calib_ok: res['sides'] = rows
else: res['check_rows'] = [dict(side=r['side'], check=r['check']) for r in rows]
json.dump(res, open(ES / 'results.json', 'w'), indent=1)
print('written results/edgesplit/results.json | reproduces syndet:', res['reproduces_syndet'], '| calibration ok:', calib_ok)
