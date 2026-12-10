# prereg-kit

Two small integrity checks for any research project that keeps its analysis plans, results and manuscript in git.
Any field and any language: the inputs are Markdown/text files, JSON result files and a git history.
Standard library only (Python 3.10 or later), plus `git` on the path.

1. **Plans frozen before results.** For each analysis plan, find the first commit where the plan says it is frozen
   (a marker you choose), and the first commit where a results document cites the plan. Then check that the first
   commit is an ancestor of the second, or the same commit: the plan was committed no later than its first result.
2. **Every number backed.** Check that every number printed in a manuscript also appears in a reference document or
   a result file, either exactly or, if you allow it, rounded to the precision the manuscript prints.

It was written for the flyalign project. There, 30 analysis plans were each committed no later than the results that cite them,
and the manuscript's numbers were checked against a source-annotated draft.

## Install

```bash
pip install ./tools/prereg-kit          # from a checkout of the flyalign repository
```

## Use

```bash
# 1. plans: one row per plan, exit status 1 if any plan was frozen after its first result
prereg-kit plans --repo . --plans "docs/analysis_plan*.md" --results "docs/*results*.md" --out docs/preregistration_table.md
prereg-kit plans --marker "^Status: frozen" --strict        # your own marker; --strict also fails plans with no marker
prereg-kit plans --json                                     # machine-readable

# 2. numbers: exit status 1 and a list if any number is not found
prereg-kit numbers paper.md results/summary.json docs/draft_with_sources.md --rounding
```

With `--rounding`, a printed `0.881` is accepted when some reference value rounds to it, such as `0.88114` in a
JSON file. A printed `3e-15` is accepted when a reference value rounds to it at one significant figure, such as
`3.4664e-15`. Thousands separators are ignored, and so is the sign unless you pass `--keep-sign`. Single digits,
years from 1900 to 2099, HTML comments and the section headed `References` are skipped. Pass `--skip-section` to
skip other sections.

From Python:

```python
from prereg_kit import check_plans, check_numbers
rows = check_plans(".", plans="prereg/*.md", results=["reports/*.md"], marker=r"\bfrozen\b")
n, missing = check_numbers("paper.md", ["results/a.json", "notes.md"], allow_rounding=True)
```

## What it does not show

- **Git history is under the author's control.** Commits can be back-dated, and history can be rewritten. The plans
  check makes silent post hoc changes visible to anyone who has the repository. It is not proof against a
  determined author. For outside evidence, also deposit plans with a registry (OSF, AsPredicted) or a timestamping
  service, or push them to a public host before running the analysis.
- **The marker is a regular expression on the plan's text.** The default accepts the word "frozen" anywhere, so a
  sentence like "not frozen yet" counts as a marker. Choose a marker line your project writes only when it freezes
  a plan.
- **Citation is matched by file name.** A results document that discusses a plan without naming its file is not
  seen.
- **The numbers check matches values, not meaning.** It cannot tell whether a number is quoted for the right
  quantity. A common value such as `0.5` can match by chance. Pair the check with a source note under each paragraph
  that names the file each number comes from.

## Tests

```bash
pip install "./tools/prereg-kit[test]" && pytest tools/prereg-kit/tests
```

The tests build a throwaway git repository. In it, one plan is frozen before its results, one after, one has no
marker and one has no results yet.

## Licence

MIT (proposed; see the repository's licence file).
