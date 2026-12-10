"""Was each analysis plan frozen before the results that cite it were committed?  Read from git history only.

For each plan file: the first commit in which the plan's text contains a freeze marker (a regular expression; the
default accepts the word "frozen" or an opening "Written <date>, ... before ..."), and the first commit in which a
results file names the plan (by file name, found with `git log -S`).  The plan counts as frozen before its results
when the freeze commit is an ancestor of the first citing commit (`git merge-base --is-ancestor`).

What this does and does not show: git history is under the author's control (commits can be back-dated or history
rewritten), so this is a consistency check that makes silent post hoc changes visible to a reader who has the
repository, not a proof.  For outside evidence, also deposit plans with a registry or a timestamping service.
Generalised from flyalign's scripts/prereg_table.py.  Standard library and git only.
"""
from __future__ import annotations
import re
import subprocess
from dataclasses import dataclass, asdict
from pathlib import Path

DEFAULT_MARKER = r"\bfrozen\b|^Written \d{4}-\d\d-\d\d,[^\n]*?\bbefore\b|^Written \d{4}-\d\d-\d\d,[^\n]*\n[^\n]*?\bbefore\b"


@dataclass
class PlanRow:
    plan: str
    title: str
    frozen_commit: str | None
    frozen_date: str | None
    first_result_file: str | None
    first_result_commit: str | None
    first_result_date: str | None
    frozen_before_results: bool | None      # None: no marker or no citing result yet
    addenda: int

    @property
    def status(self) -> str:
        if self.frozen_commit is None:
            return "NO FREEZE MARKER"
        if self.first_result_commit is None:
            return "frozen; no results yet"
        return "frozen before results" if self.frozen_before_results else "FROZEN AFTER RESULTS"


def _git(repo, *args) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True, encoding="utf-8").stdout


def _ancestor(repo, a, b) -> bool:
    return subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", a, b]).returncode == 0


def check_plans(repo=".", plans="docs/analysis_plan*.md", results=("docs/*results*.md",), marker=DEFAULT_MARKER,
                addendum=r"^## Addendum") -> list[PlanRow]:
    """One PlanRow per plan file matching the glob `plans` (relative to repo).  `results`: globs of the files whose
    first mention of a plan's file name counts as its first result.  Only committed history is read."""
    repo = Path(repo); rx = re.compile(marker, re.I | re.M); rows = []
    res_files = sorted({p for g in results for p in repo.glob(g)})
    for p in sorted(repo.glob(plans)):
        rel = p.relative_to(repo).as_posix()
        log = _git(repo, "log", "--full-history", "--reverse", "--format=%H %cs", "--", rel).splitlines()
        frozen = None
        for line in log:
            h, d = line.split(" ", 1)
            if rx.search(_git(repo, "show", f"{h}:{rel}")):
                frozen = (h, d); break
        text = p.read_text(encoding="utf-8", errors="replace")
        title = text.splitlines()[0].lstrip("# ").strip() if text.strip() else p.name
        cites = []
        for r in res_files:
            if r == p or p.name not in r.read_text(encoding="utf-8", errors="ignore"):
                continue
            first = _git(repo, "log", "--full-history", "--reverse", "--format=%ct %cs %H", "-S", p.name, "--", r.relative_to(repo).as_posix()).splitlines()
            if first:
                t, d, h = first[0].split(); cites.append((int(t), d, h, r.relative_to(repo).as_posix()))
        fr = min(cites) if cites else None
        before = _ancestor(repo, frozen[0], fr[2]) if (frozen and fr) else None
        rows.append(PlanRow(rel, title, frozen[0][:10] if frozen else None, frozen[1] if frozen else None,
                            fr[3] if fr else None, fr[2][:10] if fr else None, fr[1] if fr else None, before,
                            len(re.findall(addendum, text, flags=re.M))))
    return rows


def to_markdown(rows) -> str:
    L = ["| plan | title | frozen in | date | addenda | first results file citing it | status |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        res = f"{r.first_result_file} ({r.first_result_date}, {r.first_result_commit})" if r.first_result_file else ""
        L.append(f"| `{r.plan}` | {r.title} | {r.frozen_commit or ''} | {r.frozen_date or ''} | {r.addenda or ''} | {res} | {r.status} |")
    return "\n".join(L) + "\n"


def to_dicts(rows):
    return [dict(asdict(r), status=r.status) for r in rows]
