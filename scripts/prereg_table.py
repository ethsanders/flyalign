"""Table of the frozen analysis plans: for each docs/analysis_plan_*.md, the first commit in which the plan says it is
frozen (the word "frozen", or an opening "Written <date>, ... before ..."), and the first commit in which a results
document names the plan; then whether the first is an ancestor of the second.  Standard library and git only.
Both searches use --full-history: with git's default history simplification, a later commit on another line of
history that holds an identical copy of the file (for example a release branch that merged main) can be reported
in place of the commit that first added it.  Titles drop references to the internal campaign notes
(docs/campaign_*.md), which are not published.
  python -I scripts/prereg_table.py -> docs/preregistration_table.md"""
import re, subprocess
from pathlib import Path

git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True, check=True).stdout
FROZEN = re.compile(r'\bfrozen\b|^Written \d{4}-\d\d-\d\d,[^\n]*?\bbefore\b|^Written \d{4}-\d\d-\d\d,[^\n]*\n[^\n]*?\bbefore\b', re.I | re.M)
rows = []
for p in sorted(Path('docs').glob('analysis_plan*.md')):
    log = git('log', '--full-history', '--reverse', '--format=%h %cs %s', '--', p.as_posix()).splitlines()
    frozen = next((line.split(' ', 2) for line in log if FROZEN.search(git('show', f"{line.split(' ', 1)[0]}:{p.as_posix()}"))), None)
    text = p.read_text(encoding='utf-8'); title = text.splitlines()[0].lstrip('# ').strip()
    title = re.sub(r'`?docs/campaign_(\d{4}-\d\d-\d\d)\.md`?', r'the campaign of \1', title)
    addenda = len(re.findall(r'^## Addendum', text, flags=re.M))
    cites = []
    for r in Path('docs').glob('*results*.md'):
        if p.name in r.read_text(encoding='utf-8', errors='ignore'):
            d = (git('log', '--full-history', '--reverse', '--format=%ct %cs %h', '-S', p.name, '--', r.as_posix()).splitlines() or [''])[0].split()
            if d: cites.append((int(d[0]), d[1], d[2], r.name))
    first_res = min(cites) if cites else None
    before = ''
    if frozen and first_res:
        before = 'yes' if subprocess.run(['git', 'merge-base', '--is-ancestor', frozen[0], first_res[2]]).returncode == 0 else 'NO'
    rows.append((p.name, title, frozen[0] if frozen else '(no freeze marker)', frozen[1] if frozen else '', addenda,
                 f'{first_res[3]} ({first_res[1]}, {first_res[2]})' if first_res else '', before))
L = ['# Frozen analysis plans', '',
     'Written by `scripts/prereg_table.py` from the git history. "Frozen in" is the first commit in which the plan file says it is frozen '
     '(the word "frozen", or an opening "Written <date>, before ..."); "first results document" is the first commit in which a results document '
     'names the plan; "frozen before it" checks that the first commit is an ancestor of the second. Addenda were frozen separately inside the '
     'same file, each before the analysis it governs. Analyses not governed by a plan are labelled exploratory in their own documents.', '',
     '| plan | title | frozen in | date | addenda | first results document citing it | frozen before it |', '|---|---|---|---|---|---|---|']
L += [f'| `{a}` | {b} | {c} | {d} | {e or ""} | {f} | {g} |' for a, b, c, d, e, f, g in rows]
Path('docs/preregistration_table.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print(len(rows), 'plans;', sum(r[2].startswith('(') for r in rows), 'without marker;', sum(r[6] == 'NO' for r in rows), 'frozen after first result')
