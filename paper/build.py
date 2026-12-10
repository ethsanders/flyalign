#!/usr/bin/env python3
"""Build the paper PDF from the markdown manuscript.

    python -I build.py              # paper.tex + paper.pdf from docs/manuscript.md, internal material left out
    python -I build.py --src ../docs/manuscript.md --out manuscript   # the release PDF
    python -I build.py --final      # footer "Preprint" and the date (the default when the source is manuscript.md)
    python -I build.py --draft      # footer "Draft, not for circulation" (the default for any other source)
    python -I build.py --internal   # also source notes, [CHECK: ...] marks, working sections
    python -I build.py --no-pdf     # write paper.tex only

Standard library only. The markdown source and the figure folder are read, never written.
Everything is written next to this file: paper.tex, paper.pdf, paper.log, figures/ (copies).

What the converter does
  * headings, paragraphs, bold/italic, inline code, links, ordered/unordered nested lists,
    fenced code, block quotes, pipe tables (booktabs; wrapped with tabularx or longtable and a
    smaller font when they would be wider than the page), unicode symbols;
  * figures: files figN_*.pdf in the figure folder, captions from captions.md
    ("**Figure N. Title.** text") and from figN_caption.md next to this file (these win);
    Figure 1 is drawn by fig1_schema.tex here (tectonic -o ..\docs\figures fig1_schema.tex); a figure is placed after the block that first mentions
    "Figure N", else at the section whose heading matches its title in the draft's "Figures"
    list, else before the references. A figure with no file gets a placeholder box;
  * left out unless --internal: HTML comments, text between the title and the first section,
    [CHECK: ...]-style marks, sections whose heading looks internal (see INTERNAL_HEADINGS),
    the "Figures" planning section, and the reading-status column of the references table.
"""
import argparse
import datetime
import math
import os
import re
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEF_SRC = os.path.normpath(os.path.join(HERE, '..', 'docs', 'manuscript.md'))
DEF_FIGDIR = os.path.normpath(os.path.join(HERE, '..', 'docs', 'figures'))
DEF_TECTONIC = 'tectonic'
TECTONIC_TIMEOUT_S = 300

# Headings (any level) whose whole section is internal working material.
INTERNAL_HEADINGS = (r'checks?\s+outstanding|outstanding\s+checks?|\bto-?\s?do\b|notes?\s+to\s+self|'
                     r'\beditorial\b|\binternal\b|open\s+(questions|issues|items)|\bscratch\b|'
                     r'change\s?log|revision\s+(notes|history)|working\s+notes')
FIGURE_PLAN_HEADING = r'^figures?(\s+and\s+tables)?$|^figure\s+(plan|list|legends?)$|^list\s+of\s+figures$'
REFERENCES_HEADING = r'^(references|bibliography|literature(\s+cited)?)\b'
ABSTRACT_HEADING = r'^(abstract|summary)$'
# Inline editorial marks: [CHECK: ...], [SMELL: ...], [TODO ...] ...
MARK_RE = re.compile(r'\[(?:CHECK|SMELL|TODO|FIXME|NOTE|XXX|TBD|QUERY)\b[^\]]*\]')

WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)


# --------------------------------------------------------------------------------------
# characters
# --------------------------------------------------------------------------------------
LATEX_SPECIAL = {
    '\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_',
    '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
}
SUPERS = dict(zip('\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b\u207f',
                  ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '+', r'\ensuremath{-}', 'n']))
SUBS = dict(zip('\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089', '0123456789'))


def uni(ch):
    """LaTeX for one non-ASCII character (fonts: TeX Gyre Pagella text and math)."""
    o = ord(ch)
    if ch == '\u00a0':
        return '~'
    if ch in '\u202f\u2009\u200a':
        return r'\,'
    if ch in '\u200b\ufeff':
        return ''
    if ch == '\u00b5':                       # micro sign -> the text font's mu
        return '\u00b5'
    if ch in SUPERS and o > 0xff:
        return r'\textsuperscript{%s}' % SUPERS[ch]
    if ch in SUBS:
        return r'\textsubscript{%s}' % SUBS[ch]
    if 0x0370 <= o <= 0x03ff or 0x2190 <= o <= 0x23ff or 0x27c0 <= o <= 0x29ff or 0x2a00 <= o <= 0x2bff \
            or 0x1d400 <= o <= 0x1d7ff or 0x2100 <= o <= 0x214f:
        return r'\ensuremath{%s}' % ch       # Greek, arrows, operators: from the math font
    return ch                                # Latin with accents, dashes, quotes: text font


def esc(text):
    """Escape running text. A slash or underscore inside a word may break the line."""
    out = []
    n = len(text)
    for i, ch in enumerate(text):
        if ch in LATEX_SPECIAL:
            out.append(LATEX_SPECIAL[ch])
            if ch == '_' and i + 1 < n and text[i + 1].isalnum():
                out.append(r'\allowbreak{}')
        elif ch == '/' and 0 < i < n - 1 and text[i - 1].isalnum() and text[i + 1].isalnum():
            out.append(r'/\allowbreak{}')
        elif ord(ch) > 126:
            out.append(uni(ch))
        else:
            out.append(ch)
    return ''.join(out)


def code_tex(s):
    out = []
    n = len(s)
    for i, ch in enumerate(s):
        if ch in LATEX_SPECIAL:
            out.append(LATEX_SPECIAL[ch])
        elif ch == '-':
            out.append('-{}')
        elif ch in "'\"`":
            out.append({"'": r'\textquotesingle{}', '"': r'\textquotedbl{}', '`': r'\textasciigrave{}'}[ch])
        elif ord(ch) > 126:
            out.append(uni(ch))
        else:
            out.append(ch)
        if ch in '/_' and i + 1 < n and s[i + 1].isalnum():
            out.append(r'\allowbreak{}')
        elif ch == '-' and 0 < i < n - 1 and s[i - 1].isalnum() and s[i + 1].isalnum() and n > 24:
            out.append(r'\allowbreak{}')
    return r'\code{%s}' % ''.join(out)


# --------------------------------------------------------------------------------------
# inline markdown
# --------------------------------------------------------------------------------------
PUA = 0xE000
# control characters standing for markup while the text is escaped
B_O, B_C, I_O, I_C, M_O, M_C, BR, SB_O, SB_C, SP_O, SP_C = (
    '\x01', '\x02', '\x03', '\x04', '\x05', '\x06', '\x07', '\x0e', '\x0f', '\x10', '\x11')
OPENERS = B_O + I_O + M_O

TOKEN_RE = re.compile(
    r'(?P<esc>\\[\\`*_{}\[\]()#+\-.!|<>~$&%])'
    r'|(?P<code>(?P<tick>`+)(?P<codebody>.+?)(?<!`)(?P=tick)(?!`))'
    r'|(?P<img>!\[[^\]]*\]\([^)\s]+(?:\s+"[^"]*")?\))'
    r'|(?P<link>\[(?P<lt>[^\]]+)\]\((?P<lu>[^)\s]+)(?:\s+"[^"]*")?\))'
    r'|(?P<auto><(?P<au>https?://[^>\s]+)>)'
    r'|(?P<url>https?://[^\s<>)\]]+)'
    r'|(?P<math>\$(?=[^\s$])[^$\n]*?(?<=[^\s$\\])\$(?!\d))'
    r'|(?P<foot>\[\^[^\]]+\])'
)


class Ctx:
    def __init__(self, internal=False):
        self.internal = internal
        self.fig_labels = set()
        self.tab_labels = set()
        self.marks_removed = []
        self.comments_removed = 0


def strip_marks(text, ctx):
    """Remove (default) or keep (--internal) editorial marks such as [CHECK: ...]."""
    if ctx.internal:
        return MARK_RE.sub(lambda m: M_O + m.group(0)[1:-1] + M_C, text)

    def rm(m):
        ctx.marks_removed.append(re.sub('[-]', '`...`', m.group(0)))
        return ''
    out = MARK_RE.sub(rm, text)
    if out != text:
        out = re.sub(r'[ \t]{2,}', ' ', out)
        out = re.sub(r'\s+([.,;:)])', r'\1', out)
    return out


def url_tex(u):
    return ''.join('\\' + c if c in '%#&_{}~^\\$' else c for c in u)


def inline(text, ctx, link=True):
    """Markdown inline text -> LaTeX."""
    stash = []

    def put(tex):
        stash.append(tex)
        return chr(PUA + len(stash) - 1)

    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)

    def tok(m):
        if m.group('esc'):
            return put(esc(m.group('esc')[1]))
        if m.group('code'):
            return put(code_tex(m.group('codebody').strip() if m.group('codebody').strip() else m.group('codebody')))
        if m.group('img'):
            warn('inline image not supported, shown as text: %s' % m.group('img')[:60])
            return put(esc(m.group('img')))
        if m.group('link'):
            u = m.group('lu')
            body = inline(m.group('lt'), ctx, link=False)
            if u.startswith('#') or not link:
                return put(body)
            return put(r'\href{%s}{%s}' % (url_tex(u), body))
        if m.group('auto'):
            return put(r'\url{%s}' % url_tex(m.group('au')))
        if m.group('url'):
            u = m.group('url')
            tail = ''
            while u and u[-1] in '.,;:!?\'"':
                tail = u[-1] + tail
                u = u[:-1]
            return put(r'\url{%s}' % url_tex(u)) + tail
        if m.group('math'):
            return put(m.group('math'))
        if m.group('foot'):
            warn('footnote syntax not supported, kept as text: %s' % m.group('foot'))
            return put(esc(m.group('foot')))
        return m.group(0)

    text = TOKEN_RE.sub(tok, text)
    text = strip_marks(text, ctx)

    # simple HTML
    text = re.sub(r'<br\s*/?>', BR, text, flags=re.I)
    text = re.sub(r'<sub>(.*?)</sub>', SB_O + r'\1' + SB_C, text, flags=re.I)
    text = re.sub(r'<sup>(.*?)</sup>', SP_O + r'\1' + SP_C, text, flags=re.I)

    # emphasis
    text = re.sub(r'\*\*\*(?=\S)(.+?)(?<=\S)\*\*\*', B_O + I_O + r'\1' + I_C + B_C, text)
    text = re.sub(r'\*\*(?=\S)(.+?)(?<=\S)\*\*', B_O + r'\1' + B_C, text)
    text = re.sub(r'(?<!\w)__(?=\S)(.+?)(?<=\S)__(?!\w)', B_O + r'\1' + B_C, text)
    text = re.sub(r'(?<!\*)\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?!\*)', I_O + r'\1' + I_C, text)
    text = re.sub(r'(?<!\w)_(?=[^\s_])([^_]+?)(?<=[^\s_])_(?!\w)', I_O + r'\1' + I_C, text)
    text = re.sub(r'~~(?=\S)(.+?)(?<=\S)~~', r'\1', text)

    # arrows, relations, dashes, minus signs
    text = text.replace('<->', '\u2194').replace('<=>', '\u21d4')
    text = re.sub(r'-{1,2}>', '\u2192', text)
    text = re.sub(r'(?<=\s)<-{1,2}(?=\s)', '\u2190', text)
    text = re.sub(r'(?<=\s)=>(?=\s)', '\u21d2', text)
    text = text.replace('>=', '\u2265').replace('<=', '\u2264').replace('!=', '\u2260')
    text = text.replace('+/-', '\u00b1')
    text = re.sub(r'(?<=\s)---(?=\s)', '\u2014', text)
    text = re.sub(r'(?<=\s)--(?=\s)', '\u2013', text)
    text = re.sub(r'(?<=\w)---(?=\w)', '\u2014', text)
    text = re.sub(r'(?<![\w.)\]\-\u2212])-(?=\.?\d)', '\u2212', text)          # -0.07, -45 mV
    text = re.sub(r'(?<=\d[eE])-(?=\d)', '\u2212', text)                        # 9e-13
    text = re.sub(r'(?<=[)\]\d]) - (?=[\w(])', ' \u2212 ', text)                 # f(a) - f(b)
    text = re.sub(r'(?<!\w)(\w) - (?=[\w(])', '\\1 \u2212 ', text)               # d - theta
    text = re.sub(r'(?<![\w/.\-])((?:\d+:)?\d+)-(\d+)(?![\w/\-]|\.\d)', '\\1\u2013\\2', text)   # 210-219

    # quotes
    text = re.sub(r'(^|[\s(\[{/\u2014\u2013' + OPENERS + r'])"', '\\1\u201c', text)
    text = text.replace('"', '\u201d')
    text = re.sub(r"(^|[\s(\[{\u201c" + OPENERS + r"])'(?=\w)", '\\1\u2018', text)
    text = text.replace("'", '\u2019')

    # references to figures and tables; ties
    def ref(m):
        word, num = m.group(1), m.group(2)
        kind = 'fig' if word.lower().startswith('fig') else 'tab'
        labels = ctx.fig_labels if kind == 'fig' else ctx.tab_labels
        if link and int(num) in labels:
            return put(r'\hyperref[%s:%s]{%s~%s}' % (kind, num, esc(word), num))
        return word + '\u00a0' + num
    text = re.sub(r'\b(Figures?|Figs?\.|Tables?)\s+(\d+)\b', ref, text)
    text = re.sub(r'\b([Ss]ections?|Eqs?\.|Equations?|[Pp]anels?|[Ss]teps?)\s+(?=\d)', '\\1\u00a0', text)
    text = re.sub(r'(?<=\d)\s?%', '\u202f%', text)
    text = re.sub(r'(?<=\d) (?=(?:mV|ms|Hz|kHz|s|nm|\u00b5m|mm|GB|MB|pt)\b)', '\u00a0', text)

    out = esc(text)
    for a, b in ((B_O, r'\textbf{'), (B_C, '}'), (I_O, r'\emph{'), (I_C, '}'), (M_O, r'\edmark{'), (M_C, '}'),
                 (BR, r'\newline{}'), (SB_O, r'\textsubscript{'), (SB_C, '}'), (SP_O, r'\textsuperscript{'),
                 (SP_C, '}')):
        out = out.replace(a, b)
    out = re.sub('[\ue000-\uf8ff]', lambda m: stash[ord(m.group(0)) - PUA], out)
    return out


def plain(text, ctx=None):
    """Roughly the printed characters of a piece of markdown, for width estimates and matching."""
    t = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    if ctx is not None and not ctx.internal:
        t = MARK_RE.sub('', t)
    t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t)
    t = t.replace('->', '\u2192')
    t = re.sub(r'[`*]', '', t)
    return re.sub(r'\s+', ' ', t).strip()


# --------------------------------------------------------------------------------------
# block parser
# --------------------------------------------------------------------------------------
ITEM_RE = re.compile(r'^(\s*)([-*+]|\d{1,3}[.)])(\s+)(\S.*)?$')
FENCE_RE = re.compile(r'^\s*(```+|~~~+)\s*([\w+-]*)\s*$')
HEAD_RE = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
HR_RE = re.compile(r'^\s*([-*_])(\s*\1){2,}\s*$')
SEP_RE = re.compile(r'^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$')
IMG_RE = re.compile(r'^\s*!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)\s*$')


def indent_of(s):
    return len(s) - len(s.lstrip(' '))


def split_row(line):
    s = line.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|') and not s.endswith('\\|'):
        s = s[:-1]
    cells, cur, incode, i = [], '', False, 0
    while i < len(s):
        ch = s[i]
        if ch == '`':
            incode = not incode
            cur += ch
        elif ch == '\\' and i + 1 < len(s) and s[i + 1] == '|':
            cur += '|'
            i += 1
        elif ch == '|' and not incode:
            cells.append(cur.strip())
            cur = ''
        else:
            cur += ch
        i += 1
    cells.append(cur.strip())
    return cells


def is_table_start(lines, i):
    return ('|' in lines[i] and i + 1 < len(lines) and '|' in lines[i + 1] and '-' in lines[i + 1]
            and SEP_RE.match(lines[i + 1]) is not None)


def block_start(lines, i):
    ln = lines[i]
    return bool(HEAD_RE.match(ln) or FENCE_RE.match(ln) or HR_RE.match(ln) or ln.lstrip().startswith('<!--')
                or ln.lstrip().startswith('>') or is_table_start(lines, i))


def parse_list(lines, i):
    m = ITEM_RE.match(lines[i])
    base = len(m.group(1))
    ordered = m.group(2)[0].isdigit()
    start = int(m.group(2)[:-1]) if ordered else 1
    items = []
    n = len(lines)
    while i < n:
        m = ITEM_RE.match(lines[i])
        if not m or len(m.group(1)) != base or m.group(2)[0].isdigit() != ordered:
            break
        cind = base + len(m.group(2)) + (len(m.group(3)) if len(m.group(3)) <= 4 else 1)
        buf = [m.group(4) or '']
        i += 1
        while i < n:
            ln = lines[i]
            if not ln.strip():
                j = i
                while j < n and not lines[j].strip():
                    j += 1
                if j < n and indent_of(lines[j]) >= cind:
                    buf.extend([''] * (j - i))
                    i = j
                    continue
                break
            ind = indent_of(ln)
            if ind >= cind:
                buf.append(ln[cind:])
                i += 1
                continue
            mm = ITEM_RE.match(ln)
            if mm and len(mm.group(1)) <= base:
                break
            if mm:
                buf.append(ln.lstrip())
                i += 1
                continue
            if block_start(lines, i) or buf[-1] == '':
                break
            buf.append(ln.strip())
            i += 1
        items.append(parse_blocks(buf))
        j = i
        while j < n and not lines[j].strip():
            j += 1
        mm = ITEM_RE.match(lines[j]) if j < n else None
        if mm and len(mm.group(1)) == base and mm.group(2)[0].isdigit() == ordered:
            i = j
            continue
        break
    return {'t': 'list', 'ordered': ordered, 'start': start, 'items': items}, i


def parse_blocks(lines):
    """lines -> list of block dicts with key 't'."""
    lines = list(lines)
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if ln.lstrip().startswith('<!--'):
            j, buf = i, []
            while j < n:
                buf.append(lines[j])
                if '-->' in lines[j]:
                    break
                j += 1
            m = re.match(r'\s*<!--(.*?)(?:-->(.*))?$', '\n'.join(buf), re.S)
            blocks.append({'t': 'comment', 'text': re.sub(r'\s+', ' ', m.group(1)).strip()})
            rest = (m.group(2) or '').strip()
            if rest and j < n:
                lines[j] = rest
                i = j
            else:
                i = j + 1
            continue
        m = FENCE_RE.match(ln)
        if m:
            fence = m.group(1)
            j, buf = i + 1, []
            while j < n and not lines[j].strip().startswith(fence[:3]):
                buf.append(lines[j])
                j += 1
            blocks.append({'t': 'code', 'text': '\n'.join(buf)})
            i = j + 1
            continue
        m = HEAD_RE.match(ln)
        if m:
            blocks.append({'t': 'head', 'level': len(m.group(1)), 'text': m.group(2)})
            i += 1
            continue
        if HR_RE.match(ln):
            blocks.append({'t': 'hr'})
            i += 1
            continue
        if is_table_start(lines, i):
            header = split_row(ln)
            aligns = []
            for c in split_row(lines[i + 1]):
                c = c.strip()
                aligns.append('c' if c.startswith(':') and c.endswith(':') else 'r' if c.endswith(':') else 'l')
            rows = []
            j = i + 2
            while j < n and lines[j].strip() and '|' in lines[j]:
                rows.append(split_row(lines[j]))
                j += 1
            ncol = len(header)
            rows = [(r + [''] * ncol)[:ncol] for r in rows]
            aligns = (aligns + ['l'] * ncol)[:ncol]
            blocks.append({'t': 'table', 'header': header, 'rows': rows, 'aligns': aligns})
            i = j
            continue
        if ln.lstrip().startswith('>'):
            buf = []
            while i < n and lines[i].strip() and (lines[i].lstrip().startswith('>') or buf):
                buf.append(re.sub(r'^\s*>\s?', '', lines[i]))
                i += 1
            blocks.append({'t': 'quote', 'blocks': parse_blocks(buf)})
            continue
        if ITEM_RE.match(ln):
            blk, i = parse_list(lines, i)
            blocks.append(blk)
            continue
        m = IMG_RE.match(ln)
        if m:
            blocks.append({'t': 'image', 'alt': m.group(1), 'path': m.group(2)})
            i += 1
            continue
        # paragraph
        buf = [ln.strip()]
        i += 1
        while i < n and lines[i].strip():
            if block_start(lines, i):
                break
            mm = ITEM_RE.match(lines[i])
            if mm and (not mm.group(2)[0].isdigit() or mm.group(2)[:-1] == '1') and mm.group(4):
                break
            if re.match(r'^\s*(=+|-+)\s*$', lines[i]) and len(buf) == 1:     # setext heading
                blocks.append({'t': 'head', 'level': 1 if '=' in lines[i] else 2, 'text': buf[0]})
                buf = []
                i += 1
                break
            buf.append(lines[i].strip())
            i += 1
        if buf:
            blocks.append({'t': 'para', 'text': ' '.join(buf)})
    return blocks


def block_text(b):
    """Raw markdown text of a block, for finding mentions."""
    t = b['t']
    if t == 'para':
        return b['text']
    if t == 'list':
        return ' '.join(block_text(x) for it in b['items'] for x in it)
    if t == 'quote':
        return ' '.join(block_text(x) for x in b['blocks'])
    if t == 'table':
        return ' '.join(b['header'] + [c for r in b['rows'] for c in r])
    return ''


# --------------------------------------------------------------------------------------
# tables
# --------------------------------------------------------------------------------------
NARROW = set("iljtfrI.,:;'|!()[] ")
WIDE = set('mwMW@%')


def em_width(s):
    """Estimated width of a string in em of the current font (Pagella)."""
    w = 0.0
    for ch in s:
        if ch == ' ':
            w += 0.25
        elif ch in NARROW:
            w += 0.31
        elif ch in WIDE:
            w += 0.85
        elif ch.isdigit():
            w += 0.5
        elif ch.isupper():
            w += 0.69
        elif ch in '+-=<>\u2192\u2212\u00b1':
            w += 0.61
        else:
            w += 0.51
    return w


def atoms(s):
    """Unbreakable pieces of a cell: words; long words may also break at / _ and hyphens."""
    out = []
    for wd in s.split():
        if len(wd) > 14:
            out.extend(p for p in re.split(r'(?<=[/_\-])', wd) if p)
        else:
            out.append(wd)
    return out or ['']


TABLE_SIZES = (('small', 10.0, 5.0), ('footnotesize', 9.0, 4.0), ('scriptsize', 8.0, 3.0))


def render_table(b, ctx, geom, caption=None, num=None):
    header, rows, aligns = b['header'], b['rows'], b['aligns']
    ncol = len(header)
    ptext = [[plain(c, ctx) for c in header]] + [[plain(c, ctx) for c in r] for r in rows]
    is_code = [[c.strip().startswith('`') and c.strip().endswith('`') for c in r] for r in [header] + rows]
    tw = geom['tw']

    def cellw(r, c, pt):          # code is set in a wider face
        return em_width(ptext[r][c]) * pt * (1.12 if is_code[r][c] else 1.0)

    choice = None
    for name, pt, sep in TABLE_SIZES:
        nat = [max(cellw(r, c, pt) for r in range(len(ptext))) for c in range(ncol)]
        if sum(nat) * 1.04 + 2 * sep * (ncol - 1) <= tw:
            choice = ('fit', name, sep, None, 1)
            break
    if choice is None:
        best = None
        for name, pt, sep in TABLE_SIZES:
            avail = tw - 2 * sep * (ncol - 1)
            nat = [max(cellw(r, c, pt) for r in range(len(ptext))) * 1.04 for c in range(ncol)]
            mn = [max(em_width(a) * pt for r in range(len(ptext)) for a in atoms(ptext[r][c])) * 1.08 + 1.0
                  for c in range(ncol)]
            mn = [min(a, b_) for a, b_ in zip(mn, nat)]
            if sum(mn) > avail:
                if name != TABLE_SIZES[-1][0]:
                    continue
                warn('table with %d columns is too wide even at the smallest size; expect overfull cells' % ncol)
                mn = [m * avail / sum(mn) for m in mn]
            spare = avail - sum(mn)
            want = [max(a - m, 0.0) for a, m in zip(nat, mn)]
            tot = sum(want) or 1.0
            w = [m + spare * x / tot for m, x in zip(mn, want)]
            nlines = [max(int(math.ceil(cellw(r, c, pt) * 1.12 / w[c])) or 1 for c in range(ncol))
                      for r in range(len(ptext))]
            body_max = max(nlines[1:]) if len(nlines) > 1 else 1
            cand = ('wrap', name, sep, w, sum(nlines))
            if best is None or body_max < best[0]:
                best = (body_max, cand)
            if body_max <= 3:
                break
        choice = best[1]

    mode, size, sep, widths, est_lines = choice
    if mode == 'fit':
        est_lines = len(ptext)
    long_table = est_lines > 42

    def cell(c):
        t = inline(c, ctx)
        return '{}' + t if t.startswith('[') else t

    def row(cells):
        return ' & '.join(cell(c) for c in cells) + r' \\'

    head = row(header)
    body = ('\n' if mode == 'fit' else '\n\\addlinespace[2pt]\n').join(row(r) for r in rows)
    al = {'l': r'\RaggedRight', 'c': r'\Centering', 'r': r'\RaggedLeft'}
    al = dict((k, v + r'\hyphenpenalty=4000\exhyphenpenalty=1500 ') for k, v in al.items())
    cap = ''
    if caption is not None:
        cap = (r'\setcounter{table}{%d}' % (num - 1) if num else '') + r'\caption{%s}' % caption
        if num:
            cap += r'\label{tab:%d}' % num
    out = []
    pre = r'\%s\setlength{\tabcolsep}{%gpt}\renewcommand{\arraystretch}{1.12}' % (size, sep)
    if long_table:
        if mode == 'fit':
            spec = '@{}' + ''.join(aligns) + '@{}'
        else:
            avail = tw - 2 * sep * (ncol - 1)
            spec = '@{}' + ''.join(r'>{%s\arraybackslash}p{%.4f\dimexpr\linewidth-%g\tabcolsep\relax}'
                                   % (al[a], w / avail, 2 * (ncol - 1)) for a, w in zip(aligns, widths)) + '@{}'
        out.append(r'\begingroup' + pre)
        out.append(r'\begin{longtable}{%s}' % spec)
        if cap:
            out.append(cap + r'\\')
        out.append(r'\toprule' + '\n' + head + '\n' + r'\midrule' + '\n' + r'\endhead')
        out.append(r'\bottomrule' + '\n' + r'\endfoot')
        out.append(body)
        out.append(r'\end{longtable}' + '\n' + r'\endgroup')
        return '\n'.join(out)
    if mode == 'fit':
        begin = r'\begin{tabular}{@{}%s@{}}' % ''.join(aligns)
        end = r'\end{tabular}'
    else:
        avail = sum(widths)
        spec = ''.join(r'>{\hsize=%.4f\hsize\linewidth=\hsize %s\arraybackslash}X' % (w / avail * ncol, al[a])
                       for a, w in zip(aligns, widths))
        begin = r'\begin{tabularx}{\linewidth}{@{}%s@{}}' % spec
        end = r'\end{tabularx}'
    inner = '\n'.join([begin, r'\toprule', head, r'\midrule', body, r'\bottomrule', end])
    if caption is not None:
        return '\n'.join([r'\begin{table}[!htbp]', r'\centering', cap, pre, inner, r'\end{table}'])
    return '\n'.join([r'\begin{center}', pre, inner, r'\end{center}'])


# --------------------------------------------------------------------------------------
# blocks -> LaTeX
# --------------------------------------------------------------------------------------
def render_blocks(blocks, ctx, geom, tight=False):
    out = []
    i = 0
    while i < len(blocks):
        b = blocks[i]
        t = b['t']
        if t == 'para':
            # "Table N. caption" directly above a table is its caption
            m = re.match(r'^\*{0,2}Table\s+(\d+)[.:]\*{0,2}\s*(.*)$', b['text'], re.S)
            j = i + 1
            while j < len(blocks) and blocks[j]['t'] == 'comment':
                j += 1
            if m and j < len(blocks) and blocks[j]['t'] == 'table':
                out.append(render_table(blocks[j], ctx, geom, caption=inline(m.group(2), ctx, link=False),
                                        num=int(m.group(1))))
                i = j + 1
                continue
            tex = inline(b['text'], ctx)
            if tex.strip():
                out.append(tex)
        elif t == 'list':
            env = 'enumerate' if b['ordered'] else 'itemize'
            opt = '[start=%d]' % b['start'] if b['ordered'] and b['start'] != 1 else ''
            parts = [r'\begin{%s}%s' % (env, opt)]
            for it in b['items']:
                body = render_blocks(it, ctx, geom, tight=True)
                parts.append(r'\item ' + ('{}' if body.startswith('[') else '') + body)
            parts.append(r'\end{%s}' % env)
            out.append('\n'.join(parts))
        elif t == 'table':
            out.append(render_table(b, ctx, geom))
        elif t == 'code':
            out.append('\\begin{Verbatim}[fontsize=\\small,xleftmargin=1.5em]\n%s\n\\end{Verbatim}' % b['text'])
        elif t == 'quote':
            out.append('\\begin{quote}\n%s\n\\end{quote}' % render_blocks(b['blocks'], ctx, geom))
        elif t == 'hr':
            out.append(r'\par\medskip\noindent\hfil\rule{0.3\linewidth}{0.4pt}\hfil\par\medskip')
        elif t == 'comment':
            if ctx.internal:
                txt = b['text']
                txt = re.sub(r'^sources?:\s*', '', txt, flags=re.I)
                lead = 'Sources: ' if txt != b['text'] else 'Comment: '
                out.append(r'\srcnote{\textbf{%s}%s}' % (lead, inline(txt, ctx, link=False)))
            else:
                ctx.comments_removed += 1
        elif t == 'image':
            warn('image block %r is not one of the numbered figures; included as an unnumbered graphic' % b['path'])
            out.append('\\begin{center}\\includegraphics[width=0.8\\linewidth]{%s}\\end{center}'
                       % b['path'].replace('\\', '/'))
        elif t == 'head':
            lvl = b['level']
            cmd = {1: 'section', 2: 'section', 3: 'subsection', 4: 'subsubsection'}.get(lvl, 'paragraph')
            out.append(r'\%s{%s}' % (cmd, inline(b['text'], ctx, link=False)))
        i += 1
    return '\n\n'.join(out)


# --------------------------------------------------------------------------------------
# figures
# --------------------------------------------------------------------------------------
def read_captions(path):
    caps = {}
    if not path or not os.path.isfile(path):
        return caps
    with open(path, encoding='utf-8') as f:
        text = f.read()
    for para in re.split(r'\n\s*\n', text):
        para = ' '.join(x.strip() for x in para.strip().splitlines())
        m = re.match(r'^\*\*Fig(?:ure|\.)?\s+(\d+)[.:]?\s*(.*?)\*\*\s*(.*)$', para, re.S)
        if m:
            caps[int(m.group(1))] = (m.group(2).strip(), m.group(3).strip())
    return caps


def find_figure_files(figdir):
    files = {}
    if not os.path.isdir(figdir):
        return files
    rank = {'.pdf': 0, '.png': 1, '.jpg': 2, '.jpeg': 2}
    for name in sorted(os.listdir(figdir)):
        m = re.match(r'^fig(?:ure)?[_\-]?0*(\d+)(?:[_\-.].*)?(\.pdf|\.png|\.jpe?g)$', name, re.I)
        if not m:
            continue
        num, ext = int(m.group(1)), m.group(2).lower()
        if num not in files or rank[ext] < rank[os.path.splitext(files[num])[1].lower()]:
            files[num] = name
    return files


def aspect_ratio(path):
    """height / width of a PDF (first MediaBox) or PNG; None if unknown."""
    try:
        with open(path, 'rb') as f:
            data = f.read()
        if path.lower().endswith('.pdf'):
            m = re.search(rb'/MediaBox\s*\[\s*([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s*\]', data)
            if m:
                x0, y0, x1, y1 = (float(v) for v in m.groups())
                return (y1 - y0) / (x1 - x0)
        elif data[:8] == b'\x89PNG\r\n\x1a\n':
            w, h = struct.unpack('>II', data[16:24])
            return h / float(w)
    except (OSError, ValueError, ZeroDivisionError):
        pass
    return None


def figure_plan(blocks):
    """Numbered list of the draft's Figures section -> {n: (title, rest)}."""
    plan = {}
    for b in blocks:
        if b['t'] == 'list' and b['ordered']:
            for k, it in enumerate(b['items']):
                txt = ' '.join(block_text(x) for x in it).strip()
                m = re.match(r'^\*\*(.+?)\*\*\s*(.*)$', txt, re.S)
                plan[b['start'] + k] = (m.group(1).strip(), m.group(2).strip()) if m else ('', txt)
    return plan


def render_figure(num, fname, cap, ctx, geom):
    title, rest = cap
    title_tex = inline(title, ctx, link=False)
    rest_tex = inline(rest, ctx, link=False)
    full = (r'\textbf{%s}' % title_tex if title_tex else '') + (' ' + rest_tex if rest_tex else '')
    full = full.strip() or 'Caption not yet written.'
    setc = r'\setcounter{figure}{%d}' % (num - 1)
    label = r'\label{fig:%d}' % num
    if fname is None:
        return '\n'.join([r'\begin{figure}[tbp]', r'\centering',
                          r'\figplaceholder{%d}{This figure has not been drawn yet.}' % num,
                          setc + r'\caption{%s}%s' % (full, label), r'\end{figure}'])
    th, tw = geom['th'], geom['tw']
    aspect = aspect_ratio(os.path.join(geom['figsrc'], fname)) or 0.75
    cap_lines = math.ceil(len(plain(title + " " + rest)) / 125.0) + 1
    cap_h = cap_lines * 11.0 + 14.0
    fig_h = tw * aspect
    path = 'figures/' + fname
    if fig_h + cap_h <= 0.97 * th:
        opts = r'width=\linewidth,height=%.0fpt,keepaspectratio' % max(0.97 * th - cap_h, 0.25 * th)
        return '\n'.join([r'\begin{figure}[tbp]', r'\centering', r'\includegraphics[%s]{%s}' % (opts, path),
                          setc + r'\caption{%s}%s' % (full, label), r'\end{figure}'])
    room = 0.96 * th - cap_h
    if room >= 0.80 * fig_h:
        opts = r'width=\linewidth,height=%.0fpt,keepaspectratio' % room
        return '\n'.join([r'\begin{figure}[p]', r'\centering', r'\includegraphics[%s]{%s}' % (opts, path),
                          setc + r'\caption{%s}%s' % (full, label), r'\end{figure}'])
    # figure and legend do not fit on one page: figure on a page of its own, legend on the next
    opts = r'width=\linewidth,height=0.88\textheight,keepaspectratio'
    first = r'\textbf{%s} (Legend on the next page.)' % title_tex
    return '\n'.join([r'\begin{figure}[p]', r'\centering', r'\includegraphics[%s]{%s}' % (opts, path),
                      setc + r'\caption[]{%s}%s' % (first, label), r'\end{figure}',
                      r'\begin{figure}[tp]', setc + r'\caption[]{(legend) %s}' % full, r'\end{figure}'])


# --------------------------------------------------------------------------------------
# document assembly
# --------------------------------------------------------------------------------------
def convert(md, captions, figfiles, geom, args):
    ctx = Ctx(internal=args.internal)
    md = md.replace('\r\n', '\n').replace('\r', '\n').lstrip('\ufeff')
    blocks = parse_blocks([ln.expandtabs(4) for ln in md.split('\n')])

    internal_re = re.compile('|'.join([INTERNAL_HEADINGS] + list(args.exclude_heading or [])), re.I)

    # ---- split into title, front matter, sections ----
    title = None
    front, sections = [], []        # sections: {'level','text','blocks','kind'}
    for b in blocks:
        if b['t'] == 'head':
            if title is None and b['level'] == 1 and not sections and not front:
                title = b['text']
                continue
            sections.append({'level': b['level'], 'text': b['text'], 'blocks': [], 'kind': 'body'})
        elif sections:
            sections[-1]['blocks'].append(b)
        else:
            front.append(b)
    if title is None:
        title = 'Untitled'
        warn('no level-1 heading found for the title')

    # ---- classify sections; an internal heading takes its subsections with it ----
    excluded = []
    skip_level = None
    for s in sections:
        head = plain(s['text'])
        if skip_level is not None and s['level'] > skip_level:
            s['kind'] = 'internal'
            continue
        skip_level = None
        if internal_re.search(head):
            s['kind'] = 'internal'
            skip_level = s['level']
        elif re.match(FIGURE_PLAN_HEADING, head, re.I):
            s['kind'] = 'figplan'
        elif re.match(ABSTRACT_HEADING, head, re.I) and not any(x['kind'] == 'abstract' for x in sections):
            s['kind'] = 'abstract'
        elif re.match(REFERENCES_HEADING, head, re.I):
            s['kind'] = 'refs'

    plan = {}
    for s in sections:
        if s['kind'] == 'figplan':
            plan.update(figure_plan(s['blocks']))

    def included(s):
        return ctx.internal or s['kind'] not in ('internal', 'figplan')

    # ---- which figures and tables exist (for links) ----
    mention_re = re.compile(r'\bFig(?:ure|\.)?s?\s+(\d+)')
    fignums = set(captions) | set(figfiles) | set(plan)
    for s in sections:
        if included(s) and s['kind'] not in ('figplan',):
            for b in s['blocks']:
                fignums.update(int(x) for x in mention_re.findall(block_text(b)))
                if b['t'] == 'para':
                    m = re.match(r'^\*{0,2}Table\s+(\d+)[.:]', b['text'])
                    if m:
                        ctx.tab_labels.add(int(m.group(1)))
    ctx.fig_labels = set(fignums)

    # ---- front matter (between title and first heading): author line dropped, rest internal ----
    front_tex = ''
    notes = [b for b in front if not (b['t'] == 'para' and re.match(r'^(authors?|date|affiliations?)\s*:', b['text'], re.I))]
    if notes:
        if ctx.internal:
            front_tex = '\\begin{internalnote}\n%s\n\\end{internalnote}' % render_blocks(notes, ctx, geom)
        else:
            excluded.append('front matter between the title and the first section (%d block%s)'
                            % (len(notes), '' if len(notes) == 1 else 's'))

    # ---- render sections into entries ----
    entries = []        # {'tex', 'raw', 'head': plain heading or None, 'refs': bool}
    abstract_tex = ''
    for s in sections:
        if not included(s):
            excluded.append('section "%s"' % plain(s['text']))
            continue
        if s['kind'] == 'abstract':
            abstract_tex = '\\begin{abstract}\n\\noindent %s\n\\end{abstract}' % render_blocks(s['blocks'], ctx, geom)
            continue
        head_text = s['text']
        blks = s['blocks']
        if s['kind'] == 'refs' and not ctx.internal:
            m = re.match(REFERENCES_HEADING, plain(head_text), re.I)
            short = plain(head_text)[:m.end()]
            if short != plain(head_text):
                excluded.append('heading "%s" shortened to "%s"' % (plain(head_text), short))
            head_text = short
        cmd = {1: 'section', 2: 'section', 3: 'subsection', 4: 'subsubsection'}.get(s['level'], 'paragraph')
        entries.append({'tex': r'\%s{%s}' % (cmd, inline(head_text, ctx, link=False)), 'raw': '',
                        'head': plain(head_text), 'refs': s['kind'] == 'refs',
                        'scan': False})
        if s['kind'] == 'refs' and not ctx.internal:
            status_tables = [b for b in blks if b['t'] == 'table' and len(b['header']) >= 2
                             and any(re.search(r'status|read|notes?', plain(h), re.I) for h in b['header'][1:])]
            if status_tables:
                items = []
                for tb in status_tables:
                    for r in tb['rows']:
                        tex = inline(r[0], ctx)
                        if tex.strip():
                            items.append(r'\item ' + ('{}' if tex.startswith('[') else '') + tex)
                entries.append({'tex': '\\begin{reflist}\n%s\n\\end{reflist}' % '\n'.join(items), 'raw': '',
                                'head': None, 'refs': True, 'scan': False})
                excluded.append('references: reading-status column and the notes around the table '
                                '(the first column is printed as a list)')
                for b in blks:
                    if b['t'] == 'comment':
                        ctx.comments_removed += 1
                continue
        # one entry per top-level block (a table caption stays with its table)
        i = 0
        scan = s['kind'] != 'figplan'
        while i < len(blks):
            j = i + 1
            if blks[i]['t'] == 'para' and re.match(r'^\*{0,2}Table\s+\d+[.:]', blks[i]['text']):
                k = j
                while k < len(blks) and blks[k]['t'] == 'comment':
                    k += 1
                if k < len(blks) and blks[k]['t'] == 'table':
                    j = k + 1
            tex = render_blocks(blks[i:j], ctx, geom)
            if tex.strip():
                entries.append({'tex': tex, 'raw': ' '.join(block_text(b) for b in blks[i:j]), 'head': None,
                                'refs': s['kind'] == 'refs', 'scan': scan})
            i = j

    # ---- place figures ----
    placed = {}
    for idx, e in enumerate(entries):
        if e['scan']:
            for x in mention_re.findall(e['raw']):
                placed.setdefault(int(x), idx)
    how = {}
    for num in sorted(fignums):
        if num in placed:
            how[num] = 'after its first mention'
            continue
        titles = [re.sub(r'[^a-z0-9 ]', '', plain(t).lower()).strip()
                  for t in (plan.get(num, ('', ''))[0], captions.get(num, ('', ''))[0]) if t]
        heads = [(k, e['head']) for k, e in enumerate(entries) if e['head'] and not e['refs']]
        hit = None
        for key in titles:                       # the title, as a phrase, inside a heading
            if key and hit is None:
                for k, h in heads:
                    if re.search(r'\b' + re.escape(key) + r'\b', re.sub(r'[^a-z0-9 ]', '', h.lower())):
                        hit = k
                        break
        if hit is None:                          # else the heading sharing most words with the title
            best = ((0, 0.0), None)
            for key in titles:
                kw = set(w for w in key.split() if len(w) > 3)
                for k, h in heads:
                    hw = set(w for w in re.sub(r'[^a-z0-9 ]', '', h.lower()).split() if len(w) > 3)
                    shared = len(kw & hw)
                    score = (shared, shared / float(len(hw) or 1))
                    if shared >= 3 and score[1] >= 0.5 and score > best[0]:
                        best = (score, k)
            hit = best[1]
        idx = None
        if hit is not None:
            idx = hit + 1 if hit + 1 < len(entries) and entries[hit + 1]['head'] is None else hit
            how[num] = 'in section "%s" (matched by title; not mentioned in the text)' % entries[hit]['head']
        if idx is None:
            refs = [k for k, e in enumerate(entries) if e['head'] and e['refs']]
            idx = (refs[0] - 1) if refs else len(entries) - 1
            how[num] = 'at the end of the text (not mentioned, no matching section)'
        placed[num] = idx
    after = {}
    for num in sorted(placed):
        after.setdefault(placed[num], []).append(num)

    used_files = []
    body = []
    for idx, e in enumerate(entries):
        body.append(e['tex'])
        for num in after.get(idx, []):
            fname = figfiles.get(num)
            cap = captions.get(num)
            if cap is None:
                cap = plan.get(num, ('', ''))
                if fname is not None:
                    warn('Figure %d has a file but no caption in the captions file' % num)
            if fname is None:
                warn('Figure %d has no file: placeholder box inserted (%s)' % (num, how[num]))
            else:
                used_files.append(fname)
            body.append(render_figure(num, fname, cap, ctx, geom))

    info = {'title': title, 'excluded': excluded, 'ctx': ctx, 'how': how, 'figfiles': used_files}
    return inline(title, ctx, link=False), plain(title), front_tex, abstract_tex, '\n\n'.join(body), info


def read_geometry(template):
    geom = {'tw': 455.0, 'th': 636.0}
    m = re.search(r'build\.py:\s*textwidth_pt=([\d.]+)\s+textheight_pt=([\d.]+)', template)
    if m:
        geom['tw'], geom['th'] = float(m.group(1)), float(m.group(2))
    return geom


def copy_if_changed(src, dst):
    with open(src, 'rb') as f:
        data = f.read()
    if os.path.isfile(dst):
        with open(dst, 'rb') as f:
            if f.read() == data:
                return
    with open(dst, 'wb') as f:
        f.write(data)


def check_log(logpath, limit_pt):
    """Print the typesetting problems recorded in the TeX log; return their number."""
    if not os.path.isfile(logpath):
        print('  (no log file at %s)' % logpath)
        return 0
    with open(logpath, encoding='utf-8', errors='replace') as f:
        log = f.read()
    log_joined = log.replace('\r', '')
    problems = []
    for m in re.finditer(r'Overfull \\hbox \(([\d.]+)pt too wide\)([^\n]*)', log_joined):
        if float(m.group(1)) > limit_pt:
            problems.append('overfull hbox %.1fpt%s' % (float(m.group(1)), m.group(2)))
    for m in re.finditer(r'Overfull \\vbox \(([\d.]+)pt too high\)([^\n]*)', log_joined):
        problems.append('overfull vbox %.1fpt%s' % (float(m.group(1)), m.group(2)))
    for m in re.finditer(r'Float too large for page by ([\d.]+)pt[^\n]*', log_joined):
        problems.append(m.group(0))
    missing = sorted(set(re.findall(r'Missing character: There is no (\S+)', log_joined)))
    if missing:
        problems.append('characters missing from the fonts: ' + ' '.join(ascii(c) for c in missing))
    for m in re.finditer(r'LaTeX Warning: (Reference|Hyper reference)[^\n]*undefined[^\n]*', log_joined):
        problems.append(m.group(0))
    for p in problems:
        print('  ' + p.encode('ascii', 'backslashreplace').decode('ascii'))
    return len(problems)


def main():
    ap = argparse.ArgumentParser(description='Markdown draft -> paper.tex -> paper.pdf (tectonic).')
    ap.add_argument('--src', default=DEF_SRC, help='markdown draft (read only)')
    ap.add_argument('--figdir', default=DEF_FIGDIR, help='folder with figN_*.pdf and captions.md (read only)')
    ap.add_argument('--captions', default=None, help='captions file (default: FIGDIR/captions.md)')
    ap.add_argument('--template', default=os.path.join(HERE, 'template.tex'))
    ap.add_argument('--out', default='paper', help='output name without extension (default: paper)')
    ap.add_argument('--internal', action='store_true',
                    help='include internal material: working sections, source comments, [CHECK: ...] marks')
    ap.add_argument('--exclude-heading', action='append', metavar='REGEX',
                    help='further heading pattern to treat as internal (repeatable)')
    ap.add_argument('--author', default='Ethan S. Sanders')
    ap.add_argument('--affiliation',
                    default='School of Electrical and Computer Engineering, Georgia Institute of Technology')
    ap.add_argument('--date', default=None, help='date for the footer (default: today)')
    ap.add_argument('--no-pdf', action='store_true', help='write the .tex only, do not run tectonic')
    kind = ap.add_mutually_exclusive_group()
    kind.add_argument('--final', action='store_true',
                      help='final footer ("Preprint" and the date); the default when --src is manuscript.md')
    kind.add_argument('--draft', action='store_true',
                      help='draft footer ("Draft, not for circulation"); the default for any other --src')
    ap.add_argument('--tectonic', default=None, help='path of tectonic')
    ap.add_argument('--overfull-pt', type=float, default=10.0, help='report overfull boxes wider than this')
    args = ap.parse_args()

    with open(args.src, encoding='utf-8') as f:
        md = f.read()
    with open(args.template, encoding='utf-8') as f:
        template = f.read()
    geom = read_geometry(template)
    geom['figsrc'] = args.figdir
    captions = read_captions(args.captions or os.path.join(args.figdir, 'captions.md'))
    # captions kept next to this file (figN_caption.md, e.g. for the schematic Figure 1, which is drawn in
    # TikZ from figN_*.tex here rather than by scripts/make_figures.py); they override the figure folder's
    for name in sorted(os.listdir(HERE)):
        if re.match(r'^fig\d+_caption\.md$', name, re.I):
            captions.update(read_captions(os.path.join(HERE, name)))
    figfiles = find_figure_files(args.figdir)

    title_tex, title_plain, front_tex, abstract_tex, body_tex, info = convert(md, captions, figfiles, geom, args)

    if args.date:
        date = args.date
    else:
        d = datetime.date.today()
        date = '%d %s %d' % (d.day, d.strftime('%B'), d.year)
    final = args.final or (not args.draft and not args.internal
                            and os.path.basename(args.src).lower() == 'manuscript.md')
    if final:
        footer = 'Preprint'
    else:
        footer = r'\textsc{Draft}, not for circulation' + (' (internal version)' if args.internal else '')
    fields = {'TITLE': title_tex, 'PDFTITLE': esc(title_plain), 'AUTHOR': esc(args.author),
              'AFFILIATION': esc(args.affiliation), 'DATE': esc(date), 'FOOTER': footer,
              'FRONT': front_tex, 'ABSTRACT': abstract_tex, 'BODY': body_tex}
    tex = re.sub(r'%%([A-Z]+)%%', lambda m: fields.get(m.group(1), m.group(0)), template)
    tex = ('%% Generated by build.py from %s. Do not edit; edit the draft or template.tex.\n'
           % os.path.basename(args.src)) + tex

    figout = os.path.join(HERE, 'figures')
    os.makedirs(figout, exist_ok=True)
    for name in info['figfiles']:
        copy_if_changed(os.path.join(args.figdir, name), os.path.join(figout, name))
    texpath = os.path.join(HERE, args.out + '.tex')
    with open(texpath, 'w', encoding='utf-8', newline='\n') as f:
        f.write(tex)

    ctx = info['ctx']
    print('wrote %s' % texpath)
    print('figures:')
    for num in sorted(info['how']):
        print('  Figure %d: %s, %s' % (num, figfiles.get(num, 'NO FILE (placeholder)'), info['how'][num]))
    if not args.internal:
        print('left out (use --internal to include):')
        for x in info['excluded']:
            print('  ' + x.encode('ascii', 'backslashreplace').decode('ascii'))
        print('  %d HTML comment(s)' % ctx.comments_removed)
        print('  %d editorial mark(s)%s' % (len(ctx.marks_removed), ':' if ctx.marks_removed else ''))
        for mk in ctx.marks_removed:
            print('    ' + mk[:100].encode('ascii', 'backslashreplace').decode('ascii'))
    if WARNINGS:
        print('converter warnings:')
        for w in WARNINGS:
            print('  ' + w.encode('ascii', 'backslashreplace').decode('ascii'))

    if args.no_pdf:
        return 0
    tectonic = args.tectonic or (DEF_TECTONIC if os.path.isfile(DEF_TECTONIC) else shutil.which('tectonic'))
    if not tectonic:
        print('tectonic not found; pass --tectonic PATH or use --no-pdf')
        return 2
    cmd = [tectonic, '--keep-logs', '--outdir', HERE, texpath]
    print('running tectonic (limit %d s) ...' % TECTONIC_TIMEOUT_S)
    sys.stdout.flush()
    try:
        r = subprocess.run(cmd, cwd=HERE, timeout=TECTONIC_TIMEOUT_S, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT)
    except subprocess.TimeoutExpired:
        print('tectonic did not finish in %d s and was stopped' % TECTONIC_TIMEOUT_S)
        return 2
    outtxt = r.stdout.decode('utf-8', 'replace')
    if r.returncode != 0:
        print(outtxt.encode('ascii', 'backslashreplace').decode('ascii'))
        print('tectonic failed with exit code %d' % r.returncode)
        return r.returncode
    for ln in outtxt.splitlines():
        if ln.startswith('error') or 'Writing' in ln:
            print('  ' + ln.encode('ascii', 'backslashreplace').decode('ascii'))
    print('typesetting problems in the log (overfull boxes above %g pt, missing characters, floats):'
          % args.overfull_pt)
    nprob = check_log(os.path.join(HERE, args.out + '.log'), args.overfull_pt)
    if not nprob:
        print('  none')
    return 0


if __name__ == '__main__':
    sys.exit(main())
