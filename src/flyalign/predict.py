"""Cross-connectome predictor: if a stimulus is moved from one connectome model to another, which cell types are
predicted to respond differently, and by how much?

This is the cell-type threshold-linear reduction of the Shiu et al. 2024 LIF model used in the flyalign study
(`scripts/xa_controls.py`, predictors S_forward and W_diff; the logic is copied here unchanged so that the analysis
scripts stay frozen):

  drive d = (R @ S) / n             summed signed synaptic input per neuron of each (type, side) group, from group
                                    rates R, group wiring S (synapse counts, calibrated) and neurons per group n
  rate  f(d) = slope * max(d - theta, 0)
  stimulus-only model: stimulated groups held at gain * nominal rate, every other group = f(d), iterated 3 times
  wiring model (needs source activity x):  max(x + f(d_target) - f(d_source), 0)

theta, slope and gain are fitted on simulated activity of the *source* connectome only (`Transfer.fit`), on stimuli
that do not include the query channels.  Nothing is fitted on the target.

What it is and is not (from the study; see the paper): on held-out touch and taste channels of FlyWire v783 and the
male CNS v1.0 the stimulus-only model scored 0.89 to 0.91 (correlation across cell types with the simulated target),
against 0.63 to 0.70 for assuming matched types respond alike.  It is a statement about this model, in a sparse,
shallow regime, for one pair of connectomes; it did not pass a third connectome (BANC), and it says nothing about
recorded activity.  Use it to see where two connectome models are expected to diverge, then simulate to check.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import json
import numpy as np
import pandas as pd
from .brains import Brain, shared_types, frame_order
from . import translate as tr
from .simulate import SIDE_INDEX, simulate_types


def parse_stimulus(text: str, default_rate: float = 60.0) -> dict:
    """'LB1a@80,LB1b' -> {'channels': ['LB1a', 'LB1b'], 'rates': [80.0, 60.0]}"""
    ch, rt = [], []
    for part in text.split(","):
        name, _, r = part.strip().partition("@")
        ch.append(name); rt.append(float(r) if r else default_rate)
    return dict(channels=ch, rates=rt)


@dataclass
class Transfer:
    """Threshold-linear transfer function of the reduced model: rate = slope * max(drive - theta, 0); stimulated
    groups run at gain * nominal rate."""
    theta: float
    slope: float
    gain: float
    fitted_on: str = ""
    n_stimuli: int = 0

    def save(self, path):
        json.dump(asdict(self), open(path, "w"), indent=1)

    @classmethod
    def load(cls, path) -> "Transfer":
        return cls(**json.load(open(path)))

    @classmethod
    def fit(cls, model: "PairModel", which: str, frames, stimuli, side) -> "Transfer":
        """Fit on simulated frames (m, 2T) (trial means) of one brain of the pair for the given stimuli."""
        b = model.brain(which); S, n = model.wiring(which, side); nom = model.nominal(which, stimuli, side)
        U = model.elig & (frames > 0).any(0)
        th, sl = tr.fit_transfer(tr.drive(frames, S, n)[:, U], frames[:, U])
        mk = nom > 0
        gain = float((frames[mk] * nom[mk]).sum() / max((nom[mk] ** 2).sum(), 1e-30))
        return cls(float(th), float(sl), gain, b.name, len(stimuli))


class PairModel:
    """Two connectomes prepared for comparison: cell types, eligible units, calibrated group wiring per side.

    calibrate: scale the target's synapse weights so that a typical neuron receives as much total input as its
    counterpart in the source (median over shared types; wiring only; `Brain.calibrate_to`).  In the study this rule
    was a condition of the result: without it a change of synapse detector alone looked like a different brain."""

    def __init__(self, source: Brain, target: Brain, calibrate: bool = True):
        self.source, self.target = source, target
        if calibrate:
            target.calibrate_to(source, shared_types(source, target))
        self.types = np.array(sorted((set(source.cell_type) | set(target.cell_type)) - {""}))
        T = len(self.types); elig_t = np.ones(T, bool)
        for b in (source, target):
            n_all = b.group_matrix(self.types, "all")[1].reshape(T, 2); n_ro = b.group_matrix(self.types, "readout")[1].reshape(T, 2)
            elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
        self.elig_t = elig_t; self.elig = np.concatenate([elig_t, elig_t]); self._w = {}

    def brain(self, which: str) -> Brain:
        return {"source": self.source, "target": self.target}[which]

    def wiring(self, which: str, side):
        """(S, n) of one brain in the frame of a stimulus on `side`."""
        key = (which, SIDE_INDEX[side])
        if key not in self._w:
            S, n = self.brain(which).group_wiring(self.types); o = frame_order(len(self.types), key[1])
            self._w[key] = (S[o][:, o].tocsc(), n[o])
        return self._w[key]

    def nominal(self, which: str, stimuli, side):
        """Nominal input rate per group: rate * (driven neurons / neurons of the group), on the stimulated side."""
        b = self.brain(which); _, n = self.wiring(which, side); chan = b.sensory_channels(5); si = SIDE_INDEX[side]
        lut = {t: i for i, t in enumerate(self.types)}; nom = np.zeros((len(stimuli), 2 * len(self.types)))
        for k, st in enumerate(stimuli):
            for c, r in zip(st["channels"], st["rates"]):
                nom[k, lut[c]] += r * len(chan[c][si]) / max(n[lut[c]], 1)
        return nom

    def channels(self, min_per_side: int = 5):
        """Sensory channels usable in both connectomes (>= min_per_side neurons of the type on each side in both)."""
        a, b = self.source.sensory_channels(min_per_side), self.target.sensory_channels(min_per_side)
        return sorted(set(a) & set(b))

    # ---- predictors (copied from scripts/xa_controls.py) -------------------------------------------------------
    def stimulus_only(self, which: str, stimuli, side, transfer: Transfer, extra: int = 2):
        S, n = self.wiring(which, side); nom = self.nominal(which, stimuli, side)
        fixed = nom > 0; R = transfer.gain * nom
        for _ in range(extra + 1):
            R = np.where(fixed, transfer.gain * nom, transfer.slope * np.maximum(tr.drive(R, S, n) - transfer.theta, 0))
        return R

    def wiring_model(self, source_frames, side, transfer: Transfer, extra: int = 2):
        """W_diff: the source's simulated activity corrected by the change in predicted drive (units = eligible)."""
        Ss, ns = self.wiring("source", side); St, nt = self.wiring("target", side)
        U = self.elig
        out = np.zeros_like(source_frames)
        out[:, U] = tr.wiring_predict(source_frames, U, Ss, ns, St, nt, transfer.theta, transfer.slope, extra, "diff")
        return out


def fit_transfer_by_simulation(model: PairModel, side="left", exclude=(), n_channels: int = 12, rates=(40.0, 80.0),
                               seed: int = 0, **sim_kw) -> Transfer:
    """Simulate the source on single-channel stimuli (channels not in `exclude`) and fit the transfer function."""
    ch = [c for c in model.channels() if c not in set(exclude)]
    if not ch:
        raise ValueError("no channel left to fit the transfer function on")
    ch = list(np.random.default_rng(seed).permutation(ch)[:n_channels])
    stimuli = [dict(channels=[c], rates=[r]) for c in ch for r in rates]
    F, ign = simulate_types(model.source, stimuli, model.types, side, **sim_kw)
    keep = ~ign
    return Transfer.fit(model, "source", F.mean(1)[keep], [s for s, k in zip(stimuli, keep) if k], side)


def predict(model: PairModel, stimulus: dict, side="left", transfer: Transfer | None = None, source_frame=None,
            evaluate: bool = False, **sim_kw) -> tuple[pd.DataFrame, dict]:
    """Predicted response of both connectomes to `stimulus` and where they differ.

    Returns (table, summary).  table: one row per eligible (cell type, side) unit with predicted rates in the source
    and target, their difference, and, if `source_frame` (the source's simulated per-group rates for this stimulus) is
    given or `evaluate` is set, the wiring model's prediction.  evaluate=True also simulates both connectomes with
    the LIF model and scores the predictions against the target's simulated response (slow on whole brains)."""
    if transfer is None:
        transfer = fit_transfer_by_simulation(model, side, exclude=stimulus["channels"], **sim_kw)
    T = len(model.types); U = model.elig
    ps = model.stimulus_only("source", [stimulus], side, transfer)[0]
    pt = model.stimulus_only("target", [stimulus], side, transfer)[0]
    stim_side = "left" if SIDE_INDEX[side] == 0 else "right"; other = "right" if stim_side == "left" else "left"
    tab = pd.DataFrame(dict(cell_type=np.r_[model.types, model.types], side=[stim_side] * T + [other] * T,
                            relative_side=["stimulated"] * T + ["other"] * T, source_predicted_hz=ps, target_predicted_hz=pt))
    tab["predicted_change_hz"] = tab.target_predicted_hz - tab.source_predicted_hz
    summary = dict(stimulus=stimulus, side=stim_side, source=model.source.name, target=model.target.name,
                   target_w_scale=model.target.w_scale, transfer=asdict(transfer), n_units=int(U.sum()))
    sim_t = None
    if evaluate:
        Fs, _ = simulate_types(model.source, [stimulus], model.types, side, trials=1, **sim_kw)
        Ft, _ = simulate_types(model.target, [stimulus], model.types, side, trials=1, **sim_kw)
        source_frame, sim_t = Fs[0, 0], Ft[0, 0]
        tab["source_simulated_hz"] = source_frame; tab["target_simulated_hz"] = sim_t
    if source_frame is not None:
        tab["wiring_model_hz"] = model.wiring_model(np.asarray(source_frame, float)[None], side, transfer)[0]
    tab = tab[U]
    active = (tab[[c for c in tab.columns if c.endswith("_hz") and c != "predicted_change_hz"]] > 0).any(axis=1)
    tab = tab[active].copy()
    r = lambda x, y: float(tr.corr_rows(np.asarray(x, float)[None], np.asarray(y, float)[None])[0])
    summary.update(n_units_active=int(len(tab)),
                   predicted_similarity=r(tab.source_predicted_hz, tab.target_predicted_hz) if len(tab) > 2 else None)
    if sim_t is not None and len(tab) > 2:
        summary["scores_vs_simulated_target"] = dict(
            assume_alike=r(tab.source_simulated_hz, tab.target_simulated_hz),
            stimulus_only=r(tab.target_predicted_hz, tab.target_simulated_hz),
            wiring_model=r(tab.wiring_model_hz, tab.target_simulated_hz))
    tab = tab.reindex(tab.predicted_change_hz.abs().sort_values(ascending=False).index).reset_index(drop=True)
    return tab, summary
