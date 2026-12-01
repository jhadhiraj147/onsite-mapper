#!/usr/bin/env python3
"""The full end-to-end test of the On Site mapper. Writes tests/TEST_RESULTS.md.

  python "mapper tool/tests/run_full_test.py"          (needs openpyxl; the repository's .venv has it)

1. Inputs (tests/sample/): raw input is exactly the extraction tools' format; normalized input is raw
   input plus the added columns and sheet only (every exported cell unchanged), in the template's layout.
2. Real data: python run.py (check, then build), run in a copy of the tool holding the sample batch,
   compared cell for cell with what was submitted to On Site (tests/expected/), as one file and stage
   by stage; then checks and balances worked out from the input with rules of their own
   (tests/real_data_checks.py). No test touches the tool's own raw input/, normalized input/, output/.
3. Mock data (tests/mock/): invented forms, each exercising one rule, against values written down
   beforehand, plus rules every form must follow.
4. Input rules: damaged inputs and the team's own old copies are refused; 32 more damages
   (tests/refusals.py) refused at the exact cell, or accepted with a warning.
5. Prepare: raw input -> the normalized-input layout -> a build.
6. ABSL-2 data is refused, not dropped.  7. Scale: 300 forms.  8. Same input, same output.
9. Dummy data (tests/dummy/): 57 invented forms, one mechanism each (merging, concatenation, copies,
   categorization, rooms, ...), against 552 values written down by hand; every one of them is shown to
   fail when wrong.
10. Every input column traced to the import (tests/COLUMN_MAP.md); the team's mapping fully sent.
11. Random data (tests/fuzz.py): hundreds of random batches; properties and metamorphic checks.
"""
import collections
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import openpyxl

TOOL = Path(__file__).resolve().parents[1]
TESTS = TOOL / "tests"
sys.path.insert(0, str(TOOL / "code"))
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(TESTS / "mock"))
sys.path.insert(0, str(TESTS / "dummy"))
import build_dummy  # noqa: E402
import build_mock  # noqa: E402
import column_map  # noqa: E402
import fuzz  # noqa: E402
import helpers  # noqa: E402
import real_data_checks  # noqa: E402
import refusals  # noqa: E402
from onsite_mapper import build, spec, workbook  # noqa: E402
from onsite_mapper.prepare import write_work  # noqa: E402

RAW, NORM, TPL = helpers.SAMPLE_RAW, helpers.SAMPLE_NORM, TOOL / "normalized input template"
BOX = OUT = None        # a copy of the tool holding the sample batch, where 'python run.py' runs (set in main)
EXPECTED, MOCK, DUMMY = TESTS / "expected", TESTS / "mock", TESTS / "dummy"
RESULTS = []
SKIPPED = []
GAPS = {}
TRACE = {}
HAVE_REAL = all(p.exists() for p in (RAW / "bmr_v2025.xlsx", RAW / "sfc.xlsx", NORM / "bmr_v2025_work.xlsx",
                                     NORM / "sfc_work.xlsx", EXPECTED / "onsite_import.xlsx"))
HAVE_TEAM = (TESTS / "provenance" / "team_bmr2025.xlsx").exists()
NO_REAL = "the real sample (tests/sample, tests/expected) is shared privately and is not in this copy"


def skip(name, why=NO_REAL):
    SKIPPED.append((name, why))
    print(f"[SKIP] {name}: {why}")


def record(name, ok, detail):
    RESULTS.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def sandbox(td):
    """a copy of the tool with the sample batch in its folders: python run.py runs exactly as staff run it,
    and the tool's own raw input/, normalized input/ and output/ (whatever batch is in them) are never touched"""
    box = Path(td) / "mapper tool"
    box.mkdir()
    shutil.copy(TOOL / "run.py", box / "run.py")
    shutil.copytree(TOOL / "code", box / "code", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(TPL, box / "normalized input template")
    shutil.copytree(RAW, box / "raw input")
    shutil.copytree(NORM, box / "normalized input")
    return box


def run(*args):
    """python run.py ... exactly as a person runs it (in the sandbox copy of the tool)"""
    t = time.time()
    p = subprocess.run([sys.executable, str(BOX / "run.py"), *map(str, args)], cwd=BOX, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip(), time.time() - t


def cli(*args):
    """the same mapper through python -m onsite_mapper, for inputs outside the four folders"""
    p = subprocess.run([sys.executable, "-m", "onsite_mapper", *map(str, args)], cwd=TOOL,
                       env={"PYTHONPATH": str(TOOL / "code"), "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def rows_of(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    it = wb["Import"].iter_rows(values_only=True)
    hdr = list(next(it))
    rows = [[None if v == "" else v for v in r] for r in it if r[0] is not None]
    wb.close()
    return hdr, rows


def compare(mine_path, exp_path):
    hm, m = rows_of(mine_path)
    he, e = rows_of(exp_path)
    cells = sum(1 for r in e for v in r if v is not None)
    diff = [i for i, (a, b) in enumerate(zip(m, e)) if a != b or [type(x) for x in a] != [type(x) for x in b]]
    fe, fm = collections.OrderedDict(), collections.OrderedDict()
    for r in e:
        fe.setdefault(r[0], []).append(r)
    for r in m:
        fm.setdefault(r[0], []).append(r)
    same = sum(1 for f in fe if fm.get(f) == fe[f])
    ok = hm == he == spec.OUTPUT_HEADER and len(m) == len(e) and not diff
    return ok, f"{len(m):,} rows / {len(e):,} expected, {cells:,} filled cells, {len(diff)} differing rows, forms identical {same}/{len(fe)}"


def sheets_of(path):
    wb = openpyxl.load_workbook(path)
    out = {}
    for ws in wb.worksheets:
        grid = list(ws.iter_rows(values_only=True))
        out[ws.title] = ([("" if v is None else str(v)) for v in grid[0]] if grid else [],
                         [[None if v == "" else v for v in r] for r in grid[1:] if any(v not in (None, "") for v in r)],
                         {c.value: (c.comment.text if c.comment else None) for c in ws[1]} if grid else {})
    wb.close()
    return out


def inputs():
    for folder, name in (("bmr_v2025", "bmr_v2025.xlsx"), ("sfc", "sfc.xlsx")):
        raw = sheets_of(RAW / name)
        lay, notes = spec.export_layout(folder), spec.export_notes(folder)
        ok = list(raw) == list(lay) and all(raw[s][0] == h for s, h in lay.items()) and \
            all(raw[s][2].get(c) == notes[s].get(c) for s, h in lay.items() for c in h if notes[s].get(c))
        record(f"1a. sample raw input/{name} = the extraction tool's format", ok,
               f"{len(raw)} sheets, headers and hover text as the extractor writes them; "
               f"{len(raw['master'][1])} forms")
    for folder, raw_name, norm_name, tpl in (("bmr_v2025", "bmr_v2025.xlsx", "bmr_v2025_work.xlsx", "bmr_v2025_work_template.xlsx"),
                                             ("sfc", "sfc.xlsx", "sfc_work.xlsx", "sfc_work_template.xlsx")):
        raw, norm, t = sheets_of(RAW / raw_name), sheets_of(NORM / norm_name), sheets_of(TPL / tpl)
        layout_ok = list(norm) == list(t) and all(norm[s][0] == t[s][0] for s in t)
        changed = 0
        for sn, (h, rows, _) in raw.items():
            nh, nrows, _ = norm[sn]
            keep = [nh.index(c) for c in h]
            projected = [[r[j] if j < len(r) else None for j in keep] for r in nrows]
            projected = [p for p in projected if any(v is not None for v in p)]
            changed += sum(1 for a, b in zip(rows, projected) if a != b) + abs(len(rows) - len(projected))
        added = sum(1 for s in t for c in t[s][0] if c.endswith(spec.TWIN_SUFFIX))
        extra = [s for s in norm if s not in raw]
        record(f"1b. sample normalized input/{norm_name} = raw input + added columns only",
               layout_ok and changed == 0,
               f"layout = template: {layout_ok}; {added} yellow columns{' + sheet ' + ', '.join(extra) if extra else ''}; "
               f"exported cells changed: {changed}")


def real_data():
    code, out, _ = run("check")
    record("2a. python run.py check", code == 0, out.splitlines()[-1])
    code, out, secs = run()
    record("2b. python run.py (build)", code == 0, f"{out.splitlines()[-1].split(': ', 1)[-1].split(';')[0]} in {secs:.1f} s")
    ok, d = compare(OUT / "onsite_import.xlsx", EXPECTED / "onsite_import.xlsx")
    record("2c. the onsite_import.xlsx python run.py writes = what was submitted (all sections)", ok, d)
    with tempfile.TemporaryDirectory() as td:
        res = build.build(NORM / "bmr_v2025_work.xlsx", NORM / "sfc_work.xlsx", Path(td) / "x.xlsx", per_stage_dir=Path(td))
        for k, name in ((1, "stage 1: sections 1-2E (+ empty 5B, 6)"), (2, "stage 2: sections 2F, 2G, 3"),
                        (3, "stage 3: sections 4A, 4B, 5A")):
            ok, d = compare(Path(td) / f"stage{k}.xlsx", EXPECTED / f"stage{k}.xlsx")
            record(f"2d. {name} = submitted", ok and res.ok, d)
    wb = openpyxl.load_workbook(OUT / "onsite_import.xlsx")
    comments = sum(1 for row in wb["Import"].iter_rows() for c in row if c.comment)
    record("2e. the output is pure data in On Site's template columns", wb.sheetnames == ["Import"] and comments == 0,
           f"sheets {wb.sheetnames}, {comments} comments, 19 columns = On Site's import template")


def columns():
    fails, res = column_map.check()
    TRACE.update(res)
    column_map.write_markdown(res, TESTS / "COLUMN_MAP.md")
    c = collections.Counter(r["status"] for r in res.values())
    n_tw = sum(len(v) for v in spec.NORMALIZED.values())
    record("10. every input column traced to the import (tests/COLUMN_MAP.md)", not fails,
           f"{len(res)} columns: {c['sent']} sent, {c['decides']} decide a Yes/No or gate, "
           f"{c['ignored'] + c['presence']} not sent (each with its reason); every column the team's mapping "
           f"sends reaches the import; {n_tw - len(column_map.DEAD_TWINS)} of {n_tw} yellow columns change the "
           f"import, the other {len(column_map.DEAD_TWINS)} are listed as unused; {len(fails)} failures" +
           (f": {fails[:2]}" if fails else ""))


def real_checks():
    out, nf, gaps = real_data_checks.run_checks(TRACE or None)
    GAPS.update(gaps)
    for k, (n, fails) in out.items():
        record(f"2f. real data, {real_data_checks.NAMES[k]} (worked out from the input)", not fails,
               f"{n:,} checks over {nf} forms, {len(fails)} failures" + (f": {fails[:2]}" if fails else ""))


def refused():
    res = refusals.run_all()
    bad = [(n, d) for n, ok, d in res if not ok]
    record(f"4b. {len(res)} more damaged or unusual inputs: refused at the exact cell, or built with a warning",
           not bad, f"{len(refusals.REFUSED)} refused, {len(refusals.ACCEPTED)} accepted" +
           (f"; FAILED: {bad[:2]}" if bad else ""))


def dummy_data():
    bmr, sfc, E, scen, b = build_dummy.build(DUMMY)
    (DUMMY / "expected.json").write_text(__import__("json").dumps(E, indent=1, ensure_ascii=False))
    build_dummy.write_catalog(scen, E, DUMMY / "SCENARIOS.md")
    out = DUMMY / "outputs"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    code, _ = cli("build", "--bmr", bmr, "--sfc", sfc, "--out", out / "onsite_import.xlsx")
    res = build.run(bmr, sfc)
    fails = build_dummy.check(res, E) if res.ok else ["not built"]
    dead = [e for e, bad in build_dummy.mutants(E) if not build_dummy.check_expectations(res, [bad])]
    same = [list(r) for r in helpers.run_mem(b.B, b.S).rows] == [list(r) for r in res.rows]
    record("9. dummy data: every value written down by hand (tests/dummy/SCENARIOS.md)",
           code == 0 and not fails and not dead and same,
           f"{len({f for f, _, _ in scen})} invented forms, {len(E)} checks, {len(fails)} failures; each check "
           f"made wrong fails ({len(E) - len(dead)}/{len(E)}); files = memory: {same}" +
           (f": {fails[:3]}" if fails else ""))


def random_data(batches=200):
    t = time.time()
    n, forms, fails = fuzz.run(batches=batches, seed=20261201, files_every=25)
    kinds = collections.Counter(f.split(" ")[0] for _, f in fails)
    record(f"11. random data: {n} batches, {forms:,} invented forms", not fails,
           f"never refused or crashed, On Site's layout kept, no word the input does not hold, the same twice "
           f"and from files; shuffled rows, renumbered forms, split batches, empty rows, spaces, redundant "
           f"normalized answers, upper-cased names, no SFC file: no change; {len(fails)} failures "
           f"{dict(kinds) if fails else ''} in {time.time() - t:.0f} s" + (f": {fails[:2]}" if fails else ""))


def mock_data():
    b, s, E = build_mock.build(MOCK)
    out = MOCK / "outputs"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    code, _ = cli("build", "--bmr", b, "--sfc", s, "--out", out / "onsite_import.xlsx")
    res = build.run(b, s)
    fails = build_mock.check(res.rows, res.notes, E)
    record("3. mock data: every written-down value + rules for every form", code == 0 and not fails,
           f"{len(res.forms)} mock forms, {len(E)} expectations, {len(fails)} failures" + (f": {fails[:3]}" if fails else ""))


def damaged(tmp):
    for damage in ("added column", "renamed header", "formula", "bad building code", "bad yes/no", "unknown form",
                   "moved column", "deleted sheet"):
        wb = openpyxl.load_workbook(NORM / "bmr_v2025_work.xlsx")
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
            a, b_ = ws["C1"].value, ws["D1"].value
            ws["C1"], ws["D1"] = b_, a
        elif damage == "deleted sheet":
            del wb["s2e_q6"]
        p = tmp / f"{damage.replace('/', '-').replace(' ', '_')}.xlsx"
        wb.save(p)
        code, txt = cli("build", "--bmr", p, "--out", tmp / "x.xlsx")
        record(f"4. refused: {damage}", code != 0, txt.splitlines()[1].strip() if code else "BUILT (should not)")
    if not HAVE_TEAM:
        skip("4. refused: the team's own copies", "tests/provenance is shared privately and is not in this copy")
        return
    code, txt = cli("check", "--bmr", TESTS / "provenance" / "team_bmr2025.xlsx", "--sfc", TESTS / "provenance" / "team_sfc1.xlsx")
    record("4. refused: the team's own copies (extra columns, renamed columns, their own Locations, gates)",
           code != 0, txt.splitlines()[-1])


def prepare_path(tmp):
    code0, txt0, _ = run("prepare")                     # the sandbox already holds a normalized input
    guarded = code0 != 0 and "already has files" in txt0
    code, txt = cli("prepare", "--bmr", RAW / "bmr_v2025.xlsx", "--sfc", RAW / "sfc.xlsx", "--out", tmp / "prepared")
    ok = code == 0 and guarded
    for folder, name, tpl in (("bmr_v2025", "bmr_v2025_work.xlsx", "bmr_v2025_work_template.xlsx"),
                              ("sfc", "sfc_work.xlsx", "sfc_work_template.xlsx")):
        a, t = sheets_of(tmp / "prepared" / name), sheets_of(TPL / tpl)
        ok &= list(a) == list(t) and all(a[s][0] == t[s][0] for s in t)
    locs = len(sheets_of(tmp / "prepared" / "bmr_v2025_work.xlsx")["Locations"][1])
    code2, txt2 = cli("build", "--bmr", tmp / "prepared" / "bmr_v2025_work.xlsx", "--sfc",
                      tmp / "prepared" / "sfc_work.xlsx", "--out", tmp / "prepared" / "import.xlsx")
    record("5. prepare: raw input -> template layout (empty yellow columns) -> build", ok and code2 == 0,
           f"layout = template, and python run.py prepare refuses to overwrite people's work: {ok}; Locations "
           f"pre-filled with {locs} lab entries; build before normalizing: {txt2.splitlines()[-1].split(': ', 1)[-1]}")


def absl2(tmp):
    S = {sn: [dict(d) for d in workbook.read(MOCK / "sfc_work.xlsx", "sfc").dicts(sn)] for sn in spec.work_layout("sfc")}
    S["s7_q10"].append({"bmr_number": "907", "row_index": 1, "c1": "Mock ABSL-2 agent"})
    write_work(tmp / "sfc_absl2.xlsx", "sfc", S)
    code, txt = cli("build", "--bmr", MOCK / "bmr_v2025_work.xlsx", "--sfc", tmp / "sfc_absl2.xlsx", "--out", tmp / "a.xlsx")
    record("6. ABSL-2 (SFC form S7) data refused, not dropped", code != 0 and "ABSL-2" in txt,
           txt.splitlines()[1].strip() if code else "BUILT (should not)")


def scale(tmp, copies=25):
    bmr, sfc = workbook.read(MOCK / "bmr_v2025_work.xlsx", "bmr_v2025"), workbook.read(MOCK / "sfc_work.xlsx", "sfc")
    B = {sn: [] for sn in spec.work_layout("bmr_v2025")}
    S = {sn: [] for sn in spec.work_layout("sfc")}
    for k in range(copies):
        for book, D in ((bmr, B), (sfc, S)):
            for sn in D:
                for d in book.dicts(sn):
                    d = dict(d)
                    d["bmr_number"] = f"{int(d['bmr_number']) * 100 + k:05d}"
                    D[sn].append(d)
    write_work(tmp / "big_bmr.xlsx", "bmr_v2025", B)
    write_work(tmp / "big_sfc.xlsx", "sfc", S)
    t = time.time()
    code, _ = cli("build", "--bmr", tmp / "big_bmr.xlsx", "--sfc", tmp / "big_sfc.xlsx", "--out", tmp / "big.xlsx")
    secs = time.time() - t
    _, big = rows_of(tmp / "big.xlsx")
    _, one = rows_of(MOCK / "outputs" / "onsite_import.xlsx")
    by, ref = collections.defaultdict(list), collections.defaultdict(list)
    for r in big:
        by[r[0]].append(r[1:])
    for r in one:
        ref[r[0]].append(r[1:])
    same = all(by[f"{int(f) * 100 + k:05d}"] == ref[f] for f in ref for k in range(copies))
    record(f"7. scale: {len(by)} forms in one batch", code == 0 and same,
           f"{len(big):,} rows in {secs:.1f} s; every copy identical to its original form: {same}")


def deterministic(tmp):
    build.build(NORM / "bmr_v2025_work.xlsx", NORM / "sfc_work.xlsx", tmp / "again.xlsx")
    same = rows_of(tmp / "again.xlsx") == rows_of(OUT / "onsite_import.xlsx")
    record("8. same input -> same output", same, "a second build is identical, cell for cell")


def _order(name):
    num = name.split(". ")[0]
    m = __import__("re").match(r"(\d+)([a-z]?)", num)
    return (int(m.group(1)), m.group(2)) if m else (99, num)


def write_results():
    passed = sum(ok for _, ok, _ in RESULTS)
    lines = ["# On Site mapper: full test results", "",
             f"Run {time.strftime('%Y-%m-%d %H:%M')} with `python \"mapper tool/tests/run_full_test.py\"`. "
             f"**{passed} of {len(RESULTS)} checks passed.**" +
             (f" {len(SKIPPED)} skipped: {NO_REAL}." if SKIPPED else ""), "",
             "Real data = the 61 BMR 2025 forms and their 20 SFC forms in `tests/sample/`: `raw input/` (as "
             "exported) -> `normalized input/` (as people normalized it) -> `python run.py`, run in a copy of "
             "the tool, compared with what was submitted to On Site for those forms (`tests/expected/`), and "
             "checked against the input with rules of the test's own. No test reads or writes the tool's own "
             "`raw input/`, `normalized input/` or `output/`. Mock data (`tests/mock/`) and dummy data (`tests/dummy/`) = invented forms, each "
             "built to exercise one rule, with every expected value written down beforehand. Random data = "
             "invented batches made fresh from a seed (`tests/fuzz.py`).", "",
             "| # | Check | Result | Details |", "|---|---|---|---|"]
    for name, ok, detail in sorted(RESULTS + [(n, None, w) for n, w in SKIPPED], key=lambda x: _order(x[0])):
        num, _, text = name.partition(". ")
        verdict = "skipped" if ok is None else ("PASS" if ok else "**FAIL**")
        lines.append(f"| {num} | {text} | {verdict} | {detail.replace('|', '/')} |")
    if GAPS:
        lines += ["", "## Known gaps in the real data (counted, not failures)", "",
                  "Answers the agreed mapping rules do not send. They were not sent in the submission either; "
                  "each needs a decision before it changes.", "", "| Rows | What | Example |", "|---|---|---|"]
        for topic, ex in GAPS.items():
            lines.append(f"| {len(ex)} | {topic} | {ex[0].replace('|', '/')} |")
    (TESTS / "TEST_RESULTS.md").write_text("\n".join(lines) + "\n")
    print(f"\n{passed}/{len(RESULTS)} passed" + (f", {len(SKIPPED)} skipped" if SKIPPED else "") +
          " -> tests/TEST_RESULTS.md")
    return passed == len(RESULTS)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as bd:
        if HAVE_REAL:
            BOX = sandbox(bd)
            OUT = BOX / "output"
            inputs()
            real_data()
        else:
            skip("1-2. real data: inputs, python run.py, what was submitted, stage by stage")
        columns()
        real_checks() if HAVE_REAL else skip("2f. real data, checks and balances")
        mock_data()
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            damaged(tmp) if HAVE_REAL else skip("4. damaged copies of the real sample")
            refused()
            prepare_path(tmp) if HAVE_REAL else skip("5. prepare on the real sample")
            absl2(tmp)
            scale(tmp)
            deterministic(tmp) if HAVE_REAL else skip("8. same input, same output (real sample)")
        dummy_data()
        random_data(int(sys.argv[1]) if len(sys.argv) > 1 else 200)
    sys.exit(0 if write_results() else 1)
