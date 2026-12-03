"""EXPLORATORY (no plan, no prediction; written after the olfactory pilot of docs/analysis_plan_modalities.md had been read):
what had fired in each pilot instance by the time the ignition guard stopped it, or by the end of the run.
--dirs: folders holding pilot_<brain>_<side>.json/.npz (default $FLYALIGN_XA_RES); writes pilot_look.json into each.
Counts are summed over the trials of a channel; an instance stopped by the guard keeps the spikes up to the 10 ms window
in which it was stopped.  No comparison between the two connectomes is computed here."""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
import xa_common as X

_ap = argparse.ArgumentParser(); _ap.add_argument('--dirs', nargs='*', default=[str(X.RES)]); _a = _ap.parse_args()
B = X.load('both'); ANN = {}
for b in X.BRAINS:
    br = B[b]; cls = np.asarray(br.info['cell_class'] if b == 'flywire' else br.info['superclass']).astype(str); ct = np.asarray(br.cell_type).astype(str)
    ANN[b] = (br.sensory_channels(5),) + tuple(np.unique(cls, return_inverse=True)) + tuple(np.unique(ct, return_inverse=True))
top = lambda u, v, n: [[str(u[j]), int(v[j])] for j in np.argsort(-v)[:n] if v[j] > 0]
med = lambda xs: None if not xs else float(np.median(xs))
for RES in map(Path, _a.dirs):
    out = {}; print('==', RES.as_posix())
    for b in X.BRAINS:
        chan, cu, ci, tu, ti = ANN[b]
        for si, s in enumerate(X.SIDES):
            if not (RES / f'pilot_{b}_{s}.json').exists(): continue
            meta = json.load(open(RES / f'pilot_{b}_{s}.json')); M = sp.load_npz(RES / f'pilot_{b}_{s}.npz').tocsr(); tr = meta['trials']
            rows = []; pc = np.zeros(len(cu)); pt = np.zeros(len(tu)); pn = np.zeros(len(cu))
            for k, it in enumerate(meta['items']):
                c = np.asarray(M[k * tr:(k + 1) * tr].sum(0)).ravel().astype(float); drv = chan[it['id']][si]; nd = c.copy(); nd[drv] = 0
                rows.append(dict(id=it['id'], n_driven=int(len(drv)), ignited_at_step=it['ignited_at_step'], driven_spikes=int(c[drv].sum()), other_spikes=int(nd.sum()),
                                 other_neurons_active=int((nd > 0).sum()), max_count_other=int(nd.max())))
                if it['ignited_at_step'] is not None:
                    pc += np.bincount(ci, weights=nd, minlength=len(cu)); pt += np.bincount(ti, weights=nd, minlength=len(tu)); pn += np.bincount(ci, weights=(nd > 0).astype(float), minlength=len(cu))
            ig = [r for r in rows if r['ignited_at_step'] is not None]; ok = [r for r in rows if r['ignited_at_step'] is None]
            o = out[f'{b}_{s}'] = dict(seconds=meta['seconds'], trials=tr, guard=meta['guard'], pilot_rate=meta.get('pilot_rate') or 100.0, n_tripped=len(ig), n_not_tripped=len(ok),
                                       n_not_tripped_with_50_other_neurons=sum(r['other_neurons_active'] >= 50 for r in ok),
                                       tripped=dict(median_step=med([r['ignited_at_step'] for r in ig]), median_other_spikes=med([r['other_spikes'] for r in ig]),
                                                    median_other_neurons_active=med([r['other_neurons_active'] for r in ig]), median_max_count_other=med([r['max_count_other'] for r in ig]),
                                                    spikes_by_class=top(cu, pc, 12), active_neurons_by_class_summed_over_channels=top(cu, pn, 12), spikes_by_cell_type=top(tu, pt, 15)),
                                       not_tripped=dict(median_other_spikes=med([r['other_spikes'] for r in ok]), median_other_neurons_active=med([r['other_neurons_active'] for r in ok]),
                                                        max_other_neurons_active=max([r['other_neurons_active'] for r in ok], default=None)), items=rows)
            print(b, s, {k: v for k, v in o.items() if k in ('pilot_rate', 'guard', 'n_tripped', 'n_not_tripped', 'n_not_tripped_with_50_other_neurons')})
            print('  tripped:', {k: v for k, v in o['tripped'].items() if k.startswith('median')}, '| not tripped:', o['not_tripped'])
    json.dump(out, open(RES / 'pilot_look.json', 'w'), indent=1)
