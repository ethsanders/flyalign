"""Quality checks for comparing two connectomes at the level of cell types.  Wiring only unless stated.

side_label_check     which cell types carry opposite left/right labels in the two connectomes?  (logic of
                     scripts/xa_sideflip.py; between FlyWire v783 and the male CNS v1.0 it flagged 132 of 6,935
                     judged types, 127 of them ascending neurons, whose male labels follow the soma in the nerve
                     cord rather than the side where the axon enters the brain; results/sideflip/results.json)
match_confidence     a grade per cell type of how trustworthy its match between the connectomes is (logic of the
                     mask of scripts/xa_matching.py: neuron counts per side, input pattern, side ambiguity)
calibrate            weight scale that equalises the typical input per neuron (Brain.calibrate_to)
detector_sensitivity how different do two builds of the *same* neurons (e.g. two synapse detectors) look in the
                     model, with and without calibration?  (the design of docs/analysis_plan_syndet.md)

The logic is copied from the analysis scripts, which stay frozen; the thresholds are the ones fixed in their plans.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .brains import Brain, shared_types


# ---- shared helpers -------------------------------------------------------------------------------------------
def _type_inputs(brains, types):
    """Unsigned group wiring (2T, 2T) as CSC and neurons per (type, side) (T, 2), per brain."""
    W, N = [], []
    for b in brains:
        S, n = b.group_wiring(types); W.append(abs(S).tocsc()); N.append(n.reshape(len(types), 2))
    return W, N


def _io(W, N, t, s, T):
    """Input per neuron to (t, side s), split [ipsilateral partners | contralateral partners] (2T,)."""
    col = np.asarray(W[:, t * 2 + s].todense()).ravel() / max(N[t, s], 1)
    return np.concatenate([col[s::2], col[1 - s::2]])


def _corr_log(x, y):
    x = np.log1p(x); y = np.log1p(y)
    return np.nan if x.std() == 0 or y.std() == 0 else float(np.corrcoef(x, y)[0, 1])


def _same_vs_swapped(W, N, t, T):
    f = [_io(W[0], N[0], t, s, T) for s in (0, 1)]; m = [_io(W[1], N[1], t, s, T) for s in (0, 1)]
    if min(x.sum() for x in f + m) < 20:
        return None
    sw = lambda v: np.concatenate([v[T:], v[:T]])
    same = np.nanmean([_corr_log(f[s], m[s]) for s in (0, 1)])
    swap = np.nanmean([_corr_log(f[s], sw(m[s])) for s in (0, 1)])
    return float(same), float(swap)


# ---- checks -------------------------------------------------------------------------------------------------------
def side_label_check(a: Brain, b: Brain, margin: float = 0.1) -> pd.DataFrame:
    """For every cell type with neurons on both sides in both connectomes and enough input (>= 20 synapses per
    neuron on every side), correlate its input pattern (log1p of input per neuron from each partner (type, side),
    split into ipsilateral and contralateral partners) between the connectomes as labelled (r_same) and with the
    second connectome's ipsi and contra exchanged (r_swapped).  flipped = r_swapped > r_same + margin.
    Partners are all types named in both.  Returns one row per judged type."""
    types = np.array(sorted((set(a.cell_type) & set(b.cell_type)) - {""})); T = len(types)
    W, N = _type_inputs((a, b), types)
    both = (N[0] > 0).all(1) & (N[1] > 0).all(1); rows = []
    for t in np.flatnonzero(both):
        r = _same_vs_swapped(W, N, t, T)
        if r is None:
            continue
        rows.append(dict(cell_type=str(types[t]), n_a_left=int(N[0][t, 0]), n_a_right=int(N[0][t, 1]),
                         n_b_left=int(N[1][t, 0]), n_b_right=int(N[1][t, 1]), r_same=round(r[0], 3), r_swapped=round(r[1], 3)))
    df = pd.DataFrame(rows, columns=["cell_type", "n_a_left", "n_a_right", "n_b_left", "n_b_right", "r_same", "r_swapped"])
    df["flipped"] = df.r_swapped > df.r_same + margin
    return df


def apply_side_flips(brain: Brain, types) -> int:
    """Exchange the left/right labels of the neurons of `types` in `brain` (in place).  Returns neurons relabelled."""
    m = np.isin(brain.cell_type, list(types)) & (brain.side >= 0)
    brain.side = brain.side.copy(); brain.side[m] = 1 - brain.side[m]
    brain.info["side_relabelled"] = int(m.sum())
    return int(m.sum())


def match_confidence(a: Brain, b: Brain, count_range=(0.8, 1.25)) -> pd.DataFrame:
    """Grade each eligible cell type (non-sensory neurons on both sides in both connectomes, no sensory neurons):
      count_ok        neuron counts agree within count_range on both sides
      judged          enough input to compare input patterns (>= 20 synapses per neuron on every side)
      r_same, r_swap  input-pattern correlations as in side_label_check
      ambiguous_side  r_swap > r_same + 0.1
      high_confidence count_ok and judged and r_same >= median r_same of judged types and not ambiguous_side
    Between FlyWire v783 and the male CNS v1.0 this kept 2,524 of 6,949 eligible types (results/matching/mask.json)."""
    types = np.array(sorted((set(a.cell_type) | set(b.cell_type)) - {""})); T = len(types)
    elig = np.ones(T, bool)
    for x in (a, b):
        n_all = x.group_matrix(types, "all")[1].reshape(T, 2); n_ro = x.group_matrix(types, "readout")[1].reshape(T, 2)
        elig &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
    W, N = _type_inputs((a, b), types)
    r_same = np.full(T, np.nan); r_swap = np.full(T, np.nan); judged = np.zeros(T, bool)
    for t in np.flatnonzero(elig):
        r = _same_vs_swapped(W, N, t, T)
        if r is not None:
            r_same[t], r_swap[t] = r; judged[t] = True
    ratio = N[0] / np.maximum(N[1], 1)
    count_ok = ((ratio >= count_range[0]) & (ratio <= count_range[1])).all(1)
    cut = float(np.nanmedian(r_same[judged])) if judged.any() else np.nan
    amb = judged & (r_swap > r_same + 0.1)
    hc = judged & count_ok & (r_same >= cut) & ~amb
    df = pd.DataFrame(dict(cell_type=types, eligible=elig, n_a_left=N[0][:, 0], n_a_right=N[0][:, 1], n_b_left=N[1][:, 0],
                           n_b_right=N[1][:, 1], count_ok=count_ok, judged=judged, r_same=np.round(r_same, 4),
                           r_swap=np.round(r_swap, 4), ambiguous_side=amb, high_confidence=hc))
    df = df[df.eligible].drop(columns="eligible").reset_index(drop=True)
    df.attrs["r_same_median_cut"] = cut
    return df


def calibrate(target: Brain, reference: Brain) -> dict:
    """Set target.w_scale so that a typical neuron of the target receives as much total synaptic input as its
    counterpart in the reference: median over shared types of the ratio of mean input synapses per neuron.
    Wiring only.  Returns the calibration record (scale, number of types, interquartile range of the ratios)."""
    target.calibrate_to(reference, shared_types(reference, target))
    return dict(target.info["calibration"])


def detector_sensitivity(ref: Brain, alt: Brain, other: Brain | None = None, side="left", channels=None, rate: float = 60.0,
                         seconds: float = 0.5, **sim_kw) -> dict:
    """Two builds of the same neurons (ref, alt), e.g. two synapse detectors: simulate both with the LIF model on
    single-channel stimuli, with alt at scale 1 and calibrated to ref, and report the median over stimuli of the
    pattern correlation of alt's response with ref's (matched cell types, no correction).  If `other` (a different
    connectome, calibrated to ref) is given, the same score for it gives the between-connectome reference level.

    In the study, the Princeton build of FlyWire predicted the Buhmann build at 0.737 and 0.640 uncalibrated, not
    distinguishable from the male CNS (0.697 and 0.642), and at 0.925 and 0.848 once calibrated."""
    from .simulate import simulate_types
    from . import translate as tr
    builds = {"alt_uncalibrated": alt}
    cal = Brain(alt.name + "_calibrated", alt.con, alt.cell_type, alt.side, alt.sensory, 1.0, dict(alt.info))
    cal.calibrate_to(ref, shared_types(ref, cal)); builds["alt_calibrated"] = cal
    if other is not None:
        other.calibrate_to(ref, shared_types(ref, other)); builds["other_connectome"] = other
    types = np.array(sorted(set.intersection(*[set(x.cell_type) for x in [ref, *builds.values()]]) - {""}))
    if channels is None:
        channels = sorted(set.intersection(*[set(x.sensory_channels(5)) for x in [ref, *builds.values()]]))
    stimuli = [dict(channels=[c], rates=[rate]) for c in channels]
    Fr, ir = simulate_types(ref, stimuli, types, side, seconds, **sim_kw)
    T = len(types); ro = np.zeros(2 * T, bool)
    sens = set(ref.cell_type[ref.sensory])
    ro[:] = np.tile(~np.isin(types, list(sens)), 2)
    out = dict(reference=ref.name, side=side, n_stimuli=len(stimuli), channels=list(channels),
               scales={k: float(v.w_scale) for k, v in builds.items()})
    for k, x in builds.items():
        Fx, ix = simulate_types(x, stimuli, types, side, seconds, **sim_kw)
        ok = ~(ir | ix); A, B = Fr[:, 0], Fx[:, 0]
        U = ro & ((A[ok] > 0).any(0) | (B[ok] > 0).any(0))
        r = tr.corr_rows(B[ok][:, U], A[ok][:, U])
        out[k] = dict(median_correlation=float(np.nanmedian(r)) if np.isfinite(r).any() else None, n_units=int(U.sum()),
                      n_stimuli=int(ok.sum()), per_stimulus=[None if not np.isfinite(v) else round(float(v), 4) for v in r])
    return out
