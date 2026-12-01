"""The On Site mapper on DUMMY data (tests/dummy: invented forms, one mechanism each, every value
written down by hand), on damaged inputs (tests/refusals.py), on where every input column goes
(tests/column_map.py), on random inputs (tests/fuzz.py) and with checks and balances on the real data
(tests/real_data_checks.py)."""
import pathlib
import sys

import pytest

TESTS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(TESTS / "dummy"))
import build_dummy  # noqa: E402
import column_map  # noqa: E402
import fuzz  # noqa: E402
import helpers  # noqa: E402
import real_data_checks  # noqa: E402
import refusals  # noqa: E402
from onsite_mapper import build  # noqa: E402


@pytest.fixture(scope="module")
def dummy(tmp_path_factory):
    d = tmp_path_factory.mktemp("dummy")
    bmr, sfc, E, scen, b = build_dummy.build(d)
    return bmr, sfc, E, b, build.run(bmr, sfc)


def test_dummy_inputs_build(dummy):
    *_, res = dummy
    assert res.ok, [p.what for p in res.problems]


def test_dummy_every_written_down_value(dummy):
    _, _, E, _, res = dummy
    fails = build_dummy.check(res, E)
    assert not fails, fails


def test_dummy_every_check_can_fail(dummy):
    _, _, E, _, res = dummy
    dead = [e for e, bad in build_dummy.mutants(E) if not build_dummy.check_expectations(res, [bad])]
    assert not dead, dead[:5]


def test_dummy_files_equal_memory(dummy):
    _, _, _, b, res = dummy
    assert [list(r) for r in helpers.run_mem(b.B, b.S).rows] == [list(r) for r in res.rows]


@pytest.mark.parametrize("case", refusals.REFUSED + refusals.ACCEPTED, ids=lambda c: c.__name__)
def test_refused_or_accepted(case, tmp_path):
    ok, detail = refusals.run_case(case, tmp_path)
    assert ok, detail


def test_every_input_column_is_accounted_for():
    fails, _ = column_map.check()
    assert not fails, fails


def test_random_inputs():
    batches, forms, fails = fuzz.run(batches=40, seed=7, files_every=20)
    assert not fails, fails[:5]


@pytest.mark.skipif(not (helpers.SAMPLE_NORM / "bmr_v2025_work.xlsx").exists(),
                    reason="the real sample (tests/sample) is shared privately, not in this copy")
def test_real_data_checks_and_balances():
    out, _, _ = real_data_checks.run_checks()
    fails = {k: v[1] for k, v in out.items() if v[1]}
    assert not fails, fails
