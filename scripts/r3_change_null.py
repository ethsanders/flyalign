"""docs/analysis_plan_revision3.md, engine C: the within-fold permutation null for the change score.

  python scripts/r3_change_null.py --pair brain|central|vnc|hemibrain [--nperm 1000]  ->  results/revision3/null_change_<pair>.json

Loading, units, folds, fits, the predicted change and its residualisation are those of scripts/r2n_null.py (brain,
nerve cord; central = the brain loader on results/central with FLYALIGN_XA_DRIVEN) and scripts/hb_analyze.py
(hemibrain).  For each fold the change score of every stimulus's predicted change is computed against the target
response of every stimulus of the fold, residualised on the source trial of the stimulus being predicted (as the dry
run of scripts/xa_change.py and r2n_null.py do); the null then reads these matrices with the permutations of
r2n_null.py (seed 20261209, generator per direction index, fold order).  Channel-disjoint null descriptive (20261210).
Comparisons: C1 (the W-diff change score, against zero) and C2 (target's wiring minus the wrong wiring: the source's
other side; for the hemibrain C2a restricted permutation and C2b third animal)."""
import argparse, json, os, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_

ap = argparse.ArgumentParser(); ap.add_argument('--pair', choices=('brain', 'central', 'vnc', 'hemibrain'), required=True); ap.add_argument('--nperm', type=int, default=1000)
a = ap.parse_args(); t0 = time.time(); OUT = Path('results/revision3'); OUT.mkdir(parents=True, exist_ok=True); SEED, SEED_DJ = 20261209, 20261210


def load_brainlike(names, RES, loader, chan_of, sides):
    lib = json.load(open(RES / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
    B = loader(); types = np.array(sorted((set(B[names[0]].cell_type) | set(B[names[1]].cell_type)) - {''})); T = len(types); lut = {t: i for i, t in enumerate(types)}
    elig_t = np.ones(T, bool)
    for b in B.values():
        n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
    inst = {}
    for name in names:
        b = B[name]; P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); chan = chan_of(b)
        for si, s in enumerate(sides):
            meta = json.load(open(RES / f'meta_{name}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
            M = sp.load_npz(RES / f'counts_{name}_{s}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
            F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
            inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
    return lib, mixtures, T, np.concatenate([elig_t, elig_t]), inst


if a.pair in ('brain', 'central'):
    if a.pair == 'central':
        os.environ.setdefault('FLYALIGN_XA_DRIVEN', 'results/central/driven_types.json'); os.environ['FLYALIGN_XA_RES'] = 'results/central'
    else:
        os.environ['FLYALIGN_XA_RES'] = 'results/crossanimal_official'
    import xa_common as X
    RES = Path(os.environ['FLYALIGN_XA_RES']); SIDES = X.SIDES; names = ('flywire', 'male')
    lib, mixtures, T, elig, inst = load_brainlike(names, RES, lambda: X.load('both'), lambda b: b.sensory_channels(5), SIDES)
    prim = [((names[0], s), (names[1], s)) for s in SIDES] + [((names[1], s), (names[0], s)) for s in SIDES]
    other = lambda k: (k[0], SIDES[1 - SIDES.index(k[1])]); WRONG = lambda src, tgt: {'C2: change score, target wiring - source other side': inst[other(src)]}
    REF = json.load(open('results/central/change/results.json' if a.pair == 'central' else 'results/change/results.json'))['across_primary']
    OK_GLOBAL = None
elif a.pair == 'vnc':
    import vnc_common as V
    RES = V.RES; SIDES = V.SIDES; names = ('male', 'banc')
    lib, mixtures, T, elig, inst = load_brainlike(names, RES, V.load, lambda b: V.channels(b, 5), SIDES)
    prim = [(('male', s), ('banc', s)) for s in SIDES] + [(('banc', s), ('male', s)) for s in SIDES]
    other = lambda k: (k[0], SIDES[1 - SIDES.index(k[1])]); WRONG = lambda src, tgt: {'C2: change score, target wiring - source other side': inst[other(src)]}
    REF = json.load(open(RES / 'results.json'))['directions']; OK_GLOBAL = None
else:
    import hb_common as H
    os.environ.setdefault('FLYALIGN_HB_DRIVEN', 'results/hemibrain/driven_types.json')
    RES = H.RES; lib = json.load(open(RES / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
    B = H.load(); types = H.universe(B); T = len(types); lut = {t: i for i, t in enumerate(types)}
    elig_t = H.unit_eligible(B, types); elig = np.concatenate([elig_t, np.zeros(T, bool)])
    inst = {}
    for name, side in H.INSTANCES:
        b = B[name]; si = H.SIDES.index(side); P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
        meta = json.load(open(RES / f'meta_{name}_{side}.json')); assert [i['id'] for i in meta['items']] == ids
        M = sp.load_npz(RES / f'counts_{name}_{side}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        inst[(name, side)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
    OK_GLOBAL = ~np.any([v['ign'] for v in inst.values()], 0)
    U_GLOBAL = elig & np.any([(v['F'][OK_GLOBAL] > 0).any((0, 1)) for v in inst.values()], 0)
    pr = np.arange(T); idx = np.flatnonzero(elig_t); pr[idx] = np.random.default_rng(11).permutation(idx); perm_r = np.concatenate([pr, pr + T])
    FW = (('flywire', 'left'), ('flywire', 'right')); HB = ('hemibrain', 'right'); MA = ('male', 'right')
    prim = [(f, HB) for f in FW] + [(HB, f) for f in FW]

    def WRONG(src, tgt):
        Bt = inst[tgt]; w = {'C2a: change, target wiring - restricted permutation': dict(S=Bt['S'][perm_r][:, perm_r].tocsc(), n=Bt['n'][perm_r])}
        names_ = {src[0], tgt[0]}
        W3 = MA if names_ == {'flywire', 'hemibrain'} else HB if names_ == {'flywire', 'male'} else FW[1] if names_ == {'hemibrain', 'male'} else None
        if W3: w['C2b: change, target wiring - third animal'] = inst[W3]
        return w
    REF = json.load(open(RES / 'analysis/results.json'))['primary']

nm = len(mixtures); fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
chans = sorted({c for m in mixtures for c in m['channels']}); CM = np.zeros((nm, len(chans)))
for i, m in enumerate(mixtures):
    for c in m['channels']: CM[i, chans.index(c)] = 1.0
SINGLE = np.array([m['kind'] == 'single' for m in mixtures]); sets_ = [set(m['channels']) for m in mixtures]


def resid(M, x):
    Mc = M - M.mean(1, keepdims=True); xc = x - x.mean(-1, keepdims=True); den = (xc * xc).sum(-1, keepdims=True)
    with np.errstate(invalid='ignore', divide='ignore'): beta = np.where(den > 0, (Mc * xc).sum(1, keepdims=True) / den, 0.0)
    return Mc - beta * xc


def unit(M):
    Mc = M - M.mean(1, keepdims=True); nr = np.sqrt((Mc ** 2).sum(1, keepdims=True))
    with np.errstate(invalid='ignore', divide='ignore'): return np.where(nr > 0, Mc / nr, np.nan)


def chan_vals(V, single=False):
    C = CM * SINGLE[:, None] if single else CM; fin = np.isfinite(V); s = np.where(fin, V, 0.0) @ C; n = fin.astype(float) @ C
    with np.errstate(invalid='ignore', divide='ignore'): return np.where(n > 0, s / n, np.nan)


def run(src, tgt, di):
    A, Bt = inst[src], inst[tgt]
    ok = OK_GLOBAL if OK_GLOBAL is not None else ~(A['ign'] | Bt['ign'])
    XA = A['F'].mean(1)
    U = U_GLOBAL if OK_GLOBAL is not None else elig & ((A['F'][ok] > 0).any((0, 1)) | (Bt['F'][ok] > 0).any((0, 1)))
    Xu = XA[:, U]; Ytr = Bt['F'][:, :, U]; DsA = tr_.drive(XA, A['S'], A['n'])[:, U]
    wrong = WRONG(src, tgt); keys = ('W_diff',) + tuple(wrong)
    G = {k: np.full((nm, nm), np.nan) for k in keys}; done = np.zeros(nm, bool)
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); ti = np.flatnonzero(te)
        if not len(ti) or not fit.any(): continue
        th, sl = tr_.fit_transfer(DsA[fit], Xu[fit]); acc = {k: np.zeros((len(ti), len(ti))) for k in keys}
        for h in (0, 1):
            Xa = A['F'][te, h]; Xau = Xa[:, U]; Xb = A['F'][te, 1 - h][:, U]
            wc = lambda I: tr_.wiring_predict(Xa, U, A['S'], A['n'], I['S'], I['n'], th, sl, 2, 'diff') - Xau
            Cn = {'W_diff': unit(resid(wc(Bt), Xau))}
            for k, I in wrong.items(): Cn[k] = unit(resid(wc(I), Xau))
            for k_ in (0, 1):
                Yk = Ytr[ti, k_]
                for r, i in enumerate(ti):
                    Yr = unit(resid(Yk, Xb[r]))                       # every target of the fold, residualised on the source trial of stimulus i
                    for k in keys: acc[k][r] += (Yr @ Cn[k][r]) / 4
        for k in keys: G[k][np.ix_(ti, ti)] = acc[k]
        done |= te
    an = ok & done
    # the permutations of r2n_null.py
    rng = np.random.default_rng([SEED, di]); Q = np.tile(np.arange(nm), (a.nperm, 1))
    for p in range(a.nperm):
        for f in range(nfold):
            idx = np.flatnonzero(an & (fold == f)); Q[p, idx] = idx[rng.permutation(len(idx))]
    aidx = np.flatnonzero(an); cand = {}; nfb = 0
    for i in aidx:
        c = [j for j in aidx if fold[j] == fold[i] and not (sets_[i] & sets_[j])]
        if not c: c = [j for j in aidx if not (sets_[i] & sets_[j])]; nfb += 1
        cand[i] = np.array(c, int)
    rng2 = np.random.default_rng([SEED_DJ, di]); QD = np.tile(np.arange(nm), (a.nperm, 1))
    for p in range(a.nperm):
        for i in aidx: QD[p, i] = cand[i][rng2.integers(len(cand[i]))]
    rows = np.arange(nm)
    score = lambda k, q: np.where(an[None, :], G[k][rows[None, :], q], np.nan)
    real = {k: np.where(an, np.diag(G[k]), np.nan) for k in keys}
    Dfun = {'C1: W_diff change score': lambda q: score('W_diff', q)}
    for k in wrong: Dfun[k] = (lambda kk: (lambda q: score('W_diff', q) - score(kk, q)))(k)
    out = {}
    for name, fn in Dfun.items():
        Dr = fn(np.arange(nm)[None, :])[0]; cv = chan_vals(Dr); cv = cv[np.isfinite(cv)]; m = float(np.median(cv)); pw = tr_.wilcoxon_p(cv)
        nul = np.nanmedian(chan_vals(fn(Q)), 1); p99, p95 = float(np.quantile(nul, 0.99)), float(np.quantile(nul, 0.95))
        e = dict(real_median=round(m, 4), real_median_single_channel=round(float(np.nanmedian(chan_vals(Dr, True))), 4), n_channels=int(len(cv)), n_better=int((cv > 1e-12).sum()),
                 wilcoxon_p=pw, null_median=round(float(np.median(nul)), 4), null_p95=round(p95, 4), null_p99=round(p99, 4), null_subtracted=round(m - float(np.median(nul)), 4),
                 permutation_p=round((1 + int((nul >= m).sum())) / (1 + a.nperm), 5), holds_channel_level=bool(m > 0 and pw < 0.01), holds_null_rule=bool(m > 0 and pw < 0.01 and m > p99))
        if nfb == 0:
            nd = np.nanmedian(chan_vals(fn(QD)), 1); q99 = float(np.quantile(nd, 0.99))
            e['disjoint'] = dict(null_median=round(float(np.median(nd)), 4), null_p95=round(float(np.quantile(nd, 0.95)), 4), null_p99=round(q99, 4),
                                 permutation_p=round((1 + int((nd >= m).sum())) / (1 + a.nperm), 5), holds=bool(m > 0 and pw < 0.01 and m > q99))
        else:
            e['disjoint'] = None
        out[name] = e
    tag = f"{'_'.join(src)}__{'_'.join(tgt)}"
    # reproduction of the original change scores (validity 2)
    repro = {}
    if a.pair in ('brain', 'central'):
        rc = next(r for r in REF if r['source'] == '_'.join(src) and r['target'] == '_'.join(tgt))['tests']
        for name, k in (('C1: W_diff change score', 'C1_W_diff_above_zero'), ('C2: change score, target wiring - source other side', 'C2_W_diff_vs_other_wiring')):
            ref = rc[k]['channels']['median']; here = out[name]['real_median_single_channel']; repro[name] = dict(reference_single_channel=ref, here=here, holds=bool(abs(here - ref) < 1e-4))
    elif a.pair == 'vnc':
        rt = next(r for r in REF if r['source'] == '_'.join(src) and r['target'] == '_'.join(tgt))['tests']
        for name, k in (('C1: W_diff change score', 'V6 (C1): W_diff change score'), ('C2: change score, target wiring - source other side', 'V7 (C2): change score, target wiring - other wiring')):
            ref = rt[k]['channel_level']['median']; here = out[name]['real_median']; repro[name] = dict(reference=ref, here=here, holds=bool(abs(here - ref) < 1e-4))
    else:
        rt = next(r for r in REF if r['source'] == '_'.join(src) and r['target'] == '_'.join(tgt))['tests']
        for name in out:
            k = name if name in rt else None
            if k is None: continue
            ref = rt[k]['channel_level']['median']; here = out[name]['real_median']; repro[name] = dict(reference=ref, here=here, holds=bool(abs(here - ref) < 1e-4))
    return dict(direction=tag, direction_index=di, n_stimuli_analysed=int(an.sum()), n_units=int(U.sum()), n_cross_fold_fallback=nfb, comparisons=out, reproduction=repro)


rows = []
for i, (src, tgt) in enumerate(prim):
    rows.append(run(src, tgt, i)); print(rows[-1]['direction'], {k: (v['real_median'], v['null_p99'], v['holds_null_rule']) for k, v in rows[-1]['comparisons'].items()}, rows[-1]['reproduction'], flush=True)
ks = list(rows[0]['comparisons'])
v3 = None
if a.pair in ('brain', 'vnc'):
    R2 = {d['direction']: d['comparisons']['C2: change score, target wiring - source other side'] for d in json.load(open(f'results/revision2_stats/null_{a.pair}.json'))['directions']}
    v3 = [dict(direction=r['direction'], here=[r['comparisons']['C2: change score, target wiring - source other side'][x] for x in ('real_median', 'null_median', 'null_p99')],
               revision2=[R2[r['direction']][x] for x in ('real_median', 'null_median', 'null_p99')]) for r in rows]
    for v in v3: v['holds'] = bool(all(abs(x - y) < 1e-4 for x, y in zip(v['here'], v['revision2'])))
json.dump(dict(plan='docs/analysis_plan_revision3.md', engine='C', pair=a.pair, res=str(RES), n_permutations=a.nperm, seed=SEED, n_channels=len(chans), directions=rows,
               verdict_null_rule={k: bool(all(r['comparisons'][k]['holds_null_rule'] for r in rows)) for k in ks},
               verdict_channel_level={k: bool(all(r['comparisons'][k]['holds_channel_level'] for r in rows)) for k in ks},
               validity=dict(reproduction_ok=bool(all(x['holds'] for r in rows for x in r['reproduction'].values())), same_permutations_as_revision2=v3),
               wall_s=round(time.time() - t0, 1)), open(OUT / f'null_change_{a.pair}.json', 'w'), indent=1)
print('wrote', OUT / f'null_change_{a.pair}.json')
