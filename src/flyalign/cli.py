"""Command line: `flyalign <command> --help` for each.

  flyalign predict      --source SPEC --target SPEC --stimulus TYPE[@HZ][,TYPE[@HZ]] [--side left]
  flyalign check-sides  A B          cell types whose left/right labels look exchanged between two connectomes
  flyalign match        A B          match-confidence grade per cell type
  flyalign calibrate    TARGET REF   weight scale that equalises input per neuron
  flyalign detector     REF ALT [--other X]   does a change of synapse detector look like a different brain?
  flyalign channels     SPEC         sensory channels (types with >= 5 neurons per side)
  flyalign download     NAME --dest DIR       fetch and verify public files (flywire783, malecns1.0)
  flyalign validate     [--device cuda]       PyTorch backend vs NumPy reference, spike for spike

SPEC is flywire783:<folder>, malecns1.0:<folder>, tables:<folder> or synthetic:a|b|detector (see
flyalign.datasets.load_brain).
"""
from __future__ import annotations
import argparse
import json
import sys


def _brain(spec):
    from .datasets import load_brain
    return load_brain(spec)


def _sim_kw(a):
    return dict(backend=a.backend, device=a.device, seconds=a.seconds)


def _add_sim(p):
    p.add_argument("--backend", default="numpy", choices=["numpy", "torch"], help="simulator for fitting / evaluation")
    p.add_argument("--device", default="cpu", help="torch device, e.g. cuda")
    p.add_argument("--seconds", type=float, default=0.5, help="simulated time per stimulus (s)")


def cmd_predict(a):
    from .predict import PairModel, Transfer, predict, parse_stimulus, fit_transfer_by_simulation
    from . import qc
    src, tgt = _brain(a.source), _brain(a.target)
    if a.fix_sides:
        flips = qc.side_label_check(src, tgt); n = qc.apply_side_flips(tgt, flips[flips.flipped].cell_type)
        print(f"side labels exchanged in the target for {int(flips.flipped.sum())} cell types ({n} neurons)", file=sys.stderr)
    model = PairModel(src, tgt, calibrate=not a.no_calibrate)
    stim = parse_stimulus(a.stimulus, a.rate)
    tr = Transfer.load(a.transfer) if a.transfer else fit_transfer_by_simulation(
        model, a.side, exclude=stim["channels"], n_channels=a.fit_channels, **_sim_kw(a))
    if a.save_transfer:
        tr.save(a.save_transfer)
    tab, summ = predict(model, stim, a.side, tr, evaluate=a.evaluate, **(_sim_kw(a) if a.evaluate else {}))
    if a.confidence:
        mc = qc.match_confidence(src, tgt).set_index("cell_type")
        tab["high_confidence_match"] = tab.cell_type.map(mc.high_confidence).fillna(False)
    if a.out:
        tab.to_csv(a.out, index=False); summ["table"] = a.out
    print(json.dumps(summ, indent=1, default=float))
    with __import__("pandas").option_context("display.width", 140, "display.max_columns", 20):
        print(tab.head(a.top).round(3).to_string(index=False))


def cmd_check_sides(a):
    from . import qc
    df = qc.side_label_check(_brain(a.a), _brain(a.b), a.margin)
    if a.out:
        df.to_csv(a.out, index=False)
    f = df[df.flipped]
    print(f"{len(df)} cell types judged; {len(f)} with left/right labels that match only when exchanged (margin {a.margin})")
    print(f.sort_values("r_swapped", ascending=False).head(a.top).to_string(index=False))


def cmd_match(a):
    from . import qc
    df = qc.match_confidence(_brain(a.a), _brain(a.b))
    if a.out:
        df.to_csv(a.out, index=False)
    print(json.dumps(dict(n_eligible=len(df), n_judged=int(df.judged.sum()), n_count_ok=int(df.count_ok.sum()),
                          n_ambiguous_side=int(df.ambiguous_side.sum()), n_high_confidence=int(df.high_confidence.sum()),
                          r_same_median_cut=df.attrs.get("r_same_median_cut")), indent=1, default=float))


def cmd_calibrate(a):
    from . import qc
    print(json.dumps(qc.calibrate(_brain(a.target), _brain(a.reference)), indent=1, default=float))


def cmd_detector(a):
    from . import qc
    r = qc.detector_sensitivity(_brain(a.reference), _brain(a.alternative), _brain(a.other) if a.other else None, a.side, **_sim_kw(a))
    if a.out:
        json.dump(r, open(a.out, "w"), indent=1)
    keys = [k for k in ("alt_uncalibrated", "alt_calibrated", "other_connectome") if k in r]
    for k in keys:
        print(f"{k:18s} scale {r['scales'][k]:.4f}  median correlation with the reference {r[k]['median_correlation']:.3f}  ({r[k]['n_stimuli']} stimuli, {r[k]['n_units']} units)")


def cmd_channels(a):
    b = _brain(a.spec)
    for t, (l, r) in sorted(b.sensory_channels(5).items()):
        print(f"{t}\t{len(l)} left\t{len(r)} right")


def cmd_download(a):
    from .datasets import download, SIZES_APPROX
    print(f"{a.name}: {SIZES_APPROX.get(a.name, '')}; licence and citation notes: python -c \"import flyalign.datasets as d; help(d)\"")
    download(a.name, a.dest)


def cmd_validate(a):
    from .validate import validate
    sys.exit(0 if validate(a.device) else 1)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="flyalign", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("predict", help="predicted response of two connectomes to a stimulus, and where they differ")
    p.add_argument("--source", required=True); p.add_argument("--target", required=True)
    p.add_argument("--stimulus", required=True, help="sensory cell type(s), e.g. 'LB1a@80,LB2a'")
    p.add_argument("--rate", type=float, default=60.0, help="default input rate per neuron (Hz)")
    p.add_argument("--side", default="left", choices=["left", "right"])
    p.add_argument("--transfer", help="json of a fitted transfer function (skips fitting)")
    p.add_argument("--save-transfer", help="write the fitted transfer function here")
    p.add_argument("--fit-channels", type=int, default=12, help="channels simulated in the source to fit the transfer function")
    p.add_argument("--evaluate", action="store_true", help="also simulate both connectomes and score the predictions")
    p.add_argument("--no-calibrate", action="store_true"); p.add_argument("--fix-sides", action="store_true",
                                                                          help="exchange target side labels flagged by check-sides")
    p.add_argument("--confidence", action="store_true", help="add the match-confidence grade of each cell type")
    p.add_argument("--out", help="CSV of all units"); p.add_argument("--top", type=int, default=20)
    _add_sim(p); p.set_defaults(f=cmd_predict)
    for name, f, h in (("check-sides", cmd_check_sides, "left/right label consistency"), ("match", cmd_match, "match confidence per cell type")):
        p = sub.add_parser(name, help=h); p.add_argument("a"); p.add_argument("b"); p.add_argument("--out"); p.add_argument("--top", type=int, default=30)
        p.add_argument("--margin", type=float, default=0.1); p.set_defaults(f=f)
    p = sub.add_parser("calibrate", help="weight calibration of TARGET to REFERENCE"); p.add_argument("target"); p.add_argument("reference"); p.set_defaults(f=cmd_calibrate)
    p = sub.add_parser("detector", help="synapse-detector sensitivity"); p.add_argument("reference"); p.add_argument("alternative")
    p.add_argument("--other"); p.add_argument("--side", default="left"); p.add_argument("--out"); _add_sim(p); p.set_defaults(f=cmd_detector)
    p = sub.add_parser("channels", help="list sensory channels"); p.add_argument("spec"); p.set_defaults(f=cmd_channels)
    p = sub.add_parser("download", help="fetch and verify public connectome files"); p.add_argument("name", choices=["flywire783", "malecns1.0"])
    p.add_argument("--dest", default="data"); p.set_defaults(f=cmd_download)
    p = sub.add_parser("validate", help="PyTorch backend vs NumPy reference"); p.add_argument("--device", default="cpu"); p.set_defaults(f=cmd_validate)
    a = ap.parse_args(argv); a.f(a)


if __name__ == "__main__":
    main()
