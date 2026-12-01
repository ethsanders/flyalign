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


def load3(which=ANIMALS):
    """The requested brains.  The male brain is built from the official files; male and BANC are each calibrated to
    FlyWire by the wiring-only rule (Brain.calibrate_to), so FlyWire is always loaded."""
    B = X.load('both' if 'male' in which else 'flywire', male_source='official'); fw = B['flywire']
    if 'banc' in which:
        b = Brain.banc(BANC_RAW); b.calibrate_to(fw, shared_types(fw, b)); B['banc'] = b
    return {k: B[k] for k in ANIMALS if k in which or k == 'flywire'}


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
