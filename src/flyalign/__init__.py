"""flyalign: multi-instance whole-brain Drosophila LIF simulation, alignment and virtual stimulation.

The neuron/synapse model is that of Shiu et al. 2024 (Nature); see docs/phase0_report.md for the
spike-level validation of this implementation against the authors' Brian2 reference code.
"""
from .params import LIFParams
from .connectome import Connectome
from .sim import BatchedLIF, CompactLIF
from .stimulus import Stimulus, Channel, MultiStimulus
from .record import SpikeRecord

__version__ = "0.1.0"
__all__ = ["LIFParams", "Connectome", "BatchedLIF", "CompactLIF", "Stimulus", "Channel", "MultiStimulus", "SpikeRecord"]
