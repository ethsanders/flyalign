"""Regime rules of the second three-animal attempt (scripts/x3_common.py: apply_rule) on a small synthetic pair of brains."""
import sys
from pathlib import Path
import numpy as np, scipy.sparse as sp, pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from flyalign.brains import Brain
from flyalign.connectome import Connectome
import x3_common as C3


def brain(seed, flip=(), scale_e=1, scale_i=1, n_per=4):
    """Types A..F, n_per neurons per side each; A, B, C excitatory, D, E, F inhibitory; neurons in `flip` get the other sign."""
    rng = np.random.default_rng(seed); types = np.repeat(list('ABCDEF'), 2 * n_per); side = np.tile(np.repeat([0, 1], n_per), 6); n = len(types)
    sign = np.where(np.isin(types, list('ABC')), 1, -1); sign[list(flip)] *= -1
    c = rng.integers(0, 12, (n, n)); np.fill_diagonal(c, 0); c = c * np.where(sign > 0, scale_e, scale_i)[:, None] * sign[:, None]
    return Brain(f'b{seed}', Connectome(ids=np.arange(n), counts=sp.csr_matrix(c.astype(np.int32))), types.astype(str), side, np.zeros(n, bool))


def test_none_changes_nothing():
    B = dict(flywire=brain(0), banc=brain(1)); before = B['banc'].con.counts.copy(); C3.apply_rule(B, 'none')
    assert (B['banc'].con.counts != before).nnz == 0 and B['banc'].info['regime'] == dict(rule='none')


def test_sign_takes_the_type_sign_of_the_reference_and_leaves_the_reference_alone():
    fw = brain(0, flip=[0]); other = brain(1, flip=[1, 30]); raw = other.con.counts.copy(); fw_raw = fw.con.counts.copy()
    B = dict(flywire=fw, banc=other); C3.apply_rule(B, 'sign'); C = other.con.counts
    assert (fw.con.counts != fw_raw).nnz == 0                                   # FlyWire unchanged, its own odd neuron included
    assert (abs(C) != abs(raw)).nnz == 0                                        # counts untouched, only signs
    s = np.sign(np.asarray(C.sum(1)).ravel()); t = np.asarray(other.cell_type)
    assert (s[np.isin(t, list('ABC'))] > 0).all() and (s[np.isin(t, list('DEF'))] < 0).all()
    assert other.info['regime']['sign']['neurons_changed'] == 2 and other.w_scale == pytest.approx(other.info['calibration']['w_scale'])


def test_sign_ei_matches_excitatory_and_inhibitory_input_separately():
    fw = brain(0); other = brain(1, scale_e=2, scale_i=5); B = dict(flywire=fw, banc=other); C3.apply_rule(B, 'sign_ei')
    cal = other.info['calibration']; assert other.w_scale == 1 / C3.UNIT and cal['scalar_excitatory'] == pytest.approx(0.5, rel=0.25) and cal['scalar_inhibitory'] == pytest.approx(0.2, rel=0.25)
    types = np.array(list('ABCDEF')); fe, fi = C3.ei_input(fw, types); oe, oi = C3.ei_input(other, types)
    assert np.median(fe / (oe * other.w_scale)) == pytest.approx(1, abs=0.01) and np.median(fi / (oi * other.w_scale)) == pytest.approx(1, abs=0.01)
    assert np.issubdtype(other.con.counts.dtype, np.integer) and (fw.con.counts != brain(0).con.counts).nnz == 0


def test_sign_ei_t5_thresholds_all_animals_before_scaling():
    fw = brain(0); other = brain(1); raw_fw, raw_o = fw.con.counts.copy(), other.con.counts.copy(); B = dict(flywire=fw, banc=other); C3.apply_rule(B, 'sign_ei_t5')
    for b, raw in ((fw, raw_fw), (other, raw_o)):
        kept = (abs(raw) >= 5); assert (b.con.counts != 0).nnz == kept.nnz and ((b.con.counts != 0) != kept).nnz == 0
        assert b.info['regime']['threshold']['connections'] == kept.nnz and b.w_scale == 1 / C3.UNIT
    types = np.array(list('ABCDEF')); ref_e, ref_i = C3.ei_input(brain(0), types); e, i = C3.ei_input(fw, types)
    assert np.median(ref_e / (e * fw.w_scale)) == pytest.approx(1, abs=0.01) and np.median(ref_i / (i * fw.w_scale)) == pytest.approx(1, abs=0.01)


def test_unknown_rule_is_refused():
    with pytest.raises(ValueError):
        C3.apply_rule(dict(flywire=brain(0)), 'something')
