"""docs/analysis_plan_revision3.md, engine C for the hemibrain pair, on the hemibrain study's own code path.

scripts/hb_analyze.py is executed unchanged except for one inserted block, placed right after the line that accumulates
the change score (`for k in ch: acc[k] += ...`).  The block records, per direction, fold and prediction k, the matrix
G[i, j] = the same partial correlation the study computes for stimulus i (predicted change of i, residualised on the
source trial h of i, against the target trial k_ of stimulus j residualised on the other source trial of i), summed over
h and k_ with the study's weight 1/4.  The diagonal is therefore the study's own change score (checked to 1e-9), and the
units, channels, folds and analysed stimuli are the study's (879 units, 190 stimuli).  The within-fold permutation null
reassigns targets within a fold with the frozen rule of docs/analysis_plan_revision2_null.md (seed [20261209, i]).
The study's own outputs are written to a scratch folder (--hb-out), never over the committed results.
  python scripts/r3_hb_change_null.py --hb-out results/revision3/hb_rerun --out results/revision3/null_change_hemibrain_hb.json"""
import argparse, json, re, sys, time
from pathlib import Path
import numpy as np
from scipy import stats

ap = argparse.ArgumentParser(); ap.add_argument('--hb-out', default='results/revision3/hb_rerun'); ap.add_argument('--out', default='results/revision3/null_change_hemibrain_hb.json')
ap.add_argument('--nperm', type=int, default=1000); a = ap.parse_args(); t0 = time.time()
SEED, SEED_DJ = 20261209, 20261210
PRIMARY = {'flywire_left__hemibrain_right': 0, 'flywire_right__hemibrain_right': 1, 'hemibrain_right__flywire_left': 2, 'hemibrain_right__flywire_right': 3}
KEYS = ('W_diff', 'W_diff_permuted', 'W_diff_third_animal')
COMP = {'C1: W_diff change score': ('W_diff', None), 'C2a: change, target wiring - restricted permutation': ('W_diff', 'W_diff_permuted'),
        'C2b: change, target wiring - third animal': ('W_diff', 'W_diff_third_animal')}

src = Path('scripts/hb_analyze.py').read_text(encoding='utf-8')
anchor = re.search(r'^( +)for k in ch: acc\[k\] \+= tr_\.corr_rows\(chr_\[k\], Yr\) / 4\n', src, re.M)
assert anchor and src.count(anchor.group(0)) == 1, 'anchor line not found exactly once in scripts/hb_analyze.py'
ind = anchor.group(1)
block = (f"{ind}for _k in _R3_KEYS:\n"
         f"{ind}    if _k not in chr_: continue\n"
         f"{ind}    _r = _R3G.setdefault('_'.join(src) + '__' + '_'.join(tgt), {{}}).setdefault(id(chg), dict(nU=int(U.sum()), ok=np.asarray(ok).copy(), blocks={{}}))\n"
         f"{ind}    _b = _r['blocks'].setdefault(_k, {{}}).setdefault(f, [ti.copy(), np.zeros((len(ti), len(ti)))])\n"
         f"{ind}    _r.setdefault('acc', {{}})[(_k, f)] = acc[_k]\n"
         f"{ind}    _b[1] += np.stack([tr_.corr_rows(np.repeat(chr_[_k][_i:_i + 1], len(ti), 0), resid(Yk, Xb[_i])) for _i in range(len(ti))]) / 4\n")
src = src.replace(anchor.group(0), anchor.group(0) + block)
ns = dict(__name__='__main__', __file__=str(Path('scripts/hb_analyze.py').resolve()), _R3G={}, _R3_KEYS=KEYS)
sys.argv = ['hb_analyze.py', '--out', a.hb_out]; Path(a.hb_out).mkdir(parents=True, exist_ok=True)
exec(compile(src, 'scripts/hb_analyze.py (revision-3 instrumented)', 'exec'), ns)
print('hb_analyze done', round(time.time() - t0), 's', flush=True)

G3, fold, ok, nm, mixtures = ns['_R3G'], np.asarray(ns['fold']), np.asarray(ns['ok']), ns['nm'], ns['mixtures']
chans = sorted({c for m in mixtures for c in m['channels']}); C = np.zeros((nm, len(chans)))
for i, m in enumerate(mixtures):
    for c in m['channels']: C[i, chans.index(c)] = 1.0


def chan_values(V):
    fin = np.isfinite(V); s = np.where(fin, V, 0.0) @ C; n = fin.astype(float) @ C
    with np.errstate(invalid='ignore', divide='ignore'): return np.where(n > 0, s / n, np.nan)


def wp(v):
    v = v[np.isfinite(v)]; return float(stats.wilcoxon(v).pvalue) if len(v) and np.any(v != 0) else 1.0


hb_new = json.load(open(Path(a.hb_out) / 'results.json')); hb_old = json.load(open('results/hemibrain/analysis/results.json'))
key_of = lambda r: f"{r['source']}__{r['target']}"
res = dict(plan='docs/analysis_plan_revision3.md', engine='C (hemibrain study code path)', code='scripts/hb_analyze.py executed with one inserted recording block',
           n_permutations=a.nperm, seed=SEED, seed_disjoint=SEED_DJ, n_stimuli_analysed=int(ok.sum()), n_channels=len(chans), directions=[], validity={})
diag_dev = 0.0; repro = []
def c1_median(run):                   # study's C1 channel median from a recorded run's diagonal
    v = np.full(nm, np.nan)
    for f, (ti, M) in run['blocks']['W_diff'].items(): v[ti] = np.diag(M)
    v[~run['ok']] = np.nan; cv = chan_values(v); cv = cv[np.isfinite(cv)]
    return float(np.median(cv)) if len(cv) else np.nan


for d, i in PRIMARY.items():
    old = next(r for r in hb_old['primary'] if key_of(r) == d); runs = list(G3.get(d, {}).values())
    # hb_analyze runs a direction more than once (primary and other sections); use the run with the primary unit count whose
    # recorded diagonal gives the study's committed C1 channel median
    nan_rows = 0
    for r in runs:                  # a stimulus whose change score the study leaves undefined (NaN acc) is undefined here too: its row is masked
        for (k, f), acc_ in r['acc'].items():
            M = r['blocks'][k][f][1]; bad = ~np.isfinite(acc_); M[bad, :] = np.nan; nan_rows += int(bad.sum())
            # residual near zero: whether den > 0 in corr_rows can round differently in the study's row-wise call and in the
            # recorded call; there the study's own value is put on the diagonal (counted)
            fill = np.isfinite(acc_) & ~np.isfinite(np.diag(M)); M[np.flatnonzero(fill), np.flatnonzero(fill)] = acc_[fill]
            r.setdefault('n_diag_filled', 0); r['n_diag_filled'] += int(fill.sum())
    for r in runs:                  # diagonal against the study's own accumulated change score, per stimulus
        dv =[np.nanmax(np.abs(np.diag(r['blocks'][k][f][1]) - r['acc'][(k, f)])) if np.isfinite(r['acc'][(k, f)]).any() else 0.0 for (k, f) in r['acc']]
        nan_mismatch = sum(int((np.isfinite(np.diag(r['blocks'][k][f][1])) != np.isfinite(r['acc'][(k, f)])).sum()) for (k, f) in r['acc'])
        print(d, 'run', r['nU'], 'max |diag - acc|', max(dv), 'NaN pattern mismatches', nan_mismatch, flush=True)
    pick = [r for r in runs if r['nU'] == old['n_units'] and abs(c1_median(r) - old['tests']['C1: W_diff change score']['channel_level']['median']) < 1e-4]
    if not pick: res['directions'].append(dict(direction=d, error='no recorded run reproduces the committed C1 median', n_runs=len(runs),
                                               runs=[dict(n_units=r['nU'], c1=round(c1_median(r), 4)) for r in runs])); repro.append(False); continue
    run = pick[0]; ok = run['ok']; blocks = {k: run['blocks'].get(k) for k in KEYS}
    an =[np.flatnonzero(ok & (fold == f)) for f in sorted(set(fold[ok].tolist()))]
    rng = np.random.default_rng([SEED, i]); Q = np.tile(np.arange(nm), (a.nperm, 1))
    for p in range(a.nperm):
        for idx in an:
            if len(idx): Q[p, idx] = idx[rng.permutation(len(idx))]
    rng2 = np.random.default_rng([SEED_DJ, i]); QD = np.tile(np.arange(nm), (a.nperm, 1)); cand = {}
    for idx in an:
        for s in idx: cand[s] = np.array([j for j in idx if not (C[s] @ C[j] > 0)], int)
    for p in range(a.nperm):
        for idx in an:
            for s in idx: QD[p, s] = cand[s][rng2.integers(len(cand[s]))] if len(cand[s]) else -1

    def score(k, q):                  # scores of k's predicted change for every analysed stimulus against targets q (nm,) -> (nm,)
        out = np.full(nm, np.nan); bl = blocks[k]
        if bl is None: return None
        for f, (ti, M) in bl.items():
            pos = {s: n for n, s in enumerate(ti)}
            for n, s in enumerate(ti):
                out[s] = M[n, pos[q[s]]] if q[s] in pos else np.nan
        return out
    ident = np.arange(nm); prim = next(r for r in hb_new['primary'] if key_of(r) == d); old = next(r for r in hb_old['primary'] if key_of(r) == d)
    row = dict(direction=d, direction_index=i, n_units=prim['n_units'], n_units_committed=old['n_units'], rows_masked_as_in_study=nan_rows, diagonal_from_study=run.get('n_diag_filled', 0), comparisons={}, reproduction={})
    for name, (ka, kb) in COMP.items():
        if kb is not None and blocks[kb] is None: continue
        D = lambda q: score(ka, q) - (0 if kb is None else score(kb, q))
        real = D(ident); real[~ok] = np.nan
        cv = chan_values(real); cv = cv[np.isfinite(cv)]; m = float(np.median(cv)); pw = wp(cv)
        ref_new, ref_old = prim['tests'][name]['channel_level']['median'], old['tests'][name]['channel_level']['median']
        row['reproduction'][name] = dict(here=round(m, 4), study_rerun=ref_new, committed=ref_old, holds=bool(abs(m - ref_old) < 1e-4 and abs(ref_new - ref_old) < 1e-4))
        repro.append(row['reproduction'][name]['holds'])
        nul = np.array([np.nanmedian(chan_values(np.where(ok, D(Q[p]), np.nan))) for p in range(a.nperm)])
        p99 = float(np.percentile(nul, 99)); pp = float((1 + np.sum(nul >= m)) / (1 + a.nperm))
        dj = None
        if (QD[:, ok] >= 0).all():
            njd = np.array([np.nanmedian(chan_values(np.where(ok, D(QD[p]), np.nan))) for p in range(a.nperm)])
            dj = dict(null_median=round(float(np.median(njd)), 4), null_p95=round(float(np.percentile(njd, 95)), 4), null_p99=round(float(np.percentile(njd, 99)), 4),
                      permutation_p=float((1 + np.sum(njd >= m)) / (1 + a.nperm)), holds=bool(m > 0 and pw < 0.01 and m > np.percentile(njd, 99)))
        row['comparisons'][name] = dict(real_median=round(m, 4), n_channels=len(cv), wilcoxon_p=pw, null_median=round(float(np.median(nul)), 4),
                                        null_p95=round(float(np.percentile(nul, 95)), 4), null_p99=round(p99, 4), permutation_p=pp,
                                        null_subtracted=round(m - float(np.median(nul)), 4), holds_channel_level=bool(m > 0 and pw < 0.01),
                                        holds_null_rule=bool(m > 0 and pw < 0.01 and m > p99), disjoint=dj)
    res['directions'].append(row); print(d, {k: (v['real_median'], v['null_p99'], v['holds_null_rule']) for k, v in row['comparisons'].items()}, row['reproduction'], flush=True)
res['validity'] = dict(reproduction_ok=bool(repro and all(repro)), n_reproduced=int(sum(repro)), n_compared=len(repro))
res['wall_s'] = round(time.time() - t0, 1)
Path(a.out).write_text(json.dumps(res, indent=1), encoding='utf-8', newline='\n'); print('wrote', a.out, res['validity'])
