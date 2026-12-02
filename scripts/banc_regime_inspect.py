"""EXPLORATORY, wiring only, no simulation: why might BANC run away under the single calibration scalar, and what
would candidate rules for a second attempt at the three-animal study (docs/threeanimal_results.md) do to the wiring?

For each animal and each connection threshold t (connections with at least t synapses kept):
  connections, synapses, inhibitory share of synapses;
  calibration scalars to the UNTHRESHOLDED FlyWire by the existing rule (median over shared cell types of FlyWire's
  mean input synapses per neuron over the animal's), for all synapses, excitatory only and inhibitory only;
  per shared cell type the inhibitory fraction of its input, compared with the same type in unthresholded FlyWire.
For BANC also: how much of the wiring comes from neurons without a transmitter prediction (counted as excitatory).
  -> results/banc/regime_inspect.json"""
import json, os
from pathlib import Path
import numpy as np, pyarrow.feather as feather
from flyalign.brains import Brain, shared_types
import xa_common as X
import x3_common as C3

OUT = Path('results/banc'); OUT.mkdir(parents=True, exist_ok=True); THRESHOLDS = (1, 2, 3, 5, 10)
B = X.load('both', male_source='official', calibrate=False); B['banc'] = Brain.banc(C3.BANC_RAW); fw = B['flywire']


def inputs(b, t):
    """(excitatory, inhibitory) input synapses per neuron from connections with at least t synapses, and totals."""
    C = b.con.counts.tocoo(); k = np.abs(C.data) >= t; d = C.data[k].astype(float); col = C.col[k]
    e = np.bincount(col[d > 0], weights=d[d > 0], minlength=b.n); i = np.bincount(col[d < 0], weights=-d[d < 0], minlength=b.n)
    return e, i, int(k.sum())


def per_type(b, v, types):
    lut = {t: j for j, t in enumerate(types)}; code = np.array([lut.get(t, -1) for t in b.cell_type]); ok = (code >= 0) & ~np.asarray(b.sensory, bool)
    s = np.bincount(code[ok], weights=v[ok], minlength=len(types)); k = np.bincount(code[ok], minlength=len(types))
    return np.where(k > 0, s / np.maximum(k, 1), np.nan)


def scalar(a, o):
    m = np.isfinite(a) & np.isfinite(o) & (a > 0) & (o > 0); r = a[m] / o[m]
    return dict(n_types=int(m.sum()), median=round(float(np.median(r)), 4), iqr=[round(float(np.quantile(r, q)), 4) for q in (0.25, 0.75)])


R = dict(thresholds=list(THRESHOLDS), animals={}); fe, fi, _ = inputs(fw, 1)
for name, b in B.items():
    types = shared_types(fw, b); Fe, Fi = per_type(fw, fe, types), per_type(fw, fi, types); rows = {}
    for t in THRESHOLDS:
        e, i, nc = inputs(b, t); Te, Ti = per_type(b, e, types), per_type(b, i, types)
        with np.errstate(invalid='ignore', divide='ignore'):
            fr_own, fr_fw = Ti / (Te + Ti), Fi / (Fe + Fi); m = np.isfinite(fr_own) & np.isfinite(fr_fw)
            s_all = scalar(Fe + Fi, Te + Ti); k = s_all['median']; net_own, net_fw = (Te - Ti) * k, Fe - Fi; mn = np.isfinite(net_own) & np.isfinite(net_fw)
        rows[str(t)] = dict(connections=nc, synapses=int(e.sum() + i.sum()), inhibitory_share_of_synapses=round(float(i.sum() / (e.sum() + i.sum())), 4),
                            scalar_all=s_all, scalar_excitatory=scalar(Fe, Te), scalar_inhibitory=scalar(Fi, Ti),
                            types_with_no_input=int(((Te + Ti) == 0).sum()),
                            inhibitory_fraction_of_input=dict(n_types=int(m.sum()), median_own=round(float(np.median(fr_own[m])), 4), median_flywire=round(float(np.median(fr_fw[m])), 4),
                                                              median_difference=round(float(np.median(fr_own[m] - fr_fw[m])), 4), share_of_types_lower_than_flywire=round(float((fr_own[m] < fr_fw[m]).mean()), 4)),
                            net_input_after_single_scalar=dict(median_own=round(float(np.median(net_own[mn])), 1), median_flywire=round(float(np.median(net_fw[mn])), 1),
                                                               share_of_types_higher_than_flywire=round(float((net_own[mn] > net_fw[mn]).mean()), 4)))
    R['animals'][name] = dict(neurons=int(b.n), shared_types_with_flywire=int(len(types)), by_threshold=rows)

# BANC: wiring from neurons without a transmitter prediction (they are counted as excitatory by the loader)
raw = Path(C3.BANC_RAW); m = feather.read_table(raw / 'banc_888_meta.feather', columns=['banc_888_id', 'neurotransmitter_predicted']).to_pandas()
nt = dict(zip(m['banc_888_id'].astype(np.int64), m['neurotransmitter_predicted'].fillna('').astype(str))); b = B['banc']
ntv = np.array([nt.get(int(i), '') for i in b.con.ids]); out = np.asarray(abs(b.con.counts).sum(1)).ravel().astype(float); nos = ~np.asarray(b.sensory, bool)
R['banc_transmitter'] = dict(neurons=int(b.n), without_prediction=int((ntv == '').sum()), without_prediction_non_sensory=int(((ntv == '') & nos).sum()),
                             share_of_output_synapses_without_prediction=round(float(out[ntv == ''].sum() / out.sum()), 4),
                             share_of_output_synapses_without_prediction_non_sensory=round(float(out[(ntv == '') & nos].sum() / out.sum()), 4),
                             output_synapse_share_by_transmitter={k or 'none': round(float(out[ntv == k].sum() / out.sum()), 4) for k in sorted(set(ntv))})

# Transmitter sign by cell type: does a neuron carry the sign that its cell type has in FlyWire?
def signs(b):
    """Sign of each neuron from its outgoing connections (every row has one sign), 0 if it has none; output synapses."""
    C = b.con.counts.tocsr(); out = np.asarray(abs(C).sum(1)).ravel().astype(float); return np.sign(np.asarray(C.sum(1)).ravel()).astype(int), out


sg_fw, out_fw = signs(fw); ct_fw = np.asarray(fw.cell_type, dtype=str); R['sign_by_type'] = {}
for name, b in B.items():
    ct = np.asarray(b.cell_type, dtype=str); types = np.array(sorted((set(ct_fw) & set(ct)) - {''})); lut = {t: j for j, t in enumerate(types)}
    cf = np.array([lut.get(t, -1) for t in ct_fw]); kf = cf >= 0; net = np.bincount(cf[kf], weights=(sg_fw * out_fw)[kf], minlength=len(types)); tot = np.bincount(cf[kf], weights=out_fw[kf], minlength=len(types))
    tsign = np.sign(net).astype(int); pure = np.abs(net) == tot                       # the type's sign in FlyWire; pure = all its FlyWire neurons agree
    sg, out = signs(b); c = np.array([lut.get(t, -1) for t in ct]); k = (c >= 0) & (sg != 0); k[k] &= tsign[c[k]] != 0
    ref = tsign[c[k]]; o = out[k]; s = sg[k]; ns = ~np.asarray(b.sensory, bool)[k]
    R['sign_by_type'][name] = dict(types_shared_by_name=int(len(types)), flywire_types_with_one_sign=int(pure.sum()), neurons_compared=int(k.sum()),
                                   share_of_all_output_synapses_compared=round(float(o.sum() / out.sum()), 4),
                                   neurons_with_other_sign=int((s != ref).sum()), share_of_output_synapses_with_other_sign=round(float(o[s != ref].sum() / o.sum()), 4),
                                   excitatory_here_inhibitory_in_flywire=round(float(o[(s > 0) & (ref < 0)].sum() / o.sum()), 4),
                                   inhibitory_here_excitatory_in_flywire=round(float(o[(s < 0) & (ref > 0)].sum() / o.sum()), 4),
                                   same_restricted_to_non_sensory=round(float(o[(s != ref) & ns].sum() / o[ns].sum()), 4))
json.dump(R, open(OUT / 'regime_inspect.json', 'w'), indent=1)
print('sign by type against FlyWire:'); [print(' ', k, json.dumps(v)) for k, v in R['sign_by_type'].items()]
for name, a in R['animals'].items():
    print(f"== {name}: {a['neurons']} neurons, {a['shared_types_with_flywire']} types shared with FlyWire")
    print('| at least | connections | synapses | inhibitory share | scalar all (IQR) | scalar exc | scalar inh | inh. fraction of input: own, FlyWire, share of types lower | net input own, FlyWire, share higher |')
    for t, r in a['by_threshold'].items():
        f, n = r['inhibitory_fraction_of_input'], r['net_input_after_single_scalar']
        print(f"| {t} | {r['connections']:,} | {r['synapses']:,} | {r['inhibitory_share_of_synapses']:.3f} | {r['scalar_all']['median']:.3f} ({r['scalar_all']['iqr'][0]:.2f} to {r['scalar_all']['iqr'][1]:.2f}) | "
              f"{r['scalar_excitatory']['median']:.3f} | {r['scalar_inhibitory']['median']:.3f} | {f['median_own']:.3f}, {f['median_flywire']:.3f}, {f['share_of_types_lower_than_flywire']:.2f} | "
              f"{n['median_own']:.0f}, {n['median_flywire']:.0f}, {n['share_of_types_higher_than_flywire']:.2f} |")
print('BANC transmitter:', json.dumps(R['banc_transmitter']))
