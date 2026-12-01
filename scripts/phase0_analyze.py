"""Regenerate every Phase 0 table from raw simulation outputs.

Inputs
  <res>/raw/*.npz                 flyalign spike records (scripts/phase0_run.py)
  <res>/reference/*.parquet       our re-runs of the unmodified reference under Brian2 (scripts/ref_run.py)
  <data>/results/example/*.parquet  spike files shipped by Shiu et al. in their repository
Output
  <res>/tables.json , <res>/tables.md
"""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from flyalign import SpikeRecord
from flyalign.populations import MN9_L, SUGAR_GRN_R

ap = argparse.ArgumentParser()
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--res', default='results/phase0')
a = ap.parse_args()
res = Path(a.res)
ids = pd.read_csv(f'{a.data}/2023_03_23_completeness_630_final.csv', index_col=0).index.values
id2i = {int(f): i for i, f in enumerate(ids)}; N = len(ids); mn9 = id2i[MN9_L]; sugar = [id2i[s] for s in SUGAR_GRN_R]


def counts_fast(name):
    return SpikeRecord.load(res / 'raw' / f'{name}.npz').counts().astype(float)          # (trials, N), 1 s trials -> Hz

def counts_df(df, idx_col):
    idx = df[idx_col].map(id2i).values if idx_col == 'flywire_id' else df[idx_col].values
    tr = pd.factorize(df['trial'], sort=True)[0]; T = tr.max() + 1
    return np.bincount(tr * N + idx, minlength=T * N).reshape(T, N).astype(float)

def shipped(name):
    return counts_df(pd.read_parquet(f'{a.data}/results/example/{name}.parquet'), 'flywire_id')

def rerun(name):
    """Concatenate all re-run files <name>.parquet, <name>_b.parquet, ... (trial id = seed, unique across files)."""
    fs = [f for f in sorted((res / 'reference').glob(f'{name}*.parquet')) if f.stem == name or f.stem[len(name):].lstrip('_').isalpha() and len(f.stem) - len(name) == 2]
    return counts_df(pd.concat([pd.read_parquet(f) for f in fs]), 'idx') if fs else None

def summ(c):
    return dict(trials=int(c.shape[0]), mn9_mean=round(float(c[:, mn9].mean()), 2), mn9_sd=round(float(c[:, mn9].std(ddof=1)), 2),
                spikes_per_trial=round(float(c.sum(1).mean()), 1), active_neurons=int((c.sum(0) > 0).sum()),
                input_rate=round(float(c[:, sugar].mean()), 2))

def _frac(x, y, big):
    with np.errstate(invalid='ignore', divide='ignore'):
        pn = stats.ttest_ind(x[:, big], y[:, big], equal_var=False).pvalue        # Welch test per neuron
    pn = pn[np.isfinite(pn)]
    return float((pn < 0.05).mean()), float((pn < 0.01).mean())

def compare(x, y, n_perm=2000, seed=0):
    """Population-level agreement between two sets of trials.

    Per-neuron tests are not independent (all downstream neurons share each trial's input
    fluctuation), so the fraction of 'significant' neurons is calibrated with a permutation test:
    trial labels are shuffled between the two sources and the fraction is recomputed."""
    mx, my = x.mean(0), y.mean(0)
    act = (mx > 0) | (my > 0)
    big = act & (np.maximum(mx, my) >= 1.0)                              # neurons firing >= 1 Hz in either
    f05, f01 = _frac(x, y, big)
    rng = np.random.default_rng(seed); z = np.concatenate([x[:, big], y[:, big]]); allb = np.ones(z.shape[1], bool)
    null = np.empty(n_perm)
    for k in range(n_perm):
        o = rng.permutation(len(z)); null[k] = _frac(z[o[:len(x)]], z[o[len(x):]], allb)[0]
    t = stats.ttest_ind(x[:, mn9], y[:, mn9], equal_var=False)
    ts = stats.ttest_ind(x.sum(1), y.sum(1), equal_var=False)
    return dict(rate_pearson=round(float(np.corrcoef(mx[act], my[act])[0, 1]), 5),
                n_union_active=int(act.sum()), n_ge1Hz=int(big.sum()),
                frac_p_lt_05=round(f05, 4), frac_p_lt_01=round(f01, 4),
                perm_null_median=round(float(np.median(null)), 4), perm_null_p95=round(float(np.quantile(null, 0.95)), 4),
                perm_p=round(float((1 + (null >= f05).sum()) / (1 + n_perm)), 4),
                mn9_diff=round(float(mx[mn9] - my[mn9]), 2), mn9_welch_p=round(float(t.pvalue), 4),
                total_spike_ratio=round(float(x.sum(1).mean() / y.sum(1).mean()), 4), total_spikes_welch_p=round(float(ts.pvalue), 4))

out = {}
# --- three-way comparison at the two rates for which the authors shipped raw spikes ----------------
three = {}
for rate, ship in [(100, 'sugarR_100Hz'), (200, 'sugarR')]:
    S, F, R = shipped(ship), counts_fast(f'sugar_{rate}Hz'), rerun(f'ref_sugar{rate}')
    e = dict(shipped=summ(S), flyalign=summ(F), flyalign_vs_shipped=compare(F, S))
    if R is not None:
        e.update(brian_rerun=summ(R), rerun_vs_shipped=compare(R, S), flyalign_vs_rerun=compare(F, R))
    three[rate] = e
# noise floor: two independent flyalign replicates of the same condition
three['noise_floor_200Hz_two_flyalign_replicates'] = compare(counts_fast('sugar_200Hz'), counts_fast('sugar_200Hz_bitter_0Hz'))
out['three_way'] = three
# --- silencing ------------------------------------------------------------------------------------
sil = {}
for f in sorted((res / 'raw').glob('sugar_100Hz_silence_*.npz')):
    fid = f.stem.split('_')[-1]
    S, F = shipped(f'sugarR-{fid}'), counts_fast(f.stem)
    sil[fid] = dict(shipped=summ(S), flyalign=summ(F), cmp=compare(F, S))
out['silencing_100Hz'] = sil
# --- dose response and bitter suppression -----------------------------------------------------------
out['dose_response'] = {f: summ(counts_fast(f'sugar_{f}Hz')) for f in range(10, 201, 10)}
out['bitter'] = {f: summ(counts_fast(f'sugar_200Hz_bitter_{f}Hz')) for f in range(0, 201, 20)}
R = rerun('ref_sugar200_bitter100')
if R is not None:
    out['bitter_brian_check_100Hz'] = dict(brian_rerun=summ(R), cmp=compare(counts_fast('sugar_200Hz_bitter_100Hz'), R))
# --- replication of the one nominal flyalign-vs-Brian2 difference (100 Hz), on fresh seeds -------------
if (res / 'raw' / 'sugar_100Hz_rep.npz').exists() and rerun('rep_sugar100') is not None:
    F2, R2 = counts_fast('sugar_100Hz_rep'), rerun('rep_sugar100')
    out['replication_100Hz'] = dict(flyalign=summ(F2), brian_rerun=summ(R2), cmp=compare(F2, R2))
d = [out['dose_response'][f]['mn9_mean'] for f in range(10, 201, 10)]
b = [out['bitter'][f]['mn9_mean'] for f in range(0, 201, 20)]
out['checks'] = dict(dose_spearman=round(float(stats.spearmanr(range(20), d).statistic), 4),
                     bitter_spearman=round(float(stats.spearmanr(range(11), b).statistic), 4))
json.dump(out, open(res / 'tables.json', 'w'), indent=1)

L = []
L.append('### Sugar GRN activation: authors\' shipped spikes vs our Brian2 re-run vs flyalign\n')
L.append('| Sugar rate | Source | Trials | MN9 (Hz, mean ± SD) | Spikes / trial | Active neurons | GRN rate (Hz) |\n|---|---|---|---|---|---|---|')
for rate in (100, 200):
    for k, lab in [('shipped', 'Shiu et al. shipped file'), ('brian_rerun', 'Brian2 2.11 re-run'), ('flyalign', 'flyalign')]:
        if k in three[rate]:
            s = three[rate][k]
            L.append(f"| {rate} Hz | {lab} | {s['trials']} | {s['mn9_mean']} ± {s['mn9_sd']} | {s['spikes_per_trial']} | {s['active_neurons']} | {s['input_rate']} |")
L.append('\n### Population agreement (per-neuron mean rates)\n')
L.append('| Comparison | Pearson r | Neurons ≥ 1 Hz | Neurons with p < 0.05 | Null 95th pct | Permutation p | MN9 diff (Hz) | Welch p (MN9) | Spike-count ratio | Welch p (spikes/trial) |\n|---|---|---|---|---|---|---|---|---|---|')
def row(lab, c): L.append(f"| {lab} | {c['rate_pearson']} | {c['n_ge1Hz']} | {c['frac_p_lt_05']:.1%} | {c['perm_null_p95']:.1%} | {c['perm_p']} | {c['mn9_diff']} | {c['mn9_welch_p']} | {c['total_spike_ratio']} | {c['total_spikes_welch_p']} |")
for rate in (100, 200):
    row(f'{rate} Hz: flyalign vs shipped', three[rate]['flyalign_vs_shipped'])
    if 'rerun_vs_shipped' in three[rate]:
        row(f'{rate} Hz: Brian2 re-run vs shipped', three[rate]['rerun_vs_shipped']); row(f'{rate} Hz: flyalign vs Brian2 re-run', three[rate]['flyalign_vs_rerun'])
row('200 Hz: flyalign vs flyalign (independent seeds)', three['noise_floor_200Hz_two_flyalign_replicates'])
if 'bitter_brian_check_100Hz' in out: row('200 Hz sugar + 100 Hz bitter: flyalign vs Brian2 re-run', out['bitter_brian_check_100Hz']['cmp'])
if 'replication_100Hz' in out:
    row('100 Hz replication, fresh seeds: flyalign vs Brian2 re-run', out['replication_100Hz']['cmp'])
    e = out['replication_100Hz']
    L.append(f"\nReplication trials: flyalign {e['flyalign']['trials']} (MN9 {e['flyalign']['mn9_mean']} ± {e['flyalign']['mn9_sd']} Hz, {e['flyalign']['spikes_per_trial']} spikes/trial), Brian2 {e['brian_rerun']['trials']} (MN9 {e['brian_rerun']['mn9_mean']} ± {e['brian_rerun']['mn9_sd']} Hz, {e['brian_rerun']['spikes_per_trial']} spikes/trial).")
L.append('\n### Silencing one neuron during 100 Hz sugar drive (MN9, Hz)\n')
L.append('| Silenced FlyWire ID | Shipped | flyalign | Welch p |\n|---|---|---|---|')
for fid, e in sil.items():
    L.append(f"| {fid} | {e['shipped']['mn9_mean']} ± {e['shipped']['mn9_sd']} | {e['flyalign']['mn9_mean']} ± {e['flyalign']['mn9_sd']} | {e['cmp']['mn9_welch_p']} |")
L.append('\n### MN9 rate vs sugar GRN rate (flyalign, 30 trials each)\n')
L.append('| Sugar (Hz) | ' + ' | '.join(str(f) for f in range(10, 201, 10)) + ' |\n|' + '---|' * 21)
L.append('| MN9 (Hz) | ' + ' | '.join(str(out['dose_response'][f]['mn9_mean']) for f in range(10, 201, 10)) + ' |')
L.append('\n### MN9 rate with 200 Hz sugar plus bitter GRN drive (flyalign, 30 trials each)\n')
L.append('| Bitter (Hz) | ' + ' | '.join(str(f) for f in range(0, 201, 20)) + ' |\n|' + '---|' * 12)
L.append('| MN9 (Hz) | ' + ' | '.join(str(out['bitter'][f]['mn9_mean']) for f in range(0, 201, 20)) + ' |')
if 'bitter_brian_check_100Hz' in out:
    s = out['bitter_brian_check_100Hz']['brian_rerun']
    L.append(f"\nBrian2 re-run at bitter = 100 Hz ({s['trials']} trials): MN9 = {s['mn9_mean']} ± {s['mn9_sd']} Hz.")
L.append(f"\nSpearman rho, MN9 vs sugar rate: {out['checks']['dose_spearman']}; MN9 vs bitter rate: {out['checks']['bitter_spearman']}.")
open(res / 'tables.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
