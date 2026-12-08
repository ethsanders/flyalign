"""Build the website's small data files from the study's result files.  No number is typed by hand: every value
is read from a file under results/, and each output records which file it came from.

  python -I site/build/build_site_data.py
-> site/data/claims.json   headline claims (filled from site/build/claims_spec.json)
   site/data/scores.json   main study: median score of each predictor in the four primary directions
   site/data/detector.json synapse-detector and proofreading pairs, calibrated and not
   site/data/qc.json       side-label check, match confidence, calibration scales
   site/data/site_data.js  the same four objects as one script, so the site also works when opened from disk
                           (browsers block fetch() of local files); responses.json is added if present
site/data/responses.json (per-cell-type responses) is written by site/build/extract_responses.py, which needs the
connectome files."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "site/data"
J = lambda p: json.load(open(ROOT / p, encoding="utf-8"))


def get(src):
    """'file.json:a.b[0].c[*].d' -> value or list."""
    f, _, path = src.partition(":"); x = [J(f)]
    for tok in re.findall(r"[^.\[\]]+|\[\*\]|\[\d+\]", path):
        if tok == "[*]":
            x = [e for v in x for e in v]
        elif tok.startswith("["):
            x = [v[int(tok[1:-1])] for v in x]
        else:
            x = [v[tok] for v in x]
    return x[0] if "[*]" not in path else x


def fmt(v, how):
    if v is None:
        return "[pending]"
    if how.startswith("range"):
        d = int(how[-1]); lo, hi = min(v), max(v)
        return f"{lo:.{d}f}" if round(lo, d) == round(hi, d) else f"{lo:.{d}f} to {hi:.{d}f}"
    if how.startswith("srange"):
        d = int(how[-1]); lo, hi = min(v), max(v); sg = lambda x: f"{x:+.{d}f}" if round(x, d) != 0 else f"{0:.{d}f}"
        return sg(lo) if round(lo, d) == round(hi, d) else f"{sg(lo)} to {sg(hi)}"
    if how == "minint":
        return f"{int(min(v)):,}"
    if how.startswith("value"):
        return f"{v:.{int(how[-1])}f}"
    if how == "int":
        return f"{int(v):,}"
    if how == "percent0":
        return f"{100 * v:.0f} %"
    raise ValueError(how)


def claims():
    spec = J("site/build/claims_spec.json"); out = []
    for c in spec["claims"]:
        vals, srcs = {}, {}
        for k, s in c["values"].items():
            v = get(s["source"]) if s["source"] else None
            vals[k] = fmt(v, s["format"]); srcs[k] = s["source"]
        out.append(dict(id=c["id"], text=c["text"].format(**vals), pending=c.get("pending"), sources=srcs))
    return dict(status=spec["status"], claims=out, limits=spec["limits"], generated_by="site/build/build_site_data.py")


def scores():
    ctrl = J("results/controls/results.json")["across_primary"]; off = J("results/crossanimal_official/results.json")["across_primary"]
    rv = {(r["source"], r["target"]): r["medians"] for r in J("results/revision/results.json")["directions"]}
    name = dict(flywire="FlyWire", male="male CNS"); d = []
    for c, o in zip(ctrl, off):
        assert (c["source"], c["target"]) == (o["source"], o["target"])
        bl = c["comparisons"]["K0_W_diff_vs_best_learned"]["best_learned"]; m = c["medians"]
        s, t = c["source"].split("_"), c["target"].split("_")
        d.append(dict(source=name[s[0]], target=name[t[0]], side=s[1], n_units=c["n_units"], n_channel_sets=c["n_channel_sets"],
                      ceiling=o["noise_ceiling"]["new"],
                      predictors=dict(assume_alike=m["r0_anatomical"], best_learned_map=m[bl], wiring_model=m["W_diff"],
                                      stimulus_only=m["S_forward"], wrong_wiring_source_other_side=m["K1a_source_other_side"],
                                      shuffled_wiring=m["K1b_restricted_permutation"]),
                      best_learned_map_name=bl,
                      within_target=rv[(c["source"], c["target"])]["S_within_target"],
                      source_wiring_on_target=rv[(c["source"], c["target"])]["S_source_wiring_on_target"],
                      wiring_minus_alike_over_channel_sets=c["comparisons"]["K0_W_diff_vs_r0"]["median"]))
    return dict(source="results/controls/results.json (medians over test stimuli), results/crossanimal_official/results.json (ceilings), results/revision/results.json (within-target reference)",
                metric="Pearson correlation across cell-type units between prediction and simulated target response; median over stimuli of channels not used for fitting",
                directions=d)


def detector():
    sd = J("results/syndet/results.json"); rc = J("results/recon/results.json")
    side = lambda block: {s["side"]: s["medians"] for s in sd[block]["sides"]}
    p, q = side("primary"), side("secondary"); r = {s["side"]: s["medians"] for s in rc["sides"]}
    rows = []
    for sname in ("left", "right"):
        rows.append(dict(side=sname,
                         proofreading=dict(label="FlyWire v630 vs v783 (proofreading stage)", pair=r[sname]["recon"], other_connectome=r[sname]["animal"], ceiling=r[sname]["ceiling"]),
                         detector_calibrated=dict(label="Princeton vs Buhmann synapses, calibrated", pair=p[sname]["detector"], other_connectome=p[sname]["connectome"], ceiling=p[sname]["ceiling"]),
                         detector_uncalibrated=dict(label="Princeton vs Buhmann synapses, not calibrated", pair=q[sname]["detector"], other_connectome=q[sname]["connectome"], ceiling=q[sname]["ceiling"])))
    return dict(source="results/syndet/results.json (primary = calibrated, secondary = not), results/recon/results.json",
                metric="median over stimuli of the correlation across cell types between the two builds' simulated responses, no correction; other_connectome = the male CNS against the same FlyWire build on the same units",
                scales=dict(princeton_build=sd["calibration"]["fwP"]["w_scale"], male_cns=sd["calibration"]["maleB"]["w_scale"]),
                sides=rows)


def facts():
    m = {b: J(f"results/crossanimal_official/meta_{b}_left.json")["connectome"]["n_neurons"] for b in ("flywire", "male")}
    return dict(neurons_flywire=f"{m['flywire']:,}", neurons_male=f"{m['male']:,}", n_plans=str(len(list((ROOT / "docs").glob("analysis_plan*.md")))),
                source="results/crossanimal_official/meta_*_left.json (connectome.n_neurons); docs/analysis_plan*.md (count)")


def qc():
    sf = J("results/sideflip/results.json"); mk = J("results/matching/mask.json"); off = J("results/crossanimal_official/results.json")
    return dict(side_labels=dict(source="results/sideflip/results.json", n_types_judged=sf["n_types_judged"], n_flipped=sf["n_flipped"],
                                 flipped_by_prefix=sf["flipped_prefixes"], rule=sf["margin_rule"]),
                match_confidence=dict(source="results/matching/mask.json", **{k: v for k, v in mk.items() if k != "high_confidence_types"}),
                calibration=dict(source="results/crossanimal_official/results.json", **off["calibration"]))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); allo = {}
    for name, f in (("claims", claims), ("scores", scores), ("detector", detector), ("qc", qc), ("facts", facts)):
        allo[name] = f(); json.dump(allo[name], open(OUT / f"{name}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    rp = OUT / "responses.json"
    if rp.exists():
        allo["responses"] = json.load(open(rp, encoding="utf-8"))
    (OUT / "site_data.js").write_text("// generated by site/build/build_site_data.py from results/; do not edit\nwindow.FLYALIGN_DATA = "
                                      + json.dumps(allo, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8", newline="\n")
    for c in allo["claims"]["claims"]:
        print(("PENDING " if c["pending"] else "        ") + c["text"])
    print("wrote", ", ".join(sorted(p.name for p in OUT.iterdir())))
