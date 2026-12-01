"""Synthetic individuals (docs/analysis_plan_wiring.md, part 2): single-channel stimuli on the left side
of perturbed copies of FlyWire v783.  -> results/synthetic/counts_<tag>.npz, meta_<tag>.json"""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign import Connectome, CompactLIF, LIFParams, MultiStimulus, SpikeRecord
from flyalign.annotations import Annotations
from flyalign.connectome import mirror_ratio_kernel, empirical_individual

ap = argparse.ArgumentParser()
ap.add_argument('--tags', nargs='+', default=['emp0', 'emp1', 'emp2', 'drop5'])
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--annot', default='/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv')
ap.add_argument('--out', default='results/synthetic')
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
p = LIFParams(); T = 10_000; trials = 4
con = Connectome.from_shiu_files(f'{a.data}/Completeness_783.csv', f'{a.data}/Connectivity_783.parquet')
ann = Annotations.load(a.annot, con); lib = {s['name']: s for s in ann.sensory_library(5)}
tm = json.load(open('results/twins/twin_meta.json'))
ign = {i['name'] for i in tm['instances'] if i.get('ignited_at_step')}
stims = [s['name'] for s in tm['stimuli'] if s['name'] not in ign]
e = np.load('results/twins/unique_pair_edges.npz'); kernel = mirror_ratio_kernel(e['ipsi_L'], e['ipsi_R'])
for tag in a.tags:
    if (out / f'counts_{tag}.npz').exists(): continue
    if tag.startswith('emp'):
        ind = empirical_individual(con, kernel, int(tag[3:])); W = ind.weights(p.w_syn); prov = ind.provenance
    else:
        W = con.individual(seed=0, p_drop=0.05, w_syn=p.w_syn); prov = dict(synthetic='binomial thinning p_drop=0.05', seed=0)
    rows, cols, vals, inst = [], [], [], []; t0 = time.time()
    for k, nm in enumerate(stims):
        tg = lib[nm]['left']
        chunk = [dict(targets=tg, rate_hz=100.0, key=zlib.crc32(f'{nm}|left|{t}'.encode())) for t in range(trials)]   # same rasters as twin_run
        ms = MultiStimulus(chunk, T, p.dt, seed=0); sim = CompactLIF(W, p, n_batch=trials, no_refractory_idx=ms.driven_per_instance)
        rec = SpikeRecord(trials, con.n, p.dt); win = np.zeros(trials, dtype=np.int64); ignited = None
        for n, ev in enumerate(ms):
            b_idx, n_idx = sim.step(in_events=ev)
            if len(b_idx): rec.add(n, b_idx, n_idx); win += np.bincount(b_idx, minlength=trials)
            if (n + 1) % 100 == 0:
                if (win > 2000 + 2 * len(tg)).any(): ignited = n + 1; break
                win[:] = 0
        c = sp.coo_matrix(rec.counts()); rows.append(c.row + k * trials); cols.append(c.col); vals.append(c.data)
        inst += [dict(name=nm, trial=t, ignited_at_step=ignited) for t in range(trials)]
    M = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(inst), con.n), dtype=np.int32)
    sp.save_npz(out / f'counts_{tag}.npz', M)
    json.dump(dict(tag=tag, provenance={k: v for k, v in prov.items() if not isinstance(v, (np.ndarray,))}, seconds=1.0, trials=trials,
                   wall_s=round(time.time() - t0, 1), instances=inst), open(out / f'meta_{tag}.json', 'w'), indent=1)
    print(tag, 'done', round(time.time() - t0), 's', {k: prov[k] for k in ('synapses_before', 'synapses_after', 'connections_lost') if k in prov},
          'ignited:', sorted({i['name'] for i in inst if i['ignited_at_step']}), flush=True)
