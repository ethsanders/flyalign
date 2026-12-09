"""Stream A2: the parts of docs/analysis_plan_revision2_stats.md, as frozen there.  Called by scripts/r2s_analyze.py."""
import json, re
from pathlib import Path
import numpy as np

R = Path('results/revision2_stats')
DIRS = ('flywire_left__male_left', 'male_left__flywire_left', 'flywire_right__male_right', 'male_right__flywire_right')
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge')


def ps(w): return '/'.join(map(str, w))


def slim(r):
    """One retested comparison, without the vectors."""
    return dict(direction=None if r['direction'] is None else '__'.join(r['direction']), where=[ps(w) for w in r['where']], agg=r['agg'],
                original=dict(r['original'], holds=bool(r['original']['median'] is not None and r['original']['median'] > 0 and r['original']['p'] < 0.01)),
                reproduces=r.get('reproduces'), n_stimuli=r.get('n_stimuli'), median_stimuli=r.get('median_stimuli'), a=r.get('a'), b=r.get('b'),
                fold_medians=r.get('fold_medians'), folds_positive=r.get('folds_positive'), n_folds=r.get('n_folds'), keys=r.get('keys'), status=r['status'])


def pick(rows, stage, pat, primary_only=False, file=None):
    """Captured tests of a stage whose result path matches pat; one entry per distinct stimulus vector and direction (a
    vector the original analysis tested at two aggregations is retested once; the second original test is under 'also')."""
    out = {}
    for r in rows:
        if r['stage'] != stage or r['status'] != 'ok': continue
        p = [ps(w) for w in r['where']]
        if not any(re.search(pat, x) for x in p): continue
        if file and not any(x.startswith(file) for x in p): continue
        key = (tuple(r['direction'] or ()), r['_D'].tobytes())
        if key in out: out[key].setdefault('also', []).append(dict(where=p, agg=r['agg'], original=r['original']))
        else: out[key] = slim(r)
    return list(out.values())


def summary(items):
    """Directions (cases) holding: as originally tested (each original aggregation) and at channel level (a), (b)."""
    orig = [e['original']['holds'] for e in items] + [bool(x['original']['median'] is not None and x['original']['median'] > 0 and x['original']['p'] < 0.01) for e in items for x in e.get('also', [])]
    return dict(n_cases=len(items), original_tests_holding=f"{sum(orig)} of {len(orig)}",
                a_holding=sum(bool(e['a'] and e['a']['holds']) for e in items), b_holding=sum(bool(e['b'] and e['b']['holds']) for e in items),
                a_untestable=sum(bool(e['a'] and not e['a'].get('testable', True)) for e in items),
                folds_all_positive=sum(1 for e in items if e['folds_positive'] == e['n_folds']))


# ------------------------------------------------------------------------------------------------ part 1
SPEC = [   # id, statement, stage, path regex, file prefix (optional)
    ('T2', 'transfer loss (R1a; threshold 0.03 on the channel median)', 'revision', r'tests/transfer loss', None),
    ('T3', 'reduction, target wiring minus source wiring (R1b)', 'revision', r'tests/R1b', None),
    ('T4', 'reduction minus linear (R2)', 'revision', r'tests/R2', None),
    ('T5a', 'W-diff minus no correction', 'revision', r'tests/W_diff - r0', None),
    ('T5b', 'W-diff minus best learned map (main study set)', 'revision', r'tests/W_diff - best learned', None),
    ('T6', 'widened-grid learners: W-diff minus best learned map and minus each map', 'learners', r'sizes/', None),
    ('T7', 'first learner study: W-diff minus each learner; learner minus no correction', 'baselines', r'.', None),
    ('T8', 'controls K0, K1a, K1b, K2 (and K3, descriptive)', 'controls', r'comparisons/', 'results/controls'),
    ('T9', 'shuffles (every level and seed)', 'shuffle', r'.', None),
    ('T10', 'coarse corrections', 'coarse', r'.', None),
    ('T11', 'matching confidence', 'matching', r'.', None),
    ('T12', 'units without direct input (K4)', 'controls', r'K4_', 'results/controls'),
    ('T13', 'change score', 'change', r'tests/', None),
    ('T14', 'non-sensory channels: controls, change and main analysis', 'central', r'.', None),
    ('T15', 'v630 against v783', 'recon', r'.', None),
    ('T16', 'synapse detector', 'syndet', r'.', None),
    ('T17', 'edge split', 'edgesplit', r'.', None),
    ('T18', 'calibration sweep', 'calib', r'.', None),
    ('T19', 'model classes', 'modelclass', r'across_primary/\d+/new_channels/(W_diff|W_diff_vs_best_learned)$', None),
    ('T20a', 'mismatched model A', 'mismatchA', r'across_primary/\d+/new_channels/(W_diff|W_diff_vs_best_learned)$', None),
    ('T20b', 'mismatched model B', 'mismatchB', r'across_primary/\d+/new_channels/(W_diff|W_diff_vs_best_learned)$', None),
    ('T21', 'five further libraries', 'replib', r'(across_primary/\d+/new_channels/(W_diff|W_diff_vs_best_learned)$|comparisons/)', None),
    ('T22', 'metrics', 'metrics', r'.', None),
    ('T23', 'main study P3, new channels', 'main', r'across_primary/\d+/(new_channels/(W_diff|W_diff_vs_best_learned)$|channel_level)', None),
    ('T24', 'BANC T1, T2 (post hoc grouping)', 'banc', r'across_primary/\d+/(new_channels/(W_diff|W_diff_vs_best_learned)$|channel_level)', None),
]


def group_label(e, pat='.'):
    """A short label of what a retested vector compares: its result path (the one matching pat), with directions, pairs,
    seeds and other indices replaced by '*', so that one label collects every case of one comparison."""
    ws = [w for w in e['where'] if re.search(pat, w)] or e['where'] or ['?']; w = ws[0]
    w = re.sub(r'^results/', '', w); w = re.sub(r'/\d+(?=/|$)', '/*', w)
    w = re.sub(r'(pair|results)_[A-Za-z0-9]+_(left|right)__[A-Za-z0-9]+_(left|right)', lambda m: m.group(1) + '_*', w); w = re.sub(r'results_[a-z]+__[a-z]+', 'results_*', w)
    w = re.sub(r'/(sets|channels|channel_level|channel_sets)$', '', w)
    return w


def part1(rows):
    out = {}
    for tid, text, stage, pat, file in SPEC:
        items = pick(rows, stage, pat, primary_only=False, file=file)
        groups = {}
        for e in items: groups.setdefault(group_label(e, pat), []).append(e)
        out[tid] = dict(statement=text, stage=stage, n_vectors=len(items),
                        groups={g: dict(summary=summary(v), cases=v) for g, v in sorted(groups.items())})
    return out


def xstim_tests(Lib, full_test):
    xs = R / 'explicit_xstim.json'
    if not xs.exists(): return None
    X = json.load(open(xs)); L = Lib(json.load(open(X['library']))['mixtures']); res = []
    for t in X['tests']:
        D = np.full(L.n, np.nan); D[np.array(t['idx'], int)] = t['d']; ft = full_test(D, L)
        res.append(dict(pair=t['pair'], outcome=t['outcome'], cond=t['cond'], original=dict(median=t['median'], p=t['p'], holds=bool(t['median'] > 0 and t['p'] < 0.01)), **ft))
    return res


# ------------------------------------------------------------------------------------------------ part 2
def part2(rows):
    out = {}
    A1 = pick(rows, 'change', r'tests/W_diff_vs_S_forward') + pick(rows, 'central', r'change.*tests/W_diff_vs_S_forward')
    ch = {(r['source'], r['target']): r['change_medians'] for r in json.load(open('results/change/results.json'))['across_primary']}
    out['A1_change_score_W_diff_minus_reduction'] = dict(cases=A1, change_medians={f'{s}__{t}': dict(W_diff=v['W_diff'], reduction=v['S_forward']) for (s, t), v in ch.items()},
                                                         summary=summary(A1))
    A2 = pick(rows, 'revision', r'tests/W_diff - S_forward'); out['A2_W_diff_minus_reduction'] = dict(cases=A2, summary=summary(A2))
    A3 = pick(rows, 'syndet', r'secondary'); out['A3_syndet_uncalibrated'] = dict(cases=A3, summary=summary(A3))
    P = json.load(open('results/pacheco/results.json'))
    out['A4_pacheco'] = dict(source='results/pacheco/results.json', V1=P['tests']['V1'], V1_verdict=P['verdicts']['V1'], anatomy_alone=P['tests']['anatomy_alone'], model_P1=P['tests']['P1'])
    return out


# ------------------------------------------------------------------------------------------------ explicit vectors
def load_explicit(fn):
    z = np.load(fn, allow_pickle=False); info = json.loads(str(z['info'])); return z, info


def med(v, ceil=None):
    g = np.isfinite(v) if ceil is None else np.isfinite(v) & np.isfinite(ceil) & (ceil > 0)
    return round(float(np.median(v[g])), 4) if g.any() else None


def part3(full_test, chan_test, Lib):
    out = {}; X3 = {}
    for i, pair in enumerate(('flywire__male', 'flywire__banc', 'male__banc')):
        fn = R / f'explicit_banc_{i}.npz'
        if not fn.exists(): out[pair] = 'missing'; continue
        z, info = load_explicit(fn); L = Lib(info['mixtures']); ref = json.load(open(f'results/threeanimal2_sensory/results_{pair}.json'))
        refm = {(r['source'], r['target']): r['new_channels'] for r in ref['across_primary']}; dirs = []
        for p in info['pairs']:
            if p['source'].split('_')[-1] != p['target'].split('_')[-1]: continue
            tag = f"{p['source']}__{p['target']}"; g = lambda k: z[f'{tag}/{k}']; ok = g('ok'); ceil = g('ceiling_target')
            S = {k.split('/', 1)[1]: np.where(ok, g(k), np.nan) for k in [f'score/{x}' for x in ('r0_anatomical', 'W_diff', 'S_forward', 'S_within_target', 'S_source_wiring_on_target') + tuple(info['learned'])]}
            m = {k: med(v, ceil) for k, v in S.items()}; m['S_within_source'] = med(np.where(ok, g('score/S_within_source'), np.nan), g('ceiling_source'))
            best = max(info['learned'], key=lambda k: m[k] if m[k] is not None else -9)
            good = ok & np.isfinite(ceil) & (ceil > 0)
            loss = np.where(good, S['S_within_target'] - S['S_forward'], np.nan)
            r1b = full_test(S['S_forward'] - S['S_source_wiring_on_target'], L)
            rr = refm[(p['source'], p['target'])]
            dirs.append(dict(direction=tag, n_units=p['n_units'], n_stimuli=int(ok.sum()), medians=m, best_learned=best,
                             reproduces=dict(r0=[m['r0_anatomical'], rr['r0_anatomical']['median']], W_diff=[m['W_diff'], rr['W_diff']['median']],
                                             holds=bool(abs(m['r0_anatomical'] - rr['r0_anatomical']['median']) < 1e-4 and abs(m['W_diff'] - rr['W_diff']['median']) < 1e-4)),
                             transfer_loss=dict(median=med(loss), channel=full_test(loss, L), B_R1a_holds=bool(med(loss) is not None and med(loss) < 0.03)),
                             B_R1b=r1b, across_minus_r0=full_test(S['S_forward'] - S['r0_anatomical'], L), across_minus_best_learned=full_test(S['S_forward'] - S[best], L),
                             across_minus_W_diff=full_test(S['S_forward'] - S['W_diff'], L)))
        out[pair] = dict(directions=dirs, B_R1a=all(d['transfer_loss']['B_R1a_holds'] for d in dirs), B_R1b=all(d['B_R1b']['a']['holds'] for d in dirs),
                         B_R1b_count=sum(d['B_R1b']['a']['holds'] for d in dirs), B_R1a_count=sum(d['transfer_loss']['B_R1a_holds'] for d in dirs),
                         reproduces=all(d['reproduces']['holds'] for d in dirs))
    return out


def part4(rows, full_test, Lib):
    fn = R / 'explicit_main.npz'
    if not fn.exists(): return dict(missing=True)
    z, info = load_explicit(fn); L = Lib(info['mixtures']); rv = {f"{r['source']}__{r['target']}": r for r in json.load(open('results/revision/results.json'))['directions']}
    hops, lm, val = {}, {}, {}
    learners = {f"{d['source']}__{d['target']}": d for d in (json.load(open(f)) for f in sorted(Path('results/learners').glob('pair_*.json')))}
    for p in info['pairs']:
        tag = f"{p['source']}__{p['target']}"; g = lambda k: z[f'{tag}/{k}']; ok = g('ok'); ceil = g('ceiling_target')
        S = {k: np.where(ok, g(f'score/{k}'), np.nan) for k in ('r0_anatomical', 'W_diff', 'S_forward', 'S_within_target', 'S_source_wiring_on_target') + LEARNED}
        m = {k: med(v, ceil) for k, v in S.items()}
        val[tag] = dict(here=m, revision={k: rv[tag]['medians'][k] for k in m}, holds=bool(all(abs(m[k] - rv[tag]['medians'][k]) < 1e-4 for k in m)))
        # ---- hops
        h2 = g('hop/ge2'); h2f = g('hop/ge2_finite'); nact = g('hop/n_active')
        H = dict(n_stimuli_ge2=int(np.isfinite(h2[0]).sum()), n_stimuli_ge2_finite=int(np.isfinite(h2f[0]).sum()),
                 medians_ge2={k: med(h2[j]) for j, k in enumerate(('r0_anatomical', 'W_diff', 'S_forward'))},
                 medians_ge2_finite={k: med(h2f[j]) for j, k in enumerate(('r0_anatomical', 'W_diff', 'S_forward'))},
                 H1_reduction_minus_r0=full_test(h2[2] - h2[0], L), H2_W_diff_minus_r0=full_test(h2[1] - h2[0], L),
                 secondary_finite=dict(reduction_minus_r0=full_test(h2f[2] - h2f[0], L), W_diff_minus_r0=full_test(h2f[1] - h2f[0], L)),
                 share_ss_hop1_median=med(g('hop/share_ss_hop1')), share_cov_hop1_reduction_median=med(g('hop/share_cov_hop1_S')), share_cov_hop1_W_diff_median=med(g('hop/share_cov_hop1_W')),
                 stimuli_with_10_active_at_ge4=int((g('hop/n_active_ge4')[ok] >= 10).sum()), median_units_at_ge4=float(np.median(g('hop/n_ge4')[ok & np.isfinite(S['W_diff'])])),
                 median_active_units_per_stimulus=float(np.median(nact[ok & np.isfinite(S['W_diff'])])), n_units=p['n_units'],
                 median_active_ge2=float(np.median(g('hop/n_active_ge2')[ok & np.isfinite(S['W_diff'])])))
        hops[tag] = H
        # ---- learned-map definitions
        best_i = max(LEARNED, key=lambda k: m[k] if m[k] is not None else -9)
        Lb = learners[tag]['sizes']['x1']['best_learned']; best_ii, med_ii = Lb['name'], Lb['test_median']
        cap = [r for r in rows if r['stage'] == 'learners' and r['status'] == 'ok' and r['direction'] and '__'.join(r['direction']) == tag
               and any(re.search(r'sizes/x1/best_learned$', ps(w)) for w in r['where'])]
        defs = {}
        for name, bname, bmed, Dw in (('i_main_study_set', best_i, m[best_i], S['W_diff'] - S[best_i]),
                                       ('ii_widened_grid_study', best_ii, med_ii, cap[0]['_D'][:L.n] if cap else None)):
            if Dw is None: defs[name] = dict(best=bname, missing='capture'); continue
            Dr = Dw - (S['W_diff'] - S['S_forward'])
            defs[name] = dict(best=bname, best_median=bmed, is_global_gain=bname.startswith('r1_global_gain'),
                              W_diff=dict(difference_of_medians=round(m['W_diff'] - bmed, 4), test=full_test(Dw, L)),
                              reduction=dict(difference_of_medians=round(m['S_forward'] - bmed, 4), test=full_test(Dr, L)))
        u = 'i_main_study_set' if m[best_i] >= med_ii else 'ii_widened_grid_study'
        defs['iii_union'] = dict(defs[u], chosen_from=u)
        lm[tag] = defs
    mc = {}
    for c in ('het', 'het_indep', 'cond', 'rate'):
        f = Path(f'results/modelclass_{c}/results.json')
        if f.exists():
            d = json.load(open(f)); mc[c] = {f"{r['source']}__{r['target']}": r['new_channels']['W_diff_vs_best_learned']['best_learned'] for r in d['across_primary']}
    return dict(validity_explicit_main=val, hops=hops, H1=sum(h['H1_reduction_minus_r0']['a']['holds'] for h in hops.values()),
                H2=sum(h['H2_W_diff_minus_r0']['a']['holds'] for h in hops.values()), learned_map_definitions=lm, modelclass_best_learned=mc,
                modelclass_best_is_global_gain=f"{sum(v == 'r1_global_gain' for d in mc.values() for v in d.values())} of {sum(len(d) for d in mc.values())}")


# ------------------------------------------------------------------------------------------------ part 5 (figure 2 data)
def cluster_ci(v, ceil, L, seed=20261208, nb=10000):
    """95 % channel-cluster bootstrap interval of the median over stimuli: channels resampled with replacement; each drawn
    channel contributes the analysed stimuli that contain it (a stimulus enters once per drawn copy of each of its channels)."""
    g = np.isfinite(v) & np.isfinite(ceil) & (ceil > 0)
    members = [np.flatnonzero(g & (L.C[:, j] > 0)) for j in range(L.C.shape[1])]; members = [m for m in members if len(m)]
    rng = np.random.default_rng(seed); k = len(members); meds = np.empty(nb)
    for b in range(nb):
        idx = np.concatenate([members[j] for j in rng.integers(0, k, k)]); meds[b] = np.median(v[idx])
    return [round(float(q), 4) for q in np.quantile(meds, [0.025, 0.975])]


def part5(full_test, Lib):
    fn = R / 'explicit_main.npz'
    if not fn.exists(): return dict(missing=True)
    z, info = load_explicit(fn); L = Lib(info['mixtures']); out = {}
    for p in info['pairs']:
        tag = f"{p['source']}__{p['target']}"; g = lambda k: z[f'{tag}/{k}']; ok = g('ok'); ceil = g('ceiling_target')
        keys = ('r0_anatomical', 'W_diff', 'S_forward', 'S_within_target', 'S_source_wiring_on_target') + LEARNED
        S = {k: np.where(ok, g(f'score/{k}'), np.nan) for k in keys}
        best = max(LEARNED, key=lambda k: med(S[k], ceil) if med(S[k], ceil) is not None else -9)
        rows = {k: dict(median=med(S[k], ceil), ci95_channel_cluster=cluster_ci(S[k], ceil, L)) for k in keys}
        tests = dict(reduction_minus_r0=full_test(S['S_forward'] - S['r0_anatomical'], L), reduction_minus_best_learned=full_test(S['S_forward'] - S[best], L),
                     reduction_minus_W_diff=full_test(S['S_forward'] - S['W_diff'], L), W_diff_minus_r0=full_test(S['W_diff'] - S['r0_anatomical'], L),
                     W_diff_minus_best_learned=full_test(S['W_diff'] - S[best], L), within_target_minus_reduction=full_test(S['S_within_target'] - S['S_forward'], L),
                     reduction_minus_source_wiring=full_test(S['S_forward'] - S['S_source_wiring_on_target'], L))
        out[tag] = dict(rows=rows, best_learned=best, n_stimuli=int((ok & np.isfinite(ceil) & (ceil > 0)).sum()), n_channels=len(L.chans), tests=tests)
    return out


def all_parts(rows, full_test, chan_test, Lib):
    p1 = part1(rows); xs = xstim_tests(Lib, full_test)
    if xs is not None: p1['T25'] = dict(statement='stimulation X1 to X3 (vs no stimulation; wiring vs controls)', stage='xstim', cases=xs)
    return dict(part1=p1, part2=part2(rows), part3_banc=part3(full_test, chan_test, Lib), part4=part4(rows, full_test, Lib), part5_figure2=part5(full_test, Lib))
