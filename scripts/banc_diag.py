"""EXPLORATORY diagnosis (no verdicts): why BANC's right side is poorly described even by its own reduction
(docs/revision2_stats_results.md, part 3).  Analysis of existing simulations (results/threeanimal2) and of wiring only;
no new simulation.  Written for docs/banc_diagnosis.md.

  python scripts/banc_diag.py      -> results/banc_diag/diag.json

What it computes
1. Activity state per simulated trial: number of active neurons; BANC shows a gap (bimodal), so a trial is 'on' when
   more than 1000 neurons are active.  The 'assembly' of an instance: neurons active in > 80 % of 'on' trials and < 5 %
   of 'off' trials.
2. Who the assembly neurons are: region, super class, side, cell type source (FlyWire-matched, own, auto:, none),
   whether the sign rule reached them, predicted transmitter; fraction of their input that comes from inside the
   assembly (recurrence), in scaled synapses.
3. Side asymmetry of the wiring in each animal (FlyWire, male CNS, BANC under the sign rule): neurons and input synapses
   per side, per-type ratio right/left of mean input over bilateral types, sign-rule coverage per side.
4. Per-stimulus reduction-within-target scores (results/revision2_stats/explicit_banc_*.npz) split by assembly state.
"""
import json, os
from pathlib import Path
import numpy as np, scipy.sparse as sp
import pandas as pd
import x3_common as C3

OUT = Path('results/banc_diag'); OUT.mkdir(parents=True, exist_ok=True)
RES = Path('results/threeanimal2'); ON = 1000
q = lambda v: [round(float(x), 4) for x in np.quantile(v, [0.25, 0.5, 0.75])] if len(v) else None


def states(name, side):
    M = sp.load_npz(RES / f'counts_{name}_{side}.npz').tocsr(); act = np.diff(M.indptr)
    big = act > ON; B = (M > 0).astype(np.int8)
    fb = np.asarray(B[big].mean(0)).ravel() if big.any() else np.zeros(M.shape[1]); fs = np.asarray(B[~big].mean(0)).ravel()
    return act, big, np.flatnonzero((fb > 0.8) & (fs < 0.05))


B = C3.load3(C3.ANIMALS, rule='sign'); banc = B['banc']
own = C3.Brain.banc(C3.BANC_RAW)                                    # BANC with its own predicted signs, to see what the rule changed
own_sign = np.sign(np.asarray(own.con.counts.sum(1)).ravel()); rule_sign = np.sign(np.asarray(banc.con.counts.sum(1)).ravel())
import pyarrow.feather as feather
m = feather.read_table(Path(C3.BANC_RAW) / 'banc_888_meta.feather').to_pandas()
m['banc_888_id'] = m['banc_888_id'].astype(np.int64); m = m.drop_duplicates('banc_888_id').set_index('banc_888_id').reindex(np.asarray(banc.con.ids, dtype=np.int64))
assert m['super_class'].notna().mean() > 0.99, 'metadata join failed'
col = lambda c: m[c].fillna('').astype(str).to_numpy() if c in m.columns else np.full(banc.n, '')
fafb, ownt, nt, region, sc = col('fafb_cell_type'), col('cell_type'), col('neurotransmitter_predicted'), col('region'), col('super_class')
cclass = col('cell_class'); side_raw = col('side')
tsrc = np.where(fafb != '', 'flywire_matched', np.where(np.char.startswith(ownt.astype(str), 'auto:'), 'auto', np.where(ownt != '', 'own', 'none')))
fw_tsign = C3.type_signs(B['flywire']); reached = np.array([t in fw_tsign for t in np.asarray(banc.cell_type, dtype=str)])

out = dict(exploratory=True, on_threshold_active_neurons=ON, instances={}, assembly={}, side_asymmetry={}, reduction_by_state={})
cores = {}
for name in C3.ANIMALS:
    for s in C3.SIDES:
        act, big, core = states(name, s)
        h = np.histogram(act, bins=[0, 200, 400, 600, 800, 1000, 1500, 2000, 3000, 10 ** 6])[0].tolist()
        per = big.reshape(-1, 2)
        out['instances'][f'{name}_{s}'] = dict(trials=int(len(act)), on_trials=int(big.sum()), stimuli_on_both=int(per.all(1).sum()), stimuli_on_one=int((per.any(1) & ~per.all(1)).sum()),
                                              active_histogram=h, histogram_edges=[0, 200, 400, 600, 800, 1000, 1500, 2000, 3000, 'inf'], assembly_size=int(len(core)))
        if name == 'banc': cores[s] = core

C = banc.con.counts.tocsc().astype(float) * banc.w_scale
tot_in = np.asarray(abs(C).sum(0)).ravel()
for key, core in (('left', cores['left']), ('right', cores['right']), ('both', np.intersect1d(cores['left'], cores['right']))):
    inc = np.zeros(banc.n, bool); inc[core] = True
    Cc = C[:, core]; Cin = Cc[inc]
    exc_in_core = np.asarray(Cin.maximum(0).sum(0)).ravel(); inh_in_core = -np.asarray(Cin.minimum(0).sum(0)).ravel()
    exc_all = np.asarray(Cc.maximum(0).sum(0)).ravel()
    cnt = lambda arr: dict(pd.Series(arr[core]).value_counts().head(12).astype(int))
    base = lambda arr: {k: round(v, 4) for k, v in pd.Series(arr).value_counts(normalize=True).head(12).items()}
    out['assembly'][key] = dict(n=int(len(core)), region=cnt(region), region_base_rate=base(region), super_class=cnt(sc), cell_class=cnt(cclass), side=cnt(side_raw),
                                type_source=cnt(tsrc), type_source_base_rate=base(tsrc), nt_predicted=cnt(nt),
                                sign_rule_reached=int(reached[core].sum()), sign_changed_by_rule=int((own_sign[core] != rule_sign[core]).sum()),
                                excitatory_now=int((rule_sign[core] > 0).sum()),
                                top_types=dict(pd.Series(np.asarray(banc.cell_type, dtype=str)[core]).value_counts().head(20).astype(int)),
                                share_of_excitatory_input_from_assembly=q(exc_in_core / np.maximum(exc_all, 1e-9)),
                                excitatory_input_from_assembly_scaled_synapses=q(exc_in_core), inhibitory_input_from_assembly_scaled_synapses=q(inh_in_core),
                                total_input_scaled_synapses=q(tot_in[core]), total_input_scaled_all_neurons=q(tot_in))

# assembly types: scaled input per neuron in BANC against the same types in FlyWire and the male CNS
core_b = np.intersect1d(cores['left'], cores['right']); ctb = np.asarray(banc.cell_type, dtype=str); at = sorted(set(ctb[core_b]) - {''})
cmp_ = {}
for name, b in B.items():
    Cb = b.con.counts.tocsc(); tin = np.asarray(abs(Cb).sum(0)).ravel().astype(float) * b.w_scale
    pos = Cb.copy(); pos.data = np.where(pos.data > 0, pos.data, 0); ein = np.asarray(pos.sum(0)).ravel().astype(float) * b.w_scale
    ct = np.asarray(b.cell_type, dtype=str); d = pd.DataFrame(dict(t=ct, i=tin, e=ein, s=b.side))[np.isin(ct, at)]
    cmp_[name] = d.groupby('t').agg(n=('i', 'size'), n_left=('s', lambda v: int((v == 0).sum())), n_right=('s', lambda v: int((v == 1).sum())), mean_input=('i', 'mean'), exc_share=('e', 'sum'), tot=('i', 'sum'))
    cmp_[name]['exc_share'] = cmp_[name]['exc_share'] / cmp_[name]['tot']
j = cmp_['banc'].join(cmp_['flywire'], rsuffix='_fw', how='inner')
r = (j['mean_input'] / j['mean_input_fw']).to_numpy(); r = r[np.isfinite(r) & (r > 0)]
out['assembly_types_vs_flywire'] = dict(n_types=int(len(j)), input_ratio_banc_over_flywire=q(r), all_types_ratio_is_1_by_calibration='median over all shared types',
    excitatory_share_banc=q(j['exc_share'].to_numpy()), excitatory_share_flywire=q(j['exc_share_fw'].to_numpy()),
    neurons_banc=int(j['n'].sum()), neurons_flywire=int(j['n_fw'].sum()), banc_left_right=[int(j['n_left'].sum()), int(j['n_right'].sum())], flywire_left_right=[int(j['n_left_fw'].sum()), int(j['n_right_fw'].sum())],
    top=j.sort_values('n', ascending=False).head(15)[['n', 'n_fw', 'mean_input', 'mean_input_fw', 'exc_share', 'exc_share_fw']].round(3).to_dict('index'))
all_ = pd.DataFrame(dict(t=ctb, i=np.asarray(abs(banc.con.counts).sum(0)).ravel() * banc.w_scale))
# side asymmetry, every animal, under the sign rule
for name, b in B.items():
    Cb = b.con.counts.tocsc(); tin = np.asarray(abs(Cb).sum(0)).ravel().astype(float) * b.w_scale; tout = np.asarray(abs(Cb).sum(1)).ravel().astype(float) * b.w_scale
    ct = np.asarray(b.cell_type, dtype=str); ro = ~np.asarray(b.sensory, bool)
    d = pd.DataFrame(dict(t=ct, s=b.side, i=tin, ro=ro))
    g = d[(d.t != '') & d.ro & (d.s >= 0)].groupby(['t', 's']).agg(n=('i', 'size'), mi=('i', 'mean')).unstack('s').dropna()
    g = g[(g[('mi', 0)] > 0) & (g[('mi', 1)] > 0)]; ratio = (g[('mi', 1)] / g[('mi', 0)]).to_numpy(); nratio = (g[('n', 1)] / g[('n', 0)]).to_numpy()
    sens = np.asarray(b.sensory, bool)
    out['side_asymmetry'][name] = dict(neurons=[int((b.side == k).sum()) for k in (0, 1, -1)], sensory_neurons=[int((sens & (b.side == k)).sum()) for k in (0, 1)],
                                       typed_neurons=[int(((ct != '') & (b.side == k)).sum()) for k in (0, 1)],
                                       input_synapses_scaled=[round(float(tin[b.side == k].sum())) for k in (0, 1)],
                                       bilateral_types=int(len(ratio)), mean_input_ratio_right_over_left=q(ratio), log2_ratio_sd=round(float(np.std(np.log2(ratio[ratio > 0]))), 4),
                                       neuron_count_ratio_right_over_left=q(nratio), types_right_input_25pct_higher=round(float((ratio > 1.25).mean()), 4), types_left_input_25pct_higher=round(float((ratio < 0.8).mean()), 4))
    if name == 'banc':
        out['side_asymmetry'][name]['sign_rule_reach_share_of_output'] = [round(float(tout[reached & (b.side == k)].sum() / tout[b.side == k].sum()), 4) for k in (0, 1)]
        out['side_asymmetry'][name]['sign_changed_share_of_output'] = [round(float(tout[(own_sign != rule_sign) & (b.side == k)].sum() / tout[b.side == k].sum()), 4) for k in (0, 1)]
        out['side_asymmetry'][name]['by_region_neurons'] = {r: [int(((region == r) & (b.side == k)).sum()) for k in (0, 1)] for r in ('central_brain', 'optic_lobe')}
        out['side_asymmetry'][name]['by_region_input'] = {r: [round(float(tin[(region == r) & (b.side == k)].sum())) for k in (0, 1)] for r in ('central_brain', 'optic_lobe')}

# per-stimulus reduction within target, by assembly state of the target (explicit vectors of stream A2)
for p in (1, 2):
    z = np.load(f'results/revision2_stats/explicit_banc_{p}.npz')
    for k in z.files:
        if not (k.endswith('score/S_within_target') or k.endswith('score/S_forward') or k.endswith('score/W_diff') or k.endswith('score/r0_anatomical')): continue
        src, tgt = k.split('/')[0].split('__'); bside = (tgt if 'banc' in tgt else src).split('_')[-1]
        act, big, _ = states('banc', bside); on = big.reshape(-1, 2).sum(1); v = z[k]
        out['reduction_by_state'][k] = {f'banc_on_in_{j}_trials': dict(n=int(((on == j) & np.isfinite(v)).sum()), median=round(float(np.nanmedian(v[on == j])), 4) if ((on == j) & np.isfinite(v)).any() else None) for j in (0, 1, 2)}

json.dump(out, open(OUT / 'diag.json', 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print(json.dumps(out['assembly_types_vs_flywire'], indent=1, default=str)); print(json.dumps(out['assembly']['both'], indent=1, default=str)[:4000]); print(json.dumps(out['side_asymmetry'], indent=1, default=str)[:4000])
