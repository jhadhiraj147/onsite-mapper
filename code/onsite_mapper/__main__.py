"""Command line:

  python -m onsite_mapper prepare --bmr bmr_v2025.xlsx [--sfc sfc.xlsx] --out DIR
      exporter workbooks -> the mapper's input workbooks, ready for people to fill
  python -m onsite_mapper check   --bmr bmr_v2025_work.xlsx [--sfc sfc_work.xlsx]
      list every problem in the filled input (nothing is built)
  python -m onsite_mapper build   --bmr bmr_v2025_work.xlsx [--sfc sfc_work.xlsx] --out onsite_import.xlsx
                                  [--report report.xlsx] [--per-stage DIR]
      the On Site import (+ report); refused while a blocking problem remains
"""
import argparse
import sys

from . import build, prepare, workbook


def main(argv=None):
    ap = argparse.ArgumentParser(prog="onsite_mapper")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("prepare", "check", "build"):
        p = sub.add_parser(name)
        p.add_argument("--bmr", required=True)
        p.add_argument("--sfc")
        if name in ("prepare", "build"):
            p.add_argument("--out", required=True)
        if name == "build":
            p.add_argument("--report")
            p.add_argument("--per-stage")
    a = ap.parse_args(argv)
    if a.cmd == "prepare":
        for f in prepare.prepare(a.bmr, a.sfc, a.out):
            print("wrote", f)
        return 0
    if a.cmd == "check":
        _, _, problems = build.check(a.bmr, a.sfc)
        for p in problems:
            print(f"{p.level:5s} {p.book} {p.sheet}!{p.cell}: {p.what}")
        blocks = sum(p.level == workbook.BLOCK for p in problems)
        print(f"{blocks} blocking, {len(problems) - blocks} warnings")
        return 1 if blocks else 0
    res = build.build(a.bmr, a.sfc, a.out, a.report, a.per_stage)
    if not res.ok:
        print("NOT built. Blocking problems:")
        for p in res.problems:
            if p.level == workbook.BLOCK:
                print(f"  {p.book} {p.sheet}!{p.cell}: {p.what}")
        return 1
    print(f"wrote {a.out}: {len(res.forms)} forms, {len(res.rows)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
