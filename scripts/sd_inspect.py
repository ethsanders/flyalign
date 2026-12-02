"""Structure-only look at the two FlyWire v783 synapse tables (Buhmann; Princeton) before the plan for the
synapse-detection pair is frozen.  Wiring only, no simulation, no activity.
  python -I scripts/sd_inspect.py <dir with the two csv.gz> <Shiu data dir>  ->  results/syndet/inspect.json
The tables are downloaded data: read as data only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp

raw, shiu = Path(sys.argv[1]), Path(sys.argv[2]); out = Path('results/syndet'); out.mkdir(parents=True, exist_ok=True)
FILES = dict(buhmann='connections_buhmann_no_threshold.csv.gz', princeton='connections_princeton_no_threshold.csv.gz')
ids = pd.read_csv(shiu / 'Completeness_783.csv', index_col=0).index.values.astype(np.int64); n = len(ids); pos = pd.Series(np.arange(n), index=ids)
sh = pd.read_parquet(shiu / 'Connectivity_783.parquet'); shipped_cols = list(sh.columns)
S = sp.csr_matrix((sh['Excitatory x Connectivity'].values.astype(np.int64), (sh['Presynaptic_Index'].values, sh['Postsynaptic_Index'].values)), shape=(n, n))
A = abs(S).tocsr(); res = dict(note='structure and wiring only; no simulation', model_neurons=n, shipped=dict(columns=shipped_cols, connections=int(S.nnz), synapses=int(A.sum()), min_count=int(A.data.min()),
                               autapses=int((S.diagonal() != 0).sum())))
# sign per presynaptic neuron in the shipped file
pos_out = np.asarray((S > 0).sum(1)).ravel(); neg_out = np.asarray((S < 0).sum(1)).ravel()
res['shipped']['presynaptic_sign'] = dict(with_output=int(((pos_out + neg_out) > 0).sum()), mixed_sign=int(((pos_out > 0) & (neg_out > 0)).sum()), inhibitory=int(((neg_out > 0) & (pos_out == 0)).sum()))
has_out = (pos_out + neg_out) > 0
M = {}
for name, f in FILES.items():
    df = pd.read_csv(raw / f); r = dict(columns=list(df.columns), dtypes={c: str(t) for c, t in df.dtypes.items()}, rows=int(len(df)), synapses=int(df['syn_count'].sum()),
                                       min_syn_count=int(df['syn_count'].min()), neuropils=int(df['neuropil'].nunique()), nt_types=df['nt_type'].value_counts(dropna=False).head(12).astype(int).to_dict(),
                                       autapse_rows=int((df['pre_root_id'] == df['post_root_id']).sum()))
    r['nt_types'] = {str(k): v for k, v in r['nt_types'].items()}
    allids = np.union1d(df['pre_root_id'].unique(), df['post_root_id'].unique()); r['neurons'] = int(len(allids)); r['neurons_in_model'] = int(np.isin(allids, ids).sum()); r['model_neurons_absent'] = int((~np.isin(ids, allids)).sum())
    ok = df['pre_root_id'].isin(pos.index) & df['post_root_id'].isin(pos.index) & (df['pre_root_id'] != df['post_root_id']); r['rows_between_model_neurons'] = int(ok.sum()); r['synapses_between_model_neurons'] = int(df.loc[ok, 'syn_count'].sum())
    d = df[ok]; C = sp.csr_matrix((d['syn_count'].values.astype(np.int64), (pos.loc[d['pre_root_id'].values].values, pos.loc[d['post_root_id'].values].values)), shape=(n, n)); C.sum_duplicates()
    # is a neuron's nt_type constant over its rows?
    g = d.groupby('pre_root_id')['nt_type'].nunique(dropna=False); r['presynaptic_neurons'] = int(len(g)); r['presynaptic_neurons_with_more_than_one_nt_type'] = int((g > 1).sum())
    r['presynaptic_without_output_in_shipped'] = int((~has_out[np.unique(C.nonzero()[0])]).sum())
    r['by_threshold'] = {}
    for T in (1, 2, 3, 5, 10):
        K = C.multiply(C >= T).tocsr(); K.eliminate_zeros(); both = K.multiply(A > 0).tocsr(); eq = int((both != A.multiply(K > 0)).nnz)
        r['by_threshold'][T] = dict(pairs=int(K.nnz), synapses=int(K.sum()), pairs_also_in_shipped=int(both.nnz), pairs_only_here=int(K.nnz - both.nnz), pairs_only_in_shipped=int(A.nnz - both.nnz),
                                    shared_pairs_with_a_different_count=eq, sum_abs_difference_from_shipped=int(abs(K - A).sum()))
    M[name] = C; res[name] = r; del df, d
res['buhmann_against_princeton'] = {}
for T in (1, 3, 5):
    B = M['buhmann'].multiply(M['buhmann'] >= T).tocsr(); P = M['princeton'].multiply(M['princeton'] >= T).tocsr(); B.eliminate_zeros(); P.eliminate_zeros(); both = int(B.multiply(P > 0).nnz)
    inB = np.asarray(B.sum(0)).ravel(); inP = np.asarray(P.sum(0)).ravel(); m = (inB > 0) & (inP > 0)
    res['buhmann_against_princeton'][T] = dict(pairs=dict(buhmann=int(B.nnz), princeton=int(P.nnz), both=both), synapses=dict(buhmann=int(B.sum()), princeton=int(P.sum())), sum_abs_difference=int(abs(B - P).sum()),
                                                 median_input_ratio_buhmann_over_princeton=round(float(np.median(inB[m] / inP[m])), 4), neurons_with_input_in_both=int(m.sum()))
json.dump(res, open(out / 'inspect.json', 'w'), indent=1); print(json.dumps(res, indent=1))
