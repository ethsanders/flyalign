"""Wiring-informed translation between mirror twins, as frozen in docs/analysis_plan_wiring.md (part 1).
Uses the existing mixture simulations.  -> results/mixtures/wiring_results.json"""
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
ap.add_argument('--signs', default='file', choices=['file', 'literature'], help='signs used for the group wiring matrix (docs/analysis_plan_stress.md, S1)')
ap.add_argument('--variant', default=None, choices=['size_only', 'pattern_only'], help='modified target wiring (docs/analysis_plan_stress.md, S2)')
ap.add_argument('--control', default=None, choices=['same', 'permuted'], help="EXPLORATORY controls (not in the plan): 'same' = target wiring replaced by source wiring; 'permuted' = target wiring with cell-type labels shuffled")
a = ap.parse_args()
res = Path(a.res)
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
ML = sp.load_npz(res / 'counts_left.npz').tocsr().astype(float); MR = sp.load_npz(res / 'counts_right.npz').tocsr().astype(float)
metaL = json.load(open(res / 'meta_left.json')); metaR = json.load(open(res / 'meta_right.json')); sec, ntr = metaL['seconds'], metaL['trials']
ladder = json.load(open(res / 'ladder_results.json'))
con = Connectome.from_shiu_files(f'{a.data}/Completeness_783.csv', f'{a.data}/Connectivity_783.parquet')
ann = Annotations.load(a.annot, con); t = ann.table
if a.signs == 'literature':
    con = con.with_signs(ann.literature_sign(), 'known_nt, Shiu rule')
side = ann.side(); codes, names = ann.type_codes(); T = len(names)
typed = (codes >= 0) & (side >= 0); ia = np.flatnonzero(typed)
P_all = sp.csr_matrix((np.ones(len(ia)), (ia, codes[ia] * 2 + side[ia])), shape=(con.n, 2 * T))
n_all = np.asarray(P_all.sum(0)).ravel()
is_readout_neuron = typed & (t['super_class'] != 'sensory').values
n_ro = np.asarray(sp.csr_matrix((np.ones(is_readout_neuron.sum()), (np.flatnonzero(is_readout_neuron), (codes * 2 + side)[is_readout_neuron])), shape=(con.n, 2 * T)).sum(0)).ravel()
S = (P_all.T @ con.counts.astype(float) @ P_all).tocsr()                 # signed synapses between (type, side) groups
ordL = np.concatenate([np.arange(T) * 2, np.arange(T) * 2 + 1]); ordR = np.concatenate([np.arange(T) * 2 + 1, np.arange(T) * 2])
wiring = {'left': (S[ordL][:, ordL].tocsc(), n_all[ordL]), 'right': (S[ordR][:, ordR].tocsc(), n_all[ordR])}
def frames_all(M, order):                                                    # all groups, incl. sensory, mean rate per neuron
    G = np.asarray((M @ P_all).todense()) / np.maximum(n_all, 1) / sec
    return G[:, order].reshape(nm, ntr, 2 * T)
FL, FR = frames_all(ML, ordL), frames_all(MR, ordR)
ro = (n_ro[ordL] > 0) & (n_ro[ordL] == n_all[ordL])                          # purely non-sensory groups, same mask in both frames up to L/R swap
ro &= (n_ro[ordR] > 0) & (n_ro[ordR] == n_all[ordR])
result_ign = None
ign = np.array([metaL['instances'][k * ntr]['ignited_at_step'] is not None or metaR['instances'][k * ntr]['ignited_at_step'] is not None for k in range(nm)])
sets = np.array([m['set'] for m in mixtures]); ok = ~ign

def corr_rows(P, Y):
    Pc = P - P.mean(1, keepdims=True); Yc = Y - Y.mean(1, keepdims=True); den = np.sqrt((Pc ** 2).sum(1) * (Yc ** 2).sum(1))
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(den > 0, (Pc * Yc).sum(1) / den, np.nan)
def primary(P, Ytr): return np.nanmean(np.stack([corr_rows(P, Ytr[:, k]) for k in range(Ytr.shape[1])]), 0)
def boot_ci(v, n=2000):
    v = v[np.isfinite(v)]; b = np.median(v[np.random.default_rng(0).integers(0, len(v), (n, len(v)))], 1)
    return [round(float(np.quantile(b, .025)), 4), round(float(np.quantile(b, .975)), 4)]

def run(Fsrc, Ftgt, src, tgt, hp_ladder, label):
    Ssrc, nsrc = wiring[src]; Stgt, ntgt = wiring[tgt]
    if a.variant:
        sg = ~ro                                                               # groups containing sensory neurons (frame coordinates)
        tot_s = np.asarray(abs(Ssrc).sum(1)).ravel(); tot_t = np.asarray(abs(Stgt).sum(1)).ravel()
        sp_ = np.where(sg & (tot_s > 0) & (tot_t > 0), tot_t / np.maximum(tot_s, 1e-30), 1.0)   # target / source total output of each sensory group
        if a.variant == 'size_only':
            Stgt = (sp.diags(sp_) @ Ssrc).tocsc(); ntgt = nsrc
        else:
            Stgt = (sp.diags(1.0 / sp_) @ Stgt).tocsc()
    if a.control == 'same':
        Stgt, ntgt = Ssrc, nsrc
    elif a.control == 'permuted':
        pt = np.random.default_rng(11).permutation(T); pp = np.concatenate([pt, pt + T])      # same shuffle of types on both sides
        Stgt = Stgt[pp][:, pp].tocsc(); ntgt = ntgt[pp]
    Xf = Fsrc[ok].mean(1); Ytr_f = Ftgt[ok]; so = sets[ok]                    # (n, 2T)
    ks = np.array([len(m['channels']) for m in mixtures])[ok]
    U = ro & ((Fsrc[ok] > 0).any((0, 1)) | (Ftgt[ok] > 0).any((0, 1)))
    X = Xf[:, U]; Ytr = Ytr_f[:, :, U]; Y = Ytr.mean(1)
    drive = lambda R, Sm, n: np.asarray(R @ Sm) / np.maximum(n, 1)           # (n, 2T): input per postsynaptic neuron
    Dsrc = drive(Xf, Ssrc, nsrc)[:, U]
    sens_keep = np.where(ro[None, :], 0.0, Xf)                                # driven / sensory groups at their rates
    def dtgt(yhat=None):
        R = Xf if yhat is None else sens_keep.copy()
        if yhat is not None: R[:, U] = yhat
        return drive(R, Stgt, ntgt)[:, U]
    tr = so == 'train'
    # transfer function fitted on the source twin only
    d, x = Dsrc[tr].ravel(), X[tr].ravel(); pos = d[d > 0]; best = None
    for th in np.concatenate([[0.0], np.quantile(pos, np.linspace(0.05, 0.95, 19))]):
        z = np.maximum(d - th, 0); aa = (x * z).sum() / max((z * z).sum(), 1e-30); sse = ((x - aa * z) ** 2).sum()
        if best is None or sse < best[0]: best = (sse, th, aa)
    _, th, aa = best; f = lambda dd: aa * np.maximum(dd - th, 0)
    def predict(kind, c, k):
        D = dtgt(); yh = None
        for it in range(k + 1):
            if it: D = dtgt(yh)
            if kind == 'ratio':
                with np.errstate(invalid='ignore', divide='ignore'):
                    g = np.where((X > 0) & (Dsrc > 0), np.clip(D / Dsrc, 0, c), 1.0)
                yh = X * g
            elif kind == 'diff': yh = np.maximum(X + f(D) - f(Dsrc), 0)
            else: yh = f(D)
        return yh
    cfgs = [('ratio', c, k) for c in (2, 4, 8) for k in (0, 2)] + [('diff', None, k) for k in (0, 2)] + [('forward', None, k) for k in (0, 2)]
    sel = {}
    for kind in ('ratio', 'diff', 'forward'):
        cand = [cf for cf in cfgs if cf[0] == kind]
        sel[kind] = max(cand, key=lambda cf: np.nanmedian(primary(predict(*cf)[tr], Ytr[tr])))
    preds = {'W_' + kind: predict(*sel[kind]) for kind in sel}
    # comparators, refitted as in mixture_analyze.py
    s = (X[tr] ** 2).mean() * tr.sum()
    lg = hp_ladder['lam_gain'] * s / X.shape[1]; sxx = (X[tr] ** 2).sum(0); sxy = (X[tr] * Y[tr]).sum(0)
    preds['r0_anatomical'] = X; preds['r2_gain_per_unit'] = np.where(sxx > 0, (sxy + lg) / (sxx + lg), 1.0) * X
    K = X[tr] @ X[tr].T; alpha = np.linalg.solve(K + hp_ladder['lam_ridge'] * s / tr.sum() * np.eye(tr.sum()), Y[tr] - X[tr])
    preds['r3_ridge_identity'] = X + (X @ X[tr].T) @ alpha
    if src == 'left' and a.control is None and a.variant is None and a.signs == 'file':
        tb = so == 'testB'                                              # inputs for the stimulation rung (docs/analysis_plan_stim.md)
        np.savez_compressed(res / 'wiring_predictions_L_to_R.npz', units=np.flatnonzero(U), mixture_ids=np.array([m['id'] for m in mixtures])[ok][tb],
                            x=X[tb], y_hat=preds['W_diff'][tb], y=Y[tb], train_active=((X[tr] > 0).any(0) | (Y[tr] > 0).any(0)), slope=aa)
    out = dict(label=label, n_units=int(U.sum()), transfer=dict(theta=round(float(th), 4), slope=round(float(aa), 4)),
               selected={k: dict(clip=v[1], extra_iterations=v[2]) for k, v in sel.items()}, sets={})
    for st in ('testB', 'testA', 'train'):
        te = so == st; yt = Ytr[te]; ceil = corr_rows(yt[:, 0], yt[:, 1]); base = primary(X[te], yt); rows = {}
        for name, P in preds.items():
            c = primary(P[te], yt); good = np.isfinite(c) & np.isfinite(ceil) & (ceil > 0)
            e = dict(n=int(good.sum()), median=round(float(np.median(c[good])), 4), ci95=boot_ci(c[good]), median_fraction_of_ceiling=round(float(np.median(c[good] / ceil[good])), 4))
            if name != 'r0_anatomical':
                dlt = (c - base)[good & np.isfinite(base)]
                e.update(wilcoxon_p_vs_r0=float(stats.wilcoxon(dlt).pvalue) if np.any(dlt != 0) else 1.0, n_better=int((dlt > 1e-12).sum()), n_worse=int((dlt < -1e-12).sum()))
            rows[name] = e
        by_k = {}
        if st == 'testB':
            cw = primary(preds['W_diff'][te], yt); kk = ks[te]
            for lab, mk in (('k1', kk == 1), ('k2plus', kk >= 2)):
                g = mk & np.isfinite(cw) & np.isfinite(base) & np.isfinite(ceil) & (ceil > 0); dl = (cw - base)[g]
                by_k[lab] = dict(n=int(g.sum()), r0_median=round(float(np.median(base[g])), 4), W_diff_median=round(float(np.median(cw[g])), 4),
                                 n_better=int((dl > 1e-12).sum()), n_worse=int((dl < -1e-12).sum()),
                                 wilcoxon_p=float(stats.wilcoxon(dl).pvalue) if np.any(dl != 0) else 1.0)
        Dt = dtgt()[te]; xs, ys, ds = X[te], Y[te], Dsrc[te]
        m = (xs > 0) & (ys > 0) & (ds > 0) & (Dt > 0)
        sp_ = stats.spearmanr(np.log(ys[m] / xs[m]), np.log(Dt[m] / ds[m]))
        m2 = (xs > 0) & (ds > 0) & (Dt > 0)
        out['sets'][st] = dict(by_k=by_k, n_mixtures=int(te.sum()), noise_ceiling=round(float(np.nanmedian(ceil)), 4), predictors=rows,
                               spearman_logratio=dict(rho=round(float(sp_.statistic), 4), n_pairs=int(m.sum()),
                                                      sign_agreement=round(float((np.sign(np.log(ys[m] / xs[m])) == np.sign(np.log(Dt[m] / ds[m]))).mean()), 4),
                                                      frac_units_with_positive_drive=round(float(m2.sum() / max((xs > 0).sum(), 1)), 4)))
    return out

result = dict(plan='docs/analysis_plan_wiring.md', signs=a.signs, variant=a.variant, n_ignited_excluded=int(ign.sum()),
              A_to_B=run(FL, FR, 'left', 'right', ladder['A_to_B']['hyper'], 'left stimulation -> right stimulation'),
              B_to_A=run(FR, FL, 'right', 'left', ladder['B_to_A']['hyper'], 'right stimulation -> left stimulation'))
tag = ''.join(['' if a.signs == 'file' else '_litsigns', '' if a.variant is None else f'_{a.variant}'])
json.dump(result, open(res / (f'wiring_results{tag}.json' if a.control is None else f'wiring_control_{a.control}.json'), 'w'), indent=1)
for dname in ('A_to_B', 'B_to_A'):
    r = result[dname]; print('\n##', r['label'], '| units', r['n_units'], '| transfer', r['transfer'], '| selected', r['selected'])
    for st in ('testB', 'testA'):
        S_ = r['sets'][st]; print(f"  {st}: ceiling {S_['noise_ceiling']} spearman {S_['spearman_logratio']}")
        for k, e in S_['predictors'].items():
            print(f"    {k:20s} med {e['median']:.3f} ci {e['ci95']} frac {e['median_fraction_of_ceiling']:.3f}" + (f" p {e['wilcoxon_p_vs_r0']:.3g} +{e['n_better']}/-{e['n_worse']}" if 'n_better' in e else ''))
