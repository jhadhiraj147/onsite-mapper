"""On Site mapper on MOCK data: invented BMR 2025 + SFC forms, each exercising one rule, with every
expected On Site value written down beforehand (tests/mock/build_mock.py)."""
import copy
import pathlib
import sys

import pytest

TOOL = pathlib.Path(__file__).resolve().parents[1]            # mapper tool/
sys.path.insert(0, str(TOOL / "code"))
sys.path.insert(0, str(TOOL / "tests" / "mock"))
import build_mock  # noqa: E402
from onsite_mapper import build, spec, workbook  # noqa: E402
from onsite_mapper.prepare import write_work  # noqa: E402


@pytest.fixture(scope="module")
def mock(tmp_path_factory):
    d = tmp_path_factory.mktemp("mock")
    bmr, sfc, E = build_mock.build(d)
    res = build.run(bmr, sfc)
    return bmr, sfc, E, res


def test_mock_inputs_build(mock):
    *_, res = mock
    assert res.ok, [p.what for p in res.problems]


def test_every_written_down_value(mock):
    _, _, E, res = mock
    fails = build_mock.check(res.rows, res.notes, E)
    assert not fails, fails


def test_the_check_catches_wrong_values(mock):
    _, _, E, res = mock
    bad = copy.deepcopy(E)
    targets = {("905", "587.2"), ("903", "107.1"), ("907", "792.1")}
    for e in bad:
        if (e["form"], e["code"]) in targets:
            e["value"] = "WRONG"
    assert len(build_mock.check(res.rows, res.notes, bad)) == len(targets)


def test_the_check_catches_broken_layout(mock):
    _, _, E, res = mock
    rows = [list(r) for r in res.rows]
    next(r for r in rows if r[0] == "901" and r[2] == "205")[5] = "text in section 6"
    assert any("5B/6" in f for f in build_mock.check(rows, res.notes, E))
    rows = [r for r in res.rows if not (r[0] == "902" and r[2] == "28")]
    assert any("ask order" in f for f in build_mock.check(rows, res.notes, E))


def test_absl2_is_refused_not_dropped(mock, tmp_path):
    bmr, sfc, _, _ = mock
    S = {sn: [dict(d) for d in workbook.read(sfc, "sfc").dicts(sn)] for sn in spec.work_layout("sfc")}
    S["s7_q10"].append({"bmr_number": "907", "row_index": 1, "c1": "Mock ABSL-2 agent"})
    write_work(tmp_path / "sfc_absl2.xlsx", "sfc", S)
    res = build.run(bmr, tmp_path / "sfc_absl2.xlsx")
    assert not res.ok
    assert any("ABSL-2" in p.what for p in res.problems)


def test_without_the_sfc_file_bmr_sections_are_unchanged(mock):
    bmr, sfc, _, res = mock
    alone = build.run(bmr)
    assert alone.ok
    with_sfc = {}
    for r in res.rows:
        with_sfc.setdefault((r[0], r[2]), []).append(r)
    without = {}
    for r in alone.rows:
        without.setdefault((r[0], r[2]), []).append(r)
    sfc_owned = set(spec.STAGE2_SECTIONS) | {"226", "227"}
    assert all(without[k] == v for k, v in with_sfc.items() if k[1] not in sfc_owned)


def test_scale_and_consistency(mock, tmp_path):
    bmr, sfc, _, res = mock
    B = {sn: [] for sn in spec.work_layout("bmr_v2025")}
    S = {sn: [] for sn in spec.work_layout("sfc")}
    for k in range(10):
        for book, D in ((workbook.read(bmr, "bmr_v2025"), B), (workbook.read(sfc, "sfc"), S)):
            for sn in D:
                for d in book.dicts(sn):
                    d = dict(d)
                    d["bmr_number"] = f"{int(d['bmr_number']) * 100 + k:05d}"
                    D[sn].append(d)
    write_work(tmp_path / "b.xlsx", "bmr_v2025", B)
    write_work(tmp_path / "s.xlsx", "sfc", S)
    big = build.run(tmp_path / "b.xlsx", tmp_path / "s.xlsx")
    assert big.ok and len(big.forms) == 10 * len(res.forms)
    one = {}
    for r in res.rows:
        one.setdefault(r[0], []).append(r[1:])
    many = {}
    for r in big.rows:
        many.setdefault(r[0], []).append(r[1:])
    assert all(many[f"{int(f) * 100 + k:05d}"] == one[f] for f in one for k in range(10))
