"""Results document of docs/analysis_plan_learners.md (learned maps with widened grids and clipped predictions).
Reads <res>/pair_*.json only (standard library), applies the plan's rules, writes docs/learners_results.md and
<res>/summary.json.  On dry-run results it writes <res>/report_dry.md instead and says so at the top."""
import argparse, glob, json
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/learners'); ap.add_argument('--out', default=None); a = ap.parse_args()
RES = Path(a.res); R = [json.load(open(f)) for f in sorted(glob.glob(str(RES / 'pair_*.json')))]
if not R: raise SystemExit(f'no pair_*.json in {RES}')
dry = any(r.get('dry') for r in R); OUT = Path(a.out or (RES / 'report_dry.md' if dry else 'docs/learners_results.md'))
sizes = [s for s in ('x1', 'x4') if all(s in r['sizes'] for r in R)] or list(R[0]['sizes'])
BASE = dict(gain_cf='gain per unit, channel-fold tuning', ridge_cf='ridge, channel-fold tuning', reduced_rank='reduced-rank ridge', kernel_ridge='kernel ridge',
            mlp_robust='MLP (corrected preprocessing)', wired_ridge='wired ridge (hybrid)')
VAR = dict(frozen='frozen grid, not clipped (as before)', frozen_clipped='frozen grid, clipped', ext='widened grid, clipped')
FIX = dict(r0_anatomical='r0 (no correction)', r1_global_gain='r1 global gain', r2_gain_per_unit='r2 gain per unit (as in the main study)', r3_ridge_identity='r3 ridge (as in the main study)',
           r3_clipped='r3 ridge, clipped', W_diff='**W-diff**')
FROZEN = dict(gain_cf=dict(lam=[1e-2, 1e4]), ridge_cf=dict(lam=[1e-2, 1e4]), reduced_rank=dict(lam=[1e-1, 1e3], rank=[1, 16]), kernel_ridge=dict(lam=[1e-3, 1e1], width=[0.5, 4.0]),
              mlp_robust=dict(hidden=[64, 256], decay=[1e-3, 1e1]), wired_ridge=dict(lam=[1e-2, 1e4]))          # lowest and highest value of every frozen axis
ACT = ('gain_cf', 'ridge_cf', 'reduced_rank', 'kernel_ridge', 'mlp_robust'); HYB = 'wired_ridge'; LADDER = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'r3_clipped')
learners = [n for n in ACT + (HYB,) if all(n in r['learners'] for r in R)]
name = lambda k: FIX[k] if k in FIX else f"{BASE[k.split('__')[0]]}: {VAR[k.split('__')[1]]}"
nm = lambda s: s.replace('flywire', 'FlyWire').replace('_', ' ')
lab = lambda r: f"{nm(r['source'])} -> {nm(r['target'])}"
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'; s3 = lambda x: 'n/a' if x is None else f'{x:+.3f}'; fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'; g = lambda v: f'{v:g}'
cell = lambda e: 'n/a' if not e or e.get('median') is None else f"{e['median']:+.3f} (p = {fp(e['wilcoxon_p'])}; {e['n_better']} / {e['n_worse']} of {e['n_sets']}){'' if e['holds'] else ' **no**'}"
yn = lambda b: 'held' if b else 'DID NOT HOLD'
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
S = lambda r, s: r['sizes'][s]
rows_order = ['r0_anatomical'] + list(LADDER) + [f'{n}__{v}' for n in learners for v in VAR] + ['W_diff']

# ---- the plan's rules ----------------------------------------------------------------------------------------------------
valid = (not dry) and len(R) == 4 and all(r.get('reproduction', {}).get('holds') for r in R)
def best_holds(s): return s in sizes and all(S(r, s)['best_learned'] is not None and S(r, s)['best_learned']['holds'] for r in R)
L1, L2 = best_holds('x1'), best_holds('x4')
fr = [(S(r, s)['gain_as_fraction_of_W_diff_gain'][k], S(r, s)['gain_over_r0'][k]['median'], k, s, lab(r)) for r in R for s in sizes for k in S(r, s)['candidates']]
L3 = bool(fr) and all(x[0] is not None and x[0] < 0.25 for x in fr); fr_def = [x for x in fr if x[0] is not None]
top_frac = max(fr_def, key=lambda x: x[0]) if fr_def else None; top_gain = max(fr_def, key=lambda x: x[1]) if fr_def else None
sg = [(S(r, s)['stimulus_level'][k].get('median_gain'), k, s, lab(r)) for r in R for s in sizes for k in S(r, s)['candidates'] if S(r, s)['stimulus_level'][k].get('median_gain') is not None]
top_stim = max(sg, key=lambda x: x[0]) if sg else None
L4 = HYB in learners and all((S(r, s)['W_diff_minus'].get(f'{HYB}__ext') or {}).get('holds') for r in R for s in sizes)
fits = [(lab(r), s, f, n, rec) for r in R for s in sizes for f, sel in enumerate(S(r, s)['selection']) for n, rec in sel.items() if n != 'ladder']
caps = [(p, s, f, n, ax) for p, s, f, n, rec in fits for ax, st in rec['status'].items() if st == 'cap']
excluded = sorted({(k, s, lab(r), S(r, s)['n_defined'][k], S(r, s)['n_defined']['r0_anatomical']) for r in R for s in sizes for k in S(r, s)['excluded_undefined']})
summary = dict(dry=dry, reproduces_earlier_analyses=valid, L1=L1, L2=L2, L3=L3, L4=L4, search_settled=not caps, fits_ending_at_the_cap=[list(c) for c in caps],
               largest_gain_over_r0_channel_sets=None if not top_gain else dict(gain=top_gain[1], predictor=top_gain[2], size=top_gain[3], direction=top_gain[4]),
               largest_fraction_of_W_diff_gain=None if not top_frac else dict(fraction=top_frac[0], predictor=top_frac[2], size=top_frac[3], direction=top_frac[4]),
               largest_paired_median_gain_stimulus_level=None if not top_stim else dict(gain=top_stim[0], predictor=top_stim[1], size=top_stim[2], direction=top_stim[3]),
               best_learned={s: {lab(r): (S(r, s)['best_learned'] or {}).get('name') for r in R} for s in sizes})
json.dump(summary, open(RES / 'summary.json', 'w'), indent=1)

# ---- the document --------------------------------------------------------------------------------------------------------
L = ['# Learned maps with widened grids and clipped predictions: results\n']; w = L.append
if dry:
    w('**DRY RUN. Code test only: the target stimuli were shuffled, one fold and a subset of the learners were run. No number below is a result.**\n')
w(f"Plan: `docs/analysis_plan_learners.md` (frozen before any of this was computed). Written by `scripts/xa_learners_report.py` from `{RES.as_posix()}/`; the verdicts are also in `{RES.as_posix()}/summary.json`. "
  f"Analysis only, on the simulations of the official rerun and the additional fitting stimuli of the baselines study. Predictions are clipped to 0 to {R[0]['r_max_hz']:g} Hz; "
  f"a grid is widened while its edge still gains more than {R[0]['tol']:g} in the inner cross-validation, at most {R[0]['max_ext']} steps per side.\n")
w(f"Reproduction check (with the frozen grids and without clipping, the medians equal `results/baselines` at every size and `results/controls` at the current size, to four decimals): "
  f"**{'holds' if valid else 'not applicable to a dry run' if dry else 'DOES NOT HOLD; nothing below is to be relied on'}**.\n")
if not dry:
    w('**Outcome. ' + '; '.join(f'{k} {yn(v).lower()}' for k, v in (('L1', L1), ('L2', L2), ('L3', L3), ('L4', L4))) + '. '
      + ('Every search ended inside its grid, on a plateau or at a bound.' if not caps else f'{len(caps)} searches were still improving when the cap on widening was reached; the grids cannot be called exhausted (listed below).') + '**\n')
w('Every test is over distinct channel sets (stimuli that differ only in rates are averaged first). A comparison holds in a direction when the median over channel sets is positive and p < 0.01. '
  'Cells show: median difference (p; channel sets better / worse of all); **no** marks a direction where the comparison does not hold.\n')
w('## Verdicts\n')
bl = lambda s: '; '.join(f"{lab(r)}: {name(S(r, s)['best_learned']['name'])}" if S(r, s)['best_learned'] else f'{lab(r)}: none' for r in R) if s in sizes else 'not run'
cnt = lambda s: sum(bool(S(r, s)['best_learned'] and S(r, s)['best_learned']['holds']) for r in R) if s in sizes else 0
w(table(['', 'prediction', 'outcome'], [
    ['L1', 'current training size: W-diff beats the best learned map (any variant computed here), all four directions', f"**{yn(L1)}** ({cnt('x1')} of {len(R)}). Best learned map: {bl('x1')}"],
    ['L2', 'four times the paired data: the same', f"**{yn(L2)}** ({cnt('x4')} of {len(R)}). Best learned map: {bl('x4')}"],
    ['L3', "no activity-only learned map gains a quarter of what W-diff gains over no correction (median over channel sets), any direction, either size",
     f"**{yn(L3)}**" + ('' if not top_frac else f". Largest: {top_frac[0]:.2f} of W-diff's gain ({name(top_frac[2])}, {top_frac[3]}, {top_frac[4]})")],
    ['L4', 'W-diff beats the wired ridge (widened grid, clipped), all four directions, both sizes', f"**{yn(L4)}**" if HYB in learners else 'not run'],
]) + '\n')
if top_gain and top_stim:
    w(f"Size of the learned gain, for the claim's wording. Largest gain of any activity-only learned map over no correction: **{top_gain[1]:+.3f}** as the median over channel sets ({name(top_gain[2])}, {top_gain[3]}, {top_gain[4]}); "
      f"**{top_stim[0]:+.3f}** as the paired median over test stimuli ({name(top_stim[1])}, {top_stim[2]}, {top_stim[3]}), the quantity that was 0.019 with the frozen grids.\n")
if excluded:
    w('Left out of "best learned map" by the plan\'s rule (score defined on fewer than 90 % of the test stimuli on which r0 is defined): ' + '; '.join(f'{name(k)}, {s}, {p}: {n} of {n0}' for k, s, p, n, n0 in excluded) + '.\n')
for s in sizes:
    w(f"## {'Current training size' if s == 'x1' else 'Four times the paired data' if s == 'x4' else s} ({s}; fitting stimuli per fold {min(min(S(r, s)['n_fit']) for r in R)} to {max(max(S(r, s)['n_fit']) for r in R)})\n")
    w('Median pattern correlation with the target connectome over test stimuli (new channels):\n')
    w(table(['predictor'] + [f"{lab(r)} ({r['n_units']} units)" for r in R], [[name(k)] + [f3((S(r, s)['stimulus_level'].get(k) or {}).get('median')) for r in R] for k in rows_order if any(k in S(r, s)['stimulus_level'] for r in R)]) + '\n')
    w('W-diff against the best learned map:\n')
    w(table(['source -> target', 'channel sets', 'best learned map', 'its median', 'W-diff', 'W-diff minus it'],
            [[lab(r), S(r, s)['n_channel_sets']] + ([name(S(r, s)['best_learned']['name']), f3(S(r, s)['best_learned']['test_median']), f3(S(r, s)['stimulus_level']['W_diff']['median']), cell(S(r, s)['best_learned'])]
                                                     if S(r, s)['best_learned'] else ['none', 'n/a', f3(S(r, s)['stimulus_level']['W_diff']['median']), 'n/a']) for r in R]) + '\n')
    shown = [k for k in rows_order if k not in ('r0_anatomical',) and (k in LADDER or k == 'W_diff' or k.endswith('__ext')) and any(k in S(r, s)['gain_over_r0'] for r in R)]
    frac = lambda r, k: S(r, s)['gain_as_fraction_of_W_diff_gain'].get(k)
    w("Gain over no correction, median over channel sets (in brackets: as a fraction of W-diff's gain in that direction):\n")
    w(table(['predictor'] + [lab(r) for r in R], [[name(k)] + [s3((S(r, s)['gain_over_r0'].get(k) or {}).get('median')) + ('' if k == 'W_diff' or frac(r, k) is None else f' ({frac(r, k):.2f})') for r in R] for k in shown]) + '\n')
    w('W-diff minus each learned map with the widened grid (reported; the prediction is about the best one):\n')
    w(table(['predictor'] + [lab(r) for r in R], [[name(k)] + [cell(S(r, s)['W_diff_minus'].get(k)) for r in R] for k in shown if k != 'W_diff']) + '\n')
w('## Where the searches ended\n')
w(f'One search per learner, direction, size and test fold ({len(R)} directions, {len(sizes)} sizes, {len(R[0]["sizes"][sizes[0]]["selection"])} folds). "Edge of the frozen grid": the setting the frozen grid selects is its lowest or highest value on that axis.\n')
rows = []
for n in learners:
    recs = [rec for _, _, _, n_, rec in fits if n_ == n]
    for ax, (lo, hi) in FROZEN[n].items():
        st = [rec['status'][ax] for rec in recs]; sel = [rec['selected'][ax] for rec in recs]; fz = [rec['frozen'][ax] for rec in recs]
        rows.append([BASE[n], ax, len(recs), f"{sum(v == lo for v in fz)} lowest, {sum(v == hi for v in fz)} highest", f'{g(min(sel))} to {g(max(sel))}', sum(x != y for x, y in zip(sel, fz)),
                     st.count('interior'), st.count('plateau'), st.count('bound'), st.count('cap'), f"{max(rec['widened'][ax][0] for rec in recs)} down, {max(rec['widened'][ax][1] for rec in recs)} up"])
w(table(['learner', 'axis', 'searches', 'frozen choice at an edge of the frozen grid', 'selected values', 'selection moved', 'ended inside', 'on a plateau', 'at a bound', 'at the cap (still improving)', 'most steps widened'], rows) + '\n')
if caps:
    w('Searches still improving at the cap: ' + '; '.join(f'{BASE[n]} ({ax}), {s}, fold {f}, {p}' for p, s, f, n, ax in caps) + '.\n')
if not dry:
    w('## Reproduction in detail\n')
    w(table(['source -> target', 'medians compared with `results/baselines`', 'with `results/controls`', 'largest difference', 'frozen selections equal to the stored ones', 'MLP on CPU here against GPU there (medians)'],
            [[lab(r), len(r['reproduction']['baselines']), len(r['reproduction']['controls']),
              f"{max((abs(x['here'] - x['stored']) for x in r['reproduction']['baselines'] + r['reproduction']['controls'] if x['here'] is not None and x['stored'] is not None), default=float('nan')):.1g}",
              f"{r['reproduction']['frozen_selections_equal']} of {r['reproduction']['frozen_selections_compared']}",
              '; '.join(f"{x['size']}: {f3(x['here'])} / {f3(x['stored'])}" for x in r['reproduction']['mlp_robust_cpu_against_stored_gpu']) or 'n/a'] for r in R]) + '\n')
    w('The MLP is trained on CPU here and was trained on GPU in the baselines study; its medians are shown for comparison and are not part of the check.\n')
w('## Limits\n')
w('- One pair of connectomes, four simulated instances; the four directions are not independent. Touch and taste channels.')
w('- Six learners. Widening a grid shows that these learners were not held back by their grids; it does not show that no learned map could do better.')
w('- "Best learned map" is chosen by its test median, which favours the learned maps.')
w('- The upper clip is given to the learned maps only; W-diff is as in the main analysis (clipped at zero).')
w('\n## Deviations from the plan\n'); w('- None.')
OUT.write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({k: v for k, v in summary.items() if k in ('dry', 'reproduces_earlier_analyses', 'L1', 'L2', 'L3', 'L4', 'search_settled')}), '->', OUT.as_posix())
