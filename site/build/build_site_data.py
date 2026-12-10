"""Build the website's small data files from the study's result files.  Results are not typed by hand: every value
is read from a file under results/ (or, for the first BANC plan, from its results document), and each output records
which file it came from.  Typed by hand are fixed design constants of the plans (thresholds, numbers of directions),
the one-line wording of each prediction, and the verdict labels written into claim text in
site/build/claims_spec.json ("(planned, held)", "(planned, descriptive)", "(planned, failed)"), which are checked
against the scoreboard by hand.

  python -I site/build/build_site_data.py
-> site/data/claims.json     headline claims (filled from site/build/claims_spec.json)
   site/data/scores.json     main study: median score of each predictor in the four primary directions
   site/data/detector.json   synapse-detector and proofreading pairs, calibrated and not
   site/data/findings.json   figure data for the results section
   site/data/verdicts.json   every planned test or check with its verdict (the scoreboard)
   site/data/negatives.json  figure data for the results that did not hold
   site/data/title.json      the paper's title
   site/data/driven.json     the driven and undriven cell types of the stimulation study
   site/data/qc.json         side-label check, match confidence, calibration scales
   site/data/facts.json      small facts used in the page text
   site/data/site_data.js    all of the above as one script, so the site also works when opened from disk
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
            x = [e for v in x for e in (v.values() if isinstance(v, dict) else v)]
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
        s = f"{lo:.{d}f}" if round(lo, d) == round(hi, d) else f"{lo:.{d}f} to {hi:.{d}f}"
        return s.replace("-", "−")          # the same minus sign as srange
    if how.startswith("srange"):
        d = int(how[-1]); lo, hi = min(v), max(v); sg = lambda x: f"{x:+.{d}f}".replace("-", "−") if round(x, d) != 0 else f"{0:.{d}f}"
        return sg(lo) if round(lo, d) == round(hi, d) else f"{sg(lo)} to {sg(hi)}"
    if how == "prange0":
        lo, hi = round(100 * min(v)), round(100 * max(v))
        return f"{lo} %" if lo == hi else f"{lo} to {hi} %"
    if how == "intrange20":
        lo, hi = round(20 * min(v)), round(20 * max(v))
        return f"{lo}" if lo == hi else f"{lo} to {hi}"
    if how == "minint":
        return f"{int(min(v)):,}"
    if how.startswith("value"):
        return f"{v:.{int(how[-1])}f}"
    if how == "int":
        if isinstance(v, list):
            assert len(set(v)) == 1, v
            v = v[0]
        return f"{int(v):,}"
    if how == "percent0":
        if isinstance(v, list):
            vals = {f"{100 * x:.0f} %" for x in v}
            assert len(vals) == 1, vals
            return vals.pop()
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
    def val(s):     # optional "where": keep the list elements whose fields match (the source's [*] runs over a list of records)
        if "where" not in s:
            return get(s["source"])
        base, _, field = s["source"].rpartition(".")
        return [r[field] for r in get(base) if all(r[k] == w for k, w in s["where"].items())]
    lim = [L if isinstance(L, str) else L["text"].format(**{k: fmt(val(s), s["format"]) for k, s in L["values"].items()})
           for L in spec["limits"]]
    return dict(status=spec["status"], claims=out, limits=lim, generated_by="site/build/build_site_data.py")


def scores():
    ctrl = J("results/controls/results.json")["across_primary"]; off = J("results/crossanimal_official/results.json")["across_primary"]
    rv = {(r["source"], r["target"]): r["medians"] for r in J("results/revision/results.json")["directions"]}
    name = dict(flywire="FlyWire", male="male CNS"); d = []
    for c, o in zip(ctrl, off):
        assert (c["source"], c["target"]) == (o["source"], o["target"])
        m = c["medians"]
        # best learned map as in the paper's Table 1: the best activity-only map of the widened-grid study (results/learners)
        lk = f'{c["source"]}__{c["target"]}'
        short = dict(flywire="FlyWire", male="male"); sp = lambda u: f'{short[u.split("_")[0]]} {u.split("_")[1]}'
        lname = f'{sp(c["source"])} -> {sp(c["target"])}'
        bl = J("results/learners/summary.json")["best_learned"]["x1"][lname]
        bl_score = J(f"results/learners/pair_{lk}.json")["sizes"]["x1"]["stimulus_level"][bl]["median"]
        s, t = c["source"].split("_"), c["target"].split("_")
        d.append(dict(source=name[s[0]], target=name[t[0]], side=s[1], n_units=c["n_units"], n_channel_sets=c["n_channel_sets"],
                      ceiling=o["noise_ceiling"]["new"],
                      predictors=dict(assume_alike=m["r0_anatomical"], best_learned_map=bl_score, wiring_model=m["W_diff"],
                                      stimulus_only=m["S_forward"], wrong_wiring_source_other_side=m["K1a_source_other_side"],
                                      restricted_permutation=m["K1b_restricted_permutation"]),
                      best_learned_map_name=bl,
                      within_target=rv[(c["source"], c["target"])]["S_within_target"],
                      source_wiring_on_target=rv[(c["source"], c["target"])]["S_source_wiring_on_target"],
                      wiring_minus_alike_over_channel_sets=c["comparisons"]["K0_W_diff_vs_r0"]["median"]))
    return dict(source="results/controls/results.json (medians over test stimuli), results/learners/ (best learned map, widened grids, as in Table 1), results/crossanimal_official/results.json (ceilings), results/revision/results.json (within-target reference)",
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


def findings():
    """Numbers for the interactive findings: revision R1/R2/R4 per direction and the 2 x 2 synapse-detector split."""
    rv = J("results/revision/results.json"); es = J("results/edgesplit/results.json"); sd = J("results/syndet/results.json")
    name = dict(flywire="FlyWire", male="male CNS"); dirs = []
    for d in rv["directions"]:
        m = d["medians"]; s, t = d["source"].split("_"), d["target"].split("_")
        dist = {h: dict(stimuli=v["stimuli"], alike=v["r0_anatomical"], wdiff=v["W_diff"], reduction=v["S_forward"])
                for h, v in d["R4"]["distance"]["any"].items()}
        pu = d["R4"]["per_unit"]["S_forward"]
        dirs.append(dict(source=name[s[0]], target=name[t[0]], side=s[1], n_units=d["n_units"], n_stimuli=d["n_stimuli"],
                         ceiling=d["ceiling"]["target"], alike=m["r0_anatomical"], within=m["S_within_target"], across=m["S_forward"],
                         source_wiring=m["S_source_wiring_on_target"], wdiff=m["W_diff"], linear=m["linear_2"], linear_best=m["linear_1"],
                         transfer_loss=d["R1a"]["transfer_loss_median"],
                         wdiff_minus_reduction=d["tests"]["W_diff - S_forward"]["channel_level"]["median"],
                         reduction_sign_right=pu["sign_agreement_median"], reduction_top20=pu["precision_at_20_median"], chance=pu["chance_precision"],
                         distance=dist))
    prim = {x["side"]: x["medians"] for x in sd["primary"]["sides"]}; sec = {x["side"]: x["medians"] for x in sd["secondary"]["sides"]}
    det = []
    for x in es["sides"]:
        b = x["builds"]; sd_ = x["side"]
        det.append(dict(side=sd_, ceiling=b["fwHw"]["ceiling_fwB"],
                        weights_only=dict(score=b["fwHw"]["score_fwB_to_build"], share=b["fwHw"]["share_of_detector_change"], n_units=b["fwHw"]["n_units"]),
                        edges_only=dict(score=b["fwHe"]["score_fwB_to_build"], share=b["fwHe"]["share_of_detector_change"], n_units=b["fwHe"]["n_units"]),
                        both=dict(score=prim[sd_]["detector"], uncalibrated=sec[sd_]["detector"]),
                        male=dict(score=prim[sd_]["connectome"], uncalibrated=sec[sd_]["connectome"])))
    return dict(source="results/revision/results.json (directions: medians, R1a, tests, R4), results/edgesplit/results.json "
                       "(sides: builds), results/syndet/results.json (primary = calibrated, secondary = not)",
                metric="median over held-out stimuli of the correlation across cell-type units between prediction and simulated target response",
                directions=dirs, detector=det)


def driven():
    """Neurons driven by each single-channel stimulus in each simulated brain and side, as recorded by the simulation
    (results/crossanimal_official/meta_*.json items[i].n_driven, aligned with library.json mixtures[i])."""
    mx = J("results/crossanimal_official/library.json")["mixtures"]; out = {}
    for b in ("flywire", "male"):
        for side in ("left", "right"):
            items = J(f"results/crossanimal_official/meta_{b}_{side}.json")["items"]
            assert [x["id"] for x in items] == [x["id"] for x in mx]
            out[f"{b}_{side}"] = {f"{x['channels'][0]}@{x['rates'][0]}": it["n_driven"] for x, it in zip(mx, items) if x["kind"] == "single"}
    return dict(source="results/crossanimal_official/meta_{flywire,male}_{left,right}.json (items[].n_driven), library.json", by_brain_side=out)


# Plain-language question for each planned test, from the wording of its prediction (no numbers; terms as in the
# manuscript's "Terms" paragraph). First match wins; a context prefix says which connectomes or units it used.
PLAIN = [
    (r"first BANC plan", "First BANC plan: could enough stimulus channels be simulated in BANC to test the result?"),
    (r"connectomes differ more than the two sides", "Do the two connectomes differ more than the two sides of one brain?"),
    (r"stimulation chosen from the wiring", "Can stimulation chosen from the wiring difference make one connectome respond more like the other?"),
    (r"dry check", "A planned check that the test behaves on reassigned data, run before the test itself."),
    (r"controls repeated for the reduction", "Do the wiring controls also hold for the reduction?"),
    (r"v630 predicts v783", "Does further proofreading of one brain change its simulated response less than switching to the other connectome?"),
    (r"detector change moves activity less", "With weights calibrated, does a change of synapse detector move the response less than a change of connectome?"),
    (r"each half of the detector change", "Does the wiring correction predict each part of a detector change separately (which connections exist, and how strong they are)?"),
    (r"predicts (each half of )?the detector change", "Does the wiring correction predict what a change of synapse detector does?"),
    (r"calibration sweep", "Does the result survive a weight scale set differently?"),
    (r"model classes", "With both connectomes rerun in three other neuron-model classes, does the wiring correction still beat no correction?"),
    (r"units without direct input", "Does it work for cell types the stimulus does not reach directly?"),
    (r"4x paired data", "Does the wiring correction still beat learned maps given four times the paired data?"),
    (r"beats no correction and (the )?(best )?learned", "Does the wiring correction beat both assuming no difference and maps learned from paired activity?"),
    (r"change above zero and needs", "Does it predict how each cell type changes, and does that need the target's wiring?"),
    (r"every learner at every size", "Does the wiring correction beat every learned map at every amount of paired data?"),
    (r"no learner beats no correction", "Predicted that no map learned from paired activity would beat assuming no difference."),
    (r"hybrid", "Does a learned map that is also given the wiring catch up with the wiring correction?"),
    (r"learned gain stays below", "Do maps learned from paired activity gain much less than the wiring correction?"),
    (r"learne?r|learned map", "Does the wiring correction beat maps learned from paired activity?"),
    (r"transfer loss", "Does the reduction lose almost nothing when moved to the other connectome?"),
    (r"target wiring beats source wiring", "Does the reduction need the target's own wiring rather than the source's?"),
    (r"linear version", "Does the reduction's threshold matter?"),
    (r"coarse", "Is the full cell-type wiring needed, or would a coarse summary of it do?"),
    (r"shuffle", "Does the prediction need the true cell-type assignment of the wiring, not a shuffled one?"),
    (r"other side|restricted permutation|third animal|needs the target's wiring", "Does the prediction need the target's actual wiring, not other wiring?"),
    (r"keep at least half the gain", "Does most of the gain remain on well-matched cell types alone?"),
    (r"specific to the stimulus", "Is the predicted change specific to the stimulus?"),
    (r"change score|change above zero", "Does it predict how each cell type changes, beyond the source's activity?"),
    (r"hops >= 2", "Does the reduction beat assuming no difference two or more synapses from the stimulus?"),
    (r"units without direct input", "Does it work for cell types the stimulus does not reach directly?"),
    (r"W-diff beats no correction", "Does the wiring correction predict the target better than assuming no difference?"),
]
CONTEXT = [("nerve cord", "Nerve cords: "), ("hemibrain", "Hemibrain against FlyWire: "), ("first BANC plan", ""),
           ("FlyWire and BANC", "FlyWire and BANC: "), ("male CNS and BANC", "Male CNS and BANC: "), ("BANC", "BANC: "),
           ("non-sensory", "Driving non-sensory cell types: "), ("five libraries", "Five more stimulus libraries: "),
           ("Princeton", "FlyWire rebuilt with another synapse detector: "), ("high-confidence", "Well-matched cell types only: ")]


def plain(text: str, group: str) -> str | None:
    if group not in ("model", "vision", "banc"):
        return None
    q = next((p for r, p in PLAIN if re.search(r, text)), None)
    if q is None:
        return None
    pre = next((c for k, c in CONTEXT if k in text), "Vision: " if group == "vision" else "")
    return pre + (q[0].lower() + q[1:] if pre else q)


def verdicts():
    """Every planned test with its verdict, grouped, for the scoreboard. Verdicts come from the result files named in
    each group; only the one-line wording of each prediction is written here."""
    m = J("results/revision3/master.json")["rows"]
    V = {"held": "held", "failed": "failed"}
    model = [dict(id=k, text=r["prediction"], plan=r["plan"], verdict=V.get(r["original"], "none"),
                  null=r.get("permutation_null"), equivalence=r.get("equivalence")) for k, r in m.items()]
    for it in model:
        if it.get("equivalence"):      # "failed (0 of 4)" counts directions that are equivalent
            it["equivalence"] = re.sub(r"[(](\d+) of (\d+)[)]", lambda q: f"(equivalent in {q[1]} of {q[2]} directions)", it["equivalence"])
    xs = J("results/xstim/results.json")["pairs"]; n = len(xs)
    for it in model:
        if it["id"] == "M1":   # master.json leaves it blank because it is not a paired test; read from the main study
            co = J("results/crossanimal_official/results.json")
            acr = [p["new_channels"]["r0_anatomical"]["median"] for p in co["across_primary"]]
            wit = [p["new_channels"]["r0_anatomical"]["median"] for p in co["within_animal"]]
            it.update(verdict="held" if max(acr) < min(wit) else "failed",
                      stat=(f"between connectomes {min(acr):.2f} to {max(acr):.2f}, between sides {min(wit):.2f} to {max(wit):.2f}; "
                            "medians over different unit sets, not a paired test"))
        if it["id"] in ("M31a", "M31b"):
            it["text"] = re.sub(r"^failed:\s*", "", it["text"])
        if it["id"] in ("M25g", "M25h", "M25i", "M25j"):
            it["stat"] = "reported although the plan's rule would have withheld it after the failed dry check (M26)"
        if it["id"] == "M26":
            it["stat"] = "a planned check of the change score, not a prediction"
        if it["id"] == "M11":
            rv2 = {k: v for k, v in J("results/revision2_controls/results.json")["verdicts"].items()
                   if isinstance(v, bool) and k.startswith("Q")}
            no = [k for k, v in rv2.items() if not v]
            it["stat"] = (f"{len(rv2) - len(no)} of {len(rv2)} repeated controls held; not held: "
                          + ", ".join(no).replace("QD4_secondary", "detector pair at scale 1 against the best learned map"))
        if it["id"] == "M17":
            it["text"] = "with calibration, a detector change moves activity less than a connectome change"
        if it["id"] == "M28":
            x1, x2 = sum(p["X1"] for p in xs), sum(p["X2"] for p in xs)
            it.update(text="stimulation chosen from the wiring improves agreement on units that receive no drive",
                      verdict="held" if x1 == n else "failed",
                      stat=f"primary outcome (X1) held in {x1} of {n} directions; beating all three controls (X2) in {x2} of {n}")
    bk = J("results/baker/results.json"); pc = J("results/pacheco/results.json"); al = J("results/antennal_lobe/recorded.json")
    st = lambda t, key="r": f"{t[key]:+.3f} (one-sided p = {t['p_one_sided']:.2g}, n = {t['n']})"
    rec = [
        dict(id="Baker P1", text="the model's net input ranks recorded responses of 25 auditory cell types", stat=st(bk["tests"]["P1"]), verdict="held" if bk["verdicts"]["P1"] else "failed"),
        dict(id="Baker P2", text="the same, beyond counting synaptic steps from the ear", stat=st(bk["tests"]["P2"]), verdict="held" if bk["verdicts"]["P2"] else "failed"),
        dict(id="Baker S1", text="pulse-versus-sine song preference follows the model's index", stat=st(bk["tests"]["S1"]), verdict="held" if bk["verdicts"]["S1"] else "failed"),
        dict(id="Baker S2", text="the female connectome fits these female recordings better than the male one",
             stat=f"{bk['tests']['S2']['difference']:+.3f} (one-sided p = {bk['tests']['S2']['p_one_sided']:.2g}, n = {bk['tests']['S2']['n']})", verdict="held" if bk["verdicts"]["S2"] else "failed"),
        dict(id="Pacheco P1", text="the model puts sound-driven activity where it was recorded, across 36 neuropils", stat=st(pc["tests"]["P1"]), verdict="held" if pc["verdicts"]["P1"] else "failed"),
        dict(id="Pacheco P2", text="the simulation adds to anatomy", stat=st(pc["tests"]["P2"]), verdict="held" if pc["verdicts"]["P2"] else "failed"),
        dict(id="Pacheco V1", text="the model's difference between connectomes follows recorded variability between flies", stat=st(pc["tests"]["V1"]), verdict="held" if pc["verdicts"]["V1"] else "failed"),
        dict(id="Pacheco V2", text="the same, controlling for distance from the periphery and regions per fly", stat=st(pc["tests"]["V2"]), verdict="held" if pc["verdicts"]["V2"] else "failed"),
        dict(id="Antennal lobe P1", text="wiring spread across three connectomes follows recorded spread between 69 flies",
             stat=st(al["P1"], "rho"), verdict="held" if al["P1"]["holds"] else "failed"),
    ]
    vis = J("results/vision/results.json")
    vt = {"V1": "transfer loss below 0.03", "V2": "reduction: target wiring beats source wiring", "V3": "W-diff beats no correction",
          "V4": "W-diff beats the best learned map", "V5": "target wiring beats the source's other side", "V6": "change score above zero",
          "V7": "change score needs the target's wiring", "V8": "reduction beats its linear version"}
    vision = [dict(id=f"Vision {k}", text=vt[k], stat=f"held in {vis['n_directions_holding'][k]} of 4 directions (all 4 required)",
                   verdict="held" if vis["verdict"][k] else "failed") for k in vt]
    dpr = J("results/depth/results.json"); dp = dpr["verdict"]; th = dpr["thresholds"]
    def depth_reason(k):
        t = [d["tests"]["D1" if k == "D3" else k] for d in dpr["directions"]]
        st_, ch = [x["n_stimuli"] for x in t], [x["n_channels"] for x in t]
        rg = lambda v: f"{min(v)}" if min(v) == max(v) else f"{min(v)} to {max(v)}"
        if max(st_) == 0:
            return "no stimulus qualified at this distance in any direction"
        why = (f"{rg(st_)} qualifying stimuli per direction (at least {th['min_stimuli']} needed) but only {rg(ch)} channels "
               f"(at least {th['min_channels']} needed)")
        return ("depends on the three-synapse step, which had " + why) if k == "D3" else why
    dt = {"D1": "the reduction beats no correction three synapses from the input", "D2": "the same at four or more strong synapses",
          "D3": "the reduction's score falls step by step with distance"}
    depth = [dict(id=f"Depth {k}", text=dt[k], stat=depth_reason(k),
                  verdict="untestable" if dp[k] == "untestable" else ("held" if dp[k] in ("holds", "held", True) else "failed")) for k in dt]
    # the BANC plans: the first not testable, the second's planned tests T1 and T2 in the two pairs with BANC
    t2 = J("results/threeanimal2/summary.json")["pairs"]
    first = (ROOT / "docs/threeanimal_results.md").read_text(encoding="utf-8")
    mm = re.search(r"(\d+) of the (\d+) candidate channels survive the pilot[^;.]*; the plan requires at least (\d+)", first)
    banc = [dict(id="BANC 1", text="first BANC plan: the result in the pairs with BANC",
                 stat=(f"{mm[1]} of {mm[2]} channels survived the pilot, {mm[3]} required (docs/threeanimal_results.md)" if mm else "not testable"),
                 plan="threeanimal", verdict="untestable")]
    for pk, lab in (("flywire__banc", "FlyWire and BANC"), ("male__banc", "male CNS and BANC")):
        for tk, what in (("T1", "W-diff beats no correction"), ("T2", "W-diff beats the best learned map")):
            r = t2[pk][tk]; n_ok = sum(bool(v) for v in r.values())
            rc = J("results/threeanimal2_sensory/summary.json")["pairs"][pk][f"{tk}_corrected"]; n_c = sum(bool(v) for v in rc.values())
            banc.append(dict(id=f"BANC {lab.split()[0]} {tk}", text=f"{lab}: {what}", plan=f"threeanimal2 {tk}",
                             stat=f"held in {n_ok} of {len(r)} directions (all {len(r)} required)"
                                  + (f"; {n_c} of {len(rc)} after a post hoc correction of the sensory grouping, which does not replace the verdict" if n_c != n_ok else ""),
                             verdict="held" if n_ok == len(r) else "failed"))
    # the metrics study: Q1 (beats no correction) and Q2 (beats the best learned map) under each planned metric
    ms = J("results/metrics/summary.json")
    MN = {"M1_pearson_log_rate": "correlation of log(1 + rate)", "M2_spearman": "rank correlation",
          "M3a_pearson_without_20_loudest": "correlation without the 20 loudest units",
          "M3b_pearson_without_100_loudest": "correlation without the 100 loudest units",
          "M4_median_abs_log_error": "median absolute log error"}
    metrics = []
    for k, lab in MN.items():
        for q, what in (("Q1", "no correction"), ("Q2", "the best learned map")):
            n_ok = ms[q][k]
            it = dict(id=f"Metric {k.split('_')[0]} {q}", text=f"under {lab}, W-diff beats {what}", plan=f"metrics {q}",
                      stat=f"held in {n_ok} of 4 directions (all 4 required)", verdict="held" if n_ok == 4 else "failed",
                      plain=f"Scored by {lab}, does the wiring correction beat {what}?")
            if k.startswith("M4") and q == "Q2":
                it["stat"] += ("; after the run this metric was found not to compare like with like (the learned maps give "
                               "almost every unit a small value), see docs/metrics_results.md")
            metrics.append(it)
    # the mismatched-model study: the male brain run with altered neuron parameters (variants A and B)
    mco = {(p["source"], p["target"]): p["new_channels"]["W_diff"]["median"]
           for p in J("results/crossanimal_official/results.json")["across_primary"]}
    mismatch = []
    for v, lab in (("A", "threshold raised"), ("B", "weights and membrane time changed")):
        P = J(f"results/crossanimal_official_mismatch_{v}/results.json")["across_primary"]
        m1 = sum(p["new_channels"]["W_diff"]["wilcoxon_p"] < 0.01 and p["new_channels"]["W_diff"]["median_gain"] > 0
                 and sum(x > 0 for x in p["W_diff_minus_r0_by_fold"]) >= 4 for p in P)
        m2 = sum(p["new_channels"]["W_diff"]["median"] < mco[(p["source"], p["target"])] for p in P)
        m3 = sum(p["known_channels"]["r3_ridge_identity"]["median"] > 0.9 for p in P)
        mismatch += [
            dict(id=f"Mismatch {v} M1", text=f"variant {v} ({lab}): W-diff still beats no correction", plan=f"mismatch M1",
                 stat=f"held in {m1} of {len(P)} directions (all required)", verdict="held" if m1 == len(P) else "failed",
                 plain=f"Variant {v}, male neurons with the {lab}: does the wiring correction still beat no correction?"),
            dict(id=f"Mismatch {v} M2", text=f"variant {v} ({lab}): the mismatch lowers W-diff's score", plan=f"mismatch M2",
                 stat=f"lower than in the matched study in {m2} of {len(P)} directions (most required)",
                 verdict="held" if m2 > len(P) / 2 else "failed",
                 plain=f"Variant {v}: does the mismatch cost the wiring correction accuracy?"),
            dict(id=f"Mismatch {v} M3", text=f"variant {v} ({lab}): the learned map stays above 0.9 on known channels", plan=f"mismatch M3",
                 stat=f"above 0.9 in {m3} of {len(P)} directions (all required)", verdict="held" if m3 == len(P) else "failed",
                 plain=f"Variant {v}: does a learned map absorb a mismatch it has seen?"),
        ]
    groups = [
        dict(id="model", title="Inside the model", sub="Predictions about simulated activity: FlyWire against the male CNS, the nerve cords, the hemibrain and BANC.",
             source="results/revision3/master.json (original verdict by the frozen plan)", items=model),
        dict(id="banc", title="BANC plans", sub="The two plans for a third connectome, BANC (a female brain and nerve cord).",
             source="results/threeanimal2/summary.json, docs/threeanimal_results.md", items=banc),
        dict(id="metrics", title="Other scoring metrics", sub="The main comparison scored again under four further metrics, planned before they were computed.",
             source="results/metrics/summary.json", items=metrics),
        dict(id="mismatch", title="Mismatched neuron models", sub="The male brain simulated with altered neuron parameters, so the two simulations no longer share a neuron model.",
             source="results/crossanimal_official_mismatch_A/results.json, results/crossanimal_official_mismatch_B/results.json", items=mismatch),
        dict(id="recordings", title="Against recordings", sub="Planned comparisons of the model with recorded fly activity.",
             source="results/baker/results.json, results/pacheco/results.json, results/antennal_lobe/recorded.json", items=rec),
        dict(id="vision", title="Vision", sub="The same predictions for three photoreceptor channels.", source="results/vision/results.json", items=vision),
        dict(id="depth", title="Beyond two synapses", sub="A library built to reach three or more synapses from the input.", source="results/depth/results.json", items=depth),
    ]
    for g in groups:
        for it in g["items"]:
            it["plain"] = it.get("plain") or plain(it["text"], g["id"])
        g["counts"] = {v: sum(1 for i in g["items"] if i["verdict"] == v) for v in ("held", "failed", "untestable", "none")}
    return dict(groups=groups)


def negatives():
    """Data for the figures of results that did not hold."""
    bk = J("results/baker/results.json")
    baker = dict(source="results/baker/results.json", r=bk["tests"]["P1"]["r"], n=bk["tests"]["P1"]["n"], flies=bk["flies_used"],
                 classes=[dict(cls=t["cls"], input=round(t["I_root"], 1), recorded=round(t["R"], 4), flies=t["flies"]) for t in bk["table"]])
    d = J("results/banc_diag/diag.json")
    inst = {k: dict(on=v["on_trials"], trials=v["trials"], hist=v["active_histogram"]) for k, v in d["instances"].items()}
    own = d["reduction_by_state"]["flywire_right__banc_right/score/S_within_target"]
    own2 = d["reduction_by_state"]["male_right__banc_right/score/S_within_target"]   # the second fit (pair with the male CNS)
    banc = dict(source="results/banc_diag/diag.json (exploratory)", edges=d["instances"]["flywire_left"]["histogram_edges"], instances=inst,
                threshold=d["on_threshold_active_neurons"],
                own_right=dict(usual=own["banc_on_in_0_trials"]["median"], switched=own["banc_on_in_2_trials"]["median"],
                               n_usual=own["banc_on_in_0_trials"]["n"], n_switched=own["banc_on_in_2_trials"]["n"],
                               usual2=own2["banc_on_in_0_trials"]["median"], switched2=own2["banc_on_in_2_trials"]["median"]))
    # Baker: which side of zero the model puts each class, and whether the two connectomes agree on that sign
    both = [t for t in bk["table"] if t["I_fw_type"] not in (None, 0) and t["I_male_type"] not in (None, 0)]
    top = sorted(bk["table"], key=lambda t: -t["R"])[:4]
    baker.update(top4=[dict(cls=t["cls"], input=round(t["I_root"], 1), recorded=round(t["R"], 4)) for t in top],
                 silent=bk["tests"]["rate_descriptive"]["silent_below_1Hz"], anatomy_r=bk["tests"]["anatomy_alone"]["r"],
                 female_rho=bk["tests"]["S2"]["rho_female_model"], male_rho=bk["tests"]["S2"]["rho_male_model"],
                 sign_pairs=len(both), sign_opposite=sum((t["I_fw_type"] > 0) != (t["I_male_type"] > 0) for t in both),
                 dry_share05=J("results/baker/dryrun.json")["share_p_below_0_05"])
    pc = J("results/pacheco/results.json"); pt = pc["tests"]
    pacheco = dict(source="results/pacheco/results.json", p1=pt["P1"], p2=pt["P2"], anatomy=pt["anatomy_alone"], raw=pt["raw_spearman_where"],
                   v1=pt["V1"], var_hop=pt["variability_vs_hop"], diff_hop=pt["model_difference_vs_hop"],
                   neuropils=[dict(np=t["neuropil"], hop=t["mean_hop"], recorded_var=t["recorded_variability"], model_diff=t["model_difference"])
                              for t in pc["table"]])
    al = J("results/antennal_lobe/recorded.json"); pw = J("results/antennal_lobe/power.json")
    smell = dict(source="results/antennal_lobe/recorded.json, power.json", p1=al["P1"], n_flies=al["flies"],
                 glomeruli=[dict(g=g, wiring=v["wiring_spread"], recorded=v["spread"], flies=v["flies"])
                            for g, v in al["per_glomerulus"].items() if g in al["glomeruli_analysed"]],
                 power=[r for r in pw["rows"] if r["rho"] == 0.7 and r["animals"] == 3])
    vs = J("results/vision/results.json")
    vision = dict(source="results/vision/results.json", directions=[dict(src=d["source"], tgt=d["target"],
                  tests={k.split(":")[0]: dict(name=k.split(": ", 1)[1], holds=t["holds"], per_channel=t["per_channel"])
                         for k, t in d["tests"].items() if k[:1] == "V"}, v1=d["V1"]) for d in vs["directions"]])
    dp = J("results/depth/results.json")
    depth = dict(source="results/depth/results.json", min_channels=dp["thresholds"]["min_channels"], min_stimuli=dp["thresholds"]["min_stimuli"],
                 directions=[dict(src=d["source"], tgt=d["target"], channels=d["tests"]["D3"]["steps"]["1>2"]["n_channels"],
                                  by_hop=d["tests"]["D3"]["channel_level_medians"], d2_stimuli=d["tests"]["D2"].get("n_stimuli", 0))
                             for d in dp["directions"]])
    baker["p2"] = bk["tests"]["P2"]["r"]
    ss = J("results/state_sensitivity/results.json"); inst = ss["step1_instances"]
    r0 = [x for x in ss["step3_unaffected"] if x["predictor"] == "r0_anatomical"]
    rng = lambda v: f"{min(v):.3f} to {max(v):.3f}"
    state = dict(source="results/state_sensitivity/results.json", **{b: dict(on=inst[b]["on_trials"], trials=inst[b]["trials"]) for b in ("male_left", "male_right")},
                 r0_all=rng([x["median_all"] for x in r0]), r0_unaff=rng([x["median_unaffected"] for x in r0]),
                 corr_max=f'{max(abs(x["difference"]) for x in ss["step3_unaffected"] if x["predictor"] != "r0_anatomical"):.3f}')
    hb = J("results/hemibrain/analysis/results.json"); hd = J("results/hemibrain/analysis_dry/results.json")
    hm = J("results/revision3/master.json")["rows"]
    loss = [dict(src=d["source"], tgt=d["target"], loss=d["R1a"]["transfer_loss_median"], holds=d["R1a"]["holds"]) for d in hb["primary"]]
    worst = max(loss, key=lambda x: x["loss"])
    eq = re.search(r"\((\d+) of (\d+)\)", hm["M25e"]["equivalence"])
    hemibrain = dict(source="results/hemibrain/analysis/results.json, analysis_dry/results.json, results/revision3/master.json",
                     n_fail=sum(not x["holds"] for x in loss), n_dir=len(loss), worst=f'{worst["loss"]:+.3f}',
                     worst_dir=f'{worst["src"]} to {worst["tgt"]}', eq_held=int(eq.group(1)), eq_n=int(eq.group(2)),
                     dry_held=sum(bool(hd["verdict"][k]) for k in ("C1", "C2a", "C2b", "C3")), dry_n=4,
                     within_hb=hb["primary"][2]["medians"]["S_within_source"] if hb["primary"][2]["source"] == "hemibrain_right" else None)
    return dict(baker=baker, banc=banc, pacheco=pacheco, smell=smell, vision=vision, depth=depth, state=state, hemibrain=hemibrain)


def title():
    return dict(title=(ROOT / "docs/manuscript.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip(), source="docs/manuscript.md line 1")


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
    for name, f in (("claims", claims), ("scores", scores), ("detector", detector), ("findings", findings), ("verdicts", verdicts), ("negatives", negatives), ("title", title), ("driven", driven), ("qc", qc), ("facts", facts)):
        allo[name] = f(); json.dump(allo[name], open(OUT / f"{name}.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    rp = OUT / "responses.json"
    if rp.exists():
        allo["responses"] = json.load(open(rp, encoding="utf-8"))
    (OUT / "site_data.js").write_text("// generated by site/build/build_site_data.py from results/; do not edit\nwindow.FLYALIGN_DATA = "
                                      + json.dumps(allo, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8", newline="\n")
    for c in allo["claims"]["claims"]:
        print((("PENDING " if c["pending"] else "        ") + c["text"]).encode("ascii", "replace").decode())
    print("wrote", ", ".join(sorted(p.name for p in OUT.iterdir())))
