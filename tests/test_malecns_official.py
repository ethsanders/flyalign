"""Brain.malecns_official against Brain.malecns_prebuilt (docs/analysis_plan_official_rerun.md, step 1): the two are
the same brain except for the connections listed in results/malecns_official/diff_connections.csv, which is the list
the first comparison on the cluster wrote (cluster/malecns_from_official.py, job 19016).
Needs the data files: set FLYALIGN_MALE_RAW (official flat files) and FLYALIGN_MALE (prebuilt); skipped otherwise."""
import os
from pathlib import Path
import numpy as np, pytest
from flyalign.brains import Brain

RAW, PRE = os.environ.get('FLYALIGN_MALE_RAW'), os.environ.get('FLYALIGN_MALE')
CSV = Path(__file__).parent.parent / 'results' / 'malecns_official' / 'diff_connections.csv'
pytestmark = pytest.mark.skipif(not (RAW and PRE and Path(RAW).is_dir() and Path(PRE).is_dir()), reason='male CNS data files not available')


def test_official_equals_prebuilt_except_the_listed_connections():
    o, p = Brain.malecns_official(RAW), Brain.malecns_prebuilt(PRE)
    assert o.n == p.n and np.array_equal(o.con.ids, p.con.ids)
    assert np.array_equal(o.cell_type, p.cell_type)
    assert np.array_equal(o.side, p.side)
    assert np.array_equal(o.sensory, p.sensory)
    assert np.array_equal(o.info['superclass'], p.info['superclass'])
    assert o.con.counts.dtype == p.con.counts.dtype == np.int32
    D = (o.con.counts != p.con.counts).tocoo()
    val = lambda b: np.asarray(b.con.counts[D.row, D.col]).ravel().tolist()
    got = sorted(zip(o.con.ids[D.row].tolist(), o.con.ids[D.col].tolist(), val(o), val(p)))
    want = sorted(map(tuple, np.loadtxt(CSV, delimiter=',', skiprows=1, dtype=np.int64).tolist()))
    assert len(want) == 763
    assert got == want
