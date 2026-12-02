"""Exploratory, structure only: what is stored in a Pacheco et al. 2021 auditory-response file.

Reads names, shapes, types, attributes and the values of label-like fields (few distinct whole-number or text
values, such as fly, sex, neuropil). It prints nothing computed from response arrays: for an array of real numbers
it reports only its shape and whether it contains missing values.

Usage: python -I scripts/pacheco_inspect.py FILE [OUT.json]
The file is untrusted data: it is read in place and nothing in it is executed.
"""
import json
import sys

import h5py
import numpy as np

MAX_LABELS = 400          # more distinct values than this: not treated as a label
MAX_CELLS = 300_000       # cell arrays longer than this are sampled, not decoded in full


def as_text(arr):
    """MATLAB stores text as uint16 code points."""
    a = np.asarray(arr).ravel()
    if a.dtype.kind in 'ui' and a.size and a.size < 4096 and a.max() < 0x3000:
        return ''.join(chr(int(c)) for c in a)
    return None


def counts(values):
    u, c = np.unique(np.asarray(values), return_counts=True)
    return {str(k): int(v) for k, v in zip(u.tolist(), c.tolist())}


def describe(f, name, ds):
    d = dict(name=name, shape=list(ds.shape), dtype=str(ds.dtype),
             attrs={k: str(v)[:120] for k, v in ds.attrs.items()})
    kind = ds.dtype.kind
    n = int(np.prod(ds.shape)) if ds.shape else 1
    if n == 0:
        return d
    if kind == 'O' and h5py.check_dtype(ref=ds.dtype) is not None:      # MATLAB cell array
        refs = ds[()].ravel()
        take = refs if refs.size <= MAX_CELLS else refs[:: max(1, refs.size // 2000)]
        texts, shapes = [], {}
        for r in take:
            t = f[r]
            if isinstance(t, h5py.Dataset):
                s = as_text(t[()]) if t.dtype.kind in 'ui' else None
                if s is not None:
                    texts.append(s)
                else:
                    key = f'{t.dtype} {tuple(t.shape)}'
                    shapes[key] = shapes.get(key, 0) + 1
            else:
                shapes['group'] = shapes.get('group', 0) + 1
        d['cells'] = int(refs.size)
        d['cells_read'] = int(len(take))
        if texts:
            c = counts(texts)
            d['text_values'] = c if len(c) <= MAX_LABELS else dict(distinct=len(c), first=list(c)[:20])
        if shapes:
            d['cell_contents'] = dict(sorted(shapes.items(), key=lambda kv: -kv[1])[:12])
        return d
    if kind in 'SU' or (kind == 'O'):
        vals = [v.decode() if isinstance(v, bytes) else str(v) for v in np.asarray(ds[()]).ravel()[:MAX_CELLS]]
        c = counts(vals)
        d['text_values'] = c if len(c) <= MAX_LABELS else dict(distinct=len(c), first=list(c)[:20])
        return d
    if kind in 'uifb':
        x = np.asarray(ds[()])
        s = as_text(x) if kind in 'ui' and x.ndim <= 2 and min(x.shape or (1,)) == 1 else None
        if s is not None and x.dtype == np.uint16:
            d['text'] = s
            return d
        if kind == 'f':
            finite = np.isfinite(x)
            d['has_missing'] = bool((~finite).any())
            whole = bool(finite.any() and np.all(x[finite] == np.round(x[finite])))
            if not whole:
                return d                                              # real-valued: shape only
            x = x[finite]
        u = np.unique(x)
        if u.size <= MAX_LABELS:
            d['label_values'] = counts(x)
        else:
            d['distinct_whole_values'] = int(u.size)
            d['range'] = [float(u.min()), float(u.max())]
    return d


def coverage(f):
    """Counts only, from the label fields: flies per sex, and for each neuropil in how many flies (sexes pooled) it
    has at least one and at least five regions of interest. Counts are not split by sex per neuropil on purpose:
    the file holds responsive regions only, so that split would already be a result."""
    g = f['dataset']
    fly = np.asarray(g['fly_index_per_roi'][()]).ravel().astype(int)
    sex = np.asarray(g['sex_index_per_roi'][()]).ravel().astype(int)
    npl = np.asarray(g['neuropil_index_per_roi'][()]).ravel().astype(int)
    names = [v.decode() for v in g['neuropil_full_names'][()]]
    sex_names = [v.decode() for v in g['sex_full_name_string'][()]]
    per_fly_sex = {int(k): sorted(set(sex[fly == k].tolist())) for k in np.unique(fly)}
    flies_per_sex = {sex_names[s - 1]: int(sum(1 for v in per_fly_sex.values() if v == [s])) for s in (1, 2)}
    rows = {}
    for i, nm in enumerate(names, start=1):
        m = npl == i
        per = np.array([int((m & (fly == k)).sum()) for k in np.unique(fly)])
        rows[nm] = dict(rois=int(m.sum()), flies_with_1=int((per >= 1).sum()), flies_with_5=int((per >= 5).sum()))
    return dict(flies=len(per_fly_sex), flies_with_mixed_sex_labels=int(sum(len(v) != 1 for v in per_fly_sex.values())),
                flies_per_sex=flies_per_sex, rois_without_neuropil=int((npl == 0).sum()),
                timestamps=[float(x) for x in np.asarray(g['timestamps'][()]).ravel()[[0, 1, -1]]],
                stimulus_blocks=np.asarray(g['stimuli_index_vector'][()]).ravel().astype(int).tolist(),
                neuropils=rows)


def main():
    path = sys.argv[1]
    out = []
    with h5py.File(path, 'r') as f:
        groups = []

        def visit(name, obj):
            if name.startswith('#refs#'):
                return
            if isinstance(obj, h5py.Dataset):
                out.append(describe(f, name, obj))
            else:
                groups.append(dict(group=name, attrs={k: str(v)[:120] for k, v in obj.attrs.items()}))
        f.visititems(visit)
        top = dict(file_attrs={k: str(v)[:200] for k, v in f.attrs.items()}, top_level=list(f.keys()),
                   has_refs_group='#refs#' in f, groups=groups, datasets=out)
        top['coverage'] = coverage(f)
    if '--coverage-only' in sys.argv:
        print(json.dumps(top['coverage'], indent=1))
        return
    text = json.dumps(top, indent=1)
    if len(sys.argv) > 2:
        with open(sys.argv[2], 'w') as fh:
            fh.write(text)
    print(text if len(text) < 60000 else text[:60000] + '\n... truncated; see the output file')


if __name__ == '__main__':
    main()
