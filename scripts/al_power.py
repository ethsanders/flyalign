"""DESIGN CALCULATION for a comparison of connectome variation with recorded variation between flies in the antennal
lobe (draft plan: docs/draft_plan_recorded_al.md).  No connectome and no recording is read; everything is simulated.

Question: if glomeruli whose wiring varies more between animals really do vary more between flies in their recorded
responses, how often would a rank test over G glomeruli detect it, when the wiring variation of each glomerulus has to
be estimated from only K reconstructed animals?

Model: per glomerulus a true log wiring SD ~ N(0, tau); the true log SD of the recorded response between flies has
correlation rho with it; the wiring SD is estimated as the sample SD of K normal draws; the recorded SD as the sample
SD over F flies.  Test: Spearman, one-sided, alpha 0.05.   -> results/antennal_lobe/power.json"""
import json
from pathlib import Path
import numpy as np
from scipy import stats

rng = np.random.default_rng(20261201); REPS = 4000; OUT = Path('results/antennal_lobe'); OUT.mkdir(parents=True, exist_ok=True)
rows = []
for G in (7, 13, 20, 42):
    for K in (3, 4, 7):
        for tau in (0.3, 0.5):
            for rho in (0.0, 0.3, 0.5, 0.7, 0.9):
                hit = 0
                for _ in range(REPS):
                    a = rng.normal(0, tau, G); b = rho * a + np.sqrt(1 - rho ** 2) * rng.normal(0, tau, G)
                    sw = (rng.normal(0, 1, (K, G)) * np.exp(a)).std(0, ddof=1); sr = (rng.normal(0, 1, (14, G)) * np.exp(b)).std(0, ddof=1)
                    r = stats.spearmanr(sw, sr); hit += (r.statistic > 0) and (r.pvalue / 2 < 0.05)
                rows.append(dict(glomeruli=G, animals=K, tau=tau, rho=rho, power=round(hit / REPS, 3)))
json.dump(dict(reps=REPS, flies=14, alpha_one_sided=0.05, rows=rows), open(OUT / 'power.json', 'w'), indent=1)
for tau in (0.3, 0.5):
    print(f'\ntau = {tau} (spread of log SD between glomeruli); rows: glomeruli, animals; columns: true rho 0, 0.3, 0.5, 0.7, 0.9')
    for G in (7, 13, 20, 42):
        for K in (3, 4, 7):
            print(f'| {G} | {K} | ' + ' | '.join(f"{next(r['power'] for r in rows if (r['glomeruli'], r['animals'], r['tau'], r['rho']) == (G, K, tau, rho)):.2f}" for rho in (0.0, 0.3, 0.5, 0.7, 0.9)) + ' |')
