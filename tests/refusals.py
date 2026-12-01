#!/usr/bin/env python3
"""Inputs the mapper must REFUSE (nothing built, the exact place named), or accept with a warning.

Each case starts from the valid dummy inputs (tests/dummy), damages them in one way, writes the real
.xlsx files and runs the mapper on them exactly as python run.py does.

  python "mapper tool/tests/refusals.py"
"""
import copy
import shutil
import sys
import tempfile
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "dummy"))
import build_dummy  # noqa: E402
import helpers  # noqa: E402
from onsite_mapper import build, workbook  # noqa: E402
from onsite_mapper.prepare import write_work  # noqa: E402

N = " normalized"


def _first(D, sheet, form=None):
    return next(d for d in D[sheet] if form in (None, d["bmr_number"]))


# ---------------------------------------------------------------- damage made on the row data
def d_yes_no(B, S):
    _first(B, "master", "101")["s2d_q2" + N] = "Maybe"
    return "BMR", "master", "s2d_q2 normalized holds 'Maybe'"


def d_tick(B, S):
    _first(S, "s1_q14")["c3" + N] = "Y"
    return "SFC", "s1_q14", "c3 normalized holds 'Y'"


def d_space(B, S):
    _first(B, "s3_q1")["c2" + N] = "PI only"
    return "BMR", "s3_q1", "c2 normalized holds 'PI only'"


def d_device_type(B, S):
    next(d for d in B["s3_q2"] if d.get("c1" + N))["c1" + N] = "Freezers, Freezer"
    return "BMR", "s3_q2", "c1 normalized holds 'Freezers, Freezer'"


def d_building(B, S):
    B["Locations"][0]["building_code"] = "MRB4"
    return "BMR", "Locations", "building code 'MRB4' is not in the building table"


def d_location_row(B, S):
    B["Locations"][0]["row_index"] = 99
    return "BMR", "Locations", "which is not a location cell"


def d_location_column(B, S):
    B["Locations"][0]["column"] = "c3"
    return "BMR", "Locations", "which is not a location cell"


def d_unknown_form(B, S):
    _first(B, "s2a1_q5")["bmr_number"] = "999"
    return "BMR", "s2a1_q5", "form '999' is not in master"


def d_twice(B, S):
    B["master"].append(dict(_first(B, "master", "101")))
    return "BMR", "master", "form 101 appears twice in master"


def d_form_text(B, S):
    _first(B, "master", "902")["bmr_number"] = "ABC"
    return "BMR", "master", "form number 'ABC' is not a number like 016"


def d_row_index(value):
    def f(B, S):
        _first(B, "s2a1_q5")["row_index"] = value
        return "BMR", "s2a1_q5", f"row_index {value!r} is not a whole number above 0"
    f.__name__ = f"row_index {value!r}"
    return f


def d_containment_label(B, S):
    d = next(d for d in S["s1_q15"] if d["bmr_number"] == "601" and d["row_index"] == 3)
    d["c1"] = "Is a biosafety cabinet available?"
    return "SFC", "", "unknown containment row"


def d_absl2(B, S):
    S["s7_q10"].append({"bmr_number": "601", "row_index": 1, "c1": "Mock ABSL-2 agent"})
    return "SFC", "", "ABSL-2 (SFC S7) data present"


def d_sfc_unknown_form(B, S):
    S["s1_q12"].append({"bmr_number": "998", "row_index": 1, "c2": "AAV"})
    return "SFC", "s1_q12", "form '998' is not in master"


# ---------------------------------------------------------------- damage made on the files
def f_added_column(bmr, sfc):
    wb = openpyxl.load_workbook(bmr)
    ws = wb["s3_q2"]
    ws.cell(1, ws.max_column + 1, "my notes")
    wb.save(bmr)
    return "BMR", "s3_q2", "header is 'my notes', expected '(nothing)'"


def f_renamed(bmr, sfc):
    wb = openpyxl.load_workbook(bmr)
    wb["s2b_q2"]["C1"] = "C1"
    wb.save(bmr)
    return "BMR", "s2b_q2", "header is 'C1', expected 'c1'"


def f_moved(bmr, sfc):
    wb = openpyxl.load_workbook(bmr)
    ws = wb["s3_q1"]
    a, b = ws["C1"].value, ws["D1"].value
    ws["C1"], ws["D1"] = b, a
    wb.save(bmr)
    return "BMR", "s3_q1", "columns may not be added, renamed or moved"


def f_yellow_deleted(bmr, sfc):
    wb = openpyxl.load_workbook(sfc)
    ws = wb["s5_q5"]
    j = [c.value for c in ws[1]].index("c2 normalized") + 1
    ws.delete_cols(j)
    wb.save(sfc)
    return "SFC", "s5_q5", "expected 'c2 normalized'"


def f_sheet_deleted(bmr, sfc):
    wb = openpyxl.load_workbook(bmr)
    del wb["Locations"]
    wb.save(bmr)
    return "BMR", "Locations", "sheet missing"


def f_sheet_added(bmr, sfc):
    wb = openpyxl.load_workbook(sfc)
    wb.create_sheet("my checks")
    wb.save(sfc)
    return "SFC", "my checks", "sheet not part of the input"


def f_formula(bmr, sfc):
    wb = openpyxl.load_workbook(bmr)
    wb["master"]["C2"] = "=1+1"
    wb.save(bmr)
    return "BMR", "master", "formula (type the value instead)"


def f_merged(bmr, sfc):
    wb = openpyxl.load_workbook(bmr)
    wb["s3_q1"].merge_cells("C2:D2")
    wb.save(bmr)
    return "BMR", "s3_q1", "merged cells"


def f_outside(bmr, sfc):
    wb = openpyxl.load_workbook(bmr)
    ws = wb["s2a1_q5"]
    ws.cell(2, ws.max_column + 2, "stray note")
    wb.save(bmr)
    return "BMR", "s2a1_q5", "value outside the input columns"


def f_not_xlsx(bmr, sfc):
    Path(bmr).write_text("not a workbook")
    return "BMR", "", "cannot open the file as .xlsx"


def f_swapped(bmr, sfc):
    shutil.copy(sfc, bmr)
    return "BMR", "", "this is the SFC workbook, but the BMR workbook was expected here"


def f_raw_export_real(bmr, sfc):
    shutil.copy(helpers.SAMPLE_RAW / "bmr_v2025.xlsx", bmr)
    return "BMR", "", "this is the extraction tool's export, not the normalized input"


REFUSED = [d_yes_no, d_tick, d_space, d_device_type, d_building, d_location_row, d_location_column, d_unknown_form, d_twice,
           d_form_text, d_row_index("abc"), d_row_index(0), d_row_index(1.5), d_row_index(-1),
           d_containment_label, d_absl2, d_sfc_unknown_form,
           f_added_column, f_renamed, f_moved, f_yellow_deleted, f_sheet_deleted, f_sheet_added, f_formula,
           f_merged, f_outside, f_not_xlsx, f_swapped] + \
          ([f_raw_export_real] if (helpers.SAMPLE_RAW / "bmr_v2025.xlsx").exists() else [])   # real sample: private


# ---------------------------------------------------------------- accepted, with a warning or as is
def w_duplicate_row(B, S):
    d = dict(_first(B, "s2a1_q6", "202"))
    B["s2a1_q6"].append(d)
    return "form 202 row 1 appears twice (both rows are used)"


def w_int_form(B, S):
    for sn, rows in B.items():
        for d in rows:
            if d.get("bmr_number") == "058":
                d["bmr_number"] = 58
    return "form number 58 is a number; read as 058"


def ok_lenient(B, S):
    _first(B, "master", "102")["s2a1_q2" + N] = "NO."             # Yes/No in any case, with a full stop
    _first(S, "s1_q14")["c3" + N] = "x"                            # a lower-case x
    return None


ACCEPTED = [w_duplicate_row, w_int_form, ok_lenient]


def run_case(case, tmp):
    """-> (ok, detail)"""
    _, _, E, _, b = build_dummy.build()
    B, S = copy.deepcopy(b.B), copy.deepcopy(b.S)
    folder = Path(tmp) / case.__name__.replace(" ", "_").replace("'", "")
    if case.__name__.startswith("d_") or case.__name__.startswith("row_index"):
        book, sheet, what = case(B, S)
        bmr, sfc = helpers.write_inputs(folder, B, S)
    elif case.__name__.startswith("f_"):
        bmr, sfc = helpers.write_inputs(folder, B, S)
        book, sheet, what = case(bmr, sfc)
    else:
        what = case(B, S)
        bmr, sfc = helpers.write_inputs(folder, B, S)
        res = build.run(bmr, sfc)
        warns = [p for p in res.problems if p.level == workbook.WARN]
        if not res.ok:
            return False, f"refused: {[p.what for p in res.problems][:2]}"
        if what and not any(what in p.what for p in warns):
            return False, f"built, but no warning '{what}'"
        return True, f"built{'; warned: ' + what if what else ' (accepted as is)'}"
    res = build.run(bmr, sfc)
    blocks = [p for p in res.problems if p.level == workbook.BLOCK]
    hit = [p for p in blocks if what in p.what and p.book == book and (not sheet or p.sheet == sheet)]
    if res.ok:
        return False, "BUILT (should have been refused)"
    if not hit:
        return False, f"refused, but not with '{what}' at {book} {sheet}: {[(p.sheet, p.what) for p in blocks][:3]}"
    p = hit[0]
    return True, f"{p.book} {p.sheet} {p.cell}: {p.what}".replace("  ", " ")


def run_all():
    out = []
    with tempfile.TemporaryDirectory() as td:
        for case in REFUSED + ACCEPTED:
            ok, detail = run_case(case, td)
            out.append((case.__name__, ok, detail))
    return out


if __name__ == "__main__":
    res = run_all()
    for name, ok, detail in res:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    sys.exit(0 if all(ok for _, ok, _ in res) else 1)
