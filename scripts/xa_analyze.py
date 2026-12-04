"""Cross-animal translation, exactly as frozen in docs/analysis_plan_crossanimal.md.
-> results/crossanimal/results.json"""
import argparse, json, itertools
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy import stats
from flyalign.brains import frame_order
from flyalign import translate as tr_
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--res', default=str(X.RES)); a = ap.parse_args(); res = Path(a.res)
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
B = X.load('both'); fw, ma = B['flywire'], B['male']
types = np.array(sorted((set(fw.cell_type) | set(ma.cell_type)) - {''})); T = len(types)

# type-level eligibility: non-sensory neurons on both sides in both brains, and no sensory neuron of that type anywhere
def type_stats(b):
    _, n_all = b.group_matrix(types, 'all'); _, n_ro = b.group_matrix(types, 'readout')
    return n_all.reshape(T, 2), n_ro.reshape(T, 2)
st = {k: type_stats(b) for k, b in B.items()}
elig_t = np.ones(T, bool)
for n_all, n_ro in st.values(): elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])                                  # frame coordinates: [stimulated side | other side]
single_t = np.all([(n_all == 1).all(1) for n_all, _ in st.values()], 0); single = np.concatenate([single_t, single_t])
same_size_t = (st['flywire'][0] == st['male'][0]).all(1)

inst = {}
for bname, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
    for si, sname in enumerate(X.SIDES):
        meta = json.load(open(res / f'meta_{bname}_{sname}.json')); sec, ntr = meta['seconds'], meta['trials']
        assert [i['id'] for i in meta['items']] == [m['id'] for m in mixtures]
        M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr().astype(float); o = frame_order(T, si)
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / sec)[:, o].reshape(nm, ntr, 2 * T)
        inst[(bname, sname)] = dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], S_raw=(S[o][:, o] / b.w_scale).tocsc(),
                                    ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]),
                                    spikes=int(sum(i['spikes'] for i in meta['items'])), w_scale=b.w_scale)
pt = np.random.default_rng(11).permutation(T); perm = np.concatenate([pt, pt + T])
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity')

def run_pair(src, tgt):
    A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign'])
    Xf = A['F'].mean(1); Yall = Bt['F']
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1)))
    Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1)
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1])
    Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]; Dt0 = tr_.drive(Xf, Bt['S'], Bt['n'])[:, U]
    def wiring_set(fit, te, th, sl):
        w = lambda S_t, n_t, extra=2, kindp='diff': tr_.wiring_predict(Xf[te], U, A['S'], A['n'], S_t, n_t, th, sl, extra, kindp)
        out = dict(W_diff=w(Bt['S'], Bt['n']), W_diff_0pass=w(Bt['S'], Bt['n'], 0), W_forward=w(Bt['S'], Bt['n'], 2, 'forward'),
                   control_same=w(A['S'], A['n']), control_permuted=w(Bt['S'][perm][:, perm].tocsc(), Bt['n'][perm]))
        if src[0] != tgt[0]:                                                # calibration scalar set to 1 for the male wiring
            Sa = A['S_raw'] if src[0] == 'male' else A['S']; Sb = Bt['S_raw'] if tgt[0] == 'male' else Bt['S']
            out['W_diff_uncalibrated'] = tr_.wiring_predict(Xf[te], U, Sa, A['n'], Sb, Bt['n'], th, sl, 2, 'diff')
        return out
    def evaluate(fit, te):
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        preds = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), **wiring_set(fit, te, th, sl))
        return {k: tr_.primary(P, Ytr[te]) for k, P in preds.items()}, dict(lad.hyper, theta=round(th, 4), slope=round(sl, 4))
    # ---- new-channel test: leave one fold of channels out -------------------------------------------------
    sc = None; hyp = []
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        s_, h_ = evaluate(fit, te); hyp.append(h_)
        if sc is None: sc = {k: np.full(nm, np.nan) for k in s_}
        for k, v in s_.items(): sc[k][te] = v
    def table(sc, mask):
        base = sc['r0_anatomical']; rows = {k: tr_.summarise(v[mask], ceil[mask], None if k == 'r0_anatomical' else base[mask]) for k, v in sc.items()}
        best = max(LEARNED, key=lambda k: rows[k]['median'] if rows[k]['median'] is not None else -9)
        d = (sc['W_diff'] - sc[best])[mask]; g = np.isfinite(d)
        rows['W_diff_vs_best_learned'] = dict(best_learned=best, median_gain=round(float(np.median(d[g])), 4), wilcoxon_p=tr_.wilcoxon_p(d), n_better=int((d[g] > 1e-12).sum()), n_worse=int((d[g] < -1e-12).sum()))
        return rows
    new = table(sc, ok)
    d = sc['W_diff'] - sc['r0_anatomical']
    by_fold = [round(float(np.nanmedian(d[ok & (fold == f)])), 4) for f in range(nfold)]
    chan = {}
    for i, m in enumerate(mixtures):
        if m['kind'] == 'single' and ok[i] and np.isfinite(d[i]): chan.setdefault(m['channels'][0], []).append(d[i])
    cd = np.array([np.mean(v) for v in chan.values()])
    # Spearman between observed and wiring-predicted change
    xs, ys = Xu[ok], Y[ok]; m_ = (xs > 0) & (ys > 0) & (Ds[ok] > 0) & (Dt0[ok] > 0)
    rho = stats.spearmanr(np.log(ys[m_] / xs[m_]), np.log(Dt0[ok][m_] / Ds[ok][m_])).statistic if m_.sum() > 10 else float('nan')
    # exploratory split: single-neuron units vs larger groups (scores recomputed on the unit subset, W-diff and r0 only)
    split = {}
    for lab, um in (('single_neuron_units', single[U]), ('multi_neuron_units', ~single[U])):
        if um.sum() < 20: continue
        r0s = np.full(nm, np.nan); wds = np.full(nm, np.nan)
        for f in range(nfold):
            te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
            wd = tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl)
            r0s[te] = tr_.primary(Xu[te][:, um], Ytr[te][:, :, um]); wds[te] = tr_.primary(wd[:, um], Ytr[te][:, :, um])
        cl = tr_.corr_rows(Ytr[:, 0][:, um], Ytr[:, 1][:, um])
        split[lab] = dict(n_units=int(um.sum()), r0=tr_.summarise(r0s[ok], cl[ok]), W_diff=tr_.summarise(wds[ok], cl[ok], r0s[ok]))
    # ---- known-channel test ---------------------------------------------------------------------------------
    te = ok & (kind == 'reserved'); fit = ok & (kind != 'reserved'); s_, h_ = evaluate(fit, te)
    sk = {k: np.full(nm, np.nan) for k in s_}
    for k, v in s_.items(): sk[k][te] = v
    known = table(sk, te)
    ut = np.flatnonzero(U) % T
    return dict(source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), n_mixtures_analysed=int(ok.sum()), n_excluded_ignition=int((~ok).sum()),
                frac_units_same_type_size=round(float(same_size_t[ut].mean()), 4), frac_units_single_neuron=round(float(single[U].mean()), 4),
                noise_ceiling=dict(new=round(float(np.nanmedian(ceil[ok])), 4), known=round(float(np.nanmedian(ceil[te])), 4)),
                new_channels=new, known_channels=known, W_diff_minus_r0_by_fold=by_fold,
                channel_level=dict(n_channels=len(cd), median_gain=round(float(np.median(cd)), 4), n_better=int((cd > 0).sum()), n_worse=int((cd < 0).sum()), wilcoxon_p=tr_.wilcoxon_p(cd)),
                spearman_logratio=round(float(rho), 4), exploratory_unit_split=split, hyper_per_fold=hyp, hyper_known=h_)

keys = list(inst)
within = [(k1, k2) for k1 in keys for k2 in keys if k1[0] == k2[0] and k1 != k2]
across_primary = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]]
across_secondary = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] != k2[1]]
result = dict(plan='docs/analysis_plan_crossanimal.md', n_types_universe=T, n_types_eligible=int(elig_t.sum()),
              male_w_scale=ma.w_scale, calibration=ma.info['calibration'],
              instances={'_'.join(k): dict(n_ignited=int(v['ign'].sum()), total_spikes=v['spikes']) for k, v in inst.items()},
              within_animal=[run_pair(*p) for p in within], across_primary=[run_pair(*p) for p in across_primary],
              across_secondary=[run_pair(*p) for p in across_secondary])
json.dump(result, open(res / 'results.json', 'w'), indent=1)
print(json.dumps(result['instances']), 'eligible types', result['n_types_eligible'])
for sec_ in ('within_animal', 'across_primary', 'across_secondary'):
    print('\n###', sec_)
    for r in result[sec_]:
        print(f"## {r['source']} -> {r['target']} | units {r['n_units']} | mixtures {r['n_mixtures_analysed']} | ceiling {r['noise_ceiling']} | by fold {r['W_diff_minus_r0_by_fold']} | channels {r['channel_level']} | rho {r['spearman_logratio']}")
        for st_ in ('new_channels', 'known_channels'):
            print('  ', st_)
            for k, e in r[st_].items():
                nf = lambda v, f: 'n/a' if v is None else format(v, f)      # a table with no defined score has None here (results.json is already written)
                if 'median' in e: print(f"     {k:22s} med {nf(e['median'], '.3f')} ci {e['ci95']}" + (f" gain {nf(e['median_gain'], '+.3f')} p {nf(e['wilcoxon_p'], '.2g')} +{e['n_better']}/-{e['n_worse']}" if 'n_better' in e else ''))
                else: print('    ', k, e)
