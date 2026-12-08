"""Shared pieces of the hemibrain study (docs/analysis_plan_hemibrain.md): FlyWire v783 (female), hemibrain v1.2
(female, right central brain, cut at the volume boundary) and, for the comparison of interest, the male CNS.

Cell types are matched by name through the FlyWire annotations' hemibrain_type column (Schlegel et al. 2024).  The
FlyWire cell types and hemibrain types are the two sides of a bipartite graph (an edge for every FlyWire neuron that
has both, one edge per hemibrain type in a comma-separated entry); each connected component becomes one label, the
sorted FlyWire cell types joined by '|'.  The same label replaces the FlyWire cell type in FlyWire and in the male CNS
(whose types are FlyWire-matched names), and the hemibrain type in the hemibrain.  FlyWire types without a hemibrain
counterpart keep their name; hemibrain types without a FlyWire counterpart become 'hb:<type>' and are never shared.

Instances: FlyWire left and right, hemibrain right, male CNS right.  Only the stimulated side's groups are units, so
the left half of the hemibrain (partial) is simulated but never read out."""
import json, os
from pathlib import Path
import numpy as np, pandas as pd
from flyalign.brains import Brain, frame_order
import xa_common as X

HB_RAW = os.environ.get('FLYALIGN_HB_RAW', '/home/claude/data/hemibrain_raw')
RES = Path(os.environ.get('FLYALIGN_HB_RES', 'results/hemibrain'))
DRIVEN = os.environ.get('FLYALIGN_HB_DRIVEN', '')
INSTANCES = (('flywire', 'left'), ('flywire', 'right'), ('hemibrain', 'right'), ('male', 'right'))
SIDES = X.SIDES


def type_map(fw_annot=X.FW_ANNOT):
    """({FlyWire cell type: label}, {hemibrain type: label}, component table)."""
    a = pd.read_csv(fw_annot, sep='\t', usecols=['root_id', 'cell_type', 'hemibrain_type'], low_memory=False).drop_duplicates('root_id')
    a = a[a.cell_type.notna() & a.hemibrain_type.notna()]
    parent = {}
    def find(x):
        while parent.setdefault(x, x) != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for c, h in zip(a.cell_type.astype(str), a.hemibrain_type.astype(str)):
        for hh in (s.strip() for s in h.split(',')):
            if hh: parent[find('fw:' + c)] = find('hb:' + hh)
    comp = {}
    for x in list(parent): comp.setdefault(find(x), []).append(x)
    fwm, hbm, tab = {}, {}, []
    for members in comp.values():
        f = sorted(m[3:] for m in members if m.startswith('fw:')); h = sorted(m[3:] for m in members if m.startswith('hb:')); lab = '|'.join(f)
        for x in f: fwm[x] = lab
        for x in h: hbm[x] = lab
        tab.append(dict(label=lab, flywire=f, hemibrain=h))
    return fwm, hbm, tab


def load(calibrate_hb=True, driven=None):
    """{'flywire', 'hemibrain', 'male'} with harmonised labels; hemibrain calibrated to FlyWire by the wiring-only rule
    over the shared labels whose hemibrain neurons are all non-cropped; driven types marked after calibration."""
    B = X.load('both', male_source='official'); fw, ma = B['flywire'], B['male']
    fw_sens_type = pd.Series(np.asarray(fw.sensory)).groupby(np.asarray(fw.cell_type, dtype=str)).mean()
    hb = Brain.hemibrain(HB_RAW); fwm, hbm, tab = type_map()
    relab = lambda ct: np.array([fwm.get(t, t) for t in np.asarray(ct, dtype=str)], dtype=object).astype(str)
    fw.cell_type = relab(fw.cell_type); ma.cell_type = relab(ma.cell_type)
    hb.cell_type = np.array([hbm.get(t, 'hb:' + t) if t else '' for t in hb.cell_type], dtype=object).astype(str)
    # a hemibrain neuron is sensory when most FlyWire neurons of the FlyWire types in its label are sensory; unmatched ORN types too
    sens_lab = {}
    for r in tab:
        v = [fw_sens_type[t] for t in r['flywire'] if t in fw_sens_type.index]; sens_lab[r['label']] = bool(v) and float(np.mean(v)) > 0.5
    hb.sensory = np.array([sens_lab.get(t, False) or t.startswith('hb:ORN') for t in hb.cell_type])
    hb.info['type_components'] = tab
    if calibrate_hb:
        hb.calibrate_to(fw, calibration_types(fw, hb))
    B = dict(flywire=fw, hemibrain=hb, male=ma)
    driven = DRIVEN if driven is None else driven
    if driven:
        types = json.load(open(driven))['types']
        for b in B.values():
            m = np.isin(b.cell_type, types); assert not (m & b.sensory).any(); b.sensory = b.sensory | m; b.info['driven_central_neurons'] = int(m.sum())
    return B


def hb_whole_types(hb):
    """Labels whose hemibrain neurons are all non-cropped (inside the volume)."""
    ct = np.asarray(hb.cell_type, dtype=str); cr = np.asarray(hb.info['cropped'], bool)
    s = pd.Series(cr).groupby(ct).any()
    return set(s.index[~s.values]) - {''}


def calibration_types(fw, hb):
    """Shared labels: non-sensory neurons on both sides in FlyWire, on the right in the hemibrain, all hemibrain neurons non-cropped."""
    ok = (fw.cell_type != '') & ~fw.sensory
    f = set(fw.cell_type[ok & (fw.side == 0)]) & set(fw.cell_type[ok & (fw.side == 1)])
    h = set(hb.cell_type[(hb.cell_type != '') & ~hb.sensory & (hb.side == 1)]) & hb_whole_types(hb)
    return np.array(sorted((f & h) - {''}))


def universe(B):
    return np.array(sorted(set().union(*(set(np.asarray(b.cell_type, dtype=str)) for b in B.values())) - {''}))


def unit_eligible(B, types):
    """Per label: readout neurons and no sensory neuron in every instance's side (FlyWire both sides, hemibrain right with
    every hemibrain neuron of the label non-cropped, male right).  Frame coordinates: the stimulated side only."""
    T = len(types); el = np.ones(T, bool)
    for name, b in B.items():
        n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2)
        sides = [0, 1] if name == 'flywire' else [1]
        el &= (n_ro[:, sides] > 0).all(1) & (n_all[:, sides] == n_ro[:, sides]).all(1)
        # no sensory neuron of the label anywhere in that brain
        ct = np.asarray(b.cell_type, dtype=str); sens = set(ct[np.asarray(b.sensory, bool)]); el &= ~np.isin(types, list(sens))
    el &= np.isin(types, list(hb_whole_types(B['hemibrain'])))
    return el


def channel_neurons(b, name, side, label):
    """Indices of the neurons of `label` driven when `b` is stimulated on `side`."""
    ct = np.asarray(b.cell_type, dtype=str)
    return np.flatnonzero((ct == label) & (b.side == SIDES.index(side)))
