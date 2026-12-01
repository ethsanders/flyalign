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

ap = argparse.ArgumentParser(); ap.add_argument('--raw', required=True); ap.add_argument('--prebuilt', required=True)
ap.add_argument('--detail', default=None, help='directory for a description of the differences, if there are any'); a = ap.parse_args()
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
if a.detail and same_ids and diff:
    # Added 2026-12-01 after the first run against the real files reported differences.  Descriptive only: writes
    # which connections differ and tests one explanation per postsynaptic neuron (official count = integer multiple
    # of the count used so far over that neuron's whole input column, i.e. a common factor lost when integer counts
    # were recovered from the normalised weights in Brain.malecns_prebuilt).
    import json, collections
    out = Path(a.detail); out.mkdir(parents=True, exist_ok=True)
    R = ref.con.counts.tocsr(); D = (C != R).tocoo(); kid = ids[ki]
    o = np.asarray(C[D.row, D.col]).ravel().astype(np.int64); u = np.asarray(R[D.row, D.col]).ravel().astype(np.int64)
    np.savetxt(out / 'diff_connections.csv', np.column_stack([kid[D.row], kid[D.col], o, u]), fmt='%d', delimiter=',',
               header='pre_id,post_id,official,used_so_far', comments='')
    Cc, Rc = C.tocsc(), R.tocsc(); per_post = []; explained = 0
    for j in np.unique(D.col):
        co = Cc[:, j].toarray().ravel().astype(np.int64); cu = Rc[:, j].toarray().ravel().astype(np.int64); g = None
        if np.array_equal(co != 0, cu != 0) and (co != 0).any():
            q = co[co != 0] / cu[co != 0]
            if (q == q[0]).all() and q[0] == int(q[0]) and q[0] >= 2: g = int(q[0])
        nd = int((co != cu).sum()); explained += nd if g else 0
        per_post.append(dict(post_id=int(kid[j]), cell_type=str(ct[j]), superclass=str(sc[ki][j]), inputs=int((co != 0).sum()), inputs_differing=nd,
                             factor=g, in_synapses_official=int(abs(co).sum()), in_synapses_used=int(abs(cu).sum())))
    summary = dict(official=dict(neurons=int(len(ki)), connections=int(C.nnz), synapses=int(abs(C).sum())),
                   used_so_far=dict(neurons=int(ref.n), connections=int(R.nnz), synapses=int(abs(R).sum())),
                   same_neuron_ids=bool(same_ids), cell_types_identical=bool(np.array_equal(ct, ref.cell_type)), connections_differing=int(diff),
                   synapses_official_minus_used=int(abs(C).sum() - abs(R).sum()),
                   differing_by_kind=dict(present_in_one_only=int(((o == 0) | (u == 0)).sum()), sign_only=int(((abs(o) == abs(u)) & (o != u)).sum()),
                                          magnitude=int(((abs(o) != abs(u)) & (o != 0) & (u != 0)).sum())),
                   presynaptic_neurons_affected=int(len(np.unique(D.row))), postsynaptic_neurons_affected=len(per_post),
                   post_neurons_with_whole_column_integer_factor=sum(1 for r in per_post if r['factor']),
                   factors=dict(collections.Counter(str(r['factor']) for r in per_post)),
                   connections_explained_by_factor=int(explained), per_postsynaptic_neuron=per_post)
    json.dump(summary, open(out / 'comparison.json', 'w'), indent=1)
    print('detail ->', out, '|', {k: v for k, v in summary.items() if k not in ('per_postsynaptic_neuron', 'official', 'used_so_far')})
ok = same_ids and diff == 0 and np.array_equal(ct, ref.cell_type)
print('IDENTICAL' if ok else 'DIFFERENT: report this, and rerun the analyses from the official rebuild'); sys.exit(0 if ok else 1)
