"""Shared pieces of the synapse-detection pair (docs/analysis_plan_syndet.md).

The shipped FlyWire v783 model is the Buhmann table with no minimum count (results/syndet/inspect.json), so it is the
Buhmann side as it stands.  The Princeton side is built here on the same neurons by the same rule: rows between model
neurons, autapses dropped, counts summed over neuropils, every pair kept, every presynaptic neuron given the sign it
has in the shipped model (for the neurons without output there: inhibitory if the Princeton table labels them GABA or
glutamate)."""
import os
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
from flyalign.brains import Brain, shared_types
from flyalign.connectome import Connectome, sha256_file
import xa_common as X

CODEX = Path(os.environ.get('FLYALIGN_CODEX', 'data/codex_fafb_783'))
PRINCETON = 'connections_princeton_no_threshold.csv.gz'
INHIBITORY = ('GABA', 'GLUT')              # fallback only, for neurons without output in the shipped model
RES = Path('results/syndet'); OFF = Path('results/crossanimal_official')
VARIANTS = ('fwP', 'fwP1', 'maleP', 'fwHw', 'fwHe')   # simulated here; the Buhmann side and its male are the official rerun; fwHw/fwHe: docs/analysis_plan_edgesplit.md
SIDES = X.SIDES


def princeton_brain(ref):
    """Brain on the neurons, types and sides of `ref` (the shipped FlyWire v783) with the Princeton synapse counts."""
    f = CODEX / 'built' / 'princeton_T1.npz'; fj = CODEX / 'built' / 'princeton_T1.json'
    if f.exists() and fj.exists(): C = sp.load_npz(f).tocsr(); built = __import__('json').load(open(fj))
    else:
        pos = pd.Series(np.arange(ref.n), index=ref.con.ids); df = pd.read_csv(CODEX / PRINCETON, usecols=['pre_root_id', 'post_root_id', 'syn_count', 'nt_type'])
        rows = int(len(df)); df = df[df['pre_root_id'].isin(pos.index) & df['post_root_id'].isin(pos.index) & (df['pre_root_id'] != df['post_root_id'])]
        ip, iq = pos.loc[df['pre_root_id'].values].values, pos.loc[df['post_root_id'].values].values
        C = sp.csr_matrix((df['syn_count'].values.astype(np.int64), (ip, iq)), shape=(ref.n, ref.n)); C.sum_duplicates(); C.eliminate_zeros()
        S = ref.con.counts; pos_o = np.asarray((S > 0).sum(1)).ravel(); neg_o = np.asarray((S < 0).sum(1)).ravel(); has = (pos_o + neg_o) > 0
        inh = np.zeros(ref.n, bool); inh[ip] = np.isin(df['nt_type'].astype(str).str.upper().values, INHIBITORY)      # one label per presynaptic neuron in this table
        sg = np.where(has, np.where(neg_o > 0, -1, 1), np.where(inh, -1, 1)).astype(np.int64); pre = np.zeros(ref.n, bool); pre[ip] = True; both = has & pre
        built = dict(rows_in_file=rows, rows_used=int(len(df)), presynaptic_neurons=int(pre.sum()), sign_from_shipped=int(both.sum()), sign_from_princeton_label=int((pre & ~has).sum()),
                     label_agrees_with_shipped_sign=round(float(((sg[both] < 0) == inh[both]).mean()), 4))
        C = (sp.diags(sg) @ C).tocsr().astype(np.int32); C.sort_indices(); f.parent.mkdir(parents=True, exist_ok=True); sp.save_npz(f, C); __import__('json').dump(built, open(fj, 'w'))
    prov = dict(source='FlyWire Codex, fafb 783', file=PRINCETON, sha256=sha256_file(CODEX / PRINCETON), detector='princeton', min_synapses_per_pair=1, build=built,
                n_neurons=int(ref.n), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
    info = dict(dataset='FlyWire v783, Princeton synapses (Codex), annotations Schlegel et al.', cell_class=ref.info['cell_class'])
    return Brain('flywire783_princeton', Connectome(ids=ref.con.ids, counts=C, provenance=prov), ref.cell_type, ref.side, ref.sensory, 1.0, info)


def hybrid_brain(ref, pr, mode):
    """docs/analysis_plan_edgesplit.md.  mode 'weights': Buhmann edge set, Princeton count on every shared pair.
    mode 'edges': Princeton edge set, Buhmann count on every shared pair (Princeton count on Princeton-only pairs).
    Signs: each presynaptic neuron's sign as in `ref` (shipped), else as in `pr` (Princeton-label fallback)."""
    Bc = ref.con.counts.tocsr().astype(np.int64); Pc = pr.con.counts.tocsr().astype(np.int64)
    sgn = np.asarray(np.sign(Bc.sum(1))).ravel(); sgn_p = np.asarray(np.sign(Pc.sum(1))).ravel(); sgn = np.where(sgn != 0, sgn, sgn_p); sgn[sgn == 0] = 1
    aB, aP = abs(Bc), abs(Pc); shared = aB.multiply(aP > 0).astype(bool).astype(np.int64)
    if mode == 'weights': A = aB - aB.multiply(shared) + aP.multiply(shared)
    elif mode == 'edges': A = aP - aP.multiply(shared) + aB.multiply(shared)
    else: raise ValueError(mode)
    A = A.tocsr(); A.eliminate_zeros(); C = (sp.diags(sgn) @ A).tocsr().astype(np.int32); C.sort_indices()
    prov = dict(source='FlyWire Codex, fafb 783', build=f'hybrid ({mode}) of the shipped Buhmann table and {PRINCETON}', plan='docs/analysis_plan_edgesplit.md',
                n_neurons=int(ref.n), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()), shared_pairs=int(shared.nnz))
    return Brain(f'flywire783_hybrid_{mode}', Connectome(ids=ref.con.ids, counts=C, provenance=prov), ref.cell_type, ref.side, ref.sensory, 1.0, dict(ref.info))


def male():
    ma = Brain.malecns_official(X.MALE_RAW); ma.info['male_source'] = 'official'; return ma


def load(which):
    """dict of the requested brains.  fwB: the shipped FlyWire v783 (Buhmann synapses), scale 1.  fwP: Princeton-built,
    calibrated to fwB.  fwP1: Princeton-built, scale 1.  maleB / maleP: the male brain calibrated to fwB / to fwP1."""
    which = set(which); fwB = Brain.flywire(X.FW_DATA, X.FW_ANNOT); out = {}
    if 'fwB' in which: out['fwB'] = fwB
    if 'fwP1' in which or 'maleP' in which:
        fwP1 = princeton_brain(fwB)
        if 'fwP1' in which: out['fwP1'] = fwP1
        if 'maleP' in which:
            m = male(); m.calibrate_to(fwP1, shared_types(fwP1, m)); X.apply_side_rule(m); out['maleP'] = m
    if 'fwP' in which:
        fwP = princeton_brain(fwB); fwP.calibrate_to(fwB, shared_types(fwB, fwP)); out['fwP'] = fwP
    for v, mode in (('fwHw', 'weights'), ('fwHe', 'edges')):
        if v in which:
            h = hybrid_brain(fwB, princeton_brain(fwB), mode); h.calibrate_to(fwB, shared_types(fwB, h)); out[v] = h
    if 'maleB' in which:
        m = male(); m.calibrate_to(fwB, shared_types(fwB, m)); X.apply_side_rule(m); out['maleB'] = m
    return out
