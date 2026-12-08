"""The reusable tools (predictor, quality checks, datasets, CLI) on tiny synthetic connectomes.  CPU, no data files."""
import json
import numpy as np
import pandas as pd
import pytest
from flyalign.synthetic import make_pair, make_detector_pair
from flyalign.predict import PairModel, Transfer, predict, fit_transfer_by_simulation, parse_stimulus
from flyalign.simulate import simulate_types
from flyalign import qc, datasets, cli


def test_synthetic_is_deterministic_and_typed():
    a1, b1 = make_pair(3); a2, b2 = make_pair(3)
    assert (a1.con.counts != a2.con.counts).nnz == 0 and (b1.con.counts != b2.con.counts).nnz == 0
    assert set(a1.sensory_channels(5)) == {f"S{i}" for i in range(6)}
    assert (a1.con.counts != b1.con.counts).nnz > 0          # the two connectomes differ


def test_wiring_prediction_beats_assume_alike_on_held_out_channels():
    a, b = make_pair(0); m = PairModel(a, b)
    alike, wired, sonly = [], [], []
    for ch in m.channels():
        tab, s = predict(m, dict(channels=[ch], rates=[60.0]), "left", evaluate=True)   # transfer fitted without `ch`
        assert ch not in s["transfer"]["fitted_on"] and s["transfer"]["n_stimuli"] > 0
        sc = s["scores_vs_simulated_target"]; alike.append(sc["assume_alike"]); wired.append(sc["wiring_model"]); sonly.append(sc["stimulus_only"])
    assert np.median(wired) > np.median(alike) + 0.1
    assert np.median(sonly) > np.median(alike) + 0.1


def test_prediction_table_and_transfer_roundtrip(tmp_path):
    a, b = make_pair(1); m = PairModel(a, b)
    tr = fit_transfer_by_simulation(m, "right", exclude=["S0"])
    p = tmp_path / "t.json"; tr.save(p); tr2 = Transfer.load(p); assert tr2 == tr
    tab, s = predict(m, parse_stimulus("S0@70,S1"), "right", tr2)
    assert s["stimulus"] == dict(channels=["S0", "S1"], rates=[70.0, 60.0])
    assert {"cell_type", "side", "relative_side", "source_predicted_hz", "target_predicted_hz", "predicted_change_hz"} <= set(tab.columns)
    assert (tab.predicted_change_hz.abs().diff().dropna() <= 1e-12).all()             # sorted by size of change
    assert not tab.cell_type.str.startswith("S").any()                                # sensory types are inputs, not units
    assert set(tab.side) <= {"left", "right"} and (tab[tab.relative_side == "stimulated"].side == "right").all()


def test_side_label_check_finds_injected_flips():
    flips = ("T03", "T07", "T11")
    a, b = make_pair(1, flip_types=flips)
    df = qc.side_label_check(a, b)
    found = set(df[df.flipped].cell_type)
    assert set(flips) <= found and len(found) <= len(flips) + 2
    n = qc.apply_side_flips(b, flips); assert n > 0
    df2 = qc.side_label_check(a, b); assert not (set(flips) & set(df2[df2.flipped].cell_type))


def test_match_confidence_downgrades_count_changes_and_flips():
    a, b = make_pair(1, flip_types=("T03",), count_change=0.3)
    mc = qc.match_confidence(a, b).set_index("cell_type")
    assert not mc.loc["T03", "high_confidence"] and mc.loc["T03", "ambiguous_side"]
    assert (~mc.count_ok).sum() > 0 and not (mc.high_confidence & ~mc.count_ok).any()
    assert 0 < mc.high_confidence.sum() < len(mc)


def test_calibration_removes_a_detector_scale():
    a, b = make_pair(2, wiring_sigma=0.0, detector_scale=2.0)
    c = qc.calibrate(b, a)
    assert c["w_scale"] == pytest.approx(0.5, rel=0.08) and b.w_scale == c["w_scale"]


def test_detector_change_looks_like_a_different_brain_until_calibrated():
    ref, alt = make_detector_pair(0, detector_scale=1.8)
    other = make_pair(0)[1]
    r = qc.detector_sensitivity(ref, alt, other)
    assert r["alt_calibrated"]["median_correlation"] > r["alt_uncalibrated"]["median_correlation"] + 0.05
    assert r["alt_calibrated"]["median_correlation"] > r["other_connectome"]["median_correlation"]


def test_tables_loader_roundtrip(tmp_path):
    a, _ = make_pair(4)
    side = np.where(a.side == 0, "left", "right")
    pd.DataFrame(dict(id=a.con.ids, cell_type=a.cell_type, side=side, sensory=a.sensory.astype(int))).to_csv(tmp_path / "neurons.csv", index=False)
    C = a.con.counts.tocoo()
    pd.DataFrame(dict(pre=a.con.ids[C.row], post=a.con.ids[C.col], weight=C.data)).to_csv(tmp_path / "edges.csv", index=False)
    b = datasets.load_brain(f"tables:{tmp_path}")
    assert (b.con.counts != a.con.counts).nnz == 0 and (b.side == a.side).all() and (b.cell_type == a.cell_type).all()


def test_dataset_registry_is_pinned():
    for name, files in datasets.DATASETS.items():
        for fn, url, sha in files:
            assert url.startswith("https://") and len(sha) == 64
            assert "/main/" not in url and "/master/" not in url                     # pinned to a commit or release


def test_cli_predict_and_checks(capsys, tmp_path):
    out = tmp_path / "pred.csv"
    cli.main(["predict", "--source", "synthetic:a", "--target", "synthetic:b", "--stimulus", "S2@80", "--evaluate", "--confidence", "--out", str(out)])
    txt = capsys.readouterr().out
    summ = json.loads(txt[:txt.index("\n}") + 2])
    assert summ["scores_vs_simulated_target"]["wiring_model"] > summ["scores_vs_simulated_target"]["assume_alike"]
    assert "high_confidence_match" in pd.read_csv(out).columns
    cli.main(["check-sides", "synthetic:a", "synthetic:b"]); assert "cell types judged" in capsys.readouterr().out
    cli.main(["calibrate", "synthetic:b", "synthetic:a"]); assert "w_scale" in capsys.readouterr().out
    cli.main(["detector", "synthetic:a", "synthetic:detector", "--other", "synthetic:b"]); assert "alt_calibrated" in capsys.readouterr().out


def test_numpy_and_torch_backends_give_the_same_type_responses():
    pytest.importorskip("torch")
    a, _ = make_pair(5); types = np.array(sorted(set(a.cell_type)))
    st = [dict(channels=["S1"], rates=[70.0]), dict(channels=["S2", "S3"], rates=[40.0, 90.0])]
    Fn, _ = simulate_types(a, st, types, "left", backend="numpy")
    Ft, _ = simulate_types(a, st, types, "left", backend="torch")
    assert np.array_equal(Fn, Ft)
