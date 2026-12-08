"""Nerve-cord study (docs/analysis_plan_vnc.md), testability step, wiring and annotations only: build both nerve cords,
calibrate, measure the cell-type match, list the channels.  -> results/vnc/build.json"""
import json
import numpy as np
from flyalign.brains import shared_types
import vnc_common as V

B = V.load(); tab = V.channel_table(B); cand = [r['type'] for r in tab if r['candidate']]
out = dict(plan='docs/analysis_plan_vnc.md', brains={k: dict(provenance=b.con.provenance, w_scale=b.w_scale, calibration=b.info.get('calibration'),
                                                            sides=dict(left=int((b.side == 0).sum()), right=int((b.side == 1).sum()), none=int((b.side < 0).sum())),
                                                            superclass={str(u): int(c) for u, c in zip(*np.unique(b.info['superclass'], return_counts=True))}) for k, b in B.items()},
           match=V.match_stats(B), n_eligible_unit_types=int(len(shared_types(*B.values()))), channel_table=tab, candidates=cand, n_candidates=len(cand))
V.RES.mkdir(parents=True, exist_ok=True); json.dump(out, open(V.RES / 'build.json', 'w'), indent=1, default=str)
print(json.dumps(dict(match=out['match'], w_scale={k: v['w_scale'] for k, v in out['brains'].items()}, calibration={k: v['calibration'] for k, v in out['brains'].items()},
                      n_candidates=len(cand), candidates=cand, eligible=out['n_eligible_unit_types']), indent=1, default=str))
for r in tab: print(r)
