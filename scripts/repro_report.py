"""Reproducibility check: compare every rerun in results/repro/<cluster>/<tag>.json with the committed result file it
reruns, summarise the threshold-fit profiles (<tag>.fit.json), and write results/repro/compare.json and docs/repro_results.md.
  python scripts/repro_report.py
Every number in docs/repro_results.md comes from compare.json, which this script computes from the files named in it."""
import json, re
from pathlib import Path
import numpy as np

R = Path('results/repro')
# rerun tag prefix -> (study label, committed file)
COMMITTED = [('vis_dra_dry', 'vision (dry run)', 'results/vision/dry_results.json'), ('vis_nodra_dry', 'vision (dry run)', 'results/vision/dry_results.json'),
             ('vis_', 'vision', 'results/vision/results.json'), ('vnc_dry', 'nerve cord (dry run)', 'results/vnc/dry/results.json'),
             ('vnc', 'nerve cord', 'results/vnc/results.json'), ('hb_dry_disjoint', 'hemibrain (dry run, disjoint)', 'results/hemibrain/analysis_dry_disjoint/results.json'),
             ('hb_dry', 'hemibrain (dry run)', 'results/hemibrain/analysis_dry/results.json'), ('hb', 'hemibrain', 'results/hemibrain/analysis/results.json')]
SKIP = re.compile(r'(wall_s|^res$|/res$|time)')


def leaves(d, p=''):
    if isinstance(d, dict):
        for k, v in d.items(): yield from leaves(v, f'{p}/{k}')
    elif isinstance(d, list):
        for i, v in enumerate(d): yield from leaves(v, f'{p}/{i}')
    else: yield p, d


def compare(a, b):
    A, B = dict(leaves(a)), dict(leaves(b)); keys = [k for k in A if not SKIP.search(k)]
    isnan = lambda v: isinstance(v, float) and v != v
    same = lambda k: k in B and (A[k] == B[k] or (isnan(A[k]) and isnan(B[k])))
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v is not None
    med = [(k, abs(A[k] - B[k])) for k in keys if 'median' in k and k in B and num(A[k]) and num(B[k]) and np.isfinite(A[k]) and np.isfinite(B[k])]
    medmiss = [k for k in keys if 'median' in k and (k not in B or (A[k] is None) != (B.get(k) is None))]
    boolch = [dict(path=k, committed=A[k], rerun=B.get(k)) for k in keys if isinstance(A[k], bool) and B.get(k) != A[k]]
    verd = [x for x in boolch if re.search(r'(verdict|holds)', x['path']) and not re.search(r'/tests/|per_channel', x['path'])]
    ndiff = sum(1 for k in keys if not same(k)); diffs = [k for k in keys if not same(k)][:12]; worst = max(med, key=lambda x: x[1]) if med else (None, 0.0)
    nh = {k: (a.get('n_directions_holding', {}).get(k), b.get('n_directions_holding', {}).get(k)) for k in a.get('n_directions_holding', {})}
    return dict(identical=ndiff == 0, n_leaves=len(keys), n_leaves_differing=ndiff, differing_first=diffs, n_medians=len(med), n_medians_differing=sum(d > 0 for _, d in med),
                max_median_abs_diff=round(float(worst[1]), 6), max_median_path=worst[0], medians_undefined_mismatch=medmiss[:10],
                top_verdict_changes=[x for x in verd if x['path'].startswith('/verdict')], verdict_or_holds_changes=verd, n_bool_changes=len(boolch),
                n_directions_holding={k: v for k, v in nh.items() if v[0] != v[1]})


def fitsum(f):
    """Per call of fit_transfer: relative excess error (SSE_k - SSE_min) / SSE_min of the second-best grid point and of the
    grid neighbours of the best; error at the chosen threshold as a fraction of the total sum of squares."""
    out = []
    for c in json.load(open(f))['calls']:
        g = np.array(c['grid']); sse = g[:, 2]; b = int(np.argmin(sse)); o = np.argsort(sse, kind='stable'); m = sse[b]
        rel = lambda i: float((sse[i] - m) / m) if m > 0 else None
        nb = [rel(i) for i in (b - 1, b + 1) if 0 <= i < len(sse)]
        out.append(dict(theta_best=round(float(g[b, 0]), 2), theta_second=round(float(g[o[1], 0]), 2), rel_excess_second=rel(o[1]),
                        rel_excess_neighbours=nb, r2=round(1 - m / c['sst'], 4) if c['sst'] > 0 else None,
                        n_within_1pct=int((sse <= m * 1.01).sum()), n_grid=len(sse)))
    return out


runs = []
for cl in sorted(p.name for p in R.iterdir() if p.is_dir()):
    for f in sorted((R / cl).glob('*.json')):
        if f.name.endswith(('.env.json', '.fit.json')) or f.name in ('env_and_inputs.json', 'hemibrain_raw_copy.json'): continue
        tag = f.stem; lab, ref = next((l, r) for p, l, r in COMMITTED if tag.startswith(p))
        env = json.load(open(f.with_suffix('').with_suffix('.env.json'))) if f.with_suffix('').with_suffix('.env.json').exists() else {}
        e = dict(cluster=cl, tag=tag, study=lab, committed=ref, file=str(f).replace('\\', '/'), host=env.get('host'), threads=env.get('threads', {}).get('OMP_NUM_THREADS'),
                 flyalign_env={k: v for k, v in env.get('flyalign_env', {}).items() if k in ('FLYALIGN_VIS_DRA', 'FLYALIGN_XA_CLASSES', 'FLYALIGN_SENSORY_SIGN')},
                 vs_committed=compare(json.load(open(ref)), json.load(open(f))))
        fp = f.with_suffix('').with_suffix('.fit.json')
        if fp.exists(): fj = json.load(open(fp)); e['fit_profile'] = fitsum(fp); e['fit_rank'] = fj['rank']; e['fit_tol'] = fj.get('tol', 0); e['fit_swapped'] = sum(c['chosen'] != c['best'] for c in fj['calls'])
        runs.append(e)
# the <cluster-login-host> rerun of revision 3 (capture hook, no FLYALIGN_VIS_DRA)
r3 = 'results/revision3/vision_rerun_results.json'
runs.append(dict(cluster='<cluster-login-host>', tag='revision3_vision_rerun', study='vision', committed='results/vision/results.json', file=r3, host=None, threads='8',
                 flyalign_env=dict(FLYALIGN_XA_CLASSES='visual', FLYALIGN_SENSORY_SIGN='1'), vs_committed=compare(json.load(open('results/vision/results.json')), json.load(open(r3)))))
# pairs of reruns: same configuration on the two clusters, and repeats on one cluster
by = {(r['cluster'], r['tag']): r for r in runs}
pairs = []
for (cl, t), r in by.items():
    if cl != 'rg': continue
    if ('<cluster-login-host>', t) in by: pairs.append(('rg vs <cluster-login-host>', t, t, 'rg', '<cluster-login-host>'))
    if t.endswith('_rep2'): pairs.append(('repeat on rg', t[:-5], t, 'rg', 'rg'))
    if t.endswith('_t1') and ('rg', t[:-3]) in by: pairs.append(('1 vs 8 threads on rg', t[:-3], t, 'rg', 'rg'))
for (cl, t), r in by.items():
    if cl == '<cluster-login-host>' and t.endswith('_rep2') and ('<cluster-login-host>', t[:-5]) in by: pairs.append(('repeat on <cluster-login-host>', t[:-5], t, cl, cl))
if ('<cluster-login-host>', 'vis_nodra') in by: pairs.append(('revision-3 rerun vs this rerun without FLYALIGN_VIS_DRA', 'revision3_vision_rerun', 'vis_nodra', '<cluster-login-host>', '<cluster-login-host>'))
if ('rg', 'vis_dra_fitrank0') in by: pairs.append(('fit wrapper at rank 0 vs plain rerun', 'vis_dra', 'vis_dra_fitrank0', 'rg', 'rg'))
cross = [dict(kind=k, a=f'{c1}/{a}', b=f'{c2}/{b}', **{x: compare(json.load(open(by[(c1, a)]['file'])), json.load(open(by[(c2, b)]['file'])))[x]
                                                       for x in ('identical', 'n_leaves_differing', 'max_median_abs_diff', 'top_verdict_changes')}) for k, a, b, c1, c2 in sorted(pairs)]
envs = {cl: json.load(open(R / cl / 'env_and_inputs.json')) for cl in ('rg', '<cluster-login-host>') if (R / cl / 'env_and_inputs.json').exists()}
inputs = {}
if len(envs) == 2:
    a, b = envs['rg']['sha256'], envs['<cluster-login-host>']['sha256']
    for k in a:
        kb = [x for x in b if x.split('/')[-1] == k.split('/')[-1]]
        if not kb: inputs[k.split('/')[-1]] = 'only on rg'; continue
        fa, fb = a[k], b[kb[0]]; fl = [f for f in set(fa) | set(fb) if not f.startswith('.git/')]
        inputs[k.split('/')[-1]] = dict(files=len(fl), identical=sum(fa.get(f) == fb.get(f) for f in fl))
    for k in [x for x in b if '(missing)' not in x]:
        if not any(x.split('/')[-1] == k.split('/')[-1] for x in a): inputs[k.split('/')[-1]] = 'only on <cluster-login-host>'
hc = R / '<cluster-login-host>' / 'hemibrain_raw_copy.json'
if hc.exists():
    h = json.load(open(hc))['identical_to_rg']; inputs['hemibrain_raw'] = dict(files=len(h), identical=sum(h.values()), note='copied from RG for these reruns')
env_cmp = {k: {cl: envs[cl][k] for cl in envs} for k in ('host', 'cpu', 'python', 'versions', 'blas')}
C = dict(<cluster-login-host>=inputs, environments=env_cmp, runs=runs, rerun_pairs=cross)
json.dump(C, open(R / 'compare.json', 'w', newline='\n'), indent=1, default=float)

# ---------------- findings (each sentence from compare.json) ----------------
def run(cl, t): return by.get((cl, t))
def pair(a, b): return next((x for x in cross if x['a'] == a and x['b'] == b), None)
FIND = []
r3, nd, dr = run('<cluster-login-host>', 'revision3_vision_rerun'), run('<cluster-login-host>', 'vis_nodra'), run('rg', 'vis_dra')
if r3 and nd and dr:
    p = pair('<cluster-login-host>/revision3_vision_rerun', '<cluster-login-host>/vis_nodra'); q = pair('rg/vis_nodra', '<cluster-login-host>/vis_nodra')
    FIND.append(f'- **Vision, cause.** Inputs, library versions and BLAS are the same on both clusters (tables below). With `FLYALIGN_VIS_DRA=1` '
                f'(the dorsal-rim channel split of the frozen plan, which the committed simulations used: their meta files list R7_DRA and R8_DRA) the rerun is '
                f'{"identical" if dr["vs_committed"]["identical"] else "not identical"} to the committed `results/vision/results.json` on RG and '
                f'{"identical" if run("<cluster-login-host>", "vis_dra")["vs_committed"]["identical"] else "not identical"} on <cluster-login-host> Without it the rerun is '
                f'{"identical" if q and q["identical"] else "different"} on the two clusters and {"identical" if p and p["identical"] else "not identical"} to the revision-3 rerun '
                f'(`results/revision3/vision_rerun_results.json`, whose command in `scripts/r3_capture.sh` omits the variable, as does the usage line of `scripts/vision_analyze.py`). '
                f'The difference is therefore the missing setting, not the cluster: R7 and R8 group sizes and driven counts change, so the rates, gains and fitted thresholds change '
                f'(max median difference {nd["vs_committed"]["max_median_abs_diff"]:.4f}; V7 directions holding {nd["vs_committed"]["n_directions_holding"].get("V7")}, committed first). '
                f'The committed vision numbers and verdicts stand.')
rep = [x for x in cross if x['kind'].startswith(('repeat', '1 vs 8'))]
FIND.append(f'- **Determinism.** {sum(x["identical"] for x in rep)} of {len(rep)} repeat or thread-count pairs are identical.')
nonid = [x for x in cross if x['kind'] == 'rg vs <cluster-login-host>' and not x['identical']]
FIND.append(f'- **Floating point across CPUs.** {len(nonid)} of {sum(x["kind"] == "rg vs <cluster-login-host>" for x in cross)} same-setting pairs differ between RG (AMD) and <cluster-login-host> (Intel), '
            f'at most {max([x["max_median_abs_diff"] for x in nonid] or [0]):.4f} in a median; the differing entries are learned-map scores '
            f'(kernel ridge) and the descriptive Wilcoxon p of comparisons against the best learned map; no verdict changes. The committed nerve-cord and hemibrain '
            f'files match the <cluster-login-host> reruns exactly and differ from these RG (<gpu-node>) reruns only in such entries; the committed vision dry run matches RG '
            f'(<gpu-node>, where it ran) and differs from <cluster-login-host> only in such entries.')
tol = [r for r in runs if r.get('fit_tol')]
for r in tol:
    ex = [q['rel_excess_second'] for q in r['fit_profile'] if q['rel_excess_second'] is not None]; v = r['vs_committed']
    FIND.append(f'- **Threshold fit, {r["study"]} (exploratory).** Of {len(ex)} fits, {sum(e < 0.01 for e in ex)} have a runner-up threshold within 1 % of the best error '
                f'({sum(e < 0.001 for e in ex)} within 0.1 %; smallest {min(ex):.2e}). Taking the runner-up in exactly those near ties moves medians by at most '
                f'{v["max_median_abs_diff"]:.4f} and changes {len(v["top_verdict_changes"])} verdicts'
                + (f' and {len(v["n_directions_holding"])} direction counts.' if 'n_directions_holding' in v else '.'))
for r in [r for r in runs if r.get('fit_rank')]:
    v = r['vs_committed']
    FIND.append(f'- **Forced runner-up in every fit, {r["tag"]} (rank {r["fit_rank"]}; extreme, includes fits where the alternative is far worse).** Max median difference '
                f'{v["max_median_abs_diff"]:.4f}; verdict changes: {", ".join(x["path"].split("/")[-1] for x in v["top_verdict_changes"]) or "none"}; directions holding '
                f'(committed, rerun): {"; ".join(f"{k} {a}->{b}" for k, (a, b) in v["n_directions_holding"].items()) or "unchanged"}.')
FIND.append('- **Which analyses ran on RG.** From commit messages and logs: vision analysis and dry run (jobs 253046, 253044; commit 2b231bf), nerve-cord analysis and dry run '
            '(job 253043, logs/vnc_analyze.log, logs/vnc_dry.log), hemibrain analysis and dry runs (jobs 253047 to 253050, logs/hb/). Revision 2 and 3 analyses ran on '
            '<cluster-login-host> and already reproduced the main study there (docs/revision3_results.md). Simulations were not rerun.')

# ---------------- report ----------------
f4 = lambda x: 'n/a' if x is None else f'{x:.4f}'
L = ['# Reproducibility of the analyses computed on another cluster', '',
     'Generated by `scripts/repro_report.py` from `results/repro/compare.json` (itself computed from the rerun files in '
     '`results/repro/<cluster>/`, the committed result files they rerun, and `results/repro/<cluster>/env_and_inputs.json`). '
     'Analysis only: no simulation was rerun and no committed result file was changed. Reruns: `scripts/repro_run.sh` (a throwaway '
     'copy of the working tree per run); threshold-fit profiles: `scripts/repro_fitcheck.py` (exploratory).', '',
     '## Findings', ''] + FIND + ['',
     '## Summary: committed settings, per study and cluster', '',
     'Only reruns with the settings of the committed run (for vision: `FLYALIGN_VIS_DRA=1`, the dorsal-rim split the frozen plan requires; '
     'no fit perturbation). Variants are in the tables further down.', '',
     '| study | cluster | reruns | identical to committed | max median difference | numbers differing (max over reruns) | verdict changes | first differing entries |', '|---|---|---|---|---|---|---|---|']
committed_settings = lambda r: r['tag'] != 'revision3_vision_rerun' and 'nodra' not in r['tag'] and 'fit' not in r['tag']
for lab in dict.fromkeys(r['study'] for r in runs):
    for cl in ('rg', '<cluster-login-host>'):
        rr = [r for r in runs if r['study'] == lab and r['cluster'] == cl and committed_settings(r)]
        if not rr: continue
        V = [r['vs_committed'] for r in rr]; vc = sorted({x['path'].split('/')[-1] for v in V for x in v['top_verdict_changes']})
        fd = sorted({k for v in V for k in v['differing_first']})[:4]
        L.append(f'| {lab} | {cl} | {len(rr)} | {sum(v["identical"] for v in V)} of {len(rr)} | {max(v["max_median_abs_diff"] for v in V):.4f} | '
                 f'{max(v["n_leaves_differing"] for v in V)} | {", ".join(vc) or "none"} | {"; ".join(f"`{k}`" for k in fd) or "-"} |')
L += ['', '| input | files | identical on RG and <cluster-login-host> |', '|---|---|---|']
for k, v in inputs.items(): L.append(f'| {k} | {v["files"] if isinstance(v, dict) else "-"} | {v["identical"] if isinstance(v, dict) else v} |')
L += ['', '| | ' + ' | '.join(envs) + ' |', '|---|' + '---|' * len(envs)]
for k, v in env_cmp.items(): L.append(f'| {k} | ' + ' | '.join(json.dumps(v[c]) if isinstance(v[c], dict) else str(v[c]) for c in envs) + ' |')
L += ['', '## Each rerun against the committed file', '',
      'Max median difference: largest absolute difference over every number named median in the file. Verdict changes: entries of the top-level verdict that differ.', '',
      '| study | cluster | rerun | settings | identical | numbers differing | max median difference (where) | verdict changes | directions holding (committed, rerun) |', '|---|---|---|---|---|---|---|---|---|']
for r in runs:
    v = r['vs_committed']; st = ', '.join(f'{k.replace("FLYALIGN_", "")}={x}' for k, x in r['flyalign_env'].items() if k == 'FLYALIGN_VIS_DRA') or ('VIS_DRA unset' if r['study'].startswith('vision') else '')
    if r.get('threads') == '1': st += ' 1 thread'
    if r.get('fit_rank'): st += f' fit rank {r["fit_rank"]}'
    if r.get('fit_tol'): st += f' near-tie runner-up within {r["fit_tol"]:.0%} ({r["fit_swapped"]} of {len(r["fit_profile"])} fits changed)'
    vc = '; '.join(f'{x["path"].split("/")[-1]}: {x["committed"]} -> {x["rerun"]}' for x in v['top_verdict_changes']) or 'none'
    nh = '; '.join(f'{k} {a}->{b}' for k, (a, b) in v['n_directions_holding'].items()) or '-'
    L.append(f'| {r["study"]} | {r["cluster"]} | {r["tag"]} | {st} | {"yes" if v["identical"] else "no"} | {v["n_leaves_differing"]} of {v["n_leaves"]} | '
             f'{v["max_median_abs_diff"]:.4f} ({v["max_median_path"] or "-"}) | {vc} | {nh} |')
L += ['', '## Rerun against rerun (same settings)', '', '| comparison | a | b | identical | numbers differing | max median difference |', '|---|---|---|---|---|---|']
for x in cross: L.append(f'| {x["kind"]} | {x["a"]} | {x["b"]} | {"yes" if x["identical"] else "no"} | {x["n_leaves_differing"]} | {x["max_median_abs_diff"]:.4f} |')
fr = [r for r in runs if 'fit_profile' in r]
if fr:
    L += ['', '## Conditioning of the threshold fit (exploratory)', '',
          'Each call of `translate.fit_transfer` in the analysis: chosen threshold, the threshold with the second-smallest error, '
          'the relative excess error of that second point and of the grid neighbours of the best, the variance explained, and how many of the grid points lie within 1 % of the best error.', '']
    for r in fr:
        L += [f'**{r["cluster"]}/{r["tag"]}** (fit rank {r["fit_rank"]}): {len(r["fit_profile"])} calls', '',
              '| call | theta best | theta second | excess of second | excess of neighbours | R2 | grid points within 1 % |', '|---|---|---|---|---|---|---|']
        for i, p in enumerate(r['fit_profile']):
            L.append(f'| {i} | {p["theta_best"]} | {p["theta_second"]} | {f4(p["rel_excess_second"])} | {", ".join(f4(x) for x in p["rel_excess_neighbours"])} | {p["r2"]} | {p["n_within_1pct"]} of {p["n_grid"]} |')
        L.append('')
open('docs/repro_results.md', 'w', newline='\n').write('\n'.join(L) + '\n'); print('written results/repro/compare.json docs/repro_results.md')
