"""Hemibrain study: inspection of the type match and the draw of candidate central channels (annotations and wiring
only; no activity).  Rule (docs/analysis_plan_hemibrain.md), parallel to docs/analysis_plan_central.md: a label is
eligible if it is matched (FlyWire and hemibrain), has no 'unclear' in its name, no neuron of it is sensory in any of
the three brains, every neuron of it has a side in every brain, it has at least five neurons on each side in FlyWire,
at least five on the right in the hemibrain (all non-cropped) and at least five on the right in the male CNS, and
every one of its neurons is net excitatory in every brain.  40 are drawn without replacement with seed 20261209.
  python scripts/hb_pick.py --out results/hemibrain/driven_types.json"""
import argparse, json, os
from pathlib import Path
import numpy as np
assert not os.environ.get('FLYALIGN_HB_DRIVEN') and not os.environ.get('FLYALIGN_XA_DRIVEN'), 'the pick must run without driven types'
import hb_common as H

ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(H.RES / 'driven_types.json')); ap.add_argument('--n', type=int, default=40); ap.add_argument('--seed', type=int, default=20261209)
a = ap.parse_args()
B = H.load(); fw, hb, ma = B['flywire'], B['hemibrain'], B['male']; whole = H.hb_whole_types(hb)
need = dict(flywire=(0, 1), hemibrain=(1,), male=(1,)); per = {}
for name, b in B.items():
    out = np.asarray(b.con.counts.sum(1)).ravel(); ct = np.asarray(b.cell_type, dtype=str); d = {}
    for t in np.unique(ct):
        if t == '' or 'unclear' in t or t.startswith('hb:'): continue
        m = ct == t
        if (m & b.sensory).any() or (b.side[m] < 0).any() or not (out[m] > 0).all(): continue
        k = [int((m & (b.side == s)).sum()) for s in (0, 1)]
        if all(k[s] >= 5 for s in need[name]): d[t] = k
    per[name] = d
elig = sorted(set(per['flywire']) & set(per['hemibrain']) & set(per['male']) & whole)
rng = np.random.default_rng(a.seed); pick = sorted(rng.choice(elig, size=min(a.n, len(elig)), replace=False).tolist())
types = H.universe(B); ue = H.unit_eligible(B, types); tab = hb.info['type_components']
hct = np.asarray(hb.info['hemibrain_type'], dtype=str); cr = np.asarray(hb.info['cropped'], bool); typed = hct != ''
matched = np.array([not t.startswith('hb:') for t in np.asarray(hb.cell_type, dtype=str)]) & typed
insp = dict(
    hemibrain=dict(neurons=int(hb.n), noncropped=int((~cr).sum()), typed=int(typed.sum()), typed_noncropped=int((typed & ~cr).sum()),
                   typed_matched_to_flywire=int(matched.sum()), side_right=int((hb.side == 1).sum()), side_left=int((hb.side == 0).sum()), side_none=int((hb.side < 0).sum()),
                   typed_right_noncropped=int((typed & ~cr & (hb.side == 1)).sum()), sensory=int(hb.sensory.sum()), provenance=hb.con.provenance, calibration=hb.info['calibration']),
    hemibrain_types=int(len(set(hct[typed]))), hemibrain_types_matched=int(len({h for r in tab for h in r['hemibrain']} & set(hct[typed]))),
    components=dict(n=len(tab), one_to_one=sum(len(r['flywire']) == 1 and len(r['hemibrain']) == 1 for r in tab),
                    largest=max((len(r['flywire']) + len(r['hemibrain']) for r in tab), default=0),
                    largest_labels=sorted(tab, key=lambda r: -(len(r['flywire']) + len(r['hemibrain'])))[:5]),
    unit_eligible_labels=int(ue.sum()), male_calibration=ma.info['calibration'],
    eligible_per_brain={k: len(v) for k, v in per.items()}, n_eligible_channels=len(elig))
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
json.dump(dict(rule='docs/analysis_plan_hemibrain.md (as docs/analysis_plan_central.md, adapted)', seed=a.seed, n_eligible=len(elig), eligible=elig, types=pick,
               neurons={t: {k: per[k][t] for k in per} for t in pick}, inspection=insp), open(a.out, 'w'), indent=1)
print(json.dumps(insp, indent=1, default=str)[:6000]); print(len(elig), 'eligible central labels;', len(pick), 'drawn:', pick)
