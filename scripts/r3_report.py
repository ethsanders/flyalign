"""Writes docs/revision3_results.md from results/revision3/null_generic.json (engine G, part B), the change-score nulls
results/revision3/null_change_<pair>.json (engine C), results/revision2_stats/results.json (original and channel-level
verdicts) and the studies' own result files.  Plan: docs/analysis_plan_revision3.md.
  python scripts/r3_report.py"""
import json, re
from pathlib import Path
import numpy as np

G = json.load(open('results/revision3/null_generic.json')); R2 = json.load(open('results/revision2_stats/results.json'))
CH = {p: json.load(open(f'results/revision3/null_change_{p}.json')) for p in ('brain', 'central', 'vnc', 'hemibrain') if Path(f'results/revision3/null_change_{p}.json').exists()}
HB_ON_STUDY_PATH = Path('results/revision3/null_change_hemibrain_hb.json').exists()
if HB_ON_STUDY_PATH:    # scripts/r3_hb_change_null.py, on the hemibrain study's own code path, replaces the r3_change_null.py loader (unit set mismatch)
    CH['hemibrain'] = json.load(open('results/revision3/null_change_hemibrain_hb.json'))
J = lambda f: json.load(open(f)); ROWS = G['comparisons']; JOIN = G['part1_join']
BRAIN4 = ('flywire_left__male_left', 'flywire_right__male_right', 'male_left__flywire_left', 'male_right__flywire_right')
NAMES = {'flywire_left__male_left': 'FlyWire left -> male left', 'flywire_right__male_right': 'FlyWire right -> male right', 'male_left__flywire_left': 'male left -> FlyWire left',
         'male_right__flywire_right': 'male right -> FlyWire right', 'male_left__banc_left': 'male left -> BANC left', 'male_right__banc_right': 'male right -> BANC right',
         'banc_left__male_left': 'BANC left -> male left', 'banc_right__male_right': 'BANC right -> male right', 'flywire_left__hemibrain_right': 'FlyWire left -> hemibrain',
         'flywire_right__hemibrain_right': 'FlyWire right -> hemibrain', 'hemibrain_right__flywire_left': 'hemibrain -> FlyWire left', 'hemibrain_right__flywire_right': 'hemibrain -> FlyWire right'}
nm_ = lambda d: NAMES.get(d, (d or '-').replace('__', ' -> ').replace('_', ' '))
f3 = lambda x: '-' if x is None else f'{x:+.3f}'
fp = lambda p: '-' if p is None else (f'{p:.2g}' if p >= 1e-4 else f'{p:.0e}')


MERGED = []


def p1cases(T, rx, dirs=None, pick=None):
    """Revision-2 part-1 cases of prediction group T whose location matches rx, each with its join to engine G."""
    out, seen = [], set()
    for g in R2['part1'][T]['groups'].values():
        for c in g['cases']:
            mw = [w for w in c['where'] if re.search(rx, w)]
            if not mw: continue
            if dirs and c['direction'] not in dirs: continue
            if pick and not pick(c): continue
            key = f"{T}|{'|'.join(c['where'])}|{c['direction']}"
            if key in seen: continue
            seen.add(key); j = JOIN.get(key); r = ROWS[j['row']] if j else None
            m = re.search(r'--res (\S+)', (r or {}).get('argv') or '')
            if m and m.group(1).split('/')[1] in {w.split('/')[1] for w in mw} and not any(w.startswith(m.group(1) + '/') for w in mw):
                MERGED.append((T, c['direction'], mw, m.group(1))); continue   # case merged in revision-2 part 1 by equal statistics only
            out.append(dict(direction=c['direction'], where=c['where'], orig=bool(c['original']['holds']), a=None if not c['a'].get('testable', True) else bool(c['a']['holds']),
                            a_median=c['a'].get('median'), a_p=c['a'].get('wilcoxon_p'), null=r))
    return out


def native(stage, krx, dirs=None):
    out, seen = [], set()
    for r in ROWS:
        if r['stage'] != stage or r['agg'] != 'channel_all': continue
        k = r['keys'].get('k', '') if r['keys'] else ''
        if not re.search(krx, str(k)) or (dirs and r['direction'] not in dirs) or r['direction'] in seen: continue
        seen.add(r['direction']); out.append(dict(direction=r['direction'], orig=r['holds_channel_level'], a=r['holds_channel_level'], a_median=r['real_median'], a_p=r['wilcoxon_p'], null=r))
    return out


CH_BAD = {p for p in CH if p == 'hemibrain' and not CH[p]['validity']['reproduction_ok']}   # validity check 4 failed without a documented cause


def change(pair, comp):
    if pair not in CH or pair in CH_BAD: return []
    return [dict(direction=d['direction'], orig=None, a=d['comparisons'][comp]['holds_channel_level'], a_median=d['comparisons'][comp]['real_median'],
                 a_p=d['comparisons'][comp]['wilcoxon_p'], null=d['comparisons'][comp], engine='C') for d in CH[pair]['directions'] if comp in d['comparisons']]


def tost(pairname):
    return [e for e in G['equivalence'] if e['pair'] == pairname]


bl = J('results/baselines/summary.json'); B3best = {}
for d in bl['B3_detail']:
    k = d['pair'].replace('FlyWire', 'flywire').replace(' -> ', '__').replace(' ', '_'); B3best[k] = (d['best_at_x1'], d['best_at_largest'])
pick_best = lambda size: (lambda c: any(re.search(rf'new_channels/{size}/{B3best.get(c["direction"], ("?", "?"))[0 if size == "x1" else 1]}/W_diff_minus_this$', w) for w in c['where']))
rv, sh, co, ma, chg, hbv, vnv = J('results/revision/results.json')['verdict'], J('results/shuffle/results.json'), J('results/coarse/results.json'), J('results/matching/results.json')['verdict'], \
    J('results/change/results.json'), J('results/hemibrain/analysis/results.json')['verdict'], J('results/vnc/results.json')['verdict']
lr, cal, rep, mc = J('results/learners/summary.json'), J('results/calib/summary.json'), J('results/replib/summary.json'), J('results/modelclass_summary.json')
P4 = R2['part4']; P3 = R2['part3_banc']; HB4 = ('flywire_left__hemibrain_right', 'flywire_right__hemibrain_right', 'hemibrain_right__flywire_left', 'hemibrain_right__flywire_right')
NA = lambda why: dict(na=why)

# row, lines, prediction, plan id, original verdict (result file), how
SPEC = [
    ('M1', '117', 'the connectomes differ more than the two sides of either', 'revision T1', None, NA('not a paired test (different unit sets); not retested at channel level')),
    ('M2', '126', 'transfer loss below 0.03', 'revision R1a', rv['R1a'], dict(tost='brain', p1=('T2', r'transfer loss', BRAIN4), threshold=True)),
    ('M3', '133', 'reduction: target wiring beats source wiring', 'revision R1b', rv['R1b'], dict(p1=('T3', r'R1b', BRAIN4))),
    ('M4', '135', 'reduction beats its linear version', 'revision R2', rv['R2'], dict(p1=('T4', r'R2: S_forward - linear_2', BRAIN4))),
    ('M5', '139', 'W-diff beats no correction', 'revision (K0)', None, dict(p1=('T5a', r'tests/W_diff - r0/', BRAIN4))),
    ('M6a', '149', 'W-diff beats the best learned map, widened grids, 1x data', 'learners L1', lr['L1'], dict(p1=('T6', r'sizes/x1/best_learned$', BRAIN4))),
    ('M6b', '149', 'the same at 4x paired data', 'learners L2', lr['L2'], dict(p1=('T6', r'sizes/x4/best_learned$', BRAIN4))),
    ('M6c', '149', 'learned gain stays below a quarter of W-diff\'s', 'learners L3', lr['L3'], NA('ratio threshold')),
    ('M7a', '160', 'target wiring beats the source\'s other side', 'controls K1a', None, dict(p1=('T8', r'comparisons/K1a_true_vs_source_other_side$', BRAIN4))),
    ('M7b', '160', 'target wiring beats the restricted permutation', 'controls K1b', None, dict(p1=('T8', r'comparisons/K1b_true_vs_restricted_permutation$', BRAIN4))),
    ('M8a', '163', 'true wiring beats every shuffle (levels A, B, C, 20 seeds)', 'shuffle H1', sh['H1'], dict(p1=('T9', r'shuffles/([0-9]|[1-5][0-9])/true_minus_shuffled$', BRAIN4))),
    ('M8b', '163', 'shuffled (level C) keeps less than half the gain', 'shuffle H2', sh['H2'], NA('ratio threshold')),
    ('M9a', '171', 'full wiring beats each coarse correction', 'coarse G1', co['G1'], dict(p1=('T10', r'/true_minus_coarse(/sets)?$', BRAIN4))),
    ('M9b', '170', 'each coarse correction keeps less than half the gain', 'coarse G2', co['G2'], NA('ratio threshold')),
    ('M10a', '180', 'high-confidence units: W-diff beats no correction', 'matching MT1', ma['MT1'], dict(p1=('T11', r'/high/W_diff_vs_r0$', BRAIN4))),
    ('M10b', '180', 'high-confidence units: W-diff beats the best learned map', 'matching MT2', ma['MT2'], dict(p1=('T11', r'/high/W_diff_vs_best_learned$', BRAIN4))),
    ('M10c', '180', 'high-confidence units keep at least half the gain', 'matching MT3', ma['MT3'], NA('ratio threshold')),
    ('M11', '182-188', 'the controls repeated for the reduction (level comparisons)', 'revision2_controls Q*', None, dict(r2c=True)),
    ('M12', '208-210', 'units without direct input: W-diff beats no correction and the best learned map', 'controls K4', None, dict(p1=('T12', r'K4_units_without_direct_input/W_diff_vs_(r0|best_learned)$', BRAIN4))),
    ('M13', '212', 'hops >= 2: the reduction beats no correction', 'revision2_stats H1', P4['H1'] == 4, NA('unit set depends on the stimulus: not recovered')),
    ('M14a', '220', 'change score above zero', 'change C1', chg['C1'], dict(change=('brain', 'C1: W_diff change score'), p1=('T13', r'C1_W_diff_above_zero', BRAIN4))),
    ('M14b', '220', 'change score needs the target\'s wiring', 'change C2', chg['C2'], dict(change=('brain', 'C2: change score, target wiring - source other side'), p1=('T13', r'C2_W_diff_vs_other_wiring', BRAIN4))),
    ('M14c', '220', 'predicted change specific to the stimulus', 'change C3', chg['C3'], NA('itself a comparison against other stimuli of the fold')),
    ('M15a', '225', 'non-sensory: W-diff beats no correction and the best learned map', 'central Z0', None, dict(p1=('T14', r'central/controls/.*comparisons/K0_W_diff_vs_(r0|best_learned)$', BRAIN4))),
    ('M15b', '225', 'non-sensory: needs the target\'s wiring', 'central Z1', None, dict(p1=('T14', r'central/controls/.*comparisons/K1[ab]_', BRAIN4))),
    ('M15c', '225', 'non-sensory: change above zero and needs the target\'s wiring', 'central Z2 (C1, C2)', None,
     dict(change=('central', 'C1: W_diff change score'), change2=('central', 'C2: change score, target wiring - source other side'), p1=('T14', r'central/change/.*tests/C[12]_', BRAIN4))),
    ('M16', '233', 'v630 predicts v783 better than the male CNS does', 'recon R1', J('results/recon/results.json')['R1_holds'], dict(p1=('T15', r'R1_recon_minus_animal$', None))),
    ('M17', '241', 'a detector change moves activity less than a connectome change', 'syndet D1', None, dict(p1=('T16', r'syndet/results.json/primary/sides/\d+/D1_detector_minus_connectome$', None))),
    ('M18', '242', 'W-diff predicts the detector change, both directions and sides', 'syndet D3', None, dict(p1=('T16', r'syndet/results.json/primary/sides/\d+/D3_', None))),
    ('M19', '243', 'Princeton build: W-diff beats no correction and the best learned map', 'syndet D4', None, dict(p1=('T16', r'syndet/results.json/primary/D4/\d+/W_diff_vs_(r0|best_learned)$', None))),
    ('M20', '251', 'W-diff predicts each half of the detector change (hybrids)', 'edgesplit', None, dict(p1=('T17', r'W_diff_minus_r0', None))),
    ('M21a', '259', 'calibration sweep, informed: W-diff beats no correction', 'calib C1', cal['C1_holds'],
     dict(p1=('T18', r'calib/m(0\.7|0\.85|1\.2|1\.4)_informed/results\.json/across_primary/\d+/(new_channels/W_diff|channel_level)$', BRAIN4))),
    ('M21b', '259-260', 'calibration sweep, nominal (scale wrong by 15 or 20 %)', 'calib C2', cal['C2_holds'],
     dict(p1=('T18', r'calib/m(0\.85|1\.2)_nominal/results\.json/across_primary/\d+/(new_channels/W_diff|channel_level)$', BRAIN4))),
    ('M22', '268', 'model classes: W-diff beats no correction and the learned maps', 'modelclass MC1, MC2', not mc['classes_failing_MC1_or_MC2'],
     dict(p1=('T19', r'modelclass_(het|het_indep|cond|rate)/results\.json/across_primary/\d+/new_channels/W_diff(_vs_best_learned)?$', BRAIN4))),
    ('M23a', '271', 'five libraries: W-diff beats no correction and the best learned map', 'replib N1', rep['N1_holds'], dict(p1=('T21', r'replib/s\d+/controls/.*comparisons/K0_W_diff_vs_(r0|best_learned)$', BRAIN4))),
    ('M23b', '271', 'five libraries: needs the target\'s wiring', 'replib N2', rep['N2_holds'], dict(p1=('T21', r'replib/s\d+/controls/.*comparisons/K1[ab]_', BRAIN4))),
    ('M24a', '293', 'nerve cord V1: W-diff beats no correction', 'vnc V1', vnv['V1'], dict(native=('vnc', r'^V1:'))),
    ('M24b', '293', 'nerve cord V2: W-diff beats the best learned map', 'vnc V2', vnv['V2'], dict(native=('vnc', r'^V2:'))),
    ('M24c', '293', 'nerve cord V3: transfer loss below 0.03', 'vnc V3', vnv['V3'], dict(tost='nerve cord', threshold=True)),
    ('M24d', '293', 'nerve cord V4: reduction, target wiring beats source wiring', 'vnc V4', vnv['V4'], dict(native=('vnc', r'^V4 '))),
    ('M24e', '293', 'nerve cord V5: target wiring beats other side and restricted permutation', 'vnc V5', vnv['V5'], dict(native=('vnc', r'^V5a '), native2=('vnc', r'^V5b '))),
    ('M24f', '293', 'nerve cord V6: change score above zero', 'vnc V6', vnv['V6'], dict(change=('vnc', 'C1: W_diff change score'))),
    ('M24g', '293', 'nerve cord V7: change score needs the target\'s wiring', 'vnc V7', vnv['V7'], dict(change=('vnc', 'C2: change score, target wiring - source other side'))),
    ('M24h', '293', 'nerve cord V8: reduction beats its linear version', 'vnc V8', vnv['V8'], dict(native=('vnc', r'^V8 '))),
    ('M25a', '316', 'hemibrain Z0a: W-diff beats no correction', 'hemibrain Z0a', hbv['Z0a'], dict(native=('hemibrain', r'^Z0a:', HB4))),
    ('M25b', '316', 'hemibrain Z0b: W-diff beats the best learned map', 'hemibrain Z0b', hbv['Z0b'], dict(native=('hemibrain', r'^Z0b:', HB4))),
    ('M25c', '316', 'hemibrain Z1a: needs the target\'s wiring (restricted permutation)', 'hemibrain Z1a', hbv['Z1a'], dict(native=('hemibrain', r'^Z1a:', HB4))),
    ('M25d', '316', 'hemibrain Z1b: needs the target\'s wiring (third animal)', 'hemibrain Z1b', hbv['Z1b'], dict(native=('hemibrain', r'^Z1b:', HB4))),
    ('M25e', '318', 'hemibrain R1a: transfer loss below 0.03 (failed in one direction)', 'hemibrain R1a', hbv['R1a'], dict(tost='hemibrain', threshold=True)),
    ('M25f', '316', 'hemibrain R1b: reduction, target wiring beats source wiring', 'hemibrain R1b', hbv['R1b'], dict(native=('hemibrain', r'^R1b:', HB4))),
    ('M25g', '317', 'hemibrain C1: change score above zero', 'hemibrain C1', hbv['C1'], dict(change=('hemibrain', 'C1: W_diff change score'))),
    ('M25h', '317', 'hemibrain C2a: change needs the target\'s wiring (restricted permutation)', 'hemibrain C2a', hbv['C2a'], dict(change=('hemibrain', 'C2a: change, target wiring - restricted permutation'))),
    ('M25i', '317', 'hemibrain C2b: change needs the target\'s wiring (third animal)', 'hemibrain C2b', hbv['C2b'], dict(change=('hemibrain', 'C2b: change, target wiring - third animal'))),
    ('M25j', '317', 'hemibrain C3: change specific to the stimulus', 'hemibrain C3', hbv['C3'], NA('itself a comparison against other stimuli of the fold')),
    ('M26', '324', 'hemibrain: planned dry check of the change score', 'hemibrain check', False, NA('a check, not a prediction')),
    ('M27a', '340-343', 'BANC library: reduction, target wiring beats source wiring', 'revision2_stats B-R1b', all(P3[p]['B_R1b'] for p in P3 if isinstance(P3[p], dict)), NA('BANC library is outside the three pairs')),
    ('M27b', '342', 'BANC library: transfer loss below 0.03', 'revision2_stats B-R1a', all(P3[p]['B_R1a'] for p in P3 if isinstance(P3[p], dict)), dict(tost='BANC', threshold=True, banc=True)),
    ('M28', '369', 'stimulation chosen from the wiring (descriptive)', 'xstim X1-X3', None, NA('not a score of a prediction against a target')),
    ('M29a', '724', 'first learner study: W-diff ahead of the best learner at 1x', 'baselines B1 (best learner)', None, dict(p1=('T7', r'new_channels/x1/[a-z_]+/W_diff_minus_this$', BRAIN4, pick_best('x1')))),
    ('M29b', '724', 'first learner study: W-diff ahead of the best learner at 4x', 'baselines B3', bl['B3'], dict(p1=('T7', r'new_channels/x4/[a-z_]+/W_diff_minus_this$', BRAIN4, pick_best('x4')))),
    ('M30', '725', 'the hybrid (wired ridge) stays behind W-diff', 'baselines B4', bl['B4'], dict(p1=('T7', r'new_channels/x(1|4)/wired_ridge/W_diff_minus_this$', BRAIN4))),
    ('M31a', '726', 'failed: no learner beats no correction in three or more directions', 'baselines B2', bl['B2'], NA('prediction of no gain')),
    ('M31b', '727', 'failed: W-diff beats every learner at every size', 'baselines B1', bl['B1'],
     dict(p1=('T7', r'new_channels/x[0-9.]+/(kernel_ridge|mlp|r3_ridge_identity|reduced_rank|ridge_cf)/W_diff_minus_this$', BRAIN4))),
]

HB_RAN = any(r['stage'] == 'hemibrain' for r in ROWS) or 'hemibrain' in CH
HB_MISSING = 'not run: the hemibrain raw files are no longer on the cluster and no per-stimulus capture of the hemibrain study survives'
LB_RAN = any(r['stage'].startswith(('learners', 'baselines')) for r in ROWS)
LB_MISSING = 'not run: the capture reruns of the learner and baseline studies exceeded the 2 h job limit (Slurm TIMEOUT, jobs 29746 and 29747)'
PL = {m.group(1): m.group(2).strip() for m in re.finditer(r'^\| M(\d+) \| ([^|]+)\|', open('docs/analysis_plan_revision3.md', encoding='utf-8').read(), re.M)}
CHB_TXT = ('not valid: engine C does not reproduce the original hemibrain change scores (validity check 4), so its null is not used; '
           'see "Engine C reproduction"')
yn = lambda b: '-' if b is None else ('held' if b else 'failed')
table, detail, changes, descriptive = [], [], [], []
MASTER = {}                 # the master table and the null ranges by row, as data (results/revision3/master.json), for the figure captions
for rid, lines, pred, pid, orig_file, how in SPEC:
    lines = PL.get(re.match(r'M(\d+)', rid).group(1), lines)
    cases = []
    if 'p1' in how:
        T, rx, dirs, *pk = how['p1']; cases += p1cases(T, rx, dirs, pk[0] if pk else None)
    if 'native' in how:
        st, krx, *d = how['native']; cases += native(st, krx, d[0] if d else None)
    if 'native2' in how: cases += native(how['native2'][0], how['native2'][1])
    ch_cases = change(*how['change']) if 'change' in how else []
    if 'change2' in how: ch_cases += change(*how['change2'])
    eqs = []
    if 'tost' in how:
        eqs = [e for e in G['equivalence'] if (e['pair'].startswith('BANC') if how['tost'] == 'BANC' else e['pair'] == how['tost'])
               and (how['tost'] != 'hemibrain' or e['direction'] in HB4)]   # hemibrain: the four primary directions, not the male or descriptive runs
    # original verdict
    orig = orig_file if orig_file is not None else (all(c['orig'] for c in cases) if cases else None)
    # channel-level verdict
    if how.get('threshold'):
        if how.get('tost') == 'brain':
            chl = all(c['a_median'] is not None and c['a_median'] < 0.03 for c in cases) if cases else None; n_ch = (sum(c['a_median'] < 0.03 for c in cases), len(cases))
        elif how.get('tost') in ('nerve cord', 'hemibrain'):
            st = 'vnc' if how['tost'] == 'nerve cord' else 'hemibrain'; tl = native(st, r'^transfer loss', HB4 if st == 'hemibrain' else None)
            chl = all(c['a_median'] < 0.03 for c in tl) if tl else None; n_ch = (sum(c['a_median'] < 0.03 for c in tl), len(tl))
        else:
            chl, n_ch = None, None
    else:
        a_c = [c['a'] for c in cases if c['a'] is not None] + [c['a'] for c in ch_cases]
        chl = all(a_c) if a_c else None; n_ch = (sum(a_c), len(a_c)) if a_c else None
    # permutation null
    if 'na' in how:
        nul, n_nu = 'not applicable: ' + how['na'] if not how['na'].endswith('not recovered') else how['na'], None
    elif how.get('threshold'):
        nul, n_nu = 'not applicable: threshold criterion (equivalence test instead)', None
    elif how.get('r2c'):
        rr = [r for r in ROWS if r['stage'].startswith('r2c_') and r['agg'] == 'channel_all' and r['holds_channel_level']]
        nul = f"{sum(r['holds_null_rule'] for r in rr)} of {len(rr)} recovered channel-level comparisons that hold also hold under the null" if rr else 'not recovered: scripts/r2c_analyze.py scores outside translate.primary, so engine G records no score matrices'
        n_nu = (sum(r['holds_null_rule'] for r in rr), len(rr)) if rr else None
        chl = None; orig = J('results/revision2_controls/results.json')['verdicts'].get('summary', None) if False else None
    else:
        allc = ch_cases if ch_cases else cases; rec = [c for c in allc if c['null'] is not None]
        hb = how.get('native', ('',))[0] == 'hemibrain' or how.get('change', ('',))[0] == 'hemibrain'
        lb = how.get('p1', ('',))[0] in ('T6', 'T7')
        chbad = how.get('change', ('',))[0] in CH_BAD
        if not rec: nul, n_nu = (CHB_TXT if chbad else HB_MISSING if hb and not HB_RAN else LB_MISSING if lb and not LB_RAN else 'not recovered'), None
        else:
            hh = [bool(c['null']['holds_null_rule']) for c in rec]; n_nu = (sum(hh), len(rec))
            nul = yn(all(hh)) if len(rec) == len(allc) else f"{yn(all(hh))} where recovered ({len(rec)} of {len(allc)} cases)"
    eq = None
    if how.get('tost') == 'hemibrain' and not eqs: eq = HB_MISSING
    if eqs:
        ok = [bool(e['tost'].get('equivalent')) for e in eqs]; eq = f"{yn(all(ok))} ({sum(ok)} of {len(ok)})"
    hold_txt = []
    if cases and not how.get('threshold'): hold_txt.append(f"original {sum(c['orig'] for c in cases)}/{len(cases)}")
    if n_ch: hold_txt.append(f"channel {n_ch[0]}/{n_ch[1]}")
    if n_nu: hold_txt.append(f"null {n_nu[0]}/{n_nu[1]}")
    if eqs: hold_txt.append(f"equivalence {sum(bool(e['tost'].get('equivalent')) for e in eqs)}/{len(eqs)}")
    table.append(f"| {rid} | {lines} | {pred} | {pid} | {yn(orig)} | {yn(chl) if chl is not None else '-'} | {nul} | {eq or '-'} | {'; '.join(hold_txt) or '-'} |")
    MASTER[rid] = dict(prediction=pred, plan=pid, original=yn(orig), channel_level=yn(chl) if chl is not None else None, channel_cases=list(n_ch) if n_ch else None,
                       permutation_null=nul, null_cases=list(n_nu) if n_nu else None, equivalence=eq)
    # changes
    news = []
    if orig is not None:
        if chl is not None and chl != orig: news.append(f"channel-level test: {yn(chl)}")
        if isinstance(nul, str) and nul in ('held', 'failed') and (nul == 'held') != orig: news.append(f"permutation null: {nul}")   # a null over part of the cases is not a verdict
        if eqs and all(bool(e['tost'].get('equivalent')) for e in eqs) != orig: news.append(f"equivalence test: {eq}")
    if news:
        extra = ''
        if rid == 'M9a':
            bad = [(x['source'], x['target'], c, x['coarse'][c]['true_minus_coarse']['channels']) for x in co['across_primary'] for c in ('input_total', 'class_size_block')
                   if not x['coarse'][c]['true_minus_coarse']['holds']]
            extra = ' The planned test failed in ' + '; '.join(f"{nm_(a + '__' + b)}, {c.replace('_', ' ')}, over single channels (median {f3(t['median'])}, p = {fp(t['wilcoxon_p'])})" for a, b, c, t in bad) + \
                    '; revision 2 (T10) already showed this direction holding under aggregation (a).'
        changes.append(f"- **{rid}** (line {lines}, {pid}): {pred}. Original planned test: {yn(orig)}; " + '; '.join(news) + '.' + extra)
    if isinstance(nul, str) and (nul.startswith('not') or 'where recovered' in nul): descriptive.append(f"- {rid} (line {lines}, {pid}): {nul}.")
    # detail
    allc = ch_cases if ch_cases else cases
    if allc and 'na' not in how and not how.get('threshold'):
        rec = [c for c in allc if c['null'] is not None]
        if rec:
            rm = [c['null']['real_median'] for c in rec]; nmed = [c['null']['null_median'] for c in rec]; p99 = [c['null']['null_p99'] for c in rec]
            ns = [c['null']['null_subtracted'] for c in rec]; pp = [c['null']['permutation_p'] for c in rec]
            dj = [c['null']['disjoint'] for c in rec if c['null'].get('disjoint')]
            rt = [a / b for a, b in zip(rm, p99) if b > 0]          # real channel median over the null's 99th percentile (review 4, issue 5), where that percentile is positive
            detail.append(f"| {rid} | {len(rec)} of {len(allc)} | {f3(min(rm))} to {f3(max(rm))} | {f3(min(nmed))} to {f3(max(nmed))} | {f3(min(p99))} to {f3(max(p99))} | "
                          f"{f3(min(ns))} to {f3(max(ns))} | {(f'{min(rt):.2f} to {max(rt):.2f}') if rt else '-'} | {fp(max(pp))} | {sum(c['null']['holds_null_rule'] for c in rec)} of {len(rec)} | "
                          f"{(str(sum(d['holds'] for d in dj)) + ' of ' + str(len(dj))) if dj else '-'} |")
            MASTER[rid].update(cases_recovered=len(rec), cases=len(allc), real_median=[min(rm), max(rm)], null_median=[min(nmed), max(nmed)], null_p99=[min(p99), max(p99)],
                               null_subtracted=[min(ns), max(ns)], real_over_p99=[round(min(rt), 4), round(max(rt), 4)] if rt else None,
                               holds_null_rule=sum(bool(c['null']['holds_null_rule']) for c in rec), largest_permutation_p=max(pp))

# ---------------------------------------------------------------------------------------------------------- write
V = G['validity']; L = []
w = L.append
w('# Revision 3: permutation null for every cited prediction, transfer-loss equivalence, master verdict table')
w('')
w('Plan: `docs/analysis_plan_revision3.md` (frozen and committed alone before any number below was computed). Generated by `scripts/r3_report.py` from '
  '`results/revision3/null_generic.json` (`scripts/r3_null.py`, engine G and part B), `results/revision3/null_change_<pair>.json` (`scripts/r3_change_null.py`, engine C), '
  '`results/revision2_stats/results.json` and the studies\' own result files. Analysis only; no simulation. Computed on <cluster-login-host> (nvidia-l40s, CPU).')
w('')
w('## Validity checks')
w('')
w(f"1. Identity permutation: largest deviation of a recomputed per-stimulus score from the captured one, engine G: {V['identity_max_dev']:.1e} "
  f"(score matrices against the scores the analyses computed: {V['max_diag_dev']:.1e}; recovered differences against the captured vectors: {V['real_vs_captured_max_dev']:.1e}).")
ID_BAD = [r for r in ROWS if (r.get('identity_dev') or 0) > 1e-6]; ID_OK = max([r.get('identity_dev') or 0 for r in ROWS if r not in ID_BAD] + [0])
w(f"   Where the deviation occurs (review 4, issue 5): {len(ID_BAD)} of {len(ROWS)} recovered comparisons deviate by more than 1e-6, "
  + '; '.join(f"stage {r['stage']}, {nm_(r['direction'])}, keys {r['keys']}, aggregation {r['agg']}, deviation {r['identity_dev']:.1e}" for r in ID_BAD)
  + f"; in every other comparison the largest deviation is {ID_OK:.1e}. The differences tested (real values) match the captured vectors in all comparisons; "
  "the deviation lies between the score matrix recomputed from the captured predictions and the scores the analysis recorded, for these comparisons only. Its cause was not traced.")
w(f"2. Revision-2 part-1 cases (per-stimulus vectors of the brain-pair studies): {V['part1_cases']}; joined to a recovered vector of this rerun: {V['part1_joined']}; "
  f"channel median reproduced to 1e-4: {V['part1_a_reproduced']}; not reproduced: {len(V['part1_a_not_reproduced'])}; joins to more than one distinct vector: {len(V['part1_inconsistent'])}.")
v3 = [x for x in V['same_permutations_as_revision2'] if x.get('found')]
w(f"3. Same permutations as the revision-2 null (engine G, headline comparisons of the brain and nerve-cord pairs): null median and 99th percentile reproduced to 1e-4 in "
  f"{sum(x['holds'] for x in v3)} of {len(v3)} comparison-directions found " + ', '.join(f"engine C, {p}: {sum(x['holds'] for x in CH[p]['validity']['same_permutations_as_revision2'])} of 4 (C2)" for p in ('brain', 'vnc') if p in CH and CH[p]['validity']['same_permutations_as_revision2']) + '.')
w('4. Engine C reproduces the original change-score channel medians: ' + ', '.join(f"{p}: {CH[p]['validity']['reproduction_ok']}" for p in CH) + '.')
w('')
st = {}
for r in ROWS: st.setdefault(r['stage'], [0, 0])[0] += 1
for r in G['unrecovered']: st.setdefault(r['stage'], [0, 0])[1] += 1
w('Captured Wilcoxon tests per stage (engine G): recovered (decomposed into recorded scores) / not recovered (change scores, other metrics, stimulus-dependent units, '
  'tests without a captured vector): ' + '; '.join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(st.items())) + '.')
w('')
nr = ([] if HB_RAN else ['hemibrain (raw files not available to the run)']) + ([] if LB_RAN else ['learners and baselines (capture reruns did not finish)'])
w('Stages not run: ' + ('; '.join(nr) if nr else 'none') + '. '
  + ('Hemibrain data: the v1.2 files used by the hemibrain study, copied from the RG cluster; sha256 of neurons.csv, total-connections.csv, '
     'traced-neurons.csv and the transmitter feather equal those recorded in `results/hemibrain/meta_hemibrain_right.json`. ' if HB_RAN else '')
  + 'Vision is outside the three pairs and is not part of revision 3 (a first capture rerun lacked the flag FLYALIGN_VIS_DRA=1 that the vision plan requires; '
  'with the flag the committed vision results reproduce, per the reproducibility stream).')
if HB_ON_STUDY_PATH and 'hemibrain' not in CH_BAD:
    hd = CH['hemibrain']['directions']
    w('')
    w('Hemibrain change scores (engine C on the study\'s code path, `scripts/r3_hb_change_null.py`): the committed C1, C2a and C2b channel medians are reproduced in '
      f"{CH['hemibrain']['validity']['n_reproduced']} of {CH['hemibrain']['validity']['n_compared']} comparison-directions. Rows the study leaves undefined are undefined "
      'here too (' + ', '.join(f"{nm_(x['direction'])} {x['rows_masked_as_in_study']}" for x in hd) + ' prediction-fold rows); where the residual is near zero and only the '
      'study\'s row-wise call gives a defined score, the study\'s value is put on the diagonal (' + ', '.join(f"{nm_(x['direction'])} {x['diagonal_from_study']}" for x in hd) + ' stimuli).')
if LB_RAN:
    w('')
    w('Learner and baseline capture reruns (one job per pair): the learner result files reproduce the committed ones; the baseline files differ from the committed ones '
      'in the third or fourth decimal (refits of the learned maps), with no `holds` flag changed. The null of these studies is computed on the rerun\'s vectors, so '
      'part-1 cases of the baseline study join only where the rerun reproduces their statistics exactly.')
w('')
w('Engine C reproduction (central): the change-score channel medians match for FlyWire right -> male right and male left -> FlyWire left; for the other two directions '
  'they differ from `results/central/change` by the stimuli whose predicted change has no residual given the source, the difference already recorded in '
  '`results/revision2_controls/results.json` (checks, central).')
w('')
w(f'Part-1 cases left out of a prediction: {len(MERGED)}. Revision-2 part 1 lists under one case every location whose original test has the same n, median and p; '
  'where the vector recovered for such a case comes from another run of the same study (another multiplier or library folder) than the prediction\'s location, it is not counted for that prediction: '
  + ('; '.join(f"{T} {nm_(d)}: {mw[0]} (vector recovered from {res})" for T, d, mw, res in MERGED) or 'none') + '.')
w('')
for p_ in sorted(CH_BAD):
    rr = [(d['direction'], k, v) for d in CH[p_]['directions'] for k, v in d.get('reproduction', {}).items()]
    nu = {d['direction']: d['n_units'] for d in CH[p_]['directions']}
    hbp = {x['source'] + '__' + x['target']: x['n_units'] for x in J('results/hemibrain/analysis/results.json')['primary']}
    w(f'Engine C reproduction ({p_}): the change-score channel medians recomputed by `scripts/r3_change_null.py` do not match the study\'s own result file '
      f'(its loader builds a different unit set: ' + ', '.join(f"{nm_(d)} {nu[d]} units against {hbp.get(d, '?')}" for d in nu) + '), so the '
      f'engine-C null for {p_} is reported in the change-score table below for the record but is not used for any verdict: '
      + '; '.join(f"{nm_(d)} {k.split(':')[0]}: {v.get('reference', v.get('committed')):+.3f} in the result file, {v['here']:+.3f} here" for d, k, v in rr) + '.')
    w('')
w('## Master verdict table')
w('')
w('One row per planned prediction cited in `docs/manuscript.md` (commit 1c3b85a), mapped in the plan. *Original*: the verdict by the test the plan fixed, from the study\'s '
  'result file (or, where the file gives none, from every case of revision-2 part 1). *Channel-level*: the channel-level test (a) (revision-2 part 1, or the study\'s own '
  'channel-level test); for transfer-loss rows the channel median against 0.03. *Null*: the frozen rule of `analysis_plan_revision2_null.md` (real channel median positive, '
  'p < 0.01 and above the 99th percentile of the within-fold permutation null) in every case. *Cases*: cases holding of cases (a case is one per-stimulus vector: a '
  'direction, seed, level, size, multiplier, class or library; revision-2 part 1 counts one vector once, so a vector shared by two comparisons appears once; '
  '"original" there is the original test of each case as revision-2 part 1 records it, which for some studies is not the test the verdict rests on).')
w('')
w('| row | line(s) | prediction | plan | original | channel-level | permutation null | equivalence (TOST) | cases holding |')
w('|---|---|---|---|---|---|---|---|---|')
L += table
w('')
w('## Permutation null by prediction')
w('')
w('Ranges over the recovered cases of each prediction. Null-subtracted: real channel median minus the median of the null channel medians (review issue 4(i)). Real / null 99th pct: the real channel median divided by the 99th percentile of the null (added for review 4, issue 5; cases with a positive percentile). '
  'Disjoint: the channel-disjoint null, descriptive (computed where every stimulus has a same-fold partner sharing no channel).')
w('')
w('| row | cases recovered | real channel median | null median | null 99th pct | null-subtracted effect | real / null 99th pct | largest perm. p | hold, frozen null rule | hold, disjoint null (descriptive) |')
w('|---|---|---|---|---|---|---|---|---|---|')
L += detail
w('')
w('### Change scores (engine C)')
w('')
w('| pair | comparison | direction | real channel median (p) | null median | 95th / 99th pct | perm. p | null-subtracted | holds, null rule | disjoint 99th pct (holds) |')
w('|---|---|---|---|---|---|---|---|---|---|')
for p, d in CH.items():
    for r in d['directions']:
        for k, c in r['comparisons'].items():
            dj = c.get('disjoint'); w(f"| {p} | {k} | {nm_(r['direction'])} | {f3(c['real_median'])} ({fp(c['wilcoxon_p'])}) | {f3(c['null_median'])} | {f3(c['null_p95'])} / {f3(c['null_p99'])} | "
                                       f"{fp(c['permutation_p'])} | {f3(c['null_subtracted'])} | {'yes' if c['holds_null_rule'] else 'no'} | {'-' if not dj else f3(dj['null_p99']) + (' (yes)' if dj['holds'] else ' (no)')} |")
w('')
w('## Transfer loss as an equivalence test (part B)')
w('')
w('Two one-sided t tests over the channel means of the per-stimulus loss (reduction fitted on the target minus fitted on the source, scored on the target), margin 0.03, '
  'alpha 0.01 each; equivalent when both p < 0.01 (98 % interval inside +-0.03). Wilcoxon version and the bootstrap upper bound of the channel median: descriptive. '
  'BANC library and vision are not among the three pairs and are reported for completeness.')
w('')
w('| pair | direction | channels | channel mean [98 % CI] | p (> -0.03) | p (< +0.03) | equivalent | Wilcoxon TOST | bootstrap 95 % upper bound of the median |')
w('|---|---|---|---|---|---|---|---|---|')
EQ = [e for e in G['equivalence'] if e['pair'] != 'hemibrain' or e['direction'] in HB4]   # hemibrain: primary directions only
for e in EQ:
    t = e['tost']
    if not t.get('testable'): w(f"| {e['pair']} | {nm_(e['direction'])} | {t['n_channels']} | not testable | | | | | |"); continue
    w(f"| {e['pair']} | {nm_(e['direction'])} | {t['n_channels']} | {f3(t['mean'])} [{f3(t['ci98_mean'][0])}, {f3(t['ci98_mean'][1])}] | {fp(t['p_lower'])} | {fp(t['p_upper'])} | "
      f"{'yes' if t['equivalent'] else 'no'} | {'yes' if t['wilcoxon_equivalent'] else 'no'} | {f3(t['bootstrap_median_ci95'][1])} |")
eqp = {}
for e in EQ: eqp.setdefault(e['pair'], []).append(bool(e['tost'].get('equivalent')))
w('')
w('Per pair (equivalence in all directions): ' + '; '.join(f"{k}: {'held' if all(v) else 'failed'} ({sum(v)} of {len(v)})" for k, v in eqp.items()) + '.')
w('')
w('## Cited claims whose verdict changes under any test')
w('')
L += changes if changes else ['None.']
w('')
w('## Cited predictions without a permutation null (descriptive under review issue 4)')
w('')
L += descriptive
w('')
w('## Reading')
w('')
w('- Nothing here rewrites an earlier verdict; the new verdicts stand beside the original ones.')
w('- The within-fold null keeps the stimuli of a fold, which share channels, so some real signal leaks into it (conservative); the channel-disjoint null removes most of '
  'that leak and is descriptive only.')
w('- The four directions reuse four simulations; "all four directions" is a conjunction of dependent tests. The fold (five per direction) is the unit of independent fit.')
Path('results/revision3/master.json').write_text(json.dumps(dict(source='scripts/r3_report.py', rows=MASTER), indent=1) + chr(10), encoding='utf-8', newline=chr(10))
Path('docs/revision3_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('wrote docs/revision3_results.md;', len(table), 'rows;', len(changes), 'changed')
