"""Brain.banc against the two BANC tables read independently here (docs/more_animals.md).
Needs the files: set FLYALIGN_BANC_RAW; skipped otherwise."""
import os
from pathlib import Path
import numpy as np, pytest
from flyalign.brains import Brain

RAW = os.environ.get('FLYALIGN_BANC_RAW')
pytestmark = pytest.mark.skipif(not (RAW and (Path(RAW) / 'banc_888_meta.feather').exists()), reason='BANC files not available')


def test_banc_loader_agrees_with_the_tables():
    import pyarrow.feather as feather
    b = Brain.banc(RAW); m = feather.read_table(Path(RAW) / 'banc_888_meta.feather').to_pandas().set_index('banc_888_id'); m.index = m.index.astype(np.int64)
    e = feather.read_table(Path(RAW) / 'banc_888_edgelist_simple_v2.feather').to_pandas()
    assert b.n == len(set(b.con.ids.tolist())) and np.all(np.diff(b.con.ids) > 0)
    row = m.loc[b.con.ids]
    assert not row['super_class'].isin(['glia', 'trachea', 'not_a_neuron']).any() and row['super_class'].notna().all()
    in_brain = row['region'].isin(['central_brain', 'optic_lobe']).to_numpy(); asc = row['super_class'].str.startswith('ascending').to_numpy() | (row['super_class'] == 'sensory_ascending').to_numpy()
    assert (in_brain | asc).all() and in_brain.sum() > 100_000
    # every kept neuron and no other
    want = m[~m['super_class'].fillna('').isin(['', 'glia', 'trachea', 'not_a_neuron']) & (m['region'].isin(['central_brain', 'optic_lobe']) | m['super_class'].fillna('').str.startswith('ascending') | (m['super_class'] == 'sensory_ascending'))]
    assert set(want.index) == set(b.con.ids.tolist())
    # labels
    assert np.array_equal(b.side, row['side'].map({'left': 0, 'right': 1}).fillna(-1).astype(int).to_numpy())
    assert np.array_equal(b.sensory, row['super_class'].str.contains('sensory').to_numpy())
    ft = row['fafb_cell_type'].fillna('').astype(str).to_numpy(); ct = row['cell_type'].fillna('').astype(str).to_numpy()
    assert np.array_equal(b.cell_type, np.where(ft != '', ft, ct))
    # connections: a random sample of rows of the edge list, and the totals
    pos = {int(i): k for k, i in enumerate(b.con.ids)}; inh = row['neurotransmitter_predicted'].isin(['gaba', 'glutamate', 'histamine']).to_numpy()
    e['pre'] = e['pre'].astype(np.int64); e['post'] = e['post'].astype(np.int64)
    inside = e[e['pre'].isin(pos) & e['post'].isin(pos) & (e['pre'] != e['post'])]
    assert b.con.counts.nnz == len(inside) and int(abs(b.con.counts).sum()) == int(inside['count'].sum())
    smp = inside.sample(2000, random_state=0)                              # (iterating rows would turn the 18-digit ids into floats)
    for p_, q_, c_ in zip(smp['pre'].to_numpy(), smp['post'].to_numpy(), smp['count'].to_numpy()):
        i, j = pos[int(p_)], pos[int(q_)]
        assert b.con.counts[i, j] == (-1 if inh[i] else 1) * int(c_)
    assert b.con.counts.diagonal().sum() == 0
