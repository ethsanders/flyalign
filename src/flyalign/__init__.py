"""flyalign: compare whole-brain Drosophila connectome models.

flyalign.predict   cross-connectome predictor (cell-type threshold-linear reduction of the model)
flyalign.qc        side-label check, match confidence, weight calibration, synapse-detector sensitivity
flyalign.sim / sim_torch   batched NumPy and PyTorch (CPU/GPU) simulators of the Shiu et al. 2024 LIF model
flyalign.datasets  checksummed download of the public connectome files; loaders
flyalign.synthetic tiny synthetic connectomes for tests and the tutorial

The neuron/synapse model is that of Shiu et al. 2024 (Nature); see docs/phase0_report.md for the
spike-level validation of this implementation against the authors' Brian2 reference code.
"""
from .params import LIFParams
from .connectome import Connectome
from .sim import BatchedLIF, CompactLIF
from .stimulus import Stimulus, Channel, MultiStimulus
from .record import SpikeRecord

__version__ = "0.2.0"
__all__ = ["LIFParams", "Connectome", "BatchedLIF", "CompactLIF", "Stimulus", "Channel", "MultiStimulus", "SpikeRecord"]
