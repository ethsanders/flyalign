"""Analysis for docs/analysis_plan_syndet.md, exactly as frozen there.
  FLYALIGN_MALE_SOURCE=official python scripts/sd_analyze.py  ->  results/syndet/results.json
(nothing is printed before the file is written)
  --dry : a test of the code only.  Every brain's activity is read from the official simulations (no Princeton
          simulation is touched), nothing is written and no number is printed."""
import json, sys
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import sd_common as SD

OFF, RES = SD.OFF, SD.RES
lib = json.load(open(OFF / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds']); sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]
B = SD.load(['fwB', 'fwP', 'fwP1', 'maleB', 'maleP'])
types = np.array(sorted((set(B['fwB'].cell_type) | set(B['maleB'].cell_type)) - {''})); T = len(types); lut = {t: i for i, t in enumerate(types)}
elig_t = np.ones(T, bool)
for b in (B['fwB'], B['maleB']):
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])
WHERE = dict(fwB=(OFF, 'flywire'), maleB=(OFF, 'male'), fwP=(RES, 'fwP'), fwP1=(RES, 'fwP1'), maleP=(RES, 'maleP'))
DRY = '--dry' in sys.argv
if DRY: WHERE.update(fwP=(OFF, 'flywire'), fwP1=(OFF, 'flywire'), maleP=(OFF, 'male'))

inst = {}; sims = {}
for name, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); chan = b.sensory_channels(5); folder, tag = WHERE[name]
    for si, s in enumerate(SD.SIDES):
        meta = json.load(open(folder / f'meta_{tag}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
        M = sp.load_npz(folder / f'counts_{tag}_{s}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        nom = np.zeros((nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib['channels']}
        for mi, m in enumerate(mixtures):
            for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
        ign = np.array([i['ignited_at_step'] is not None for i in meta['items']])
        inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=ign)
        sims[f'{name}_{s}'] = dict(w_scale_simulated=meta['w_scale'], w_scale_here=b.w_scale, tripped_guard=int(ign.sum()), spikes=int(sum(i['spikes'] for i in meta['items'])))
calib_ok = bool(DRY or all(abs(v['w_scale_simulated'] - v['w_scale_here']) < 1e-9 for v in sims.values()))
LADDER = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity'); LEARNED = LADDER + ('ridge_cf', 'kernel_ridge')


def set_stat(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) == 0: return dict(n_sets=0, median=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n_sets=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1):
        R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def detector(pn, s):
    """D1 to D3 on one side with the Princeton build `pn` ('fwP' or 'fwP1')."""
    Pn, Bn, Mn = inst[(pn, s)], inst[('fwB', s)], inst[('maleB', s)]; ok = ~(Pn['ign'] | Bn['ign'] | Mn['ign'])
    out = dict(side=s, build=pn, n_stimuli=int(ok.sum()), tripped_guard=dict(princeton=int(Pn['ign'].sum()), buhmann=int(Bn['ign'].sum()), male=int(Mn['ign'].sum())), testable=bool(ok.sum() >= nm / 2))
    if not out['testable']: return out
    act = lambda I: (I['F'][ok] > 0).any((0, 1)); U = elig & (act(Pn) | act(Bn) | act(Mn)); XP, XB, XM = Pn['F'].mean(1), Bn['F'].mean(1), Mn['F'].mean(1)
    sc = {k: np.full(nm, np.nan) for k in ('detector', 'connectome', 'detector_reverse', 'connectome_reverse', 'ceiling', 'ceiling_princeton', 'W_diff_P_to_B', 'W_diff_B_to_P')}
    sc['detector'][ok] = tr_.primary(XP[ok][:, U], Bn['F'][ok][:, :, U]); sc['connectome'][ok] = tr_.primary(XM[ok][:, U], Bn['F'][ok][:, :, U])
    sc['detector_reverse'][ok] = tr_.primary(XB[ok][:, U], Pn['F'][ok][:, :, U]); sc['connectome_reverse'][ok] = tr_.primary(XB[ok][:, U], Mn['F'][ok][:, :, U])
    sc['ceiling'][ok] = tr_.corr_rows(Bn['F'][ok][:, 0][:, U], Bn['F'][ok][:, 1][:, U]); sc['ceiling_princeton'][ok] = tr_.corr_rows(Pn['F'][ok][:, 0][:, U], Pn['F'][ok][:, 1][:, U])
    for A, Bt, Xs, key in ((Pn, Bn, XP, 'W_diff_P_to_B'), (Bn, Pn, XB, 'W_diff_B_to_P')):
        Ds = tr_.drive(Xs, A['S'], A['n'])[:, U]
        for f in range(nfold):
            te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
            if te.sum() == 0 or fit.sum() == 0: continue
            th, sl = tr_.fit_transfer(Ds[fit], Xs[fit][:, U]); sc[key][te] = tr_.primary(tr_.wiring_predict(Xs[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'), Bt['F'][te][:, :, U])
    med = lambda k: round(float(np.nanmedian(sc[k][ok])), 4)
    with np.errstate(divide='ignore', invalid='ignore'):
        share = (1 - sc['detector']) / (1 - sc['connectome']); gap = sc['ceiling'] - sc['connectome']; share_c = np.where(gap > 0, (sc['ceiling'] - sc['detector']) / gap, np.nan)
    d3_tested = bool(med('ceiling') - med('detector') > 0.02)
    out.update(n_units=int(U.sum()), n_channel_sets=len({sets[i] for i in np.flatnonzero(ok)}), medians={k: med(k) for k in sc},
               D1_detector_minus_connectome=set_stat(sc['detector'] - sc['connectome'], ok), D1_reverse_detector_minus_connectome=set_stat(sc['detector_reverse'] - sc['connectome_reverse'], ok),
               D2_share_of_shortfall=dict(median=round(float(np.nanmedian(share[ok])), 4), median_relative_to_ceiling=round(float(np.nanmedian(share_c[ok])), 4)),
               D3_tested=d3_tested, D3_P_to_B_W_diff_minus_r0=set_stat(sc['W_diff_P_to_B'] - sc['detector'], ok), D3_B_to_P_W_diff_minus_r0=set_stat(sc['W_diff_B_to_P'] - sc['detector_reverse'], ok))
    return out


def run_pair(src, tgt):
    """D4: one direction of the main result (new-channel test, as K0 of the controls study)."""
    A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign'])
    out = dict(source='_'.join(src), target='_'.join(tgt), n_mixtures_analysed=int(ok.sum()), testable=bool(ok.sum() >= nm / 2))
    if not out['testable']: return out
    Xf = A['F'].mean(1); Yall = Bt['F']; U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1)
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]; sc = None
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        mk = A['nom'][fit] > 0; gain = float((Xf[fit][mk] * A['nom'][fit][mk]).sum() / max((A['nom'][fit][mk] ** 2).sum(), 1e-30))
        preds = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), W_diff=tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'),
                     W_forward=tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'forward'), S_forward=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gain, 2)[:, U])
        for name in ('ridge_cf', 'kernel_ridge'):
            preds[name] = L.select(L.LEARNERS[name], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
        if sc is None: sc = {k: np.full(nm, np.nan) for k in preds}
        for k, p_ in preds.items(): sc[k][te] = tr_.primary(p_, Ytr[te])
    med = lambda v: tr_.summarise(v[ok], ceil[ok])['median']
    best = max(LEARNED, key=lambda k: med(sc[k]) if med(sc[k]) is not None else -9); D = lambda x, y: sc[x] - sc[y]
    out.update(n_units=int(U.sum()), n_channel_sets=len({sets[i] for i in np.flatnonzero(ok)}), medians={k: med(v) for k, v in sc.items()}, ceiling=round(float(np.nanmedian(ceil[ok])), 4),
               W_diff_vs_r0=set_stat(D('W_diff', 'r0_anatomical'), ok), W_diff_vs_best_learned=dict(best_learned=best, **set_stat(D('W_diff', best), ok)),
               W_diff_vs_S_forward=set_stat(D('W_diff', 'S_forward'), ok), S_forward_vs_r0=set_stat(D('S_forward', 'r0_anatomical'), ok))
    return out


def four(fw, ma): return [run_pair(a, b) for s in SD.SIDES for a, b in (((fw, s), (ma, s)), ((ma, s), (fw, s)))]
d4_holds = lambda rows: bool(all(r['testable'] and r['W_diff_vs_r0']['holds'] and r['W_diff_vs_best_learned']['holds'] for r in rows))
ref_rows = four('fwB', 'maleB')
ctl = {(r['source'], r['target']): r['medians'] for r in json.load(open('results/controls/results.json'))['across_primary']}; nm_ = lambda x: x.replace('fwB', 'flywire').replace('maleB', 'male'); rep = []
for r in ref_rows:
    o = ctl[(nm_(r['source']), nm_(r['target']))]
    rep.append(dict(direction=f"{r['source']} -> {r['target']}", **{k: [r['medians'][k], o[k]] for k in ('r0_anatomical', 'W_diff', 'W_forward', 'S_forward')}))
reproduces = bool(all(abs(x[k][0] - x[k][1]) < 1e-4 for x in rep for k in ('r0_anatomical', 'W_diff', 'W_forward', 'S_forward')))
result = dict(plan='docs/analysis_plan_syndet.md', n_types_universe=T, n_types_eligible=int(elig_t.sum()), simulations=sims, calibration_matches_simulations=calib_ok,
              princeton_build=B['fwP1'].con.provenance, calibration=dict(fwP=B['fwP'].info.get('calibration'), maleB=B['maleB'].info.get('calibration'), maleP=B['maleP'].info.get('calibration')),
              check=dict(rows=rep, reproduces_controls=reproduces, holds=bool(reproduces and calib_ok)), D4_buhmann=ref_rows)
if result['check']['holds']:
    prim = [detector('fwP', s) for s in SD.SIDES]; sec = [detector('fwP1', s) for s in SD.SIDES]

    def d3(rows):
        t = [x for x in rows if x['testable'] and x['D3_tested']]
        return dict(tested=bool(t), holds=bool(t and all(x['D3_P_to_B_W_diff_minus_r0']['holds'] and x['D3_B_to_P_W_diff_minus_r0']['holds'] for x in t)))
    d1 = lambda rows: bool(all(x['testable'] and x['D1_detector_minus_connectome']['holds'] for x in rows))
    p4 = four('fwP', 'maleB'); s4 = four('fwP1', 'maleP')
    result.update(primary=dict(sides=prim, D1_holds=d1(prim), D3=d3(prim), D4=p4, D4_holds=d4_holds(p4)), secondary=dict(sides=sec, D1_holds=d1(sec), D3=d3(sec), D4=s4, D4_holds=d4_holds(s4)))
if DRY:
    if '--dry-out' in sys.argv: json.dump(result, open(sys.argv[sys.argv.index('--dry-out') + 1], 'w'))      # outside the repository, for testing sd_report.py only
    json.dumps(result); print('DRY RUN OK | reproduces the controls study:', reproduces, '| sections:', sorted(result)); sys.exit(0)
json.dump(result, open(RES / 'results.json', 'w'), indent=1)
print('written results/syndet/results.json | check holds:', result['check']['holds'], '| D1:', result.get('primary', {}).get('D1_holds'), '| D3:', result.get('primary', {}).get('D3'), '| D4:', result.get('primary', {}).get('D4_holds'))
