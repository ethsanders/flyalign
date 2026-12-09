"""Analysis of the depth study, exactly as frozen in docs/analysis_plan_depth.md.
  python scripts/dp_analyze.py --res results/depth/main --out results/depth/results.json
  python scripts/dp_analyze.py --res results/crossanimal_official --out results/depth/dryrun_official.json --dry
--dry: the dry run on the official library (already reported); adds the reproduction check against results/revision/results.json
(overall medians and the hop bins of R4, Table 2) and labels every verdict as a dry run."""
import argparse, json, warnings
from pathlib import Path
import numpy as np
from flyalign import translate as tr_
import xa_common as X, dp_common as DP

warnings.filterwarnings('ignore', category=RuntimeWarning)
ap = argparse.ArgumentParser(); ap.add_argument('--res', required=True); ap.add_argument('--out', required=True); ap.add_argument('--dry', action='store_true')
ap.add_argument('--perm', type=int, default=1000); a = ap.parse_args()
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); elig = DP.eligible(B, types)
lib, inst = DP.load_instances(a.res, B, types); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds']); chans_of = [tuple(m['channels']) for m in mixtures]
PRED = ('r0_anatomical', 'W_diff', 'S_forward')
TESTS = {'D1': ('any', '3', 'S_forward', 'r0_anatomical'), 'D2': ('strong', '>=4', 'S_forward', 'r0_anatomical'),
         'D1_W (secondary)': ('any', '3', 'W_diff', 'r0_anatomical'), 'D2_W (secondary)': ('strong', '>=4', 'W_diff', 'r0_anatomical'),
         'D2_any (any-edge >= 4, descriptive)': ('any', '>=4', 'S_forward', 'r0_anatomical')}
NULL_TESTS = ('D1', 'D2', 'D1_W (secondary)', 'D2_W (secondary)'); NULL_BINS = (('any', '3'), ('strong', '>=4'))
MIN_STIM, MIN_CH = 50, 15


def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1): R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def gain_of(I, Xf, fit):
    mk = I['nom'][fit] > 0
    return float((Xf[fit][mk] * I['nom'][fit][mk]).sum() / max((I['nom'][fit][mk] ** 2).sum(), 1e-30))


def chan_values(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)):
        for c in chans_of[i]: g.setdefault(c, []).append(d[i])
    return g


def chan_stat(d, mask, seed=20261208, nb=10000):
    g = chan_values(d, mask); v = np.array([np.mean(x) for x in g.values()]); ns = int((mask & np.isfinite(d)).sum())
    if len(v) < 3: return dict(n_stimuli=ns, n_channels=int(len(v)), median=None, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v)); rng = np.random.default_rng(seed)
    bs = np.median(v[rng.integers(0, len(v), (nb, len(v)))], axis=1)
    return dict(n_stimuli=ns, n_channels=int(len(v)), median=round(med, 4), ci95=[round(float(q), 4) for q in np.quantile(bs, [0.025, 0.975])],
                n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def chan_median(dvals, idx):
    g = {}
    for i, v in zip(idx, dvals):
        if np.isfinite(v):
            for c in chans_of[i]: g.setdefault(c, []).append(v)
    return float(np.median([np.mean(x) for x in g.values()])) if g else np.nan


md = lambda v: round(float(np.nanmedian(v)), 4) if np.isfinite(np.asarray(v, float)).any() else None


def run(src, tgt, di):
    A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign'])
    XA = A['F'].mean(1); XB = Bt['F'].mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Bt['F'][ok] > 0).any((0, 1))); Xu = XA[:, U]; Ytr = Bt['F'][:, :, U]; Y = Ytr.mean(1)
    ceilB = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); DsA = tr_.drive(XA, A['S'], A['n'])[:, U]; nu = int(U.sum())
    pred = {k: np.full((nm, nu), np.nan) for k in PRED}; sc = {k: np.full(nm, np.nan) for k in PRED}
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        th, sl = tr_.fit_transfer(DsA[fit], Xu[fit]); gA = gain_of(A, XA, fit)
        P = dict(r0_anatomical=Xu[te], W_diff=tr_.wiring_predict(XA[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'),
                 S_forward=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U])
        for k, p_ in P.items(): pred[k][te] = p_; sc[k][te] = tr_.primary(p_, Ytr[te])
    medB = {k: tr_.summarise(sc[k][ok], ceilB[ok])['median'] for k in PRED}
    adj, cut = DP.adjacency(Bt['S'], Bt['n']); idxU = np.flatnonzero(U); cache = {}
    H = {(ad, b): dict(qual=np.zeros(nm, bool), nact=np.zeros(nm, int), conv={k: np.full(nm, np.nan) for k in PRED}, drop={k: np.full(nm, np.nan) for k in PRED},
                       ceil=np.full(nm, np.nan), mask={}) for ad in DP.ADJ for b in DP.BINS}
    loop = np.flatnonzero(ok & np.isfinite(sc['W_diff']))
    for i in loop:
        srcs = tuple(np.flatnonzero(Bt['nom'][i] > 0))
        if srcs not in cache: cache[srcs] = {ad: DP.dist_from(adj[ad], srcs)[idxU] for ad in DP.ADJ}
        act = (XA[i, U] > 0) | (Y[i] > 0)
        for ad in DP.ADJ:
            for b in DP.BINS:
                m = DP.bin_mask(cache[srcs][ad], b); h = H[(ad, b)]; h['nact'][i] = int((m & act).sum())
                if h['nact'][i] < 10: continue
                h['qual'][i] = True; h['mask'][i] = m; h['ceil'][i] = tr_.corr_rows(Ytr[i:i + 1, 0][:, m], Ytr[i:i + 1, 1][:, m])[0]
                for k in PRED:
                    h['drop'][k][i] = float(tr_.primary(pred[k][i:i + 1][:, m], Ytr[i:i + 1][:, :, m])[0]); h['conv'][k][i] = DP.score(pred[k][i][m], Ytr[i][:, m])
    out = dict(source='_'.join(src), target='_'.join(tgt), n_units=nu, n_stimuli=int(ok.sum()), excluded_by_guard=int((~ok).sum()), strong_edge_cut=round(cut, 6), medians=medB,
               ceiling_median=round(float(np.nanmedian(ceilB[ok])), 4))
    out['bins'] = {f'{ad}:{b}': dict(stimuli=int(h['qual'].sum()), stimuli_by_kind={kk: int((h['qual'] & (kind == kk)).sum()) for kk in sorted(set(kind))},
                                     channels=len(chan_values(np.where(h['qual'], 0.0, np.nan), h['qual'])), active_units_median=md(h['nact'][h['qual']]) if h['qual'].any() else None,
                                     ceiling_median=md(h['ceil'][h['qual']]) if h['qual'].any() else None,
                                     medians={k: md(h['conv'][k][h['qual']]) if h['qual'].any() else None for k in PRED},
                                     medians_drop_convention={k: md(h['drop'][k][h['qual']]) if h['qual'].any() else None for k in PRED},
                                     stimuli_with_constant_prediction={k: int(sum(np.ptp(pred[k][i][h['mask'][i]]) == 0 for i in np.flatnonzero(h['qual']))) for k in PRED})
                   for (ad, b), h in H.items()}
    # ---- planned tests
    tests = {}
    for name, (ad, b, k1, k0) in TESTS.items():
        h = H[(ad, b)]; d = h['conv'][k1] - h['conv'][k0]; st = chan_stat(d, h['qual'])
        st['testable'] = bool(st['n_stimuli'] >= MIN_STIM and st['n_channels'] >= MIN_CH); tests[name] = st
    # ---- D3: decline of the reduction's score over any-edge hops 1 > 2 > 3 (channel level)
    cm = {b: {c: np.mean(v) for c, v in chan_values(H[('any', b)]['conv']['S_forward'], H[('any', b)]['qual']).items()} for b in ('1', '2', '3')}
    common = sorted(set(cm['1']) & set(cm['2']) & set(cm['3'])); d3 = {}
    for x, y in (('1', '2'), ('2', '3')):
        v = np.array([cm[x][c] - cm[y][c] for c in common])
        d3[f'{x}>{y}'] = dict(n_channels=len(common), median=round(float(np.median(v)), 4) if len(v) else None, n_positive=int((v > 0).sum()), wilcoxon_p=tr_.wilcoxon_p(v) if len(v) else 1.0,
                              holds=bool(len(v) and np.median(v) > 0 and tr_.wilcoxon_p(v) < 0.01))
    hop_meds = [md(H[('any', b)]['conv']['S_forward'][H[('any', b)]['qual']]) for b in ('1', '2', '3')]
    rho = None
    if all(v is not None and v > 0 for v in hop_meds): rho = round(float(np.exp(np.polyfit([0, 1, 2], np.log(hop_meds), 1)[0])), 4)
    tests['D3'] = dict(steps=d3, testable=bool(len(common) >= MIN_CH), holds=bool(len(common) >= MIN_CH and all(s['holds'] for s in d3.values())),
                       channel_level_medians={b: md(list(cm[b].values())) if cm[b] else None for b in cm}, stimulus_medians=dict(zip(('1', '2', '3'), hop_meds)), geometric_rho=rho)
    # ---- permutation nulls (D1, D2 and their wiring-correction secondaries)
    rng = np.random.default_rng([20261209, di]); rng_dj = np.random.default_rng([20261210, di]); nulls = {}; ident_ok = True
    for ad, b in NULL_BINS:
        h = H[(ad, b)]; names = [n for n in NULL_TESTS if TESTS[n][:2] == (ad, b)]
        Q = np.flatnonzero(h['qual'] & np.isfinite(h['conv']['S_forward'] - h['conv']['r0_anatomical']))
        if len(Q) < 2: nulls.update({n: None for n in names}); continue
        C = {k: DP.score_matrix([(h['mask'][i], pred[k][i][h['mask'][i]]) for i in Q], Ytr[Q]) for k in PRED}
        for k in PRED: ident_ok &= bool(np.allclose(np.diag(C[k]), h['conv'][k][Q], equal_nan=True, atol=1e-10))
        fQ = fold[Q]; groups = [np.flatnonzero(fQ == f) for f in range(nfold)]
        cand = []
        for ii, i in enumerate(Q):
            same = [jj for jj in groups[fQ[ii]] if not set(chans_of[Q[jj]]) & set(chans_of[i])]
            cand.append(same if same else [jj for jj in range(len(Q)) if not set(chans_of[Q[jj]]) & set(chans_of[i])])
        cross = int(sum(1 for ii, i in enumerate(Q) if not [jj for jj in groups[fQ[ii]] if not set(chans_of[Q[jj]]) & set(chans_of[i])]))
        nw = {n: [] for n in names}; nd = {n: [] for n in names}
        for r in range(a.perm):
            j = np.empty(len(Q), int)
            for g in groups: j[g] = g[rng.permutation(len(g))]
            for n in names:
                k1, k0 = TESTS[n][2:]; nw[n].append(chan_median(C[k1][np.arange(len(Q)), j] - C[k0][np.arange(len(Q)), j], Q))
        draws = np.array([np.array(c_)[rng_dj.integers(0, len(c_), a.perm)] if len(c_) else np.full(a.perm, -1) for c_ in cand])   # (len(Q), perm)
        for r in range(a.perm):
            j = draws[:, r]; okj = j >= 0; jj = np.where(okj, j, 0)
            for n in names:
                k1, k0 = TESTS[n][2:]; dv = np.where(okj, C[k1][np.arange(len(Q)), jj] - C[k0][np.arange(len(Q)), jj], np.nan); nd[n].append(chan_median(dv, Q))
        for n in names:
            real = tests[n]['median']; e = {}
            for lab, v in (('within_fold', np.array(nw[n])), ('channel_disjoint', np.array(nd[n]))):
                v = v[np.isfinite(v)]
                e[lab] = dict(n=int(len(v)), median=round(float(np.median(v)), 4), p95=round(float(np.quantile(v, 0.95)), 4), p99=round(float(np.quantile(v, 0.99)), 4),
                              perm_p=round(float((1 + (v >= real).sum()) / (1 + len(v))), 4) if real is not None else None,
                              rule=bool(real is not None and tests[n]['holds'] and real > np.quantile(v, 0.99)))
            e['stimuli_drawing_across_folds'] = cross; nulls[n] = e
    for n in NULL_TESTS:
        t = tests[n]; t['null'] = nulls.get(n)
        t['holds_with_null'] = bool(t['testable'] and t['holds'] and t['null'] is not None and t['null']['within_fold']['rule'])
    out['tests'] = tests; out['null_identity_reproduces'] = bool(ident_ok)
    if a.dry: out['_H'] = {k: dict(stimuli=int(h['qual'].sum()), drop={kk: md(h['drop'][kk][h['qual']]) for kk in PRED}, act=md(h['nact'][h['qual']])) for k, h in H.items()}
    return out


rows = [run(s, t, di) for di, (s, t) in enumerate(DP.DIRECTIONS)]
seconds = {k: v['seconds'] for k, v in inst.items()}
result = dict(plan='docs/analysis_plan_depth.md', dry_run=bool(a.dry), res=a.res, library=dict(condition=lib.get('condition'), seconds=lib.get('seconds'), rate_range=lib.get('rate_range'),
              n_stimuli=nm, n_blocks=lib.get('n_blocks')), side_rule=X.SIDE_RULE, permutations=a.perm, thresholds=dict(min_stimuli=MIN_STIM, min_channels=MIN_CH), directions=rows)
if a.dry:
    rv = {(r['source'], r['target']): r for r in json.load(open('results/revision/results.json'))['directions']}; chk = []
    for r in rows:
        ref = rv[(r['source'], r['target'])]; ok_ = all(abs(r['medians'][k] - ref['medians'][k]) < 1e-4 for k in PRED)
        for ad in DP.ADJ:
            for b, e in ref['R4']['distance'][ad].items():
                h = r['_H'][(ad, b)]; ok_ &= (h['stimuli'] == e['stimuli']) and all((e[k] is None and h['drop'][k] is None) or abs(h['drop'][k] - e[k]) < 1e-4 for k in PRED)
                ok_ &= (h['act'] == e['active_units_median'])
        chk.append(dict(direction=f"{r['source']} -> {r['target']}", reproduces=bool(ok_)))
    for r in rows: r['_H'] = {f'{k[0]}:{k[1]}': v for k, v in r['_H'].items()}
    result['check_against_revision'] = dict(rows=chk, all=bool(all(c['reproduces'] for c in chk)))
verdict = {}
for n in ('D1', 'D2', 'D1_W (secondary)', 'D2_W (secondary)', 'D3'):
    ts = [r['tests'][n] for r in rows]
    if not all(t['testable'] for t in ts): verdict[n] = 'untestable'
    else: verdict[n] = 'held' if all(t['holds_with_null'] if n != 'D3' else t['holds'] for t in ts) else 'failed'
result['verdict'] = verdict; result['null_identity_reproduces'] = all(r['null_identity_reproduces'] for r in rows)
json.dump(result, open(a.out, 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('written', a.out, '| verdict', verdict, '| identity', result['null_identity_reproduces'], '| check', result.get('check_against_revision', {}).get('all'))
