"""Results document for docs/analysis_plan_official_rerun.md (plan step 7): the two-animal study and the model-mismatch
test rerun on the male brain built from the official files, side by side with the superseded prebuilt-based results.
Reads result files only.  Writes docs/official_rerun_results.md and results/crossanimal_official/rerun_summary.json.
The verdict rules for P1-P5 and M1-M3 are coded here from the two plans; they are applied to the old and to the new
result files alike, and the script says whether they reproduce the verdicts written in the earlier documents.
  python scripts/xa_official_report.py"""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp

OLD, NEW = Path('results/crossanimal'), Path('results/crossanimal_official')
# Since 2026-12-06 the analyses in NEW use the relabelled male side labels (docs/analysis_plan_sidefix.md); this report
# compares two builds under the original labels, so it reads the analyses archived in results/published_soma_labels.
ARCH = Path('results/published_soma_labels')
CHK, REAN = Path('results/gpu_check_prebuilt'), Path('results/crossanimal_prebuilt_reanalysis')
J = lambda p: json.load(open(p))
N, K = 'new_channels', 'known_channels'
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity')
R1_COLS = (('r0', 'r0_anatomical'), ('r2 gain/unit', 'r2_gain_per_unit'), ('r3 ridge', 'r3_ridge_identity'), ('W-diff', 'W_diff'))
SIDES = ('left', 'right')
DOCUMENTED = dict(P1=True, P2=True, P3=True, P4=True, P5=True,                       # docs/crossanimal_results.md
                  A=dict(M1=True, M2=False, M3=True), B=dict(M1=True, M2=True, M3=False))   # docs/mismatch_results.md

nm = lambda s: s.replace('flywire', 'FlyWire').replace('_', ' ')
lab = lambda p: f"{nm(p['source'])} -> {nm(p['target'])}"
key = lambda p: (p['source'], p['target'])
med = lambda p, st, k: p[st][k]['median']
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'
fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'
held = lambda b: 'held' if b else 'FAILED'
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])


# ---- verdict rules ---------------------------------------------------------------------------------------------
def beats_r0(p):
    """W-diff beats r0 on new channels: Wilcoxon p < 0.01, positive median gain, fold median positive in >= 4 of 5 folds."""
    e = p[N]['W_diff']
    return e['wilcoxon_p'] < 0.01 and e['median_gain'] > 0 and sum(d > 0 for d in p['W_diff_minus_r0_by_fold']) >= 4

def verdicts_main(r):
    ap, wi = r['across_primary'], r['within_animal']
    best_gain = lambda p, st: max(med(p, st, k) for k in LEARNED) - med(p, st, 'r0_anatomical')
    vb = lambda p: p[N]['W_diff_vs_best_learned']
    return dict(
        P1=max(med(p, N, 'r0_anatomical') for p in ap) < min(med(p, N, 'r0_anatomical') for p in wi),
        P2=all(best_gain(p, N) < 0.5 * best_gain(p, K) for p in ap),
        P3=all(beats_r0(p) and vb(p)['wilcoxon_p'] < 0.01 and vb(p)['median_gain'] > 0 for p in ap),
        P4=all(abs(med(p, N, 'control_same') - med(p, N, 'r0_anatomical')) < 0.01 and med(p, N, 'control_permuted') < med(p, N, 'r0_anatomical') for p in ap),
        P5=all(p[N]['W_diff']['wilcoxon_p'] < 0.01 and med(p, N, 'W_diff') > med(p, N, 'r0_anatomical') for p in wi if p['source'].startswith('male')))

def verdicts_mismatch(rv, rmain):
    ap = rv['across_primary']; main = {key(p): p for p in rmain['across_primary']}
    lower = sum(med(p, N, 'W_diff') < med(main[key(p)], N, 'W_diff') for p in ap)
    return dict(M1=all(beats_r0(p) for p in ap), M2=lower >= 3, M3=all(med(p, K, 'r3_ridge_identity') > 0.9 for p in ap)), lower


# ---- tables in the format of the earlier documents -----------------------------------------------------------
def t_new(r):
    rows = []
    for sec, title in (('across_primary', 'Across animals, same side (primary)'), ('across_secondary', 'Across animals, opposite sides (secondary)'), ('within_animal', 'Within one animal, left vs right')):
        rows.append([f'**{title}**'] + [''] * 9)
        for p in r[sec]:
            e, c = p[N]['W_diff'], p['channel_level']
            rows.append([lab(p), p['n_units'], f3(p['noise_ceiling']['new']), f3(med(p, N, 'r0_anatomical')), f3(med(p, N, 'r2_gain_per_unit')), f3(med(p, N, 'r3_ridge_identity')),
                         f"**{f3(e['median'])}**", f"{e['n_better']} / {e['n_worse']} (p = {fp(e['wilcoxon_p'])})", f"{sum(d > 0 for d in p['W_diff_minus_r0_by_fold'])} of 5",
                         f"{c['n_better']} / {c['n_worse']} ({fp(c['wilcoxon_p'])})"])
    return table(['source -> target', 'units', 'ceiling', 'r0', 'r2 gain/unit', 'r3 ridge', '**W-diff**', 'W-diff better / worse than r0', 'folds positive', 'channels better / worse (p)'], rows)

def t_known(r):
    rows = []
    for p in r['across_primary'] + r['within_animal']:
        v = p[K]['W_diff_vs_best_learned']
        rows.append([lab(p), f3(med(p, K, 'r0_anatomical')), f3(med(p, K, 'r3_ridge_identity')), f3(med(p, K, 'W_diff')), f"{v['median_gain']:+.3f} ({fp(v['wilcoxon_p'])}; best = {v['best_learned'][:2]})"])
    return table(['source -> target', 'r0', 'r3 ridge', 'W-diff', 'W-diff minus best learned rung (p)'], rows)

def t_controls(r):
    cols = ('r0_anatomical', 'control_same', 'control_permuted', 'W_diff_0pass', 'W_forward', 'W_diff_uncalibrated')
    return table(['source -> target', 'r0', 'same wiring', 'permuted types', 'W-diff, 0 extra passes', 'W-forward', 'W-diff, calibration = 1'],
                 [[lab(p)] + [f3(med(p, N, c)) for c in cols] for p in r['across_primary']])

def t_expl(e):
    rows = [[lab(p)] + [f3(p['medians'][k]) for k in ('r0', 'W_diff', 'size_only', 'pattern_only')] + [f"{p['share_of_gain']['size_only']:.2f}", f"{p['share_of_gain']['pattern_only']:.2f}", f3(p['medians']['self_fidelity'])]
            for p in sorted(e['pairs'], key=lambda p: (p['source'], p['target']))]
    return table(['source -> target', 'r0', 'W-diff', 'size only', 'pattern only', 'share: size', 'share: pattern', 'drive model on source itself'], rows)

def t_mismatch(rv, rmain, name):
    main = {key(p): p for p in rmain['across_primary'] + rmain['within_animal']}; rows = []
    for p in rv['across_primary'] + [q for q in rv['within_animal'] if q['source'].startswith('male')]:
        e, c = p[N]['W_diff'], p['channel_level']
        rows.append([name, lab(p), p['n_mixtures_analysed'], f3(med(p, N, 'r0_anatomical')), f3(med(p, N, 'r3_ridge_identity')), f"**{f3(e['median'])}**", f3(med(main[key(p)], N, 'W_diff')),
                     f"{e['n_better']} / {e['n_worse']} ({fp(e['wilcoxon_p'])})", f"{sum(d > 0 for d in p['W_diff_minus_r0_by_fold'])} of 5", f"{c['n_better']} / {c['n_worse']} ({fp(c['wilcoxon_p'])})", f3(med(p, K, 'r3_ridge_identity'))])
    return rows
MM_HEAD = ['variant', 'source -> target', 'stimuli analysed', 'r0', 'r3 ridge', 'W-diff', 'W-diff in the matched study', 'better / worse than r0 (p)', 'folds positive', 'channels better / worse (p)', 'ridge on known channels']


# ---- how many stimuli changed at the level of spikes ----------------------------------------------------------
def spike_changes(d_old, d_new, stage):
    cn, mn = ('pilot', 'pilot') if stage == 'pilot' else ('counts', 'meta'); out = {}
    for s in SIDES:
        a, b = J(d_old / f'{mn}_male_{s}.json'), J(d_new / f'{mn}_male_{s}.json')
        assert [i['id'] for i in a['items']] == [i['id'] for i in b['items']] and a['trials'] == b['trials']
        A, B = sp.load_npz(d_old / f'{cn}_male_{s}.npz').tocsr(), sp.load_npz(d_new / f'{cn}_male_{s}.npz').tocsr(); tr = a['trials']
        ia = np.array([i['ignited_at_step'] is not None for i in a['items']]); ib = np.array([i['ignited_at_step'] is not None for i in b['items']])
        D = (A != B).tocsr(); row_changed = np.diff(D.indptr) > 0; stim_changed = row_changed.reshape(-1, tr).any(1); cmp_ = ~(ia | ib)
        rows = np.repeat(cmp_, tr); dif = abs(A[rows] - B[rows])
        out[s] = dict(stimuli=len(ia), ignited_before=int(ia.sum()), ignited_now=int(ib.sum()), ignition_status_changed=int((ia != ib).sum()),
                      compared=int(cmp_.sum()), changed_at_all=int((stim_changed & cmp_).sum()),
                      spikes_before=int(A[rows].sum()), spikes_now=int(B[rows].sum()), spikes_moved=int(dif.sum()),
                      neurons_with_a_changed_count=int((np.asarray(dif.sum(0)).ravel() > 0).sum()), largest_count_change=int(dif.max()) if dif.nnz else 0)
    return out

def numeric_diff(a, b, path=''):
    """Largest absolute difference between the numbers of two JSON trees, and the paths that differ otherwise."""
    if isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b):
        r = [numeric_diff(a[k], b[k], f'{path}/{k}') for k in a]
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        r = [numeric_diff(x, y, f'{path}[{i}]') for i, (x, y) in enumerate(zip(a, b))]
    elif isinstance(a, bool) or isinstance(b, bool) or not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        return (0.0, [] if a == b else [path])
    else:
        d = 0.0 if (a == b or (a != a and b != b)) else abs(a - b); return (d, [])
    return (max([x[0] for x in r], default=0.0), sum((x[1] for x in r), []))


# ---- gather ------------------------------------------------------------------------------------------------------
old, new = J(OLD / 'results.json'), J(ARCH / 'crossanimal_official' / 'results.json')
mm_old = {v: J(Path(f'{OLD}_mismatch_{v}') / 'results.json') for v in 'AB'}; mm_new = {v: J(ARCH / f'crossanimal_official_mismatch_{v}' / 'results.json') for v in 'AB'}
v_old, v_new = verdicts_main(old), verdicts_main(new)
vm_old = {v: verdicts_mismatch(mm_old[v], old) for v in 'AB'}; vm_new = {v: verdicts_mismatch(mm_new[v], new) for v in 'AB'}
rules_reproduce = all(v_old[k] == DOCUMENTED[k] for k in v_old) and all(vm_old[v][0] == DOCUMENTED[v] for v in 'AB')
r1 = []
for po, pn in zip(old['across_primary'], new['across_primary']):
    assert key(po) == key(pn)
    for short, k in R1_COLS: r1.append(dict(pair=lab(pn), predictor=short, before=med(po, N, k), now=med(pn, N, k), diff=round(med(pn, N, k) - med(po, N, k), 4)))
R1 = all(abs(x['diff']) < 0.01 for x in r1); r1_max = max(r1, key=lambda x: abs(x['diff']))
R2 = v_old == v_new and all(vm_old[v][0] == vm_new[v][0] for v in 'AB')
all_moves = []
for sec in ('across_primary', 'across_secondary', 'within_animal'):
    for po, pn in zip(old[sec], new[sec]):
        for st in (N, K):
            for k in po[st]:
                if 'median' in po[st][k] and po[st][k]['median'] is not None and pn[st][k]['median'] is not None:
                    all_moves.append((abs(pn[st][k]['median'] - po[st][k]['median']), lab(pn), st, k, po[st][k]['median'], pn[st][k]['median']))
big = max(all_moves)
lib_old, lib_new = J(OLD / 'library.json'), J(NEW / 'library.json')
same_library = lib_old['mixtures'] == lib_new['mixtures'] and lib_old['channels'] == lib_new['channels']
meta_new = {s: J(NEW / f'meta_male_{s}.json') for s in SIDES}; meta_old = {s: J(OLD / f'meta_male_{s}.json') for s in SIDES}
ch_pilot, ch_mix = spike_changes(OLD, NEW, 'pilot'), spike_changes(OLD, NEW, 'mix')
ch_mm = {v: spike_changes(Path(f'{OLD}_mismatch_{v}'), Path(f'{NEW}_mismatch_{v}'), 'mix') for v in 'AB'}
gpu_chk = {d: {s: J(CHK / d / f'check_counts_male_{s}.json') for s in SIDES} for d in ('main', 'mismatch_A', 'mismatch_B')} if CHK.exists() else None
rean = numeric_diff(old, J(REAN / 'results.json')) if (REAN / 'results.json').exists() else None
expl_old, expl_new = J(OLD / 'exploratory.json'), J(ARCH / 'crossanimal_official' / 'exploratory.json')
guard_frac = {v: {s: ch_mm[v][s]['ignited_now'] / ch_mm[v][s]['stimuli'] for s in SIDES} for v in 'AB'}

summary = dict(plan='docs/analysis_plan_official_rerun.md', R1=R1, R1_largest=r1_max, R1_all=r1, R2=R2,
               verdicts=dict(before=v_old, now=v_new, mismatch_before={v: vm_old[v][0] for v in 'AB'}, mismatch_now={v: vm_new[v][0] for v in 'AB'},
                             documented=DOCUMENTED, coded_rules_reproduce_documented_verdicts=rules_reproduce),
               calibration=dict(before=old['male_w_scale'], now=new['male_w_scale']), same_library=same_library,
               dropped=dict(before=lib_old['dropped_ignition'], now=lib_new['dropped_ignition']),
               largest_median_change_anywhere=dict(abs_diff=round(big[0], 4), pair=big[1], set=big[2], predictor=big[3], before=big[4], now=big[5]),
               spike_changes=dict(pilot=ch_pilot, mixtures=ch_mix, mismatch=ch_mm),
               gpu_runner_vs_numpy_on_prebuilt={d: {s: dict(compared=c['compared'], differing=len(c['differing'])) for s, c in x.items()} for d, x in gpu_chk.items()} if gpu_chk else None,
               reanalysis_of_prebuilt_study=dict(largest_abs_difference=rean[0], non_numeric_differences=rean[1]) if rean else None)
json.dump(summary, open(NEW / 'rerun_summary.json', 'w'), indent=1)

# ---- write -------------------------------------------------------------------------------------------------------
cn, co = meta_new['left']['connectome'], meta_old['left']['connectome']
L = []; w = L.append
w('# Rerun of the two-animal study from the official male CNS files: results\n')
w(f"Plan: `docs/analysis_plan_official_rerun.md` (frozen before any simulation on the official rebuild). This document is written by "
  f"`scripts/xa_official_report.py` from the result files in `results/crossanimal_official*/` and `results/crossanimal*/`; "
  f"the verdicts and the summary numbers are also in `results/crossanimal_official/rerun_summary.json`.\n")
w(f"**Outcome. R1 {held(R1).lower()}: the largest change among the 16 medians of the primary new-channel table is {abs(r1_max['diff']):.4f} "
  f"({r1_max['pair']}, {r1_max['predictor']}: {r1_max['before']:.4f} before, {r1_max['now']:.4f} now; limit 0.01). "
  f"R2 {held(R2).lower()}: the verdicts on P1 to P5 and M1 to M3 are {'unchanged' if R2 else 'NOT all unchanged (see the verdict tables)'}.** "
  f"From here on the official-file numbers are the ones to report; the prebuilt-based numbers in `docs/crossanimal_results.md` and "
  f"`docs/mismatch_results.md` are superseded.\n")
if not (R1 and R2):
    w('**A prediction of the rerun plan failed. As fixed in the plan, the claim is to be re-examined before any further experiment builds on it.**\n')

w('## What was run\n')
w(f"- Male brain from the official flat files (`Brain.malecns_official`): {cn['n_neurons']:,} neurons, {cn['n_connections']:,} connections, {cn['n_synapses']:,} synapses. "
  f"Used before (`Brain.malecns_prebuilt`): {co['n_neurons']:,} neurons, {co['n_connections']:,} connections, {co['n_synapses']:,} synapses.")
w(f"- Calibration scalar, same wiring-only rule: **{new['male_w_scale']:.4f}** (before: {old['male_w_scale']:.4f}; unrounded {new['male_w_scale']!r} and {old['male_w_scale']!r}; "
  f"{new['calibration']['n_types']} types now, {old['calibration']['n_types']} before).")
w(f"- Pilot rule, unchanged. Dropped now: {lib_new['dropped_ignition']}. Dropped before: {lib_old['dropped_ignition']}. "
  + ('The library is identical, so it was copied and the FlyWire runs were reused.' if same_library else '**The library differs: a new library was built with the same seed and all four instances were rerun.**'))
w(f"- Runner for all male simulations here: the GPU runner (`scripts/gpu_run.py`, {meta_new['left']['device_name']}, torch {meta_new['left']['torch']}, delivery `{meta_new['left']['delivery']}`, "
  f"batch {meta_new['left']['batch']}). The prebuilt-based results were made with the NumPy runner.")
w(f"- Ignition guard in the main study, stimuli tripped (male left, male right): now {new['instances']['male_left']['n_ignited']}, {new['instances']['male_right']['n_ignited']}; "
  f"before {old['instances']['male_left']['n_ignited']}, {old['instances']['male_right']['n_ignited']}. "
  f"Total spikes (male left, male right): now {new['instances']['male_left']['total_spikes']:,}, {new['instances']['male_right']['total_spikes']:,}; "
  f"before {old['instances']['male_left']['total_spikes']:,}, {old['instances']['male_right']['total_spikes']:,}.")
w(f"- Eligible cell types: {new['n_types_eligible']} now, {old['n_types_eligible']} before.\n")

w('## Checks that make the comparison mean something\n')
if gpu_chk:
    tot = sum(c['compared'] for x in gpu_chk.values() for c in x.values()); nd = sum(len(c['differing']) for x in gpu_chk.values() for c in x.values())
    w(f"- **Runner.** The GPU runner was run on the *prebuilt* male brain over the whole library and compared, stimulus by stimulus, with the NumPy results in the repository "
      f"(`results/gpu_check_prebuilt/`): " + '; '.join(f"{d.replace('_', ' ')} {x['left']['compared']} + {x['right']['compared']} stimuli compared, {len(x['left']['differing']) + len(x['right']['differing'])} differ" for d, x in gpu_chk.items())
      + f". In total {tot} compared, {nd} differ. " + ('So a difference between the old and the new spike counts below comes from the connectome, not from the change of runner.' if nd == 0 else '**The runners do not agree everywhere; read the spike-level comparison below with that in mind.**')
      + ' Stimuli that trip the guard in either run are compared only for whether they trip it.')
if rean:
    w(f"- **Analysis.** `xa_analyze.py` rerun on this machine on the prebuilt-based files reproduces the `results.json` in the repository: largest absolute difference over all numbers "
      f"{rean[0]:.2g}" + ('' if not rean[1] else f'; non-numeric differences at {rean[1]}') + ' (`results/crossanimal_prebuilt_reanalysis/results.json`).')
w(f"- **Verdict rules.** The rules coded in this script give, on the prebuilt-based result files, {'the same verdicts as' if rules_reproduce else '**different verdicts from**'} the earlier documents "
  f"(P1 to P5 held; M1 held in both variants; M2 failed in A and held in B; M3 held in A and failed in B).\n")

w('## How many stimuli changed at the level of spikes\n')
w('A stimulus counts as changed if the spike count of any neuron in any trial differs. Only stimuli that trip the guard in neither run are compared.\n')
rows = []
for name, ch in (('pilot (26 single channels)', ch_pilot), ('main study', ch_mix), ('mismatch A', ch_mm['A']), ('mismatch B', ch_mm['B'])):
    for s in SIDES:
        c = ch[s]; rows.append([name, f'male {s}', c['stimuli'], f"{c['ignited_before']} / {c['ignited_now']}", c['ignition_status_changed'], c['compared'], f"**{c['changed_at_all']}**",
                                f"{c['spikes_before']:,}", f"{c['spikes_now']:,}", f"{c['spikes_moved']:,}", c['neurons_with_a_changed_count'], c['largest_count_change']])
w(table(['run', 'instance', 'stimuli', 'guard tripped before / now', 'guard status changed', 'compared', 'changed at all', 'spikes before', 'spikes now', 'sum of absolute count changes', 'neurons with a changed count', 'largest change of one count'], rows) + '\n')

why_p = NEW / 'corrected_connections_activity.json'
if why_p.exists():
    y = J(why_p); rr = y['runs']
    w('### Why none (exploratory,`scripts/xa_official_why.py`, written after the result above was seen)\n')
    w(f"The {y['connections']} corrected connections run from {y['presynaptic_neurons']} presynaptic neurons onto {y['postsynaptic_neurons']} postsynaptic neurons "
      f"(postsynaptic superclasses: {', '.join(f'{k} {v}' for k, v in sorted(y['postsynaptic_superclass'].items(), key=lambda kv: -kv[1]))}). "
      'Whether they can matter for these stimuli depends on whether those neurons are active. Spikes are summed over all stimuli and trials of a run, ignited stimuli included:\n')
    w(table(['run', 'presynaptic neurons that fire', 'their spikes', 'corrected connections with a firing presynaptic neuron', 'postsynaptic neurons that fire', 'their spikes', 'all spikes in the run'],
            [[k, f"{v['presynaptic_neurons_that_fire']} of {y['presynaptic_neurons']}", f"{v['their_spikes']:,}", f"{v['connections_with_a_firing_presynaptic_neuron']} of {y['connections']}",
              f"{v['postsynaptic_neurons_that_fire']} of {y['postsynaptic_neurons']}", f"{v['their_spikes_post']:,}", f"{v['all_spikes']:,}"] for k, v in rr.items()]) + '\n')
    ac = y.get('main_study_connections_with_a_firing_presynaptic_neuron', [])
    if ac:
        on_driven = sum(c['post_is_a_stimulated_sensory_type'] for c in ac); step = max(abs(c['official'] - c['used_so_far']) for c in ac)
        pm = meta_new['left']['params']; mv = lambda x: f'{1e3 * x:.2f} mV'
        w(f"In the main study {len(ac)} corrected connections have a presynaptic neuron that fires. {on_driven} of the {len(ac)} end on a neuron of a stimulated sensory type "
          f"({', '.join(sorted({c['post_type'] for c in ac}))}); the largest correction among them is {step} synapse(s), which is {mv(step * pm['w_syn'] * meta_new['left']['w_scale'])} of synaptic input, "
          f"against the {mv(pm['w_syn'] * pm['f_poi'])} that each input event adds to a stimulated neuron. "
          + ('When such a neuron is stimulated its spikes are set by the input events; when it is not, it is silent in these runs (see the table) and one synapse more does not bring it to threshold. '
             'All other corrected connections have silent presynaptic neurons. That is why no spike moved; '
             'it is a statement about these 25 touch and taste channels, not about the male connectome in general (most corrected connections are in the optic lobe and would matter for visual stimuli).\n'
             if on_driven == len(ac) else '**Not all of them end on stimulated neurons, so this does not by itself explain the unchanged spike counts.**\n'))
        w(table(['presynaptic type', 'postsynaptic type', 'postsynaptic superclass', 'synapses: official / used before', 'presynaptic spikes (left, right)', 'postsynaptic spikes (left, right)'],
                [[c['pre_type'], c['post_type'], c['post_superclass'], f"{c['official']} / {c['used_so_far']}", f"{c.get('pre_spikes_left', 0):,}, {c.get('pre_spikes_right', 0):,}", f"{c.get('post_spikes_left', 0):,}, {c.get('post_spikes_right', 0):,}"] for c in ac]) + '\n')
w('## R1: the primary new-channel table, before and now\n')
rows = []
for pn in new['across_primary']:
    x = {e['predictor']: e for e in r1 if e['pair'] == lab(pn)}
    rows.append([lab(pn)] + [f"{x[s]['before']:.4f} / {x[s]['now']:.4f} ({x[s]['diff']:+.4f})" for s, _ in R1_COLS])
w(table(['source -> target'] + [f'{s}: before / now (change)' for s, _ in R1_COLS], rows))
w(f"\nLargest change of any median in any pair, predictor and stimulus set of the main study: {big[0]:.4f} ({big[1]}, {big[2].replace('_', ' ')}, `{big[3]}`: {big[4]:.4f} before, {big[5]:.4f} now).\n")

w('## New channels (no channel of the test stimulus was ever used in fitting)\n')
w('Official files (reported from now on):\n'); w(t_new(new)); w('\nPrebuilt-based (superseded):\n'); w(t_new(old) + '\n')
w('## Known channels (reserved mixtures of channels used in fitting)\n')
w('Official files:\n'); w(t_known(new)); w('\nPrebuilt-based (superseded):\n'); w(t_known(old) + '\n')
w('## Controls and secondary predictors (new channels, across animals, primary pairs)\n')
w('Official files:\n'); w(t_controls(new)); w('\nPrebuilt-based (superseded):\n'); w(t_controls(old) + '\n')

w('## R2: verdicts, by the same coded rules on both sets of files\n')
desc = dict(P1='r0 across animals below r0 within either animal', P2='best learned rung gains less than half on new channels of what it gains on known ones',
            P3='W-diff beats r0 and the best learned rung in all four primary directions', P4='same wiring returns r0 within 0.01; permuted types fall below r0', P5='W-diff beats r0 within the male, both directions',
            M1='W-diff beats r0 in all four primary directions', M2='W-diff lower than in the matched study in most directions', M3='ridge on known channels above 0.9 in all four primary directions')
rows = [[k, desc[k], held(v_old[k]), held(v_new[k])] for k in v_old]
for v in 'AB':
    rows += [[f'{k}, variant {v}', desc[k] + (f' (lower in {vm_old[v][1]} of 4 before, {vm_new[v][1]} of 4 now)' if k == 'M2' else ''), held(vm_old[v][0][k]), held(vm_new[v][0][k])] for k in ('M1', 'M2', 'M3')]
w(table(['prediction', 'rule', 'prebuilt-based', 'official files'], rows) + '\n')

w('## Model-mismatch test (`docs/analysis_plan_mismatch.md`) on the official male brain\n')
w('The matched study each variant is compared with is the main study on the same male brain (official for the first table, prebuilt for the second).\n')
w('Official files:\n'); w(table(MM_HEAD, t_mismatch(mm_new['A'], new, 'A: threshold gap +25 %') + t_mismatch(mm_new['B'], new, 'B: weight x1.25, membrane 16 ms')))
w('\nPrebuilt-based (superseded):\n'); w(table(MM_HEAD, t_mismatch(mm_old['A'], old, 'A: threshold gap +25 %') + t_mismatch(mm_old['B'], old, 'B: weight x1.25, membrane 16 ms')))
w('\nIgnition guard in the variants, stimuli tripped of 180 (male left, male right): ' + '; '.join(f"variant {v}: now {ch_mm[v]['left']['ignited_now']}, {ch_mm[v]['right']['ignited_now']}, before {ch_mm[v]['left']['ignited_before']}, {ch_mm[v]['right']['ignited_before']}" for v in 'AB')
  + f". The rule in the mismatch plan (a variant with more than 25 % of the stimuli tripping the guard is not testable) was read per instance in `docs/mismatch_results.md`; per instance the largest share now is "
  f"{max(max(g.values()) for g in guard_frac.values()):.0%} (variant B).\n")

w('## Exploratory: size versus pattern (`scripts/xa_exploratory.py`, not part of any plan)\n')
w('Official files:\n'); w(t_expl(expl_new)); w('\nPrebuilt-based (superseded):\n'); w(t_expl(expl_old) + '\n')

w('## Additions to the plan and deviations from it\n')
w('- Added, not in the plan: the runner check and the analysis check described above. They change no planned number; they are there so that the before/now comparison isolates the connectome.')
w('- Plan step 1 says the loader test should show that the official brain equals the prebuilt one except for the listed connections. The test (`tests/test_malecns_official.py`) also compares neuron ids, cell types, sides, the sensory flag and the superclass. '
  'The side rule (somaSide, else rootSide) is not stated in the official files or in the plan; it was found by matching the prebuilt labels and reproduces them for every annotated body.')
w('- `scripts/gpu_run.py` gained `--set` and `--w-mult` (the options `xa_run.py` already had) so that the mismatch variants could be run with the GPU runner. The plan allows either runner.')
w('- `scripts/xa_analyze.py` and `scripts/xa_exploratory.py` were run unchanged; data paths, the male source and the results folder are passed through environment variables read in `scripts/xa_common.py`.')
w('- Counts of ignited stimuli can differ between the two runners in what is stored for an ignited stimulus (the NumPy runner stops all trials of the stimulus, the GPU runner freezes the trial that ignited); such stimuli are excluded from the analysis by rule in both cases.')
w('- The first analysis job (19025) ran five analyses in parallel in 48 GB, one of them was killed for lack of memory, and the stage was run again with 200 GB (job 19028). Nothing else differed between the two attempts.')
w('- The section "Why none" is exploratory and was added after the result was seen.')
w('- No other deviations.')
Path('docs/official_rerun_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print(f"R1 {held(R1)} (largest change {abs(r1_max['diff']):.4f}) | R2 {held(R2)} | coded rules reproduce documented verdicts: {rules_reproduce}")
print('verdicts now:', v_new, {v: vm_new[v][0] for v in 'AB'})
print('calibration:', old['male_w_scale'], '->', new['male_w_scale'], '| same library:', same_library, '| changed stimuli (main):', {s: ch_mix[s]['changed_at_all'] for s in SIDES})
