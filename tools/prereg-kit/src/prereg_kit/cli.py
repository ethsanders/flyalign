"""prereg-kit: two integrity checks for any project that keeps its plans, results and manuscript in git.

  prereg-kit plans   [--repo .] [--plans 'docs/analysis_plan*.md'] [--results 'docs/*results*.md' ...]
                     [--marker REGEX] [--json] [--out table.md]
        each plan's freeze commit vs the first commit of a results file citing it; exit 1 if any plan was
        frozen after its first result (or, with --strict, has no freeze marker)
  prereg-kit numbers MANUSCRIPT REFERENCE [REFERENCE ...] [--rounding] [--skip-section References]
        every number in MANUSCRIPT must occur in a reference file (text or JSON); exit 1 and a list if not
"""
from __future__ import annotations
import argparse
import json
import sys
from . import plans as P, numbers as N


def main(argv=None):
    ap = argparse.ArgumentParser(prog="prereg-kit", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plans", help="plans frozen before their results?")
    p.add_argument("--repo", default="."); p.add_argument("--plans", default="docs/analysis_plan*.md")
    p.add_argument("--results", nargs="+", default=["docs/*results*.md"]); p.add_argument("--marker", default=P.DEFAULT_MARKER)
    p.add_argument("--json", action="store_true"); p.add_argument("--out"); p.add_argument("--strict", action="store_true")
    q = sub.add_parser("numbers", help="numbers in a manuscript found in references?")
    q.add_argument("manuscript"); q.add_argument("references", nargs="+"); q.add_argument("--rounding", action="store_true")
    q.add_argument("--skip-section", action="append", default=None, help="heading text of a section to skip (default: References)")
    q.add_argument("--keep-sign", action="store_true", help="require the sign to match as printed")
    a = ap.parse_args(argv)
    if a.cmd == "plans":
        rows = P.check_plans(a.repo, a.plans, a.results, a.marker)
        text = json.dumps(P.to_dicts(rows), indent=1) if a.json else P.to_markdown(rows)
        if a.out:
            open(a.out, "w", encoding="utf-8", newline="\n").write(text)
        else:
            print(text)
        late = [r for r in rows if r.frozen_before_results is False]; none = [r for r in rows if r.frozen_commit is None]
        print(f"{len(rows)} plans; {len(none)} without a freeze marker; {len(late)} frozen after their first result", file=sys.stderr)
        sys.exit(1 if late or (a.strict and none) else 0)
    n, missing = N.check(a.manuscript, a.references, a.rounding, tuple(a.skip_section or ["References"]), not a.keep_sign)
    for s in sorted(missing):
        print(f"NOT FOUND: {s}  (lines {missing[s][:6]})")
    print(f"{n} numbers checked; {len(missing)} distinct not found in the references")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
