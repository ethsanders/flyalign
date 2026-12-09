"""docs/analysis_plan_revision3.md, engine G and part B.

  python scripts/r3_null.py [--cap results/revision3/capture] [--nperm 1000]  ->  results/revision3/null_generic.json

Reads the captures of scripts/r3_capture.sh: per analysis process, the per-stimulus vector D behind every Wilcoxon test
(<script>__<pid>.npz, revision-2 hook) and the within-fold score matrices of every call of translate.primary
(<script>__<pid>__calls.npz, revision-3 hook).  A vector D is recovered when, in every fold, it equals the difference
of the real scores (the diagonals) of two recorded calls on the same stimuli, or one call's scores, to 1e-9.  Its
within-fold permutation null (rule, seed and draw of scripts/r2n_null.py) is read off the score matrices; the
channel-disjoint null (seed 20261210) is computed descriptively where every stimulus has a same-fold partner.
Part B: the transfer-loss vectors get the equivalence test (two one-sided t tests, margin 0.03, alpha 0.01 each)."""
import argparse, glob, json, os, re, time, zlib
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy import stats

ap = argparse.ArgumentParser(); ap.add_argument('--cap', default='results/revision3/capture'); ap.add_argument('--nperm', type=int, default=1000)
ap.add_argument('--out', default='results/revision3/null_generic.json'); ap.add_argument('--stages', default='')
a = ap.parse_args(); t0 = time.time(); SEED, SEED_DJ, TOL = 20261209, 20261210, 1e-9
PRIMARY = {  # index of a direction in its pair's primary order (as scripts/r2n_null.py and scripts/hb_analyze.py)
    'flywire_left__male_left': 0, 'flywire_right__male_right': 1, 'male_left__flywire_left': 2, 'male_right__flywire_right': 3,
    'male_left__banc_left': 0, 'male_right__banc_right': 1, 'banc_left__male_left': 2, 'banc_right__male_right': 3,
    'flywire_left__hemibrain_right': 0, 'flywire_right__hemibrain_right': 1, 'hemibrain_right__flywire_left': 2, 'hemibrain_right__flywire_right': 3}


def dir_index(label):
    if label in PRIMARY: return PRIMARY[label]
    return 1000 + zlib.crc32(str(label).encode()) % 1000000


def wilcoxon_p(v):
    v = v[np.isfinite(v)]
    return float(stats.wilcoxon(v).pvalue) if len(v) and np.any(v != 0) else 1.0


def chan_values(V, C):
    """V (..., nm) with NaN outside the test -> per-channel means (..., nch), NaN where a channel has no stimulus."""
    fin = np.isfinite(V); s = np.where(fin, V, 0.0) @ C; n = fin.astype(float) @ C
    with np.errstate(invalid='ignore', divide='ignore'): return np.where(n > 0, s / n, np.nan)


def tost(v, margin=0.03, alpha=0.01, seed=20261208, nb=10000):
    v = np.asarray(v, float); v = v[np.isfinite(v)]; n = len(v)
    if n < 3: return dict(n_channels=n, testable=False)
    m = float(v.mean()); se = float(v.std(ddof=1) / np.sqrt(n)); df = n - 1
    if se == 0: p_lo = 0.0 if m > -margin else 1.0; p_hi = 0.0 if m < margin else 1.0; lo = hi = m
    else:
        p_lo = float(stats.t.sf((m + margin) / se, df)); p_hi = float(stats.t.cdf((m - margin) / se, df))
        q = stats.t.ppf(1 - alpha, df); lo, hi = m - q * se, m + q * se
    w_lo = float(stats.wilcoxon(v + margin, alternative='greater').pvalue) if np.any(v + margin != 0) else 1.0
    w_hi = float(stats.wilcoxon(v - margin, alternative='less').pvalue) if np.any(v - margin != 0) else 1.0
    b = np.median(v[np.random.default_rng(seed).integers(0, n, (nb, n))], 1)
    return dict(n_channels=n, testable=True, mean=round(m, 4), median=round(float(np.median(v)), 4), ci98_mean=[round(float(lo), 4), round(float(hi), 4)],
                p_lower=p_lo, p_upper=p_hi, equivalent=bool(p_lo < alpha and p_hi < alpha),
                wilcoxon_p_lower=w_lo, wilcoxon_p_upper=w_hi, wilcoxon_equivalent=bool(w_lo < alpha and w_hi < alpha),
                bootstrap_median_ci95=[round(float(np.quantile(b, 0.025)), 4), round(float(np.quantile(b, 0.975)), 4)],
                bootstrap_upper_below_margin=bool(np.quantile(b, 0.975) < margin))


class Proc:
    """One analysis process: its Wilcoxon records and vectors, its primary() calls and score matrices."""

    def __init__(self, stage, fd, fc):
        z = np.load(fd, allow_pickle=False); self.meta = json.loads(str(z['meta'])); self.D = z['D']; self.stage = stage
        self.script = self.meta['script']; self.recs = self.meta['records']
        zc = np.load(fc, allow_pickle=False); cm = json.loads(str(zc['meta'])); self.nm = cm['n_stimuli']
        self.fold = zc['fold'] if 'fold' in zc.files else None; self.C = zc['C'] if 'C' in zc.files else None
        self.calls = []; self.skipped = Counter()
        for c in cm['calls']:
            if 'i' not in c: self.skipped[c.get('skipped', c.get('error', '?'))[:60]] += 1; continue
            r = zc[f"r{c['i']}"].astype(int); pos = np.full(self.nm, -1); pos[r] = np.arange(len(r))
            self.calls.append(dict(c, rows=r, out=zc[f"o{c['i']}"], G=zc[f"g{c['i']}"], pos=pos, rowset=frozenset(r.tolist())))
        self.max_diag_dev = max([c['diag_dev'] for c in self.calls] + [0.0])
        self.by_dir = defaultdict(list)
        for c in self.calls: self.by_dir[c['direction']].append(c)
        self._perm = {}

    # ---------------------------------------------------------------- permutations of one direction (r2n_null.py draw)
    def fold_sets(self, direction):
        """Analysed stimuli of each fold: the most common row set among this direction's calls lying within that fold."""
        cnt = defaultdict(Counter)
        for c in self.by_dir[direction]:
            fs = set(self.fold[c['rows']].tolist())
            if len(fs) == 1: cnt[fs.pop()][c['rowset']] += 1
        nfold = int(self.fold.max()) + 1
        return [np.array(sorted(cnt[f].most_common(1)[0][0])) if cnt[f] else np.array([], int) for f in range(nfold)]

    def perms(self, direction):
        if direction in self._perm: return self._perm[direction]
        an = self.fold_sets(direction); i = dir_index(direction); nm = self.nm
        rng = np.random.default_rng([SEED, i]); Q = np.tile(np.arange(nm), (a.nperm, 1))
        for p in range(a.nperm):
            for idx in an:
                if len(idx): Q[p, idx] = idx[rng.permutation(len(idx))]
        # channel-disjoint draws (descriptive), r2n_null.py order: analysed stimuli ascending, same fold, with replacement
        aidx = np.sort(np.concatenate(an)) if len(an) else np.array([], int); C = self.C; fold = self.fold; cand = {}; nofb = []
        for s in aidx:
            cs = [j for j in aidx if fold[j] == fold[s] and not (C[s] @ C[j] > 0)]
            cand[s] = np.array(cs, int)
            if not cs: nofb.append(int(s))
        rng2 = np.random.default_rng([SEED_DJ, i]); QD = np.tile(np.arange(nm), (a.nperm, 1))
        for p in range(a.nperm):
            for s in aidx:
                if len(cand[s]): QD[p, s] = cand[s][rng2.integers(len(cand[s]))]
                else: QD[p, s] = -1
        self._perm[direction] = (an, Q, QD, set(nofb), i)
        return self._perm[direction]

    # ---------------------------------------------------------------- decomposition of a vector D into recorded calls
    def decompose(self, D, direction):
        fin = np.flatnonzero(np.isfinite(D)); pool = self.by_dir.get(direction) or (self.calls if direction is None else [])
        if not len(fin) or not pool: return None, 'no calls for this direction'
        parts = []
        for f in sorted(set(self.fold[fin].tolist())):
            S = fin[self.fold[fin] == f]; cands = [c for c in pool if (c['pos'][S] >= 0).all()]
            if not cands: return None, f'fold {f}: no call covers the stimuli'
            O = np.stack([c['out'][c['pos'][S]] for c in cands]); d = D[S]; ok1 = np.all(np.abs(O - d) < TOL, 1)
            if ok1.any():
                parts.append((S, cands[int(np.flatnonzero(ok1)[0])], None, int(ok1.sum()))); continue
            found = None; nmatch = 0
            for ia in range(len(cands)):
                hit = np.flatnonzero(np.all(np.abs(O - (O[ia] - d)) < TOL, 1))
                if len(hit):
                    nmatch += len(hit)
                    if found is None: found = (ia, int(hit[0]))
            if found is None: return None, f'fold {f}: no single call or difference of two calls'
            parts.append((S, cands[found[0]], cands[found[1]], nmatch))
        return parts, 'recovered'

    def null(self, D, parts, direction):
        an, Q, QD, nodisj, di = self.perms(direction); nm = self.nm; C = self.C
        real = np.full(nm, np.nan); V = np.full((a.nperm, nm), np.nan); VD = np.full((a.nperm, nm), np.nan); dj_ok = True; own_perm = 0

        def sc(c, S, q):                 # scores of call c's predictions for stimuli S against targets q (nperm, |S|)
            return c['G'][c['pos'][S][None, :], c['pos'][q]]
        n_nan_rows = 0
        for S, ca, cb, _ in parts:
            for c in (ca, cb):
                if c is not None and np.any(c['pos'][S] < 0): raise RuntimeError('rows')
            real[S] = ca['out'][ca['pos'][S]] - (0 if cb is None else cb['out'][cb['pos'][S]])
            # stimuli of the fold whose real score is undefined (constant target or prediction) stay in the null, as in
            # r2n_null.py, where they are scored against the reassigned target; stimuli masked out by the test do not
            f = int(self.fold[S[0]]); R_ = ca['rows'][(self.fold[ca['rows']] == f)]
            if cb is not None: R_ = R_[cb['pos'][R_] >= 0]
            nanr = R_[~np.isfinite(D[R_]) & (~np.isfinite(ca['out'][ca['pos'][R_]]) | (False if cb is None else ~np.isfinite(cb['out'][cb['pos'][R_]])))]
            SN = np.sort(np.concatenate([S, nanr])); n_nan_rows += len(nanr)
            q = Q[:, SN]; need = [ca] + ([cb] if cb is not None else [])
            if any((c['pos'][q] < 0).any() for c in need):   # the call does not cover the fold's analysed set: own permutation
                own_perm += 1; rr = np.random.default_rng([SEED, di, f, len(SN)])
                q = np.stack([SN[rr.permutation(len(SN))] for _ in range(a.nperm)])
            V[:, SN] = sc(ca, SN, q) - (0 if cb is None else sc(cb, SN, q))
            if dj_ok:
                qd = QD[:, SN]
                if (qd < 0).any() or any((c['pos'][qd] < 0).any() for c in need): dj_ok = False
                else: VD[:, SN] = sc(ca, SN, qd) - (0 if cb is None else sc(cb, SN, qd))
        ident = np.zeros(nm); ident[:] = np.nan
        for S, ca, cb, _ in parts:
            ident[S] = np.diag(ca['G'])[ca['pos'][S]] - (0 if cb is None else np.diag(cb['G'])[cb['pos'][S]])
        dev_id = float(np.nanmax(np.abs(ident - real))) if np.isfinite(real).any() else 0.0
        dev_D = float(np.nanmax(np.abs(real - D))) if np.isfinite(real).any() else 0.0
        cv = chan_values(real, C); cv = cv[np.isfinite(cv)]; m = float(np.median(cv)); pw = wilcoxon_p(cv)
        nul = np.nanmedian(chan_values(V, C), 1); p99, p95 = float(np.quantile(nul, 0.99)), float(np.quantile(nul, 0.95))
        out = dict(real_median=round(m, 4), n_channels=int(len(cv)), n_better=int((cv > 1e-12).sum()), wilcoxon_p=pw,
                   null_median=round(float(np.median(nul)), 4), null_p95=round(p95, 4), null_p99=round(p99, 4),
                   permutation_p=round((1 + int((nul >= m).sum())) / (1 + a.nperm), 5), null_subtracted=round(m - float(np.median(nul)), 4),
                   holds_channel_level=bool(m > 0 and pw < 0.01), holds_null_rule=bool(m > 0 and pw < 0.01 and m > p99),
                   identity_dev=dev_id, real_vs_captured_dev=dev_D, own_permutation_folds=own_perm, nan_score_rows_in_null=n_nan_rows, n_stimuli=int(np.isfinite(real).sum()),
                   ambiguous_matches=int(sum(max(0, k - 1) for *_, k in parts)),
                   calls=[[ca.get('key'), None if cb is None else cb.get('key')] for _, ca, cb, _ in parts[:1]])
        if dj_ok:
            nd = np.nanmedian(chan_values(VD, C), 1); q99 = float(np.quantile(nd, 0.99))
            out['disjoint'] = dict(null_median=round(float(np.median(nd)), 4), null_p95=round(float(np.quantile(nd, 0.95)), 4), null_p99=round(q99, 4),
                                   permutation_p=round((1 + int((nd >= m).sum())) / (1 + a.nperm), 5), holds=bool(m > 0 and pw < 0.01 and m > q99))
        else:
            out['disjoint'] = None
        out['channel_values'] = [round(float(x), 6) for x in cv]
        return out


# ------------------------------------------------------------------------------------------------ run every stage
stages = sorted(p.name for p in Path(a.cap).iterdir() if p.is_dir())
if a.stages: stages = [s for s in stages if s in a.stages.split(',')]
rows, unrec, procs_info = [], [], []
for st in stages:
    for fc in sorted(glob.glob(f'{a.cap}/{st}/*__calls.npz')):
        fd = fc.replace('__calls.npz', '.npz')
        if not os.path.exists(fd): procs_info.append(dict(stage=st, file=os.path.basename(fc), error='no D file')); continue
        P = Proc(st, fd, fc)
        procs_info.append(dict(stage=st, script=P.script, argv=P.meta['argv'][1:], env=P.meta.get('env', {}), n_stimuli=P.nm, n_calls=len(P.calls),
                               calls_skipped=dict(P.skipped), max_diag_dev=P.max_diag_dev, n_records=len(P.recs)))
        if P.fold is None or not P.calls: continue
        cache = {}
        for ri, rec in enumerate(P.recs):
            base = dict(stage=st, script=P.script, argv=' '.join(P.meta['argv'][1:]), env_res=P.meta.get('env', {}).get('FLYALIGN_XA_RES'),
                        record=ri, direction=None if not rec.get('direction') else '__'.join(rec['direction']), keys=rec.get('keys', {}),
                        agg=rec.get('agg'), original=dict(n=rec.get('n'), median=rec.get('median'), p=rec.get('p')))
            if rec.get('vec') is None: unrec.append(dict(base, reason='vector not captured')); continue
            D = P.D[rec['vec']]; dkey = (base['direction'], np.round(np.nan_to_num(D, nan=9e9), 12).tobytes())
            if dkey not in cache:
                parts, why = P.decompose(D, base['direction'])
                cache[dkey] = (why, None if parts is None else P.null(D, parts, base['direction']))
            why, res = cache[dkey]
            if res is None: unrec.append(dict(base, reason=why)); continue
            rows.append(dict(base, id=len(rows), **res))
        print(st, P.script, 'records', len(P.recs), 'recovered so far', len(rows), 'unrecovered', len(unrec), round(time.time() - t0), 's', flush=True)

# ------------------------------------------------------------------------------------------------ join to revision-2 part 1
R2 = json.load(open('results/revision2_stats/results.json')); joined = {}
idx = defaultdict(list)
for r in rows: idx[(re.sub(r'^(learners|baselines)_[0-7]$', r'\1', r['stage']), r['direction'], r['original']['n'])].append(r)   # per-pair capture stages
for T, e in R2['part1'].items():
    cases = e.get('cases') or [c for g in e.get('groups', {}).values() for c in g['cases']]
    for c in cases:
        o = c.get('original') or {}; st = e['stage']
        cand = [r for r in idx.get((st, c.get('direction'), o.get('n')), []) if r['original']['median'] is not None and o.get('median') is not None
                and abs(r['original']['median'] - o['median']) < 1e-9 and abs(r['original']['p'] - o['p']) <= 1e-9 * max(1e-300, abs(o['p'])) + 1e-300]
        key = f"{T}|{'|'.join(c.get('where', []))}|{c.get('direction')}"
        if not cand: joined[key] = None; continue
        sig = {(x['real_median'], x['null_p99']) for x in cand}
        joined[key] = dict(row=cand[0]['id'], n_candidates=len(cand), consistent=len(sig) == 1, a_median=(c.get('a') or {}).get('median'),
                           a_reproduced=None if (c.get('a') or {}).get('median') is None else bool(abs(cand[0]['real_median'] - c['a']['median']) < 1e-4))

# ------------------------------------------------------------------------------------------------ validity 3: same permutations as the revision-2 null
v3 = []
for pair, st in (('brain', 'revision'), ('vnc', 'vnc')):
    fn = Path(f'results/revision2_stats/null_{pair}.json')
    if not fn.exists(): continue
    for d in json.load(open(fn))['directions']:
        for k, c in d['comparisons'].items():
            cand = [r for r in rows if r['stage'] == st and r['direction'] == d['direction'] and abs(r['real_median'] - c['real_median']) < 1e-4 and r['agg'] in ('channel_all', None)]
            cand = cand or [r for r in rows if r['stage'] == st and r['direction'] == d['direction'] and abs(r['real_median'] - c['real_median']) < 1e-4]
            if not cand: v3.append(dict(pair=pair, direction=d['direction'], comparison=k, found=False)); continue
            r = cand[0]
            v3.append(dict(pair=pair, direction=d['direction'], comparison=k, found=True, null_median=[r['null_median'], c['null_median']], null_p99=[r['null_p99'], c['null_p99']],
                           holds=bool(abs(r['null_median'] - c['null_median']) < 1e-4 and abs(r['null_p99'] - c['null_p99']) < 1e-4)))

# ------------------------------------------------------------------------------------------------ part B: equivalence test of the transfer loss
eq = []; t2rows = {v['row'] for j, v in joined.items() if j.startswith('T2|') and v}
for r in rows:
    k = ' '.join(str(v) for v in r['keys'].values()) if r['keys'] else ''
    if 'transfer loss' in k or (r['stage'] == 'revision' and r['id'] in t2rows):
        eq.append(dict(pair={'revision': 'brain', 'vnc': 'nerve cord', 'hemibrain': 'hemibrain', 'vision': 'vision (brain, photoreceptor channels)'}.get(r['stage'], r['stage']),
                       stage=r['stage'], direction=r['direction'], test_key=k, agg=r['agg'], tost=tost(r['channel_values'])))
seen = set(); eq2 = []
for e in eq:
    s = (e['stage'], e['direction'], e['tost'].get('mean'), e['tost'].get('n_channels'))
    if s not in seen: seen.add(s); eq2.append(e)
for i, pair in enumerate(('flywire__male', 'flywire__banc', 'male__banc')):
    fn = Path(f'results/revision2_stats/explicit_banc_{i}.npz')
    if not fn.exists(): continue
    z = np.load(fn, allow_pickle=False); info = json.loads(str(z['info'])); mix = info['mixtures']; chans = sorted({c for m in mix for c in m['channels']})
    C = np.zeros((len(mix), len(chans)))
    for mi, m in enumerate(mix):
        for c in m['channels']: C[mi, chans.index(c)] = 1.0
    for p in info['pairs']:
        if p['source'].split('_')[-1] != p['target'].split('_')[-1]: continue
        tag = f"{p['source']}__{p['target']}"; g = lambda k: z[f'{tag}/{k}']; ok = g('ok'); ceil = g('ceiling_target')
        good = ok & np.isfinite(ceil) & (ceil > 0); loss = np.where(good, g('score/S_within_target') - g('score/S_forward'), np.nan)
        cv = chan_values(loss, C)
        eq2.append(dict(pair=f'BANC library: {pair}', stage='banc_explicit', direction=tag, test_key='transfer loss (part 3)', agg='channel_all',
                        tost=tost(cv), median_over_stimuli=round(float(np.nanmedian(loss)), 4)))

out = dict(plan='docs/analysis_plan_revision3.md', engine='G', n_permutations=a.nperm, seed=SEED, seed_disjoint=SEED_DJ, stages=stages, processes=procs_info,
           validity=dict(identity_max_dev=max([r['identity_dev'] for r in rows] + [0]), real_vs_captured_max_dev=max([r['real_vs_captured_dev'] for r in rows] + [0]),
                         max_diag_dev=max([p.get('max_diag_dev', 0) for p in procs_info] + [0]),
                         part1_cases=len(joined), part1_joined=sum(v is not None for v in joined.values()),
                         part1_a_reproduced=sum(bool(v and v['a_reproduced']) for v in joined.values()),
                         part1_a_not_reproduced=[k for k, v in joined.items() if v and v['a_reproduced'] is False],
                         part1_inconsistent=[k for k, v in joined.items() if v and not v['consistent']],
                         same_permutations_as_revision2=v3),
           comparisons=rows, unrecovered=unrec, part1_join=joined, equivalence=eq2, wall_s=round(time.time() - t0, 1))
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
json.dump(out, open(a.out, 'w'), indent=0, default=float)
print('wrote', a.out, 'recovered', len(rows), 'unrecovered', len(unrec), 'joined', out['validity']['part1_joined'], 'of', len(joined),
      'v3', sum(x.get('holds', False) for x in v3), 'of', len(v3), 'wall', out['wall_s'])
