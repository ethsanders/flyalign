"""PyTorch backend of the batched LIF simulator (CPU or CUDA).  Same step semantics as flyalign.sim.BatchedLIF.

State is dense, (B, N) per variable, on one device.  Synaptic delivery gathers the outgoing synapses of the
neurons that spiked `delay` steps ago and scatters them into a buffer that is then added to g.

Two delivery modes:
  'float'   : accumulate float weights (count * w) in the order of the events.  On CPU this is the same arithmetic,
              in the same order, as the NumPy reference.  On CUDA the order of a scatter-add is not fixed, so sums
              can differ in the last bit from run to run.
  'integer' : accumulate integer synapse counts (exact in float64 below 2**53, so independent of order and device)
              and multiply by the weight per synapse once.  Bit-reproducible on any device; differs from the
              reference by at most one rounding step per delivery.  Default.
Neither mode is trusted on a new machine until scripts/gpu_validate.py passes there (spike-for-spike against the
NumPy reference, and run-to-run reproducibility).
"""
from __future__ import annotations
import numpy as np
import torch
from .params import LIFParams


def events_to_tensors(stimulus, n_steps: int, device):
    """Materialise a flyalign stimulus (iterator of per-step (b_idx, neuron_idx)) as (ptr[n_steps+1], b, n) tensors."""
    bs, ns, ptr = [], [], [0]
    for k, (b, n) in zip(range(n_steps), stimulus):
        bs.append(np.asarray(b, np.int64)); ns.append(np.asarray(n, np.int64)); ptr.append(ptr[-1] + len(b))
    cat = lambda xs: torch.from_numpy(np.concatenate(xs) if xs else np.empty(0, np.int64)).to(device)
    return torch.tensor(ptr, dtype=torch.int64), cat(bs), cat(ns)


class TorchLIF:
    def __init__(self, counts, w_syn: float, params: LIFParams = LIFParams(), n_batch: int = 1, no_refractory_idx=None,
                 device="cpu", delivery: str = "integer", dtype=torch.float64):
        """counts : scipy CSR (N, N) of signed integer synapse counts, rows presynaptic (Connectome.counts);
                    or a list of such matrices sharing one sparsity pattern, one per instance.
        w_syn  : volts per synapse (LIFParams.w_syn times any per-brain calibration)."""
        if delivery not in ("float", "integer"):
            raise ValueError(delivery)
        self.p, self.dev, self.dtype, self.delivery = params, torch.device(device), dtype, delivery
        per = isinstance(counts, (list, tuple)); c0 = (counts[0] if per else counts).tocsr()
        self.per_instance = per
        self.B, self.N = (len(counts) if per else int(n_batch)), c0.shape[0]
        self.indptr = torch.from_numpy(c0.indptr.astype(np.int64)).to(self.dev)
        self.indices = torch.from_numpy(c0.indices.astype(np.int64)).to(self.dev)
        data = np.stack([c.tocsr().data for c in counts]) if per else c0.data
        self.w = float(w_syn)
        cd = torch.from_numpy(np.ascontiguousarray(data).astype(np.float64)).to(self.dev)          # integer-valued
        self.data = cd if delivery == "integer" else (cd * self.w)
        kg, kv, c = params.propagators()
        t = lambda x: torch.tensor(x, dtype=dtype, device=self.dev)
        self.kg, self.kv, self.c = t(kg), t(kv), t(c)
        self.v0, self.vth, self.vrst, self.w_in = t(params.v_0), t(params.v_th), t(params.v_rst), t(params.w_in)
        self.v0kv = self.v0 * self.kv
        rfc = np.full((self.B, self.N), params.rfc_steps, dtype=np.int32)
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
        self.v = torch.full((B, N), self.p.v_0, dtype=self.dtype, device=d)
        self.g = torch.zeros((B, N), dtype=self.dtype, device=d)
        self.last = torch.full((B, N), -(1 << 30), dtype=torch.int32, device=d)
        self.buf = torch.zeros(B * N, dtype=self.dtype, device=d)
        self.alive = torch.ones(B, dtype=torch.bool, device=d)
        self.n = 0
        self._queue = [None] * self.p.delay_steps

    def kill(self, b_mask):
        """Freeze instances (used by the ignition guard): they stop updating and stop spiking."""
        self.alive &= ~b_mask
        self.last[b_mask] = 1 << 30                       # n - last is negative for ever: never 'not refractory'

    def _deliver(self, b_idx, n_idx, nr):
        st = self.indptr[n_idx]; ln = self.indptr[n_idx + 1] - st; tot = int(ln.sum())
        if tot == 0:
            return
        pos = torch.repeat_interleave(st - (torch.cumsum(ln, 0) - ln), ln) + torch.arange(tot, device=self.dev)
        rows = torch.repeat_interleave(b_idx, ln)
        vals = self.data[rows, pos] if self.per_instance else self.data[pos]
        flat = rows * self.N + self.indices[pos]
        buf = self.buf
        buf.index_add_(0, flat, vals)                      # accumulate from zero, then add once (as the reference does)
        touched = torch.unique(flat)
        add = buf[touched]
        if self.delivery == "integer":
            add = add * self.w
        m = nr.view(-1)[touched] & (add != 0)
        self.g.view(-1)[touched[m]] += add[m]
        buf[touched] = 0

    @torch.no_grad()
    def step(self, in_events=None, stim_v=None, stim_g=None):
        """One time step.  in_events: (b_idx, neuron_idx) tensors; stim_v / stim_g: (neuron_idx, values[B, k]) tensors.
        Returns (b_idx, neuron_idx) tensors of this step's spikes, ordered by instance then neuron."""
        v, g = self.v, self.g
        nr = (self.n - self.last) >= self.rfc
        tmp = g * self.c
        tmp += v * self.kv
        tmp += self.v0
        tmp -= self.v0kv
        v = torch.where(nr, tmp, v)
        g = torch.where(nr, g * self.kg, g)
        self.v, self.g = v, g
        spk = (v > self.vth) & nr
        idx = spk.nonzero(as_tuple=True)
        b_idx, n_idx = idx
        has = b_idx.numel() > 0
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
        if stim_v is not None:
            i, val = stim_v
            self.v[:, i] += torch.where(nr[:, i], val, torch.zeros_like(val))
        if stim_g is not None:
            i, val = stim_g
            self.g[:, i] += torch.where(nr[:, i], val, torch.zeros_like(val))
        if has:
            self.v[idx] = self.vrst
            self.g[idx] = 0
        self.n += 1
        return b_idx, n_idx

    @torch.no_grad()
    def run(self, n_steps: int, events=None, guard=None, guard_window: int = 100, raster: bool = False, controller=None):
        """Run n_steps.  events: output of events_to_tensors.  guard: per-instance spike limit per window (tensor [B]);
        an instance exceeding it is frozen and its ignition step recorded.
        Returns dict(counts [B, N] int32 on device, ignited_at_step [B] (-1 = never), raster (list of (step, b, n)) if asked)."""
        counts = torch.zeros((self.B, self.N), dtype=torch.int32, device=self.dev)
        win = torch.zeros(self.B, dtype=torch.int64, device=self.dev)
        ign = torch.full((self.B,), -1, dtype=torch.int64, device=self.dev)
        ras = []
        if events is not None:
            ptr, eb, en = events
        for k in range(n_steps):
            ev = (eb[ptr[k]:ptr[k + 1]], en[ptr[k]:ptr[k + 1]]) if events is not None else None
            kw = controller(self, self.n) if controller is not None else {}
            b_idx, n_idx = self.step(in_events=ev, **(kw or {}))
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
