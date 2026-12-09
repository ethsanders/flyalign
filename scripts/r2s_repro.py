"""Stream A2, validity check 1 of docs/analysis_plan_revision2_stats.md: the result files rewritten by the capture rerun
against the committed versions (git HEAD).  Standard library only.

    python3 scripts/r2s_repro.py  ->  results/revision2_stats/reproduction.json
"""
import json, subprocess
from pathlib import Path

WALL = ('wall_s', 'wall', 'seconds_wall')


def leaves(x, path=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, path + (str(k),))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, path + (str(i),))
    else:
        yield path, x


def main():
    changed = subprocess.run(['git', 'diff', '--name-only', '--', 'results'], capture_output=True, text=True).stdout.split()
    out = []
    for f in changed:
        if not f.endswith('.json') or 'revision2_stats' in f: continue
        new = json.load(open(f)); old = json.loads(subprocess.run(['git', 'show', f'HEAD:{f}'], capture_output=True, text=True).stdout)
        a, b = dict(leaves(old)), dict(leaves(new)); diffs = []; maxabs = 0.0; maxrel = 0.0; other = []
        for k in set(a) | set(b):
            if k and k[-1] in WALL: continue
            x, y = a.get(k), b.get(k)
            if x == y: continue
            if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool) and not isinstance(y, bool):
                d = abs(x - y); maxabs = max(maxabs, d); maxrel = max(maxrel, d / max(abs(x), abs(y), 1e-300)); diffs.append(('/'.join(k), x, y))
            else:
                other.append(('/'.join(k), x, y))
        diffs.sort(key=lambda t: -abs(t[1] - t[2]))
        out.append(dict(file=f, n_numbers_differing=len(diffs), max_abs_difference=maxabs, max_rel_difference=maxrel, largest=diffs[:5],
                        non_numeric_differences=other[:10], n_non_numeric=len(other)))
    Path('results/revision2_stats').mkdir(parents=True, exist_ok=True)
    json.dump(dict(files=out, identical_apart_from_wall_clock=[f for f in changed if f.endswith('.json') and not any(o['file'] == f for o in out)]),
              open('results/revision2_stats/reproduction.json', 'w'), indent=1)
    for o in out: print(o['file'], o['n_numbers_differing'], 'max abs', o['max_abs_difference'], 'non-numeric', o['n_non_numeric'])


if __name__ == '__main__':
    main()
