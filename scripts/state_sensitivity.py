"""Second-state sensitivity of the primary brain pair, as frozen in docs/analysis_plan_state_sensitivity.md (commit 628304a).
Exploratory.  Analysis only; no simulation.  Reuses the official pipeline: the setup and predictor functions of
scripts/xa_controls.py (which reproduced results/crossanimal_official/results.json and wrote results/controls/results.json)
are loaded from that file unchanged; only the per-stimulus scores are kept so that medians can be taken on subsets.

  FLYALIGN_FW_DATA=... FLYALIGN_FW_ANNOT=... FLYALIGN_MALE_RAW=... FLYALIGN_MALE_SOURCE=official \
  python -I scripts/state_sensitivity.py [--res results/crossanimal_official] [--out results/state_sensitivity]
-> <out>/results.json and docs/state_sensitivity_results.md.  Stops (exit 2, file written with 'stopped': true) if the published medians are not reproduced."""
import json, sys, argparse, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
import numpy as np, scipy.sparse as sp

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/state_sensitivity')
a = ap.parse_args(); res = Path(a.res); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
ON = 1000                                                                     # docs/banc_diagnosis.md: on = more than 1000 active neurons
EDGES = [0, 200, 400, 600, 800, 1000, 1500, 2000, 3000, 10 ** 9]              # last edge stands for inf
PUBLISHED_RES = res / 'results.json'; PUBLISHED_CTRL = ROOT / 'results' / 'controls' / 'results.json'
PRED = ('r0_anatomical', 'W_diff', 'S_forward')

# ---- step 1: activity states per instance (from the trial count arrays alone)
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); kind = np.array([m['kind'] for m in mixtures])
on_trial = {}; step1 = {}
for bname in ('flywire', 'male'):
    for sname in ('left', 'right'):
        meta = json.load(open(res / f'meta_{bname}_{sname}.json')); tr = meta['trials']
        M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr(); assert M.shape[0] == nm * tr
        act = np.diff((M > 0).astype(np.int8).tocsr().indptr).reshape(nm, tr)  # active neurons per trial, row = mixture-major as in xa_controls
        on = act > ON; k = on.sum(1); on_trial[(bname, sname)] = on
        by_kind = {kd: dict(trials=int((kind == kd).sum() * tr), on_trials=int(on[kind == kd].sum())) for kd in ('single', 'multi', 'reserved')}
        step1[f'{bname}_{sname}'] = dict(trials=int(nm * tr), on_trials=int(on.sum()), stimuli=nm, on_stimuli_both=int((k == tr).sum()),
                                         on_stimuli_one=int(((k > 0) & (k < tr)).sum()), on_trials_by_kind=by_kind,
                                         ignited_stimuli=int(sum(i['ignited_at_step'] is not None for i in meta['items'])),
                                         active_histogram=np.histogram(act.ravel(), bins=EDGES)[0].tolist(),
                                         max_active=int(act.max()))

# ---- the official pipeline: setup of xa_controls.py executed unchanged up to its result loop
src = (ROOT / 'scripts' / 'xa_controls.py').read_text(encoding='utf-8'); cut = src.index('keys = list(inst)')
sys.argv = ['xa_controls.py', '--res', str(res), '--out', tempfile.mkdtemp()]
G = {'__name__': 'xa_controls_setup', '__file__': str(ROOT / 'scripts' / 'xa_controls.py')}
exec(compile(src[:cut], 'xa_controls.py', 'exec'), G)
inst, elig, T, stim_cols, nfold, fold, kind_, tr_, L, s_forward, other = (G[x] for x in
    ('inst', 'elig', 'T', 'stim_cols', 'nfold', 'fold', 'kind', 'tr_', 'L', 's_forward', 'other'))


def scores(src_k, tgt_k):
    """Per-stimulus scores of r0, W-diff and S-forward: the statements of xa_controls.run_pair for these three predictors."""
    A, Bt = inst[src_k], inst[tgt_k]; ok = ~(A['ign'] | Bt['ign']); Xf = A['F'].mean(1); Yall = Bt['F']
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Yall[:, :, U]
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
    sc = {k: np.full(nm, np.nan) for k in PRED}
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind_ != 'reserved')
        th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        mk = A['nom'][fit] > 0; gain = float((Xf[fit][mk] * A['nom'][fit][mk]).sum() / max((A['nom'][fit][mk] ** 2).sum(), 1e-30))
        preds = dict(r0_anatomical=Xu[te], W_diff=tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'),
                     S_forward=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gain, 2)[:, U])
        for k, p_ in preds.items(): sc[k][te] = tr_.primary(p_, Ytr[te])
    return sc, ceil, ok, int(U.sum())


def summ(v, c, mask):
    s = tr_.summarise(v[mask], c[mask]); return s['n'], s['median']


pub_res = {(r['source'], r['target']): r for r in json.load(open(PUBLISHED_RES))['across_primary']}
pub_ctrl = {(r['source'], r['target']): r for r in json.load(open(PUBLISHED_CTRL))['across_primary']}
keys = list(inst); pairs = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]]
check, step3, cache = [], [], {}
for s_k, t_k in pairs:
    name = ('_'.join(s_k), '_'.join(t_k)); sc, ceil, ok, nu = scores(s_k, t_k); cache[name] = (sc, ceil, ok)
    pr, pc = pub_res[name], pub_ctrl[name]
    published = dict(r0_anatomical=pr['new_channels']['r0_anatomical']['median'], W_diff=pr['new_channels']['W_diff']['median'], S_forward=pc['medians']['S_forward'])
    published_n = dict(r0_anatomical=pr['new_channels']['r0_anatomical']['n'], W_diff=pr['new_channels']['W_diff']['n'], S_forward=None)
    for k in PRED:
        n, med = summ(sc[k], ceil, ok)
        check.append(dict(direction=f'{name[0]} -> {name[1]}', predictor=k, reproduced=med, published=published[k],
                          published_in='results/crossanimal_official/results.json' if k != 'S_forward' else 'results/controls/results.json',
                          n_reproduced=n, n_published=published_n[k], n_units=nu, n_units_published=pr['n_units'], match=bool(med == published[k])))

result = dict(plan='docs/analysis_plan_state_sensitivity.md', plan_commit='628304a', exploratory=True, simulations=str(res).replace('\\', '/'),
              on_threshold_active_neurons=ON, histogram_edges=EDGES[:-1] + ['inf'], step1_instances=step1,
              step2_reproduction=dict(rows=check, holds=bool(all(r['match'] for r in check))))
if not result['step2_reproduction']['holds']:
    result['stopped'] = True; json.dump(result, open(out / 'results.json', 'w'), indent=1)
    print('STOP: published medians not reproduced'); sys.exit(2)

# ---- step 3: medians on unaffected stimuli (affected = any trial on, in the source or target instance of the direction)
for s_k, t_k in pairs:
    name = ('_'.join(s_k), '_'.join(t_k)); sc, ceil, ok = cache[name]
    affected = on_trial[s_k].any(1) | on_trial[t_k].any(1)
    for k in PRED:
        n_a, m_a = summ(sc[k], ceil, ok); n_u, m_u = summ(sc[k], ceil, ok & ~affected)
        step3.append(dict(direction=f'{name[0]} -> {name[1]}', predictor=k, n_all=n_a, n_unaffected=n_u, median_all=m_a, median_unaffected=m_u,
                          difference=round(m_u - m_a, 4), n_affected_stimuli=int(affected.sum()), n_affected_and_analysed=int((ok & affected).sum())))
big = [r for r in step3 if abs(r['difference']) >= 0.02]
result['step3_unaffected'] = step3
result['outcome'] = dict(rule='any median moving by 0.02 or more (absolute difference, unaffected minus all)', max_abs_difference=max(abs(r['difference']) for r in step3),
                         any_moves_0p02_or_more=bool(big), moving=[(r['direction'], r['predictor'], r['difference']) for r in big])
json.dump(result, open(out / 'results.json', 'w'), indent=1)
print(json.dumps(dict(step1={k: (v['on_trials'], v['on_stimuli_both'], v['on_stimuli_one']) for k, v in step1.items()},
                      reproduction=result['step2_reproduction']['holds'], outcome=result['outcome']), indent=1))

# ---- report: every number below is read from `result`
R = result; L_ = []; w = L_.append
w('# Second-state sensitivity of the primary brain pair (exploratory)\n')
w(f"Written by `scripts/state_sensitivity.py` from `results/state_sensitivity/results.json`. Plan: `{R['plan']}`, frozen at commit "
  f"{R['plan_commit']} before any computation. **Exploratory throughout**: it changes no planned verdict. Data: `{R['simulations']}` "
  '(the simulations behind the published primary numbers); no new simulation was run. The official pipeline was reused: the setup '
  'and predictor functions of `scripts/xa_controls.py` were executed unchanged from that file, and the medians were taken with '
  '`flyalign.translate.summarise` as in the published analysis.\n')
o = R['outcome']; mv = '; '.join(f'{d} {p} {x:+.4f}' for d, p, x in o['moving'])
w(f"**Outcome under the plan's rule: {'at least one median moves by 0.02 or more' if o['any_moves_0p02_or_more'] else 'every median moves by less than 0.02'}.** "
  f"Largest absolute change {o['max_abs_difference']:.4f}." + (f' Medians moving by 0.02 or more: {mv}.' if o['moving'] else '') + '\n')
w(f"## 1. Activity states per instance\n\nA trial is \"on\" when more than {R['on_threshold_active_neurons']} neurons are active "
  '(definition of `docs/banc_diagnosis.md`; active = at least one spike in the trial). Two trials per stimulus.\n')
w('| instance | on trials | of trials | stimuli on in both trials | stimuli on in one trial only | on trials among single-channel trials | among multi-channel | among reserved | stimuli excluded by the ignition guard | max active neurons |')
w('|---|---|---|---|---|---|---|---|---|---|')
for k, v in R['step1_instances'].items():
    b = v['on_trials_by_kind']
    w(f"| {k.replace('_', ' ')} | {v['on_trials']} | {v['trials']} | {v['on_stimuli_both']} | {v['on_stimuli_one']} | {b['single']['on_trials']} of {b['single']['trials']} | "
      f"{b['multi']['on_trials']} of {b['multi']['trials']} | {b['reserved']['on_trials']} of {b['reserved']['trials']} | {v['ignited_stimuli']} | {v['max_active']} |")
w(f"\nHistogram of active neurons per trial (bins {', '.join(str(e) for e in R['histogram_edges'])}):\n")
for k, v in R['step1_instances'].items(): w(f"- {k.replace('_', ' ')}: {v['active_histogram']}")
w('\n## 2. Check: reproduction of the published medians\n')
w(f"Published r0 and W-diff medians: `results/crossanimal_official/results.json` (new channels); S-forward: `results/controls/results.json` "
  f"(same simulations and pipeline). Required: equality at the published precision (4 decimals). "
  f"**Result: {'all 12 match exactly' if R['step2_reproduction']['holds'] else 'MISMATCH'}.**\n")
w('| direction | predictor | reproduced | published | n | units |'); w('|---|---|---|---|---|---|')
for r in R['step2_reproduction']['rows']:
    w(f"| {r['direction']} | {r['predictor']} | {r['reproduced']:.4f} | {r['published']:.4f} | {r['n_reproduced']} | {r['n_units']} |")
w('\n## 3. Medians on unaffected stimuli\n')
w('A stimulus is affected if any of its trials is on in the source or the target instance of the direction. The fitted '
  'predictors are those of the published analysis (fits use all non-ignited stimuli, as published); only the set of stimuli '
  'over which the median is taken changes. Difference = unaffected minus all, from the medians rounded to 4 decimals.\n')
w('| direction | predictor | n all | n unaffected | median all | median unaffected | difference |'); w('|---|---|---|---|---|---|---|')
for r in R['step3_unaffected']:
    w(f"| {r['direction']} | {r['predictor']} | {r['n_all']} | {r['n_unaffected']} | {r['median_all']:.4f} | {r['median_unaffected']:.4f} | {r['difference']:+.4f} |")
aff = {r['direction']: (r['n_affected_stimuli'], r['n_affected_and_analysed']) for r in R['step3_unaffected']}
w('\nAffected stimuli per direction (of 180; in brackets those not already excluded by the ignition guard): ' +
  '; '.join(f'{d} {a} ({b})' for d, (a, b) in aff.items()) + '.\n')
r0 = [r for r in R['step3_unaffected'] if r['predictor'] == 'r0_anatomical']
w('## Outcome under the plan\n')
w(f"Rule (frozen): if any median in step 3 moves by 0.02 or more, the abstract's range and the Limits section say so, giving both values; "
  f"otherwise one sentence in Results section 1 and one in Limits give the size of the change. In every case the manuscript states that the "
  f"simulated male CNS enters the second state, with the counts of section 1.\n")
w(f"- {'At least one median moves by 0.02 or more' if o['any_moves_0p02_or_more'] else 'Every median moves by less than 0.02'}: " + (mv if o['moving'] else 'none') + '.')
w(f"- No correction (r0, the between-connectome difference) on all stimuli: {min(r['median_all'] for r in r0):.4f} to {max(r['median_all'] for r in r0):.4f}; "
  f"on unaffected stimuli: {min(r['median_unaffected'] for r in r0):.4f} to {max(r['median_unaffected'] for r in r0):.4f}.")
for p in ('W_diff', 'S_forward'):
    rr = [r for r in R['step3_unaffected'] if r['predictor'] == p]
    w(f"- {p}: largest absolute change {max(abs(r['difference']) for r in rr):.4f}.")
w('\nAll of the above is exploratory.')
(ROOT / 'docs' / 'state_sensitivity_results.md').write_text('\n'.join(L_) + '\n', encoding='utf-8')
print('written docs/state_sensitivity_results.md')
