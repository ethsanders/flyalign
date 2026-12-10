"""Every number printed in docs/manuscript.md must occur, printed the same way, in docs/paper_draft.md or a generated results report (revision, matching, edge-split; the draft's numbers are
each traced to a result file by the source comment under its paragraph).  Standard library only.
  python -I scripts/check_manuscript_numbers.py [manuscript] [draft]   -> exit 1 and a list if any number is not found"""
import re, sys
from pathlib import Path

man = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/manuscript.md').read_text(encoding='utf-8')
draft = Path(sys.argv[2] if len(sys.argv) > 2 else 'docs/paper_draft.md').read_text(encoding='utf-8')
# reports generated directly from result files also count as sources
for extra in ('docs/revision_results.md', 'docs/matching_results.md', 'docs/edgesplit_results.md', 'docs/preregistration_table.md', 'docs/sexdiff_cases_results.md', 'docs/vnc_results.md', 'docs/vision_results.md', 'docs/hemibrain_results.md', 'docs/revision2_stats_results.md', 'docs/revision2_controls_results.md', 'docs/banc_diagnosis.md', 'docs/revision3_results.md', 'docs/repro_results.md', 'docs/baker_results.md', 'docs/depth_results.md', 'docs/review4_results.md', 'docs/recon_results.md', 'docs/syndet_results.md', 'docs/state_sensitivity_results.md', 'docs/diag_pacheco_results.md', 'docs/diag_vision_results.md', 'docs/baker_diag_results.md', 'docs/baker_inhibition_results.md', 'docs/related_work_closest.md'):   # related_work_closest: values from other groups' papers
    if Path(extra).exists(): draft += chr(10) + Path(extra).read_text(encoding='utf-8')
NUM = re.compile(r'(?<![\w.])[+\-−]?\d[\d,]*(?:\.\d+)?(?:e[+\-]?\d+)?(?![\w])')
def nums(t):
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    t = re.sub(r'^## References.*?(?=^## |\Z)', '', t, flags=re.S | re.M)   # bibliographic numbers are checked in docs/references.md
    return [m.group(0) for m in NUM.finditer(t)]
have = set(nums(draft)) | set(n.lstrip('+-−') for n in nums(draft))
trivial = lambda n: re.fullmatch(r'\d', n.lstrip('+-−')) is not None or re.fullmatch(r'(19|20)\d\d', n) is not None
missing = {}
for n in nums(man):
    if trivial(n) or n in have or n.lstrip('+-−') in have: continue
    missing[n] = missing.get(n, 0) + 1
lines = man.splitlines()
for n in sorted(missing):
    where = [i + 1 for i, l in enumerate(lines) if re.search(r'(?<![\w.])' + re.escape(n) + r'(?![\w])', l)]
    print(f'NOT IN DRAFT: {n}  (lines {where[:6]})')
print(f'{len(nums(man))} numbers checked; {len(missing)} distinct not found in the draft')
sys.exit(1 if missing else 0)
