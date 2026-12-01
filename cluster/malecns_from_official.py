"""Rebuild the male CNS connectome from the official flat files and compare it with the one recovered from the
third-party build (flyalign.brains.Brain.malecns_prebuilt).  NOT YET RUN AGAINST THE REAL FILES: the build machine
could not download them.  Column names follow the male CNS v1.0 release as used by github.com/joshuabradley012/brainfly
(bodyId, superclass, flywireType, type, somaSide, rootSide; body, consensus_nt; body_pre, body_post, weight).
The checksums in cluster/checksums.sha256 for the official files are the ones that project recorded, not ours."""
import argparse, sys
from pathlib import Path
import numpy as np, scipy.sparse as sp
import pyarrow.feather as feather
from flyalign.brains import Brain

ap = argparse.ArgumentParser(); ap.add_argument('--raw', required=True); ap.add_argument('--prebuilt', required=True); a = ap.parse_args()
raw = Path(a.raw)
nodes = feather.read_table(raw / 'body-annotations-male-cns-v1.0-minconf-0.5.feather').to_pandas()
nodes = nodes[nodes['superclass'].fillna('') != ''].drop_duplicates('bodyId').sort_values('bodyId').set_index('bodyId')
ids = nodes.index.to_numpy(np.int64); n = len(ids)
nt = feather.read_table(raw / 'body-neurotransmitters-male-cns-v1.0.feather', columns=['body', 'consensus_nt']).to_pandas()
nt = nt.drop_duplicates('body').set_index('body')['consensus_nt'].reindex(ids).fillna('unclear').str.lower()
sign = np.where(nt.str.contains('gaba|glutamate|histamine').to_numpy(), -1, 1).astype(np.int32)
tab = feather.read_table(raw / 'connectome-weights-male-cns-v1.0-minconf-0.5.feather', columns=['body_pre', 'body_post', 'weight'], memory_map=True)
pre, post, w = (tab.column(c).to_numpy() for c in ('body_pre', 'body_post', 'weight'))
ip = np.searchsorted(ids, pre); ip[ip == n] = 0; iq = np.searchsorted(ids, post); iq[iq == n] = 0
keep = (ids[ip] == pre) & (ids[iq] == post)
C = sp.csr_matrix((w[keep].astype(np.int32) * sign[ip[keep]], (ip[keep], iq[keep])), shape=(n, n), dtype=np.int32)
sc = nodes['superclass'].astype(str).to_numpy(dtype=str); kv = ~(np.char.startswith(sc, 'vnc') | (sc == 'ENS')); ki = np.flatnonzero(kv)
C = C[ki][:, ki].tocsr(); C.sort_indices()
ref = Brain.malecns_prebuilt(a.prebuilt)
print('official rebuild :', len(ki), 'neurons,', C.nnz, 'connections,', int(abs(C).sum()), 'synapses')
print('used so far      :', ref.n, 'neurons,', ref.con.counts.nnz, 'connections,', int(abs(ref.con.counts).sum()), 'synapses')
same_ids = len(ki) == ref.n and np.array_equal(ids[ki], ref.con.ids)
diff = (C != ref.con.counts).nnz if same_ids else None
ct = nodes['flywireType'].combine_first(nodes['type']).fillna('').astype(str).to_numpy()[ki]
print('same neuron ids:', same_ids, '| connections that differ:', diff, '| cell types identical:', bool(same_ids and np.array_equal(ct, ref.cell_type)))
ok = same_ids and diff == 0 and np.array_equal(ct, ref.cell_type)
print('IDENTICAL' if ok else 'DIFFERENT: report this, and rerun the analyses from the official rebuild'); sys.exit(0 if ok else 1)
