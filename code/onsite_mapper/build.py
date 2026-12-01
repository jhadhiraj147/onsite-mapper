"""Build the On Site import from the two input workbooks: check -> stage 1 -> stage 2 -> stage 3 ->
one Import sheet (every form, every section in On Site's ask order, each section from the stage
that owns it) + a report workbook.
"""
from __future__ import annotations

import collections
from dataclasses import dataclass, field
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font

from . import __version__, spec, stage1, stage2, stage3, workbook


@dataclass
class Result:
    ok: bool
    problems: list = field(default_factory=list)
    rows: list = field(default_factory=list)              # combined Import rows
    by_stage: dict = field(default_factory=dict)          # 1/2/3 -> rows
    forms: list = field(default_factory=list)
    notes: list = field(default_factory=list)             # (topic, detail)
    team_locations: list = field(default_factory=list)


def check(bmr_path, sfc_path=None):
    """-> (bmr book, sfc book or None, problems)"""
    bmr = workbook.read(bmr_path, "bmr_v2025")
    sfc = workbook.read(sfc_path, "sfc") if sfc_path else None
    problems = list(bmr.problems) + (list(sfc.problems) if sfc else [])
    return bmr, sfc, problems


def combine(r1, r2, r3):
    """every form in stage-1 order; inside a form, sections in stage 1's (= On Site's ask) order"""
    owned = {2: collections.defaultdict(list), 3: collections.defaultdict(list)}
    for k, rows in ((2, r2), (3, r3)):
        for r in rows:
            owned[k][(r[0], r[2])].append(r)
    out, done = [], set()
    for r in r1:
        sec = r[2]
        k = spec.section_owner(sec)
        if k == 1:
            out.append(r)
        elif (r[0], sec) not in done:
            done.add((r[0], sec))
            out.extend(owned[k].get((r[0], sec), []))
    return out


def run(bmr_path, sfc_path=None) -> Result:
    bmr, sfc, problems = check(bmr_path, sfc_path)
    return run_books(bmr, sfc, problems)


def run_books(bmr, sfc, problems) -> Result:
    """the build on workbooks already read and checked (workbook.read)"""
    res = Result(ok=False, problems=problems)
    if any(p.level == workbook.BLOCK for p in problems):
        return res
    try:
        r1 = stage1.run(bmr)
        r2, b2 = stage2.run(r1, sfc, bmr)
        r3, b3 = stage3.run(r1, bmr, sfc)
    except stage2.MappingError as e:
        problems.append(workbook.Problem(workbook.BLOCK, "SFC", "", "", str(e)))
        return res
    res.ok = True
    res.by_stage = {1: r1, 2: r2, 3: r3}
    res.rows = combine(r1, r2, r3)
    res.forms = list(dict.fromkeys(r[0] for r in r1))
    if b2.skipped:
        res.notes.append(("SFC forms left out: no BMR form in this batch", ", ".join(b2.skipped)))
    for line in b2.log:
        res.notes.append(("stage 2 gate set by an SFC form", line))
    for k, v in sorted(b2.flags.items()):
        res.notes.append(("stage 2", f"{k}: {v}"))
    for k, v in sorted(b3.notes.items()):
        res.notes.append(("stage 3", f"{k}: {v}"))
    for k, v in b3.lists.items():
        res.notes.append(("stage 3: " + k, ", ".join(v)))
    res.team_locations = b3.team_list
    return res


def write_import(rows, path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Import"
    ws.append(spec.OUTPUT_HEADER)
    for c in ws[1]:
        c.font = Font(bold=True)
    for i, r in enumerate(rows, 2):
        ws.append(r)
        for j, v in enumerate(r, 1):
            if isinstance(v, str) and v.startswith("="):
                ws.cell(row=i, column=j).data_type = "s"     # lab text, never a formula
    ws.freeze_panes = "A2"
    wb.save(path)


def write_report(res: Result, path, inputs: dict):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Summary"
    blocks = [p for p in res.problems if p.level == workbook.BLOCK]
    warns = [p for p in res.problems if p.level == workbook.WARN]
    lines = [("Mapper version", __version__)] + [(k, str(v)) for k, v in inputs.items()] + [
        ("Result", "built" if res.ok else "NOT built: fix the blocking problems first"),
        ("Blocking problems", len(blocks)), ("Warnings", len(warns)),
        ("Forms", len(res.forms)), ("Import rows", len(res.rows)),
        ("Locations sent as the lab wrote them / without a room number", len(res.team_locations))]
    for k, v in lines:
        ws.append([k, v])
    ws.column_dimensions["A"].width = 58
    ws.column_dimensions["B"].width = 90
    p = wb.create_sheet("Problems")
    p.append(["Level", "Workbook", "Sheet", "Cell", "What to fix"])
    for x in blocks + warns:
        p.append([x.level, x.book, x.sheet, x.cell, x.what])
    n = wb.create_sheet("Notes")
    n.append(["Topic", "Detail"])
    for t, d in res.notes:
        n.append([t, d])
    t = wb.create_sheet("Locations for the team")
    t.append(["BMR #", "Where the lab wrote it", "Location as the lab wrote it", "Sent in 587", "Why"])
    for r in res.team_locations:
        t.append(r)
    for ws_ in wb.worksheets:
        for c in ws_[1]:
            c.font = Font(bold=True)
        for row in ws_.iter_rows():
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    for ws_, widths in ((p, (8, 8, 14, 10, 110)), (n, (50, 110)), (t, (8, 26, 50, 40, 60))):
        for i, w in enumerate(widths):
            ws_.column_dimensions[chr(65 + i)].width = w
    wb.save(path)


def build(bmr_path, sfc_path, out_path, report_path=None, per_stage_dir=None) -> Result:
    res = run(bmr_path, sfc_path)
    out_path = Path(out_path)
    report_path = Path(report_path) if report_path else out_path.with_name(out_path.stem + "_report.xlsx")
    if res.ok:
        write_import(res.rows, out_path)
        if per_stage_dir:
            d = Path(per_stage_dir)
            d.mkdir(parents=True, exist_ok=True)
            for k, rows in res.by_stage.items():
                write_import(rows, d / f"stage{k}.xlsx")
    write_report(res, report_path, {"BMR input": Path(bmr_path).name,
                                    "SFC input": Path(sfc_path).name if sfc_path else "(none)"})
    return res
