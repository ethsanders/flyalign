"""Capture hook for docs/analysis_plan_revision2_stats.md (stream A2): records, for every Wilcoxon test an analysis
script computes through flyalign.translate.wilcoxon_p, the per-stimulus difference vector behind it and how it was
aggregated (single stimuli, channel sets, channels).  The analysis script itself runs unchanged; nothing it computes or
writes is altered (the wrapped function returns the original p-value).  Active only when R2S_CAPTURE names a folder:

  R2S_CAPTURE=<folder> PYTHONPATH=scripts/r2s_hook:$PYTHONPATH python scripts/<analysis>.py ...

At exit, <folder>/<script>__<pid>.npz holds the records (json) and the per-stimulus vectors (array D, NaN where a
stimulus was not part of the test).  scripts/r2s_analyze.py reads these files."""
import os

if os.environ.get('R2S_CAPTURE'):
    import sys, json, atexit, linecache
    import numpy as np
    import flyalign.translate as _T

    _orig = _T.wilcoxon_p
    _REC, _VEC = [], []
    _OUT = os.environ['R2S_CAPTURE']
    _KEYNAMES = ('k', 'key', 'name', 'lab', 'label', 'level', 'lvl', 'seed', 'size', 'mult', 'variant', 'cls', 'learner', 'metric', 'c', 'kk', 'ln', 'sub', 's_', 'cname', 'test')
    _lib = {}

    def _library():
        g = vars(sys.modules['__main__'])
        mix = g.get('mixtures', None)
        if mix is None: mix = g.get('mix', None)
        if mix is None or not isinstance(mix, list): return None
        if _lib.get('id') != id(mix) or _lib.get('n') != len(mix):
            nm = len(mix); fold = np.array([m.get('fold', -1) for m in mix]); single = np.array([m.get('kind') == 'single' for m in mix])
            setkey = {}; setcode = np.array([setkey.setdefault((m.get('fold', -1), tuple(m['channels'])), len(setkey)) for m in mix])
            setkey2 = {}; setcode2 = np.array([setkey2.setdefault(tuple(m['channels']), len(setkey2)) for m in mix])
            chans = sorted({c for m in mix for c in m['channels']}); cl = {c: i for i, c in enumerate(chans)}
            C = np.zeros((nm, len(chans))); [C.__setitem__((i, cl[c]), 1.0) for i, m in enumerate(mix) for c in m['channels']]
            _lib.update(id=id(mix), n=nm, fold=fold, single=single, setcode=setcode, nset=len(setkey), setcode2=setcode2, nset2=len(setkey2), C=C, Cs=C * single[:, None])
        return _lib

    def _agg(D, M, how, L):
        v = M & np.isfinite(D); x = np.where(v, D, 0.0); w = v.astype(float)
        if how == 'set':
            s = np.bincount(L['setcode'], x, L['nset']); n = np.bincount(L['setcode'], w, L['nset'])
        elif how == 'set_nofold':
            s = np.bincount(L['setcode2'], x, L['nset2']); n = np.bincount(L['setcode2'], w, L['nset2'])
        elif how == 'channel_all':
            s = L['C'].T @ x; n = L['C'].T @ w
        else:
            s = L['Cs'].T @ x; n = L['Cs'].T @ w
        return np.sort(s[n > 0] / n[n > 0])

    def _arrays(fr, nm):
        full, part, masks, pmasks = [], [], [], []
        items = list(fr.f_locals.items())
        for name, val in items:
            vals = [(name, val)]
            if isinstance(val, dict) and len(val) < 400:
                vals += [(f'{name}[{k!r}]', v) for k, v in val.items() if isinstance(v, np.ndarray)]
            for nme, v in vals:
                if not isinstance(v, np.ndarray) or v.ndim != 1: continue
                if v.dtype == bool and len(v) == nm: masks.append((nme, v))
                elif v.dtype.kind == 'f' and len(v) == nm: full.append((nme, v))
                elif v.dtype.kind == 'f' and 3 <= len(v) < nm: part.append((nme, v))
                elif v.dtype == bool and 3 <= len(v) < nm: pmasks.append((nme, v))
        return full, part, masks, pmasks

    def _capture(d, p, fr0):
        L = _library()
        t = np.sort(np.asarray(d, float)[np.isfinite(np.asarray(d, float))])
        rec = dict(p=p, n=int(len(t)), median=float(np.median(t)) if len(t) else None, frames=[], keys={}, direction=None, agg=None, D_name=None, mask_name=None)
        frames = []; fr = fr0
        while fr is not None and len(frames) < 10:
            frames.append(fr); fr = fr.f_back
        main_file = getattr(sys.modules['__main__'], '__file__', '') or ''
        for f in frames:
            fn = f.f_code.co_filename
            rec['frames'].append([os.path.basename(fn), f.f_lineno, f.f_code.co_name, linecache.getline(fn, f.f_lineno).strip()[:300]])
            if os.path.abspath(fn) == os.path.abspath(main_file) or 'scripts' in fn:
                for kn in _KEYNAMES:
                    if kn in f.f_locals and isinstance(f.f_locals[kn], (str, int, float, tuple)) and kn not in rec['keys']:
                        rec['keys'][kn] = f.f_locals[kn] if not isinstance(f.f_locals[kn], tuple) else list(map(str, f.f_locals[kn]))
                if rec['direction'] is None and 'src' in f.f_locals and 'tgt' in f.f_locals:
                    rec['direction'] = ['_'.join(map(str, f.f_locals['src'])) if isinstance(f.f_locals['src'], tuple) else str(f.f_locals['src']),
                                        '_'.join(map(str, f.f_locals['tgt'])) if isinstance(f.f_locals['tgt'], tuple) else str(f.f_locals['tgt'])]
        if L is None or len(t) < 1:
            return rec, None
        nm = L['n']; full, part, masks, pmk = [], [], [('all', np.ones(nm, bool))], []
        for f in frames:
            fu, pa, ma, pm = _arrays(f, nm); full += fu; part += [(n_, v, id(f)) for n_, v in pa]; masks += ma; pmk += [(n_, v, id(f)) for n_, v in pm]
        # reconstruct partial arrays (a vector indexed by a mask) and differences of two partial arrays of one frame
        recon = []
        for i, (n1, v1, f1) in enumerate(part):
            cands = [(n1, v1)] + [(f'{n1} - {n2}', v1 - v2) for (n2, v2, f2) in part if f2 == f1 and n2 != n1 and len(v2) == len(v1)]
            # a partial mask of the same frame (e.g. summarise's `good`) narrows a candidate: tried first
            cands = [(f'{cn} [{gn}]', np.where(gm, cv, np.nan)) for (gn, gm, fg) in pmk if fg == f1 and len(gm) == len(v1) for cn, cv in cands] + cands
            for nm_, M in masks:
                if M.sum() != len(v1): continue
                for cn, cv in cands:
                    D = np.full(nm, np.nan); D[M] = cv; recon.append((f'{cn} @ {nm_}', D))
        # 1) aggregated tests: exact aggregation of a full vector over a mask
        for how in ('set', 'channel_single', 'channel_all', 'set_nofold'):
            for dn, D in full:
                for mn, M in masks:
                    a_ = _agg(D, M, how, L)
                    if len(a_) == len(t) and np.allclose(a_, t, rtol=1e-9, atol=1e-12):
                        rec.update(agg=how, D_name=dn, mask_name=mn); return rec, np.where(M & np.isfinite(D), D, np.nan)
        # 2) single-stimulus tests: the values tested are a sub-multiset of one vector
        for dn, D in full + recon:
            fin = np.isfinite(D)
            if fin.sum() < len(t): continue
            inc = fin & np.isin(D, t)
            if inc.sum() == len(t) and np.array_equal(np.sort(D[inc]), t):
                rec.update(agg='stimulus', D_name=dn); return rec, np.where(inc, D, np.nan)
        return rec, None

    def wilcoxon_p(d):
        p = _orig(d)
        try:
            rec, D = _capture(d, p, sys._getframe(1))
        except Exception as e:                       # never let the hook change the analysis
            rec, D = dict(p=p, error=repr(e)), None
        rec['vec'] = len(_VEC) if D is not None else None
        if D is not None: _VEC.append(D)
        _REC.append(rec)
        return p

    _T.wilcoxon_p = wilcoxon_p

    def _dump():
        os.makedirs(_OUT, exist_ok=True)
        main = os.path.basename(getattr(sys.modules['__main__'], '__file__', None) or (sys.argv[0] if sys.argv else 'unknown')).replace('.py', '')
        L = _library()
        meta = dict(script=main, argv=sys.argv, cwd=os.getcwd(), env={k: v for k, v in os.environ.items() if k.startswith('FLYALIGN_')},
                    n_stimuli=None if L is None else L['n'], records=_REC)
        vec = np.array(_VEC) if _VEC else np.zeros((0, 0))
        np.savez_compressed(os.path.join(_OUT, f'{main}__{os.getpid()}.npz'), meta=np.array(json.dumps(meta, default=str)), D=vec)

    atexit.register(_dump)
