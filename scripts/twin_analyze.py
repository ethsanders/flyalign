"""Mirror-twin experiment, analysis part.  -> results/twins/twin_results.json

Responses are expressed in a stimulus-centred frame: for every cell type, the mean rate of its
neurons on the stimulated side ('ipsi') and on the other side ('contra').  In that frame a perfectly
mirror-symmetric brain gives the same vector for a left stimulus and for its right counterpart.
Sensory neurons are excluded from the readout.
"""
import argparse, json, itertools
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign import Connectome
from flyalign.annotations import Annotations

ap = argparse.ArgumentParser()
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--annot', default='/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv')
ap.add_argument('--res', default='results/twins')
a = ap.parse_args()
res = Path(a.res)
M = sp.load_npz(res / 'twin_counts.npz').tocsr().astype(float)
meta = json.load(open(res / 'twin_meta.json')); inst = meta['instances']; sec = meta['seconds']; ntr = meta['trials']
K = len(meta['stimuli'])
con = Connectome.from_shiu_files(f'{a.data}/Completeness_783.csv', f'{a.data}/Connectivity_783.parquet')
ann = Annotations.load(a.annot, con); t = ann.table
side = ann.side(); codes, names = ann.type_codes(); T = len(names)
readout = (t['super_class'] != 'sensory').values & (codes >= 0) & (side >= 0)
idx = np.flatnonzero(readout)
Pm = sp.csr_matrix((np.ones(len(idx)), (idx, codes[idx] * 2 + side[idx])), shape=(con.n, 2 * T))
npg = np.asarray(Pm.sum(0)).ravel()
G = np.asarray((M @ Pm).todense()) / np.maximum(npg, 1) / sec          # (instances, 2T) mean rate per neuron, Hz
GL, GR = G[:, 0::2], G[:, 1::2]
sideL = np.array([i['side'] == 'left' for i in inst])
F = np.where(sideL[:, None], np.concatenate([GL, GR], 1), np.concatenate([GR, GL], 1))   # [ipsi | contra]
stim = np.array([i['stim'] for i in inst]); trial = np.array([i['trial'] for i in inst])
rows = lambda k, left: np.flatnonzero((stim == k) & (sideL == left))

def corr(x, y):
    x = x - x.mean(); y = y - y.mean(); d = np.sqrt((x @ x) * (y @ y))
    return float(x @ y / d) if d > 0 else float('nan')

# neuron-level frame on unique mirror pairs
uL, uR, _ = ann.unique_pairs(); keepu = readout[uL] & readout[uR]; uL, uR = uL[keepu], uR[keepu]
Mu_L = np.asarray(M[:, uL].todense()) / sec; Mu_R = np.asarray(M[:, uR].todense()) / sec
FU = np.where(sideL[:, None], np.concatenate([Mu_L, Mu_R], 1), np.concatenate([Mu_R, Mu_L], 1))

ign = sorted({i['stim'] for i in inst if i.get('ignited_at_step')})
valid = [k for k in range(K) if k not in ign]
rng = np.random.default_rng(0)
per = []
for k in valid:
    rl, rr = rows(k, True), rows(k, False)
    out = dict(name=meta['stimuli'][k]['name'], cell_class=meta['stimuli'][k]['cell_class'],
               n_left=meta['stimuli'][k]['n_left'], n_right=meta['stimuli'][k]['n_right'])
    for lab, X in (('type', F), ('neuron', FU)):
        act = (X[np.concatenate([rl, rr])] > 0).any(0)
        if act.sum() < 3:
            out.update({f'{lab}_n_active': int(act.sum())}); continue
        within = [corr(X[i, act], X[j, act]) for r_ in (rl, rr) for i, j in itertools.combinations(r_, 2)]
        across = [corr(X[i, act], X[j, act]) for i in rl for j in rr]
        perm = rng.permutation(act.sum())
        shuf = [corr(X[i, act], X[j, act][perm]) for i in rl for j in rr]
        out.update({f'{lab}_n_active': int(act.sum()), f'{lab}_within': round(float(np.nanmean(within)), 4),
                    f'{lab}_across': round(float(np.nanmean(across)), 4), f'{lab}_shuffled': round(float(np.nanmean(shuf)), 4)})
        if lab == 'type':
            aL = (X[rl] > 0).any(0); aR = (X[rr] > 0).any(0)
            out['type_active_jaccard'] = round(float((aL & aR).sum() / max((aL | aR).sum(), 1)), 4)
    nonsens = np.flatnonzero((t['super_class'] != 'sensory').values)
    sl = M[rl][:, nonsens].sum() / len(rl) / sec; sr = M[rr][:, nonsens].sum() / len(rr) / sec
    out.update(downstream_spikes_per_s_left=round(float(sl), 1), downstream_spikes_per_s_right=round(float(sr), 1),
               log2_left_over_right=round(float(np.log2((sl + 1) / (sr + 1))), 3))
    per.append(out)

def summary(key):
    v = np.array([p[key] for p in per if key in p and p[key] == p[key]])
    return dict(n=int(len(v)), median=round(float(np.median(v)), 4), q25=round(float(np.quantile(v, .25)), 4), q75=round(float(np.quantile(v, .75)), 4), mean=round(float(v.mean()), 4))

# identification across twins: which right stimulus does each left stimulus resemble most?
K_all = K; K = len(valid)
FLm = np.stack([F[rows(k, True)].mean(0) for k in valid]); FRm = np.stack([F[rows(k, False)].mean(0) for k in valid])
act = ((FLm > 0) | (FRm > 0)).any(0)
Z = lambda X: (X[:, act] - X[:, act].mean(1, keepdims=True)) / np.maximum(X[:, act].std(1, keepdims=True), 1e-12)
S = Z(FLm) @ Z(FRm).T / act.sum()
half = lambda left, lo: np.stack([F[rows(k, left)[lo:lo + ntr // 2]].mean(0) for k in valid])
Sw = Z(half(True, 0)) @ Z(half(True, ntr // 2)).T / act.sum()
ident = dict(n_stimuli=K, chance=round(1 / K, 4),
             across_left_to_right=round(float((S.argmax(1) == np.arange(K)).mean()), 4), across_right_to_left=round(float((S.argmax(0) == np.arange(K)).mean()), 4),
             within_left_split_half=round(float((Sw.argmax(1) == np.arange(K)).mean()), 4),
             mean_diagonal=round(float(np.diag(S).mean()), 4), mean_off_diagonal=round(float((S.sum() - np.trace(S)) / (K * K - K)), 4))
l2 = np.array([p['log2_left_over_right'] for p in per])
resu = dict(n_stimuli_run=K_all, ignited_during_run=[dict(name=meta['stimuli'][k]['name'], sides=sorted({i['side'] for i in inst if i['stim'] == k and i.get('ignited_at_step')})) for k in ign], n_stimuli=K, trials_per_side=ntr, seconds=sec, rate_hz=meta['rate_hz'], n_unique_pairs_readout=int(len(uL)),
            skipped_ignition=meta.get('skipped_ignition', []),
            type_within=summary('type_within'), type_across=summary('type_across'), type_shuffled=summary('type_shuffled'),
            neuron_within=summary('neuron_within'), neuron_across=summary('neuron_across'), neuron_shuffled=summary('neuron_shuffled'),
            type_active_jaccard=summary('type_active_jaccard'),
            magnitude=dict(mean_log2_left_over_right=round(float(l2.mean()), 3), sd=round(float(l2.std(ddof=1)), 3),
                           n_more_than_2x=int((np.abs(l2) > 1).sum()), n_left_larger=int((l2 > 0).sum())),
            identification=ident, per_stimulus=per)
json.dump(resu, open(res / 'twin_results.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in resu.items() if k != 'per_stimulus'}, indent=1))
worst = sorted([p for p in per if 'type_across' in p], key=lambda p: p['type_across'])[:8]
print('lowest across-twin similarity:', [(p['name'], p['type_across'], p['type_within'], p['log2_left_over_right']) for p in worst])
