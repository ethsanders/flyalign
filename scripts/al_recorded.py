"""Connectome variation against recorded variation between flies, antennal lobe: analysis and results document, as
frozen in docs/analysis_plan_recorded_al.md.
  python -I scripts/al_recorded.py --zip <odor-loci-of-individuality.zip> [--dry]
Reads results/antennal_lobe/inspect.json (wiring) and the recordings inside the archive (never unpacked).
-> results/antennal_lobe/recorded.json, docs/recorded_al_results.md      (--dry: results/antennal_lobe/dry/, amplitudes random)"""
import argparse, collections, io, json, re, zipfile
from pathlib import Path
import numpy as np, scipy.io as sio
from scipy import stats

ap = argparse.ArgumentParser(); ap.add_argument('--zip', required=True); ap.add_argument('--dry', action='store_true'); a = ap.parse_args()
OUT = Path('results/antennal_lobe') / ('dry' if a.dry else ''); OUT.mkdir(parents=True, exist_ok=True); DOC = (OUT / 'recorded_al_results.md') if a.dry else Path('docs/recorded_al_results.md')
ANIMALS = ('flywire', 'male', 'banc'); SIDES = ('left', 'right'); NM = dict(flywire='FlyWire', male='male CNS', banc='BANC')
ODOURS = (2, 3, 4, 6, 7, 12)            # 0-based: odours 3, 4, 5, 7, 8, 13 of the plan
MIN_FLIES, MIN_GLOM, NPERM, SEED = 10, 7, 200_000, 20261201
DEVIATIONS = ['Two details the plan did not fix: where a response to one of the six odours is missing, the amplitude is the mean over the odours present (count given above); '
              'S1 is computed for every analysed glomerulus that has at least one fly with both lobes and one pair of repeats in a lobe.',
              'One described quantity is post hoc: P1 with the number of flies partialled out. In the dry run (every amplitude a random number, as the plan provides) the estimated spread came out larger for glomeruli labelled in few flies, '
              'so the number of flies is a possible confound, and I meant to add this quantity before the real run. Through my error (an edit that failed without my noticing before I launched the run) the real run was made with the script as committed at `d48e9eb`, '
              'which implements the plan without the addition; the quantity was computed afterwards, with the planned results already seen. The planned tests were not changed: rerunning reproduces them exactly (fixed seed).',
              'No other deviations.']

# ---- wiring ---------------------------------------------------------------------------------------------------------
INS = json.load(open('results/antennal_lobe/inspect.json'))
def wiring(per_pn=True):
    z = {}; v = collections.defaultdict(dict); why = collections.defaultdict(list)
    for an in ANIMALS:
        G = INS[an]['glomeruli']
        for si, s in enumerate(SIDES):
            lx = {g: np.log(e[s]['orn_to_pn'] / (e['pn'][si] if per_pn else 1.0)) for g, e in G.items() if e['pn'][si] >= 1 and e[s]['orn_to_pn'] > 0}
            med = float(np.median(list(lx.values()))); z[(an, s)] = {g: x - med for g, x in lx.items()}
        for g, e in G.items():
            lobes = [z[(an, s)][g] for s in SIDES if g in z[(an, s)]]
            if min(e['orn']) < 5: why[g].append(f"{NM[an]}: receptor neurons {e['orn'][0]} / {e['orn'][1]}")
            elif not lobes: why[g].append(f'{NM[an]}: no valid lobe')
            else: v[g][an] = float(np.mean(lobes))
    allg = sorted(set().union(*(set(INS[an]['glomeruli']) for an in ANIMALS)))
    for g in allg:
        for an in ANIMALS:
            if g not in INS[an]['glomeruli']: why[g].append(f'{NM[an]}: type absent')
    spread = {g: float(np.std([v[g][an] for an in ANIMALS], ddof=1)) for g in allg if len(v[g]) == 3}
    two = {g: abs(v[g]['flywire'] - v[g]['male']) for g in spread}
    lr = {}
    for g in spread:
        d = [abs(z[(an, 'left')][g] - z[(an, 'right')][g]) for an in ANIMALS if g in z[(an, 'left')] and g in z[(an, 'right')]]
        if d: lr[g] = float(np.mean(d))
    return dict(v=v, spread=spread, two=two, lr=lr, why=why)
W = wiring(True); W4 = wiring(False)

# ---- recordings -----------------------------------------------------------------------------------------------------
zf = zipfile.ZipFile(a.zip); A0 = 'odor-loci-of-individuality/OLOI_experiments/PN_analysis/allData/'; pat = re.compile(r'^(\d{6})_fly0*(\d+)_([lr])_([12])$')
folders = collections.defaultdict(list)
for i in zf.infolist():
    if i.filename.startswith(A0) and not i.is_dir(): folders[i.filename[len(A0):].split('/')[0]].append(i.filename)
rng = np.random.default_rng(SEED); rows = []; notes = collections.Counter()
for d, files in sorted(folders.items()):
    m = pat.match(d)
    if not m: notes['folders not parsed'] += 1; continue
    lab = [f for f in files if f.endswith('manualLabels.mat')]; resp = [f for f in files if 'clusterResponses' in f and not f.endswith('manualLabels.mat')]
    if len(lab) != 1 or len(resp) != 1: notes['folders without exactly one response and one label file'] += 1; continue
    L = sio.loadmat(io.BytesIO(zf.read(lab[0])))['clusterLabels'].ravel(); labels = [str(x.ravel()[0]).strip() if x.size else '' for x in L]
    g = np.asarray(sio.loadmat(io.BytesIO(zf.read(resp[0])))['grnResponse'], float)
    if g.shape[0] != 13 or g.shape[2] < 9 or g.shape[1] != len(labels): notes['recordings with unexpected array shape'] += 1; continue
    with np.errstate(all='ignore'):
        r = np.nanmax(g[:, :, 5:9] - np.nanmedian(g[:, :, 0:5], axis=2, keepdims=True), axis=2)        # (13 odours, clusters), as in evaluate_allData.m
        amp = np.nanmean(r[list(ODOURS)], axis=0); notes['cluster amplitudes with a missing odour'] += int((np.isnan(r[list(ODOURS)]).any(0) & np.isfinite(amp)).sum())
    named = collections.defaultdict(list)
    for c, l in enumerate(labels):
        if l and not l.isdigit() and np.isfinite(amp[c]): named[l].append(amp[c])
    notes['recordings read'] += 1; notes['recordings with a repeated label'] += any(len(x) > 1 for x in named.values())
    fly = m.group(1) + '_' + m.group(2)
    for l, x in named.items(): rows.append((fly, m.group(3), int(m.group(4)), l, float(rng.lognormal(0, 0.5)) if a.dry else float(np.mean(x))))
rec_key = lambda r: (r[0], r[1], r[2])
recmed = {}                                                                    # S3: per-recording median over named glomeruli
for k in {rec_key(r) for r in rows}:
    x = [r[4] for r in rows if rec_key(r) == k]
    if len(x) >= 3 and np.median(x) > 0: recmed[k] = float(np.median(x))
notes['recordings unusable for S3 (fewer than 3 named glomeruli or non-positive median)'] = len({rec_key(r) for r in rows}) - len(recmed)

def recorded(g, norm=False):
    R = [(r[0], r[1], r[2], r[4] / recmed[rec_key(r)] if norm else r[4]) for r in rows if r[3] == g and (not norm or rec_key(r) in recmed)]
    by = collections.defaultdict(list)
    for f, l, k, x in R: by[f].append(x)
    k = len(by); N = len(R); out = dict(flies=k, recordings=N)
    if k < 2 or N == k: return out
    fm = np.array([np.mean(x) for x in by.values()]); n = np.array([len(x) for x in by.values()]); grand = np.mean([x for f, l, kk, x in R])
    msb = float((n * (fm - grand) ** 2).sum() / (k - 1)); msw = float(sum(((np.array(x) - np.mean(x)) ** 2).sum() for x in by.values()) / (N - k)); n0 = (N - (n ** 2).sum() / N) / (k - 1)
    s2 = (msb - msw) / n0; mean = float(fm.mean()); out.update(mean_amplitude=mean, var_between_flies=float(s2), var_within_fly=msw)
    if mean > 0: out['spread'] = float(np.sqrt(max(s2, 0.0)) / mean)
    # S1: between-lobe component within a fly
    lobe = collections.defaultdict(list)
    for f, l, kk, x in R: lobe[(f, l)].append(x)
    pairs = [(x[0] - x[1]) ** 2 / 2 for x in lobe.values() if len(x) == 2]; both = [f for f in by if (f, 'l') in lobe and (f, 'r') in lobe]
    out.update(flies_with_both_lobes=len(both), repeat_pairs=len(pairs))
    if both and pairs and mean > 0:
        d2 = np.mean([(np.mean(lobe[(f, 'l')]) - np.mean(lobe[(f, 'r')])) ** 2 for f in both]); c = np.mean([1 / len(lobe[(f, 'l')]) + 1 / len(lobe[(f, 'r')]) for f in both])
        s2l = (d2 - np.mean(pairs) * c) / 2; out.update(var_repeat=float(np.mean(pairs)), var_between_lobes=float(s2l), spread_left_right=float(np.sqrt(max(s2l, 0.0)) / mean))
    return out

labels_all = sorted({r[3] for r in rows}); REC = {g: recorded(g) for g in labels_all}; REC3 = {g: recorded(g, True) for g in labels_all}
excluded = {}
for g in labels_all:
    if REC[g]['flies'] < MIN_FLIES: excluded[g] = f"labelled in {REC[g]['flies']} flies"
    elif g not in W['spread']: excluded[g] = 'wiring: ' + ('; '.join(W['why'][g]) or 'not a receptor-neuron type in the connectomes')
    elif 'spread' not in REC[g]: excluded[g] = 'mean amplitude not positive' if 'mean_amplitude' in REC[g] else 'no fly recorded more than once'
GL = [g for g in labels_all if g not in excluded]

def test(x, y, seed=SEED):
    x, y = np.asarray(x, float), np.asarray(y, float); n = len(x)
    if n < 4: return dict(n=n)
    rx, ry = stats.rankdata(x), stats.rankdata(y); rho = float(np.corrcoef(rx, ry)[0, 1]) if rx.std() > 0 and ry.std() > 0 else float('nan')
    if not np.isfinite(rho): return dict(n=n, rho=None)
    g = np.random.default_rng(seed); ge = 0; rxc = (rx - rx.mean()) / rx.std(); ryc = (ry - ry.mean()) / ry.std()
    for _ in range(NPERM // 20000):
        P = g.permuted(np.tile(rxc, (20000, 1)), axis=1); ge += int(((P @ ryc) / n >= rho - 1e-12).sum())
    loo = [float(np.corrcoef(stats.rankdata(np.delete(x, i)), stats.rankdata(np.delete(y, i)))[0, 1]) for i in range(n)] if n >= 5 else []
    return dict(n=n, rho=round(rho, 4), p_one_sided=float((ge + 1) / (NPERM + 1)), leave_one_out=[round(min(loo), 3), round(max(loo), 3)] if loo else None)
def partial(x, y, c):
    rx, ry, rc = (stats.rankdata(np.asarray(t, float)) for t in (x, y, c)); res = lambda u: u - np.polyval(np.polyfit(rc, u, 1), rc); u, w = res(rx), res(ry)
    return round(float(np.corrcoef(u, w)[0, 1]), 4) if u.std() > 0 and w.std() > 0 else None

S = dict(plan='docs/analysis_plan_recorded_al.md', dry_run=bool(a.dry), notes=dict(notes), flies=len({r[0] for r in rows}), glomeruli_analysed=GL, excluded=excluded)
testable = len(GL) >= MIN_GLOM; S['testable'] = testable
if testable:
    ws = [W['spread'][g] for g in GL]; rs = [REC[g]['spread'] for g in GL]; amp = [REC[g]['mean_amplitude'] for g in GL]
    S['P1'] = test(ws, rs); S['P1']['holds'] = bool(S['P1'].get('rho') is not None and S['P1']['rho'] > 0 and S['P1']['p_one_sided'] < 0.05)
    g1 = [g for g in GL if g in W['lr'] and 'spread_left_right' in REC[g]]; S['S1_left_right'] = dict(test([W['lr'][g] for g in g1], [REC[g]['spread_left_right'] for g in g1]), glomeruli=g1)
    S['S2_flywire_male_only'] = test([W['two'][g] for g in GL], rs)
    g3 = [g for g in GL if 'spread' in REC3[g]]; S['S3_recording_normalised'] = dict(test([W['spread'][g] for g in g3], [REC3[g]['spread'] for g in g3]), glomeruli=g3)
    g4 = [g for g in GL if g in W4['spread']]; S['S4_total_synapses'] = dict(test([W4['spread'][g] for g in g4], [REC[g]['spread'] for g in g4]), glomeruli=g4)
    S['described'] = dict(recorded_spread_vs_mean_amplitude=test(amp, rs).get('rho'), recorded_spread_vs_number_of_flies=test([REC[g]['flies'] for g in GL], rs).get('rho'),
                          wiring_spread_vs_mean_amplitude=test(amp, ws).get('rho'), P1_with_mean_amplitude_partialled_out=partial(ws, rs, amp))
    nfl = [REC[g]['flies'] for g in GL]; S['post_hoc'] = dict(wiring_spread_vs_number_of_flies=test(nfl, ws).get('rho'), P1_with_number_of_flies_partialled_out=partial(ws, rs, nfl))
S['per_glomerulus'] = {g: dict(REC[g], wiring_animal_values={an: round(W['v'][g][an], 4) for an in ANIMALS if an in W['v'].get(g, {})}, wiring_spread=W['spread'].get(g), wiring_left_right=W['lr'].get(g),
                               wiring_flywire_male=W['two'].get(g), spread_recording_normalised=REC3[g].get('spread')) for g in labels_all}
json.dump(S, open(OUT / 'recorded.json', 'w'), indent=1)

# ---- document -------------------------------------------------------------------------------------------------------
POW = {(r['glomeruli'], r['animals'], r['tau'], r['rho']): r['power'] for r in json.load(open('results/antennal_lobe/power.json'))['rows']}
f3 = lambda x: '' if x is None else f'{x:.3f}'; fp = lambda p: f'{p:.3f}' if p >= 0.001 else f'{p:.1e}'
def table(head, body): return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in body])
def line(name, t): return [name, t.get('n', ''), f3(t.get('rho')), fp(t['p_one_sided']) if 'p_one_sided' in t else '', (f"{t['leave_one_out'][0]:.3f} to {t['leave_one_out'][1]:.3f}" if t.get('leave_one_out') else '')]
L = []; w = L.append
w('# Connectome variation against recorded variation between flies, antennal lobe: results\n')
if a.dry: w('**DRY RUN: every amplitude is a random number. Nothing here is a result.**\n')
w('Plan: `docs/analysis_plan_recorded_al.md` (frozen before any recorded response value was analysed). Written by `scripts/al_recorded.py` from `results/antennal_lobe/inspect.json` (wiring of FlyWire, male CNS, BANC) and the projection-neuron recordings of Churgin et al. 2025 (`PN_analysis/allData`). '
  'A secondary analysis with low power, as the plan states.\n')
w(f"Recordings read: {notes['recordings read']} of {len(folders)} folders, {S['flies']} flies; {notes['recordings with a repeated label']} recordings had a label on two clusters (averaged); {notes['cluster amplitudes with a missing odour']} cluster amplitudes were taken over fewer than six odours because a response was missing. Skipped: {notes['recordings with unexpected array shape']} whose response array does not match its label file, {notes['folders not parsed']} with an unparsed folder name, {notes['folders without exactly one response and one label file']} without exactly one response and one label file.\n")
if not testable:
    w(f'**Outcome: not testable.** {len(GL)} glomeruli meet the inclusion rule; the plan requires {MIN_GLOM}. Nothing was computed.\n')
else:
    t = S['P1']; n = t['n']; gk = min((7, 13, 20, 42), key=lambda k: abs(k - n)); pw = [POW[(gk, 3, tau, 0.7)] for tau in (0.3, 0.5)]
    if t['holds']: w(f"**Outcome: P1 held.** Over {n} glomeruli the recorded spread between flies increases with the wiring spread between the three connectomes: Spearman rho = {t['rho']:.3f}, one-sided permutation p = {fp(t['p_one_sided'])}. "
                     'This is consistent with wiring differences contributing to the differences between flies and does not establish it (see the limits below).\n')
    else: w(f"**Outcome: P1 did not hold. No relation was detected** between the wiring spread of a glomerulus across the three connectomes and its recorded spread between flies: over {n} glomeruli Spearman rho = {t['rho']:.3f}, one-sided permutation p = {fp(t['p_one_sided'])}. "
            f"**Given the power of this test this is uninformative**: in the design calculation a true rank relation of 0.7 is detected in {min(pw):.0%} to {max(pw):.0%} of cases with {gk} glomeruli and three animals. The claim is unchanged.\n")
    w(table(['test', 'glomeruli', 'Spearman rho', 'one-sided p', 'rho with one glomerulus left out'],
            [line('**P1** wiring spread (three animals) against recorded spread between flies', S['P1']), line('S1 left against right: wiring difference between lobes against recorded between-lobe component', S['S1_left_right']),
             line('S2 as P1, wiring spread from FlyWire and male only', S['S2_flywire_male_only']), line('S3 as P1, amplitudes divided by the recording median', S['S3_recording_normalised']), line('S4 as P1, total synapses instead of per projection neuron', S['S4_total_synapses'])]) + '\n')
    D = S['described']
    w(f"The secondary tests are reported as planned and none is a substitute for P1. Described, not tested: rank correlation of recorded spread with mean amplitude {f3(D['recorded_spread_vs_mean_amplitude'])}, with the number of flies {f3(D['recorded_spread_vs_number_of_flies'])}; "
      f"of wiring spread with mean amplitude {f3(D['wiring_spread_vs_mean_amplitude'])}; P1 with mean amplitude partialled out {f3(D['P1_with_mean_amplitude_partialled_out'])}. "
      f"Post hoc (see deviations): rank correlation of wiring spread with the number of flies {f3(S['post_hoc']['wiring_spread_vs_number_of_flies'])}; P1 with the number of flies partialled out {f3(S['post_hoc']['P1_with_number_of_flies_partialled_out'])}.\n")
w('## Glomeruli analysed\n')
w(table(['glomerulus', 'flies', 'recordings', 'mean amplitude (dF/F)', 'recorded spread between flies (CV)', 'between-lobe spread within a fly', 'wiring value: ' + ', '.join(NM[an] for an in ANIMALS), 'wiring spread', 'wiring left-right'],
        [[g, REC[g]['flies'], REC[g]['recordings'], f3(REC[g]['mean_amplitude']), f3(REC[g]['spread']), f3(REC[g].get('spread_left_right')), ', '.join(f"{W['v'][g][an]:+.2f}" for an in ANIMALS), f3(W['spread'][g]), f3(W['lr'].get(g))] for g in GL]) + '\n')
w('Wiring value: log of the receptor-to-projection-neuron synapses per projection neuron, relative to the median glomerulus of the same lobe, averaged over the valid lobes of the animal. A recorded spread of 0 means the variation between flies was no larger than the variation inside a fly.\n')
w('## Labelled glomeruli not analysed\n')
w(table(['glomerulus', 'reason'], [[g, r] for g, r in excluded.items()]) + '\n')
w('## Limits (from the plan)\n')
w('- Calcium in a glomerulus is not the spike rate of a cell type. Flies differ in expression, preparation, imaging depth and segmentation as well as in wiring, and those differences can depend on the glomerulus.')
w('- The three connectomes differ in sex, imaging method and reconstruction as well as in the animal; receptor-neuron reconstruction is uneven in the male and BANC data. A spread from three values is very noisy.')
w('- Churgin et al. 2025 already related variation between flies to an antennal-lobe model whose wiring was resampled from one connectome. What is added here is the use of measured differences between connectomes.')
w('- No fly here has a connectome. Nothing is predicted for an individual.\n')
w('## Deviations from the plan\n')
for dv in DEVIATIONS: w('- ' + dv)
with open(DOC, 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(L) + '\n')
print('dry' if a.dry else 'REAL', '| recordings', notes['recordings read'], '| flies', S['flies'], '| analysed', len(GL), GL, '| testable', testable)
print('notes', dict(notes)); print('excluded', excluded)
if testable: print({k: v for k, v in S.items() if k[:2] in ('P1', 'S1', 'S2', 'S3', 'S4')}); print(S['described'])
