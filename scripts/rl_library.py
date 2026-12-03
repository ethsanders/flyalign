"""docs/analysis_plan_replib.md: further stimulus libraries, each a pure function of the main study's channel list and a seed.
Writes results/replib/s<seed>/library.json; if one exists it must be identical."""
import argparse, json
from pathlib import Path
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--seeds', type=int, nargs='+', required=True); ap.add_argument('--main', default='results/crossanimal_official/library.json')
ap.add_argument('--out', default='results/replib'); a = ap.parse_args()
main = json.load(open(a.main)); sets = lambda L: {(m['fold'], tuple(m['channels'])) for m in L['mixtures']}; chans = lambda L: {tuple(m['channels']) for m in L['mixtures']}
for s in a.seeds:
    assert s != main['seed'], 'the seed of the main study'
    lib = X.build_library(main['channels'], seed=s); lib['channels_from'] = a.main
    assert lib['channels'] == sorted(main['channels']) and len(lib['mixtures']) == len(main['mixtures']) and lib['folds'] != main['folds']
    d = Path(a.out) / f's{s}'; d.mkdir(parents=True, exist_ok=True); p = d / 'library.json'
    if p.exists(): assert json.load(open(p)) == lib, f'{p} differs'
    else: json.dump(lib, open(p, 'w'), indent=1)
    print(s, len(lib['mixtures']), 'stimuli;', len(sets(lib)), 'channel sets, of which', len(chans(lib) & chans(main)), 'use a combination of channels that the main library also has; folds', lib['folds'])
