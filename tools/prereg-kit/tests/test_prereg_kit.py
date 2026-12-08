import json
import subprocess
import pytest
from prereg_kit import check_plans, check_numbers
from prereg_kit.cli import main


def git(repo, *a):
    subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)


def commit(repo, msg, files):
    for name, text in files.items():
        p = repo / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8")
        git(repo, "add", name)
    git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", msg)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    commit(tmp_path, "draft plans", {"docs/analysis_plan_a.md": "# Plan A\n\nDraft.\n", "docs/analysis_plan_b.md": "# Plan B\n\nDraft.\n",
                                     "docs/analysis_plan_c.md": "# Plan C\n\nDraft, not yet fixed.\n"})
    commit(tmp_path, "freeze A", {"docs/analysis_plan_a.md": "# Plan A\n\nThis plan is frozen.\n"})
    commit(tmp_path, "results A and B", {"docs/a_results.md": "Results of docs/analysis_plan_a.md\n",
                                         "docs/b_results.md": "Results of docs/analysis_plan_b.md\n"})
    commit(tmp_path, "freeze B late", {"docs/analysis_plan_b.md": "# Plan B\n\nWritten 2026-01-01, before the analysis.\n\n## Addendum 1\n"})
    commit(tmp_path, "freeze D, no results yet", {"docs/analysis_plan_d.md": "# Plan D\nfrozen\n"})
    return tmp_path


def test_plan_status(repo):
    rows = {r.plan.split("_")[-1]: r for r in check_plans(repo)}
    assert rows["a.md"].status == "frozen before results" and rows["a.md"].first_result_file == "docs/a_results.md"
    assert rows["b.md"].status == "FROZEN AFTER RESULTS" and rows["b.md"].addenda == 1
    assert rows["c.md"].status == "NO FREEZE MARKER"
    assert rows["d.md"].status == "frozen; no results yet"


def test_plans_cli_exit_codes(repo, capsys):
    with pytest.raises(SystemExit) as e:
        main(["plans", "--repo", str(repo)])
    assert e.value.code == 1 and "FROZEN AFTER RESULTS" in capsys.readouterr().out
    with pytest.raises(SystemExit) as e:
        main(["plans", "--repo", str(repo), "--plans", "docs/analysis_plan_[ad].md", "--json"])
    assert e.value.code == 0 and json.loads(capsys.readouterr().out)[0]["status"] == "frozen before results"
    with pytest.raises(SystemExit) as e:
        main(["plans", "--repo", str(repo), "--plans", "docs/analysis_plan_[acd].md", "--strict"])
    assert e.value.code == 1


def test_custom_marker(repo):
    rows = check_plans(repo, plans="docs/analysis_plan_c.md", marker=r"not yet fixed")
    assert rows[0].frozen_commit is not None


def test_numbers_exact_and_rounding(tmp_path):
    (tmp_path / "res.json").write_text(json.dumps({"median": 0.88114, "n": 2524, "p": 3.4664e-15, "text": "ceiling 0.993"}))
    (tmp_path / "draft.md").write_text("gain +0.155 over 95 sets <!-- 0.777 -->\n")
    (tmp_path / "paper.md").write_text("The model scores 0.881 on 2,524 types (p = 3e-15), ceiling 0.993, gain 0.155, -0.155.\n"
                                       "Typed by hand: 0.912. In 2026 we ran 4 tests.\n\n## References\n\nVolume 634, pages 210-219.\n")
    n, missing = check_numbers(tmp_path / "paper.md", [tmp_path / "res.json", tmp_path / "draft.md"], allow_rounding=True)
    assert set(missing) == {"0.912"} and missing["0.912"] == [2]
    n, missing = check_numbers(tmp_path / "paper.md", [tmp_path / "res.json", tmp_path / "draft.md"], allow_rounding=False)
    assert {"0.881", "3e-15", "0.912"} <= set(missing) and "2,524" not in missing and "0.993" not in missing


def test_numbers_cli(tmp_path, capsys):
    (tmp_path / "ref.txt").write_text("values 1.25 and 3,000\n"); (tmp_path / "m.md").write_text("we found 1.25 and 3,000\n")
    with pytest.raises(SystemExit) as e:
        main(["numbers", str(tmp_path / "m.md"), str(tmp_path / "ref.txt")])
    assert e.value.code == 0
    (tmp_path / "m.md").write_text("we found 1.26\n")
    with pytest.raises(SystemExit) as e:
        main(["numbers", str(tmp_path / "m.md"), str(tmp_path / "ref.txt"), "--rounding"])
    assert e.value.code == 1 and "NOT FOUND: 1.26" in capsys.readouterr().out
