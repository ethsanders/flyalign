"""Pre-registered predictions of female-versus-male response differences, exactly as frozen in docs/analysis_plan_sexpred.md.
Analysis only, on existing simulations.  FlyWire is the female connectome, the male CNS the male one.
  FLYALIGN_MALE_SOURCE=official python scripts/xa_sexpred.py --out results/sexpred [--dry]
-> <out>/results.json, then docs/sexpred_predictions.md (or <out>/predictions_dry.md with --dry)"""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import Brain, frame_order
from flyalign import translate as tr_
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results/sexpred'); ap.add_argument('--dry', action='store_true'); a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
OFF = Path('results/crossanimal_official'); LN2, LN125 = np.log(2.0), np.log(1.25); ACT = 2.0; PSEUDO = 1.0
B = X.load('both'); fw, ma = B['flywire'], B['male']; v6 = Brain.flywire(X.FW_DATA, X.FW_ANNOT, version='630')
types = np.array(sorted((set(fw.cell_type) | set(ma.cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in (fw, ma):
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t]); PM = {k: b.group_matrix(types, 'all') for k, b in (('fw', fw), ('ma', ma), ('v6', v6))}
rng_dry = np.random.default_rng(0)


def per_channel(folder, tag, pkey, side, lib, drop=None):
    """{channel: mean group rate (2T,) over single-channel stimuli and trials}, stimulus-centred frame; ignited stimuli and those in `drop` left out.
    With --dry the male rows are reassigned to other stimuli before averaging (applied by the caller through `perm`)."""
    P, n = PM[pkey]; meta = json.load(open(Path(folder) / f'meta_{tag}_{side}.json')); M = sp.load_npz(Path(folder) / f'counts_{tag}_{side}.npz').tocsr().astype(float)
    assert M.shape[1] == P.shape[0], (folder, tag, M.shape, P.shape)
    G = (np.asarray((M @ P).todense()) / np.maximum(n, 1) / meta['seconds'])[:, frame_order(T, X.SIDES.index(side))]
    G = G.reshape(len(meta['items']), meta['trials'], 2 * T).mean(1)
    return {it['id']: (G[k], it['ignited_at_step'] is not None) for k, it in enumerate(meta['items'])}


def pair_d(fsrc, msrc, lib, side, perm=False):
    """d[channel] = ln((male + 1) / (female + 1)) per group, from the single-channel stimuli of the library, both connectomes on the same stimuli."""
    F = per_channel(*fsrc, side, lib); Mm = per_channel(*msrc, side, lib); ids = [m['id'] for m in lib['mixtures'] if m['id'] in F and m['id'] in Mm]
    if perm and a.dry:
        q = rng_dry.permutation(len(ids)); Mm = {ids[i]: Mm[ids[q[i]]] for i in range(len(ids))}
    fs, ms = {}, {}
    for m in lib['mixtures']:
        if m['kind'] != 'single' or m['id'] not in F or m['id'] not in Mm or F[m['id']][1] or Mm[m['id']][1]: continue
        c = m['channels'][0]; fs.setdefault(c, []).append(F[m['id']][0]); ms.setdefault(c, []).append(Mm[m['id']][0])
    return {c: dict(f=np.mean(fs[c], 0), m=np.mean(ms[c], 0)) for c in fs}
dlog = lambda r: np.log((r['m'] + PSEUDO) / (r['f'] + PSEUDO))

lib0 = json.load(open(OFF / 'library.json')); CH = lib0['channels']
SRC = {}                                                                                   # name -> {side: {channel: dict(f, m)}}
def add(name, folder_f, tag_f, pf, folder_m, tag_m, pm, libpath, perm=True):
    lib = json.load(open(libpath)); SRC[name] = {s: pair_d((folder_f, tag_f, pf), (folder_m, tag_m, pm), lib, s, perm) for s in X.SIDES}
add('main', OFF, 'flywire', 'fw', OFF, 'male', 'ma', OFF / 'library.json')
for s in sorted(p for p in Path('results/replib').glob('s*') if p.is_dir()): add(f'replib_{s.name}', s, 'flywire', 'fw', s, 'male', 'ma', s / 'library.json')
for c in ('het', 'het_indep', 'cond', 'rate'): add(f'modelclass_{c}', f'results/modelclass_{c}', 'flywire', 'fw', f'results/modelclass_{c}', 'male', 'ma', f'results/modelclass_{c}/library.json')
for x in ('0.85', '1.2'): add(f'calib_{x}', OFF, 'flywire', 'fw', f'results/calib/sim_m{x}', 'male', 'ma', OFF / 'library.json')
add('same_detector', 'results/syndet', 'fwP1', 'fw', 'results/syndet', 'maleP', 'ma', OFF / 'library.json')
add('floor_proofreading', 'results/recon', 'flywire630', 'v6', OFF, 'flywire', 'fw', OFF / 'library.json', perm=False)    # female v630 against female v783
add('floor_detector', 'results/syndet', 'fwP', 'fw', OFF, 'flywire', 'fw', OFF / 'library.json', perm=False)              # Princeton against Buhmann synapses, same female
REPL = [k for k in SRC if k.startswith('replib_')]; MC = [k for k in SRC if k.startswith('modelclass_')]

# ---- W-diff's predicted direction for each (channel, group), female -> male, fitted on the folds that do not contain the channel
fold_of = {c: f for f, pool in enumerate(lib0['folds']) for c in pool}; mixtures = lib0['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures])
inst = {}
for bname, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
    for si, s in enumerate(X.SIDES):
        meta = json.load(open(OFF / f'meta_{bname}_{s}.json')); M = sp.load_npz(OFF / f'counts_{bname}_{s}.npz').tocsr().astype(float); o = frame_order(T, si)
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T).mean(1)
        inst[(bname, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
WD, MECH = {}, {}
for s in X.SIDES:
    A, Bt = inst[('flywire', s)], inst[('male', s)]; ok = ~(A['ign'] | Bt['ign']); U = np.ones(2 * T, bool) & elig
    Ds = tr_.drive(A['F'], A['S'], A['n'])[:, U]; WD[s], MECH[s] = {}, {}
    for c in CH:
        f = fold_of[c]; fit = ok & (fold != f) & (kind != 'reserved'); th, sl = tr_.fit_transfer(Ds[fit], A['F'][fit][:, U])
        sel = np.array([ok[i] and mixtures[i]['kind'] == 'single' and mixtures[i]['channels'] == [c] for i in range(nm)])
        if not sel.any(): continue
        yh = np.full(2 * T, np.nan); yh[U] = tr_.wiring_predict(A['F'][sel], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff').mean(0)
        WD[s][c] = np.log((yh + PSEUDO) / (A['F'][sel].mean(0) + PSEUDO))
        x = A['F'][sel].mean(0); dS = (Bt['S'].multiply(1.0 / np.maximum(Bt['n'], 1)) - A['S'].multiply(1.0 / np.maximum(A['n'], 1))).tocsc()
        MECH[s][c] = (x, dS)                                                              # change in drive onto group g from presynaptic group p: x[p] * dS[p, g]
gname = lambda g: f"{types[g % T]} ({'stimulated side' if g < T else 'other side'})"

# ---- criteria (docs/analysis_plan_sexpred.md)
DALL = {s: np.array([dlog(SRC['main'][s][c]) for c in CH if c in SRC['main'][s]]) for s in X.SIDES}; CIDX = {s: [c for c in CH if c in SRC['main'][s]] for s in X.SIDES}
def specificity(s, c, g):
    """d of (c, g) minus the median d of g over the other channels: how far the difference is specific to channel c."""
    i = CIDX[s].index(c); o = np.delete(DALL[s][:, g], i); return float(DALL[s][i, g] - np.median(o))
BOTH = {s: np.minimum(np.max([SRC['main'][s][c]['f'] for c in CIDX[s]], 0), np.max([SRC['main'][s][c]['m'] for c in CIDX[s]], 0)) >= ACT for s in X.SIDES}   # responds (>= ACT) to some channel in each connectome
rows = []
for c in CH:
    if not all(c in SRC['main'][s] for s in X.SIDES): continue
    for g in np.flatnonzero(elig):
        dm = [float(dlog(SRC['main'][s][c])[g]) for s in X.SIDES]; act = [float(max(SRC['main'][s][c]['m'][g], SRC['main'][s][c]['f'][g])) for s in X.SIDES]
        if min(act) < ACT: continue
        get = lambda k: [float(dlog(SRC[k][s][c])[g]) for s in X.SIDES if c in SRC[k][s]]
        rep = [v for k in REPL for v in get(k)]; mc = {k: get(k) for k in MC}; cal = [v for k in ('calib_0.85', 'calib_1.2') for v in get(k)]; sd = get('same_detector')
        floor = max([abs(v) for k in ('floor_proofreading', 'floor_detector') for v in get(k)] or [0.0])
        wd = [float(WD[s][c][g]) for s in X.SIDES if c in WD[s]]
        sg = np.sign(dm[0])
        pos = dict(P1=bool(np.sign(dm[1]) == sg and min(abs(v) for v in dm) >= LN2),
                   P2_replib=bool(len(rep) and sum(np.sign(v) == sg for v in rep) >= 0.8 * len(rep)),
                   P2_modelclass=bool(sum(1 for v in mc.values() if v and all(np.sign(x) == sg for x in v)) >= 3),
                   P2_calib=bool(len(cal) and all(np.sign(v) == sg for v in cal)), P2_same_detector=bool(len(sd) and all(np.sign(v) == sg for v in sd)),
                   P3_floor=bool(min(abs(v) for v in dm) > 2 * floor), P4_wiring=bool(len(wd) == 2 and all(np.sign(v) == sg for v in wd)))
        sp_ = [specificity(s, c, g) for s in X.SIDES]; P5 = bool(all(np.sign(v) == sg and abs(v) >= LN2 for v in sp_))
        null = bool(max(abs(v) for v in dm) < LN125 and (not rep or sum(abs(v) < LN125 for v in rep) >= 0.8 * len(rep)) and floor < np.log(1.5))
        rows.append(dict(channel=c, group=gname(g), g=int(g), d_main=[round(v, 3) for v in dm], rate_female=[round(float(SRC['main'][s][c]['f'][g]), 2) for s in X.SIDES],
                         rate_male=[round(float(SRC['main'][s][c]['m'][g]), 2) for s in X.SIDES], d_replib_range=[round(min(rep), 3), round(max(rep), 3)] if rep else None,
                         d_floor_max=round(floor, 3), d_wiring=[round(v, 3) for v in wd], conservative=round(min(abs(v) for v in dm + rep), 3) if rep else round(min(abs(v) for v in dm), 3),
                         specificity=[round(v, 3) for v in sp_], checks=dict(pos, P5_channel_specific=P5, P6_responds_in_both=bool(all(BOTH[s][g] for s in X.SIDES))), positive=bool(all(pos.values()) and P5 and all(BOTH[s][g] for s in X.SIDES)),
                         cell_type_wide=bool(all(pos.values()) and not P5 and all(BOTH[s][g] for s in X.SIDES)), silent_in_one=bool(all(pos.values()) and not all(BOTH[s][g] for s in X.SIDES)), null=null))
P = sorted([r for r in rows if r['positive']], key=lambda r: -r['conservative']); N = [r for r in rows if r['null']]; W = sorted([r for r in rows if r['cell_type_wide']], key=lambda r: -r['conservative']); Q = sorted([r for r in rows if r['silent_in_one']], key=lambda r: -r['conservative'])
for r in P[:40]:                                                                            # mechanism: presynaptic groups whose change in input moves the drive in the predicted direction, both sides
    tot = {}
    for s in X.SIDES:
        x, dS = MECH[s][r['channel']]; col = np.asarray(dS[:, r['g']].todense()).ravel() * x
        for p in np.flatnonzero(col): tot[p] = tot.get(p, 0.0) + col[p]
    sgn = np.sign(r['d_main'][0]); top = sorted((p for p in tot if np.sign(tot[p]) == sgn), key=lambda p: -abs(tot[p]))[:3]
    r['inputs_driving_the_difference'] = [gname(p) for p in top]
cnt = {k: int(sum(r['checks'][k] for r in rows)) for k in rows[0]['checks']} if rows else {}
def screen(name):
    """Count of (channel, group) passing the single-simulation screen (P1, P5, P6, activity) for one pair of simulations.  Applied to the
    female-versus-male pair and to two female-versus-female pairs (reconstruction v630 against v783; Princeton against Buhmann synapses),
    where no sex difference exists: the control counts estimate how many screen passes differences other than sex produce."""
    S_ = SRC[name]; ch = [c for c in CH if all(c in S_[s] for s in X.SIDES)]
    D = {s: np.array([dlog(S_[s][c]) for c in ch]) for s in X.SIDES}; R = {s: np.array([np.maximum(S_[s][c]['f'], S_[s][c]['m']) for c in ch]) for s in X.SIDES}
    both = np.ones(2 * T, bool)
    for s in X.SIDES: both &= np.minimum(np.max([S_[s][c]['f'] for c in ch], 0), np.max([S_[s][c]['m'] for c in ch], 0)) >= ACT
    n = 0
    for i in range(len(ch)):
        for g in np.flatnonzero(elig & both):
            dm = [D[s][i, g] for s in X.SIDES]; sg = np.sign(dm[0])
            if min(R[s][i, g] for s in X.SIDES) < ACT or np.sign(dm[1]) != sg or min(abs(v) for v in dm) < LN2: continue
            sp2 = [D[s][i, g] - np.median(np.delete(D[s][:, g], i)) for s in X.SIDES]
            n += all(np.sign(v) == sg and abs(v) >= LN2 for v in sp2)
    return dict(n=int(n), channels=len(ch))
SCREEN = {k: screen(k) for k in ('main', 'floor_proofreading', 'floor_detector')}
result = dict(plan='docs/analysis_plan_sexpred.md', dry=bool(a.dry), n_candidates=len(rows), n_positive=len(P), n_cell_type_wide=len(W), n_silent_in_one=len(Q), n_silent_in_one_groups=len({r['g'] for r in Q}), n_null=len(N), screen=SCREEN, cell_type_wide=W[:60], silent_in_one=Q[:80], passing_each_check=cnt,
              sources=sorted(SRC), positives=P, nulls=sorted(N, key=lambda r: -min(r['rate_female'] + r['rate_male']))[:60], wall_s=round(time.time() - t0, 1))
json.dump(result, open(out / 'results.json', 'w'), indent=1)
print('dry' if a.dry else 'real', '| candidates', len(rows), '| positive', len(P), '| cell-type-wide', len(W), '| silent in one', len(Q), '(groups', len({r['g'] for r in Q}), ') | null', len(N), '| screen', SCREEN, '| each check', cnt, '| wall', result['wall_s'], 's')
for r in P[:15]: print(' ', r['channel'], '|', r['group'], '| d', r['d_main'], '| f', r['rate_female'], '| m', r['rate_male'], '| via', r.get('inputs_driving_the_difference'))
