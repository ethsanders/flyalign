"""Data figures 2 to 9 of the paper (docs/manuscript.md) and their captions.

Reads result files under results/ only (json) and never contains a result number: every value drawn or written into a
caption is taken from a file, and a missing key stops the script.  matplotlib and the standard library only.

    python scripts/make_figures.py [--out docs/figures] [--only fig2 fig4 ...]

Writes <out>/fig2_main, fig3_controls, fig4_change, fig5_robustness, fig6_reconstruction, fig7_replication, fig8_limits,
fig9_baker (.png at 300 dpi and .pdf) and <out>/captions.md.  The captions of figures 3 to 6 also give the channel-level test and
the within-fold permutation null of each planned prediction drawn, from results/revision3/master.json (scripts/r3_report.py).  Colours are three validated categorical hues (blue, orange, aqua) on white plus neutral grey;
every series also differs by marker shape or fill, or is named on its own row, so no figure depends on colour alone.
"""
import argparse, json, math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

# ---------------------------------------------------------------------------------------------------------------- style
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
BLUE, ORANGE, AQUA, GREY = '#257de0', '#f47230', '#00b894', '#8c8c8c'
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'mathtext.fontset': 'dejavusans', 'font.size': 7, 'axes.titlesize': 7.5, 'axes.labelsize': 7,
    'xtick.labelsize': 6.5, 'ytick.labelsize': 7, 'legend.fontsize': 6.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.6,
    'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK, 'xtick.major.width': 0.6,
    'ytick.major.width': 0.6, 'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.dpi': 300, 'figure.dpi': 150, 'legend.frameon': False,
    'figure.constrained_layout.h_pad': 0.06, 'figure.constrained_layout.w_pad': 0.06})
W2 = 7.2                                                   # double-column width, inches
MK = dict(                                                 # one marker per kind of score, the same in every figure
    r0=dict(marker='o', ms=5.2, mfc=GREY, mec='white', mew=0.7),
    learned=dict(marker='^', ms=6.0, mfc=ORANGE, mec='white', mew=0.7),
    wdiff=dict(marker='o', ms=6.2, mfc=BLUE, mec='white', mew=0.7),
    wdiff_open=dict(marker='o', ms=5.0, mfc='white', mec=BLUE, mew=1.2),
    wfwd=dict(marker='D', ms=5.0, mfc=BLUE, mec='white', mew=0.7),
    wfwd_open=dict(marker='D', ms=4.2, mfc='white', mec=BLUE, mew=1.2),
    sfwd=dict(marker='s', ms=5.2, mfc=AQUA, mec='white', mew=0.7),
    sfwd_open=dict(marker='s', ms=4.4, mfc='white', mec=AQUA, mew=1.2),
    sfwd_grey=dict(marker='s', ms=4.4, mfc='white', mec=GREY, mew=1.2),
    same=dict(marker='o', ms=5.6, mfc=INK, mec='white', mew=0.7),
    other=dict(marker='s', ms=5.0, mfc='white', mec=INK2, mew=1.2),
    d_r0=dict(marker='o', ms=5.0, mfc=GREY, mec='white', mew=0.7),
    d_r0_open=dict(marker='o', ms=4.2, mfc='white', mec=GREY, mew=1.2),
    d_learned=dict(marker='^', ms=5.6, mfc=ORANGE, mec='white', mew=0.7),
    d_learned_open=dict(marker='^', ms=4.8, mfc='white', mec=ORANGE, mew=1.2))
OFF4 = (-0.24, -0.08, 0.08, 0.24)                          # vertical offsets of the four primary directions within one row
CAP = {}                                                   # figure name -> caption text


def J(path):
    p = Path(path); assert p.exists(), f'result file missing: {p}'
    return json.load(open(p, encoding='utf-8'))
def need(d, *keys, where=''):
    for k in keys: assert isinstance(d, dict) and k in d, f'{where}: key {k!r} missing; present: {sorted(d)[:20] if isinstance(d, dict) else type(d)}'
    return d[keys[0]] if len(keys) == 1 else [d[k] for k in keys]
NAME = dict(flywire='FlyWire', male='male', banc='BANC', hemibrain='hemibrain', fwB='FlyWire', fwP='FlyWire', fwP1='FlyWire', maleB='male', maleP='male')
def lab(s):
    b, side = s.rsplit('_', 1); assert b in NAME and side in ('left', 'right'), s
    return f'{NAME[b]} {side}'
dirlab = lambda r: f"{lab(r['source'])} → {lab(r['target'])}"
rng = lambda v, f='{:.3f}': f.format(min(v)) + ' to ' + f.format(max(v))
srng = lambda v: rng(v, '{:+.3f}')
one = lambda v, f='{}': f.format(v[0]) if min(v) == max(v) else rng(v, f)   # a range of counts, printed as one number when its two ends are equal
dir2 = lambda r: f"{lab(r['source'])}\n→ {lab(r['target'])}"       # the same on two lines, for narrow panels
def ttl(ax, letter, text, sub=None):
    """Panel title at the left, with a bold panel letter and an optional small second line (kept out of the layout so that it cannot squeeze the panel)."""
    ax.set_title((rf'$\bf{{{letter}}}$  ' if letter else '') + text, loc='left', color=INK, pad=5 + 8.2 * (sub.count('\n') + 1) if sub else 5)
    if sub: ax.annotate(sub, (0, 1), xycoords='axes fraction', xytext=(0, 3), textcoords='offset points', ha='left', va='bottom', fontsize=6, color=INK2, linespacing=1.15).set_in_layout(False)
def rows_axis(ax, labels, xlim, show=True, top_room=0.0, guides=None):
    """A dot plot: one labelled row per entry, hairline guides, values along x."""
    n = len(labels); ax.set_ylim(n - 0.45, -0.55 - top_room); ax.set_xlim(*xlim)
    ax.set_yticks(range(n)); ax.set_yticklabels(labels if show else [''] * n, color=INK); ax.tick_params(axis='y', length=0, labelleft=show)
    ax.hlines(range(n) if guides is None else guides, *xlim, color=GRID, lw=0.6, zorder=0); ax.spines['left'].set_visible(False)
def dot(ax, x, y, kind, z=3):
    if x is not None: ax.plot([x], [y], linestyle='none', zorder=z, clip_on=False, **MK[kind])
def swarm(ax, y, items, thr, step=0.3):
    """The markers of one row, first item first.  A marker that would cover one already drawn (closer than thr along x) is moved up or down within the row; that offset carries no meaning."""
    placed = []
    for x, kind in items:
        if x is None: continue
        lev = next(l for l in (0, -1, 1, -2, 2, -3, 3) if all(pl != l or abs(x - px) >= thr for px, pl in placed))
        placed.append((x, lev)); dot(ax, x, y + lev * step, kind)
def name_points(fig, ax, pts, keep_clear=(), fs=6):
    """Write a name next to each point (x, y, name), most important first, at the first of eight places where it covers no point and no other text; a name that fits nowhere is left out."""
    fig.canvas.draw(); rend = fig.canvas.get_renderer(); s = fig.dpi / 72; box = ax.get_window_extent(rend); P = [tuple(ax.transData.transform((x, y))) for x, y, _ in pts]
    taken = [(px - 3.4 * s, py - 3.4 * s, px + 3.4 * s, py + 3.4 * s) for px, py in P] + [tuple(a.get_window_extent(rend).extents) for a in keep_clear]
    hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]; n = 0
    for (x, y, name), (px, py) in zip(pts, P):
        t = ax.annotate(name, (x, y), fontsize=fs, color=INK2, zorder=4); t.set_in_layout(False); e = t.get_window_extent(rend); w, h = e.width, e.height; t.remove()
        for dx, dy, ha, va in ((5, 0, 'left', 'center'), (-5, 0, 'right', 'center'), (0, 5, 'center', 'bottom'), (0, -5, 'center', 'top'), (4, 4, 'left', 'bottom'), (4, -4, 'left', 'top'), (-4, 4, 'right', 'bottom'), (-4, -4, 'right', 'top')):
            x0 = px + dx * s - (w if ha == 'right' else w / 2 if ha == 'center' else 0); y0 = py + dy * s - (h if va == 'top' else h / 2 if va == 'center' else 0); b = (x0, y0, x0 + w, y0 + h)
            if b[0] < box.x0 + s or b[2] > box.x1 - s or b[1] < box.y0 + s or b[3] > box.y1 - s or any(hit(b, o) for o in taken): continue
            ax.annotate(name, (x, y), xytext=(dx, dy), textcoords='offset points', ha=ha, va=va, fontsize=fs, color=INK2, zorder=4).set_in_layout(False); taken.append(b); n += 1; break
    return n
def val(ax, x, y, side='left', fmt='{:.2f}', dx=5, at=None):
    if x is not None: ax.annotate(fmt.format(x), (x if at is None else at, y), xytext=(-dx if side == 'left' else dx, 0), textcoords='offset points', ha='right' if side == 'left' else 'left', va='center', fontsize=6, color=INK2, zorder=4)
def handle(kind, label):
    return Line2D([], [], linestyle='none', label=label, **MK[kind])
def floor_to(x, step):
    return math.floor(x / step + 1e-9) * step
def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    for ext in ('png', 'pdf'): fig.savefig(out / f'{name}.{ext}', facecolor='white')
    plt.close(fig); print('wrote', (out / name).as_posix() + '.png/.pdf')
def primary():
    C = J('results/controls/results.json'); AP = need(C, 'across_primary', where='controls'); assert len(AP) == 4, 'expected four primary directions'
    return C, AP
def null_note(ids):
    """The channel-level test and the within-fold permutation null of the planned predictions ids (rows of docs/revision3_results.md), as caption text."""
    M = need(J('results/revision3/master.json'), 'rows', where='revision3 master'); parts = []
    for i in ids:
        r = need(M, i, where='revision3 master rows'); cc, nc = r.get('channel_cases'), r.get('null_cases')
        t = (f"{r['prediction']} ({i}): channel median {srng(r['real_median'])}, within-fold null median {srng(r['null_median'])}, "
             f"real minus null median {srng(r['null_subtracted'])}, real over the null's 99th percentile {rng(r['real_over_p99'], '{:.2f}')}; "
             f"channel-level test {cc[0]} of {cc[1]} cases, null rule {nc[0]} of {nc[1]}") if r.get('real_median') else f"{r['prediction']} ({i}): channel-level test {r['channel_level']}"
        parts.append(t)
    return ('Channel-level tests and the within-fold permutation null (`docs/revision3_results.md`; a case is a direction, seed, level, multiplier, class or library): '
            + '; '.join(parts) + '. ')


# ---------------------------------------------------------------------------------------------------------------- figure 2
def chan_txt(t):
    """A channel-level test (a) of results/revision2_stats/results.json, as caption text."""
    a = need(t, 'a'); return f"{a['median']:+.3f} [{a['ci95'][0]:+.3f}, {a['ci95'][1]:+.3f}], {a['n_better']} of {a['n_channels']} channels better, p = {a['wilcoxon_p']:.1g}, {t['folds_positive']} of {t['n_folds']} folds positive"
def chan_sum(T, k):
    ts = [need(need(t, 'tests'), k, where='revision2_stats part5') for t in T]
    return (f"median over channels {srng([t['a']['median'] for t in ts])}, holding (median > 0, Wilcoxon p < 0.01 over channels) in {sum(bool(t['a']['holds']) for t in ts)} of 4 directions, "
            f"folds positive {', '.join(str(t['folds_positive']) for t in ts)} of {ts[0]['n_folds']}")


def chan_loss(T, k):
    """The transfer loss, whose test is equivalence, not superiority: channel medians, how often they differ from zero, and the equivalence test of revision 3."""
    ts = [need(need(t, 'tests'), k, where='revision2_stats part5') for t in T]
    eq = [bool(e['tost'].get('equivalent')) for e in need(J('results/revision3/null_generic.json'), 'equivalence', where='revision3 null') if e['pair'] == 'brain']
    return (f"median over channels {srng([t['a']['median'] for t in ts])}, different from zero (Wilcoxon p < 0.01 over channels) in {sum(t['a']['wilcoxon_p'] < 0.01 for t in ts)} of 4 directions, "
            f"equivalent to zero within ±0.03 (two one-sided tests, `docs/revision3_results.md`) in {sum(eq)} of {len(eq)}")


def fig2_main(out):
    C, AP = primary(); O = J('results/crossanimal_official/results.json'); OP = {(r['source'], r['target']): r for r in need(O, 'across_primary', where='official')}
    R2 = Path('results/revision2_stats/results.json'); has_r2 = R2.exists()
    P5 = need(J(R2), 'part5_figure2', where='revision2_stats') if has_r2 else None
    rows = [('r0_anatomical', 'No correction (matched cell types)', 'r0'), ('r1_global_gain', 'Learned map: global gain', 'learned'),
            ('r2_gain_per_unit', 'Learned map: gain per unit', 'learned'), ('r3_ridge_identity', 'Learned map: ridge', 'learned'),
            ('ridge_cf', 'Learned map: ridge, tuned on channel folds', 'learned'), ('kernel_ridge', 'Learned map: kernel ridge', 'learned'),
            ('W_diff', 'W-diff (anchored at the source)', 'wdiff'), ('S_forward', 'Reduction (S-forward), fitted on source', 'sfwd')]
    if has_r2: rows += [('S_within_target', 'Reduction fitted on the target', 'sfwd_open'), ('S_source_wiring_on_target', 'Reduction, source\'s wiring', 'sfwd_grey')]
    # the best learned map of the widened-grid study (results/learners), when that study has been run: its own row, under the learned maps of the main study
    LP = [Path(f"results/learners/pair_{r['source']}__{r['target']}.json") for r in AP]; has_l = all(p.exists() for p in LP); BEST = '__best_widened'
    LB = [need(need(need(J(p), 'sizes', where='learners'), 'x1', where='learners sizes'), 'best_learned', where='learners x1') for p in LP] if has_l else []
    if has_l: rows.insert(6, (BEST, 'Learned map: best of the widened-grid study', 'learned'))
    tag = lambda r: f"{r['source']}__{r['target']}"
    def med(j, r, k):
        if k == BEST: return need(LB[j], 'test_median', where='learners best_learned')
        if has_r2: return need(need(need(P5, tag(r)), 'rows'), k, where='part5 rows')['median']
        return need(need(r, 'medians'), k, where='controls medians')
    def ci(j, r, k):
        if k == BEST or not has_r2: return None
        return need(P5[tag(r)]['rows'], k)['ci95_channel_cluster']
    allv = [med(j, r, k) for j, r in enumerate(AP) for k, _, _ in rows] + [c[0] for j, r in enumerate(AP) for k, _, _ in rows if (c := ci(j, r, k))]
    xlim = (floor_to(min(allv) - 0.03, 0.1), 1.0)
    fig, axes = plt.subplots(1, 4, figsize=(W2, 2.55 + 0.13 * (len(rows) - 8)), sharex=True, layout='constrained'); ceil = []
    for j, (ax, r) in enumerate(zip(axes, AP)):
        o = OP[(r['source'], r['target'])]; c = need(need(o, 'noise_ceiling'), 'new'); ceil.append(c)
        rows_axis(ax, [t for _, t, _ in rows], xlim, show=j == 0, top_room=0.75)
        ax.plot([c, c], [len(rows) - 0.45, -0.85], color=INK2, lw=0.8, zorder=1)
        if j == 0: ax.annotate('trial-to-trial ceiling', (c, -0.9), xytext=(2, 0), textcoords='offset points', ha='right', va='bottom', fontsize=6, color=INK2)
        for i, (k, _, kind) in enumerate(rows):
            v = med(j, r, k); cc = ci(j, r, k)
            if cc: ax.hlines(i, *cc, color=INK2, lw=0.9, zorder=2)   # 95 % channel-cluster bootstrap interval of the median
            dot(ax, v, i, kind)
            if k in ('r0_anatomical', 'W_diff', 'S_forward', BEST, 'S_within_target', 'S_source_wiring_on_target'): val(ax, v, i, at=min(v, cc[0]) if cc else None)
        n_st = P5[tag(r)]['n_stimuli'] if has_r2 else need(r, 'n_mixtures_analysed')
        ttl(ax, 'abcd'[j], dir2(r), f"{need(r, 'n_units'):,} units, {n_st} stimuli")
        ax.set_xticks([x / 10 for x in range(int(round(xlim[0] * 10)), 11, 2)])
    fig.supxlabel('Median pattern correlation with the simulated target response, stimulus channels not used for fitting', fontsize=7, color=INK2)
    save(fig, out, 'fig2_main')
    m = lambda k: [med(j, r, k) for j, r in enumerate(AP)]
    T = [P5[tag(r)] for r in AP] if has_r2 else None
    if has_r2:
        stat = ('Horizontal bars: 95 % channel-cluster bootstrap interval of the median over stimuli (10,000 resamples of the stimulus channels with replacement; each drawn channel contributes the analysed stimuli that contain it), '
                'which respects that stimuli sharing a channel are not independent. '
                f"Reduction (S-forward), fitted on the source and run through the target's wiring: {rng(m('S_forward'))}; the same reduction fitted on the target {rng(m('S_within_target'))}; "
                f"run through the source's own wiring {rng(m('S_source_wiring_on_target'))}; no correction {rng(m('r0_anatomical'))}; W-diff {rng(m('W_diff'))}. "
                'Channel-level tests (per-channel mean of the per-stimulus difference over all stimuli containing the channel, median over the channels, Wilcoxon signed-rank over channels; '
                'bootstrap 95 % interval of that median; folds: test folds whose median difference is positive; '
                '`results/revision2_stats/results.json`, plan `docs/analysis_plan_revision2_stats.md`): '
                f"reduction minus no correction {chan_sum(T, 'reduction_minus_r0')}; reduction minus the best learned map of the main study {chan_sum(T, 'reduction_minus_best_learned')}; "
                f"reduction minus W-diff {chan_sum(T, 'reduction_minus_W_diff')}; reduction minus the same reduction through the source's wiring {chan_sum(T, 'reduction_minus_source_wiring')}; "
                f"transfer loss (fitted on the target minus fitted on the source; small is good) {chan_loss(T, 'within_target_minus_reduction')}; "
                f"W-diff minus no correction {chan_sum(T, 'W_diff_minus_r0')}; W-diff minus the best learned map {chan_sum(T, 'W_diff_minus_best_learned')}. ")
    else:
        stat = 'Horizontal bars are not drawn: the channel-level statistics (results/revision2_stats) are missing. '
    CAP['fig2_main'] = (
        '**Figure 2. Predicting one connectome\'s simulated response from the other\'s, on stimulus channels not used for fitting.** '
        'Panels a to d: the four primary directions (source → target). Each row is one predictor; the marker is the median, over the stimuli analysed, of the pattern correlation between the predicted and the simulated response of the target '
        f"({one([r['n_units'] for r in AP], '{:,}')} units). Vertical line: trial-to-trial ceiling of the target ({rng(ceil)}). " + stat +
        'The learned maps are fitted on the paired activity of the two connectomes; a global gain cannot change a correlation and sits on the no-correction value. '
        + ((f"The row \"best of the widened-grid study\" is, per direction, the learned map with the highest median on these test stimuli among those of a later planned study that use activity alone (five learners, each with its original tuning grid, "
            f"with predictions clipped to possible rates, and with a grid widened until its edge stopped helping), a choice that favours the learned maps: {rng([b['test_median'] for b in LB])}. ") if has_l else '') +
        'Sources: `results/revision2_stats/results.json` (medians, intervals, tests), `results/crossanimal_official/results.json` (ceilings)' + (', `results/learners/pair_*.json` (the widened-grid row)' if has_l else '') + '.')


# ---------------------------------------------------------------------------------------------------------------- figure 3
def fig3_controls(out):
    C, AP = primary()
    top = [('r0_anatomical', 'No correction', 'r0'), ('W_diff', 'W-diff, wiring of the target', 'wdiff'), ('K1c_target_other_side', 'W-diff, target\'s other side', 'wdiff_open'),
           ('K1a_source_other_side', 'W-diff, source\'s other side', 'wdiff_open'), ('K1b_restricted_permutation', 'W-diff, permuted wiring', 'wdiff_open'),
           ('W_forward', 'Forward model, wiring of the target', 'wfwd'), ('K2_forward_source_wiring', 'Forward model, wiring of the source', 'wfwd_open')]
    bot = ['All units: no correction', 'All units: best learned map', 'All units: W-diff', 'No direct input: no correction', 'No direct input: best learned map', 'No direct input: W-diff']
    K4 = [need(r, 'K4_units_without_direct_input') for r in AP]; assert all(need(k, 'testable') for k in K4), 'K4 not testable: figure 3 needs a different lower row'
    def bvals(r, k):
        b_all = r['comparisons']['K0_W_diff_vs_best_learned']['best_learned']; b_k4 = k['W_diff_vs_best_learned']['best_learned']
        return [(r['medians']['r0_anatomical'], 'r0'), (r['medians'][b_all], 'learned'), (r['medians']['W_diff'], 'wdiff'),
                (k['medians']['r0_anatomical'], 'r0'), (k['medians'][b_k4], 'learned'), (k['medians']['W_diff'], 'wdiff')]
    allv = [r['medians'][k] for r in AP for k, _, _ in top] + [v for r, k in zip(AP, K4) for v, _ in bvals(r, k)]; xlim = (floor_to(min(allv) - 0.04, 0.1), 1.0)
    fig, axes = plt.subplots(2, 4, figsize=(W2, 4.3), sharex=True, layout='constrained', gridspec_kw=dict(height_ratios=[7, 6.4]))
    for j, r in enumerate(AP):
        ax = axes[0, j]; rows_axis(ax, [t for _, t, _ in top], xlim, show=j == 0)
        for i, (k, _, kind) in enumerate(top):
            v = need(r['medians'], k, where='controls medians'); dot(ax, v, i, kind); val(ax, v, i, side='left' if v > xlim[0] + 0.14 else 'right')
        ttl(ax, 'a' if j == 0 else '', dir2(r)); ax.tick_params(bottom=False)
        ax = axes[1, j]; k = K4[j]; rows_axis(ax, bot, xlim, show=j == 0); ax.axhline(2.5, color=AXIS, lw=0.6)
        for i, (v, kind) in enumerate(bvals(r, k)): dot(ax, v, i, kind); val(ax, v, i, side='left' if v > xlim[0] + 0.14 else 'right')
        ttl(ax, 'b' if j == 0 else '', '', f"no direct input:\n{k['n_units']:,} of {r['n_units']:,} units")
    fig.supxlabel('Median pattern correlation with the simulated target response, stimulus channels not used for fitting', fontsize=7, color=INK2)
    save(fig, out, 'fig3_controls')
    cmp_ = lambda key: [r['comparisons'][key] for r in AP]; m = lambda k: [r['medians'][k] for r in AP]; hold = lambda key: sum(c['holds'] for c in cmp_(key))
    CAP['fig3_controls'] = (
        '**Figure 3. What the gain depends on.** Columns: the four primary directions; markers are medians over stimuli of the pattern correlation with the simulated target response, on stimulus channels not used for fitting. '
        '**a** The same wiring model given different wiring. Filled circle: W-diff with the wiring of the target '
        f"({rng(m('W_diff'))}). Open circles: W-diff given the other side of the target (reported without a prediction; {rng(m('K1c_target_other_side'))}), the other side of the source ({rng(m('K1a_source_other_side'))}) "
        f"and a restricted permutation of the wiring difference ({rng(m('K1b_restricted_permutation'))}). Diamonds: the forward model with the wiring of the target ({rng(m('W_forward'))}) and of the source ({rng(m('K2_forward_source_wiring'))}). "
        f"Planned tests over channel sets ({one([r['n_channel_sets'] for r in AP], '{}')} sets): the true target beats the source\'s other side in {hold('K1a_true_vs_source_other_side')} of 4 directions and the permutation in {hold('K1b_true_vs_restricted_permutation')} of 4; "
        f"the forward model with the target\'s wiring beats the one with the source\'s in {hold('K2_forward_target_vs_source_wiring')} of 4. "
        '**b** All analysed units against the units with no direct input from any stimulated group '
        f"({one([k['n_units'] for k in K4], '{:,}')} of {one([r['n_units'] for r in AP], '{:,}')} units). On those units W-diff scores {rng([k['medians']['W_diff'] for k in K4])} against {rng([k['medians']['r0_anatomical'] for k in K4])} with no correction; "
        f"it beats no correction in {sum(k['W_diff_vs_r0']['holds'] for k in K4)} of 4 directions and the best learned map in {sum(k['W_diff_vs_best_learned']['holds'] for k in K4)} of 4 "
        f"(over {one([k['W_diff_vs_r0']['n_sets'] for k in K4], '{}')} channel sets against no correction and {one([k['W_diff_vs_best_learned']['n_sets'] for k in K4], '{}')} against the best learned map). The best learned map is chosen per direction and per set of units. Units two synapses from the stimulated neurons are not excluded. "
        + null_note(['M7a', 'M7b', 'M12']) + 'The same controls for the reduction: Supplementary note 2. '
        'Sources: `results/controls/results.json`, `results/revision3/master.json`.')


# ---------------------------------------------------------------------------------------------------------------- figure 4
CLASSES = [('het', 'Heterogeneous cell types,\nsame draw in both'), ('het_indep', 'Heterogeneous cell types,\nindependent draws'), ('cond', 'Conductance-based synapses'), ('rate', 'Rate network')]
METRICS = [('M0_pearson_rate', 'Pearson, rates (main metric)'), ('M1_pearson_log_rate', 'Pearson, log(1 + rate)'), ('M2_spearman', 'Spearman rank'),
           ('M3a_pearson_without_20_loudest', 'Pearson, without the\n20 loudest units'), ('M3b_pearson_without_100_loudest', 'Pearson, without the\n100 loudest units')]
MULTS = ('0.5', '0.7', '0.85', '1', '1.2', '1.4', '2.0')
def fig5_robustness(out):
    C, AP = primary(); O = J('results/crossanimal_official/results.json'); S = J('results/modelclass_summary.json'); rl = Path('results/replib/summary.json'); has_rl = rl.exists()
    fig = plt.figure(figsize=(W2, 8.9 if has_rl else 6.6), layout='constrained')
    gs = fig.add_gridspec(3 if has_rl else 2, 2, height_ratios=[1, 1.45, 0.95] if has_rl else [1, 1.45], width_ratios=[1, 1])
    # a: neuron-model classes
    ax = fig.add_subplot(gs[0, 0]); per = [('Leaky integrate-and-fire\n(main study)', need(O, 'across_primary'))]
    for c, t in CLASSES:
        need(need(S, 'classes'), c, where='modelclass_summary'); per.append((t, need(J(f'results/modelclass_{c}/results.json'), 'across_primary')))
    xa = [r['new_channels'][k]['median'] for _, rs in per for r in rs for k in ('r0_anatomical', 'W_diff')]; xlim = (floor_to(min(xa) - 0.04, 0.1), 1.0)
    rows_axis(ax, [t for t, _ in per], xlim)
    for i, (_, rs) in enumerate(per):
        assert len(rs) == 4
        for r, dy in zip(rs, OFF4):
            dot(ax, r['new_channels']['r0_anatomical']['median'], i + dy, 'r0'); dot(ax, r['new_channels']['W_diff']['median'], i + dy, 'wdiff')
    ttl(ax, 'a', 'Neuron-model classes'); ax.set_xlabel('Median pattern correlation, unseen channels')
    ax.legend(handles=[handle('r0', 'no correction'), handle('wdiff', 'W-diff')], loc='upper left', bbox_to_anchor=(0.0, -0.2), ncol=1, handletextpad=0.3, borderaxespad=0)
    cls_w = {c: [r['new_channels']['W_diff']['median'] for r in rs] for (c, _), (_, rs) in zip([('main', '')] + CLASSES, per)}
    cls_r = {c: [r['new_channels']['r0_anatomical']['median'] for r in rs] for (c, _), (_, rs) in zip([('main', '')] + CLASSES, per)}
    cls_n = {c: [r['n_mixtures_analysed'] for r in rs] for (c, _), (_, rs) in zip([('main', '')] + CLASSES, per)}
    mc = {k: sum(bool(v) for c, _ in CLASSES for v in need(S['classes'][c], k).values()) for k in ('MC1', 'MC2')}
    # b: metrics
    ax = fig.add_subplot(gs[0, 1]); P = [need(J(f"results/metrics/pair_{r['source']}__{r['target']}.json"), 'metrics') for r in AP]
    d0 = {m: [need(need(p, m, where='metrics'), 'W_diff_vs_r0')['median_difference'] for p in P] for m, _ in METRICS}; d1 = {m: [p[m]['W_diff_vs_best_learned']['median_difference'] for p in P] for m, _ in METRICS}
    assert all(p[m]['higher_is_better'] for p in P for m, _ in METRICS)
    allv = [v for d in (d0, d1) for vs in d.values() for v in vs]; xlim = (floor_to(min(allv + [0]) - 0.03, 0.1), math.ceil((max(allv) + 0.03) * 10) / 10)
    rows_axis(ax, [t for _, t in METRICS], xlim, guides=[i + s for i in range(len(METRICS)) for s in (-0.2, 0.2)]); ax.axvline(0, color=INK2, lw=0.8, zorder=1); thr = 0.06 * (xlim[1] - xlim[0])
    for i, (m, _) in enumerate(METRICS):                   # two lines per score: against no correction above, against the best learned map below
        swarm(ax, i - 0.2, [(v, 'd_r0') for v in d0[m]], thr, step=0.12); swarm(ax, i + 0.2, [(v, 'd_learned') for v in d1[m]], thr, step=0.12)
    ttl(ax, 'b', 'Other ways of scoring a prediction'); ax.set_xlabel('Median difference in score, unseen channels')
    hb = [handle('d_r0', 'W-diff minus no correction'), handle('d_learned', 'W-diff minus best learned map')]
    ax.legend(handles=hb, loc='upper left', bbox_to_anchor=(0.0, -0.2), ncol=1, handletextpad=0.3, borderaxespad=0)
    # c: weight scale
    K = J('results/calib/summary.json'); SM, REF, GT = need(K, 'summary', 'reference', 'guard_trips', where='calib summary'); n_lib = len(need(J('results/crossanimal_official/library.json'), 'mixtures'))
    sub = gs[1, :].subgridspec(3, 1, height_ratios=[1, 1, 0.62], hspace=0.08)
    a1 = fig.add_subplot(sub[0]); a2 = fig.add_subplot(sub[1], sharex=a1); a3 = fig.add_subplot(sub[2], sharex=a1); xs = {m: i for i, m in enumerate(MULTS)}; dx = 0.16
    for ax, key, k_in, k_no, yl in ((a1, 'gain_vs_r0', 'd_r0', 'd_r0_open', 'W-diff minus\nno correction'), (a2, 'gain_vs_learned', 'd_learned', 'd_learned_open', 'W-diff minus\nbest learned map')):
        ys = [0.0]
        for m in MULTS:
            if m == '1':
                for v in need(REF, key): ax.plot([xs[m]], [v], linestyle='none', zorder=3, **MK[k_in]); ys.append(v)
                continue
            for reading, kind, off in (('informed', k_in, -dx), ('nominal', k_no, dx)):
                row = need(need(SM, reading), m, where=f'calib {reading}')
                if row is None: continue
                for v in need(row, key): ax.plot([xs[m] + off], [v], linestyle='none', zorder=3, **MK[kind]); ys.append(v)
            if SM['informed'][m] is None and SM['nominal'][m] is None:
                ax.annotate('no stimulus set\ncould be analysed', (xs[m], 0.5), xycoords=('data', 'axes fraction'), ha='center', va='center', fontsize=6, color=INK2)
        ax.axhline(0, color=INK2, lw=0.8, zorder=1); ax.set_ylabel(yl); ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
        top = math.ceil((max(ys) + 0.02) * 10) / 10; ax.set_ylim(min(-0.05, floor_to(min(ys) - 0.02, 0.05)), top); ax.set_yticks([t / 10 for t in range(0, int(round(top * 10)) + 1)])
        ax.tick_params(labelbottom=False, bottom=False); ax.spines['bottom'].set_visible(False)
    ttl(a1, 'c', 'Weight scale of the male connectome')
    a1.legend(handles=[Line2D([], [], linestyle='none', marker='o', ms=5, mfc=INK2, mec='white', mew=0.7, label='wiring model told the scale in use'),
                       Line2D([], [], linestyle='none', marker='o', ms=4.2, mfc='white', mec=INK2, mew=1.2, label='not told (uses the calibrated scale)')],
              loc='lower right', bbox_to_anchor=(1.0, 1.0), ncol=2, columnspacing=1.2, handletextpad=0.3, borderaxespad=0.2)
    bw = 0.2
    for m in MULTS:
        g = need(GT, m, where='calib guard_trips'); assert len(g) == 2
        for v, off in zip(g, (-bw / 2 - 0.015, bw / 2 + 0.015)):
            a3.bar(xs[m] + off, v, width=bw, color=GREY, zorder=2); a3.annotate(str(v), (xs[m] + off, v), xytext=(0, 1.5), textcoords='offset points', ha='center', va='bottom', fontsize=5.5, color=INK2)
    a3.set_ylim(0, n_lib * 1.22); a3.set_yticks([0, n_lib]); a3.set_ylabel(f'Guard trips\n(of {n_lib})'); a3.set_xticks(range(len(MULTS)))
    a3.set_xticklabels([m + ('\n(main study)' if m == '1' else '') for m in MULTS]); a3.set_xlabel('Multiplier of the calibrated weight scale (bars: left, right side of the male connectome)'); a3.set_xlim(-0.6, len(MULTS) - 0.4)
    # d: further stimulus libraries, when that study has been run
    cap_d = ''
    if has_rl:
        R = J(rl); SR, ORI = need(R, 'summary', 'original', where='replib summary'); libs = [('original', ORI)] + [(s, SR[s]) for s in SR]
        subd = gs[2, :].subgridspec(2, 1, hspace=0.08); e1 = fig.add_subplot(subd[0]); e2 = fig.add_subplot(subd[1], sharex=e1); offs = (-0.18, -0.06, 0.06, 0.18)   # laid out like panel c: one column per library
        for ax, key, kind, yl in ((e1, 'gain_vs_r0', 'd_r0', 'W-diff minus\nno correction'), (e2, 'gain_vs_learned', 'd_learned', 'W-diff minus\nbest learned map')):
            yv = [0.0]
            for i, (s, x) in enumerate(libs):
                if x is None: ax.annotate('not analysed', (i, 0.5), xycoords=('data', 'axes fraction'), ha='center', va='center', fontsize=6, color=INK2); continue
                vs = need(x, key, where=f'replib {s}'); assert len(vs) == 4
                for v, off in zip(vs, offs): ax.plot([i + off], [v], linestyle='none', zorder=3, **MK[kind]); yv.append(v)
            ax.axhline(0, color=INK2, lw=0.8, zorder=1); ax.set_ylabel(yl); ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
            ytop = math.ceil((max(yv) + 0.02) * 10) / 10; ax.set_ylim(min(-0.05, floor_to(min(yv) - 0.02, 0.05)), ytop); ax.set_yticks([t / 10 for t in range(0, int(round(ytop * 10)) + 1)])
        e1.tick_params(labelbottom=False, bottom=False); e1.spines['bottom'].set_visible(False); ttl(e1, 'd', 'Further stimulus libraries')
        e2.set_xticks(range(len(libs))); e2.set_xticklabels([('original\n(main study)' if s == 'original' else f'seed\n{s}') for s, _ in libs]); e2.set_xlim(-0.6, len(libs) - 0.4)
        e2.set_xlabel('Stimulus library (same channels; other folds, mixtures and rates)')
        done = [(s, x) for s, x in libs[1:] if x is not None]
        cap_d = (f" **d** The main analysis repeated on {len(libs) - 1} further stimulus libraries drawn with other seeds (same channels, other folds, mixtures and rates; {len(done)} analysed), next to the original library. "
                 'Top: W-diff minus no correction; bottom: W-diff minus the best learned map of the main study\'s set; medians over channel sets. '
                 f"W-diff minus no correction {srng([v for _, x in done for v in x['gain_vs_r0']])}, holding in all four directions in {sum(x['holds_vs_r0'] == 4 for _, x in done)} of {len(done)} libraries; "
                 f"W-diff minus the best learned map {srng([v for _, x in done for v in x['gain_vs_learned']])}, holding in all four in {sum(x['holds_vs_learned'] == 4 for _, x in done)} of {len(done)}. Source: `results/replib/summary.json`.") if done else ''
    save(fig, out, 'fig5_robustness')
    an = lambda r: [m for m in MULTS if m != '1' and SM[r][m] is not None]; g_all = lambda r, key: [v for m in an(r) for v in SM[r][m][key]]; full = lambda r, key: [m for m in an(r) if SM[r][m][key] == 4]
    CAP['fig5_robustness'] = (
        '**Figure 5. Robustness of the main result.** In every panel one marker is one primary direction. '
        f"**a** Three other classes of neuron model, one of them under two parameter schemes (four variants), each simulated with its own stimulus library ({one([n for c, _ in CLASSES for n in cls_n[c]], '{}')} stimuli analysed), next to the main study. Median pattern correlation on unseen channels: "
        f"no correction {rng([v for c, _ in CLASSES for v in cls_r[c]])} and W-diff {rng([v for c, _ in CLASSES for v in cls_w[c]])} across the four variants (main study {rng(cls_r['main'])} and {rng(cls_w['main'])}). "
        f"The planned criteria MC1 and MC2 of the model-class study hold in {mc['MC1']} and {mc['MC2']} of {4 * len(CLASSES)} class-by-direction cases. "
        '**b** The same predictions scored in other ways; the value is the median over stimuli of the difference in score, positive when W-diff is better (upper line of each pair: against no correction; lower line: against the best learned map; a marker that would cover another is moved up or down). '
        + ' '.join(f"{t.replace(chr(10), ' ')}: against no correction {srng(d0[m])}, against the best learned map {srng(d1[m])}." for m, t in METRICS) +
        ' The median absolute log error of that study is on another scale and is not drawn; see `docs/metrics_results.md`. '
        f"**c** The male connectome simulated with its calibrated weight scale multiplied by the factor shown ({one([s for m in an('informed') for s in SM['informed'][m]['stimuli']], '{}')} stimuli analysed per direction). "
        'Top and middle: W-diff minus no correction and minus the best learned map, medians over channel sets; filled markers, the wiring model is given the scale in use; open markers, it uses the calibrated scale. '
        f"Given the scale: minus no correction {srng(g_all('informed', 'gain_vs_r0'))}, holding in all four directions at {', '.join(full('informed', 'holds_vs_r0'))}; minus the best learned map {srng(g_all('informed', 'gain_vs_learned'))}, holding in all four at {', '.join(full('informed', 'holds_vs_learned'))}. "
        f"Not given it: minus no correction {srng(g_all('nominal', 'gain_vs_r0'))}, all four at {', '.join(full('nominal', 'holds_vs_r0'))}; minus the best learned map {srng(g_all('nominal', 'gain_vs_learned'))}, all four at {', '.join(full('nominal', 'holds_vs_learned'))}. "
        f"Bottom: stimuli of the male connectome that tripped the ignition guard, left and right side, of {n_lib}; at {', '.join(m for m in MULTS if m != '1' and SM['informed'][m] is None)} too few stimuli remained to test and the channel-set analysis did not run. "
        'Planned predictions C1 and C2: ' + ('held' if K['C1_holds'] else 'did not hold') + ' and ' + ('held' if K['C2_holds'] else 'did not hold') + '.' + cap_d +
        ' ' + null_note(['M22', 'M21a', 'M21b', 'M23a', 'M23b']) +
        'Sources: `results/crossanimal_official/results.json`, `results/modelclass_*/results.json`, `results/modelclass_summary.json`, `results/metrics/pair_*.json`, `results/calib/summary.json`, `results/revision3/master.json`.')


# ---------------------------------------------------------------------------------------------------------------- figure 5
def fig6_reconstruction(out):
    RC = J('results/recon/results.json'); SD = J('results/syndet/results.json'); rs = need(RC, 'sides', where='recon'); pr, se = need(SD, 'primary', 'secondary', where='syndet')
    fig = plt.figure(figsize=(W2, 4.5), layout='constrained'); gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.75])
    tops = [('a', 'Proofreading stage', 'FlyWire v630 against v783', [(s['side'], s['medians']['recon'], s['medians']['animal'], s['medians']['ceiling'], s['n_stimuli'], s['n_units']) for s in rs]),
            ('b', 'Synapse detector, calibrated', 'Princeton against Buhmann synapses', [(s['side'], s['medians']['detector'], s['medians']['connectome'], s['medians']['ceiling'], s['n_stimuli'], s['n_units']) for s in need(pr, 'sides')]),
            ('c', 'Synapse detector, uncalibrated', 'Princeton against Buhmann synapses', [(s['side'], s['medians']['detector'], s['medians']['connectome'], s['medians']['ceiling'], s['n_stimuli'], s['n_units']) for s in need(se, 'sides')])]
    xlim = (floor_to(min(v for _, _, _, t in tops for row in t for v in row[1:3]) - 0.05, 0.1), 1.0); axs = []
    for j, (letter, title, sub, t) in enumerate(tops):
        ax = fig.add_subplot(gs[0, j], sharex=axs[0] if axs else None); axs.append(ax); rows_axis(ax, [f'{side} side' for side, *_ in t], xlim, show=j == 0)
        for i, (side, same, other, c, n, u) in enumerate(t):
            ax.plot([c, c], [i - 0.28, i + 0.28], color=INK2, lw=0.8, zorder=1); dot(ax, other, i, 'other'); dot(ax, same, i, 'same')
            close = abs(same - other) < 0.12; val(ax, min(same, other), i, side='left'); val(ax, max(same, other), i, side='right' if close else 'left')
        ttl(ax, letter, title, sub)
    axs[1].set_xlabel('Median pattern correlation with FlyWire (v783, Buhmann synapses), same stimuli, matched cell types, no correction')
    fig.legend(handles=[handle('same', 'same neurons, other reconstruction'), handle('other', 'male CNS (another connectome)'), Line2D([], [], color=INK2, lw=0.8, marker='|', ms=7, linestyle='none', label='trial-to-trial ceiling')],
               loc='outside upper center', ncol=3, columnspacing=1.6, handletextpad=0.3)
    order = [dirlab(r) for r in primary()[1]]; srt = lambda rr: sorted(rr, key=lambda r: order.index(dirlab(r)))        # directions in the order of figure 2
    bots = [('d', 'Main study (Buhmann synapses)', srt(need(SD, 'D4_buhmann'))), ('e', 'Princeton synapses, calibrated', srt(need(pr, 'D4'))), ('f', 'Princeton synapses, uncalibrated', srt(need(se, 'D4')))]
    kinds = [('W_diff', 'wdiff'), ('r0_anatomical', 'r0'), (None, 'learned'), ('S_forward', 'sfwd')]
    getv = lambda r, k: r['medians'][k if k else r['W_diff_vs_best_learned']['best_learned']]
    xb = (floor_to(min(getv(r, k) for _, _, rr in bots for r in rr for k, _ in kinds) - 0.04, 0.1), 1.0); bx = []
    for j, (letter, title, rr) in enumerate(bots):
        assert len(rr) == 4; ax = fig.add_subplot(gs[1, j], sharex=bx[0] if bx else None); bx.append(ax); rows_axis(ax, [dirlab(r) for r in rr], xb, show=j == 0)
        for i, r in enumerate(rr): swarm(ax, i, [(getv(r, k), kind) for k, kind in kinds], 0.05 * (xb[1] - xb[0]))
        ttl(ax, letter, title, f"W-diff beats best learned map: {sum(r['W_diff_vs_best_learned']['holds'] for r in rr)} of 4")
    bx[1].set_xlabel('Median pattern correlation with the simulated target response, unseen channels')
    fig.legend(handles=[handle('r0', 'no correction'), handle('learned', 'best learned map'), handle('wdiff', 'W-diff'), handle('sfwd', 'reduction (S-forward)')], loc='outside lower center', ncol=4, columnspacing=1.6, handletextpad=0.3)
    save(fig, out, 'fig6_reconstruction')
    md = lambda blk, k: [s['medians'][k] for s in blk['sides']]; d4 = lambda rr, k: [getv(r, k) for r in rr]
    hold4 = lambda rr, key: sum(r[key]['holds'] for r in rr)
    CAP['fig6_reconstruction'] = (
        '**Figure 6. How much of the difference between the two connectomes could be reconstruction.** '
        'Top row: median over stimuli of the pattern correlation, with matched cell types and no correction, between the FlyWire model (v783, Buhmann synapses) and another build, on the left and the right side. '
        'Filled circle: the same neurons reconstructed differently. Open square: the male CNS on the same units and stimuli. Tick: trial-to-trial ceiling. '
        f"**a** FlyWire v630 against v783 (proofreading stage): {rng(md(RC, 'recon'))} against {rng(md(RC, 'animal'))} for the male CNS; ceiling {rng(md(RC, 'ceiling'))}; per side, {one([s['n_stimuli'] for s in rs], '{}')} stimuli, {one([s['n_channel_sets'] for s in rs], '{}')} channel sets, {one([s['n_units'] for s in rs], '{:,}')} units. "
        f"Planned prediction R1 (reconstruction pair closer than connectome pair): {'held' if RC['R1_holds'] else 'did not hold'}. "
        f"**b** Princeton against Buhmann synapses on the FlyWire neurons, the Princeton build given the weight calibration: {rng(md(pr, 'detector'))} against {rng(md(pr, 'connectome'))}; D1 {'held' if pr['D1_holds'] else 'did not hold'}; "
        f"share of the between-connectome shortfall {rng([s['D2_share_of_shortfall']['median'] for s in pr['sides']])}. "
        f"**c** The same without the calibration (secondary analysis): {rng(md(se, 'detector'))} against {rng(md(se, 'connectome'))}; D1 {'held' if se['D1_holds'] else 'did not hold'}. "
        'Bottom row: the main analysis (as in Figure 2) for the four primary directions, with the best learned map of each direction; a marker that would cover another is moved up or down within its row. '
        f"**d** Buhmann synapses on the FlyWire side (the main study): W-diff {rng(d4(SD['D4_buhmann'], 'W_diff'))}, no correction {rng(d4(SD['D4_buhmann'], 'r0_anatomical'))}, best learned map {rng(d4(SD['D4_buhmann'], None))}; "
        f"W-diff beats the best learned map in {hold4(SD['D4_buhmann'], 'W_diff_vs_best_learned')} of 4 directions ({one([r['n_mixtures_analysed'] for r in SD['D4_buhmann']], '{}')} stimuli). "
        f"**e** Princeton synapses, calibrated: W-diff {rng(d4(pr['D4'], 'W_diff'))}, no correction {rng(d4(pr['D4'], 'r0_anatomical'))}, best learned map {rng(d4(pr['D4'], None))}; W-diff beats no correction in {hold4(pr['D4'], 'W_diff_vs_r0')} of 4 directions and the best learned map in {hold4(pr['D4'], 'W_diff_vs_best_learned')} of 4 (D4 {'held' if pr['D4_holds'] else 'did not hold'}; {one([r['n_mixtures_analysed'] for r in pr['D4']], '{}')} stimuli). "
        f"**f** Princeton synapses and the male CNS calibrated to them, no calibration of the Princeton build: W-diff {rng(d4(se['D4'], 'W_diff'))}, no correction {rng(d4(se['D4'], 'r0_anatomical'))}, best learned map {rng(d4(se['D4'], None))}; beats no correction in {hold4(se['D4'], 'W_diff_vs_r0')} of 4 and the best learned map in {hold4(se['D4'], 'W_diff_vs_best_learned')} of 4 "
        f"(D4 {'held' if se['D4_holds'] else 'did not hold'}; {one([r['n_mixtures_analysed'] for r in se['D4']], '{}')} stimuli analysed after guard trips). Tests in panels a to f are over channel sets, as planned. "
        + null_note(['M16', 'M17', 'M18', 'M19']) +
        "Sources: `results/recon/results.json`, `results/syndet/results.json`, `results/revision3/master.json`; `results/controls/results.json` for the order of the directions only.")


# ---------------------------------------------------------------------------------------------------------------- figure 6
PAIRS = [('flywire__male', 'FlyWire and male CNS'), ('flywire__banc', 'FlyWire and BANC'), ('male__banc', 'male CNS and BANC')]
def fig8_limits(out):
    fig = plt.figure(figsize=(W2, 6.0), layout='constrained'); gs = fig.add_gridspec(4, 2, width_ratios=[1.0, 1.05], height_ratios=[1, 1, 1, 0.8])
    data = []; within = {}
    for p, t in PAIRS:
        C_ = J(f'results/threeanimal2_sensory/results_{p}.json'); O_ = J(f'results/threeanimal2/results_{p}.json'); rows = []
        for r, o in zip(need(C_, 'across_primary'), need(O_, 'across_primary')):
            assert (r['source'], r['target']) == (o['source'], o['target']); nc, no = r['new_channels'], o['new_channels']; b = nc['W_diff_vs_best_learned']['best_learned']
            rows.append(dict(lab=dirlab(r), r0=nc['r0_anatomical']['median'], learned=nc[b]['median'], w=nc['W_diff']['median'], w_plan=no['W_diff']['median'], n=r['n_mixtures_analysed'], gain_l=nc['W_diff_vs_best_learned']['median_gain']))
        for r in need(C_, 'within_animal'): within.setdefault(r['source'].rsplit('_', 1)[0], []).append(r['new_channels']['r0_anatomical']['median'])
        data.append((p, t, rows, need(C_, 'n_channels'), need(C_, 'n_stimuli')))
    xlim = (floor_to(min(v for *_, rows, _, _ in data for r in rows for v in (r['r0'], r['learned'], r['w'], r['w_plan'])) - 0.04, 0.1), 1.0); axs = []
    for i, (p, t, rows, nch, nst) in enumerate(data):
        ax = fig.add_subplot(gs[i, 0], sharex=axs[0] if axs else None); axs.append(ax); rows_axis(ax, [r['lab'] for r in rows], xlim)
        for y, r in enumerate(rows): swarm(ax, y, [(r['w'], 'wdiff'), (r['w_plan'], 'wdiff_open'), (r['learned'], 'learned'), (r['r0'], 'r0')], 0.05 * (xlim[1] - xlim[0]), step=0.36)
        ttl(ax, 'a' if i == 0 else '', t, f'{nch} channels, {nst} stimuli' if i == 0 else None); ax.tick_params(labelbottom=False, bottom=False); ax.spines['bottom'].set_visible(False)
    ax = fig.add_subplot(gs[3, 0], sharex=axs[0]); order = [b for b in ('flywire', 'male', 'banc') if b in within]; rows_axis(ax, [f'{NAME[b]}' + (' CNS' if b == 'male' else '') for b in order], xlim)
    for y, b in enumerate(order):
        vs = sorted(within[b]); offs = [(k - (len(vs) - 1) / 2) * 0.16 for k in range(len(vs))]
        for v, dy in zip(vs, offs): dot(ax, v, y + dy, 'r0')
    ttl(ax, 'b', 'Left against right side, same connectome', 'no correction; from the same analyses'); ax.set_xlabel('Median pattern correlation, unseen channels')
    fig.legend(handles=[handle('r0', 'no correction'), handle('learned', 'best learned map'), handle('wdiff', 'W-diff, sensory groups corrected (post hoc)'), handle('wdiff_open', 'W-diff, as planned')],
               loc='outside lower left', ncol=2, columnspacing=1.4, handletextpad=0.3)
    # c: the model against recorded auditory activity by neuropil
    PA = J('results/pacheco/results.json'); T, tests, verd, model = need(PA, 'table', 'tests', 'verdicts', 'model', where='pacheco'); ax = fig.add_subplot(gs[:, 1])
    xs = [need(t, 'model_where') for t in T]; ys = [need(t, 'regions') for t in T]; assert min(ys) > 0 and min(xs) >= 0
    ax.set_xscale('symlog', linthresh=1.0, linscale=0.5); ax.set_yscale('log'); ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.plot(xs, ys, linestyle='none', marker='o', ms=5.2, mfc=BLUE, mec='white', mew=0.7, zorder=3, clip_on=False)
    pmax = math.ceil(math.log10(max(xs))); ax.set_xticks([0] + [10 ** k for k in range(1, pmax + 1, 2)]); ax.set_xlim(-0.6, 10 ** pmax * 2); ax.minorticks_off()
    band = 0.15; ytop = 1.6 * max(ys); ax.set_ylim(10 ** ((math.log10(min(ys)) - 0.08 - band * math.log10(ytop)) / (1 - band)), ytop)    # the lowest part of the panel is kept free of points, for the statistics
    ax.set_xlabel('Model: synaptic weight in the neuropil\non neurons firing at 1 Hz or more'); ax.set_ylabel('Recorded: auditory regions of interest in the neuropil, all flies')
    P1, raw = need(tests, 'P1', 'raw_spearman_where'); ttl(ax, 'c', 'Model against recorded auditory activity', f"{len(T)} neuropils; {sum(x == 0 for x in xs)} with no model activity are drawn at 0")
    st = ax.annotate(f"Spearman {raw['r']:+.3f}; controlling for neuropil size {P1['r']:+.3f}\n(one-sided p = {P1['p_one_sided']:.3f}; planned test {'held' if verd['P1'] else 'did not hold'})",
                     (0.98, 0.02), xycoords='axes fraction', ha='right', va='bottom', fontsize=6.5, color=INK, linespacing=1.4); st.set_in_layout(False)
    n_named = name_points(fig, ax, sorted(((t['model_where'], t['regions'], t['neuropil'].replace('_', ' ')) for t in T), key=lambda p: -p[1]), keep_clear=[st])
    save(fig, out, 'fig8_limits')
    cap_pairs = ' '.join(f"{t}: no correction {rng([r['r0'] for r in rows])}, best learned map {rng([r['learned'] for r in rows])}, W-diff {rng([r['w'] for r in rows])} (as planned {rng([r['w_plan'] for r in rows])}); "
                         f"W-diff minus the best learned map {srng([r['gain_l'] for r in rows])} (median over stimuli)." for _, t, rows, _, _ in data)
    S3 = J('results/threeanimal2_sensory/summary.json'); t12 = lambda p, k: sum(bool(v) for v in need(need(S3, 'pairs')[p], k).values())
    CAP['fig8_limits'] = (
        '**Figure 8. Limits: a third connectome, and the model against recorded activity.** '
        f"**a** The analysis of Figure 2 for each pair among FlyWire, the male CNS and BANC, on the {data[0][3]} channels usable in all three ({data[0][4]} stimuli), with transmitter signs harmonised by cell type. "
        'One row per primary direction; markers are medians over stimuli of the pattern correlation on unseen channels. Filled blue circle: W-diff after a correction of the grouping of sensory neurons, made after the planned result had been seen (post hoc); open blue circle: W-diff as planned. A marker that would cover another is moved up or down within its row. '
        + cap_pairs + ' '
        + ' '.join(f"{t}: W-diff beats no correction in {t12(p, 'T1_corrected')} of 4 directions and the best learned map in {t12(p, 'T2_corrected')} of 4 (as planned: {t12(p, 'T1_original')} and {t12(p, 'T2_original')})." for p, t in PAIRS)
        + ' The planned verdict (not shown in a second pair of connectomes) stands. '
        '**b** Agreement between the two sides of one connectome with no correction, from the same analyses (one marker per direction and pair analysis): '
        + ', '.join(f"{NAME[b]} {rng(within[b])}" for b in order) + '. '
        f"**c** Sound-like stimulation of Johnston\'s-organ neurons in the FlyWire model against auditory responses recorded by Pacheco et al. (2021), for {len(T)} neuropils. Each marker is a neuropil; {sum(x == 0 for x in xs)} neuropils with no model activity are drawn at zero on a symmetric-log axis; {n_named} are named, where the name fits. "
        f"The model\'s response stays within {model['flywire_neurons_active']:,} of {model['flywire_neurons']:,} neurons. The planned test P1, a partial Spearman correlation controlling for log neuropil size, is {P1['r']:+.3f} (one-sided p = {P1['p_one_sided']:.3f}, n = {P1['n']}) "
        f"and {'held' if verd['P1'] else 'did not hold'} at the threshold fixed in `docs/analysis_plan_pacheco.md`; the uncontrolled Spearman correlation, not a planned test, is {raw['r']:+.3f}. "
        'Sources: `results/threeanimal2_sensory/results_*.json`, `results/threeanimal2/results_*.json`, `results/threeanimal2_sensory/summary.json`, `results/pacheco/results.json`.')


# ---------------------------------------------------------------------------------------------------------------- figure 7
REPL_KINDS = [('r0', 'r0', 'no correction'), ('learned', 'learned', 'best learned map'), ('src', 'sfwd_grey', "reduction, source's wiring"),
              ('W_diff', 'wdiff', 'W-diff'), ('within', 'sfwd_open', 'reduction fitted on the target'), ('S_forward', 'sfwd', "reduction, target's wiring")]
def dlab(d):
    """'flywire_left__banc_left' -> 'FlyWire left → BANC left'."""
    a, b = d.split('__'); return f'{lab(a)} → {lab(b)}'
def fig7_replication(out):
    C, AP = primary(); O = J('results/crossanimal_official/results.json'); OP = {(r['source'], r['target']): r for r in need(O, 'across_primary', where='official')}
    P5 = need(J('results/revision2_stats/results.json'), 'part5_figure2', where='revision2_stats'); V = J('results/vnc/results.json'); H = J('results/hemibrain/analysis/results.json')
    P3 = need(J('results/revision2_stats/results.json'), 'part3_banc', where='revision2_stats'); MS = need(J('results/revision3/master.json'), 'rows', where='revision3 master')
    EQ = need(J('results/revision3/null_generic.json'), 'equivalence', where='revision3 null')
    HB4 = ('flywire_left__hemibrain_right', 'flywire_right__hemibrain_right', 'hemibrain_right__flywire_left', 'hemibrain_right__flywire_right')
    def row(d, m, best, ceil):
        return dict(lab=dlab(d), r0=m['r0_anatomical'], learned=m[best], src=m['S_source_wiring_on_target'], W_diff=m['W_diff'], within=m['S_within_target'], S_forward=m['S_forward'], ceil=ceil)
    brain = []
    for r in AP:
        t = f"{r['source']}__{r['target']}"; x = need(P5, t, where='part5'); m = {k: v['median'] for k, v in need(x, 'rows').items()}
        brain.append(row(t, m, x['best_learned'], need(need(OP[(r['source'], r['target'])], 'noise_ceiling'), 'new')))
    vnc = [row(f"{x['source']}__{x['target']}", need(x, 'medians'), need(x, 'best_learned'), need(need(x, 'ceiling'), 'target')) for x in need(V, 'directions')]
    hb = [row(f"{x['source']}__{x['target']}", need(x, 'medians'), need(x, 'best_learned'), need(x, 'ceiling')) for x in need(H, 'primary')]
    banc = [row(x['direction'], need(x, 'medians'), need(x, 'best_learned'), None) for p_ in ('flywire__banc', 'male__banc') for x in need(need(P3, p_), 'directions')]
    panels = [('a', 'Brains: FlyWire and male CNS', '25 touch and taste channels, 180 stimuli', brain), ('b', 'Nerve cords: male CNS and BANC', f"{V['n_channels']} channels, {V['n_stimuli']} stimuli", vnc),
              ('c', 'Same sex: hemibrain and FlyWire', f"{H['verdict']['n_channels']} central cell types driven, {need(H, 'n_stimuli')} stimuli ({one([need(x, 'n_stimuli') for x in need(H, 'primary')])} analysed)", hb),
              ('d', "BANC's brain, FlyWire, male CNS", '13 channels, 156 stimuli (no ceiling)', banc)]
    allv = [r[k] for *_, rows in panels for r in rows for k, _, _ in REPL_KINDS]; xlim = (floor_to(min(allv) - 0.04, 0.1), 1.0)
    fig = plt.figure(figsize=(W2, 6.6), layout='constrained'); gs = fig.add_gridspec(2, 2, height_ratios=[1, 2.0])
    where = {'a': gs[0, 0], 'b': gs[0, 1], 'c': gs[1, 0], 'd': gs[1, 1]}
    for letter, title, sub, rows in panels:
        ax = fig.add_subplot(where[letter]); rows_axis(ax, [r['lab'] for r in rows], xlim)
        for y, r in enumerate(rows):
            if r['ceil'] is not None: ax.plot([r['ceil']] * 2, [y - 0.3, y + 0.3], color=INK2, lw=0.8, zorder=1)
            swarm(ax, y, [(r[k], kind) for k, kind, _ in REPL_KINDS], 0.035 * (xlim[1] - xlim[0]), step=0.22)
        ttl(ax, letter, title, sub); ax.set_xlabel('Median correlation, unseen channels')
    fig.legend(handles=[handle(kind, t) for _, kind, t in REPL_KINDS] + [Line2D([], [], color=INK2, lw=0.8, marker='|', ms=7, linestyle='none', label='trial-to-trial ceiling')],
               loc='outside lower center', ncol=4, columnspacing=1.4, handletextpad=0.3)
    save(fig, out, 'fig7_replication')
    g = lambda rows, k: rng([r[k] for r in rows])
    eqs = lambda pair, dirs=None: [bool(e['tost'].get('equivalent')) for e in EQ if e['pair'] == pair and (dirs is None or e['direction'] in dirs)]
    eqtxt = lambda v: f"{sum(v)} of {len(v)}"
    vv = need(V, 'verdict'); hv = need(H, 'verdict')
    desc = lambda rows: (f"no correction {g(rows, 'r0')}; best learned map {g(rows, 'learned')}; reduction through the source's wiring {g(rows, 'src')}; W-diff {g(rows, 'W_diff')}; "
                         f"reduction fitted on the target {g(rows, 'within')}; reduction fitted on the source, through the target's wiring {g(rows, 'S_forward')}")
    CAP['fig7_replication'] = (
        '**Figure 7. The result in each connectome pair.** One row per direction (source → target); markers are medians over stimuli of the pattern correlation with the simulated target response, '
        'on stimulus channels not used for fitting; a marker that would cover another is moved up or down within its row; tick: trial-to-trial ceiling of the target. '
        f"**a** FlyWire and the male CNS (the main study, as in Figure 2): {desc(brain)}; ceiling {g(brain, 'ceil')}. Transfer loss equivalent within ±0.03 in {eqtxt(eqs('brain'))} directions. "
        f"**b** The nerve cords of the male CNS and BANC: {desc(vnc)}; ceiling {g(vnc, 'ceil')}. Planned predictions V1 to V8 held in all four directions: {sum(bool(v) for v in vv.values())} of {len(vv)}; "
        f"transfer loss equivalent in {eqtxt(eqs('nerve cord'))}. "
        f"**c** The hemibrain (truncated) and FlyWire: {desc(hb)}; ceiling {g(hb, 'ceil')}. Planned predictions held: "
        + ', '.join(k for k in ('Z0a', 'Z0b', 'Z1a', 'Z1b', 'R1b', 'C1', 'C2a', 'C2b', 'C3') if hv[k]) + '; failed: ' + (', '.join(k for k in ('Z0a', 'Z0b', 'Z1a', 'Z1b', 'R1a', 'R1b', 'C1', 'C2a', 'C2b', 'C3') if not hv[k]) or 'none')
        + f" (R1a: transfer loss below 0.03); transfer loss equivalent in {eqtxt(eqs('hemibrain', HB4))}; the dry check of the change score failed (`docs/hemibrain_results.md`). "
        f"**d** BANC's brain against FlyWire and against the male CNS, three-connectome library, transmitter signs by cell type from FlyWire, with the post hoc correction of the sensory grouping (as the filled markers of Figure 8a): {desc(banc)}. "
        f"The reduction with the target's wiring beats the source's wiring in {P3['flywire__banc']['B_R1b_count']} and {P3['male__banc']['B_R1b_count']} of 4 directions; its transfer loss is below 0.03 in "
        f"{P3['flywire__banc']['B_R1a_count']} and {P3['male__banc']['B_R1a_count']} of 4 and equivalent in {eqtxt(eqs('BANC library: flywire__banc'))} and {eqtxt(eqs('BANC library: male__banc'))} (FlyWire–BANC, male CNS–BANC). "
        'Sources: `results/revision2_stats/results.json` (a, d), `results/crossanimal_official/results.json` (ceilings in a), `results/vnc/results.json` (b), `results/hemibrain/analysis/results.json` (c), '
        '`results/revision3/null_generic.json` (equivalence tests).')


# ---------------------------------------------------------------------------------------------------------------- figure 9
def ranks(v):
    """Average ranks (1 = smallest), ties sharing the mean rank, as in a Spearman correlation."""
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r
def spearman(a, b):
    ra, rb = ranks(a), ranks(b); n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    c = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); return c / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
def fig9_baker(out):
    B = J('results/baker/results.json'); T, tests, verd = need(B, 'table', 'tests', 'verdicts', where='baker'); R = [need(t, 'R') for t in T]
    pan = [('a', 'Model: net synaptic input', 'I_root', tests['P1'], 'planned test P1'), ('b', 'Anatomy alone: input share within two steps of JO', 'anatomy', tests['anatomy_alone'], 'descriptive')]
    for _, _, k, t, _ in pan: assert abs(spearman([x[k] for x in T], R) - t['r']) < 2e-3, f'baker: Spearman of {k} does not reproduce the result file'
    fig, axes = plt.subplots(1, 2, figsize=(W2, 3.3), layout='constrained'); n = len(T)
    for ax, (letter, title, k, t, what) in zip(axes, pan):
        xr, yr = ranks([x[k] for x in T]), ranks(R)
        ax.plot(xr, yr, linestyle='none', marker='o', ms=5.2, mfc=BLUE, mec='white', mew=0.7, zorder=3, clip_on=False)
        ax.set_xlim(0, n + 1); ax.set_ylim(0, n + 1); ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
        ax.set_xlabel(f'Rank across the {n} cell types (1 = lowest)'); ax.set_ylabel('Rank of the recorded response (dF/F)')
        ttl(ax, letter, title, f"Spearman {t['r']:+.3f}, one-sided p = {t['p_one_sided']:.2g}, n = {t['n']} ({what})")
        name_points(fig, ax, sorted(((a, b, x['cls'].replace('_', ' ')) for a, b, x in zip(xr, yr, T)), key=lambda q: -q[1]))
    save(fig, out, 'fig9_baker')
    CAP['fig9_baker'] = (
        '**Figure 9. The model against recorded auditory responses of identified cell types (Baker et al. 2022).** '
        f"Each marker is one of {n} auditory cell types of female flies ({B['flies_used']} flies used), mapped to FlyWire v783 neurons; both axes are ranks, so the panels show what the Spearman correlations measure; "
        'cell types are named where the name fits. Recorded response: mean dF/F to courtship song. '
        f"**a** The model's net synaptic input to the cell type (synapses times presynaptic rate) when Johnston's-organ neurons are driven in the FlyWire model. The planned prediction P1 (a positive rank correlation, one-sided p < 0.01) "
        f"{'held' if verd['P1'] else 'did not hold'}: the estimate is {tests['P1']['r']:+.3f}, in the opposite direction; beyond anatomy (P2, partial Spearman) {tests['P2']['r']:+.3f}, {'held' if verd['P2'] else 'did not hold'}. "
        f"Most of these types barely fire in the model ({tests['rate_descriptive']['silent_below_1Hz']} of {n} below 1 Hz). "
        f"**b** The share of the cell type's input within two synaptic steps of Johnston's organ, from the wiring alone: {tests['anatomy_alone']['r']:+.3f} (one-sided p = {tests['anatomy_alone']['p_one_sided']:.2g}; no verdict). "
        f"The preference for pulse or sine song was not predicted (S1, {tests['S1']['r']:+.3f}, {'held' if verd['S1'] else 'did not hold'}), and the female connectome did not fit these female recordings better than the male one "
        f"(S2, {'held' if verd['S2'] else 'did not hold'}). Source: `results/baker/results.json`; report `docs/baker_results.md`.")


# ---------------------------------------------------------------------------------------------------------------- figure 4
def fig4_change(out):
    R = J('results/change/results.json'); AP = need(R, 'across_primary', where='change'); assert len(AP) == 4 and not R.get('dry')
    H = J('results/shuffle/results.json'); HS = need(H, 'summary', where='shuffle'); HP = need(H, 'across_primary', where='shuffle'); assert not H.get('dry')
    rows = [('W_diff', 'Wiring model (W-diff), target wiring', 'wdiff'), ('W_diff_0pass', 'W-diff, no extra passes', 'wdiff_open'),
            ('other_wiring', 'W-diff, wiring of the source\'s other side', 'other'), ('raw_drive', 'Difference in summed input, no fitted parameter', 'wfwd_open'),
            ('S_change', 'Reduction (S-forward), target minus source', 'sfwd'), ('r2_gain_per_unit', 'Learned map: gain per unit', 'learned'), ('r3_ridge_identity', 'Learned map: ridge', 'learned')]
    cm = lambda r, k: need(need(r, 'change_medians', where='change'), k, where='change medians')
    allv = [cm(r, k) for r in AP for k, _, _ in rows]; xlim = (min(0.0, floor_to(min(allv) - 0.03, 0.1)), 1.0)
    fig = plt.figure(figsize=(W2, 5.2), layout='constrained'); top, bot = fig.subfigures(2, 1, height_ratios=[1.0, 1.0]); axes = list(top.subplots(1, 4, sharex=True))
    ceil = [need(r, 'change_ceiling') for r in AP]; mism = [need(r, 'mismatched_median') for r in AP]
    for j, (ax, r) in enumerate(zip(axes, AP)):
        rows_axis(ax, [t for _, t, _ in rows], xlim, show=j == 0, top_room=0.75)
        ax.plot([ceil[j]] * 2, [len(rows) - 0.45, -0.85], color=INK2, lw=0.8, zorder=1)
        if j == 0: ax.annotate('ceiling', (ceil[j], -0.9), xytext=(2, 0), textcoords='offset points', ha='right', va='bottom', fontsize=6, color=INK2)
        for i, (k, _, kind) in enumerate(rows):
            v = cm(r, k); dot(ax, v, i, kind)
            if k in ('W_diff', 'other_wiring', 'raw_drive'): val(ax, v, i, side='right' if v < 0.45 else 'left')
        ttl(ax, 'abcd'[j], dir2(r), f"{need(r, 'n_units'):,} units, {need(r, 'n_mixtures_analysed')} stimuli")
        ax.set_xticks([x / 10 for x in range(int(round(xlim[0] * 10)), 11, 2)])
    top.supxlabel('Change score: correlation of predicted change with the target response, source activity regressed out of both', fontsize=7, color=INK2)
    # ---- panel e: shuffled cell-type matches
    ax = bot.subplots(); LEV = [('A', 'All eligible types shuffled'), ('B', 'Shuffled within cell class'), ('C', 'Shuffled within cell class and size bin'), ('D0.5', '50 % of types shuffled'), ('D0.25', '25 % of types shuffled'), ('D0.1', '10 % of types shuffled')]
    for k, _ in LEV: need(HS, k, where='shuffle summary')
    labels = ['No correction (matched cell types)'] + [t for _, t in LEV] + ['W-diff, true target wiring']; n = len(labels)
    r0 = [need(need(r, 'medians'), 'r0_anatomical') for r in HP]; tr = [need(need(r, 'medians'), 'W_diff') for r in HP]
    sh = {k: [need(d, 'median_score_over_seeds') for d in need(HS[k], 'per_direction')] for k, _ in LEV}; rg = {k: [need(d, 'score_range') for d in HS[k]['per_direction']] for k, _ in LEV}
    lo = floor_to(min(a_ for v in rg.values() for a_, _ in v) - 0.02, 0.1); rows_axis(ax, labels, (lo, 1.0))
    for j in range(4):
        dot(ax, r0[j], 0 + OFF4[j], 'r0'); dot(ax, tr[j], n - 1 + OFF4[j], 'wdiff')
        for i, (k, _) in enumerate(LEV):
            a_, b_ = rg[k][j]; ax.plot([a_, b_], [i + 1 + OFF4[j]] * 2, color=BLUE, lw=0.9, zorder=2); dot(ax, sh[k][j], i + 1 + OFF4[j], 'wdiff_open')
    ttl(ax, 'e', 'The target wiring with cell types relabelled', 'four markers per row: the four directions, in the order of panels a to d; bar: range over seeds')
    ax.set_xlabel('Median pattern correlation with the simulated target response, stimulus channels not used for fitting'); save(fig, out, 'fig4_change')
    T = lambda k: [need(need(r, 'tests', where='change'), k, where='change tests') for r in AP]; hold = lambda k: sum(bool(t['holds']) for t in T(k)); sm = lambda k: srng([t['sets']['median'] for t in T(k)])
    seeds = [d['seeds'] for d in HS['C']['per_direction']]; frac = [d['fraction_of_true_gain_kept'] for d in HS['C']['per_direction']]
    A1 = [c for c in need(need(need(J('results/revision2_stats/results.json'), 'part2'), 'A1_change_score_W_diff_minus_reduction'), 'cases') if c['where'][0].startswith('results/change/results.json')]
    assert len(A1) == 4, 'revision2_stats part 2 A1: expected the four primary directions'
    nA = sum(bool(c['a']['holds']) for c in A1); pmin = min(A1, key=lambda c: c['a']['wilcoxon_p'])
    a1txt = ((f"not ahead in any direction by the channel-level test (no direction reaches p < 0.01; channel medians {srng([c['a']['median'] for c in A1])}; "
              f"smallest p = {pmin['a']['wilcoxon_p']:.2g}, from {dlab(pmin['direction'])}, where the reduction is nearer to leading") if nA == 0 and pmin['a']['median'] < 0 else
             f"ahead in {nA} of 4 directions by the channel-level test (channel medians {srng([c['a']['median'] for c in A1])}") + '; `docs/revision2_stats_results.md`, Part 2)'
    T13 = need(need(need(J('results/revision2_stats/results.json'), 'part1'), 'T13'), 'groups')
    AS = need(need(T13, 'change/results.json/across_primary/*/tests/W_diff_vs_S_change', where='revision2_stats T13'), 'cases'); assert len(AS) == 4
    hset = lambda k: sum(bool(t['sets']['holds']) for t in T(k))
    a1chg = (f"Against the plotted version of the reduction (target's wiring minus source's), W-diff is ahead by the channel-level test in {sum(bool(c['a']['holds']) for c in AS)} of 4 directions (channel medians {srng([c['a']['median'] for c in AS])}; `docs/revision2_stats_results.md`, T13), "
             f"over channel sets in {hset('W_diff_vs_S_change')} of 4 ({sm('W_diff_vs_S_change')}) and at both levels in {hold('W_diff_vs_S_change')} of 4. ")
    CAP['fig4_change'] = (
        '**Figure 4. The wiring model predicts the difference between the connectomes, and the prediction needs the right cell-type matches.** '
        'Panels a to d: the four primary directions. The change score of a predictor is the correlation, over units, between its predicted change (prediction minus the source activity it saw) and the simulated target response, '
        'after the source activity has been regressed out of both; marker: median over test stimuli of channels not used for fitting. '
        f"Vertical line: the same score between the two target trials ({rng(ceil)}). W-diff {rng([cm(r, 'W_diff') for r in AP])}; with the wiring of the source\'s other side given as the target\'s {rng([cm(r, 'other_wiring') for r in AP])}; "
        f"the difference in summed synaptic input between the two wirings, with no transfer function and no fitted parameter, {rng([cm(r, 'raw_drive') for r in AP])}; W-diff with no extra passes {rng([cm(r, 'W_diff_0pass') for r in AP])}; "
        f"the reduction (S-forward), as its output through the target's wiring minus that through the source's, which uses no simulated activity of the test stimulus, {rng([cm(r, 'S_change') for r in AP])}; two learned maps {rng([cm(r, k) for r in AP for k in ('r2_gain_per_unit', 'r3_ridge_identity')])}. "
        f"Planned tests, each required over distinct channel sets and over single channels (median positive, Wilcoxon p < 0.01 at both levels): W-diff above zero in {hold('C1_W_diff_above_zero')} of 4 directions; "
        f"W-diff minus the other wiring {sm('C2_W_diff_vs_other_wiring')} over channel sets, holding in {hold('C2_W_diff_vs_other_wiring')} of 4; the same predicted change scored against the target\'s responses to other stimuli {rng(mism)}, "
        f"specificity holding in {hold('C3_matched_vs_mismatched')} of 4. Without a prediction: W-diff minus the summed-input difference {sm('W_diff_vs_raw_drive')} ({hold('W_diff_vs_raw_drive')} of 4); W-diff minus the reduction with the reduction's change taken, as W-diff's, against the source activity it saw "
        f"(the comparison in the text; change score {rng([cm(r, 'S_forward') for r in AP])}, not plotted): {a1txt}; "
        f"over channel sets {sm('W_diff_vs_S_forward')}, positive with p < 0.01 in {hset('W_diff_vs_S_forward')} of 4, at both levels in {hold('W_diff_vs_S_forward')} of 4. "
        + a1chg + "Both versions: `results/change/results.json`, same units, stimuli and channel sets. "
        f"Panel e: W-diff given the target wiring with its {need(H, 'n_eligible_types'):,} eligible cell types relabelled by a permutation, scored as in Figure 2. Open markers: median over seeds ({one(seeds)} seeds for the full shuffles, {one([d['seeds'] for d in HS['D0.5']['per_direction']])} for the partial ones); bars: range over seeds. "
        f"No correction {rng(r0)}; true wiring {rng(tr)}; shuffled within cell class and size bin {rng(sh['C'])}, which keeps {rng(frac, '{:+.2f}')} of the gain over no correction (negative: worse than no correction). "
        f"Shuffling 10, 25 and 50 % of the types gives {rng(sh['D0.1'])}, {rng(sh['D0.25'])} and {rng(sh['D0.5'])}. "
        'The shuffle tests whether the specific assignment of wiring to cell types matters; a relabelled wiring is a wrong wiring, so by construction it is expected to do far worse. '
        + null_note(['M14a', 'M14b', 'M8a']) +
        'Sources: `results/change/results.json`, `results/shuffle/results.json`, `results/revision3/master.json`.')


FIGS = dict(fig2=fig2_main, fig3=fig3_controls, fig4=fig4_change, fig5=fig5_robustness, fig6=fig6_reconstruction, fig7=fig7_replication, fig8=fig8_limits, fig9=fig9_baker)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='docs/figures'); ap.add_argument('--only', nargs='*', default=list(FIGS), choices=list(FIGS)); a = ap.parse_args(); out = Path(a.out)
    for f in a.only: FIGS[f](out)
    if set(a.only) == set(FIGS):
        head = ('# Figure captions\n\nWritten by `scripts/make_figures.py` together with the figures; every number below is read from the result file named at the end of its caption. '
                'Ranges are over the four primary directions unless stated. "Unseen channels": stimulus channels held out from all fitting.\n')
        (out / 'captions.md').write_text(head + '\n' + '\n\n'.join(CAP[k] for k in ('fig2_main', 'fig3_controls', 'fig4_change', 'fig5_robustness', 'fig6_reconstruction', 'fig7_replication', 'fig8_limits', 'fig9_baker')) + '\n', encoding='utf-8', newline='\n')
        print('wrote', (out / 'captions.md').as_posix())
