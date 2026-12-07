"""EXPLORATORY, post hoc: which positive female-versus-male predictions (results/sexpred, relabelled) involve a cell type
that still matches FlyWire better with left and right exchanged after the relabelling (results/sideflip_wiring_matched).
Standard library only.  -> docs/sexpred_ambiguity_check.md"""
import json
R = json.load(open('results/sexpred/results.json')); AD = {r['type']: r for r in json.load(open('results/sideflip_wiring_matched/results.json'))['flipped']}; A = set(AD)
base = lambda g: g.split(' (')[0]
L = ['# Female-versus-male predictions against the side labels that remain ambiguous (exploratory, post hoc)', '',
     'Written by `scripts/xa_sexpred_ambig.py` from `results/sexpred/results.json` (relabelled run) and `results/sideflip_wiring_matched/results.json` '
     f"({len(A)} male cell types that still match FlyWire better with left and right exchanged after the relabelling of `docs/analysis_plan_sidefix.md`). Not part of a frozen plan.", '',
     '| # | channel | cell type | female Hz | male Hz | ambiguous: the cell type | ambiguous: among its three main inputs |', '|---|---|---|---|---|---|---|']
n_self = n_in = 0
for i, r in enumerate(R['positives'], 1):
    s = base(r['group']) in A; ins = [base(x) for x in r.get('inputs_driving_the_difference', []) if base(x) in A]
    n_self += s; n_in += bool(ins)
    L.append(f"| {i} | {r['channel']} | {r['group']} | {' / '.join('%g' % v for v in r['rate_female'])} | {' / '.join('%g' % v for v in r['rate_male'])} | {'yes' if s else ''} | {', '.join(ins)} |")
q = {base(r['group']) for r in R['silent_in_one']}
L += ['', f"**{R['n_positive']} positives: {n_self} are themselves an ambiguous type; {n_in} list an ambiguous type among their three main inputs.** "
      f"Of the {len(q)} cell types still silent in one connectome, {len(q & A)} are ambiguous types.", '',
      'Reading: after the relabelling the positives no longer rest on cell types that were silent only because of their side label; '
      'the ones listed above with an ambiguous input should be checked by hand before they are offered for an experiment.', '']
det = []
for i, r in enumerate(R['positives'], 1):
    for k, x in enumerate(r.get('inputs_driving_the_difference', []), 1):
        t = base(x)
        if t in A:
            d = AD[t]; det.append(f"- #{i} {r['group']} ({r['channel']}): {t} is main input {k} of {len(r['inputs_driving_the_difference'])}; neurons left/right FlyWire "
                                  f"{'/'.join('%g' % v for v in d['n_fw'])}, male {'/'.join('%g' % v for v in d['n_male'])}; input match as labelled {d['r_same']}, exchanged {d['r_swapped']}.")
if det:
    L += ['## Ambiguous inputs in detail', ''] + det + ['', 'These predictions are offered with lower confidence: part of the wiring difference behind them may be a side-label or matching error in one input type.', '']
open('docs/sexpred_ambiguity_check.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print('positives', R['n_positive'], '| self', n_self, '| input', n_in, '| silent ambiguous', len(q & A), 'of', len(q))
