"""Shared pieces of the three-animal study (docs/analysis_plan_threeanimal.md): FlyWire (female), male CNS, BANC (female).

Sensory channels are named by sensory cell type, except that Johnston's-organ types are reduced to their zone
('JO-' plus the first letter of the subtype: JO-A, JO-B, JO-C, JO-E, JO-F).  The reason is in the data, not in a
result: BANC annotates Johnston's-organ subtypes on one side only, so finer names do not exist on both sides there."""
import json, os
from pathlib import Path
import numpy as np
from flyalign.brains import Brain, shared_types
import xa_common as X

ANIMALS = ('flywire', 'male', 'banc'); SIDES = X.SIDES
BANC_RAW = os.environ.get('FLYALIGN_BANC_RAW', '/home/claude/data/banc_raw')
RES = Path(os.environ.get('FLYALIGN_X3_RES', 'results/threeanimal'))
PAIRS = (('flywire', 'male'), ('flywire', 'banc'), ('male', 'banc'))


def channel_name(cell_type: str) -> str:
    return 'JO-' + cell_type[3] if cell_type.startswith('JO-') and len(cell_type) > 3 else cell_type


def load3(which=ANIMALS, rule=None):
    """The requested brains.  The male brain is built from the official files; male and BANC are each calibrated to
    FlyWire by the wiring-only rule (Brain.calibrate_to), so FlyWire is always loaded.
    rule (default: FLYALIGN_X3_RULE, else 'none'): a regime rule of the second attempt, see apply_rule."""
    B = X.load('both' if 'male' in which else 'flywire', male_source='official'); fw = B['flywire']
    if 'banc' in which:
        b = Brain.banc(BANC_RAW); b.calibrate_to(fw, shared_types(fw, b)); B['banc'] = b
        if X.SIDE_RULE == 'wiring_matched':                              # docs/analysis_plan_sidefix.md, addendum on BANC
            ft = [r['type'] for r in json.load(open(os.environ.get('FLYALIGN_SIDEFLIP_BANC', 'results/sideflip_banc/results.json')))['flipped']]
            m = np.isin(b.cell_type, ft) & (b.side >= 0); b.side = b.side.copy(); b.side[m] = 1 - b.side[m]; b.info['side_relabelled'] = int(m.sum())
    apply_rule(B, RULE if rule is None else rule)
    return {k: B[k] for k in ANIMALS if k in which or k == 'flywire'}


# ---- regime rules of the second attempt (docs/analysis_plan_threeanimal2.md) ---------------------------------------
# 'none'       : the first attempt.  All published connections, each animal's own transmitter signs, one calibration
#                scalar per animal.
# 'sign'       : in the male brain and BANC a neuron whose cell type exists in FlyWire takes the sign that type has in
#                FlyWire (majority of the type's output synapses there).  FlyWire unchanged.  One scalar as before.
# 'sign_ei'    : 'sign', and two calibration scalars per animal, one for excitatory and one for inhibitory synapses,
#                each the median over shared cell types of FlyWire's mean input of that sign over the animal's.
# 'sign_ei_t5' : 'sign_ei' on connections with at least 5 synapses, in all three animals (FlyWire included; its two
#                scalars bring its thresholded input back to that of the unthresholded FlyWire).
# With two scalars the weights are stored as integers in units of 1/UNIT synapse (rounded), so that the simulator's
# exact integer delivery is kept; w_scale is then 1/UNIT.
RULES = ('none', 'sign', 'sign_ei', 'sign_ei_t5'); RULE = os.environ.get('FLYALIGN_X3_RULE', 'none'); UNIT = 1024
PLAN = os.environ.get('FLYALIGN_X3_PLAN', 'docs/analysis_plan_threeanimal.md')


def _with_counts(b, C):
    from dataclasses import replace
    C = C.tocsr(); C.sort_indices(); b.con = replace(b.con, counts=C)


def _row(C):
    return np.repeat(np.arange(C.shape[0]), np.diff(C.indptr))


def type_signs(fw) -> dict:
    """{cell type: +1 or -1}: the sign carried by the majority of the type's output synapses in FlyWire (ties left out)."""
    C = fw.con.counts.tocsr(); net = np.asarray(C.sum(1)).ravel().astype(float); ct = np.asarray(fw.cell_type, dtype=str); k = ct != ''
    u, inv = np.unique(ct[k], return_inverse=True); s = np.sign(np.bincount(inv, weights=net[k], minlength=len(u))).astype(int)
    return {t: int(v) for t, v in zip(u, s) if v != 0}


def impose_signs(b, tsign: dict) -> dict:
    """Give every neuron of b whose cell type is in tsign that sign on all its outgoing synapses.  Returns what changed."""
    C = b.con.counts.tocsr().copy(); own = np.sign(np.asarray(C.sum(1)).ravel()).astype(int); out = np.asarray(abs(C).sum(1)).ravel().astype(float)
    want = np.array([tsign.get(t, 0) for t in np.asarray(b.cell_type, dtype=str)]); flip = (want != 0) & (own != 0) & (want != own)
    C.data = C.data * np.where(flip, -1, 1)[_row(C)].astype(C.data.dtype); _with_counts(b, C)
    return dict(neurons_with_a_flywire_type_sign=int((want != 0).sum()), neurons_changed=int(flip.sum()), share_of_synapses_changed=round(float(out[flip].sum() / out.sum()), 4),
                made_inhibitory=round(float(out[flip & (want < 0)].sum() / out.sum()), 4), made_excitatory=round(float(out[flip & (want > 0)].sum() / out.sum()), 4))


def ei_input(b, types):
    """Mean excitatory and mean inhibitory input synapses per neuron for each type (readout neurons only; NaN if absent)."""
    C = b.con.counts.tocsc(); pos, neg = C.copy(), C.copy(); pos.data = np.where(C.data > 0, C.data, 0); neg.data = np.where(C.data < 0, -C.data, 0)
    lut = {t: i for i, t in enumerate(types)}; code = np.array([lut.get(t, -1) for t in np.asarray(b.cell_type, dtype=str)]); ok = (code >= 0) & ~np.asarray(b.sensory, bool)
    k = np.bincount(code[ok], minlength=len(types)); out = []
    for M in (pos, neg):
        v = np.asarray(M.sum(0)).ravel().astype(float); out.append(np.where(k > 0, np.bincount(code[ok], weights=v[ok], minlength=len(types)) / np.maximum(k, 1), np.nan))
    return out


def _median_ratio(a, o):
    m = np.isfinite(a) & np.isfinite(o) & (a > 0) & (o > 0); r = a[m] / o[m]
    return float(np.median(r)), dict(n_types=int(m.sum()), iqr=[float(np.quantile(r, q)) for q in (0.25, 0.75)])


def calibrate_ei(b, ref_e, ref_i, types) -> dict:
    """Two scalars (excitatory, inhibitory) against the reference inputs ref_e, ref_i (per type, over `types`); the
    counts of b become integers in units of 1/UNIT synapse and w_scale 1/UNIT."""
    e, i = ei_input(b, types); se, de = _median_ratio(ref_e, e); si, di = _median_ratio(ref_i, i)
    C = b.con.counts.tocsr().astype(np.int64); C.data = np.rint(C.data * np.where(C.data > 0, se, si) * UNIT).astype(np.int64); C.eliminate_zeros(); _with_counts(b, C)
    b.w_scale = 1.0 / UNIT
    return dict(scalar_excitatory=se, scalar_inhibitory=si, excitatory=de, inhibitory=di, unit=UNIT)


def apply_rule(B, rule):
    """Apply a regime rule in place to the loaded brains (B must contain 'flywire').  Records what was done in info['regime']."""
    if rule not in RULES:
        raise ValueError(f'rule must be one of {RULES}, got {rule!r}')
    for b in B.values():
        b.info['regime'] = dict(rule=rule)
    if rule == 'none':
        return B
    fw = B['flywire']; tsign = type_signs(fw); others = [k for k in B if k != 'flywire']
    ref = {}                                                      # per animal: shared types, and the inputs of the unthresholded, unchanged FlyWire
    for k in others:
        t = shared_types(fw, B[k]); ref[k] = (t, *ei_input(fw, t))
    fw_types = np.array(sorted(set(np.asarray(fw.cell_type, dtype=str)[~np.asarray(fw.sensory, bool)]) - {''})); fw_ref = ei_input(fw, fw_types)
    for k in others:
        B[k].info['regime']['sign'] = impose_signs(B[k], tsign)
    if rule == 'sign':
        for k in others:
            B[k].calibrate_to(fw, ref[k][0])                      # unsigned, so the scalar is that of the first attempt
        return B
    if rule == 'sign_ei_t5':
        for b in B.values():
            C = b.con.counts.tocsr().copy(); n0 = C.nnz; s0 = int(abs(C).sum()); C.data[np.abs(C.data) < 5] = 0; C.eliminate_zeros(); _with_counts(b, C)
            b.info['regime']['threshold'] = dict(at_least=5, connections_before=int(n0), connections=int(C.nnz), synapses_before=s0, synapses=int(abs(C).sum()))
        fw.info['regime']['calibration_ei'] = fw.info['calibration'] = calibrate_ei(fw, fw_ref[0], fw_ref[1], fw_types)
    for k in others:
        B[k].info['regime']['calibration_ei'] = B[k].info['calibration'] = calibrate_ei(B[k], ref[k][1], ref[k][2], ref[k][0])
    return B


def channels(brain, min_per_side: int = 5) -> dict:
    """{channel: (left idx, right idx)} over sensory neurons with a cell type and a side, by channel_name."""
    out = {}; ct = np.asarray(brain.cell_type, dtype=str)                 # FlyWire's cell types arrive as a pandas string array
    ok = np.flatnonzero(np.asarray(brain.sensory, dtype=bool) & (ct != '') & (brain.side >= 0) & (np.char.find(ct, 'unclear') < 0))
    names = np.array([channel_name(t) for t in ct[ok]])
    for c in np.unique(names):
        i = ok[names == c]; l, r = i[brain.side[i] == 0], i[brain.side[i] == 1]
        if len(l) >= min_per_side and len(r) >= min_per_side:
            out[str(c)] = (l, r)
    return out


def candidate_channels(B, min_per_side: int = 5):
    """Channels with at least min_per_side neurons on each side in every animal whose FlyWire neurons are all of class
    gustatory or mechanosensory (the classes of the two-animal study)."""
    fw = B['flywire']; ch = {k: channels(b, min_per_side) for k, b in B.items()}; cc = fw.info['cell_class']
    common = set.intersection(*(set(v) for v in ch.values()))
    return sorted(c for c in common if all(cc[i] in X.CLASSES for i in np.concatenate(ch['flywire'][c])))
