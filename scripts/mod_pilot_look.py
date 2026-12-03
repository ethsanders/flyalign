"""EXPLORATORY (no plan, no prediction; written after the olfactory pilot of docs/analysis_plan_modalities.md had been read):
what had fired in each pilot instance by the time the ignition guard stopped it, or by the end of the run.
Reads $FLYALIGN_XA_RES/pilot_*; writes pilot_look.json there.  Counts are summed over the trials of a channel; an
instance stopped by the guard keeps the spikes up to the 10 ms window in which it was stopped."""
import collections, json
import numpy as np, scipy.sparse as sp
import xa_common as X

B = X.load('both'); out = {}
for b in X.BRAINS:
    br = B[b]; chan = br.sensory_channels(5)
    cls = np.asarray(br.info['cell_class'] if b == 'flywire' else br.info['superclass']).astype(str); ct = np.asarray(br.cell_type).astype(str)
    cu, ci = np.unique(cls, return_inverse=True); tu, ti = np.unique(ct, return_inverse=True)
    for si, s in enumerate(X.SIDES):
        meta = json.load(open(X.RES / f'pilot_{b}_{s}.json')); M = sp.load_npz(X.RES / f'pilot_{b}_{s}.npz').tocsr(); tr = meta['trials']
        rows = []; pc = np.zeros(len(cu)); pt = np.zeros(len(tu)); pn = np.zeros(len(cu))
        for k, it in enumerate(meta['items']):
            c = np.asarray(M[k * tr:(k + 1) * tr].sum(0)).ravel().astype(float); drv = chan[it['id']][si]; nd = c.copy(); nd[drv] = 0
            rows.append(dict(id=it['id'], n_driven=int(len(drv)), ignited_at_step=it['ignited_at_step'], driven_spikes=int(c[drv].sum()), other_spikes=int(nd.sum()),
                             other_neurons_active=int((nd > 0).sum()), max_count_other=int(nd.max())))
            if it['ignited_at_step'] is not None:
                pc += np.bincount(ci, weights=nd, minlength=len(cu)); pt += np.bincount(ti, weights=nd, minlength=len(tu)); pn += np.bincount(ci, weights=(nd > 0).astype(float), minlength=len(cu))
        top = lambda u, v, n: [[str(u[j]), int(v[j])] for j in np.argsort(-v)[:n] if v[j] > 0]
        ig = [r for r in rows if r['ignited_at_step'] is not None]; ok = [r for r in rows if r['ignited_at_step'] is None]
        med = lambda xs: None if not xs else float(np.median(xs))
        out[f'{b}_{s}'] = dict(seconds=meta['seconds'], trials=tr, guard=meta['guard'], n_tripped=len(ig), n_not_tripped=len(ok),
                               tripped=dict(median_step=med([r['ignited_at_step'] for r in ig]), median_other_spikes=med([r['other_spikes'] for r in ig]),
                                            median_other_neurons_active=med([r['other_neurons_active'] for r in ig]), median_max_count_other=med([r['max_count_other'] for r in ig]),
                                            spikes_by_class=top(cu, pc, 12), active_neurons_by_class_summed_over_channels=top(cu, pn, 12), spikes_by_cell_type=top(tu, pt, 15)),
                               not_tripped=[dict(id=r['id'], n_driven=r['n_driven'], driven_spikes=r['driven_spikes'], other_spikes=r['other_spikes'], other_neurons_active=r['other_neurons_active']) for r in ok], items=rows)
        o = out[f'{b}_{s}']; print(b, s, {k: v for k, v in o.items() if k in ('n_tripped', 'n_not_tripped')}); print('  tripped:', {k: v for k, v in o['tripped'].items() if k.startswith('median')})
        print('  spikes by class:', o['tripped']['spikes_by_class']); print('  neurons by class:', o['tripped']['active_neurons_by_class_summed_over_channels'])
        print('  spikes by type:', o['tripped']['spikes_by_cell_type']); print('  not tripped:', o['not_tripped'])
json.dump(out, open(X.RES / 'pilot_look.json', 'w'), indent=1)
