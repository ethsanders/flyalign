"""Stimulation across animals (docs/analysis_plan_xstim.md), step 3 of 3: outcome, dose rule and tests for one pair.
Reads results/xstim/prep_<pair>.npz and results/xstim/<pair>/frames_*.npy; needs no connectome.
  python scripts/xs_analyze.py            # all pairs found
-> results/xstim/results.json"""
import json, glob
from pathlib import Path
import numpy as np
from flyalign import translate as tr_

OUT = Path('results/xstim'); DOSES = (0.25, 0.5, 1.0, 2.0); CONTROLS = ('places', 'target', 'permuted'); CONDS = ('wiring',) + CONTROLS + ('oracle',)
tagc = lambda c, d: f'{c}_d{d:g}'

def outcome(F, x, keep):
    """Per stimulus: correlation across the kept units between each trial of F and the target x, mean over trials."""
    out = np.full(len(F), np.nan)
    for k in range(len(F)):
        m = keep[k]
        if m.sum() > 2: out[k] = np.nanmean([tr_.corr_rows(F[k, t, m][None], x[k, m][None])[0] for t in range(F.shape[1])])
    return out

def compare(a, b):
    d = a - b; g = np.isfinite(d)
    return dict(n=int(g.sum()), median_difference=round(float(np.median(d[g])), 4), wilcoxon_p=tr_.wilcoxon_p(d), n_better=int((d[g] > 1e-12).sum()), n_worse=int((d[g] < -1e-12).sum()))

def analyse(prep):
    pr = np.load(prep); pair = f"{pr['source']}__{pr['target']}"; d = OUT / pair
    ok, fold, kind, x = pr['ok'], pr['fold'], pr['kind'], pr['x']; idx = np.flatnonzero(ok); nU = x.shape[1]; nfold = int(fold.max()) + 1
    meta = {(c, ds): json.load(open(d / f'meta_{tagc(c, ds)}.json')) for c in CONDS for ds in DOSES}
    F = {(c, ds): np.load(d / f'frames_{tagc(c, ds)}.npy').astype(float) for c in CONDS for ds in DOSES}
    for k_, m in meta.items(): assert [i['index'] for i in m['items']] == idx.tolist(), k_
    xs, fo, kd = x[idx], fold[idx], kind[idx]; n = len(idx)
    # units stimulated in any condition for a stimulus (the choice of units does not depend on the dose)
    stim = np.zeros((n, nU), bool)
    for c in CONDS:
        for k, it in enumerate(meta[(c, 1.0)]['items']): stim[k, it['stim_units']] = True
    keep = {'unstimulated_units': ~stim, 'all_units': np.ones((n, nU), bool)}
    ign = {k_: np.array([i['ignited_at_step'] is not None for i in m['items']]) for k_, m in meta.items()}
    res = dict(pair=pair, source=str(pr['source']), target=str(pr['target']), n_units=nU, n_stimuli=n, outcomes={})
    for oname, kp in keep.items():
        none = outcome(pr['ytr'][idx], xs, kp); ceil = outcome(pr['xtr'][idx], xs, kp)        # ceiling: A's own trials against A's trial mean on the same units
        sc = {k_: np.where(ign[k_], np.nan, outcome(F[k_], xs, kp)) for k_ in F}
        chosen = {}; test = {c: np.full(n, np.nan) for c in CONDS}
        for f in range(nfold):
            cal = np.concatenate([np.flatnonzero((fo == g) & (kd != 'reserved') & ~np.any([ign[('wiring', ds)] for ds in DOSES], 0))[:3] for g in range(nfold) if g != f])
            dw = max(DOSES, key=lambda ds: np.nanmedian(sc[('wiring', ds)][cal])); do = max(DOSES, key=lambda ds: np.nanmedian(sc[('oracle', ds)][cal]))
            chosen[f] = dict(wiring=dw, oracle=do, calibration_stimuli=int(len(cal))); te = fo == f
            for c in CONDS: test[c][te] = sc[(c, do if c == 'oracle' else dw)][te]
        usable = np.isfinite(none) & np.all([np.isfinite(test[c]) for c in CONDS], 0)
        r = dict(n_test_stimuli=int(usable.sum()), n_excluded=int(n - usable.sum()), median_units_kept=int(np.median(kp.sum(1))), dose_per_fold=chosen,
                 medians=dict(no_stimulation=round(float(np.median(none[usable])), 4), ceiling=round(float(np.nanmedian(ceil[usable])), 4), **{c: round(float(np.median(test[c][usable])), 4) for c in CONDS}),
                 versus_no_stimulation={c: compare(test[c][usable], none[usable]) for c in CONDS},
                 wiring_versus_control={c: compare(test['wiring'][usable], test[c][usable]) for c in CONTROLS},
                 dose_response_descriptive={c: {f'{ds:g}': round(float(np.nanmedian(sc[(c, ds)])), 4) for ds in DOSES} for c in CONDS})
        res['outcomes'][oname] = r
    res['cost_at_dose_1'] = {c: dict(median_neurons=int(np.median([i['n_neurons'] for i in meta[(c, 1.0)]['items']])), median_abs_drive_mV_per_s=round(float(np.median([i['abs_drive_mV_per_s'] for i in meta[(c, 1.0)]['items']])), 1)) for c in CONDS}
    res['guard_tripped'] = {tagc(*k_): int(v.sum()) for k_, v in ign.items()}
    p1 = res['outcomes']['unstimulated_units']; sig = lambda e: e['wilcoxon_p'] < 0.01 and e['median_difference'] > 0
    res['X1'] = sig(p1['versus_no_stimulation']['wiring']); res['X2'] = all(sig(p1['wiring_versus_control'][c]) for c in CONTROLS); res['X3'] = not any(sig(p1['versus_no_stimulation'][c]) for c in CONTROLS)
    return res

if __name__ == '__main__':
    out = [analyse(f) for f in sorted(glob.glob(str(OUT / 'prep_*.npz')))]
    json.dump(dict(plan='docs/analysis_plan_xstim.md', pairs=out), open(OUT / 'results.json', 'w'), indent=1)
    for r in out:
        p1 = r['outcomes']['unstimulated_units']; print(r['pair'], '| X1', r['X1'], 'X2', r['X2'], 'X3', r['X3'], '|', p1['medians'], '| doses', {f: v['wiring'] for f, v in p1['dose_per_fold'].items()})
