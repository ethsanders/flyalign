"""Case checks of the model's female-versus-male differences against published recordings in both sexes
(docs/analysis_plan_sexdiff_cases.md).  CPU only; no simulation (the pC2l check reads the Pacheco study's runs).

  python scripts/sexdiff_cases.py --stage match   ->  results/sexdiff_cases/matching.json   (step 1, feasibility)
  python scripts/sexdiff_cases.py --stage all     ->  results/sexdiff_cases/results.json    (steps 1 to 4)

Data locations from the environment as in cluster/job_pacheco.sh (FLYALIGN_FW_DATA, FLYALIGN_FW_ANNOT, FLYALIGN_MALE_RAW)."""
import argparse, json, os, re, subprocess
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--stage', required=True, choices=('match', 'all')); ap.add_argument('--out', default='results/sexdiff_cases')
a = ap.parse_args(); OUT = Path(a.out); OUT.mkdir(parents=True, exist_ok=True)
SIDES = ('left', 'right'); BR = ('flywire', 'male')

# Literature labels carried in the annotations' synonym fields (FlyWire: Schlegel et al. table, column `synonyms`; male CNS:
# body annotations, column `synonyms`).  A neuron belongs to a cluster if its own synonyms carry the label, or if its
# model cell type is a cell type that carries the label in the other connectome (plan, step 1).
LABELS = {'aSP-f': r'Cachero 2010: aSP-f(?![\w-])', 'aSP-g': r'Cachero 2010: aSP-g(?![\w-])', 'pC2l': r'pC2l(?!\w)',
          'pC2m': r'pC2m(?!\w)', 'aDN': r'Nojima 2021: aDN(?!\w)'}
DA1 = ('DA1_lPN', 'DA1_vPN')
LN2, LN125 = float(np.log(2)), float(np.log(1.25))

B = X.load('both', male_source='official'); fw, ma = B['flywire'], B['male']
ann_fw = pd.read_csv(X.FW_ANNOT, sep='\t', dtype=str, usecols=['root_id', 'synonyms', 'dimorphism', 'fru_dsx']).drop_duplicates('root_id')
ann_fw['root_id'] = ann_fw['root_id'].astype(np.int64); ann_fw = ann_fw.set_index('root_id').reindex(fw.con.ids).fillna('')
ann_ma = pd.read_feather(Path(X.MALE_RAW) / 'body-annotations-male-cns-v1.0-minconf-0.5.feather', columns=['bodyId', 'synonyms', 'dimorphism', 'fruDsx'])
ann_ma = ann_ma.drop_duplicates('bodyId').set_index('bodyId').reindex(ma.con.ids).fillna('').rename(columns={'fruDsx': 'fru_dsx'})
ANN = dict(flywire=ann_fw, male=ann_ma); BRAIN = dict(flywire=fw, male=ma)

labelled = {b: {c: ANN[b]['synonyms'].astype(str).str.contains(p, regex=True).to_numpy() & ~np.asarray(BRAIN[b].sensory, bool) for c, p in LABELS.items()} for b in BR}
ltypes = {b: {c: set(np.asarray(BRAIN[b].cell_type, str)[labelled[b][c]]) - {''} for c in LABELS} for b in BR}
other = dict(flywire='male', male='flywire')
member, how = {}, {}
for b in BR:
    ct = np.asarray(BRAIN[b].cell_type, str); member[b], how[b] = {}, {}
    for c in LABELS:
        by_name = np.isin(ct, sorted(ltypes[other[b]][c])) & ~np.asarray(BRAIN[b].sensory, bool)
        member[b][c] = labelled[b][c] | by_name; how[b][c] = np.where(labelled[b][c], 'label', np.where(by_name, 'name match', ''))
    member[b]['DA1_PN'] = np.isin(ct, DA1); how[b]['DA1_PN'] = np.where(member[b]['DA1_PN'], 'type', '')
CLUSTERS = list(LABELS) + ['DA1_PN']


def idx(b, c, s):
    return np.flatnonzero(member[b][c] & (BRAIN[b].side == s))


def matching():
    out = {}
    for c in CLUSTERS:
        out[c] = {}
        for b in BR:
            br = BRAIN[b]; m = member[b][c]; ct = np.asarray(br.cell_type, str); A = ANN[b]
            rows = []
            for t in sorted(set(ct[m])):
                k = m & (ct == t)
                rows.append(dict(cell_type=t, left=int((k & (br.side == 0)).sum()), right=int((k & (br.side == 1)).sum()), no_side=int((k & (br.side < 0)).sum()),
                                 how=sorted(set(how[b][c][k])), dimorphism=sorted(set(A['dimorphism'][k]) - {''}), fru_dsx=sorted(set(A['fru_dsx'][k]) - {''}),
                                 also_in_other=bool(t in set(np.asarray(BRAIN[other[b]].cell_type, str)[member[other[b]][c]]))))
            out[c][b] = dict(left=int((m & (br.side == 0)).sum()), right=int((m & (br.side == 1)).sum()), no_side=int((m & (br.side < 0)).sum()), types=rows)
        tf = {r['cell_type'] for r in out[c]['flywire']['types']}; tm = {r['cell_type'] for r in out[c]['male']['types']}
        out[c]['types_in_both'] = sorted(tf & tm); out[c]['types_flywire_only'] = sorted(tf - tm); out[c]['types_male_only'] = sorted(tm - tf)
    return out


def side_relabel_check():
    """The male side-label rule must not touch the clusters' types (if it does, report it)."""
    ft = [r['type'] for r in json.load(open(os.environ.get('FLYALIGN_SIDEFLIP', 'results/sideflip/results.json')))['flipped']]
    return sorted(set(ft) & set().union(*[set(np.asarray(ma.cell_type, str)[member['male'][c]]) for c in CLUSTERS]))


M = matching()
common = dict(plan='docs/analysis_plan_sexdiff_cases.md', builds={b: BRAIN[b].con.provenance for b in BR}, male_calibration=ma.info.get('calibration'),
              male_side_rule=X.SIDE_RULE, male_side_relabelled_cluster_types=side_relabel_check(), labels=LABELS, da1_types=list(DA1),
              git=subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip())
if a.stage == 'match':
    json.dump(dict(**common, stage='match (step 1, feasibility, before the plan was frozen)', matching=M), open(OUT / 'matching.json', 'w'), indent=1)
    print('wrote', OUT / 'matching.json'); raise SystemExit


def verdict(ds, sign):
    """ds: d per instance.  sign: +1 (male higher predicted), -1 (female higher), 0 (no difference predicted)."""
    ds = np.asarray(ds, float)
    if sign == 0:
        if np.all(np.abs(ds) < LN125): return 'agrees'
        if np.all(np.abs(ds) >= LN2) and len(set(np.sign(ds))) == 1: return 'disagrees'
        return 'indeterminate'
    if np.all(sign * ds >= LN2): return 'agrees'
    if np.all(-sign * ds >= LN2): return 'disagrees'
    return 'indeterminate'


# ---- step 2: wiring of the cVA switch ---------------------------------------------------------------------------------
def wiring():
    res = dict(w_scale=ma.w_scale, parts={})
    for b in BR:
        br = BRAIN[b]; C = abs(br.con.counts).tocsr().astype(np.float64); tot_in = np.asarray(C.sum(0)).ravel(); out_tot = np.asarray(C.sum(1)).ravel()
        da = np.flatnonzero(member[b]['DA1_PN']); scale = br.w_scale if b == 'male' else 1.0
        res.setdefault('da1_output', {})[b] = dict(n=int(len(da)), output_synapses_per_pn=float(out_tot[da].mean()), calibrated=float(out_tot[da].mean() * scale))
        Cd = C[da]
        for c in ('aSP-f', 'aSP-g'):
            for s, sn in enumerate(SIDES):
                i = idx(b, c, s); syn = np.asarray(Cd[:, i].sum(0)).ravel() if len(i) else np.zeros(0)
                res['parts'].setdefault(c, {}).setdefault(sn, {})[b] = dict(
                    n=int(len(i)), da1_synapses_total=float(syn.sum()), per_neuron=float(syn.mean()) if len(i) else None,
                    per_neuron_calibrated=float(syn.mean() * scale) if len(i) else None,
                    share_of_input=float(syn.sum() / tot_in[i].sum()) if len(i) and tot_in[i].sum() > 0 else None,
                    neurons_with_5_or_more=int((syn >= 5).sum()),
                    by_type={t: dict(n=int((np.asarray(br.cell_type, str)[i] == t).sum()), da1_synapses=float(syn[np.asarray(br.cell_type, str)[i] == t].sum()))
                             for t in sorted(set(np.asarray(br.cell_type, str)[i]))})
    pred = {'aSP-f': +1, 'aSP-g': -1}; v = {}
    for c, sg in pred.items():
        P = res['parts'][c]; ok = all(P[s][b]['n'] > 0 for s in SIDES for b in BR)
        if not ok:
            v[c] = dict(predicted_sign=sg, verdict='untestable (cluster absent on a side in one connectome)'); continue
        d = [float(np.log((P[s]['male']['per_neuron_calibrated'] + 1) / (P[s]['flywire']['per_neuron'] + 1))) for s in SIDES]
        d_share = [float(np.log((P[s]['male']['share_of_input'] + 1e-4) / (P[s]['flywire']['share_of_input'] + 1e-4))) for s in SIDES]
        v[c] = dict(predicted_sign=sg, d=d, verdict=verdict(d, sg), d_share_of_input=d_share, verdict_share_of_input_reported_only=verdict(d_share, sg))
    vs = [v[c]['verdict'] for c in pred]
    overall = 'agrees' if all(x == 'agrees' for x in vs) else 'disagrees' if any(x == 'disagrees' for x in vs) else \
        'untestable' if any(x.startswith('untestable') for x in vs) else 'indeterminate'
    res.update(parts_verdict=v, verdict=overall)
    return res


# ---- step 3: pC2l (and pC2m) under Johnston's-organ drive, from the Pacheco runs -------------------------------------
def pc2():
    pr = json.load(open('results/pacheco/results.json')); rate = float(pr['rate_used']); res = dict(rate_used=rate, groups={})
    R = {}
    for b in BR:
        meta = json.load(open(f'results/pacheco/sim/meta_{b}.json')); Mx = sp.load_npz(f'results/pacheco/sim/counts_{b}.npz').tocsr()
        br = BRAIN[b]; assert Mx.shape[1] == br.n, (b, Mx.shape, br.n)
        prov_ok = all(meta['connectome'].get(k) == br.con.provenance.get(k) for k in ('n_neurons', 'n_connections', 'n_synapses'))
        drv = np.load(f'results/pacheco/sim/driven_{b}.npy'); ct = np.asarray(br.cell_type, str)
        rows = [k for k, r in enumerate(meta['rows']) if r['rate'] == rate]; ign = [meta['rows'][k]['ignited_at_step'] for k in rows]
        res.setdefault('runs', {})[b] = dict(trials=len(rows), trials_tripping_guard=int(sum(x is not None for x in ign)), build_matches_run=bool(prov_ok),
                                             n_driven=int(len(drv)), driven_all_jo_a_or_b=bool(np.all(np.char.startswith(ct[drv], 'JO-A') | np.char.startswith(ct[drv], 'JO-B'))),
                                             driven_in_clusters=int(sum(np.isin(drv, np.flatnonzero(member[b][c])).sum() for c in ('pC2l', 'pC2m'))))
        if not prov_ok:
            res['error'] = f'loaded {b} build does not match the Pacheco run; step 3 not computed'; res['verdict'] = 'error'; return res
        keep = [k for k, x in zip(rows, ign) if x is None]; R[b] = np.asarray(Mx[keep].mean(0)).ravel() / meta['seconds']
    groups = {'pC2l': lambda b: {s: idx(b, 'pC2l', s) for s in (0, 1)},
              'AVLP567 (pC2l, matched by name)': lambda b: {s: np.flatnonzero((np.asarray(BRAIN[b].cell_type, str) == 'AVLP567') & (BRAIN[b].side == s)) for s in (0, 1)},
              'pC2m': lambda b: {s: idx(b, 'pC2m', s) for s in (0, 1)}}
    for g, f in groups.items():
        G = {}
        for b in BR:
            I = f(b); G[b] = {SIDES[s]: dict(n=int(len(I[s])), mean_rate_hz=float(R[b][I[s]].mean()) if len(I[s]) else None,
                                               neurons_at_2hz_or_more=int((R[b][I[s]] >= 2).sum()), max_rate_hz=float(R[b][I[s]].max()) if len(I[s]) else None) for s in (0, 1)}
        e = dict(per_connectome=G)
        if all(G[b][s]['n'] > 0 for b in BR for s in SIDES):
            fr, mr = [G['flywire'][s]['mean_rate_hz'] for s in SIDES], [G['male'][s]['mean_rate_hz'] for s in SIDES]
            d = [float(np.log((m + 1) / (f_ + 1))) for m, f_ in zip(mr, fr)]
            active = [max(m, f_) >= 2 for m, f_ in zip(mr, fr)]
            silent_in_one = any(all(G[b][s]['mean_rate_hz'] < 0.5 for s in SIDES) and all(G[other[b]][s]['mean_rate_hz'] >= 2 for s in SIDES) for b in BR)
            e.update(d=d, active_in_both_instances=bool(all(active)), silent_in_one_connectome=bool(silent_in_one),
                     verdict=verdict(d, 0) if all(active) else 'untestable (not driven: below 2 Hz in both connectomes in an instance)')
        else:
            e['verdict'] = 'untestable (absent on a side in one connectome)'
        res['groups'][g] = e
    res['verdict'] = res['groups']['pC2l']['verdict']
    return res


# ---- step 4: conditional items -----------------------------------------------------------------------------------------
def olfactory_condition():
    """Plan step 4: is there an ORN_DA1 drive in the project's results that trips the guard in no instance and leaves at
    least 10 other neurons firing in every instance?  Read from the olfactory pilots (guard 2000 only)."""
    runs = {'100': 'results/modalities_olfactory/pilot_look.json'}
    runs.update({r: f'results/modalities_olfactory_dose/r{r}/pilot_look.json' for r in ('50', '25', '12.5', '6.25')})
    rows = {}
    for r, p in runs.items():
        d = json.load(open(p)); rows[r] = {}
        for inst, v in d.items():
            for it in v.get('items', []):
                if it['id'] == 'ORN_DA1':
                    rows[r][inst] = dict(guard=v['guard'], tripped=it['ignited_at_step'] is not None, other_neurons_active=it['other_neurons_active'])
    usable = [r for r, v in rows.items() if len(v) == 4 and all((not x['tripped']) and x['other_neurons_active'] >= 10 for x in v.values())]
    return dict(orn_da1=rows, usable_rates=usable, testable=bool(usable))


res = dict(**common, stage='all', matching=M, step2_wiring=wiring(), step3_pc2=pc2(), step4_olfactory_condition=olfactory_condition(),
           step4_visual_condition=dict(branch='worktree-agent-a19071972d34ca292', note='set by the plan: stream B channels are photoreceptors R1-6, R7, R8; LC10 is not a channel'))
json.dump(res, open(OUT / 'results.json', 'w'), indent=1)
print('wrote', OUT / 'results.json'); print('step 2:', res['step2_wiring']['verdict'], '| step 3:', res['step3_pc2']['verdict'], '| olfactory testable:', res['step4_olfactory_condition']['testable'])
