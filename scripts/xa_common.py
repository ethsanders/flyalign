"""Shared pieces of the cross-animal study (docs/analysis_plan_crossanimal.md)."""
import json
from pathlib import Path
import numpy as np
from flyalign.brains import Brain, shared_types

FW_DATA = '/home/claude/ref/Drosophila_brain_model'
FW_ANNOT = '/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv'
MALE = '/home/claude/data/malecns_prebuilt'
RES = Path('results/crossanimal')
CLASSES = ('gustatory', 'mechanosensory')
BRAINS = ('flywire', 'male'); SIDES = ('left', 'right')


def load(which, fw_data=FW_DATA, fw_annot=FW_ANNOT, male=MALE, calibrate=True):
    """Returns dict of the requested brains ('flywire', 'male' or 'both').  The male brain is calibrated to FlyWire
    (wiring-only rule, Brain.calibrate_to), which needs both, so 'male' loads FlyWire as well."""
    fw = Brain.flywire(fw_data, fw_annot)
    if which == 'flywire':
        return dict(flywire=fw)
    ma = Brain.malecns_prebuilt(male)
    if calibrate:
        ma.calibrate_to(fw, shared_types(fw, ma))
    return dict(flywire=fw, male=ma)


def candidate_channels(fw, ma, min_per_side=5):
    """Gustatory / mechanosensory sensory types (FlyWire class) with >= min_per_side neurons on each side in both animals."""
    cf, cm = fw.sensory_channels(min_per_side), ma.sensory_channels(min_per_side); cc = fw.info['cell_class']
    return sorted(t for t in set(cf) & set(cm) if cc[cf[t][0][0]] in CLASSES and 'unclear' not in t)


def build_library(channels, seed=20261202, n_folds=5, n_multi=26, n_reserved=6):
    """Pure function of the channel list and the seed.  Each fold: every channel alone twice, then n_multi mixtures of
    2-3 channels of that fold; the last n_reserved multi-channel mixtures of each fold are 'reserved' (never used to fit)."""
    rng = np.random.default_rng(seed); ch = list(rng.permutation(sorted(channels)))
    folds = [sorted(ch[f::n_folds]) for f in range(n_folds)]; mixtures = []
    rate = lambda k: [round(float(r), 1) for r in rng.uniform(20, 100, size=k)]
    for f, pool in enumerate(folds):
        for c in pool:
            for rep in range(2):
                mixtures.append(dict(id=f'f{f}s{len(mixtures):03d}', fold=f, kind='single', channels=[c], rates=rate(1)))
        for m in range(n_multi):
            k = min(int(rng.choice([2, 3])), len(pool)); cs = sorted(rng.choice(pool, size=k, replace=False).tolist())
            mixtures.append(dict(id=f'f{f}m{len(mixtures):03d}', fold=f, kind='reserved' if m >= n_multi - n_reserved else 'multi', channels=cs, rates=rate(k)))
    return dict(seed=seed, channels=sorted(channels), folds=folds, mixtures=mixtures)
