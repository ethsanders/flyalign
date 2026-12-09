"""Stream A2: inventory of the captured tests (no new statistic is computed here).

For every record written by scripts/r2s_hook/sitecustomize.py, finds where its p-value sits in the result files of
that stage (exact float match, with the median as a tie-breaker) and lists: stage, result file, JSON path, direction,
how the original test aggregated stimuli, n, median, p.  Used to build the test list of
docs/analysis_plan_revision2_stats.md and, after the run, by scripts/r2s_analyze.py.

    python scripts/r2s_inventory.py [--cap results/revision2_stats/capture] [--out results/revision2_stats/inventory.json]
"""
import argparse, glob, json
from pathlib import Path
import numpy as np

FILES = dict(main=['results/crossanimal_official/results.json'], mismatchA=['results/crossanimal_official_mismatch_A/results.json'],
             mismatchB=['results/crossanimal_official_mismatch_B/results.json'], controls=['results/controls/results.json'],
             revision=['results/revision/results.json'], change=['results/change/results.json'], shuffle=['results/shuffle/results.json'],
             coarse=['results/coarse/results.json'], matching=['results/matching/results.json'], recon=['results/recon/results.json'],
             syndet=['results/syndet/results.json'], edgesplit=['results/edgesplit/results.json'],
             central=['results/central/results.json', 'results/central/controls/results.json', 'results/central/change/results.json'],
             modelclass=[f'results/modelclass_{c}/results.json' for c in ('het', 'het_indep', 'cond', 'rate')],
             replib=sorted(glob.glob('results/replib/s*/results.json') + glob.glob('results/replib/s*/controls/results.json')),
             calib=sorted(glob.glob('results/calib/m*_*/results.json') + glob.glob('results/calib/m*_*/controls/results.json')),
             baselines=sorted(glob.glob('results/baselines/pair_*.json')), learners=sorted(glob.glob('results/learners/pair_*.json')),
             metrics=sorted(glob.glob('results/metrics/pair_*.json')), banc=sorted(glob.glob('results/threeanimal2_sensory/results_*.json')),
             xstim=['results/xstim/results.json'])


def leaves(x, path=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, path + (str(k),))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, path + (i,))
    else:
        yield path, x


def get(x, path):
    for k in path: x = x[k]
    return x


def locate(p, med, docs):
    """All (file, path) whose leaf equals p exactly and that are not 1.0/0.0 placeholders; ranked by a sibling median."""
    if p in (1.0, 0.0) or p is None: return []
    hits = []
    for f, d in docs.items():
        for path, v in leaves(d):
            if isinstance(v, float) and v == p:
                par = get(d, path[:-1]); sib = None
                if isinstance(par, dict):
                    for mk in ('median', 'median_gain', 'median_difference', 'median_diff'):
                        if isinstance(par.get(mk), (int, float)): sib = par[mk]; break
                hits.append(dict(file=f, path=list(path[:-1]), sibling_median=sib, median_match=None if sib is None or med is None else abs(sib - round(med, 4)) < 6e-5))
    good = [h for h in hits if h['median_match'] is not False]
    return good if good else hits


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cap', default='results/revision2_stats/capture'); ap.add_argument('--out', default='results/revision2_stats/inventory.json')
    a = ap.parse_args(); inv = []
    for stage_dir in sorted(Path(a.cap).iterdir()):
        st = stage_dir.name; docs = {f: json.load(open(f)) for f in FILES.get(st, []) if Path(f).exists()}
        for npz in sorted(stage_dir.glob('*.npz')):
            z = np.load(npz, allow_pickle=False); meta = json.loads(str(z['meta']))
            for i, r in enumerate(meta['records']):
                loc = locate(r.get('p'), r.get('median'), docs)
                inv.append(dict(stage=st, capture=npz.name, index=i, script=meta['script'], argv=meta['argv'][1:], env={k: v for k, v in meta['env'].items() if k in ('FLYALIGN_MALE_WMULT', 'FLYALIGN_XA_RES', 'FLYALIGN_XA_DRIVEN')},
                                direction=r.get('direction'), keys=r.get('keys'), agg=r.get('agg'), D_name=r.get('D_name'), mask_name=r.get('mask_name'), n=r.get('n'),
                                median=r.get('median'), p=r.get('p'), vec=r.get('vec'), error=r.get('error'), call=(r.get('frames') or [[None] * 4])[min(2, len(r.get('frames') or [1]) - 1)][3],
                                where=[[h['file']] + h['path'] for h in loc]))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True); json.dump(inv, open(a.out, 'w'), indent=1)
    n = len(inv); nm = sum(1 for r in inv if r['agg']); nw = sum(1 for r in inv if r['where'])
    print(f'{n} tests captured; {nm} with a recovered per-stimulus vector; {nw} located in a result file')
    from collections import Counter
    print(Counter((r['stage'], r['agg']) for r in inv))


if __name__ == '__main__':
    main()
