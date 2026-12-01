"""Read and check the mapper's two input workbooks against the fixed structure in spec.py."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import openpyxl
from openpyxl.utils import get_column_letter

from . import refdata, spec

BLOCK, WARN = "block", "warn"


@dataclass
class Problem:
    level: str            # block: nothing is built until it is fixed; warn: built, but listed
    book: str             # BMR / SFC
    sheet: str
    cell: str
    what: str


@dataclass
class Book:
    folder: str
    label: str
    sheets: dict = field(default_factory=dict)      # sheet -> (header list, [row tuples])
    problems: list = field(default_factory=list)

    def rows(self, sheet):
        return self.sheets.get(sheet, ([], []))[1]

    def header(self, sheet):
        return self.sheets.get(sheet, ([], []))[0]

    def dicts(self, sheet):
        h, rows = self.sheets.get(sheet, ([], []))
        return [dict(zip(h, r)) for r in rows]


def _txt(v):
    return "" if v is None else str(v).strip()


def read(path, folder: str) -> Book:
    """Load one input workbook; every deviation from the fixed structure becomes a Problem."""
    label = {"bmr_v2025": "BMR", "sfc": "SFC"}[folder]
    book = Book(folder, label)
    P = lambda level, sheet, cell, what: book.problems.append(Problem(level, label, sheet, cell, what))
    try:
        wb = openpyxl.load_workbook(path)                # formulas visible as data_type 'f'
    except Exception as e:                                # not an xlsx, password, corrupt
        P(BLOCK, "", "", f"cannot open the file as .xlsx ({e.__class__.__name__})")
        return book
    expected = spec.work_layout(folder)
    names = wb.sheetnames
    export = spec.export_layout(folder)
    if set(names) == set(export) and all(
            [_txt(c.value) for c in wb[sn][1]][:len(h)] == h for sn, h in export.items()):
        P(BLOCK, "", "", "this is the extraction tool's export, not the normalized input: run "
                         "'python run.py prepare' first (it adds the yellow columns and the Locations sheet)")
        wb.close()
        return book
    other = {"bmr_v2025": "sfc", "sfc": "bmr_v2025"}[folder]
    if set(names) in (set(spec.work_layout(other)), set(spec.export_layout(other))):
        theirs = {"bmr_v2025": "BMR", "sfc": "SFC"}[other]
        P(BLOCK, "", "", f"this is the {theirs} workbook, but the {label} workbook was expected here (files swapped?)")
        wb.close()
        return book
    for sn in expected:
        if sn not in names:
            P(BLOCK, sn, "", "sheet missing")
    for sn in names:
        if sn not in expected:
            P(BLOCK, sn, "", "sheet not part of the input (remove it)")
    if "bmr_number" not in (expected.get("master") or []) or "master" not in names:
        return book
    for sn in [n for n in names if n in expected]:
        ws = wb[sn]
        if ws.merged_cells.ranges:
            P(BLOCK, sn, sorted(str(r) for r in ws.merged_cells.ranges)[0], "merged cells")
        grid = list(ws.iter_rows())
        hdr = [_txt(c.value) for c in grid[0]] if grid else []
        want = expected[sn]
        while hdr and hdr[-1] == "" and len(hdr) > len(want):
            hdr.pop()
        if hdr != want:
            for j in range(max(len(hdr), len(want))):
                got = hdr[j] if j < len(hdr) else "(nothing)"
                exp = want[j] if j < len(want) else "(nothing)"
                if got != exp:
                    P(BLOCK, sn, f"{get_column_letter(j + 1)}1",
                      f"header is {got!r}, expected {exp!r} (columns may not be added, renamed or moved)")
                    break
            continue
        rows = []
        for r in grid[1:]:
            vals = [c.value for c in r[:len(want)]] + [None] * max(0, len(want) - len(r))
            extra = [c for c in r[len(want):] if _txt(c.value) != ""]
            if extra:
                P(BLOCK, sn, extra[0].coordinate, "value outside the input columns")
            for c in r[:len(want)]:
                if c.data_type == "f":
                    P(BLOCK, sn, c.coordinate, "formula (type the value instead)")
            if all(_txt(v) == "" for v in vals):
                continue
            rows.append(tuple(vals))
        book.sheets[sn] = (want, rows)
    wb.close()
    _check_rows(book, P)
    return book


def _check_rows(book: Book, P):
    if "master" not in book.sheets:            # master itself is wrong: row checks would only repeat that
        return
    for sn, (h, rows) in list(book.sheets.items()):
        # a cell holding only spaces is empty (the extractor writes many; a space typed into a yellow
        # column must not hide the original); a table row with no answer at all is no row
        rows = [tuple(None if isinstance(v, str) and not v.strip() else v for v in r) for r in rows]
        if sn not in ("master", spec.LOCATIONS_SHEET):
            rows = [r for r in rows if any(v is not None for v in r[2:])]
        book.sheets[sn] = (h, rows)
    forms = set()
    h, rows = book.sheets.get("master", ([], []))
    fixed = []
    for i, r in enumerate(rows):
        b = r[0]
        if isinstance(b, (int, float)):
            P(WARN, "master", f"A{i + 2}", f"form number {b!r} is a number; read as {int(b):03d}")
            b = f"{int(b):03d}"
        b = _txt(b)
        if not re.fullmatch(r"\d{3,}", b):
            P(BLOCK, "master", f"A{i + 2}", f"form number {b!r} is not a number like 016")
        if b in forms:
            P(BLOCK, "master", f"A{i + 2}", f"form {b} appears twice in master")
        forms.add(b)
        fixed.append((b,) + tuple(r[1:]))
    if rows:
        book.sheets["master"] = (h, fixed)
    for sn, (h, rows) in list(book.sheets.items()):
        if sn in ("master", spec.LOCATIONS_SHEET):
            continue
        out, seen = [], set()
        for i, r in enumerate(rows):
            b = r[0]
            b = f"{int(b):03d}" if isinstance(b, (int, float)) else _txt(b)
            if b not in forms:
                P(BLOCK, sn, f"A{i + 2}", f"form {b!r} is not in master")
            ri = r[1]
            try:
                ok = float(ri).is_integer() and float(ri) > 0
            except (TypeError, ValueError):
                ok = False
            if not ok:
                P(BLOCK, sn, f"B{i + 2}", f"row_index {ri!r} is not a whole number above 0")
            elif (b, int(float(ri))) in seen:
                P(WARN, sn, f"B{i + 2}", f"form {b} row {int(float(ri))} appears twice (both rows are used)")
            else:
                seen.add((b, int(float(ri))))
            out.append((b,) + tuple(r[1:]))
        book.sheets[sn] = (h, out)
    # controlled values in the normalized columns
    for (sn, col), kind in spec.NORMALIZED[book.folder].items():
        h, rows = book.sheets.get(sn, ([], []))
        tw = col + spec.TWIN_SUFFIX
        if tw not in h:
            continue
        j = h.index(tw)
        for i, r in enumerate(rows):
            v = _txt(r[j])
            if not v:
                continue
            bad = (kind == "yes_no" and v.lower().rstrip(".") not in ("yes", "no", "n/a")) or \
                  (kind == "tick" and v.upper() != "X") or \
                  (kind == "space" and v not in ("Assigned to PI Only", "Shared")) or \
                  (kind == "device_type" and not all(t.strip() in spec.DEVICE_TYPES for t in v.split(",")))
            if bad:
                P(BLOCK, sn, f"{get_column_letter(j + 1)}{i + 2}", f"{tw} holds {v!r}: {spec.KINDS[kind]}")
    if book.folder == "bmr_v2025":
        _check_locations(book, P)


def _check_locations(book: Book, P):
    h, rows = book.sheets.get(spec.LOCATIONS_SHEET, ([], []))
    if not h:
        return
    cells = set()
    for sn, col in spec.LOCATION_CELLS:
        hh, rr = book.sheets.get(sn, ([], []))
        if col in hh:
            for r in rr:
                cells.add((r[0], sn, int(float(r[1])), col))
    codes = refdata.building_codes()
    fixed = []
    for i, r in enumerate(rows):
        d = dict(zip(h, r))
        b = d["bmr_number"]
        b = f"{int(b):03d}" if isinstance(b, (int, float)) else _txt(b)
        try:
            ri = int(float(d["row_index"]))
        except (TypeError, ValueError):
            ri = None
        if (b, _txt(d["sheet"]), ri, _txt(d["column"])) not in cells:
            P(BLOCK, spec.LOCATIONS_SHEET, f"A{i + 2}",
              f"points at {b} {d['sheet']} row {d['row_index']} {d['column']}, which is not a location cell")
        code = _txt(d["building_code"])
        if code and code not in codes:
            P(BLOCK, spec.LOCATIONS_SHEET, f"F{i + 2}",
              f"building code {code!r} is not in the building table (leave blank for a building without one)")
        fixed.append((b, _txt(d["sheet"]), ri, _txt(d["column"]), d["original_entry"], code, _txt(d["room"])))
    book.sheets[spec.LOCATIONS_SHEET] = (h, fixed)
