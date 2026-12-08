"""Does every number printed in a manuscript occur in a reference document or a result file?

Numbers are found with one regular expression (integers with thousands separators, decimals, signs, scientific
notation).  A manuscript number is accepted when the same printed string occurs in a reference text, or, with
rounding allowed, when some number in the references rounds to it at the precision it is printed with (decimal
places, or significant figures for scientific notation).  Single digits and four-digit years 1900-2099 are skipped
by default; HTML comments are ignored; sections can be excluded by heading (e.g. the reference list).

References may be text (.md, .txt, .tex, .csv, ...) or JSON; from JSON every numeric value, and every number inside
a string value, is collected.

This catches numbers typed by hand that match nothing, and stale numbers after a re-run.  It does not check that a
number is quoted for the right quantity; pair it with a source note under each paragraph saying which file each
number comes from.  Generalised from flyalign's scripts/check_manuscript_numbers.py.  Standard library only.
"""
from __future__ import annotations
import json
import re
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, InvalidOperation
from pathlib import Path

NUM = re.compile(r"(?<![\w.])[+\-−]?\d[\d,]*(?:\.\d+)?(?:[eE][+\-]?\d+)?(?![\w])")


def strip_text(text: str, skip_sections=()) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    for h in skip_sections:
        text = re.sub(r"^(#+) " + re.escape(h) + r".*?(?=^#{1,6} |\Z)", "", text, flags=re.S | re.M)
    return text


def find_numbers(text: str):
    """[(printed string, line number)]"""
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        out += [(m.group(0), i) for m in NUM.finditer(line)]
    return out


def _canon(s: str) -> str:
    return s.replace("−", "-").lstrip("+-").replace(",", "")


def _json_numbers(x, acc):
    if isinstance(x, bool) or x is None:
        return
    if isinstance(x, (int, float)):
        acc.append(repr(x) if isinstance(x, float) else str(x))
    elif isinstance(x, str):
        acc += [m.group(0) for m in NUM.finditer(x)]
    elif isinstance(x, dict):
        for k, v in x.items():
            _json_numbers(k, acc); _json_numbers(v, acc)
    elif isinstance(x, (list, tuple)):
        for v in x:
            _json_numbers(v, acc)


def reference_numbers(paths) -> list[str]:
    acc = []
    for p in paths:
        p = Path(p)
        if p.suffix.lower() == ".json":
            try:
                _json_numbers(json.loads(p.read_text(encoding="utf-8")), acc); continue
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass
        acc += [m.group(0) for m in NUM.finditer(strip_text(p.read_text(encoding="utf-8", errors="ignore")))]
    return acc


def _printed_precision(s: str):
    """('dp', n) decimal places, or ('sig', n) significant figures for scientific notation."""
    c = _canon(s)
    if "e" in c.lower():
        mant = re.split("[eE]", c)[0]
        return "sig", len(mant.replace(".", "").lstrip("0")) or 1
    return "dp", len(c.split(".")[1]) if "." in c else 0


def _roundings(value: str, kind: str, n: int):
    try:
        d = abs(Decimal(_canon(value)))
    except InvalidOperation:
        return set()
    out = set()
    for mode in (ROUND_HALF_UP, ROUND_HALF_EVEN):
        if kind == "dp":
            q = Decimal(1).scaleb(-n)
            out.add(format(d.quantize(q, rounding=mode), "f"))
        else:
            if d == 0:
                continue
            e = d.adjusted(); q = Decimal(1).scaleb(e - n + 1)
            m = d.quantize(q, rounding=mode)
            out.add(format(m, f".{n - 1}e"))
    return out


def _canon_printed(s: str, kind: str, n: int) -> str:
    d = abs(Decimal(_canon(s)))
    return format(d, f".{n - 1}e") if kind == "sig" else format(d.quantize(Decimal(1).scaleb(-n)), "f")


def is_trivial(s: str) -> bool:
    c = _canon(s)
    return re.fullmatch(r"\d", c) is not None or re.fullmatch(r"(19|20)\d\d", s.strip()) is not None


def check(manuscript, references, allow_rounding=False, skip_sections=("References",), ignore_sign=True, trivial=is_trivial):
    """Returns (n_checked, missing) where missing = {printed number: [line numbers]}."""
    man = strip_text(Path(manuscript).read_text(encoding="utf-8"), skip_sections)
    refs = reference_numbers(references)
    exact = set(refs) | ({_canon(r) for r in refs} if ignore_sign else set())
    cache = {}; missing = {}; nums = find_numbers(man)
    for s, line in nums:
        if trivial(s) or s in exact or (ignore_sign and _canon(s) in exact):
            continue
        if allow_rounding:
            kind, n = _printed_precision(s)
            if (kind, n) not in cache:
                cache[(kind, n)] = set().union(*[_roundings(r, kind, n) for r in refs]) if refs else set()
            try:
                if _canon_printed(s, kind, n) in cache[(kind, n)]:
                    continue
            except InvalidOperation:
                pass
        missing.setdefault(s, []).append(line)
    return len(nums), missing
