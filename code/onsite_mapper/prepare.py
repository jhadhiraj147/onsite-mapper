"""Turn the extractor's exported workbooks into the mapper's input layout, ready for people to fill.

  prepare(bmr_export.xlsx, sfc_export.xlsx) -> bmr_v2025_work.xlsx, sfc_work.xlsx

Every export column is kept as exported; each normalized column (spec.py) is inserted, empty, right
after the column it normalizes, with yellow header and the instruction as hover text; the
Locations sheet gets one row per location cell (what the lab wrote), building and room empty.
"""
from __future__ import annotations

from pathlib import Path

import openpyxl
from openpyxl.comments import Comment
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from . import spec

FILL = PatternFill("solid", fgColor="FFF2CC")         # added columns people fill (yellow)
GREY = PatternFill("solid", fgColor="EEEEEE")         # the export's own columns (the exporter's header style)
BOLD = Font(bold=True)


def _put(ws, row, col, v):
    cell = ws.cell(row=row, column=col, value=v)
    if isinstance(v, str) and v.startswith("="):
        cell.data_type = "s"                            # lab text, never a formula
    return cell


def write_work(path, folder: str, sheets: dict, comments: dict | None = None):
    """sheets: sheet -> [row dict]. Writes exactly spec.work_layout(folder)."""
    layout = spec.work_layout(folder)
    norm = spec.NORMALIZED[folder]
    notes = spec.export_notes(folder)
    comments = comments or {}
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sn, hdr in layout.items():
        ws = wb.create_sheet(sn)
        for j, h in enumerate(hdr, 1):
            cell = _put(ws, 1, j, h)
            cell.font = BOLD
            if h.endswith(spec.TWIN_SUFFIX):
                src = h[: -len(spec.TWIN_SUFFIX)]
                cell.comment = Comment(f"Normalized {src}. {spec.KINDS[norm[(sn, src)]]}", "mapper")
                cell.fill = FILL
            elif sn == spec.LOCATIONS_SHEET:
                cell.comment = Comment(spec.LOCATIONS_HELP[h], "mapper")
                cell.fill = FILL if h in ("building_code", "room") else GREY
            else:
                cell.fill = GREY
                text = comments.get((sn, h)) or notes.get(sn, {}).get(h)
                if text:
                    cell.comment = Comment(text, "schema")
            ws.column_dimensions[get_column_letter(j)].width = min(max(len(h) + 4, 12), 26)
        for i, r in enumerate(sheets.get(sn, []), 2):
            for j, h in enumerate(hdr, 1):
                v = r.get(h)
                if v not in (None, ""):
                    _put(ws, i, j, v)
        ws.freeze_panes = "A2"
    wb.save(path)


def read_export(path, folder: str):
    """An exporter workbook -> ({sheet: [row dict]}, {(sheet, header): hover text}); refuses others."""
    want = spec.export_layout(folder)
    wb = openpyxl.load_workbook(path)
    if set(wb.sheetnames) != set(want):
        raise ValueError(f"{Path(path).name} is not a {folder} export: sheets {wb.sheetnames}")
    sheets, comments = {}, {}
    for sn, hdr in want.items():
        ws = wb[sn]
        got = ["" if c.value is None else str(c.value).strip() for c in ws[1]][: len(hdr)]
        if got != hdr:
            raise ValueError(f"{Path(path).name} sheet {sn}: header differs from the exporter's")
        for c in ws[1]:
            if c.comment and c.value:
                comments[(sn, str(c.value).strip())] = c.comment.text
        rows = []
        for r in ws.iter_rows(min_row=2, values_only=True):
            if any(v not in (None, "") for v in r):
                rows.append(dict(zip(hdr, r)))
        sheets[sn] = rows
    wb.close()
    return sheets, comments


def location_rows(bmr_sheets: dict) -> list:
    out = []
    for sn, col in spec.LOCATION_CELLS:
        for r in bmr_sheets.get(sn, []):
            v = r.get(col)
            if v not in (None, "") and str(v).strip():
                out.append({"bmr_number": r["bmr_number"], "sheet": sn, "row_index": r["row_index"],
                            "column": col, "original_entry": v, "building_code": None, "room": None})
    return out


def prepare(bmr_export, sfc_export, out_dir) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    for folder, src, name in (("bmr_v2025", bmr_export, "bmr_v2025_work.xlsx"), ("sfc", sfc_export, "sfc_work.xlsx")):
        if src is None:
            continue
        sheets, comments = read_export(src, folder)
        if folder == "bmr_v2025":
            sheets[spec.LOCATIONS_SHEET] = location_rows(sheets)
        write_work(out_dir / name, folder, sheets, comments)
        made.append(out_dir / name)
    return made
