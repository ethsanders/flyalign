"""Extended hyper-parameter search and clipped predictions for the learned maps (docs/analysis_plan_learners.md).

Nothing in flyalign.learners is changed; this module adds to it, so that earlier results stay reproducible.

`select_ext` starts from the frozen grid of a learner (the one in flyalign.learners), evaluates it exactly as
`learners.select` does (inner cross-validation that leaves whole channel folds out), and then widens the grid one step
at a time on every axis where the selected value sits at an edge and the inner score is still improving.  It returns
both the model `learners.select` would have returned and the model selected on the widened grid.
"""
from __future__ import annotations
import itertools
import numpy as np
from .translate import primary
from . import learners as L


def clip(P, r_max):
    """Predictions limited to the range a firing rate can take: 0 to r_max (Hz)."""
    return np.clip(P, 0.0, r_max)


class UnitGain:
    """Rung r2 of translate.Ladder as a learner of its own: one gain per unit, shrunk towards 1."""
    grid = [dict(lam=l) for l in L.LAMS]

    def __init__(self, X, Y, lam, **_):
        s = (X ** 2).mean() * X.shape[0]; sxx = (X * X).sum(0); sxy = (X * Y).sum(0); lg = lam * s / X.shape[1]
        with np.errstate(invalid="ignore", divide="ignore"):
            self.g = np.where(sxx > 0, (sxy + lg) / (sxx + lg), 1.0)

    def predict(self, x):
        return self.g * x


# name -> (class, [(axis, frozen values in grid order, multiplicative step, lower bound, upper bound)]).
# The product of the frozen values, first axis outermost, is the class's own grid (checked below).
SPECS = dict(
    gain_cf=(UnitGain, [("lam", list(L.LAMS), 10.0, None, None)]),
    ridge_cf=(L.Ridge, [("lam", list(L.LAMS), 10.0, None, None)]),
    reduced_rank=(L.ReducedRank, [("lam", [1e-1, 1e1, 1e3], 100.0, None, None), ("rank", [1, 2, 4, 8, 16], 2, 1, 512)]),
    kernel_ridge=(L.KernelRidge, [("lam", [1e-3, 1e-1, 1e1], 100.0, None, None), ("width", [0.5, 1.0, 2.0, 4.0], 2.0, None, None)]),
    mlp_robust=(L.MLPRobust, [("hidden", [64, 256], 4, 16, 1024), ("decay", [1e-3, 1e-1, 1e1], 100.0, None, 1e3)]),
    wired_ridge=(L.WiredRidge, [("lam", [1e-2, 1, 1e2, 1e4], 100.0, None, None)]),
)
for _name, (_cls, _axes) in SPECS.items():
    assert [dict(zip([a[0] for a in _axes], c)) for c in itertools.product(*[a[1] for a in _axes])] == _cls.grid, _name


def _tidy(v, like):
    """A grid value after one multiplicative step, without floating-point dust; integer axes stay integer."""
    return int(round(v)) if isinstance(like, (int, np.integer)) and not isinstance(like, bool) else float(f"{v:.12g}")


def _cv(cls, h, X, Y, Ytr, groups, rows, const, r_max):
    """Inner cross-validation over whole groups for one setting.  Returns the pooled median of the primary metric for
    the predictions as they come (what learners.select maximises) and for the clipped predictions."""
    raw, cl = [], []
    try:
        for g in np.unique(groups):
            tr, te = groups != g, groups == g
            m = cls(X[tr], Y[tr], **h, **{k: v[tr] for k, v in rows.items()}, **const)
            p = m.predict(X[te], **({"xfull": rows["Xfull"][te]} if "Xfull" in rows else {}))
            raw.append(primary(p, Ytr[te])); cl.append(primary(clip(p, r_max), Ytr[te]))
    except np.linalg.LinAlgError:
        return float("nan"), float("nan")
    med = lambda v: float(np.nanmedian(v)) if np.isfinite(v).any() else float("nan")
    return med(np.concatenate(raw)), med(np.concatenate(cl))


def select_ext(name, X, Y, Ytr, groups, r_max, extra=None, tol=1e-3, max_ext=6):
    """Hyper-parameters of learner `name` on a grid widened from the frozen one.

    Rule (fixed in docs/analysis_plan_learners.md).  Evaluate the whole current grid by the inner cross-validation on
    clipped predictions and take the best setting.  For every axis on which that setting is the lowest or the highest
    value: if the best score exceeds, by more than `tol`, the best score of the settings one value further in on that
    axis, the axis is widened by one multiplicative step on that side, unless the value is at the axis's bound or the
    side has already been widened `max_ext` times.  Repeat until no axis is widened.

    Returns dict(model_frozen, model, record).  model_frozen is fitted with the setting learners.select picks on the
    frozen grid (raw predictions, first maximum in grid order); model with the setting picked on the widened grid.
    record[status][axis] is one of: interior, plateau (at an edge, last step gained no more than tol), bound (at an
    edge that cannot move), cap (at an edge, still improving after max_ext steps)."""
    cls, spec = SPECS[name]; names = [a[0] for a in spec]
    axes = [dict(name=a[0], values=list(a[1]), step=a[2], lo=a[3], hi=a[4], n_lo=0, n_hi=0) for a in spec]
    extra = extra or {}; rows = {k: v for k, v in extra.items() if isinstance(v, np.ndarray) and v.ndim == 2 and len(v) == len(X)}
    const = {k: v for k, v in extra.items() if k not in rows}
    assert len(np.unique(groups)) > 1, "the inner cross-validation needs at least two groups"
    cache = {}

    def score(c):
        if c not in cache:
            cache[c] = _cv(cls, dict(zip(names, c)), X, Y, Ytr, groups, rows, const, r_max)
        return cache[c]

    def argbest(which, lists):
        best, best_c = -np.inf, tuple(v[0] for v in lists)          # as learners.select: the first grid point if nothing is defined
        for c in itertools.product(*lists):
            s = score(c)[which]
            if s > best:
                best, best_c = s, c
        return best_c, best

    c0, s0 = argbest(0, [list(a["values"]) for a in axes])           # frozen grid, raw predictions
    while True:
        cur = [list(a["values"]) for a in axes]; c, s = argbest(1, cur); status = {}; grew = False
        for i, a in enumerate(axes):
            v = a["values"]; pos = v.index(c[i])
            if 0 < pos < len(v) - 1:
                status[a["name"]] = "interior"; continue
            side = "lo" if pos == 0 else "hi"; inner = v[1] if side == "lo" else v[-2]
            inside = [score(cc)[1] for cc in itertools.product(*[[inner] if j == i else cur[j] for j in range(len(axes))])]
            inside = [x for x in inside if np.isfinite(x)]
            gain = s - max(inside) if inside and np.isfinite(s) else float("nan")
            at_bound = a[side] is not None and (c[i] <= a[side] if side == "lo" else c[i] >= a[side])
            if not gain > tol:
                status[a["name"]] = "plateau"
            elif at_bound:
                status[a["name"]] = "bound"
            elif a["n_" + side] >= max_ext:
                status[a["name"]] = "cap"
            else:
                new = _tidy(c[i] / a["step"] if side == "lo" else c[i] * a["step"], spec[i][1][0])
                if a[side] is not None:
                    new = max(new, a[side]) if side == "lo" else min(new, a[side])
                if side == "lo":
                    v.insert(0, new)
                else:
                    v.append(new)
                a["n_" + side] += 1; grew = True; status[a["name"]] = "widened"
        if not grew:
            break
    h0, h = dict(zip(names, c0)), dict(zip(names, c))
    fit = lambda hh: cls(X, Y, **hh, **rows, **const)
    m0 = fit(h0); m = m0 if c == c0 else fit(h)
    num = lambda x: None if x is None or not np.isfinite(x) else round(float(x), 5)
    record = dict(frozen=h0, selected=h, status=status, widened={a["name"]: [a["n_lo"], a["n_hi"]] for a in axes},
                  final_grid={a["name"]: list(a["values"]) for a in axes}, settings_evaluated=len(cache),
                  cv=dict(frozen_raw=num(s0), frozen_clipped=num(score(c0)[1]), selected_clipped=num(s)))
    return dict(model_frozen=m0, model=m, record=record)
