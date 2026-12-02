"""Three-animal study (docs/analysis_plan_threeanimal.md): translation between the two animals of one pair.
  python scripts/x3_analyze.py --pair 0      # 0: FlyWire-male, 1: FlyWire-BANC, 2: male-BANC
-> <RES>/results_<a>__<b>.json
Units, frames, the new-channel and known-channel tests, r0, the ladder (r1 to r3), W-diff and its two controls are those
of scripts/xa_analyze.py, restricted to what the plan uses.  Added: two learners tuned by leaving channel folds out
(ridge_cf, kernel_ridge; flyalign.learners), because the baselines study showed they are the stronger learned maps."""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import x3_common as C3

ap = argparse.ArgumentParser(); ap.add_argument('--pair', type=int, required=True); ap.add_argument('--res', default=str(C3.RES))
ap.add_argument('--out', default=None, help='folder for the result file (default: --res)')
ap.add_argument('--sensory-groups', choices=('type', 'channel'), default='type',
                help='channel: a sensory neuron is grouped under the name it is stimulated by (docs/analysis_plan_threeanimal2_sensory.md)')
a = ap.parse_args(); res = Path(a.res); out = Path(a.out) if a.out else res; out.mkdir(parents=True, exist_ok=True)
na, nb = C3.PAIRS[a.pair]; lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
B3 = C3.load3((na, nb)); B = {na: B3[na], nb: B3[nb]}
if a.sensory_groups == 'channel':
    for b in B.values():
        ct0 = np.asarray(b.cell_type, dtype=str); sens = np.asarray(b.sensory, bool)
        b.cell_type = np.array([C3.channel_name(t) if s and t else t for t, s in zip(ct0, sens)], dtype=object).astype(str)
types = np.array(sorted((set(B[na].cell_type) | set(B[nb].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t]); inst = {}
for bname, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
    for si, sname in enumerate(C3.SIDES):
        meta = json.load(open(res / f'meta_{bname}_{sname}.json')); assert [i['id'] for i in meta['items']] == [m['id'] for m in mixtures]
        M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr().astype(float); o = frame_order(T, si)
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        inst[(bname, sname)] = dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]), spikes=int(sum(i['spikes'] for i in meta['items'])))
pt = np.random.default_rng(11).permutation(T); perm = np.concatenate([pt, pt + T])
LADDER = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity'); LEARNED = LADDER + ('ridge_cf', 'kernel_ridge')

def run_pair(src, tgt):
    A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign']); Xf = A['F'].mean(1); Yall = Bt['F']
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1)
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
    def evaluate(fit, te):
        g = fold[fit]; lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        w = lambda S_t, n_t: tr_.wiring_predict(Xf[te], U, A['S'], A['n'], S_t, n_t, th, sl)
        preds = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), W_diff=w(Bt['S'], Bt['n']), control_same=w(A['S'], A['n']), control_permuted=w(Bt['S'][perm][:, perm].tocsc(), Bt['n'][perm]))
        for name in ('ridge_cf', 'kernel_ridge'):
            preds[name] = L.select(L.LEARNERS[name], Xu[fit], Y[fit], Ytr[fit], g)[0].predict(Xu[te])
        return {k: tr_.primary(p_, Ytr[te]) for k, p_ in preds.items()}
    def table(sc, mask):
        base = sc['r0_anatomical']; rows = {k: tr_.summarise(v[mask], ceil[mask], None if k == 'r0_anatomical' else base[mask]) for k, v in sc.items()}
        best = max(LEARNED, key=lambda k: rows[k]['median'] if rows[k]['median'] is not None else -9)
        d = (sc['W_diff'] - sc[best])[mask]; g = np.isfinite(d)
        rows['W_diff_vs_best_learned'] = dict(best_learned=best, median_gain=round(float(np.median(d[g])), 4), wilcoxon_p=tr_.wilcoxon_p(d), n_better=int((d[g] > 1e-12).sum()), n_worse=int((d[g] < -1e-12).sum()))
        return rows
    sc = None
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); s_ = evaluate(fit, te)
        if sc is None: sc = {k: np.full(nm, np.nan) for k in s_}
        for k, v in s_.items(): sc[k][te] = v
    d = sc['W_diff'] - sc['r0_anatomical']; chan = {}
    for i, m in enumerate(mixtures):
        if m['kind'] == 'single' and ok[i] and np.isfinite(d[i]): chan.setdefault(m['channels'][0], []).append(d[i])
    cd = np.array([np.mean(v) for v in chan.values()])
    te = ok & (kind == 'reserved'); fit = ok & (kind != 'reserved'); s_ = evaluate(fit, te); sk = {k: np.full(nm, np.nan) for k in s_}
    for k, v in s_.items(): sk[k][te] = v
    return dict(source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), n_mixtures_analysed=int(ok.sum()), n_excluded_ignition=int((~ok).sum()),
                noise_ceiling=dict(new=round(float(np.nanmedian(ceil[ok])), 4), known=round(float(np.nanmedian(ceil[te])), 4)), new_channels=table(sc, ok), known_channels=table(sk, te),
                W_diff_minus_r0_by_fold=[round(float(np.nanmedian(d[ok & (fold == f)])), 4) for f in range(nfold)],
                channel_level=dict(n_channels=len(cd), median_gain=round(float(np.median(cd)), 4), n_better=int((cd > 0).sum()), n_worse=int((cd < 0).sum()), wilcoxon_p=tr_.wilcoxon_p(cd)))

keys = list(inst)
result = dict(plan=C3.PLAN, rule=C3.RULE, sensory_groups=a.sensory_groups, regime={k: b.info.get('regime') for k, b in B.items()}, animals=[na, nb], n_types_universe=T, n_types_eligible=int(elig_t.sum()), n_channels=len(lib['channels']), n_stimuli=nm,
              w_scale={k: b.w_scale for k, b in B.items()}, calibration={k: b.info.get('calibration') for k, b in B.items()},
              instances={'_'.join(k): dict(n_ignited=int(v['ign'].sum()), total_spikes=v['spikes']) for k, v in inst.items()},
              across_primary=[run_pair(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]],
              across_secondary=[run_pair(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] != k2[1]],
              within_animal=[run_pair(k1, k2) for k1 in keys for k2 in keys if k1[0] == k2[0] and k1 != k2])
json.dump(result, open(out / f'results_{na}__{nb}.json', 'w'), indent=1)
for sec in ('across_primary', 'within_animal'):
    for r in result[sec]:
        print(sec, r['source'], '->', r['target'], '| units', r['n_units'], '|', {k: v['median'] for k, v in r['new_channels'].items() if 'median' in v}, '| vs best learned', r['new_channels']['W_diff_vs_best_learned'])
