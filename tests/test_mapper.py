"""On Site mapper: reproduction of what was submitted (real BMR 2025 + SFC data) and the input rules.

Uses tests/sample/ (the 61 forms already sent, as raw and normalized input) and tests/expected/ (what
was submitted for those forms), both made by tests/make_sample_inputs.py; skipped when absent. The
tool's own raw input/, normalized input/ and output/ folders belong to whoever runs it: no test reads them.
The mock-data tests are in test_mapper_mock.py; the full run with a written report is
tests/run_full_test.py.   Run:  python -m pytest "mapper tool/tests"
"""
import pathlib
import sys

import openpyxl
import pytest

TOOL = pathlib.Path(__file__).resolve().parents[1]            # mapper tool/
sys.path.insert(0, str(TOOL / "code"))
from onsite_mapper import build, prepare, spec, stage1, stage2, stage3, workbook  # noqa: E402

SAMPLE = TOOL / "tests" / "sample"
G_BMR = SAMPLE / "normalized input" / "bmr_v2025_work.xlsx"
G_SFC = SAMPLE / "normalized input" / "sfc_work.xlsx"
RAW_BMR, RAW_SFC = SAMPLE / "raw input" / "bmr_v2025.xlsx", SAMPLE / "raw input" / "sfc.xlsx"
EXP = TOOL / "tests" / "expected"
EXPECTED = {1: EXP / "stage1.xlsx", 2: EXP / "stage2.xlsx", 3: EXP / "stage3.xlsx", "all": EXP / "onsite_import.xlsx"}
TEAM_BMR = TOOL / "tests" / "provenance" / "team_bmr2025.xlsx"
TEAM_SFC = TOOL / "tests" / "provenance" / "team_sfc1.xlsx"

need_real = pytest.mark.skipif(not (G_BMR.exists() and G_SFC.exists() and all(p.exists() for p in EXPECTED.values())),
                               reason="mapper tool inputs/expected not present")


def _rows(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    it = wb["Import"].iter_rows(values_only=True)
    hdr = list(next(it))
    rows = [[None if v == "" else v for v in r] for r in it if r[0] is not None]
    wb.close()
    return hdr, rows


def _types(rows):
    return [[type(v) for v in r] for r in rows]


@pytest.fixture(scope="module")
def real():
    bmr = workbook.read(G_BMR, "bmr_v2025")
    sfc = workbook.read(G_SFC, "sfc")
    r1 = stage1.run(bmr)
    r2, _ = stage2.run(r1, sfc, bmr)
    r3, _ = stage3.run(r1, bmr, sfc)
    return bmr, sfc, {1: r1, 2: r2, 3: r3}


@need_real
def test_real_inputs_pass_the_checker(real):
    bmr, sfc, _ = real
    assert not [p for p in bmr.problems + sfc.problems if p.level == workbook.BLOCK]


@need_real
@pytest.mark.parametrize("stage", [1, 2, 3])
def test_each_stage_reproduces_what_was_submitted(real, stage):
    mine = [[None if v == "" else v for v in r] for r in real[2][stage]]
    _, sent = _rows(EXPECTED[stage])
    assert len(mine) == len(sent)
    assert mine == sent


@need_real
def test_the_import_file_reproduces_what_was_submitted(tmp_path):
    out = tmp_path / "onsite_import.xlsx"
    res = build.build(G_BMR, G_SFC, out)
    assert res.ok
    hdr, mine = _rows(out)
    hdr_e, sent = _rows(EXPECTED["all"])
    assert hdr == hdr_e == spec.OUTPUT_HEADER
    assert mine == sent
    assert _types(mine) == _types(sent)
    wb = openpyxl.load_workbook(out)
    assert wb.sheetnames == ["Import"]
    assert not any(c.comment for row in wb["Import"].iter_rows() for c in row)


@pytest.mark.skipif(not (TEAM_BMR.exists() and TEAM_SFC.exists()), reason="team copies not present")
def test_team_copies_with_added_columns_are_refused():
    _, _, problems = build.check(TEAM_BMR, TEAM_SFC)
    blocks = {(p.book, p.sheet): p.what for p in problems if p.level == workbook.BLOCK}
    assert "'c1 old'" in blocks[("BMR", "s2b_q2")]                 # original renamed
    assert "'PI'" in blocks[("BMR", "s3_q2")]                      # helper column inserted
    assert "'s1_gate_67'" in blocks[("SFC", "master")]             # gate columns added
    assert ("BMR", "Locations") in blocks                           # their own Locations layout


@pytest.mark.skipif(not (RAW_BMR.exists() and RAW_SFC.exists()), reason="raw input not present")
def test_raw_input_is_the_extraction_tools_format():
    for folder, path in (("bmr_v2025", RAW_BMR), ("sfc", RAW_SFC)):
        wb = openpyxl.load_workbook(path)
        lay = spec.export_layout(folder)
        assert wb.sheetnames == list(lay)
        for sn, hdr in lay.items():
            assert [c.value for c in wb[sn][1]] == hdr


@need_real
def test_normalized_input_is_raw_input_plus_added_columns_only():
    for folder, raw, norm in (("bmr_v2025", RAW_BMR, G_BMR), ("sfc", RAW_SFC, G_SFC)):
        r = workbook.read(raw, folder)          # read as a work file it fails (no yellow columns) ...
        rw = openpyxl.load_workbook(raw, read_only=True)
        nw = openpyxl.load_workbook(norm, read_only=True)
        for sn, hdr in spec.export_layout(folder).items():
            nh = [c for c in next(nw[sn].iter_rows(max_row=1, values_only=True))]
            keep = [nh.index(c) for c in hdr]
            raw_rows = [[None if v == "" else v for v in x] for x in rw[sn].iter_rows(min_row=2, values_only=True)
                        if any(v not in (None, "") for v in x)]
            norm_rows = [[None if v == "" else v for v in (x[j] for j in keep)] for x in
                         nw[sn].iter_rows(min_row=2, values_only=True)]
            norm_rows = [x for x in norm_rows if any(v is not None for v in x)]
            assert raw_rows == norm_rows, sn     # ... but every exported cell is unchanged in the normalized input
        assert any(p.level == workbook.BLOCK for p in r.problems)


@need_real
def test_prepare_gives_the_fixed_layout_and_builds(tmp_path):
    made = prepare.prepare(RAW_BMR, RAW_SFC, tmp_path / "work")
    for f, folder in zip(made, ("bmr_v2025", "sfc")):
        wb = openpyxl.load_workbook(f)
        for sn, hdr in spec.work_layout(folder).items():
            assert [c.value for c in wb[sn][1]] == hdr
    bmr, _, problems = build.check(*made)
    assert not [p for p in problems if p.level == workbook.BLOCK]
    n_cells = sum(1 for sn, col in spec.LOCATION_CELLS for d in bmr.dicts(sn) if str(d.get(col) or "").strip())
    assert len(bmr.rows(spec.LOCATIONS_SHEET)) == n_cells
    assert build.run(*made).ok


@need_real
@pytest.mark.parametrize("damage", ["added column", "renamed header", "formula", "bad building code",
                                    "bad yes/no", "unknown form", "moved column", "deleted sheet"])
def test_input_rules_block(tmp_path, damage):
    wb = openpyxl.load_workbook(G_BMR)
    if damage == "added column":
        ws = wb["s3_q2"]
        ws.cell(1, ws.max_column + 1, "my notes")
        ws.cell(2, ws.max_column, "x")
    elif damage == "renamed header":
        wb["s2b_q2"]["C1"] = "C1"
    elif damage == "formula":
        wb["master"]["C2"] = "=1+1"
    elif damage == "bad building code":
        wb["Locations"]["F2"] = "MRB4"
    elif damage == "bad yes/no":
        ws = wb["master"]
        ws.cell(2, [c.value for c in ws[1]].index("s2d_q2 normalized") + 1, "Maybe")
    elif damage == "unknown form":
        wb["s2a1_q5"]["A2"] = "999"
    elif damage == "moved column":
        ws = wb["s3_q1"]
        a, b = ws["C1"].value, ws["D1"].value
        ws["C1"], ws["D1"] = b, a
    elif damage == "deleted sheet":
        del wb["s2e_q6"]
    path = tmp_path / "damaged.xlsx"
    wb.save(path)
    _, _, problems = build.check(path)
    assert any(p.level == workbook.BLOCK for p in problems), damage
    assert not build.run(path).ok
