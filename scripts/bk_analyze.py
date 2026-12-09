"""Analysis for docs/analysis_plan_baker.md, exactly as frozen there.
  python scripts/bk_analyze.py --mat PSN.mat --map results/baker/mapping.json [--dryrun 1000] [--out results/baker]
Without --dryrun: -> <out>/results.json.  With --dryrun K: the recorded flies' line labels are shuffled K times
(seed 1) and only the P1 test is run on each shuffle -> <out>/dryrun.json; no real statistic is computed.
The recorded file is untrusted data: it is read in place with scipy.io, nothing in it is executed."""
import argparse, json
from pathlib import Path
import numpy as np, scipy.io as sio, scipy.sparse as sp
from scipy import stats
import x3_common as C3

ap = argparse.ArgumentParser(); ap.add_argument('--mat', required=True); ap.add_argument('--map', required=True); ap.add_argument('--sim', default='results/pacheco/sim')
ap.add_argument('--zones', default='results/baker/sim'); ap.add_argument('--out', default='results/baker'); ap.add_argument('--dryrun', type=int, default=0); a = ap.parse_args(); out = Path(a.out)
NPERM, NBOOT, MIN_FLIES = 100_000, 10_000, 2


def rk(x): return stats.rankdata(np.asarray(x, float))


def spear(x, y): return float(stats.pearsonr(rk(x), rk(y))[0])


def perm_p(x, y, n=NPERM, seed=0):
    """One-sided permutation p for a positive Spearman correlation: (1 + #{perm >= observed}) / (1 + n)."""
    rx, ry = rk(x), rk(y); rx = (rx - rx.mean()) / np.linalg.norm(rx - rx.mean()); ry = (ry - ry.mean()) / np.linalg.norm(ry - ry.mean()); r = float(rx @ ry)
    g = np.random.default_rng(seed); hits = 0; done = 0
    while done < n:
        m = min(10_000, n - done); P = np.argsort(g.random((m, len(ry))), 1); hits += int(((ry[P] @ rx) >= r - 1e-12).sum()); done += m
    return r, (1 + hits) / (1 + n)


def pspear(x, y, covs=()):
    """Spearman partial correlation (ranks, covariates regressed out), one-sided t-distribution p, as scripts/pa_analyze.py."""
    n = len(x); df = n - 2 - len(covs); R = [rk(v) for v in (x, y) + tuple(covs)]; C = np.column_stack([np.ones(n)] + R[2:])
    rx = R[0] - C @ np.linalg.lstsq(C, R[0], rcond=None)[0]; ry = R[1] - C @ np.linalg.lstsq(C, R[1], rcond=None)[0]
    r = float((rx @ ry) / np.sqrt((rx @ rx) * (ry @ ry))); tt = r * np.sqrt(df / max(1 - r * r, 1e-12))
    return dict(n=n, r=round(r, 4), p_one_sided=float(stats.t.sf(tt, df)), df=df)


# ---- recorded: per fly, stimulus-window mean minus pre-stimulus mean, for pulse, sine and noise --------------------
d = sio.loadmat(a.mat, squeeze_me=True); key = [str(x) for x in np.atleast_1d(d['splitGAL4_lineKey'])]
lid = np.asarray(d['meanResponses_celltypeID']).ravel().astype(int); on = np.asarray(d['stimON']).ravel() > 0; first = int(np.argmax(on)); base = np.arange(len(on)) < first
Rfs = {s: np.nanmean(np.asarray(d[f'meanResponses_{s}'], float)[:, on], 1) - np.nanmean(np.asarray(d[f'meanResponses_{s}'], float)[:, base], 1) for s in ('pulse', 'sine', 'noise')}
Rfly = np.mean([Rfs[s] for s in ('pulse', 'sine', 'noise')], 0); okfly = np.isfinite(Rfly)
mp = json.load(open(a.map)); cls = [c for c in mp['classes'] if c['mapped'] > 0 and c['flies'] >= MIN_FLIES]; lines = [c['line'] for c in cls]


def recorded(lab):
    """Class responses given a fly -> line-index labelling (1-based, as in the file)."""
    o = dict(R=[], Rp=[], Rs=[], flies=[])
    for c in cls:
        m = (lab == key.index(c['line']) + 1) & okfly
        o['R'].append(float(np.median(Rfly[m])) if m.any() else np.nan); o['Rp'].append(float(np.median(Rfs['pulse'][m])) if m.any() else np.nan)
        o['Rs'].append(float(np.median(Rfs['sine'][m])) if m.any() else np.nan); o['flies'].append(int(m.sum()))
    return {k: np.array(v) for k, v in o.items()}


# ---- model ---------------------------------------------------------------------------------------------------------
meta = {b: json.load(open(f'{a.sim}/meta_{b}.json')) for b in ('flywire', 'male')}; RATE = 80.0
trip80 = {b: int(sum(r['ignited_at_step'] is not None for r in meta[b]['rows'] if r['rate'] == RATE)) for b in meta}
k0 = meta['flywire']['rates'].index(RATE) * meta['flywire']['trials']; ntr = meta['flywire']['trials']
rate = {b: np.asarray(sp.load_npz(f'{a.sim}/counts_{b}.npz')[k0:k0 + ntr].mean(0)).ravel() / meta[b]['seconds'] for b in meta}
B = C3.load3(('flywire', 'male'), rule='none'); fw, ma = B['flywire'], B['male']
Cf = fw.con.counts.tocsr(); Cm = ma.con.counts.tocsr(); If = np.asarray(Cf.T @ rate['flywire']).ravel(); Im = np.asarray(Cm.T @ rate['male']).ravel()
pos = {int(r): i for i, r in enumerate(np.asarray(fw.con.ids))}; ctf = np.asarray(fw.cell_type, dtype=str); ctm = np.asarray(ma.cell_type, dtype=str)
driven = np.load(f'{a.sim}/driven_flywire.npy'); N = fw.n
AT = (abs(Cf) >= 5).astype(np.int32).T.tocsr(); dist = np.full(N, 6); cur = np.zeros(N, bool); cur[driven] = True; dist[cur] = 0; seen = cur.copy()
for h in range(1, 6):
    nxt = (np.asarray(AT @ cur.astype(np.int32)).ravel() > 0) & ~seen
    if not nxt.any(): break
    dist[nxt] = h; seen |= nxt; cur = nxt
Ca = abs(Cf).astype(float); tot_in = np.asarray(Ca.sum(0)).ravel(); near_in = np.asarray(Ca.T @ (dist <= 1).astype(float)).ravel(); share = near_in / np.maximum(tot_in, 1)
zon = Path(a.zones) / 'meta_flywire_zones.json'; IA = IB = None; zmeta = None
if zon.exists():
    zmeta = json.load(open(zon)); Z = sp.load_npz(Path(a.zones) / 'counts_flywire_zones.npz'); nt = zmeta['trials']
    rA = np.asarray(Z[:nt].mean(0)).ravel() / zmeta['seconds']; rB = np.asarray(Z[nt:2 * nt].mean(0)).ravel() / zmeta['seconds']
    IA = np.asarray(Cf.T @ rA).ravel(); IB = np.asarray(Cf.T @ rB).ravel()
rows = []
for c in cls:
    ix = np.array([pos[int(r)] for r in c['roots']]); ty = [t for t in c['flywire_cell_types'] if t]; mf = np.isin(ctf, ty); mm = np.isin(ctm, ty)
    e = dict(line=c['line'], cls=c['cls'], neurons=int(len(ix)), I_root=float(If[ix].mean()), rate_root=float(rate['flywire'][ix].mean()), anatomy=float(share[ix].mean()),
             mean_hop=float(dist[ix].mean()), I_fw_type=float(If[mf].mean()) if mf.any() else None, fw_type_neurons=int(mf.sum()),
             I_male_type=float(Im[mm].mean()) if mm.any() else None, male_type_neurons=int(mm.sum()))
    if IA is not None:
        a_, b_ = float(IA[ix].mean()), float(IB[ix].mean()); e.update(I_A=a_, I_B=b_, M=None if abs(a_) + abs(b_) == 0 else (a_ - b_) / (abs(a_) + abs(b_)))
    rows.append(e)
I_root = np.array([r['I_root'] for r in rows]); n = len(rows); n_zero = int((I_root == 0).sum()); decidable = n_zero <= n / 3 and not any(trip80.values())

if a.dryrun:
    g = np.random.default_rng(1); ps = []
    for k in range(a.dryrun):
        lab = lid.copy(); lab = lab[g.permutation(len(lab))]; rec = recorded(lab); ok = np.isfinite(rec['R'])
        ps.append(perm_p(I_root[ok], rec['R'][ok], n=2000, seed=k)[1])
    ps = np.array(ps); res = dict(plan='docs/analysis_plan_baker.md', dryrun=True, shuffles=a.dryrun, perms_each=2000, n_classes=n, zero_input_classes=n_zero,
                                  share_p_below_0_01=float((ps < 0.01).mean()), share_p_below_0_05=float((ps < 0.05).mean()), p_quantiles=np.quantile(ps, [.05, .25, .5, .75, .95]).round(4).tolist())
    json.dump(res, open(out / 'dryrun.json', 'w'), indent=1); print('written', out / 'dryrun.json'); raise SystemExit(0)

rec = recorded(lid); R = rec['R']; T = {}
r1, p1 = perm_p(I_root, R); T['P1'] = dict(n=n, r=round(r1, 4), p_one_sided=p1)
T['P2'] = pspear(I_root, R, (np.array([r['anatomy'] for r in rows]),))
ra, pa = perm_p(np.array([r['anatomy'] for r in rows]), R); T['anatomy_alone'] = dict(n=n, r=round(ra, 4), p_one_sided=pa)
rr, pr = perm_p(np.array([r['rate_root'] for r in rows]), R); T['rate_descriptive'] = dict(n=n, r=round(rr, 4), p_one_sided=pr, silent_below_1Hz=int(sum(r['rate_root'] < 1 for r in rows)))
k = np.array([r['I_fw_type'] is not None for r in rows]); rt, pt = perm_p(np.array([r['I_fw_type'] for r in rows])[k].astype(float), R[k]); T['P1_flywire_type_based'] = dict(n=int(k.sum()), r=round(rt, 4), p_one_sided=pt)
# S2: female (FlyWire) against male model, type-based, over classes with male neurons; paired bootstrap over classes
km = np.array([r['I_male_type'] is not None for r in rows]); xf = np.array([r['I_fw_type'] for r in rows], dtype=object)[km].astype(float); xm = np.array([r['I_male_type'] for r in rows], dtype=object)[km].astype(float); yy = R[km]
rF, rM = spear(xf, yy), spear(xm, yy); g = np.random.default_rng(0); diffs = []
for _ in range(NBOOT):
    j = g.integers(0, len(yy), len(yy))
    if np.ptp(yy[j]) == 0 or np.ptp(xf[j]) == 0 or np.ptp(xm[j]) == 0: continue
    diffs.append(spear(xf[j], yy[j]) - spear(xm[j], yy[j]))
diffs = np.array(diffs); T['S2'] = dict(n=int(km.sum()), rho_female_model=round(rF, 4), rho_male_model=round(rM, 4), difference=round(rF - rM, 4), p_one_sided=float((diffs <= 0).mean()),
                                        ci95=np.quantile(diffs, [.025, .975]).round(4).tolist(), boot=int(len(diffs)))
# S1: pulse-versus-sine preference against the JO-A-only minus JO-B-only index
PI = (rec['Rp'] - rec['Rs']) / (np.abs(rec['Rp']) + np.abs(rec['Rs']))
s1_testable = zmeta is not None and not any(r_['ignited_at_step'] is not None for r_ in zmeta['rows'])
if s1_testable:
    M = np.array([np.nan if r.get('M') is None else r['M'] for r in rows]); k1 = np.isfinite(M) & np.isfinite(PI)
    rs1, ps1 = perm_p(M[k1], PI[k1]); T['S1'] = dict(n=int(k1.sum()), r=round(rs1, 4), p_one_sided=ps1)
for i, r in enumerate(rows): r.update(R=float(R[i]), R_pulse=float(rec['Rp'][i]), R_sine=float(rec['Rs'][i]), PI=float(PI[i]), flies=int(rec['flies'][i]))
hold = lambda e, al: bool(e['r'] is not None and e['r'] > 0 and e['p_one_sided'] < al)
V = dict(P1=None if not decidable else hold(T['P1'], 0.01), P1_at_0_05=None if not decidable else hold(T['P1'], 0.05), P2=None if not decidable else hold(T['P2'], 0.05),
         S1=None if not s1_testable else hold(T['S1'], 0.05), S2=bool(T['S2']['difference'] > 0 and T['S2']['p_one_sided'] < 0.05))
res = dict(plan='docs/analysis_plan_baker.md', n_classes=n, zero_input_classes=n_zero, decidable=decidable, guard_trips_80Hz=trip80, s1_testable=s1_testable,
           s1_guard_trips=None if zmeta is None else int(sum(r_['ignited_at_step'] is not None for r_ in zmeta['rows'])), s1_driven=None if zmeta is None else zmeta['n_driven'],
           flies_used=int(sum(r['flies'] for r in rows)), frames=dict(n=int(len(on)), stimulus=int(on.sum()), baseline=int(base.sum())), tests=T, verdicts=V, table=rows)
json.dump(res, open(out / 'results.json', 'w'), indent=1); print('written', out / 'results.json')
