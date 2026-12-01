"""Model constants. All values are SI (volt, second) so that floating-point arithmetic lines up
with Brian2, which also computes in SI base units."""
from __future__ import annotations
from dataclasses import dataclass, asdict
import math


@dataclass(frozen=True)
class LIFParams:
    # Defaults are `default_params` of philshiu/Drosophila_brain_model/model.py (commit 91bdd1e).
    dt: float = 1e-4          # s    Brian2 default clock step used by the reference
    v_0: float = -52e-3       # V    resting potential
    v_rst: float = -52e-3     # V    reset potential
    v_th: float = -45e-3      # V    spike threshold
    t_mbr: float = 20e-3      # s    membrane time constant
    tau: float = 5e-3         # s    synaptic time constant
    t_rfc: float = 2.2e-3     # s    refractory period
    t_dly: float = 1.8e-3     # s    synaptic delay
    w_syn: float = 0.275e-3   # V    weight per synapse
    f_poi: float = 250.0      #      input events add w_syn * f_poi to v

    @property
    def rfc_steps(self) -> int:
        return int(round(self.t_rfc / self.dt))

    @property
    def delay_steps(self) -> int:
        return int(round(self.t_dly / self.dt))

    @property
    def w_in(self) -> float:
        return self.w_syn * self.f_poi

    def propagators(self):
        """Exact one-step propagators of
            dv/dt = (v_0 - v + g) / t_mbr ,  dg/dt = -g / tau
        written in the same algebraic form Brian2's 'linear' integrator emits:
            g' = g*kg ;  v' = g*c + v*kv + v_0 - v_0*kv
        """
        dt, tm, tau = self.dt, self.t_mbr, self.tau
        kg = math.exp(-dt / tau)
        kv = math.exp(-dt / tm)
        c = tau * (-math.exp(dt / tm) + math.exp(dt / tau)) * math.exp(-dt / tm) * math.exp(-dt / tau) / (tm - tau)
        return kg, kv, c

    def to_dict(self):
        return asdict(self)
