"""Exploratory diagnosis of the vision comparisons, exactly as frozen in docs/analysis_plan_diag_vision.md (b83566d).
  FLYALIGN_XA_RES=results/vision/rule1 FLYALIGN_SENSORY_SIGN=1 FLYALIGN_VIS_DRA=1 (cluster/vision.sh)  python scripts/diag_vision.py
-> results/diag_vision/results.json (and results/diag_vision/repro_results.json, the instrumented rerun of the analysis).
Check 0 runs scripts/vision_analyze.py with three textual patches only: output folder, output file name, and one line
that keeps per-stimulus scores and active-unit counts.  Everything after it is descriptive."""
import hashlib, json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

assert os.environ.get('FLYALIGN_VIS_DRA') == '1' and os.environ.get('FLYALIGN_SENSORY_SIGN') == '1' and os.environ.get('FLYALIGN_XA_RES', '').rstrip('/') == 'results/vision/rule1'
OUT = Path('results/diag_vision'); OUT.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); RES = Path('results/vision/rule1')
inputs = sorted(str(p).replace('\\', '/') for p in RES.iterdir()) + ['results/vision/results.json', 'results/repro/cluster_a/vis_nodra.json']
R = dict(plan='docs/analysis_plan_diag_vision.md', plan_commit='b83566d', env={k: v for k, v in os.environ.items() if k.startswith('FLYALIGN_')}, inputs={p: sha(p) for p in inputs})

# ---- check 0: instrumented rerun ------------------------------------------------------------------------------------
src = open('scripts/vision_analyze.py', encoding='utf-8').read()
patches = [("OUT = Path('results/vision')", "OUT = Path('results/diag_vision')"),
           ("fn = OUT / ('dry_results.json' if DRY else 'results.json')", "fn = OUT / 'repro_results.json'"),
           ("    out['holds'] = dict(", "    out['_diag'] = dict(scores={k: v.tolist() for k, v in sc.items()}, change={k: v.tolist() for k, v in chg.items()}, prim=prim.tolist(), "
            "active_source=(XA[:, U] > 0).sum(1).tolist(), active_target=(Y > 0).sum(1).tolist(), "
            "silent_units_per_fold={int(f): float((Y[prim & (fold == f)] == 0).all(0).mean()) for f in range(nfold)})\n    out['holds'] = dict(")]
for o, n in patches: assert src.count(o) == 1, o; src = src.replace(o, n)
sys.argv = ['vision_analyze.py']; NS = {'__name__': '__main__', '__file__': 'scripts/vision_analyze.py'}; exec(compile(src, 'scripts/vision_analyze.py', 'exec'), NS)
ref = json.load(open('results/vision/results.json')); rep = json.load(open(OUT / 'repro_results.json'))
diag = [r.pop('_diag') for r in rep['directions']]; bad = []
def cmp(x, y, path=''):
    if isinstance(x, dict):
        if set(x) != set(y): bad.append(path + ' keys'); return
        for k in x: cmp(x[k], y[k], f'{path}/{k}')
    elif isinstance(x, list):
        if len(x) != len(y): bad.append(path + ' len'); return
        for i, (a, b) in enumerate(zip(x, y)): cmp(a, b, f'{path}/{i}')
    elif isinstance(x, float) or isinstance(y, float):
        if x is None or y is None or (np.isnan(x) != np.isnan(y)) or (not np.isnan(x) and round(x, 4) != round(y, 4)): bad.append(path)
    elif x != y: bad.append(path)
cmp({k: v for k, v in ref.items() if k != 'res'}, {k: v for k, v in rep.items() if k != 'res'})
R['check0'] = dict(passed=not bad, differences=bad[:50], n_differences=len(bad))
if bad: json.dump(R, open(OUT / 'results.json', 'w'), indent=1); print('CHECK 0 FAILED', bad[:10]); raise SystemExit(1)

B, inst, lib, chans_of, fold = NS['B'], NS['inst'], NS['lib'], NS['chans_of'], NS['fold']
CH = lib['channels']; VK = [k for k in ref['directions'][0]['tests'] if k.startswith('V')]; dname = lambda r: f"{r['source']} -> {r['target']}"
F = {(dname(r), c): sum(r['tests'][k]['per_channel'][c] < 0 for k in VK) for r in ref['directions'] for c in CH}
R['F_cell'] = {f'{d} | {c}': v for (d, c), v in F.items()}
sp_ = lambda x, y: (None if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0 else round(float(stats.spearmanr(x, y)[0]), 4))

# ---- E1 tabulation --------------------------------------------------------------------------------------------------
E1 = []
for r, dg in zip(ref['directions'], diag):
    sc = {k: np.array(v, float) for k, v in dg['scores'].items()}; chg = {k: np.array(v, float) for k, v in dg['change'].items()}; prim = np.array(dg['prim'])
    D = lambda x, y: sc[x] - sc[y]; best = r['best_learned']
    tests = {'V2': D('S_forward', 'S_source_wiring_on_target'), 'V3': D('W_diff', 'r0_anatomical'), 'V4': D('W_diff', best), 'V5': D('W_diff', 'K1a_source_other_side'),
             'V6': chg['W_diff'], 'V7': chg['W_diff'] - chg['other_wiring'], 'V8': D('S_forward', 'linear_2')}
    for f, c in enumerate(lib['folds']):
        c = c[0]; m = prim & (fold == f)
        q = {k: [round(float(x), 3) for x in np.nanpercentile(v[m], (25, 50, 75))] if np.isfinite(v[m]).any() else None for k, v in tests.items()}
        E1.append(dict(direction=dname(r), channel=c, stimuli=int(m.sum()), F_cell=F[(dname(r), c)], per_channel={k: r['tests'][k2]['per_channel'][c] for k, k2 in zip(['V2', 'V3', 'V4', 'V5', 'V6', 'V7', 'V8'], VK)},
                       quartiles=q, undefined={k: int((~np.isfinite(v[m])).sum()) for k, v in sc.items() if (~np.isfinite(v[m])).any()},
                       median_active_source=float(np.median(np.array(dg['active_source'])[m])), median_active_target=float(np.median(np.array(dg['active_target'])[m])),
                       silent_unit_share_target=round(dg['silent_units_per_fold'][f] if f in dg['silent_units_per_fold'] else dg['silent_units_per_fold'][str(f)], 4),
                       units=r['n_units'], _tests_nan0={k: float(np.mean(np.nan_to_num(v[m]))) for k, v in {**{'V2': np.nan_to_num(sc['S_forward']) - np.nan_to_num(sc['S_source_wiring_on_target']),
                            'V3': np.nan_to_num(sc['W_diff']) - np.nan_to_num(sc['r0_anatomical']), 'V4': np.nan_to_num(sc['W_diff']) - np.nan_to_num(sc[best]),
                            'V5': np.nan_to_num(sc['W_diff']) - np.nan_to_num(sc['K1a_source_other_side']), 'V6': np.nan_to_num(chg['W_diff']),
                            'V7': np.nan_to_num(chg['W_diff']) - np.nan_to_num(chg['other_wiring']), 'V8': np.nan_to_num(sc['S_forward']) - np.nan_to_num(sc['linear_2'])}}.items()}))
R['E1'] = [{k: v for k, v in e.items() if not k.startswith('_')} for e in E1]

# ---- E2a rule applied as intended -----------------------------------------------------------------------------------
E2a = {}
for name, b in B.items():
    ss = b.info['sensory_sign']; m = np.isin(b.cell_type, ss['types']) & b.sensory; C = b.con.counts.tocsr()[np.flatnonzero(m)]
    metas = {s: json.load(open(RES / f'meta_{name}_{s}.json'))['sensory_sign'] for s in ('left', 'right')}
    E2a[name] = dict(neurons=int(m.sum()), outgoing_connections=int(C.nnz), non_positive=int((C.data <= 0).sum()), info=ss,
                     meta_match={s: (mv['neurons'] == ss['neurons'] and mv['flipped_connections'] == ss['flipped_connections'] and mv['sign'] == ss['sign']) for s, mv in metas.items()},
                     flipped_share=round(ss['flipped_connections'] / max(C.nnz, 1), 4))
ok = all(v['non_positive'] == 0 and all(v['meta_match'].values()) for v in E2a.values())
R['E2a'] = dict(by_connectome=E2a, reading='refutes' if ok else 'supports')

# ---- E2b downstream sign disagreement -------------------------------------------------------------------------------
def type_sign(b):
    ct = np.asarray(b.cell_type, dtype=str); okn = (ct != '') & ~np.asarray(b.sensory, bool); rs = np.asarray(b.con.counts.tocsr().sum(1)).ravel()
    return np.sign(pd.Series(rs[okn]).groupby(ct[okn]).sum())
TS = {n: type_sign(b) for n, b in B.items()}; both = sorted(set(TS['flywire'].index) & set(TS['male'].index))
dis = {t for t in both if TS['flywire'][t] != TS['male'][t] and TS['flywire'][t] != 0 and TS['male'][t] != 0}
ABS = {n: abs(b.con.counts.tocsr()).astype(float) for n, b in B.items()}
def share_by_type(name, v):
    ct = np.asarray(B[name].cell_type, dtype=str); s = pd.Series(v).groupby(ct).sum(); s = s[s.index != '']; return s / max(v.sum(), 1e-30)
E2b = []
for si, s in enumerate(('left', 'right')):
    for c in CH:
        sh1, sh2 = {}, {}
        for name, b in B.items():
            idx = b.sensory_channels(5)[c][si]; A = ABS[name]; v1 = np.asarray(A[idx].sum(0)).ravel()
            rs = np.asarray(A.sum(1)).ravel(); v1n = v1 / max(v1.sum(), 1e-30); v2 = np.asarray(A.T @ (v1n / np.maximum(rs, 1e-30))).ravel()
            sh1[name] = share_by_type(name, v1); sh2[name] = share_by_type(name, v2)
        def D(sh):
            ts = set(sh['flywire'].index) | set(sh['male'].index); m = {t: (sh['flywire'].get(t, 0) + sh['male'].get(t, 0)) / 2 for t in ts}
            return round(sum(v for t, v in m.items() if t in dis), 4), round(sum(v for t, v in m.items() if t not in both), 4)
        d1, one1 = D(sh1); d2, _ = D(sh2)
        top = sorted(((t, (sh1['flywire'].get(t, 0) + sh1['male'].get(t, 0)) / 2) for t in dis), key=lambda x: -x[1])[:5]
        E2b.append(dict(side=s, channel=c, D1=d1, D2=d2, share_on_types_not_in_both=one1, top_disagreeing_targets=[(t, round(v, 4)) for t, v in top if v > 0],
                        F_side=sum(v for (d, ch), v in F.items() if ch == c and d.split(' -> ')[0].endswith(s))))
c6 = sp_([e['D1'] for e in E2b], [e['F_side'] for e in E2b]); hi = [e for e in E2b if e['F_side'] >= 2]
sup = c6 is not None and c6 >= 0.6 and all(e['D1'] > 0 for e in hi); refu = (c6 is not None and c6 <= 0) or (hi and all(e['D1'] == 0 for e in hi))
R['E2b'] = dict(types_in_both=len(both), sign_disagreeing_types=len(dis), cells=E2b, spearman_D1_F=c6, reading='supports' if sup else 'refutes' if refu else 'does not decide')
R['E2c'] = dict(reading='not decidable without a model change', flipped_share={n: E2a[n]['flipped_share'] for n in E2a})

# ---- E3a no-split analysis ------------------------------------------------------------------------------------------
nod = json.load(open('results/repro/cluster_a/vis_nodra.json')); cells = []
for r, q in zip(ref['directions'], nod['directions']):
    assert dname(r) == dname(q)
    for k in VK:
        for c in CH:
            a_, b_ = r['tests'][k]['per_channel'][c], q['tests'][k]['per_channel'].get(c)
            cells.append(dict(direction=dname(r), comparison=k.split(':')[0], channel=c, committed=a_, no_split=b_))
negc = [x for x in cells if x['channel'] in ('R7', 'R8') and x['committed'] < 0]; turned = [x for x in negc if x['no_split'] is not None and x['no_split'] > 0]
newneg = [x for x in cells if x['channel'] in ('R7', 'R8') and x['committed'] >= 0 and x['no_split'] is not None and x['no_split'] < 0]
fr = len(turned) / max(len(negc), 1)
R['E3a'] = dict(cells=cells, committed_negative_R7_R8=len(negc), turned_positive=len(turned), new_negative_R7_R8=len(newneg),
                sign_changes=[x for x in cells if x['no_split'] is not None and np.sign(x['committed']) != np.sign(x['no_split'])],
                reading='supports' if fr >= 2 / 3 and not newneg else 'refutes' if fr <= 1 / 3 else 'does not decide')

# ---- E3b unlabelled dorsal-rim neurons ------------------------------------------------------------------------------
def dra_share(name, m):
    b = B[name]; ct = np.asarray(b.cell_type, dtype=str); tgt = (np.char.find(ct, 'DRA') >= 0) & ~np.asarray(b.sensory, bool)
    A = ABS[name][np.flatnonzero(m)]; tot = A.sum(); return int(m.sum()), (round(float(A[:, np.flatnonzero(tgt)].sum() / tot), 4) if tot > 0 else None)
ma = B['male']; raw = np.asarray(ma.info['raw_type']); E3b = {}
for si, s in enumerate(('left', 'right')):
    sd = ma.side == si
    for grp, rt in (('R7_unclear', ['R7_unclear']), ('R8_unclear', ['R8_unclear']), ('R7d', ['R7d']), ('R8d', ['R8d']), ('R7p/R7y', ['R7p', 'R7y']), ('R8p/R8y', ['R8p', 'R8y'])):
        n, sh = dra_share('male', sd & np.isin(raw, rt)); E3b[f'male|{s}|{grp}'] = dict(neurons=n, dra_share=sh)
    fwb = B['flywire']; ctf = np.asarray(fwb.cell_type, dtype=str); sdf = fwb.side == si
    for grp in ('R7', 'R8', 'R7_DRA', 'R8_DRA'):
        n, sh = dra_share('flywire', sdf & (ctf == grp) & fwb.sensory); E3b[f'flywire|{s}|{grp}'] = dict(neurons=n, dra_share=sh)
def judge(u, refg):
    sup_ = ref_all = True; any_sup = False
    for s in ('left', 'right'):
        e, rr = E3b[f'male|{s}|{u}'], E3b[f'male|{s}|{refg}']
        if e['neurons'] >= 20 and e['dra_share'] is not None and rr['dra_share'] and e['dra_share'] >= 0.5 * rr['dra_share']: any_sup = True
        if not (e['neurons'] < 20 or (e['dra_share'] is not None and rr['dra_share'] and e['dra_share'] < 0.1 * rr['dra_share'])): ref_all = False
    return any_sup, ref_all
j7, j8 = judge('R7_unclear', 'R7d'), judge('R8_unclear', 'R8d')
R['E3b'] = dict(groups=E3b, reading='supports' if (j7[0] or j8[0]) else 'refutes' if (j7[1] and j8[1]) else 'does not decide')

# ---- E4 counts and floor --------------------------------------------------------------------------------------------
E4 = []
for e in E1:
    s_, t_ = e['direction'].split(' -> '); sk, tk = tuple(s_.split('_')), tuple(t_.split('_'))
    ns, nt_ = inst[sk]['n_driven'][e['channel']], inst[tk]['n_driven'][e['channel']]
    E4.append(dict(direction=e['direction'], channel=e['channel'], F_cell=e['F_cell'], driven_source=ns, driven_target=nt_, a=round(abs(np.log(ns / nt_)), 4),
                   median_active_target=e['median_active_target'], median_active_source=e['median_active_source'], silent_unit_share_target=e['silent_unit_share_target']))
Fv = [x['F_cell'] for x in E4]; act = [x['median_active_target'] for x in E4]; med_act = float(np.median(act))
cf = sp_(act, Fv); fl_sup = cf is not None and cf <= -0.5 and all(x['median_active_target'] < med_act for x in E4 if x['F_cell'] >= 2); fl_ref = cf is not None and cf >= 0
ca = sp_([x['a'] for x in E4], Fv)
flips = []
for e, x in zip(E1, E4):
    for k, v in e['per_channel'].items():
        nz = e['_tests_nan0'][k]
        if v < 0 and nz > 0: flips.append(dict(direction=e['direction'], channel=e['channel'], comparison=k, committed=v, undefined_as_zero=round(nz, 4)))
undef_tab = [dict(direction=e['direction'], channel=e['channel'], **{k: round(v, 4) for k, v in e['_tests_nan0'].items()}) for e in E1]
R['E4'] = dict(cells=E4, median_active_target_all=med_act,
               floor=dict(spearman_active_target_F=cf, reading='supports' if fl_sup else 'refutes' if fl_ref else 'does not decide'),
               count_asymmetry=dict(spearman_a_F=ca, reading='supports' if (ca is not None and ca >= 0.5) else 'refutes' if (ca is not None and ca <= 0) else 'does not decide'),
               undefined=dict(means_undefined_as_zero=undef_tab, negative_means_turning_positive=flips,
                              reading='supports' if len(flips) >= 2 else 'refutes' if not flips else 'does not decide'))
json.dump(R, open(OUT / 'results.json', 'w'), indent=1, default=float)
print('written', OUT / 'results.json', {k: (v.get('reading') if isinstance(v, dict) else None) for k, v in R.items()}, R['E4']['floor'], R['E4']['count_asymmetry'], R['E4']['undefined']['reading'])
