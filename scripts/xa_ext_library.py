"""Extension of the stimulus library for the learning curve (docs/analysis_plan_baselines.md): more fitting stimuli
on the same channels and the same folds.  A pure function of the existing library and a seed.  Per fold: every channel
alone `singles` more times, and `n_multi` more mixtures of 2 or 3 channels of that fold; rates uniform 20 to 100 Hz, as in
the main library.  None of the new stimuli is 'reserved' and none is ever used for testing.
-> results/crossanimal_ext/library.json"""
import argparse, json
from pathlib import Path
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('--base', default='results/crossanimal_official/library.json'); ap.add_argument('--out', default='results/crossanimal_ext')
ap.add_argument('--seed', type=int, default=20261203); ap.add_argument('--singles', type=int, default=6); ap.add_argument('--n-multi', type=int, default=60); a = ap.parse_args()
base = json.load(open(a.base)); rng = np.random.default_rng(a.seed); mixtures = []
rate = lambda k: [round(float(r), 1) for r in rng.uniform(20, 100, size=k)]
for f, pool in enumerate(base['folds']):
    for c in pool:
        for rep in range(a.singles):
            mixtures.append(dict(id=f'x{f}s{len(mixtures):04d}', fold=f, kind='single', channels=[c], rates=rate(1)))
    for m in range(a.n_multi):
        k = min(int(rng.choice([2, 3])), len(pool)); cs = sorted(rng.choice(pool, size=k, replace=False).tolist())
        mixtures.append(dict(id=f'x{f}m{len(mixtures):04d}', fold=f, kind='multi', channels=cs, rates=rate(k)))
lib = dict(seed=a.seed, base=a.base, base_seed=base['seed'], channels=base['channels'], folds=base['folds'], mixtures=mixtures)
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); p = out / 'library.json'
if p.exists(): assert json.load(open(p)) == lib, 'library on disk differs'
else: json.dump(lib, open(p, 'w'), indent=1)
print(len(mixtures), 'new stimuli;', sum(m['kind'] == 'single' for m in mixtures), 'single-channel;', 'per fold', [sum(m['fold'] == f for m in mixtures) for f in range(len(base['folds']))])
