"""Shared helpers for the mapper tests: make inputs (in memory or as the real .xlsx files), run the
mapper, and read its rows back by form and question code."""
import collections
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1]                  # mapper tool/
SAMPLE = TOOL / "tests" / "sample"                          # the 61 forms already sent, as the tests' fixed input
SAMPLE_RAW, SAMPLE_NORM = SAMPLE / "raw input", SAMPLE / "normalized input"
sys.path.insert(0, str(TOOL / "code"))
from onsite_mapper import build, refdata, spec, stage2, workbook  # noqa: E402
from onsite_mapper.prepare import write_work  # noqa: E402

H = spec.OUTPUT_HEADER
SECTION_NAME = H[3]                                          # the Sharps "Section Name" column
ANSWER_COLS = H[4:]


def empty(folder):
    """{sheet: []} for every sheet of the mapper's input"""
    return {sn: [] for sn in spec.work_layout(folder)}


def book(folder, sheets):
    """rows given as dicts -> a checked workbook.Book, exactly as workbook.read leaves a file (no file)"""
    label = {"bmr_v2025": "BMR", "sfc": "SFC"}[folder]
    bk = workbook.Book(folder, label)
    for sn, hdr in spec.work_layout(folder).items():
        rows = []
        for d in sheets.get(sn, []):
            vals = tuple(None if d.get(h) == "" else d.get(h) for h in hdr)
            if any(v is not None for v in vals):
                rows.append(vals)
        bk.sheets[sn] = (list(hdr), rows)
    P = lambda level, sheet, cell, what: bk.problems.append(workbook.Problem(level, label, sheet, cell, what))
    workbook._check_rows(bk, P)
    return bk


def run_mem(B, S=None):
    """the mapper on inputs held in memory (same checks and stages as python run.py, no files)"""
    bmr = book("bmr_v2025", B)
    sfc = book("sfc", S) if S is not None else None
    return build.run_books(bmr, sfc, list(bmr.problems) + (list(sfc.problems) if sfc else []))


def write_inputs(folder, B, S=None):
    """the two input workbooks, written in the template layout -> (bmr path, sfc path or None)"""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    b = folder / "bmr_v2025_work.xlsx"
    write_work(b, "bmr_v2025", B)
    s = None
    if S is not None:
        s = folder / "sfc_work.xlsx"
        write_work(s, "sfc", S)
    return b, s


def by_code(rows):
    """(form, question code as written, e.g. '587.2') -> row"""
    return {(r[0], str(r[1])): r for r in rows}


def entries(rows, form, sec):
    """the entries of one group section of one form: [{code: {column: value}}], entry 1 first"""
    out = collections.OrderedDict()
    for r in rows:
        if r[0] != form or r[2] != sec or "." not in str(r[1]):
            continue
        code, k = str(r[1]).split(".")
        e = out.setdefault(int(k), {})
        e[code] = {c: v for c, v in zip(H[3:], r[3:]) if v not in (None, "")}
    return [out[k] for k in sorted(out)]


def filled(rows, form=None):
    """number of answer cells filled"""
    return sum(1 for r in rows if form in (None, r[0]) for v in r[4:] if v not in (None, ""))


def structure_problems(rows):
    """rules every form of every import must follow (On Site's layout), as a list of failures"""
    fails = []
    order = [(cd, sec) for cd, sec, _ in refdata.ask_order()]
    secs = list(dict.fromkeys(sec for _, sec in order))
    want_codes = collections.defaultdict(list)
    for cd, sec in order:
        want_codes[sec].append(cd)
    for sec, after, cd, _ in stage2.EXTRA_CODES:          # 710 in 13a.1: stage 2's agreed addition
        want_codes[sec].insert(want_codes[sec].index(after) + 1, cd)
    lrt, lopts = refdata.location_questions()
    forms = list(dict.fromkeys(r[0] for r in rows))
    if forms != sorted(forms):
        fails.append("forms are not in number order")
    for form in forms:
        mine = [r for r in rows if r[0] == form]
        if list(dict.fromkeys(r[2] for r in mine)) != secs:
            fails.append(f"{form}: sections not all present, or not in On Site's ask order")
        codes = collections.defaultdict(list)
        for r in mine:
            if len(r) != len(H):
                fails.append(f"{form} {r[1]}: {len(r)} columns")
            if r[4] not in (None, "Y", "N"):
                fails.append(f"{form} {r[1]}: yes_no holds {r[4]!r}")
            if r[2] in spec.EMPTY_SECTIONS and any(v not in (None, "") for v in r[4:]):
                fails.append(f"{form} {r[1]}: sections 5B/6 must stay empty")
            if r[3] not in (None, "") and str(r[1]).split(".")[0] not in ("609", "610", "611", "612", "613", "614"):
                fails.append(f"{form} {r[1]}: Section Name filled outside Sharps")
            base = str(r[1]).split(".")[0]
            if r[7] and base in lopts and not all(x in lopts[base] for x in str(r[7]).split("\n")):
                fails.append(f"{form} {r[1]}: checklist {r[7]!r} is not an On Site option")
            if r[17] is not None and not isinstance(r[17], int):
                fails.append(f"{form} {r[1]}: Number column holds {r[17]!r}")
            codes[r[2]].append(str(r[1]))
        for sec, got in codes.items():
            bases = list(dict.fromkeys(q.split(".")[0] for q in got))
            if bases != want_codes[sec]:
                fails.append(f"{form} section {sec}: codes differ from the ask order")
            ks = [q.split(".")[1] for q in got if "." in q]
            if ks:
                n = len(set(ks))
                per = collections.Counter(q.split(".")[0] for q in got)
                if set(ks) != {str(i) for i in range(1, n + 1)} or any(v != n for v in per.values()):
                    fails.append(f"{form} section {sec}: entries are not numbered 1..{n} on every code")
                if any("." not in q for q in got):
                    fails.append(f"{form} section {sec}: numbered and bare codes mixed")
    return fails
