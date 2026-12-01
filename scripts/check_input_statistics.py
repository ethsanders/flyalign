"""Are the Poisson inputs statistically the same in Brian2's PoissonInput and flyalign's Stimulus?
The driven sugar GRNs relay every input event as a spike, so their spike trains are the input raster.
Also counts 'cascade' trials (>= 4 neurons that fire in no other trial of the same data set)."""
import glob, json, sys
import numpy as np, pandas as pd
from flyalign import SpikeRecord
from flyalign.populations import SUGAR_GRN_R
D = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ref/Drosophila_brain_model'
R = 'results/phase0'
ids = pd.read_csv(f'{D}/2023_03_23_completeness_630_final.csv', index_col=0).index.values
id2i = {int(f): k for k, f in enumerate(ids)}; N = len(ids); grn = np.array([id2i[s] for s in SUGAR_GRN_R])

def from_parquet(files, col):
    d = pd.concat([pd.read_parquet(f) for f in files])
    idx = d[col].map(id2i).values if col == 'flywire_id' else d[col].values
    return np.rint(d.t.values / 1e-4).astype(np.int64), pd.factorize(d.trial, sort=True)[0], idx

def from_npz(name):
    s, b, i = SpikeRecord.load(f'{R}/raw/{name}.npz').arrays()
    return s.astype(np.int64), b.astype(np.int64), i.astype(np.int64)

def stats(s, b, i):
    T = b.max() + 1
    C = np.bincount(b * N + i, minlength=T * N).reshape(T, N)
    g = np.isin(i, grn); sg, bg, ig = s[g], b[g], i[g]
    cnt = C[:, grn]                                        # (trials, 21) spikes per GRN per trial
    key = bg * 10_000_000 + sg                             # (trial, step)
    _, per_step = np.unique(key, return_counts=True)
    coinc = (per_step * (per_step - 1) // 2).sum() / T     # same-step GRN pairs per trial
    o = np.lexsort((sg, ig, bg)); d = np.diff(sg[o]); same = (np.diff(ig[o]) == 0) & (np.diff(bg[o]) == 0)
    isi = d[same]
    ntr = (C > 0).sum(0); solo = np.flatnonzero(ntr == 1)
    per_trial = np.bincount(np.argmax(C[:, solo] > 0, axis=0), minlength=T) if len(solo) else np.zeros(T, int)
    return dict(trials=int(T), grn_rate_hz=round(float(cnt.mean()), 2), fano=round(float(cnt.var(ddof=1) / cnt.mean()), 3),
                isi_cv=round(float(isi.std() / isi.mean()), 3), min_isi_steps=int(isi.min()),
                same_step_pairs_per_trial=round(float(coinc), 1), single_trial_neurons=int(len(solo)),
                cascade_trials=int((per_trial >= 4).sum()), largest_cascade=int(per_trial.max()))

sets = {
    'flyalign 100 Hz (30)': from_npz('sugar_100Hz'), 'flyalign 100 Hz replication (60)': from_npz('sugar_100Hz_rep'),
    'Brian2 re-run 100 Hz (30)': from_parquet(sorted(glob.glob(f'{R}/reference/ref_sugar100*.parquet')), 'idx'),
    'Brian2 re-run 100 Hz replication (60)': from_parquet(sorted(glob.glob(f'{R}/reference/rep_sugar100_*.parquet')), 'idx'),
    'authors file 100 Hz (30)': from_parquet([f'{D}/results/example/sugarR_100Hz.parquet'], 'flywire_id'),
    'flyalign 200 Hz (30)': from_npz('sugar_200Hz'),
    'Brian2 re-run 200 Hz (30)': from_parquet(sorted(glob.glob(f'{R}/reference/ref_sugar200_[abcd].parquet')), 'idx'),
    'authors file 200 Hz (30)': from_parquet([f'{D}/results/example/sugarR.parquet'], 'flywire_id'),
}
out = {k: stats(*v) for k, v in sets.items()}
json.dump(out, open(f'{R}/input_statistics.json', 'w'), indent=1)
print(pd.DataFrame(out).T.to_string())
