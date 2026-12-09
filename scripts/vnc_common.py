"""Shared pieces of the nerve-cord study (docs/analysis_plan_vnc.md): male CNS v1.0 nerve cord against BANC v888 nerve
cord (female).

Calibration (wiring only, the project rule, Brain.calibrate_to): FlyWire has no nerve cord, so it cannot be the
reference directly.  The male nerve cord takes the male CNS's own scalar against FlyWire (computed by the main study's
rule on the brain; one synapse detector per dataset), and the BANC nerve cord is calibrated to the male nerve cord by
the same rule over shared nerve-cord cell types: w_scale(BANC) = w_scale(male) x median over shared types of (male mean
input synapses / BANC mean input synapses).

Channels: sensory cell types with at least 5 neurons on each side in both nerve cords, whose male CNS class is
mechanosensory (any) or gustatory and whose male CNS entry nerve (majority over the type's neurons) is a leg, wing or
haltere nerve (LEG_WING_HALTERE); placeholder names ending in 'xx' are excluded.  The male CNS annotations define class and body part, as FlyWire's did in the brain
study; BANC's own body-part label is reported next to each channel."""
import json, os
from pathlib import Path
import numpy as np
from flyalign.brains import Brain, shared_types
import xa_common as X

ANIMALS = ('male', 'banc'); SIDES = X.SIDES
BANC_RAW = os.environ.get('FLYALIGN_BANC_RAW', '/home/claude/data/banc_raw')
RES = Path(os.environ.get('FLYALIGN_VNC_RES', 'results/vnc'))
LEG_WING_HALTERE = ('ProLN', 'MesoLN', 'MetaLN', 'ADMN', 'DMetaN')     # three leg nerves; wing (anterior dorsal mesothoracic); haltere (dorsal metathoracic)
SCALE_FILE = RES / 'male_brain_scale.json'


def male_brain_scale():
    """The male CNS's wiring-only scalar against FlyWire, from the brains (cached; recomputed if missing)."""
    if SCALE_FILE.exists():
        return json.load(open(SCALE_FILE))
    fw = Brain.flywire(X.FW_DATA, X.FW_ANNOT); mb = Brain.malecns_official(X.MALE_RAW); mb.calibrate_to(fw, shared_types(fw, mb))
    r = dict(w_scale=mb.w_scale, calibration=mb.info['calibration'], note='male CNS brain (official files, nerve cord removed) calibrated to FlyWire v783 by Brain.calibrate_to')
    SCALE_FILE.parent.mkdir(parents=True, exist_ok=True); json.dump(r, open(SCALE_FILE, 'w'), indent=1)
    return r


def load():
    """{'male': male nerve cord, 'banc': BANC nerve cord}, both calibrated as described above."""
    ma = Brain.malecns_vnc_official(X.MALE_RAW); bc = Brain.banc_vnc(BANC_RAW)
    s = male_brain_scale(); ma.w_scale = float(s['w_scale']); ma.info['calibration'] = dict(rule='male CNS brain scalar against FlyWire', **s['calibration'])
    t = shared_types(ma, bc); ratio = bc.calibrate_to(ma, t); bc.w_scale = ratio * ma.w_scale
    bc.info['calibration'].update(ratio_to_male=ratio, male_w_scale=ma.w_scale, w_scale=bc.w_scale, rule='BANC nerve cord calibrated to the male nerve cord by Brain.calibrate_to, times the male scalar')
    return dict(male=ma, banc=bc)


def _majority(v):
    u, c = np.unique(v, return_counts=True); return str(u[np.argmax(c)]) if len(u) else ''


def channels(brain, min_per_side: int = 5) -> dict:
    """{cell type: (left idx, right idx)} for sensory types with a side, >= min_per_side per side ('unclear' excluded)."""
    return {t: v for t, v in brain.sensory_channels(min_per_side).items() if 'unclear' not in t}


def channel_table(B, min_per_side: int = 5):
    """Every sensory type with >= min_per_side per side in both nerve cords, with the male class and entry nerve, BANC's
    body part, neuron counts per side, and whether it is a candidate channel."""
    ma, bc = B['male'], B['banc']; cm, cb = channels(ma, min_per_side), channels(bc, min_per_side); rows = []
    for t in sorted(set(cm) & set(cb)):
        im = np.concatenate(cm[t]); ib = np.concatenate(cb[t]); cls_ = _majority(ma.info['cell_class'][im]); nerve = _majority(ma.info['entry_nerve'][im])
        ok_cls = (cls_.startswith('mechanosensory') or cls_ == 'gustatory') and not t.endswith('xx')     # 'SNppxx', 'SNtaxx': placeholder names for unassigned neurons, like 'unclear'
        rows.append(dict(type=t, male_class=cls_, male_entry_nerve=nerve, banc_body_part=_majority(bc.info['body_part'][ib]), banc_class=_majority(bc.info['cell_class'][ib]),
                         male_left=int(len(cm[t][0])), male_right=int(len(cm[t][1])), banc_left=int(len(cb[t][0])), banc_right=int(len(cb[t][1])),
                         candidate=bool(ok_cls and nerve in LEG_WING_HALTERE)))
    return rows


def candidate_channels(B, min_per_side: int = 5):
    return sorted(r['type'] for r in channel_table(B, min_per_side) if r['candidate'])


def match_stats(B):
    """How well cell types match between the two nerve cords (by name).  Per animal: neurons, neurons with a type,
    neurons whose type exists in the other animal, the share of input synapses onto such neurons; shared types."""
    out = {}; tsets = {k: set(b.cell_type[b.cell_type != '']) for k, b in B.items()}
    for k, b in B.items():
        o = [x for x in B if x != k][0]; has = b.cell_type != ''; sh = np.isin(b.cell_type, list(tsets[o])) & has
        inp = np.asarray(abs(b.con.counts).sum(0)).ravel().astype(float)
        out[k] = dict(neurons=int(b.n), typed=int(has.sum()), type_in_other=int(sh.sum()), share_type_in_other=round(float(sh.mean()), 4),
                      share_input_synapses_onto_matched=round(float(inp[sh].sum() / inp.sum()), 4), types=len(tsets[k]),
                      sensory=int(b.sensory.sum()), sensory_type_in_other=int((sh & b.sensory).sum()), connections=int(b.con.counts.nnz), synapses=int(abs(b.con.counts).sum()))
    out['shared_types'] = len(tsets['male'] & tsets['banc']); out['union_types'] = len(tsets['male'] | tsets['banc'])
    out['shared_types_eligible'] = int(len(shared_types(*B.values())))
    return out
