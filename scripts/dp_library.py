"""Stimulus libraries of the depth study (docs/analysis_plan_depth.md).  Pure functions of the official channel folds and a seed.
  python scripts/dp_library.py pilot   ->  results/depth/pilot_C1 .. pilot_C4/library.json   (one block each, seed 20261211 + k)
  python scripts/dp_library.py main    ->  results/depth/main/library.json  (condition and number of blocks from results/depth/pilot.json)"""
import json, sys
from pathlib import Path
import dp_common as DP

OUT = Path('results/depth')
if sys.argv[1] == 'pilot':
    for k, c in enumerate(DP.CONDITIONS):
        d = OUT / f'pilot_{c}'; d.mkdir(parents=True, exist_ok=True)
        L = DP.library(c, 1, DP.PILOT_SEED + k, 'p'); json.dump(L, open(d / 'library.json', 'w'), indent=1)
        print(c, len(L['mixtures']), 'stimuli,', L['seconds'], 's,', L['rate_range'], 'Hz')
elif sys.argv[1] == 'main':
    P = json.load(open(OUT / 'pilot.json'))['decision']
    if P['condition'] is None: sys.exit('pilot decided: no admissible condition; no main library (plan, pilot rule)')
    d = OUT / 'main'; d.mkdir(parents=True, exist_ok=True)
    L = DP.library(P['condition'], P['n_blocks'], DP.MAIN_SEED, 'd'); json.dump(L, open(d / 'library.json', 'w'), indent=1)
    print(P['condition'], len(L['mixtures']), 'stimuli,', L['seconds'], 's,', L['rate_range'], 'Hz')
