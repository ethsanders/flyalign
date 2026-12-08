"""Vision study, testability pilot part 1 (docs/analysis_plan_vision.md; annotations and wiring only, no simulation).
Allowed before the plan is frozen (campaign rule 1: pilots that only decide testability).
Which visual sensory cell types (photoreceptors and any other visual sensory class) exist in FlyWire and in the male
CNS (brain only, official files), with how many neurons per side, how they are labelled (type and subtype columns),
how much output each type has in the model's connectome, with which sign, and onto which cell types.
  FLYALIGN_MALE_SOURCE=official python scripts/vis_feasibility.py  ->  results/vision/feasibility.json
Fixed 2026-12-09: X.load returns a dict {'flywire', 'male'}; the first version unpacked it as a tuple."""
import collections, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, 'scripts'); import xa_common as X

OUT = Path('results/vision'); OUT.mkdir(parents=True, exist_ok=True)
VIS = re.compile(r'^(R\d|R1-6|R7|R8|ocell|OCG|PRN|photo)', re.I)
B = X.load('both'); fw, ma = B['flywire'], B['male']; res = dict(note='testability pilot, annotations and wiring only; no simulation',
                                                              w_scale=dict(flywire=fw.w_scale, male=ma.w_scale, male_calibration=ma.info.get('calibration')))

# ---- FlyWire annotation table, all columns, visual sensory rows --------------------------------------------------
a = pd.read_csv(X.FW_ANNOT, sep='\t', low_memory=False); res['flywire_annotation_columns'] = list(a.columns)
in_model = a['root_id'].isin(fw.con.ids)
vis_fw = a[((a['super_class'] == 'sensory') & (a['cell_class'].fillna('') == 'visual')) | a['cell_type'].fillna('').str.match(VIS)]
sub_cols = [c for c in ('super_class', 'cell_class', 'cell_sub_class', 'cell_type', 'cell_sub_type', 'hemibrain_type', 'top_nt', 'known_nt') if c in a.columns]
g = vis_fw.assign(in_model=in_model[vis_fw.index]).fillna('').groupby(sub_cols + ['side', 'in_model']).size()
res['flywire_visual_annotation_counts'] = [dict(zip(sub_cols + ['side', 'in_model'], map(str, k)), n=int(v)) for k, v in g.items()]
res['flywire_sensory_class_counts'] = {str(k): int(v) for k, v in a[a['super_class'] == 'sensory']['cell_class'].fillna('').value_counts().items()}

# ---- male CNS official annotations, all columns, visual sensory rows ----------------------------------------------
import pyarrow.feather as feather
f_ann = Path(X.MALE_RAW) / 'body-annotations-male-cns-v1.0-minconf-0.5.feather'
m = feather.read_table(f_ann).to_pandas(); res['male_annotation_columns'] = list(m.columns)
sc = m['superclass'].fillna('').astype(str)
res['male_sensory_superclass_counts'] = {str(k): int(v) for k, v in sc[sc.str.contains('sensory')].value_counts().items()}
cls_col = [c for c in ('class', 'subclass') if c in m.columns]
vm = m[(sc.str.contains('sensory') & (m[cls_col[0]].fillna('').astype(str).str.contains('visual|photo|ocell', case=False) if cls_col else False))
       | m['type'].fillna('').astype(str).str.match(VIS) | m['flywireType'].fillna('').astype(str).str.match(VIS)]
mcols = [c for c in ('superclass', 'class', 'subclass', 'type', 'flywireType', 'somaSide', 'rootSide', 'consensusNt', 'predictedNt') if c in m.columns]
g = vm[mcols].fillna('').astype(str).groupby(mcols).size()
res['male_visual_annotation_counts'] = [dict(zip(mcols, k), n=int(v)) for k, v in g.items()]
nt = feather.read_table(Path(X.MALE_RAW) / 'body-neurotransmitters-male-cns-v1.0.feather', columns=['body', 'consensus_nt']).to_pandas().drop_duplicates('body').set_index('body')['consensus_nt']
res['male_visual_consensus_nt'] = {str(t): {str(k): int(v) for k, v in nt.reindex(vm[vm['type'] == t]['bodyId']).fillna('none').value_counts().items()} for t in sorted(vm['type'].fillna('').astype(str).unique())}


# ---- in the model connectomes: output, sign, targets of each visual sensory type ---------------------------------
def wiring_stats(b, types):
    C = b.con.counts.tocsr(); out_abs = np.asarray(abs(C).sum(1)).ravel(); out_sgn = np.asarray(C.sum(1)).ravel(); inp = np.asarray(abs(C).sum(0)).ravel()
    ct = np.asarray(b.cell_type).astype(str); rows = {}
    for t in types:
        for si, s in enumerate(X.SIDES):
            idx = np.flatnonzero((ct == t) & (b.side == si) & b.sensory)
            if len(idx) == 0: continue
            sub = C[idx]; tgt = np.asarray(abs(sub).sum(0)).ravel(); tt = collections.Counter()
            for j in np.flatnonzero(tgt): tt[(ct[j] or '(untyped)') + ('*' if b.sensory[j] else '')] += tgt[j]
            tot = max(sum(tt.values()), 1)
            rows[f'{t}|{s}'] = dict(n=int(len(idx)), n_with_output=int((out_abs[idx] > 0).sum()), out_syn_per_neuron=round(float(out_abs[idx].mean()), 1),
                                    in_syn_per_neuron=round(float(inp[idx].mean()), 1), sign=int(np.sign(out_sgn[idx].sum())),
                                    frac_output_inhibitory=round(float(1 - (out_sgn[idx].sum() + out_abs[idx].sum()) / 2 / max(out_abs[idx].sum(), 1)), 3),
                                    n_target_neurons=int((tgt > 0).sum()), n_target_types=len(tt),
                                    top_targets=[[k, int(v), round(v / tot, 3)] for k, v in tt.most_common(12)])
    return rows


ct_fw = np.asarray(fw.cell_type).astype(str); ct_ma = np.asarray(ma.cell_type).astype(str)
vtypes_fw = sorted(set(ct_fw[fw.sensory & (np.asarray(fw.info['cell_class']).astype(str) == 'visual')]) | {t for t in set(ct_fw[fw.sensory]) if VIS.match(t)})
vtypes_ma = sorted({t for t in set(ct_ma[ma.sensory]) if VIS.match(t)} | set(ct_ma[ma.sensory & np.isin(ct_ma, vtypes_fw)]))
res['model_visual_types'] = dict(flywire=vtypes_fw, male=vtypes_ma)
res['wiring'] = dict(flywire=wiring_stats(fw, vtypes_fw), male=wiring_stats(ma, vtypes_ma))
# male raw 'type' (subtypes) of the neurons the model calls a visual type
mt = m.drop_duplicates('bodyId').set_index('bodyId')['type'].fillna('').astype(str)
sub = collections.Counter()
for t in vtypes_ma:
    for si, s in enumerate(X.SIDES):
        ids = ma.con.ids[(ct_ma == t) & (ma.side == si) & ma.sensory]
        for k, v in mt.reindex(ids).fillna('').value_counts().items(): sub[(t, s, k)] += int(v)
res['male_model_type_to_raw_type'] = [dict(model_type=k[0], side=k[1], raw_type=k[2], n=v) for k, v in sorted(sub.items())]

# ---- channel candidates under the main study's rule with class 'visual' -----------------------------------------
cf, cm = fw.sensory_channels(5), ma.sensory_channels(5); cc = fw.info['cell_class']
res['candidates_main_rule_visual'] = {t: dict(flywire=[len(cf[t][0]), len(cf[t][1])], male=[len(cm[t][0]), len(cm[t][1])])
                                      for t in sorted(set(cf) & set(cm)) if cc[cf[t][0][0]] == 'visual' and 'unclear' not in t}
res['visual_types_5_per_side'] = dict(flywire_only=sorted(t for t in set(cf) - set(cm) if t in vtypes_fw), male_only=sorted(t for t in set(cm) - set(cf) if t in vtypes_ma))
json.dump(res, open(OUT / 'feasibility.json', 'w'), indent=1, default=str)
print('candidates (main rule, class visual):', res['candidates_main_rule_visual'])
print('model visual types:', res['model_visual_types'])
for b in ('flywire', 'male'):
    for k, v in res['wiring'][b].items(): print(b, k, {kk: vv for kk, vv in v.items() if kk != 'top_targets'}, v['top_targets'][:5])
print('male consensus nt:', res['male_visual_consensus_nt'])
print('male annotation columns:', res['male_annotation_columns'])
print('flywire annotation columns:', res['flywire_annotation_columns'])
