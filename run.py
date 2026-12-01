#!/usr/bin/env python3
"""On Site mapper: one command, paths relative to this folder. Instructions: README.md.

  python run.py prepare      raw input/  ->  normalized input/ with the yellow columns and the Locations
                             sheet added, empty, ready to fill (refuses to overwrite: add --overwrite)
  python run.py check        list every problem in normalized input/ (nothing is built)
  python run.py              normalized input/  ->  output/onsite_import.xlsx  (+ onsite_import_report.xlsx)
  python run.py template     rebuild the empty workbooks in normalized input template/ (maintainers)

Needs Python 3.9 or newer with openpyxl: pip install -r requirements.txt
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "code"))
from onsite_mapper import build, prepare, workbook  # noqa: E402
from onsite_mapper.prepare import write_work  # noqa: E402

RAW = HERE / "raw input"
NORM = HERE / "normalized input"
OUT = HERE / "output"
TPL = HERE / "normalized input template"
BMR_RAW, SFC_RAW = RAW / "bmr_v2025.xlsx", RAW / "sfc.xlsx"
BMR, SFC = NORM / "bmr_v2025_work.xlsx", NORM / "sfc_work.xlsx"


def show(problems):
    for p in problems:
        print(f"  {p.level:5s} {p.book} {p.sheet}!{p.cell}: {p.what}")
    blocks = sum(p.level == workbook.BLOCK for p in problems)
    print(f"{blocks} blocking, {len(problems) - blocks} warnings")
    return blocks


def main(argv):
    cmd = argv[0] if argv else "build"
    if cmd in ("build", "check"):
        if not BMR.exists():
            print(f"missing {BMR.relative_to(HERE)}")
            return 1
        sfc = SFC if SFC.exists() else None
        if cmd == "check":
            _, _, problems = build.check(BMR, sfc)
            return 1 if show(problems) else 0
        OUT.mkdir(exist_ok=True)
        res = build.build(BMR, sfc, OUT / "onsite_import.xlsx", OUT / "onsite_import_report.xlsx")
        if not res.ok:
            print("NOT built: fix the blocking problems (also listed in output/onsite_import_report.xlsx):")
            show([p for p in res.problems if p.level == workbook.BLOCK])
            return 1
        print(f"wrote output/onsite_import.xlsx: {len(res.forms)} forms, {len(res.rows)} rows "
              f"({'with' if sfc else 'without'} an SFC file); report: output/onsite_import_report.xlsx")
        return 0
    if cmd == "prepare":
        if not BMR_RAW.exists():
            print(f"missing {BMR_RAW.relative_to(HERE)}")
            return 1
        targets = [BMR] + ([SFC] if SFC_RAW.exists() else [])
        if any(p.exists() for p in targets) and "--overwrite" not in argv:
            print("normalized input/ already has files (people's work would be lost); add --overwrite to replace them")
            return 1
        for f in prepare.prepare(BMR_RAW, SFC_RAW if SFC_RAW.exists() else None, NORM):
            print("wrote", f.relative_to(HERE))
        return 0
    if cmd == "template":
        TPL.mkdir(exist_ok=True)
        for folder, name in (("bmr_v2025", "bmr_v2025_work_template.xlsx"), ("sfc", "sfc_work_template.xlsx")):
            write_work(TPL / name, folder, {})
            print("wrote", (TPL / name).relative_to(HERE))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
