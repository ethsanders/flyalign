"""Other neuron models on the same connectome, for the model-class test (docs/analysis_plan_modelclass.md).

The Shiu et al. model (flyalign.sim, flyalign.sim_torch) is a current-based leaky integrate-and-fire network with one
parameter set for every neuron.  This module keeps the wiring, the synaptic kernel, the delay and the input and
changes the neuron:

  TorchNet(model='lif')   the same model, but threshold and membrane time constant may differ per neuron
                          (heterogeneous cell types).  With no per-neuron values it is TorchLIF, spike for spike.
  TorchNet(model='cond')  conductance-based synapses: excitation and inhibition are separate conductances with
                          reversal potentials, so their effect depends on the membrane potential and inhibition
                          cannot push a neuron below its reversal potential.
  TorchRate               a firing-rate network without spikes: rate dynamics driven through the steady-state
                          transfer function of the same LIF neuron.

None of these is a model from the literature with fitted parameters; each is the smallest change of class that
keeps every constant of the original where the original has one.  Delivery is always in integer synapse counts
multiplied once by the weight (as 'integer' delivery in sim_torch), except in the rate model.
"""
from __future__ import annotations
import math
import numpy as np
import scipy.sparse as sp
import torch
from .params import LIFParams


def lif_rate(u, p: LIFParams, t_mbr=None, v_th=None):
    """Steady-state firing rate (Hz) of the noise-free LIF neuron held at free membrane potential u (volts):
    1 / (t_rfc + t_mbr * ln((u - v_rst) / (u - v_th))) above threshold, 0 at or below.  Works on tensors."""
    t_mbr = p.t_mbr if t_mbr is None else t_mbr; v_th = p.v_th if v_th is None else v_th
    above = u > v_th
    safe = torch.where(above, u, torch.full_like(u, 0.0))                 # 0 V is above any threshold used here
    r = 1.0 / (p.t_rfc + t_mbr * torch.log((safe - p.v_rst) / (safe - v_th)))
    return torch.where(above, r, torch.zeros_like(u))


class TorchNet:
    def __init__(self, counts, w_syn: float, params: LIFParams = LIFParams(), n_batch: int = 1, no_refractory_idx=None,
                 device="cpu", model: str = "lif", v_th=None, t_mbr=None, e_exc: float = 0.0, e_inh: float = -0.080, dtype=torch.float64):
        """counts : scipy CSR (N, N) of signed integer synapse counts, rows presynaptic.
        w_syn  : volts per synapse.  In the conductance model this is the size of the conductance step expressed as
                 the potential change it would cause, at rest, in the current-based model.
        v_th, t_mbr : None (the value in params for every neuron) or arrays (N,), 'lif' and 'cond'.
        e_exc, e_inh : reversal potentials in volts, 'cond' only."""
        if model not in ("lif", "cond"):
            raise ValueError(model)
        self.p, self.dev, self.dtype, self.model = params, torch.device(device), dtype, model
        c0 = counts.tocsr(); self.B, self.N = int(n_batch), c0.shape[0]; N = self.N
        self.indptr = torch.from_numpy(c0.indptr.astype(np.int64)).to(self.dev)
        self.indices = torch.from_numpy(c0.indices.astype(np.int64)).to(self.dev)
        self.data = torch.from_numpy(np.ascontiguousarray(c0.data).astype(np.float64)).to(self.dev)      # integer-valued
        self.w = float(w_syn)
        tm = np.full(N, params.t_mbr) if t_mbr is None else np.asarray(t_mbr, np.float64)
        vth = np.full(N, params.v_th) if v_th is None else np.asarray(v_th, np.float64)
        # propagators per distinct time constant, computed with the same scalar arithmetic as LIFParams.propagators
        kv = np.empty(N); c = np.empty(N); kg = None
        for x in np.unique(tm):
            kg, kvx, cx = LIFParams(**{**params.to_dict(), "t_mbr": float(x)}).propagators(); m = tm == x; kv[m] = kvx; c[m] = cx
        t = lambda x: torch.as_tensor(x, dtype=dtype, device=self.dev)
        self.kg, self.kv, self.c, self.vth = t(kg), t(kv), t(c), t(vth)
        self.v0, self.vrst, self.w_in = t(params.v_0), t(params.v_rst), t(params.w_in)
        self.v0kv = self.v0 * self.kv
        if model == "cond":
            self.e_exc, self.e_inh = t(e_exc), t(e_inh)
            self.dt_over_tm = t(params.dt / tm)
            # a conductance that decays with tau over the step acts like its mean over the step
            self.gmean = t((1.0 - kg) * params.tau / params.dt)
            self.inv_de, self.inv_di = 1.0 / (self.e_exc - self.v0), 1.0 / (self.v0 - self.e_inh)
        rfc = np.full((self.B, N), params.rfc_steps, dtype=np.int32)
        if no_refractory_idx is not None:
            if isinstance(no_refractory_idx, (list, tuple)) and len(no_refractory_idx) and np.ndim(no_refractory_idx[0]) == 1:
                for b, idx in enumerate(no_refractory_idx):
                    rfc[b, np.asarray(idx, np.int64)] = 0
            else:
                rfc[:, np.asarray(no_refractory_idx, np.int64)] = 0
        self.rfc = torch.from_numpy(rfc).to(self.dev)
        self.reset_state()

    def reset_state(self):
        B, N, d = self.B, self.N, self.dev
        z = lambda: torch.zeros((B, N), dtype=self.dtype, device=d)
        self.v = torch.full((B, N), self.p.v_0, dtype=self.dtype, device=d)
        self.g = z()                                           # 'lif': signed synaptic variable; 'cond': excitatory conductance
        self.gi = z() if self.model == "cond" else None        # 'cond': inhibitory conductance (non-negative)
        self.last = torch.full((B, N), -(1 << 30), dtype=torch.int32, device=d)
        self.buf = torch.zeros(B * N, dtype=self.dtype, device=d)
        self.buf_i = torch.zeros(B * N, dtype=self.dtype, device=d) if self.model == "cond" else None
        self.alive = torch.ones(B, dtype=torch.bool, device=d)
        self.n = 0
        self._queue = [None] * self.p.delay_steps

    def kill(self, b_mask):
        self.alive &= ~b_mask
        self.last[b_mask] = 1 << 30

    def _add(self, buf, flat, vals, touched, nr, target):
        buf.index_add_(0, flat, vals)
        add = buf[touched] * self.w
        m = nr.view(-1)[touched] & (add != 0)
        target.view(-1)[touched[m]] += add[m]
        buf[touched] = 0

    def _deliver(self, b_idx, n_idx, nr):
        st = self.indptr[n_idx]; ln = self.indptr[n_idx + 1] - st; tot = int(ln.sum())
        if tot == 0:
            return
        pos = torch.repeat_interleave(st - (torch.cumsum(ln, 0) - ln), ln) + torch.arange(tot, device=self.dev)
        rows = torch.repeat_interleave(b_idx, ln)
        vals = self.data[pos]; flat = rows * self.N + self.indices[pos]; touched = torch.unique(flat)
        if self.model == "lif":
            self._add(self.buf, flat, vals, touched, nr, self.g)
        else:
            self._add(self.buf, flat, vals.clamp(min=0), touched, nr, self.g)
            self._add(self.buf_i, flat, (-vals).clamp(min=0), touched, nr, self.gi)

    @torch.no_grad()
    def step(self, in_events=None):
        v, g = self.v, self.g
        nr = (self.n - self.last) >= self.rfc
        if self.model == "lif":
            tmp = g * self.c
            tmp += v * self.kv
            tmp += self.v0
            tmp -= self.v0kv
        else:
            a = g * (self.gmean * self.inv_de); b = self.gi * (self.gmean * self.inv_di); tot = 1.0 + a + b
            vinf = (self.v0 + a * self.e_exc + b * self.e_inh) / tot
            tmp = vinf + (v - vinf) * torch.exp(-tot * self.dt_over_tm)
            self.gi = torch.where(nr, self.gi * self.kg, self.gi)
        v = torch.where(nr, tmp, v)
        g = torch.where(nr, g * self.kg, g)
        self.v, self.g = v, g
        spk = (v > self.vth) & nr
        idx = spk.nonzero(as_tuple=True); b_idx, n_idx = idx; has = b_idx.numel() > 0
        if has:
            self.last[idx] = self.n
            nr[idx] = False
        if self._queue:
            arriving = self._queue.pop(0); self._queue.append((b_idx, n_idx) if has else None)
        else:
            arriving = (b_idx, n_idx) if has else None
        if arriving is not None:
            self._deliver(arriving[0], arriving[1], nr)
        if in_events is not None and in_events[0].numel():
            eb, en = in_events
            m = nr[eb, en]
            self.v.index_put_((eb[m], en[m]), self.w_in.expand(int(m.sum())), accumulate=True)
        if has:
            self.v[idx] = self.vrst
            self.g[idx] = 0
            if self.gi is not None:
                self.gi[idx] = 0
        self.n += 1
        return b_idx, n_idx

    @torch.no_grad()
    def run(self, n_steps: int, events=None, guard=None, guard_window: int = 100, raster: bool = False):
        """Same contract as TorchLIF.run: dict(counts [B, N] int32, ignited_at_step [B] (-1 = never), raster if asked)."""
        counts = torch.zeros((self.B, self.N), dtype=torch.int32, device=self.dev)
        win = torch.zeros(self.B, dtype=torch.int64, device=self.dev)
        ign = torch.full((self.B,), -1, dtype=torch.int64, device=self.dev); ras = []
        if events is not None:
            ptr, eb, en = events
        for k in range(n_steps):
            ev = (eb[ptr[k]:ptr[k + 1]], en[ptr[k]:ptr[k + 1]]) if events is not None else None
            b_idx, n_idx = self.step(in_events=ev)
            if b_idx.numel():
                counts.view(-1).index_add_(0, b_idx * self.N + n_idx, torch.ones(b_idx.numel(), dtype=torch.int32, device=self.dev))
                win.index_add_(0, b_idx, torch.ones_like(b_idx))
                if raster:
                    ras.append((k, b_idx.cpu().numpy(), n_idx.cpu().numpy()))
            if guard is not None and (k + 1) % guard_window == 0:
                over = (win > guard) & self.alive
                if over.any():
                    ign[over] = k + 1; self.kill(over)
                win.zero_()
        out = dict(counts=counts, ignited_at_step=ign)
        if raster:
            out["raster"] = ras
        return out


class TorchRate:
    """Firing-rate network on the connectome, clock step = substeps * params.dt (1 ms by default).

        g_j   <- g_j * exp(-dt/tau) + w * sum_i counts[i, j] * e_i(step - delay)      synaptic variable, volts
        r_j   <- r_j * exp(-dt/t_mbr) + (1 - exp(-dt/t_mbr)) * F(v_0 + g_j)           rate, Hz
        e_j    = r_j * dt                                                             expected spikes this step

    F is the steady-state transfer function of the LIF neuron (lif_rate), so the model has no constant of its own.
    Driven (sensory) neurons relay their input events one for one and have no rate of their own, which is what they
    do in the spiking model up to rare collisions.  The delay is round(t_dly / dt) steps (2 ms for 1.8 ms)."""

    def __init__(self, counts, w_syn: float, params: LIFParams = LIFParams(), n_batch: int = 1, driven_per_instance=None,
                 device="cpu", substeps: int = 10, dtype=torch.float64):
        self.p, self.dev, self.dtype, self.sub = params, torch.device(device), dtype, int(substeps)
        self.B, self.N = int(n_batch), counts.shape[0]; self.dt = params.dt * self.sub
        Wt = (counts.T.tocsr().astype(np.float64) * float(w_syn)).tocsr()                   # rows postsynaptic
        self.Wt = torch.sparse_csr_tensor(torch.from_numpy(Wt.indptr.astype(np.int64)), torch.from_numpy(Wt.indices.astype(np.int64)),
                                          torch.from_numpy(Wt.data), size=Wt.shape, dtype=dtype, device=self.dev)
        self.kg, self.kr = math.exp(-self.dt / params.tau), math.exp(-self.dt / params.t_mbr)
        self.delay = max(1, int(round(params.t_dly / self.dt)))
        drv = np.zeros((self.B, self.N), bool)
        for b, idx in enumerate(driven_per_instance or []):
            drv[b, np.asarray(idx, np.int64)] = True
        self.driven = torch.from_numpy(drv).to(self.dev)

    @torch.no_grad()
    def run(self, n_steps: int, events=None, guard=None, guard_window: int = 100):
        """n_steps and guard_window are in units of params.dt, as for the spiking models; events from events_to_tensors.
        Returns dict(counts [B, N] float64 expected spike counts, ignited_at_step [B] in units of params.dt (-1 = never))."""
        B, N, d, sub = self.B, self.N, self.dev, self.sub
        z = lambda: torch.zeros((B, N), dtype=self.dtype, device=d)
        g, r, counts = z(), z(), z(); queue = [None] * self.delay
        win = torch.zeros(B, dtype=self.dtype, device=d); ign = torch.full((B,), -1, dtype=torch.int64, device=d)
        alive = torch.ones(B, dtype=torch.bool, device=d); gw = max(1, guard_window // sub)
        if events is not None:
            ptr, eb, en = events
        for k in range(n_steps // sub):
            r = r * self.kr + (1.0 - self.kr) * lif_rate(self.p.v_0 + g, self.p)
            r = torch.where(self.driven | ~alive[:, None], torch.zeros_like(r), r)
            e = r * self.dt
            if events is not None:
                lo, hi = int(ptr[k * sub]), int(ptr[(k + 1) * sub])
                if hi > lo:
                    m = alive[eb[lo:hi]]
                    e.view(-1).index_add_(0, (eb[lo:hi] * N + en[lo:hi])[m], torch.ones(int(m.sum()), dtype=self.dtype, device=d))
            counts += e; win += e.sum(1)
            arriving = queue.pop(0); queue.append(e)
            g = g * self.kg
            if arriving is not None:
                g = g + torch.sparse.mm(self.Wt, arriving.T.contiguous()).T
            if guard is not None and (k + 1) % gw == 0:
                over = (win > guard) & alive
                if over.any():
                    ign[over] = (k + 1) * sub; alive &= ~over
                win.zero_()
        return dict(counts=counts, ignited_at_step=ign)
