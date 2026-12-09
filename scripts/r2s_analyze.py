"""Stream A2: all statistics of docs/analysis_plan_revision2_stats.md, exactly as frozen there.
Reads the captures (results/revision2_stats/capture/, inventory.json), the explicit vectors (explicit_*.npz,
explicit_xstim.json) and existing result files; writes results/revision2_stats/results.json.

    python scripts/r2s_analyze.py
"""
import glob, json, re
from pathlib import Path
import numpy as np
from scipy import stats

R = Path('results/revision2_stats'); SEED = 20261208; NB = 10000
OFF = 'results/crossanimal_official'


# ------------------------------------------------------------------------------------------------ the channel-level test
def wilcoxon_p(v):
    v = v[np.isfinite(v)]
    return float(stats.wilcoxon(v).pvalue) if len(v) and np.any(v != 0) else 1.0


def hodges_lehmann(v):
    v = np.sort(v[np.isfinite(v)]); n = len(v)
    if n < 3: return None, [None, None]
    w = np.sort((v[:, None] + v[None, :])[np.triu_indices(n)] / 2); M = len(w)
    k = int(np.floor(n * (n + 1) / 4 - 1.959964 * np.sqrt(n * (n + 1) * (2 * n + 1) / 24)))
    k = max(k, 0)
    return round(float(np.median(w)), 4), [round(float(w[k]), 4), round(float(w[M - k - 1]), 4)]


class Lib:
    def __init__(self, mixtures):
        self.mix = mixtures; self.n = len(mixtures); self.fold = np.array([m.get('fold', -1) for m in mixtures])
        self.single = np.array([m.get('kind') == 'single' for m in mixtures]); self.chans = sorted({c for m in mixtures for c in m['channels']})
        cl = {c: i for i, c in enumerate(self.chans)}; self.C = np.zeros((self.n, len(self.chans)))
        for i, m in enumerate(mixtures):
            for c in m['channels']: self.C[i, cl[c]] = 1.0
        setkey = {}; self.setcode = np.array([setkey.setdefault((m.get('fold', -1), tuple(m['channels'])), len(setkey)) for m in mixtures]); self.nset = len(setkey)
        setkey2 = {}; self.setcode2 = np.array([setkey2.setdefault(tuple(m['channels']), len(setkey2)) for m in mixtures]); self.nset2 = len(setkey2)

    def channel_scores(self, D, single_only=False):
        v = np.isfinite(D); x = np.where(v, D, 0.0); w = v.astype(float)
        C = self.C * self.single[:, None] if single_only else self.C
        s = C.T @ x; n = C.T @ w
        return s[n > 0] / n[n > 0]

    def original(self, D, how):
        """The aggregation of an original test, for the reproduction check."""
        v = np.isfinite(D); x = np.where(v, D, 0.0); w = v.astype(float)
        if how == 'stimulus': return D[v]
        if how in ('set', 'set_nofold'):
            code, k = (self.setcode, self.nset) if how == 'set' else (self.setcode2, self.nset2)
            s = np.bincount(code, x, k); n = np.bincount(code, w, k); return s[n > 0] / n[n > 0]
        return self.channel_scores(D, single_only=(how == 'channel_single'))


def chan_test(v, seed=SEED):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if len(v) < 6: return dict(n_channels=int(len(v)), median=None, wilcoxon_p=None, holds=False, testable=False)
    p = wilcoxon_p(v); med = float(np.median(v)); rng = np.random.default_rng(seed)
    bs = np.median(v[rng.integers(0, len(v), (NB, len(v)))], axis=1); hl, hci = hodges_lehmann(v)
    return dict(n_channels=int(len(v)), median=round(med, 4), ci95=[round(float(q), 4) for q in np.quantile(bs, [0.025, 0.975])], hodges_lehmann=hl, hl_ci95=hci,
                n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01), testable=True)


def full_test(D, L):
    """Channel level (a) and (b), per-fold signs, and the per-stimulus median of D."""
    fin = np.isfinite(D)
    folds = [float(np.median(D[fin & (L.fold == f)])) if (fin & (L.fold == f)).any() else None for f in sorted(set(L.fold[fin].tolist()))]
    return dict(n_stimuli=int(fin.sum()), median_stimuli=round(float(np.median(D[fin])), 4) if fin.any() else None,
                a=chan_test(L.channel_scores(D)), b=chan_test(L.channel_scores(D, True)),
                fold_medians=[None if x is None else round(x, 4) for x in folds], folds_positive=int(sum(1 for x in folds if x is not None and x > 0)), n_folds=len(folds))


# ------------------------------------------------------------------------------------------------ libraries of each capture
_libs = {}
def lib_for(stage, argv, env):
    res = None
    if '--res' in argv: res = argv[argv.index('--res') + 1]
    elif env.get('FLYALIGN_XA_RES'): res = env['FLYALIGN_XA_RES']
    if stage == 'banc': res = 'results/threeanimal2'
    if stage == 'central': res = 'results/central'
    res = res or OFF
    if stage in ('calib',): res = OFF                       # the calibration folders hold a copy of the official library
    key = (res, stage in ('learners', 'baselines'))
    if key not in _libs:
        mix = json.load(open(Path(res) / 'library.json'))['mixtures']
        if key[1]: mix = mix + json.load(open('results/crossanimal_ext/library.json'))['mixtures']
        _libs[key] = Lib(mix)
    return _libs[key]


# ------------------------------------------------------------------------------------------------ part 1: captured tests
def captured():
    inv = json.load(open(R / 'inventory.json')); vecs = {}; rows = []
    for st_dir in sorted((R / 'capture').iterdir()):
        for f in st_dir.glob('*.npz'): vecs[(st_dir.name, f.name)] = np.load(f)['D']
    for r in inv:
        e = dict(stage=r['stage'], script=r['script'], argv=r['argv'], env=r['env'], direction=r['direction'], keys=r['keys'], where=r['where'], agg=r['agg'],
                 original=dict(n=r['n'], median=r['median'], p=r['p']), call=r['call'])
        if r['vec'] is None:
            e['status'] = 'not recovered' + (f": {r['error']}" if r.get('error') else ''); rows.append(e); continue
        D = vecs[(r['stage'], r['capture'])][r['vec']]; L = lib_for(r['stage'], r['argv'], r['env']); assert len(D) == L.n, (r['stage'], len(D), L.n)
        o = L.original(D, r['agg']); po = wilcoxon_p(o)
        e['reproduces'] = bool(len(o) == r['n'] and abs(float(np.median(o)) - r['median']) < 1e-9 and (abs(po - r['p']) <= 1e-9 * max(1, r['p']) or np.isclose(po, r['p'], rtol=1e-6)))
        e['status'] = 'ok'; e.update(full_test(D, L)); e['_D'] = D; e['_L'] = L
        rows.append(e)
    return rows


def path_str(w): return '/'.join(map(str, w))


def find(rows, stage=None, file=None, pat=None, direction=None):
    out = []
    for r in rows:
        if stage and r['stage'] != stage: continue
        ps = [path_str(w) for w in r['where']]
        if file and not any(p.startswith(file) for p in ps): continue
        if pat and not any(re.search(pat, p) for p in ps): continue
        if direction and r['direction'] != list(direction): continue
        out.append(r)
    return out


# ------------------------------------------------------------------------------------------------ main
def main():
    rows = captured()
    ok = [r for r in rows if r['status'] == 'ok']
    out = dict(plan='docs/analysis_plan_revision2_stats.md', seed=SEED, bootstrap_resamples=NB,
               validity=dict(n_tests=len(rows), n_recovered=len(ok), n_reproduce=sum(r['reproduces'] for r in ok), n_located=sum(1 for r in rows if r['where']),
                             not_recovered=[dict(stage=r['stage'], where=[path_str(w) for w in r['where']], call=r['call'], status=r['status']) for r in rows if r['status'] != 'ok'],
                             not_reproduced=[dict(stage=r['stage'], where=[path_str(w) for w in r['where']]) for r in ok if not r['reproduces']]))
    out['tests'] = [{k: v for k, v in r.items() if not k.startswith('_')} for r in rows]
    import r2s_parts as P                                   # the planned predictions, parts 2 to 4 (scripts/r2s_parts.py)
    out.update(P.all_parts(rows, full_test, chan_test, Lib))
    json.dump(out, open(R / 'results.json', 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
    print('written', R / 'results.json', '| tests', len(rows), 'recovered', len(ok), 'reproduce', out['validity']['n_reproduce'])


if __name__ == '__main__':
    main()
