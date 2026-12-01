"""Open-loop stimulation rung, analysis (docs/analysis_plan_stim.md).  -> results/stim/stim_results.json"""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy import stats
from flyalign import Connectome
from flyalign.annotations import Annotations
D = '/home/claude/ref/Drosophila_brain_model'
con = Connectome.from_shiu_files(f'{D}/Completeness_783.csv', f'{D}/Connectivity_783.parquet')
ann = Annotations.load('/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv', con); t = ann.table
side = ann.side(); codes, names = ann.type_codes(); T = len(names)
readout = (t['super_class'] != 'sensory').values & (codes >= 0) & (side >= 0); idx = np.flatnonzero(readout)
Pm = sp.csr_matrix((np.ones(len(idx)), (idx, codes[idx] * 2 + side[idx])), shape=(con.n, 2 * T)); npg = np.maximum(np.asarray(Pm.sum(0)).ravel(), 1)
mx = Path('results/mixtures'); st = Path('results/stim'); pr = np.load(mx / 'wiring_predictions_L_to_R.npz'); U = pr['units']; ids = [str(i) for i in pr['mixture_ids']]
lib = json.load(open(mx / 'library.json'))['mixtures']; pos = {m['id']: k for k, m in enumerate(lib)}; sec, ntr = 0.5, 2
def frameB(M):                                  # right stimulation: [right | left]
    G = np.asarray((M.astype(float) @ Pm).todense()) / npg / sec; return np.concatenate([G[:, 1::2], G[:, 0::2]], 1)[:, U]
def frameA(M):
    G = np.asarray((M.astype(float) @ Pm).todense()) / npg / sec; return np.concatenate([G[:, 0::2], G[:, 1::2]], 1)[:, U]
def corr(x, y):
    x = x - x.mean(); y = y - y.mean(); d = np.sqrt((x @ x) * (y @ y)); return float(x @ y / d) if d > 0 else float('nan')
ML = sp.load_npz(mx / 'counts_left.npz').tocsr(); MR = sp.load_npz(mx / 'counts_right.npz').tocsr()
rowsof = lambda mid: [pos[mid] * ntr + k for k in range(ntr)]
FA = np.stack([frameA(ML[rowsof(m)]) for m in ids]); x = FA.mean(1)             # (n, trials, U) -> target
assert np.allclose(x, pr['x'])
ceil = np.array([corr(FA[i, 0], FA[i, 1]) for i in range(len(ids))])
sim_to_target = lambda F: np.array([np.nanmean([corr(F[i, k], x[i]) for k in range(ntr)]) for i in range(len(ids))])
base = sim_to_target(np.stack([frameB(MR[rowsof(m)]) for m in ids]))
out = dict(plan='docs/analysis_plan_stim.md', n_mixtures=len(ids), ceiling_median=round(float(np.nanmedian(ceil)), 4), conditions={}, exploratory_doses={})
vals = {'none': base}
import sys
extra = sorted(p.stem[len('meta_'):] for p in st.glob('meta_*dose*.json'))
for cond in ['wiring', 'shuffled', 'oracle'] + extra:
    meta = json.load(open(st / f'meta_{cond}.json')); M = sp.load_npz(st / f'counts_{cond}.npz').tocsr()
    F = np.stack([frameB(M[[i * ntr + k for k in range(ntr)]]) for i in range(len(ids))]); v = sim_to_target(F)
    ign = np.array([i['ignited_at_step'] is not None for i in meta['instances']]); v[ign] = np.nan; vals[cond] = v
    good = np.isfinite(v) & np.isfinite(base); d = (v - base)[good]
    out['conditions' if 'dose' not in cond else 'exploratory_doses'][cond] = dict(n=int(good.sum()), ignited=int(ign.sum()), median=round(float(np.median(v[good])), 4), median_no_stim_same_mixtures=round(float(np.median(base[good])), 4),
                                   median_change=round(float(np.median(d)), 4), n_improved=int((d > 1e-12).sum()), n_worsened=int((d < -1e-12).sum()),
                                   wilcoxon_p_vs_none=float(stats.wilcoxon(d).pvalue) if np.any(d != 0) else 1.0,
                                   median_neurons_stimulated=float(np.median([i['n_neurons'] for i in meta['instances']])),
                                   median_abs_drive_mV_per_s=float(np.median([i['abs_drive_mV_per_s'] for i in meta['instances']])))
g = np.isfinite(vals['wiring']) & np.isfinite(vals['shuffled']); d = (vals['wiring'] - vals['shuffled'])[g]
out['wiring_vs_shuffled'] = dict(n=int(g.sum()), n_better=int((d > 1e-12).sum()), n_worse=int((d < -1e-12).sum()), wilcoxon_p=float(stats.wilcoxon(d).pvalue))
# EXPLORATORY (added after seeing the result): does the improvement reach units that were NOT stimulated?
want = pr['x'] - pr['y_hat']; rest = {}
Fb = np.stack([frameB(MR[rowsof(m)]) for m in ids]); Mw = sp.load_npz(st / 'counts_wiring.npz').tocsr()
Fw = np.stack([frameB(Mw[[i * ntr + k for k in range(ntr)]]) for i in range(len(ids))])
b_rest, w_rest, b_stim, w_stim = [], [], [], []
for i in range(len(ids)):
    top = np.argsort(-np.abs(want[i]))[:20]; top = top[np.abs(want[i][top]) > 0]; keep = np.ones(len(U), bool); keep[top] = False
    b_rest.append(np.nanmean([corr(Fb[i, k][keep], x[i][keep]) for k in range(ntr)])); w_rest.append(np.nanmean([corr(Fw[i, k][keep], x[i][keep]) for k in range(ntr)]))
    b_stim.append(np.abs(Fb[i].mean(0)[top] - x[i][top]).mean() if len(top) else np.nan); w_stim.append(np.abs(Fw[i].mean(0)[top] - x[i][top]).mean() if len(top) else np.nan)
b_rest, w_rest = np.array(b_rest), np.array(w_rest); g2 = np.isfinite(b_rest) & np.isfinite(w_rest); d2 = (w_rest - b_rest)[g2]
out['exploratory_unstimulated_units_only'] = dict(n=int(g2.sum()), median_no_stim=round(float(np.median(b_rest[g2])), 4), median_wiring_stim=round(float(np.median(w_rest[g2])), 4),
    n_improved=int((d2 > 1e-12).sum()), n_worsened=int((d2 < -1e-12).sum()), wilcoxon_p=float(stats.wilcoxon(d2).pvalue) if np.any(d2 != 0) else 1.0,
    stimulated_units_mean_abs_error_hz=dict(no_stim=round(float(np.nanmedian(b_stim)), 3), wiring_stim=round(float(np.nanmedian(w_stim)), 3)))
out['no_stimulation'] = dict(median=round(float(np.nanmedian(base)), 4), n=int(np.isfinite(base).sum()))
json.dump(out, open(st / 'stim_results.json', 'w'), indent=1); print(json.dumps(out, indent=1))
