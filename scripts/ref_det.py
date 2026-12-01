"""Deterministic Brian2 reference: unmodified model.create_model(), but the Poisson drive is
replaced by a pre-drawn spike raster (SpikeGeneratorGroup -> 'v += w' in the synapses slot),
so that a second simulator can be fed the *identical* input and compared spike-for-spike."""
import sys, time, argparse, json, numpy as np, pandas as pd
REF = '/home/claude/ref/Drosophila_brain_model'
sys.path.insert(0, REF)
import brian2
from brian2 import Hz, ms, mV, second, SpikeGeneratorGroup, Synapses, Network
import model as M
from ref_run import SUGAR, BITTER

def draw_raster(n_inputs, rate_hz, n_steps, dt, seed):
    """Bernoulli(rate*dt) raster, shape (n_steps, n_inputs), bool."""
    rng = np.random.default_rng(seed)
    return rng.random((n_steps, n_inputs)) < rate_hz * dt

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--rate', type=float, default=150)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--t', type=float, default=1000)
    ap.add_argument('--out', required=True)
    ap.add_argument('--raster', default=None, help='use this (n_steps, 21) boolean .npy raster instead of drawing one')
    a = ap.parse_args()
    comp = REF + '/2023_03_23_completeness_630_final.csv'
    con = REF + '/2023_03_23_connectivity_630_final.parquet'
    ids = pd.read_csv(comp, index_col=0).index.values
    id2i = {f: i for i, f in enumerate(ids)}
    exc = np.array([id2i[f] for f in SUGAR])
    p = dict(M.default_params)
    dt = 1e-4; n_steps = int(round(a.t * 1e-3 / dt))
    raster = np.load(a.raster) if a.raster else draw_raster(len(exc), a.rate, n_steps, dt, a.seed)
    n_steps = raster.shape[0]
    st, si = np.nonzero(raster)
    neu, syn, mon = M.create_model(comp, con, p)
    neu.rfc[exc] = 0 * ms                      # as in model.poi()
    sg = SpikeGeneratorGroup(len(exc), si, st * dt * second)
    inp = Synapses(sg, neu, 'w_in : volt', on_pre='v += w_in', name='det_input')
    inp.connect(i=np.arange(len(exc)), j=exc)
    inp.w_in = p['w_syn'] * p['f_poi']
    net = Network(neu, syn, mon, sg, inp)
    t0 = time.time(); net.run(n_steps * dt * second); wall = time.time() - t0
    print(neu.state_updater.abstract_code)
    print('wall', wall, 'spikes', mon.num_spikes)
    df = pd.DataFrame({'step': np.rint(np.asarray(mon.t / second) / dt).astype(np.int64), 'idx': np.asarray(mon.i)})
    df.to_parquet(a.out)
    np.save(a.out + '.raster.npy', raster)
    json.dump({'wall_s': wall, 'n_spikes': int(mon.num_spikes)}, open(a.out + '.json', 'w'))
