"""Correction ladder between mirror twins on mixture stimuli, exactly as frozen in docs/analysis_plan.md.
-> results/mixtures/ladder_results.json"""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy import stats
from flyalign import Connectome
from flyalign.annotations import Annotations

ap = argparse.ArgumentParser()
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--annot', default='/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv')
ap.add_argument('--res', default='results/mixtures')
a = ap.parse_args()
res = Path(a.res)
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
ML = sp.load_npz(res / 'counts_left.npz').tocsr().astype(float); MR = sp.load_npz(res / 'counts_right.npz').tocsr().astype(float)
metaL = json.load(open(res / 'meta_left.json')); metaR = json.load(open(res / 'meta_right.json'))
sec, ntr = metaL['seconds'], metaL['trials']
assert [i['mixture'] for i in metaL['instances']] == [m['id'] for m in mixtures for _ in range(ntr)] == [i['mixture'] for i in metaR['instances']]

con = Connectome.from_shiu_files(f'{a.data}/Completeness_783.csv', f'{a.data}/Connectivity_783.parquet')
ann = Annotations.load(a.annot, con); t = ann.table
side = ann.side(); codes, names = ann.type_codes(); T = len(names)
readout = (t['super_class'] != 'sensory').values & (codes >= 0) & (side >= 0)
idx = np.flatnonzero(readout)
Pm = sp.csr_matrix((np.ones(len(idx)), (idx, codes[idx] * 2 + side[idx])), shape=(con.n, 2 * T))
npg = np.maximum(np.asarray(Pm.sum(0)).ravel(), 1)
def frames(M, left):
    G = np.asarray((M @ Pm).todense()) / npg / sec
    GL, GR = G[:, 0::2], G[:, 1::2]
    F = np.concatenate([GL, GR], 1) if left else np.concatenate([GR, GL], 1)      # [stimulated side | other side]
    return F.reshape(nm, ntr, 2 * T)
FA_all, FB_all = frames(ML, True), frames(MR, False)

ignL = np.array([metaL['instances'][k * ntr]['ignited_at_step'] is not None for k in range(nm)])
ignR = np.array([metaR['instances'][k * ntr]['ignited_at_step'] is not None for k in range(nm)])
sets = np.array([m['set'] for m in mixtures]); ok = ~(ignL | ignR)
ignition = {s: dict(n=int((sets == s).sum()), ignited_left=int((ignL & (sets == s)).sum()), ignited_right=int((ignR & (sets == s)).sum()),
                    ignited_both=int((ignL & ignR & (sets == s)).sum()), analysed=int((ok & (sets == s)).sum())) for s in ('train', 'testA', 'testB')}

def corr_rows(P, Y):
    """Pearson correlation of each row of P with the matching row of Y."""
    Pc = P - P.mean(1, keepdims=True); Yc = Y - Y.mean(1, keepdims=True)
    den = np.sqrt((Pc ** 2).sum(1) * (Yc ** 2).sum(1))
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(den > 0, (Pc * Yc).sum(1) / den, np.nan)

def primary(P, Ytr):                       # P (n, U), Ytr (n, trials, U)
    return np.nanmean(np.stack([corr_rows(P, Ytr[:, k]) for k in range(Ytr.shape[1])]), 0)

LAMS = [1e-2, 1e-1, 1, 1e1, 1e2, 1e3, 1e4]; RANKS = [1, 2, 5, 10, 20, 50]

class Fit:
    """All rungs, fitted on (X, Y) with given hyper-parameters."""
    def __init__(self, X, Y, lam_gain, lam_ridge, rank, lam_plain):
        self.X = X; s = (X ** 2).mean() * X.shape[0]            # scale for regularisers
        self.a = float((X * Y).sum() / max((X * X).sum(), 1e-30))
        sxx = (X * X).sum(0); sxy = (X * Y).sum(0); lg = lam_gain * s / X.shape[1]
        self.g = np.where(sxx > 0, (sxy + lg) / (sxx + lg), 1.0)
        K = X @ X.T; n = len(X)
        self.alpha = np.linalg.solve(K + lam_ridge * s / n * np.eye(n), Y - X)          # residual, anchored at identity
        Fh = K @ self.alpha
        _, _, Vt = np.linalg.svd(Fh, full_matrices=False); self.V = Vt[:rank].T
        self.alpha_plain = np.linalg.solve(K + lam_plain * s / n * np.eye(n), Y)
    def predict(self, x):
        k = x @ self.X.T; r = k @ self.alpha
        return dict(r0_anatomical=x, r1_global_gain=self.a * x, r2_gain_per_unit=self.g * x, r3_ridge_identity=x + r,
                    r4_reduced_rank=x + (r @ self.V) @ self.V.T, plain_ridge=k @ self.alpha_plain)

def choose(X, Y, Ytr, seed=0):
    """5-fold CV over training mixtures; each hyper-parameter is chosen for its own rung by the primary metric."""
    n = len(X); folds = np.random.default_rng(seed).permutation(n) % 5
    score = dict(gain={l: [] for l in LAMS}, ridge={l: [] for l in LAMS}, plain={l: [] for l in LAMS}, rr={(l, r): [] for l in LAMS for r in RANKS})
    for f in range(5):
        tr, te = folds != f, folds == f
        for l in LAMS:
            fit = Fit(X[tr], Y[tr], l, l, max(RANKS), l); pr = fit.predict(X[te])
            score['gain'][l].append(primary(pr['r2_gain_per_unit'], Ytr[te])); score['ridge'][l].append(primary(pr['r3_ridge_identity'], Ytr[te]))
            score['plain'][l].append(primary(pr['plain_ridge'], Ytr[te]))
            r_full = (X[te] @ X[tr].T) @ fit.alpha
            for r in RANKS:
                V = fit.V[:, :r]; score['rr'][(l, r)].append(primary(X[te] + (r_full @ V) @ V.T, Ytr[te]))
    best = {k: max(v, key=lambda h: np.nanmedian(np.concatenate(v[h]))) for k, v in score.items()}
    return dict(lam_gain=best['gain'], lam_ridge=best['ridge'], lam_plain=best['plain'], lam_rr=best['rr'][0], rank=best['rr'][1])

def boot_ci(v, seed=0, n=2000):
    v = v[np.isfinite(v)]; rng = np.random.default_rng(seed)
    b = np.median(v[rng.integers(0, len(v), (n, len(v)))], 1)
    return [round(float(np.quantile(b, .025)), 4), round(float(np.quantile(b, .975)), 4)]

def run(FA, FB, label):
    """Predict twin B from twin A.  FA, FB: (mixtures, trials, units_all)."""
    FAo, FBo, so = FA[ok], FB[ok], sets[ok]
    U = ((FAo > 0).any((0, 1))) | ((FBo > 0).any((0, 1)))
    X = FAo[:, :, U].mean(1); Ytr = FBo[:, :, U]; Y = Ytr.mean(1)
    tr = so == 'train'
    hp = choose(X[tr], Y[tr], Ytr[tr])
    fit = Fit(X[tr], Y[tr], hp['lam_gain'], hp['lam_ridge'], hp['rank'], hp['lam_plain'])
    fit_rr = Fit(X[tr], Y[tr], hp['lam_gain'], hp['lam_rr'], hp['rank'], hp['lam_plain'])
    perm = np.random.default_rng(1).permutation(tr.sum())
    hps = choose(X[tr], Y[tr][perm], Ytr[tr][perm])
    fs = Fit(X[tr], Y[tr][perm], hps['lam_gain'], hps['lam_ridge'], hps['rank'], hps['lam_plain']); fs_rr = Fit(X[tr], Y[tr][perm], hps['lam_gain'], hps['lam_rr'], hps['rank'], hps['lam_plain'])
    out = dict(label=label, n_units=int(U.sum()), n_units_active_in_training=int(((X[tr] > 0).any(0) | (Y[tr] > 0).any(0)).sum()), hyper=hp, hyper_shuffled=hps, sets={})
    uperm = np.random.default_rng(2).permutation(U.sum())
    for s in ('testA', 'testB', 'train'):
        te = so == s; xs, ys, yt = X[te], Y[te], Ytr[te]
        ceil = corr_rows(yt[:, 0], yt[:, 1])
        preds = fit.predict(xs); preds['r4_reduced_rank'] = fit_rr.predict(xs)['r4_reduced_rank']
        sh = fs.predict(xs); sh['r4_reduced_rank'] = fs_rr.predict(xs)['r4_reduced_rank']
        with np.errstate(invalid='ignore', divide='ignore'):
            a_or = np.where((xs * xs).sum(1) > 0, (xs * ys).sum(1) / (xs * xs).sum(1), 1.0)
        preds['oracle_gain_per_stimulus'] = a_or[:, None] * xs
        base = primary(preds['r0_anatomical'], yt); sst = ((ys - ys.mean(0)) ** 2).sum()
        rows = {}
        def entry(P, compare=True):
            c = primary(P, yt); good = np.isfinite(c) & np.isfinite(ceil) & (ceil > 0)
            e = dict(n=int(good.sum()), median=round(float(np.median(c[good])), 4), ci95=boot_ci(c[good]),
                     median_fraction_of_ceiling=round(float(np.median(c[good] / ceil[good])), 4),
                     r2_pooled=round(float(1 - ((P - ys) ** 2).sum() / sst), 4),
                     median_log1p=round(float(np.nanmedian(primary(np.log1p(np.maximum(P, 0)), np.log1p(yt)))), 4))
            if compare:
                d = (c - base)[good & np.isfinite(base)]
                e['wilcoxon_p_vs_r0'] = round(float(stats.wilcoxon(d).pvalue), 6) if np.any(d != 0) else 1.0
                e['n_better_than_r0'] = int((d > 1e-12).sum()); e['n_worse_than_r0'] = int((d < -1e-12).sum())
            return e
        for k, P in preds.items(): rows[k] = entry(P, compare=k != 'r0_anatomical')
        for k in ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'r4_reduced_rank'): rows['shuffled_pairing_' + k] = entry(sh[k])
        ysh = yt[:, :, uperm]; c = np.nanmean(np.stack([corr_rows(xs, ysh[:, k]) for k in range(ntr)]), 0)
        rows['shuffled_cell_type_matching_r0'] = dict(median=round(float(np.nanmedian(c)), 4))
        good = np.isfinite(ceil) & (ceil > 0)
        out['sets'][s] = dict(n_mixtures=int(te.sum()), noise_ceiling=dict(median=round(float(np.median(ceil[good])), 4), ci95=boot_ci(ceil[good]), n=int(good.sum())), rungs=rows)
    return out

result = dict(plan='docs/analysis_plan.md', seconds=sec, trials=ntr, ignition=ignition,
              A_to_B=run(FA_all, FB_all, 'left stimulation -> right stimulation'),
              B_to_A=run(FB_all, FA_all, 'right stimulation -> left stimulation'))
json.dump(result, open(res / 'ladder_results.json', 'w'), indent=1)
print(json.dumps(ignition))
for d in ('A_to_B', 'B_to_A'):
    r = result[d]; print('\n##', r['label'], '| units', r['n_units'], '| hyper', r['hyper'])
    for s in ('testA', 'testB'):
        S = r['sets'][s]; print(f"  {s}: n={S['n_mixtures']} ceiling {S['noise_ceiling']['median']}")
        for k, e in S['rungs'].items():
            print(f"    {k:42s} med {e['median']:.3f}" + (f" ci {e['ci95']} frac {e['median_fraction_of_ceiling']:.3f} R2 {e['r2_pooled']:.3f} log {e['median_log1p']:.3f}" if 'ci95' in e else '')
                  + (f" p {e['wilcoxon_p_vs_r0']:.4g} +{e['n_better_than_r0']}/-{e['n_worse_than_r0']}" if 'wilcoxon_p_vs_r0' in e else ''))
