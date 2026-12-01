"""Batched leaky-integrate-and-fire simulator (NumPy / SciPy sparse).

Semantics replicate, step for step, what Brian2 does for the Shiu et al. model:

    per step n (t = n*dt), for every instance b and neuron i
      1. not_refractory = (n - last_spike_step) >= rfc_steps
      2. where not_refractory: exact propagation of (v, g) over dt
      3. spike = (v > v_th) and not_refractory ; last_spike_step = n ; not_refractory = False
      4. 'synapses' slot, only where not_refractory:
           g += sum of weights of presynaptic spikes emitted at step n - delay_steps
           v += external input events (Poisson drive) and any virtual stimulation
      5. reset where spike: v = v_rst, g = 0

Two consequences of (4) that are easy to miss and that we keep on purpose because the reference has
them: synaptic input arriving while a neuron is refractory is discarded, and an input event that
lands on the very step a neuron spikes is discarded as well.
"""
from __future__ import annotations
from collections import deque
import numpy as np
import scipy.sparse as sp
from .params import LIFParams


class BatchedLIF:
    def __init__(self, weights, params: LIFParams = LIFParams(), n_batch: int | None = None,
                 no_refractory_idx=None, dtype=np.float64):
        """
        weights : scipy CSR (N, N), rows = presynaptic, values in volts -- shared by all instances;
                  or a list of such matrices, one per instance ('individuals').
        no_refractory_idx : neuron indices whose refractory period is 0 (the reference does this
                  for every neuron that receives external Poisson drive).
        """
        self.p = params
        self.per_instance = isinstance(weights, (list, tuple))
        if self.per_instance:
            ws = [w.tocsr() for w in weights]
            if n_batch is not None and n_batch != len(ws):
                raise ValueError("n_batch must equal len(weights)")
            w0 = ws[0]
            for w in ws[1:]:
                if w.shape != w0.shape or w.nnz != w0.nnz or not (w.indptr is w0.indptr or np.array_equal(w.indptr, w0.indptr)) \
                        or not (w.indices is w0.indices or np.array_equal(w.indices, w0.indices)):
                    raise ValueError("per-instance weight matrices must share one sparsity pattern "
                                     "(use Connectome.individual, which stores lost synapses as zeros)")
            self.B, self.N = len(ws), w0.shape[0]
            self.indptr, self.indices = w0.indptr.astype(np.int64), w0.indices
            self.Wdata = np.stack([w.data for w in ws])          # (B, nnz); index arrays are shared
            self.W = None
        else:
            self.W = weights.tocsr()
            self.B = 1 if n_batch is None else int(n_batch)
            self.N = self.W.shape[0]
        self.dtype = np.dtype(dtype)
        self.kg, self.kv, self.c = (self.dtype.type(x) for x in params.propagators())
        # refractory period in steps, per instance and neuron.  no_refractory_idx may be one index
        # array (applies to every instance) or a list with one index array per instance.
        self.rfc_steps = np.full((self.B, self.N), params.rfc_steps, dtype=np.int16)
        if no_refractory_idx is not None:
            if isinstance(no_refractory_idx, (list, tuple)) and len(no_refractory_idx) and np.ndim(no_refractory_idx[0]) == 1:
                if len(no_refractory_idx) != self.B:
                    raise ValueError("need one no_refractory index array per instance")
                for b, idx in enumerate(no_refractory_idx):
                    self.rfc_steps[b, np.asarray(idx, dtype=np.int64)] = 0
            else:
                self.rfc_steps[:, np.asarray(no_refractory_idx, dtype=np.int64)] = 0
        self.reset_state()

    # ------------------------------------------------------------------------------------------
    def reset_state(self):
        B, N, p = self.B, self.N, self.p
        self.v = np.full((B, N), p.v_0, dtype=self.dtype)
        self.g = np.zeros((B, N), dtype=self.dtype)
        self.last = np.full((B, N), -(1 << 30), dtype=np.int32)
        self.n = 0
        self._queue = deque([None] * p.delay_steps, maxlen=p.delay_steps) if p.delay_steps > 0 else None
        self._tmp = np.empty((B, N), dtype=self.dtype)
        self._nr = np.empty((B, N), dtype=bool)

    # ------------------------------------------------------------------------------------------
    def _gather(self, b_idx, n_idx):
        """All synaptic events caused by the given spikes, for per-instance weights:
        (instance, postsynaptic neuron, weight) arrays, zero weights removed."""
        st = self.indptr[n_idx]; ln = self.indptr[n_idx + 1] - st
        tot = int(ln.sum())
        if tot == 0:
            return None
        pos = np.repeat(st - (np.cumsum(ln) - ln), ln) + np.arange(tot)
        rows = np.repeat(b_idx, ln)
        vals = self.Wdata[rows, pos]
        nz = vals != 0
        return rows[nz], self.indices[pos[nz]], vals[nz]

    def _deliver(self, spikes):
        b_idx, n_idx = spikes
        nr, g = self._nr, self.g
        if self.per_instance:
            ev = self._gather(b_idx, n_idx)
            if ev is not None:
                rows, cols, vals = ev
                m = nr[rows, cols]
                np.add.at(g, (rows[m], cols[m]), vals[m].astype(self.dtype, copy=False))
        else:
            S = sp.csr_matrix((np.ones(len(n_idx), dtype=self.W.dtype), (b_idx, n_idx)), shape=(self.B, self.N))
            D = (S @ self.W).tocsr()
            rows = np.repeat(np.arange(self.B), np.diff(D.indptr))
            m = nr[rows, D.indices]
            g[rows[m], D.indices[m]] += D.data[m].astype(self.dtype, copy=False)

    def step(self, in_events=None, stim_v=None, stim_g=None):
        """Advance one time step.

        in_events : None or (b_idx, neuron_idx) -- each event adds params.w_in to v
        stim_v / stim_g : None or (neuron_idx, values[B, len(neuron_idx)]) -- virtual stimulation,
                  added to v / g in the synapses slot (subject to the same refractory gating).
        Returns (b_idx, neuron_idx) of the spikes emitted on this step.
        """
        p, v, g, tmp, nr = self.p, self.v, self.g, self._tmp, self._nr
        np.greater_equal(self.n - self.last, self.rfc_steps, out=nr)
        # v' = g*c + v*kv + v_0 - v_0*kv   (must use the old g)
        np.multiply(g, self.c, out=tmp)
        tmp += v * self.kv
        tmp += self.dtype.type(p.v_0)
        tmp -= self.dtype.type(p.v_0) * self.kv
        np.copyto(v, tmp, where=nr)
        np.multiply(g, self.kg, out=tmp)
        np.copyto(g, tmp, where=nr)
        # threshold
        spk = (v > self.dtype.type(p.v_th)) & nr
        b_idx, n_idx = np.nonzero(spk)
        has_spk = len(b_idx) > 0
        if has_spk:
            self.last[b_idx, n_idx] = self.n
            nr[b_idx, n_idx] = False
        # synapses slot
        if self._queue is not None:
            arriving = self._queue[0]
            self._queue.append((b_idx, n_idx) if has_spk else None)
        else:
            arriving = (b_idx, n_idx) if has_spk else None
        if arriving is not None:
            self._deliver(arriving)
        if in_events is not None and len(in_events[0]):
            eb, en = in_events
            m = nr[eb, en]
            np.add.at(v, (eb[m], en[m]), self.dtype.type(p.w_in))
        if stim_v is not None:
            idx, val = stim_v
            v[:, idx] += np.where(nr[:, idx], val, 0).astype(self.dtype, copy=False)
        if stim_g is not None:
            idx, val = stim_g
            g[:, idx] += np.where(nr[:, idx], val, 0).astype(self.dtype, copy=False)
        # reset
        if has_spk:
            v[b_idx, n_idx] = p.v_rst
            g[b_idx, n_idx] = 0
        self.n += 1
        return b_idx, n_idx

    def state(self, neuron_idx):
        """(v, g) of the requested neurons, each of shape (B, len(neuron_idx))."""
        idx = np.asarray(neuron_idx)
        return self.v[:, idx].copy(), self.g[:, idx].copy()

    @property
    def n_tracked(self) -> int:
        return self.N

    def run(self, n_steps: int, stimulus=None, recorder=None, controller=None):
        """Run n_steps.  `stimulus` yields per-step input events (see flyalign.stimulus.Stimulus.events);
        `controller(sim, step, spikes_prev)` may return a dict with 'stim_v' / 'stim_g' (Phase 3 hook)."""
        ev_iter = iter(stimulus) if stimulus is not None else None
        prev = None
        for _ in range(n_steps):
            ev = next(ev_iter) if ev_iter is not None else None
            kw = controller(self, self.n, prev) if controller is not None else {}
            prev = self.step(in_events=ev, **(kw or {}))
            if recorder is not None and len(prev[0]):
                recorder.add(self.n - 1, *prev)
        return recorder


class CompactLIF(BatchedLIF):
    """Same dynamics as BatchedLIF, but state is stored only for neurons that have been *touched*
    (received a synaptic event, an input event or stimulation) in at least one instance.

    A neuron that was never touched sits at the fixed point v = v_0, g = 0 and cannot spike, so
    skipping it changes nothing observable; with sparse sensory drive only a fraction of the brain
    is ever touched and each step works on a (n_touched, B) block instead of (B, N).
    The only numerical difference to the dense class: there, an untouched neuron is still passed
    through the propagator each step, which in floating point parks it within one ulp of v_0 rather
    than exactly on it.  Spike output is checked to be identical in the test-suite and on the whole
    brain (scripts/validate_vs_brian.py --compact).
    """

    def reset_state(self):
        p = self.p
        self.n = 0
        self._queue = deque([None] * p.delay_steps, maxlen=p.delay_steps) if p.delay_steps > 0 else None
        self._lut = np.full(self.N, -1, dtype=np.int64)       # global index -> compact row
        self._cols = np.empty(0, dtype=np.int64)              # compact row -> global index
        self.nA = 0
        self._cap = 0
        self._alloc(4096)

    def _alloc(self, cap):
        B, nA = self.B, self.nA
        new = dict(v=np.empty((cap, B), self.dtype), g=np.empty((cap, B), self.dtype),
                   last=np.empty((cap, B), np.int32), _tmp=np.empty((cap, B), self.dtype),
                   _nr=np.empty((cap, B), bool), _rfc=np.empty((cap, B), np.int32))
        if self._cap:
            for k, a in new.items():
                a[:nA] = getattr(self, k)[:nA]
        for k, a in new.items():
            setattr(self, k, a)
        self._cap = cap

    def _activate(self, glob):
        """Make sure the given global neuron indices are tracked; return their compact rows."""
        glob = np.asarray(glob, dtype=np.int64)
        pos = self._lut[glob]
        miss = pos < 0
        if miss.any():
            new = np.unique(glob[miss]); k = len(new); nA = self.nA
            if nA + k > self._cap:
                self._alloc(max(2 * self._cap, nA + k))
            sl = slice(nA, nA + k)
            self.v[sl] = self.p.v_0; self.g[sl] = 0; self.last[sl] = -(1 << 30); self._nr[sl] = True
            self._rfc[sl] = self.rfc_steps[:, new].T
            self._lut[new] = np.arange(nA, nA + k)
            self._cols = np.concatenate([self._cols, new])
            self.nA = nA + k
            pos = self._lut[glob]
        return pos

    @property
    def n_tracked(self) -> int:
        return self.nA

    def state(self, neuron_idx):
        idx = np.asarray(neuron_idx); pos = self._lut[idx]
        v = np.full((self.B, len(idx)), self.p.v_0, self.dtype); g = np.zeros((self.B, len(idx)), self.dtype)
        m = pos >= 0
        v[:, m] = self.v[pos[m]].T; g[:, m] = self.g[pos[m]].T
        return v, g

    def _deliver(self, spikes):
        b_idx, n_idx = spikes
        if self.per_instance:
            ev = self._gather(b_idx, n_idx)
            if ev is not None:
                rows, cols, vals = ev
                pos = self._activate(cols)
                m = self._nr[pos, rows]
                np.add.at(self.g, (pos[m], rows[m]), vals[m].astype(self.dtype, copy=False))
        else:
            S = sp.csr_matrix((np.ones(len(n_idx), dtype=self.W.dtype), (b_idx, n_idx)), shape=(self.B, self.N))
            D = (S @ self.W).tocsr()
            rows = np.repeat(np.arange(self.B), np.diff(D.indptr))
            pos = self._activate(D.indices)
            m = self._nr[pos, rows]
            self.g[pos[m], rows[m]] += D.data[m].astype(self.dtype, copy=False)

    def step(self, in_events=None, stim_v=None, stim_g=None):
        p, nA, T = self.p, self.nA, self.dtype.type
        v, g, tmp, nr = self.v[:nA], self.g[:nA], self._tmp[:nA], self._nr[:nA]
        np.greater_equal(self.n - self.last[:nA], self._rfc[:nA], out=nr)
        np.multiply(g, self.c, out=tmp)
        tmp += v * self.kv
        tmp += T(p.v_0)
        tmp -= T(p.v_0) * self.kv
        np.copyto(v, tmp, where=nr)
        np.multiply(g, self.kg, out=tmp)
        np.copyto(g, tmp, where=nr)
        spk = (v > T(p.v_th)) & nr
        j_idx, b_idx = np.nonzero(spk)
        has_spk = len(b_idx) > 0
        if has_spk:
            self.last[j_idx, b_idx] = self.n
            nr[j_idx, b_idx] = False
            n_idx = self._cols[j_idx]
            o = np.lexsort((n_idx, b_idx))                      # same ordering as the dense class
            j_idx, b_idx, n_idx = j_idx[o], b_idx[o], n_idx[o]
        else:
            n_idx = j_idx
        if self._queue is not None:
            arriving = self._queue[0]
            self._queue.append((b_idx, n_idx) if has_spk else None)
        else:
            arriving = (b_idx, n_idx) if has_spk else None
        if arriving is not None:
            self._deliver(arriving)
        if in_events is not None and len(in_events[0]):
            eb, en = in_events
            pos = self._activate(en)
            m = self._nr[pos, eb]
            np.add.at(self.v, (pos[m], eb[m]), T(p.w_in))
        if stim_v is not None:
            idx, val = stim_v
            pos = self._activate(idx)
            self.v[pos] += np.where(self._nr[pos], np.asarray(val).T, 0).astype(self.dtype, copy=False)
        if stim_g is not None:
            idx, val = stim_g
            pos = self._activate(idx)
            self.g[pos] += np.where(self._nr[pos], np.asarray(val).T, 0).astype(self.dtype, copy=False)
        if has_spk:
            self.v[j_idx, b_idx] = p.v_rst
            self.g[j_idx, b_idx] = 0
        self.n += 1
        return b_idx, n_idx
