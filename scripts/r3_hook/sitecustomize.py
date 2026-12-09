"""Capture hook for docs/analysis_plan_revision3.md (engine G).  Active only when R3_CAPTURE names a folder:

  R3_CAPTURE=<folder> PYTHONPATH=scripts/r3_hook:src python scripts/<analysis>.py ...

1. Runs the revision-2 hook (scripts/r2s_hook/sitecustomize.py) unchanged, writing to the same folder: the per-stimulus
   difference vector behind every Wilcoxon test (<script>__<pid>.npz).
2. Wraps flyalign.translate.primary.  For every call made from an analysis script on a set of stimuli it can identify
   (a boolean mask or an index array of the caller with as many stimuli as the call has rows), it records the stimuli,
   the direction, the predictor name and the matrix G[i, j] = score of the prediction for stimulus i against the target
   response of stimulus j (both trials, averaged as primary does).  The diagonal is the real score.  The wrapped function
   returns the original value; nothing the analysis computes or writes is changed.
   At exit: <script>__<pid>__calls.npz."""
import os

if os.environ.get('R3_CAPTURE'):
    import sys, json, atexit, runpy
    import numpy as np
    os.environ['R2S_CAPTURE'] = os.environ['R3_CAPTURE']
    _HERE = os.path.dirname(os.path.abspath(__file__))
    _R2S = runpy.run_path(os.path.join(os.path.dirname(_HERE), 'r2s_hook', 'sitecustomize.py'))
    _library = _R2S['_library']
    import flyalign.translate as _T

    _orig_primary = _T.primary
    _OUT = os.environ['R3_CAPTURE']
    _CALLS, _ARR = [], []
    _MAXN = 1500
    _NAMEKEYS = ('k', 'name', 'nme', 'nmk', 'key', 'lab', 'label')
    _CTXKEYS = ('seed', 'size', 'mult', 'variant', 'cls', 'level', 'lev', 'learner', 'metric', 'study', 'sub', 'kk', 'h', 'f')

    def _unit(M):
        Mc = M - M.mean(1, keepdims=True); nr = np.sqrt((Mc ** 2).sum(1, keepdims=True))
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(nr > 0, Mc / nr, np.nan)

    def _is_script(fr):
        fn = fr.f_code.co_filename
        main = getattr(sys.modules['__main__'], '__file__', '') or ''
        return (main and os.path.abspath(fn) == os.path.abspath(main)) or (os.sep + 'scripts' + os.sep) in os.path.abspath(fn)

    def _rows(frames, n, nm):
        if n == nm:
            return np.arange(nm), 'all'
        for fr in frames:
            cands = {}
            for name, v in list(fr.f_locals.items()):
                if not isinstance(v, np.ndarray) or v.ndim != 1:
                    continue
                if v.dtype == bool and len(v) == nm and int(v.sum()) == n:
                    cands.setdefault(np.flatnonzero(v).tobytes(), []).append(name)
                elif v.dtype.kind in 'iu' and len(v) == n and n > 0 and v.min() >= 0 and v.max() < nm and len(np.unique(v)) == n:
                    cands.setdefault(v.astype(np.int64).tobytes(), []).append(name)
            if not cands:
                continue
            if len(cands) == 1:
                b, names = next(iter(cands.items()))
                return np.frombuffer(b, dtype=np.int64).copy(), '|'.join(names)
            for b, names in cands.items():
                if 'te' in names:
                    return np.frombuffer(b, dtype=np.int64).copy(), '|'.join(names)
            return None, 'ambiguous:' + ','.join('|'.join(v) for v in cands.values())
        return None, 'none'

    def _direction(frames):
        for f in frames:
            if 'src' in f.f_locals and 'tgt' in f.f_locals:
                s, t = f.f_locals['src'], f.f_locals['tgt']
                j = lambda x: '_'.join(map(str, x)) if isinstance(x, tuple) else str(x)
                return f'{j(s)}__{j(t)}'
        return None

    def primary(P, Ytr):
        out = _orig_primary(P, Ytr)
        try:
            fr = sys._getframe(1)
            if not _is_script(fr):
                return out
            L = _library()
            if L is None:
                return out
            nm = L['n']; n = int(np.shape(P)[0])
            if n < 2 or n > _MAXN:
                return out
            frames = []; f = fr
            while f is not None and len(frames) < 6:
                if _is_script(f): frames.append(f)
                f = f.f_back
            rows, how = _rows(frames[:3], n, nm)
            if rows is None:
                _CALLS.append(dict(skipped=how, n=n, line=fr.f_lineno, func=fr.f_code.co_name)); return out
            Pn = _unit(np.asarray(P, float))
            with np.errstate(invalid='ignore'):
                G = np.nanmean(np.stack([Pn @ _unit(np.asarray(Ytr[:, t], float)).T for t in range(Ytr.shape[1])]), 0)
            key = next((fr.f_locals[k] for k in _NAMEKEYS if k in fr.f_locals and isinstance(fr.f_locals[k], str)), None)
            ctx = {}
            for f in frames:
                for k in _CTXKEYS:
                    if k in f.f_locals and k not in ctx and isinstance(f.f_locals[k], (str, int, float)) and not isinstance(f.f_locals[k], bool):
                        ctx[k] = f.f_locals[k]
            dev = float(np.nanmax(np.abs(np.diag(G) - out))) if np.isfinite(out).any() else 0.0
            _CALLS.append(dict(i=len(_ARR), n=n, rows_from=how, key=key, ctx=ctx, direction=_direction(frames), line=fr.f_lineno, func=fr.f_code.co_name,
                               file=os.path.basename(fr.f_code.co_filename), ytr_sig=float(np.nansum(Ytr[:, 0, :min(Ytr.shape[2], 50)])), diag_dev=dev))
            _ARR.append((rows.astype(np.int32), np.asarray(out, float), G.astype(np.float64)))
        except Exception as e:                                  # never let the hook change the analysis
            _CALLS.append(dict(error=repr(e)))
        return out

    _T.primary = primary

    def _dump():
        os.makedirs(_OUT, exist_ok=True)
        main = os.path.basename(getattr(sys.modules['__main__'], '__file__', None) or (sys.argv[0] if sys.argv else 'unknown')).replace('.py', '')
        L = _library()
        lib = {} if L is None else dict(fold=L['fold'], single=L['single'], C=L['C'])
        arrs = {}
        for i, (r, o, G) in enumerate(_ARR):
            arrs[f'r{i}'] = r; arrs[f'o{i}'] = o; arrs[f'g{i}'] = G
        meta = dict(script=main, argv=sys.argv, env={k: v for k, v in os.environ.items() if k.startswith('FLYALIGN_')},
                    n_stimuli=None if L is None else L['n'], calls=_CALLS)
        np.savez_compressed(os.path.join(_OUT, f'{main}__{os.getpid()}__calls.npz'), meta=np.array(json.dumps(meta, default=str)), **lib, **arrs)

    atexit.register(_dump)
