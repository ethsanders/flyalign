"""Run the unmodified Shiu et al. reference model (model.run_trial) with fixed seeds."""
import sys, time, argparse, json, numpy as np, pandas as pd
REF = '/home/claude/ref/Drosophila_brain_model'
sys.path.insert(0, REF)
import brian2
from brian2 import Hz, ms
import model as M

SUGAR = [720575940624963786,720575940630233916,720575940637568838,720575940638202345,720575940617000768,
 720575940630797113,720575940632889389,720575940621754367,720575940621502051,720575940640649691,
 720575940639332736,720575940616885538,720575940639198653,720575940620900446,720575940617937543,
 720575940632425919,720575940633143833,720575940612670570,720575940628853239,720575940629176663,
 720575940611875570]

BITTER = [720575940621778381,720575940602353632,720575940617094208,720575940619197093,720575940626287336,
 720575940618600651,720575940627692048,720575940630195909,720575940646212996,720575940610483162,
 720575940645743412,720575940627578156,720575940622298631,720575940621008895,720575940629146711,
 720575940610259370,720575940610481370,720575940619028208,720575940614281266,720575940613061118,
 720575940604027168]
MN9 = 720575940660219265

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--rate', type=float, default=150)
    ap.add_argument('--rate2', type=float, default=0)
    ap.add_argument('--seeds', type=int, nargs='+', default=[0])
    ap.add_argument('--t', type=float, default=1000)
    ap.add_argument('--slnc', type=int, nargs='*', default=[])
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    comp = REF + '/2023_03_23_completeness_630_final.csv'
    con = REF + '/2023_03_23_connectivity_630_final.parquet'
    ids = pd.read_csv(comp, index_col=0).index.values
    id2i = {f: i for i, f in enumerate(ids)}
    exc = [id2i[f] for f in SUGAR]
    exc2 = [id2i[f] for f in BITTER] if a.rate2 > 0 else []
    slnc = [id2i[f] for f in a.slnc]
    p = dict(M.default_params); p['r_poi'] = a.rate * Hz; p['r_poi2'] = a.rate2 * Hz; p['t_run'] = a.t * ms
    rows = []; times = []
    for s in a.seeds:
        brian2.seed(s)
        t0 = time.time()
        trn = M.run_trial(exc, exc2, slnc, comp, con, p)
        times.append(time.time() - t0)
        for i, ts in trn.items():
            rows.append(pd.DataFrame({'t': np.asarray(ts / brian2.second, float), 'idx': i, 'trial': s}))
        print('seed', s, 'wall', round(times[-1], 1), 's', 'spikes', sum(len(v) for v in trn.values()), flush=True)
        pd.concat(rows).to_parquet(a.out)          # save after every trial
    json.dump({'wall_s': times, 'brian2': brian2.__version__, 'codegen': str(brian2.prefs.codegen.target)}, open(a.out + '.json', 'w'))
