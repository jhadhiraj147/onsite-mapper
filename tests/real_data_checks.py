#!/usr/bin/env python3
"""Checks and balances on the REAL data (the 61 BMR 2025 forms + their 20 SFC forms in tests/sample/).

The full test already compares the import cell for cell with what was submitted to On Site. These checks
work the other way round: from the normalized input, with simple rules written here (not the mapper's
code), they work out what the import must contain, so they also catch anything the submission itself
got wrong.

  A. copied answers: the master answers stage 1 sends as written are in the import as written;
  B. entry counts: one entry per table row where On Site has one entry per row (2.5-2.14, 2D.4, 2D.6,
     2E.2, Sharps, viral vectors, cell lines, transgenic lines), and at least one per agent/toxin;
  C. nothing lost: every agent, vector, cell line, transgenic line, room and building code people gave
     is in the import; every answer of a column that is sent (tests/COLUMN_MAP.md) appears in its form;
  D. people's Yes/No decisions (the normalized columns) are what the import says;
  E. known gaps: answers the agreed rules do not send (counted and listed, not failures).

  python "mapper tool/tests/real_data_checks.py"
"""
import collections
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import helpers  # noqa: E402
from onsite_mapper import build, spec, stage2, stage3, workbook  # noqa: E402

NORM = helpers.SAMPLE_NORM
N = spec.TWIN_SUFFIX
NOANS = re.compile(r"(?i)^\s*(n/?a\.?|none\.?|not applicable|-+|—)\s*$")
PLAIN_YN = re.compile(r"(?i)^\W*(yes|no|y|n|n/?a)\W*$")
ws = lambda v: " ".join(str(v).split()) if v not in (None, "") else ""
OPTION_WORDS = {"assigned", "to", "only", "pi", "p", "i", "pl", "the", "shared", "share", "sharing", "space", "lab",
                "a", "is", "and", "my", "our", "by", "for", "of", "yes", "no", "room", "this", "principal",
                "investigator", "it", "s", "with", "us", "me", "solely", "exclusively", "not"}


def load():
    bmr = workbook.read(NORM / "bmr_v2025_work.xlsx", "bmr_v2025")
    sfc = workbook.read(NORM / "sfc_work.xlsx", "sfc")
    res = build.run(NORM / "bmr_v2025_work.xlsx", NORM / "sfc_work.xlsx")
    assert res.ok, [p.what for p in res.problems]
    return bmr, sfc, res


def answered(d):
    """a table row with at least one real answer (labels of pre-printed rows do not count)"""
    return any(ws(v) and not NOANS.match(ws(v)) for k, v in d.items() if re.fullmatch(r"c\d+", k))


def run_checks(trace=None):
    """-> ({area: [checked, failures]}, forms, known gaps); trace = column_map.trace() if already made"""
    bmr, sfc, res = load()
    rows = res.rows
    ix = helpers.by_code(rows)
    forms = list(dict.fromkeys(r[0] for r in rows))
    out = collections.OrderedDict((k, [0, []]) for k in "ABCD")    # area -> [checked, failures]

    def ok(area, cond, msg):
        out[area][0] += 1
        if not cond:
            out[area][1].append(msg)

    M = {d["bmr_number"]: d for d in bmr.dicts("master")}
    T = {sn: collections.defaultdict(list) for sn in spec.work_layout("bmr_v2025") if sn != "master"}
    for sn in T:
        for d in bmr.dicts(sn):
            T[sn][d["bmr_number"]].append(d)
    SM, ST = stage2.fold(sfc)
    text_of = {f: "\n".join(ws(v) for r in rows if r[0] == f for v in r[3:] if v not in (None, "")) for f in forms}

    # ---- A. copied answers
    copies = {"18": "s1_q13", "2": "s1_q1", "3": "s1_q1", "5": "s1_q2", "7": "s1_q4", "28": "s2a1_q1",
              "31": "s2a1_q4", "59": "s2a1_q13", "78": "s2b_q1", "133": "s2c_q1", "160": "s2d_q1", "186": "s2e_q1"}
    for f in forms:
        for code, q in copies.items():
            want = ws(re.sub(r"<(\w+)[^>]*>(\s|&nbsp;)*</\1>", "", str(M[f].get(q) or "")))   # empty tag pairs dropped
            got = next((ws(v) for v in ix[(f, code)][4:] if v not in (None, "")), "")
            ok("A", got == want, f"{f} {code}: {got[:40]!r} vs master {q} {want[:40]!r}")

    # ---- B. entry counts
    n_entries = lambda f, sec: len(helpers.entries(rows, f, sec))
    one_per_row = {"5": "s2a1_q5", "6": "s2a1_q6", "7": "s2a1_q7", "8": "s2a1_q12", "10": "s2a1_q17",
                   "23": "s2d_q5", "25": "s2d_q9", "28": "s2e_q2"}
    for f in forms:
        for sec, sn in one_per_row.items():
            want = sum(1 for d in T[sn].get(f, []) if answered(d))
            ok("B", n_entries(f, sec) == want, f"{f} section {sec}: {n_entries(f, sec)} entries, {sn} has {want} answered rows")
        q2 = [d for d in T["s2b_q2"].get(f, []) if answered(d)]
        ok("B", n_entries(f, "12") >= len(q2), f"{f} 2B.2: fewer entries than 2B Q2 agents")
        c2 = [d for d in T["s2c_q2"].get(f, []) if answered(d)]
        ok("B", n_entries(f, "207") >= len(c2), f"{f} Select Agent Toxins: fewer entries than 2C Q2 toxins")
        sharps = sum(1 for sn in ("s2d_q7", "s2e_q4") for d in T[sn].get(f, []) if answered(d))
        sharps += sum(1 for sn in ("s1_q14", "s2_q15") for d in ST[sn].get(f, []))
        if f in SM and stage2.real(SM[f].get("s4_q24")):
            sharps += 1
        ok("B", n_entries(f, "231") == sharps, f"{f} Sharps: {n_entries(f, '231')} entries, {sharps} sharps rows")
        if f in SM:
            vv = len(ST["s1_q12"].get(f, []))
            if vv:
                ok("B", n_entries(f, "232") + n_entries(f, "233") == vv, f"{f} Vert/Invert T2 vs {vv} vectors")
                ok("B", n_entries(f, "217") == vv, f"{f} 13c.1 vs {vv} vectors")
            cells = len(ST["s2_q13"].get(f, [])) + len(ST["s3_q9"].get(f, []))
            if cells:
                ok("B", n_entries(f, "216") == cells, f"{f} 13b.1 vs {cells} cell lines")
            ok("B", n_entries(f, "224") == len(ST["s5_q5"].get(f, [])), f"{f} Vert T1 vs transgenic rodent rows")
            nr = len(ST["s6_q5"].get(f, []))
            ok("B", n_entries(f, "220") + n_entries(f, "225") == nr, f"{f} Vert T3 + Invert T1 vs {nr} non-rodent rows")

    # ---- C. nothing lost
    sent_vals = lambda f, code: {ws(r[c]) for r in rows if r[0] == f and str(r[1]).split(".")[0] == code
                                 for c in range(4, len(r)) if r[c] not in (None, "")}
    for f in forms:
        for d in T["s2b_q2"].get(f, []):
            name = ws(d.get("c1" + N) or d.get("c1"))
            if name and not NOANS.match(name):
                ok("C", name in sent_vals(f, "575"), f"{f}: 2B Q2 agent {name!r} not in 575")
        for d in ST["s1_q12"].get(f, []):
            if ws(d.get("c2")):
                ok("C", ws(d["c2"]) in sent_vals(f, "416"), f"{f}: vector {d['c2']!r} not in 416")
        for sn in ("s2_q13", "s3_q9"):
            for d in ST[sn].get(f, []):
                if ws(d.get("c2")):
                    ok("C", ws(d["c2"]) in sent_vals(f, "404"), f"{f}: cell line {d['c2']!r} not in 404")
        for d in ST["s5_q5"].get(f, []):
            if ws(d.get("c1")):
                ok("C", ws(d["c1"]) in sent_vals(f, "480"), f"{f}: transgenic line {d['c1']!r} not in 480")
        for d in ST["s6_q5"].get(f, []):
            if ws(d.get("c1")):
                ok("C", ws(d["c1"]) in sent_vals(f, "428") | sent_vals(f, "489"), f"{f}: line {d['c1']!r} not sent")
        rooms = {v.lower() for v in sent_vals(f, "587")}
        for r in bmr.rows(spec.LOCATIONS_SHEET):
            b, sn, ri, col, orig, code, room = r
            if b == f and code and room:
                ok("C", f"{code}:{room}".lower() in rooms, f"{f}: room {code}:{room} ({sn} row {ri}) not in 587")
    # every answer of a column that is sent reaches its form (substring, spaces ignored); a yellow column,
    # when filled, stands in for the original (Yes/No ones only decide)
    import column_map
    status = {k: v["status"] for k, v in (trace or column_map.trace()).items()}
    not_as_text = {("s3_q1", "c1"), ("s3_q2", "c2"),      # rooms: sent as code:room (checked above)
                   ("s3_q1", "c2"),                        # space answer: sent as On Site's option (328), see E
                   ("s2d_q11", "c4"), ("s2e_q6", "c4"),    # 'performed by': one answer, else Lab/Core Personnel
                   ("s2b_q5", "c1"), ("s2b_q9", "c1"),     # names that only line rows up with 2B Q2
                   ("master", "s2a1_q8"), ("master", "s2a1_q9")}   # only on 2.7 entries, see E
    kinds = spec.NORMALIZED["bmr_v2025"]
    for sn, (h, rws) in bmr.sheets.items():
        if sn in (spec.LOCATIONS_SHEET, "s2b_q6"):         # pre-printed 2B Q5 rows: traced by label
            continue
        for d in (dict(zip(h, r)) for r in rws):
            f = d["bmr_number"]
            for col, v in d.items():
                if col.endswith(N) or status.get(("BMR", sn, col, "")) != "sent" or (sn, col) in not_as_text:
                    continue
                tw = ws(d.get(col + N))
                if tw and kinds[(sn, col)] == "yes_no":
                    continue                                   # it decides Y/N
                if tw and kinds[(sn, col)] != "device_type":   # device type decides the gates; the text stays (834)
                    v = d[col + N]
                if sn == "s3_q1" and col == "c3" and stage3.space_option(d["c3"]) and not stage3.space_option(d["c2"]):
                    continue                                   # the space answer written in column 3, see E
                t = ws(re.sub(r"<(\w+)[^>]*>\s*</\1>", "", str(v)))
                if not t or NOANS.match(t) or PLAIN_YN.match(re.sub(r"<[^>]+>", "", t)) or re.fullmatch(r"\d+", t):
                    continue
                ok("C", t in text_of[f], f"{f} {sn}.{col}: {t[:50]!r} not in the import")

    # ---- D. people's Yes/No decisions
    yn_codes = {"29": "s2a1_q2", "270": "s2a1_q15", "161": "s2d_q2", "163": "s2d_q4", "294": "s2d_q8",
                "287": "s2e_q3", "256": "s1_q15"}
    for f in forms:
        for code, q in yn_codes.items():
            tv = ws(M[f].get(q + N)).lower().rstrip(".")
            if tv:
                want = "Y" if tv == "yes" else "N"
                ok("D", ix[(f, code)][4] == want, f"{f} {code}: {ix[(f, code)][4]!r}, normalized {q} says {tv!r}")

    # ---- E. known gaps: answers the agreed rules do not send (as in what was submitted); counted, not failed
    gaps = collections.OrderedDict()

    def gap(topic, example):
        gaps.setdefault(topic, []).append(example)
    for f in forms:
        for d in T["s2b_q2"].get(f, []):
            if ws(d.get("c1" + N)) and ws(d.get("c1")) != ws(d.get("c1" + N)):
                gap("2B Q2 agent: the lab's description is replaced by the normalized name (575)",
                    f"{f}: {ws(d['c1'])[:60]!r} -> {ws(d['c1' + N])!r}")
        for d in T["s3_q1"].get(f, []):
            c2, c3 = ws(d.get("c2")), ws(d.get("c3"))
            o2 = ws(d.get("c2" + N)) or stage3.space_option(c2)
            extra = set(re.findall(r"[a-z]+", c2.lower())) - OPTION_WORDS
            if o2 and stage3.space_option(c2) and extra:
                gap("S3 Q1 space answer: only On Site's option is sent (328), the rest of the words are not",
                    f"{f} row {d['row_index']}: {c2[:60]!r} -> {o2!r}")
            if not o2 and stage3.space_option(c3) and c2:
                gap("S3 Q1 answer written in column 3: the techniques in column 2 are not sent (831)",
                    f"{f} row {d['row_index']}: {c2[:60]!r}")
        if (ws(M[f].get("s2a1_q8")) or ws(M[f].get("s2a1_q9"))) and not T["s2a1_q7"].get(f):
            gap("2A Q8/Q9 answered with an empty 2.7 table: not sent (369/370 live on 2.7 entries)",
                f"{f}: {ws(M[f].get('s2a1_q8'))!r} / {ws(M[f].get('s2a1_q9'))!r}")
        for q, pairs in (("s2d_q10", (("182", "23"), ("677", "25"))), ("s2e_q5", (("199", "28"),)),
                         ("s2d_q3", (("566", "25"),))):
            if ws(M[f].get(q + N)).lower().rstrip(".") != "no":
                continue
            for code, sec in pairs:
                ents = helpers.entries(rows, f, sec)
                if ents and ents[0].get(code, {}).get("yes_no") == "Y":
                    gap("a normalized No on a gated question sent as Y: the lab's words opened the gate "
                        "(stage 1's rule, 182/677/199/566/176/178)", f"{f} {code}: {ws(M[f].get(q))!r}")
    return out, len(forms), gaps


NAMES = {"A": "copied answers", "B": "entry counts", "C": "nothing lost", "D": "Yes/No decisions"}

if __name__ == "__main__":
    out, nf, gaps = run_checks()
    bad = 0
    for k, (n, fails) in out.items():
        print(f"[{'PASS' if not fails else 'FAIL'}] {k}. {NAMES[k]}: {n} checks over {nf} forms, {len(fails)} failures")
        for x in fails[:15]:
            print("     ", x)
        bad += len(fails)
    print("E. known gaps (the agreed rules; the same in what was submitted):")
    for topic, ex in gaps.items():
        print(f"   {len(ex):4d}  {topic}; e.g. {ex[0]}")
    sys.exit(1 if bad else 0)
