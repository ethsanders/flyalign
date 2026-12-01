"""Brian2 construction of the Shiu et al. neuron/synapse model for an arbitrary small weight matrix.
Equations, threshold, reset and refractory handling are copied from model.py of the reference."""
import numpy as np


def run_brian(W_volts, in_targets, raster, p, stim_v=None):
    import brian2 as b2
    from brian2 import ms, mV, volt, second
    b2.prefs.codegen.target = 'numpy'
    b2.start_scope()
    N = W_volts.shape[0]
    ns = dict(v_0=p.v_0 * volt, v_rst=p.v_rst * volt, v_th=p.v_th * volt, t_mbr=p.t_mbr * second, tau=p.tau * second)
    eqs = '''
    dv/dt = (v_0 - v + g) / t_mbr : volt (unless refractory)
    dg/dt = -g / tau               : volt (unless refractory)
    rfc                            : second
    '''
    neu = b2.NeuronGroup(N, eqs, method='linear', threshold='v > v_th', reset='v = v_rst; w = 0; g = 0 * mV',
                         refractory='rfc', namespace=ns)
    neu.v = p.v_0 * volt; neu.g = 0; neu.rfc = p.t_rfc * second
    neu.rfc[np.asarray(in_targets)] = 0 * ms
    coo = W_volts.tocoo()
    syn = b2.Synapses(neu, neu, 'w : volt', on_pre='g += w', delay=p.t_dly * second)
    syn.connect(i=coo.row, j=coo.col); syn.w = coo.data * volt
    st, si = np.nonzero(raster)
    sg = b2.SpikeGeneratorGroup(len(in_targets), si, st * p.dt * second)
    inp = b2.Synapses(sg, neu, on_pre=f'v += {p.w_in}*volt')
    inp.connect(i=np.arange(len(in_targets)), j=np.asarray(in_targets))
    mon = b2.SpikeMonitor(neu)
    net = b2.Network(neu, syn, sg, inp, mon)
    net.run(raster.shape[0] * p.dt * second)
    steps = np.rint(np.asarray(mon.t / second) / p.dt).astype(np.int64)
    return set(zip(steps.tolist(), np.asarray(mon.i).tolist()))
