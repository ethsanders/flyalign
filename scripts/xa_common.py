"""Shared pieces of the cross-animal study (docs/analysis_plan_crossanimal.md)."""
import json, os
from pathlib import Path
import numpy as np
from flyalign.brains import Brain, shared_types

# Data locations, the male-brain source and the results folder can be set from the environment, so that the analysis
# scripts run unchanged on another machine or on another results folder.  The defaults are those of the machine the
# first results were made on, and the male source stays 'prebuilt' so that those results remain reproducible.
FW_DATA = os.environ.get('FLYALIGN_FW_DATA', '/home/claude/ref/Drosophila_brain_model')
FW_ANNOT = os.environ.get('FLYALIGN_FW_ANNOT', '/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv')
MALE = os.environ.get('FLYALIGN_MALE', '/home/claude/data/malecns_prebuilt')
MALE_RAW = os.environ.get('FLYALIGN_MALE_RAW', '/home/claude/data/malecns_raw')
MALE_SOURCE = os.environ.get('FLYALIGN_MALE_SOURCE', 'prebuilt')
MALE_SOURCES = ('prebuilt', 'official')
RES = Path(os.environ.get('FLYALIGN_XA_RES', 'results/crossanimal'))
CLASSES = tuple(os.environ.get('FLYALIGN_XA_CLASSES', 'gustatory,mechanosensory').split(','))   # FlyWire sensory classes that may supply channels
BRAINS = ('flywire', 'male'); SIDES = ('left', 'right')
# Central-channel study only (docs/analysis_plan_central.md): a json list of non-sensory cell types that are driven as
# stimulus channels.  Their neurons are marked as input neurons after calibration, so that they are driven, never read out,
# and their types never units, by the same code that handles sensory neurons.  Unset in every other study.
DRIVEN = os.environ.get('FLYALIGN_XA_DRIVEN', '')
SIDE_RULE = os.environ.get('FLYALIGN_MALE_SIDE_RULE', 'wiring_matched')   # default since 2026-12-06 (docs/analysis_plan_sidefix.md); 'soma' reproduces results/published_soma_labels


def _sensory_sign(brains):
    """Vision study only (docs/analysis_plan_vision.md): FLYALIGN_SENSORY_SIGN='+1' or '-1' sets the sign of every
    outgoing connection of the sensory neurons whose cell type is a candidate channel (candidate_channels) in both
    brains.  Applied after calibration (which uses unsigned counts).  Unset in every other study."""
    sg = os.environ.get('FLYALIGN_SENSORY_SIGN', '')
    if not sg or 'male' not in brains: return brains
    s = int(sg); ch = candidate_channels(brains['flywire'], brains['male'])
    for b in brains.values():
        m = np.isin(b.cell_type, ch) & b.sensory; C = b.con.counts.tocsr().copy(); C.sort_indices()
        rows = np.repeat(np.arange(C.shape[0]), np.diff(C.indptr)); sel = m[rows]
        b.info['sensory_sign'] = dict(sign=s, types=list(ch), neurons=int(m.sum()), flipped_connections=int((np.sign(C.data[sel]) != s).sum()))
        C.data[sel] = np.abs(C.data[sel]) * s; b.con.counts = C
    return brains


def _dra_split(brains):
    """Vision study only (docs/analysis_plan_vision.md): FLYALIGN_VIS_DRA=1 gives the dorsal-rim-area photoreceptors their
    own channels, R7_DRA and R8_DRA: FlyWire R7/R8 with cell_sub_class 'DRA'; male CNS R7d/R8d (raw type, official
    files).  All other R7 and R8 neurons keep their type (including the male's R7_unclear / R8_unclear).  Unset elsewhere."""
    if os.environ.get('FLYALIGN_VIS_DRA', '') != '1': return brains
    for name, b in brains.items():
        ct = np.asarray(b.cell_type).astype(object).copy()
        if name == 'flywire': dra = (np.asarray(b.info['cell_sub_class']) == 'DRA') & np.isin(ct, ['R7', 'R8']) & b.sensory
        else: dra = np.isin(np.asarray(b.info['raw_type']), ['R7d', 'R8d']) & np.isin(ct, ['R7', 'R8']) & b.sensory
        ct[dra] = ct[dra] + '_DRA'; b.cell_type = ct.astype(str); b.info['dra_relabelled'] = int(dra.sum())
    return brains


def _mark_driven(brains):
    brains = _sensory_sign(_dra_split(brains))
    if not DRIVEN: return brains
    types = json.load(open(DRIVEN))['types']
    for b in brains.values():
        m = np.isin(b.cell_type, types); assert not (m & b.sensory).any(); b.sensory = b.sensory | m; b.info['driven_central_neurons'] = int(m.sum())
    return brains


def load(which, fw_data=FW_DATA, fw_annot=FW_ANNOT, male=MALE, calibrate=True, male_source=None, male_raw=MALE_RAW):
    """Returns dict of the requested brains ('flywire', 'male' or 'both').  The male brain is calibrated to FlyWire
    (wiring-only rule, Brain.calibrate_to), which needs both, so 'male' loads FlyWire as well.
    male_source: 'prebuilt' (third-party build, known defect, see Brain.malecns_prebuilt) or 'official' (flat files in
    male_raw); None takes FLYALIGN_MALE_SOURCE, which defaults to 'prebuilt'."""
    male_source = male_source or MALE_SOURCE
    if male_source not in MALE_SOURCES:
        raise ValueError(f'male_source must be one of {MALE_SOURCES}, got {male_source!r}')
    fw = Brain.flywire(fw_data, fw_annot)
    if which == 'flywire':
        return _mark_driven(dict(flywire=fw))
    ma = Brain.malecns_official(male_raw) if male_source == 'official' else Brain.malecns_prebuilt(male)
    ma.info['male_source'] = male_source
    if calibrate:
        ma.calibrate_to(fw, shared_types(fw, ma))
        # Calibration-sensitivity study only (docs/analysis_plan_calib.md): the analysis is told that the male brain
        # was simulated with its weight scale multiplied by this factor.  Never set while simulating (gpu_run.py has --w-mult).
        wm = float(os.environ.get('FLYALIGN_MALE_WMULT', '1'))
        if wm != 1.0:
            ma.w_scale *= wm; ma.info['w_mult_analysis'] = wm
    apply_side_rule(ma)
    return _mark_driven(dict(flywire=fw, male=ma))


def apply_side_rule(ma):
    """The male side-label rule of FLYALIGN_MALE_SIDE_RULE (docs/analysis_plan_sidefix.md), applied after calibration."""
    if SIDE_RULE == 'wiring_matched':
        # Side-label study only (docs/analysis_plan_sidefix.md): the male labels of the cell types listed in
        # results/sideflip/results.json (input pattern matches FlyWire only with left and right exchanged; wiring only) are exchanged.
        ft = [r['type'] for r in json.load(open(os.environ.get('FLYALIGN_SIDEFLIP', 'results/sideflip/results.json')))['flipped']]
        m = np.isin(ma.cell_type, ft) & (ma.side >= 0); ma.side = ma.side.copy(); ma.side[m] = 1 - ma.side[m]; ma.info['side_relabelled'] = int(m.sum())
    if SIDE_RULE == 'root_for_ascending':
        # Side-label study only (docs/analysis_plan_sidefix.md): FlyWire is a brain volume, so an ascending neuron's side there is
        # where it enters the brain; the male CNS labels it by soma side, in the nerve cord, which is the opposite side for
        # crossing neurons.  This rule labels male ascending neurons by root side (entry into the brain) where given.
        m = (np.char.find(ma.info['superclass'].astype(str), 'ascending') >= 0) & (ma.info['root_side'] >= 0)
        ma.info['side_relabelled'] = int((ma.side[m] != ma.info['root_side'][m]).sum()); ma.side = ma.side.copy(); ma.side[m] = ma.info['root_side'][m]
    return ma


def candidate_channels(fw, ma, min_per_side=5):
    """Gustatory / mechanosensory sensory types (FlyWire class) with >= min_per_side neurons on each side in both animals."""
    cf, cm = fw.sensory_channels(min_per_side), ma.sensory_channels(min_per_side); cc = fw.info['cell_class']
    if DRIVEN: return sorted(t for t in json.load(open(DRIVEN))['types'] if t in cf and t in cm)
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
