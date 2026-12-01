#!/usr/bin/env python3
"""Make the sample data in "mapper tool" from the team's work on the BMR 2025 forms:

  raw input/          bmr_v2025.xlsx, sfc.xlsx: exactly what the extraction tools export, written by
                      the extractor's own writer (src/ibc/export_workbook.build_workbook)
  normalized input/   bmr_v2025_work.xlsx, sfc_work.xlsx: the same files with the yellow
                      "… normalized" columns and the Locations sheet added and filled, nothing else.
                      The team's extra columns (helper columns, gate columns, PI/Form copies, blank
                      headers, their own Locations sheet) are gone.
  tests/expected/     what was submitted to On Site for those forms: stages 1, 2, 3 and the
                      combined import

Sources (read-only):
  tests/provenance/team_bmr2025.xlsx                team's BMR 2025 copy (stages 1 and 3 read it)
  tests/provenance/team_sfc1.xlsx                   team's SFC copy (= ~/Downloads/Mapping/SFC-mapping/sfc1.xlsx)
  tests/provenance/stage1_lexicons.json             stage 1's word lists (yes/no and agent names)
  tests/provenance/stage1_agent_pairs_2025.json     which agent rows stage 1 lined up
  tests/provenance/stage1_joins_2025.json           stage 1's record of broadcast / shared agent rows
  tests/provenance/stage3_location_decisions.json   the room stage 3 took from each location cell
  stage1data/, stage2data/, stage3data/             the three files submitted to On Site (repository)
  stage2data/SFC_normalized.xlsx                    what stage 2 read (only to verify the SFC input)

How the yellow columns are filled (each = what the accepted stage actually used):
  * yes/no: the team's own normalized value; where the team had none, the decision stage 1's word
    list made when it differs from reading the plain answer (columns stage 3 reads keep the team's
    value only: stage 3 never used the word list);
  * agent names: 2B Q2 = stage 1's normalized name (its code 575 value); the other 2B/2C tables =
    the name of the agent row stage 1 joined them to, so the mapper's exact-name join lines up the
    same rows (a row stage 1 broadcast to every agent keeps its own name, so it is broadcast again);
  * device type, SFC vocabulary: the team's normalized value;
  * Locations sheet: one row per room stage 3 took from each S3 Q1 / S3 Q2 location cell;
  * SFC: the two fixes build_sfc_normalized.py applies (Luer-lock tick, BMR 066 containment rows).

Run from the repository root:  .venv/bin/python "mapper tool/tests/make_sample_inputs.py"
(This overwrites raw input/ and normalized input/ with the sample data.)
"""
import collections
import json
import re
import sys
from pathlib import Path

import openpyxl

TOOL = Path(__file__).resolve().parents[1]
ROOT = TOOL.parent
sys.path.insert(0, str(TOOL / "code"))
sys.path.insert(0, str(ROOT / "src"))                       # only for the extractor's own writer
from onsite_mapper import refdata, spec  # noqa: E402
from onsite_mapper.prepare import write_work  # noqa: E402

PROV = TOOL / "tests" / "provenance"
RAW = TOOL / "tests" / "sample" / "raw input"              # the tests' fixed input (the tool's own folders
INPUTS = TOOL / "tests" / "sample" / "normalized input"    # belong to whoever runs it; copy these there as an example)
EXPECTED = TOOL / "tests" / "expected"


def write_raw(path, folder, sheets):
    """the export columns only, written by the extraction tool's own writer"""
    from ibc.export_workbook import build_workbook
    from ibc.naming import GROUPS_BY_FOLDER, walk_group
    group = GROUPS_BY_FOLDER[folder]
    fields, columns = walk_group(group)
    layout = spec.export_layout(folder)
    master = [{k: r.get(k) for k in layout["master"]} for r in sheets["master"]]
    tables = {sn: [{k: r.get(k) for k in hdr} for r in sheets.get(sn, [])] for sn, hdr in layout.items() if sn != "master"}
    RAW.mkdir(parents=True, exist_ok=True)
    path.write_bytes(build_workbook(group, fields, columns, master, tables))
    print(f"wrote {path.relative_to(ROOT)}: the extraction tool's own format")
TEAM_BMR = PROV / "team_bmr2025.xlsx"
TEAM_SFC = PROV / "team_sfc1.xlsx"
SENT = {1: ROOT / "stage1data" / "22-25minuslast4sections.xlsx",
        2: ROOT / "stage2data" / "stage2_2F-3_onsite_import.xlsx",
        3: ROOT / "stage3data" / "stage3data.xlsx"}
SFC_NORM = ROOT / "stage2data" / "SFC_normalized.xlsx"
STAGE3_READS = {("master", "s3_q3"), ("master", "s3_q6"), ("s3_q2", "c3"), ("s3_q2", "c6"), ("s2b_q6", "c2")}


def c(v):
    """stage 1's cell reading (rules.c)"""
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = str(v).replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"<(\w+)[^>]*>(\s|&nbsp;)*</\1>", "", s)
    s = re.sub(r"[ \t\xa0]+", " ", s)
    s = re.sub(r" *\n *", "\n", s).strip()
    return s if re.sub(r"&nbsp;", " ", re.sub(r"<[^>]+>", "", s)).strip() else ""


def cl(s):
    return re.sub(r"&nbsp;", " ", re.sub(r"<[^>]+>", "", s)).strip()


def key(s):
    return re.sub(r"[^a-z0-9]", "", cl(s).lower())


LEX = json.load(open(PROV / "stage1_lexicons.json"))


def yn_basic(v):
    """stage 1's yes/no reading WITHOUT its word list (what the mapper does)"""
    v = c(v)
    if not v:
        return ""
    k = key(v)
    if k in ("y", "yes"):
        return "Y"
    if k in ("n", "no", "na", "n/a"):
        return "N"
    w = cl(v).lower()
    hasy = bool(re.match(r"\W*(yes|y)\b", w))
    hasn = bool(re.match(r"\W*(no|n|n/?a)\b", w))
    if hasy and not re.search(r"\bno\b", w):
        return "Y"
    if hasn and not re.search(r"\byes\b", w):
        return "N"
    return v


def yn_lex(v):
    k = key(c(v))
    if k in LEX["yn"]:
        return "Y" if LEX["yn"][k] == "Yes" else "N"
    return yn_basic(v)


def team_twin(headers, col):
    """the team's normalized twin of a column (stage 1's matching rule)"""
    k = key(col)
    for hh in headers:
        if hh != col and "normali" in hh.lower() and re.sub(r"normali[sz]ed?'?(dup)?", "", key(hh)) == k:
            return hh
    return None


def load(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    out = {}
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        hdr = ["" if x is None else str(x).strip() for x in rows[0]]
        out[ws.title] = (hdr, [list(r) + [None] * (len(hdr) - len(r)) for r in rows[1:]])
    comments = {}
    for ws in wb.worksheets:
        for cell in (ws[1] if ws.max_row else []):
            if cell.comment and cell.value:
                comments[(ws.title, str(cell.value).strip())] = cell.comment.text
    return out, comments


# =============================================================================== BMR
def build_bmr():
    team, comments = load(TEAM_BMR)
    layout = spec.work_layout("bmr_v2025")
    pairs = json.load(open(PROV / "stage1_agent_pairs_2025.json"))
    broadcast = {(b, sn, key(raw)) for b, sn, raw, _ in json.load(open(PROV / "stage1_joins_2025.json"))["broadcast"]}
    locs = json.load(open(PROV / "stage3_location_decisions.json"))
    sheets, rowno = {}, {}                          # rowno: (sheet, team excel row) -> output row position
    for sn, want in layout.items():
        if sn == spec.LOCATIONS_SHEET:
            continue
        thdr, trows = team[sn]
        src = {}
        for col in want:
            if col.endswith(spec.TWIN_SUFFIX):
                continue
            if col in thdr:
                src[col] = thdr.index(col)
            elif sn == "s2b_q2" and col == "c1" and "c1 old" in thdr:
                src[col] = thdr.index("c1 old")                     # the team renamed the original
            else:
                raise SystemExit(f"team copy lacks {sn}.{col}")
        out = []
        for i, r in enumerate(trows):
            if all(v in (None, "") for v in r):
                continue
            vals = {col: r[j] for col, j in src.items()}
            b = vals["bmr_number"]
            vals["bmr_number"] = f"{int(b):03d}" if isinstance(b, (int, float)) else str(b).strip().zfill(3)
            out.append(vals)
            rowno[(sn, i + 2)] = len(out) - 1
        sheets[sn] = out
    # ---- yes/no and device type: the team's twins (+ stage 1's word-list decisions)
    filled = collections.Counter()
    for (sn, col), kind in spec.BMR_NORMALIZED.items():
        if kind == "agent":
            continue
        thdr, trows = team[sn]
        tw = team_twin(thdr, col)
        for i, r in enumerate(trows):
            pos = rowno.get((sn, i + 2))
            if pos is None:
                continue
            row = sheets[sn][pos]
            v = None
            if tw is not None and r[thdr.index(tw)] not in (None, ""):
                v = r[thdr.index(tw)]
            elif kind == "yes_no" and (sn, col) not in STAGE3_READS:
                d = yn_lex(row[col])
                if d in ("Y", "N") and yn_basic(row[col]) != d:
                    v = "Yes" if d == "Y" else "No"
            if v is not None:
                row[col + spec.TWIN_SUFFIX] = v
                filled[f"{sn}.{col}"] += 1
    # ---- agent names
    agent, eff = LEX["agent"], {}
    for (sn, col), kind in spec.BMR_NORMALIZED.items():
        if kind != "agent":
            continue
        thdr, trows = team[sn]
        cidx = thdr.index("c1 old") if (sn == "s2b_q2" and "c1 old" in thdr) else thdr.index("c1")
        for i, r in enumerate(trows):
            pos = rowno.get((sn, i + 2))
            if pos is None:
                continue
            raw = c(r[cidx])
            name = agent.get(key(raw)) if sn == "s2b_q2" else None
            if name:
                sheets[sn][pos]["c1" + spec.TWIN_SUFFIX] = name
                filled[f"{sn}.c1"] += 1
            eff[(sn, i + 2)] = name or raw
    for p in pairs:
        if not p["group"].startswith(("2B.2", "Select Agent")):
            continue
        base = "s2b_q2" if p["group"].startswith("2B.2") else "s2c_q2"
        if p["left"]:                               # a row that joined nothing keeps its own name
            sn, row = p["left"], p["sib"][p["left"]]
            thdr, trows = team[sn]
            name = agent.get(key(c(trows[row - 2][thdr.index("c1")])))
            if name:
                sheets[sn][rowno[(sn, row)]]["c1" + spec.TWIN_SUFFIX] = name
                filled[f"{sn}.c1"] += 1
            continue
        bname = eff[(base, p["base_row"])]
        for sn, row in p["sib"].items():
            if row is None:
                continue
            thdr, trows = team[sn]
            raw = c(trows[row - 2][thdr.index("c1")])
            if (p["bmr"], sn, key(raw)) in broadcast:
                continue                            # applies to every agent: no single name
            if key(raw) != key(bname):
                sheets[sn][rowno[(sn, row)]]["c1" + spec.TWIN_SUFFIX] = bname
                filled[f"{sn}.c1"] += 1
    # ---- Locations: one row per room stage 3 took from each location cell
    codes = refdata.building_codes()
    loc_rows = []
    for x in locs:
        sn = "s3_q1" if x["col"] == "c1" else "s3_q2"
        ri = sheets[sn][rowno[(sn, x["row"])]]["row_index"]
        loc_rows.append({"bmr_number": x["bmr"], "sheet": sn, "row_index": int(float(ri)), "column": x["col"],
                         "original_entry": x["text"], "building_code": x["code"] if x["code"] in codes else "",
                         "room": x["room"]})
    sheets[spec.LOCATIONS_SHEET] = loc_rows
    sheets["master"].sort(key=lambda r: r["bmr_number"])         # forms in number order
    write_raw(RAW / "bmr_v2025.xlsx", "bmr_v2025", sheets)
    INPUTS.mkdir(parents=True, exist_ok=True)
    out = INPUTS / "bmr_v2025_work.xlsx"
    write_work(out, "bmr_v2025", sheets)
    print(f"wrote {out.relative_to(ROOT)}: {len(sheets['master'])} forms, {len(loc_rows)} location rows")
    print("  yellow cells filled:", dict(sorted(filled.items())))
    return [r["bmr_number"] for r in sheets["master"]]


# =============================================================================== SFC
def fold_header(h):
    """team header 's1_q8 (normallized)' / 'c3 (normalize)' / 'S2_q9 (normallized)' -> source column"""
    m = re.match(r"^\s*([A-Za-z0-9_]+)\s*\(?\s*normal", h, re.I)
    return m.group(1).lower() if m else None


def _load_fix_066():
    lines = (ROOT / "scripts" / "build_sfc_normalized.py").read_text().splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("def fix_066_containment("))
    end = next((i for i in range(start + 1, len(lines)) if lines[i] and not lines[i][0].isspace()), len(lines))
    ns = {"copy": __import__("copy"), "re": re, "log": []}
    exec(compile("\n".join(lines[start:end]), "build_sfc_normalized.fix_066_containment", "exec"), ns)
    return ns["fix_066_containment"]


def build_sfc(forms):
    team, comments = load(TEAM_SFC)
    layout = spec.work_layout("sfc")
    keep = set(forms)
    sheets, carried, dropped = {}, collections.Counter(), set()
    for sn, want in layout.items():
        thdr, trows = team[sn]
        tw = {}
        for j, h in enumerate(thdr):
            src = fold_header(h) if "normal" in h.lower() else None
            if src and src in thdr and h != src:
                tw[src] = j
        out = []
        for r in trows:
            if all(v in (None, "") for v in r) or r[0] is None:
                continue
            b = r[thdr.index("bmr_number")]
            b = f"{int(b):03d}" if isinstance(b, (int, float)) else str(b).strip().zfill(3)
            if b not in keep:                       # only the SFC forms of the BMR 2025 forms
                dropped.add(b)
                continue
            vals = {}
            for col in want:
                if col.endswith(spec.TWIN_SUFFIX):
                    sc = col[: -len(spec.TWIN_SUFFIX)]
                    j = tw.get(sc)
                    vals[col] = r[j] if j is not None and r[j] not in (None, "") else None
                    if vals[col] is not None:
                        carried[f"{sn}.{sc}"] += 1
                else:
                    vals[col] = r[thdr.index(col)]
            vals["bmr_number"] = b
            out.append(vals)
        sheets[sn] = out
    write_raw(RAW / "sfc.xlsx", "sfc", sheets)                    # as exported, before people's fixes
    # fix 5 (build_sfc_normalized): Luer-lock written out instead of ticked -> X
    for r in sheets["s2_q15"]:
        if r.get("c4" + spec.TWIN_SUFFIX) in (None, "") and \
                str(r.get("c4") or "").strip().lower().replace(" ", "") == "luer-lock":
            r["c4" + spec.TWIN_SUFFIX] = "X"
    # fix 7: BMR 066 containment rows realigned to the PDF (066 is a 2022 form: applies only if present)
    if any(r["bmr_number"] == "066" for r in sheets["s2_q16"]):
        fix = _load_fix_066()
        hdr = spec.export_layout("sfc")["s2_q16"]
        packed = [[[r.get(h) for h in hdr], r] for r in sheets["s2_q16"]]
        fix(packed, hdr)
        sheets["s2_q16"] = [dict(zip(hdr, v), **{k: r[k] for k in r if k.endswith(spec.TWIN_SUFFIX)})
                            for v, r in packed]
    out = INPUTS / "sfc_work.xlsx"
    write_work(out, "sfc", sheets)
    print(f"wrote {out.relative_to(ROOT)}: {len(sheets['master'])} SFC forms "
          f"(left out, not BMR 2025 forms: {len(dropped)})")
    print("  yellow cells filled (team's values):", dict(sorted(carried.items())))
    return sheets


def verify_sfc(sheets):
    """the SFC input read back (normalized value, else the original) == what stage 2 read"""
    w = openpyxl.load_workbook(SFC_NORM, read_only=True)
    diff = cells = 0
    for sn in w.sheetnames:
        rows = list(w[sn].iter_rows(values_only=True))
        h = [str(x) for x in rows[0]]
        exp = collections.defaultdict(list)
        for r in rows[1:]:
            d = dict(zip(h, r))
            exp[d["bmr_number"]].append(d)
        got = collections.defaultdict(list)
        for d in sheets[sn]:
            got[d["bmr_number"]].append({k: (d.get(k + spec.TWIN_SUFFIX) if d.get(k + spec.TWIN_SUFFIX) not in (None, "")
                                             else v) for k, v in d.items() if not k.endswith(spec.TWIN_SUFFIX)})
        for b in got:
            if len(exp[b]) != len(got[b]):
                diff += 1
            for a, g in zip(exp[b], got[b]):
                for k in a:
                    if "gate" in k or (sn, k) in (("master", "s2_q11"), ("s3_q9", "c5")):
                        continue
                    cells += 1
                    if a[k] != g.get(k) and not (a[k] in (None, "") and g.get(k) in (None, "")):
                        diff += 1
    w.close()
    print(f"  check: SFC input read back vs SFC_normalized.xlsx (what stage 2 read): {cells} cells, {diff} differences")
    assert diff == 0


# =============================================================================== expected
def write_expected(forms):
    """the submitted files, cut to these forms, + the one combined import they add up to"""
    keep = set(forms)
    EXPECTED.mkdir(exist_ok=True)
    got = {}
    for k, path in SENT.items():
        wb = openpyxl.load_workbook(path, read_only=True)
        it = wb["Import"].iter_rows(values_only=True)
        hdr = list(next(it))
        got[k] = [list(r) for r in it if r[0] in keep]
        wb.close()
        assert hdr == spec.OUTPUT_HEADER
    owned = {k: collections.defaultdict(list) for k in (2, 3)}
    for k in (2, 3):
        for r in got[k]:
            owned[k][(r[0], r[2])].append(r)
    combined, done = [], set()
    for r in got[1]:
        k = spec.section_owner(r[2])
        if k == 1:
            combined.append(r)
        elif (r[0], r[2]) not in done:
            done.add((r[0], r[2]))
            combined.extend(owned[k][(r[0], r[2])])
    from onsite_mapper.build import write_import
    for name, rows in (("stage1.xlsx", got[1]), ("stage2.xlsx", got[2]), ("stage3.xlsx", got[3]),
                       ("onsite_import.xlsx", combined)):
        write_import(rows, EXPECTED / name)
        print(f"wrote {(EXPECTED / name).relative_to(ROOT)}: {len(rows)} rows")


if __name__ == "__main__":
    forms = build_bmr()
    verify_sfc(build_sfc(forms))
    write_expected(forms)
