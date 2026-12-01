#!/usr/bin/env python3
"""Where every input column goes.

Every export column of both workbooks is traced through the mapper: a unique marker is put in every
cell, then each cell in turn is blanked, set to Yes and set to No. A column whose marker shows up in
the import is SENT (to the codes listed); one that changes the import without showing up DECIDES
(a Yes/No, a gate, a tick); one that changes nothing is IGNORED. Cells another column overrides in
the all-filled form (e.g. a tick next to a ticked box) are traced again in a form holding only that
cell.

check() fails when
  * a column the team's mapping (stage 1's plan) sends to On Site does not reach the import;
  * a column reaches nothing and is not on the reviewed list KNOWN_UNMAPPED (with its reason);
  * a column on that list does reach the import (the list is out of date);
  * a yellow '... normalized' column changes nothing when filled (each is tried in a small form where
    it must matter), unless it is on the list DEAD_TWINS.

  python "mapper tool/tests/column_map.py"      -> prints the result, writes tests/COLUMN_MAP.md
"""
import collections
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import helpers  # noqa: E402
from onsite_mapper import refdata, spec  # noqa: E402

VV_LABELS = ["Where will viral vector administration take place? (Building and room number)",
             "Is this location in the DAC animal facility or in your lab space?",
             "Will you be using a BSC? (YES or NO)",
             "What disinfectant will you be using? What is the contact time?",
             "If a BSC will not be used, please provide justification"]
HC_LABELS = [x.replace("viral vector administration", "cell administration") for x in VV_LABELS]
RISK = ["Use of sharps (needles, blades)", "Tissue collection", "Grinding or homogenizing",
        "Plating or transferring cultures", "Shaking incubation", "Sonicating or vortexing", "Centrifugation"]
FIXED_ROWS = {"s2b_q3": 9, "s2c_q6": 7, "s2a1_q14": 5, "s3_q5": 4}     # pre-printed rows, by row number
LABELLED = {"s2b_q6": RISK, "s1_q15": VV_LABELS, "s2_q16": HC_LABELS}  # pre-printed rows, by label

HEADER = "form header (names, contacts, dates): not in the team's mapping"
COUNT = "the table's row count (the table's own rows are traced separately)"
SECTION6 = "feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision)"
S8 = "S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026)"
NOT_MAPPED = "not in the team's mapping (no On Site question was chosen for it)"
WHERE_ADMIN = "where the animals are dosed: a User Defined Location in On Site, not sent (stage 2 rule)"


def _known():
    k = {}
    bm = [c for c in spec.export_layout("bmr_v2025")["master"] if c != "bmr_number"]
    tables_b = [s for s in spec.export_layout("bmr_v2025") if s != "master"]
    for c in ("s1_q5", "s1_q6", "s1_q7", "s1_q8", "s1_q9", "s1_q10", "s1_q11", "s1_q12", "s1_q14"):
        k[("BMR", "master", c, "")] = HEADER
    for c in tables_b:
        k[("BMR", "master", c, "")] = COUNT
    for c, why in (("s1_q17", "S1 Q5 CDC/USDA permits"), ("s1_q18", "S1 Q5.a permit list"),
                   ("s1_q19", "S1 Q6 poliovirus materials"), ("s1_q20", "S1 Q6.a poliovirus description"),
                   ("s2a1_q10", "2A Q10 RDNA in long-term storage"), ("s2a1_q11", "2A Q10.a its description"),
                   ("s2a1_q16", "2A Q14.a techniques and materials"),
                   ("s2b_q8", "2B Q7 materials taken to a core (its table 2B Q7.a is sent)")):
        k[("BMR", "master", c, "")] = f"{why}: {NOT_MAPPED}"
    for r in range(1, 10):
        for c in ("c2", "c3"):
            k[("BMR", "s2b_q3", c, str(r))] = SECTION6
    for r in range(1, 8):
        for c in ("c2", "c3"):
            k[("BMR", "s2c_q6", c, str(r))] = SECTION6
    for r in (1, 2, 3):
        for c in ("c4", "c5"):
            k[("BMR", "s2a1_q14", c, str(r))] = f"2A Q13 animal table, columns 4-5: {NOT_MAPPED}"
    for c in ("c3", "c4", "c5"):
        for r in (4, 5):
            k[("BMR", "s2a1_q14", c, str(r))] = f"2A Q13 rows 4-5 (only their Yes/No is used): {NOT_MAPPED}"
    for c in ("c1", "c2", "c3", "c4"):
        k[("BMR", "s2b_q7", c, "")] = f"2B Q6 shared equipment outside cores: {NOT_MAPPED}"
    k[("BMR", "s2b_q9", "c4", "")] = f"2B Q7.a 'performed by lab or core personnel': {NOT_MAPPED}"
    k[("BMR", "s2c_q2", "c3", "")] = f"2C Q2 'toxin safety plan applicable?': {NOT_MAPPED}"
    k[("BMR", "s2c_q2", "c1", "")] = ("2C Q2 toxin name: only lines the row up with 2C Q4.a (whose name is 146); "
                                      "the team's mapping sends no name from 2C Q2")
    for c in ("c1", "c2", "c3"):
        k[("BMR", "s2c_q3", c, "")] = f"2C Q3 toxins on animal protocols: {NOT_MAPPED}"
    k[("BMR", "s3_q2", "c4", "")] = f"S3 Q2 'is the device shared with other labs?': {NOT_MAPPED}"
    for r in range(1, 5):
        for c in ("c2", "c3", "c4", "c5"):
            k[("BMR", "s3_q5", c, str(r))] = f"S3 Q4 cutting devices: {NOT_MAPPED}"
    for lab in ("Tissue collection",):
        for c in ("c2", "c3"):
            k[("BMR", "s2b_q6", c, lab)] = f"2B Q5 row '{lab}': no On Site equipment option for it"
    k[("BMR", "s2b_q6", "c3", "Grinding or homogenizing")] = "2B Q5 column 3 of this row: only the sharps row's is sent (820)"
    for lab in ("Plating or transferring cultures", "Shaking incubation", "Sonicating or vortexing", "Centrifugation"):
        k[("BMR", "s2b_q6", "c3", lab)] = "2B Q5 column 3 of this row: only the sharps row's is sent (820)"
    k[("BMR", "s2b_q6", "c2", "Centrifugation")] = "2B Q5 centrifugation: no On Site 'Centrifuge' option (listed in the report)"
    # SFC
    fields = spec.table_kinds("sfc")
    for c, f in fields.items():
        if f["kind"] == "table":
            k[("SFC", "master", c, "")] = COUNT
        elif f["section"] == "S8":
            k[("SFC", "master", c, "")] = S8
    for c in ("s1_q1", "s1_q4", "s1_q5", "s1_q6", "s1_q7", "s2_q1", "s2_q4", "s2_q5", "s2_q6", "s2_q7",
              "s3_q1", "s3_q2", "s3_q4", "s3_q5", "s4_q1", "s4_q2", "s4_q3", "s5_q1", "s5_q2", "s6_q1", "s6_q2"):
        k[("SFC", "master", c, "")] = HEADER
    for c, why in (("s1_q13", "S1 Q4 secondary containment transport"), ("s2_q14", "S2 Q5 secondary containment transport"),
                   ("s2_q10", "S2 Q3"), ("s2_q11", "S2 Q3.a"), ("s2_q12", "S2 Q4"), ("s3_q7", "S3 Q2"),
                   ("s3_q8", "S3 Q3"), ("s5_q4", "S5 Q2"), ("s6_q4", "S6 Q2")):
        k[("SFC", "master", c, "")] = f"{why}: {NOT_MAPPED}"
    for c in ("s4_q5", "s4_q6", "s4_q8", "s4_q9", "s4_q10", "s4_q11", "s4_q12", "s4_q13", "s4_q15", "s4_q18",
              "s4_q19", "s4_q21", "s4_q25", "s4_q26", "s4_q27", "s4_q28", "s4_q29", "s4_q30", "s4_q31", "s4_q32"):
        k[("SFC", "master", c, "")] = f"toxin SOP: {NOT_MAPPED}"
    k[("SFC", "s1_q12", "c3", "")] = f"S1 vector table column 3: {NOT_MAPPED}"
    for c in ("c1", "c4", "c5", "c7"):
        k[("SFC", "s2_q13", c, "")] = f"S2 cell table: {NOT_MAPPED}"
    for c in ("c1", "c3", "c4", "c5"):
        k[("SFC", "s3_q9", c, "")] = f"S3 cell table: {NOT_MAPPED}"
    for c in ("c1", "c2", "c3"):
        k[("SFC", "s4_q16", c, "")] = f"toxin SOP table: {NOT_MAPPED}"
    k[("SFC", "s6_q5", "c4", "vertebrate")] = "S6 column 4 for a vertebrate: Vert T3 has no question for it (invertebrates: 492)"
    for sheet, labs in (("s1_q15", VV_LABELS), ("s2_q16", HC_LABELS)):
        k[("SFC", sheet, "c2", labs[0])] = WHERE_ADMIN
        k[("SFC", sheet, "c3", labs[0])] = WHERE_ADMIN.replace("dosed", "harvested")
    k[("SFC", "s1_q15", "c2", VV_LABELS[1])] = "S1 'in the DAC or the lab?' for dosing: no On Site question (harvest: 474)"
    return k


KNOWN_UNMAPPED = _known()


def _inputs():
    """the all-filled forms: BMR 500 + SFC 500 (vertebrate species) and SFC 501 (invertebrate)"""
    lay_b, lay_s = spec.export_layout("bmr_v2025"), spec.export_layout("sfc")
    fields = spec.table_kinds("sfc")
    B, S = helpers.empty("bmr_v2025"), helpers.empty("sfc")
    cells, n = [], [0]

    def mk(book, sheet, col, row, form):
        n[0] += 1
        m = f"ZQ{n[0]:04d}X"
        cells.append(((book, sheet, col, row), form, m))
        return m

    B["master"].append({"bmr_number": "500", **{c: mk("BMR", "master", c, "", "500") for c in lay_b["master"][1:]}})
    B["master"].append({"bmr_number": "501", "s1_q13": "form 501"})
    for sn, hdr in lay_b.items():
        if sn == "master":
            continue
        cs = [c for c in hdr if re.fullmatch(r"c\d+", c)]
        if sn in LABELLED:
            for i, lab in enumerate(LABELLED[sn], 1):
                B[sn].append({"bmr_number": "500", "row_index": i, "c1": lab,
                              **{c: mk("BMR", sn, c, lab, "500") for c in cs if c != "c1"}})
        elif sn in FIXED_ROWS:
            for i in range(1, FIXED_ROWS[sn] + 1):
                B[sn].append({"bmr_number": "500", "row_index": i, "c1": f"row {i}",
                              **{c: mk("BMR", sn, c, str(i), "500") for c in cs if c != "c1"}})
        else:
            B[sn].append({"bmr_number": "500", "row_index": 1, **{c: mk("BMR", sn, c, "", "500") for c in cs}})
    for form, invert in (("500", False), ("501", True)):
        m = {"bmr_number": form}
        for c in lay_s["master"][1:]:
            if fields.get(c, {}).get("section") != "S7":           # ABSL-2 is refused, traced elsewhere
                m[c] = mk("SFC", "master", c, "", form)
        if invert:
            m["s1_q2"] = "Drosophila " + m["s1_q2"]
        S["master"].append(m)
        for sn, hdr in lay_s.items():
            if sn == "master" or sn.startswith("s7_"):
                continue
            cs = [c for c in hdr if re.fullmatch(r"c\d+", c)]
            if sn in LABELLED:
                for i, lab in enumerate(LABELLED[sn], 1):
                    S[sn].append({"bmr_number": form, "row_index": i, "c1": lab,
                                  **{c: mk("SFC", sn, c, lab, form) for c in cs if c != "c1"}})
            elif sn == "s6_q5":
                for i, (kind, sp) in enumerate((("vertebrate", "Zebrafish"), ("invertebrate", "Drosophila")), 1):
                    d = {"bmr_number": form, "row_index": i, **{c: mk("SFC", sn, c, kind, form) for c in cs}}
                    d["c2"] = f"{sp} {d['c2']}"
                    S[sn].append(d)
            else:
                S[sn].append({"bmr_number": form, "row_index": 1, **{c: mk("SFC", sn, c, "", form) for c in cs}})
    return B, S, cells


def _where(rows, marker):
    return {str(r[1]).split(".")[0] for r in rows for v in r[4:] if v and marker in str(v)}


def _changed(a, b):
    ia, ib = helpers.by_code(a), helpers.by_code(b)
    return {str(k[1]).split(".")[0] for k in set(ia) | set(ib) if ia.get(k) != ib.get(k)}


def _locate(D, form, key):
    book, sheet, col, row = key
    for d in D[sheet]:
        if d["bmr_number"] != form:
            continue
        if sheet == "master" or row in ("", str(d.get("row_index")), d.get("c1")):
            return d
        if sheet == "s6_q5" and str(d.get("c2", "")).startswith({"vertebrate": "Zebrafish", "invertebrate": "Drosophila"}[row]):
            return d
    raise KeyError(key)


def _sparse(key, form, marker):
    """a batch holding only this one cell (plus what the exporter always writes)"""
    book, sheet, col, row = key
    B, S = helpers.empty("bmr_v2025"), helpers.empty("sfc")
    B["master"].append({"bmr_number": form, "s1_q13": "only one cell"})
    D = B if book == "BMR" else S
    if book == "SFC":
        S["master"].append({"bmr_number": form})
        for sn in ("s1_q15", "s2_q16"):
            for i, lab in enumerate(LABELLED[sn], 1):
                S[sn].append({"bmr_number": form, "row_index": i, "c1": lab})
    if sheet == "master":
        D["master"][0 if book == "BMR" else -1][col] = marker
        return B, S, D["master"][0 if book == "BMR" else -1]
    if sheet in ("s1_q15", "s2_q16"):
        d = next(x for x in S[sheet] if x["c1"] == row)
    else:
        d = {"bmr_number": form, "row_index": 1}
        if sheet in LABELLED:
            d["c1"], d["row_index"] = row, LABELLED[sheet].index(row) + 1
        elif sheet in FIXED_ROWS:
            d["row_index"], d["c1"] = int(row), f"row {row}"
        D[sheet].append(d)
    d[col] = marker
    if sheet == "s6_q5" and col != "c2":
        d["c2"] = {"vertebrate": "Zebrafish", "invertebrate": "Drosophila"}[row]
    return B, S, d


def trace():
    """-> {(book, sheet, column, row label): {"status": sent|decides|ignored, "codes": [...]}}"""
    B, S, cells = _inputs()
    base = helpers.run_mem(B, S)
    assert base.ok, [p.what for p in base.problems]
    out = {}
    for key, form, marker in cells:
        rec = out.setdefault(key, {"status": "ignored", "codes": set(), "decides": set()})
        rec["codes"] |= _where(base.rows, marker)
        D = B if key[0] == "BMR" else S
        d = _locate(D, form, key)
        orig = d[key[2]]
        for v in (None, "Yes", "No"):
            d[key[2]] = v
            r = helpers.run_mem(B, S)
            rec["decides"] |= _changed(r.rows, base.rows) if r.ok else {"(build refused)"}
        d[key[2]] = orig
    for key, form, marker in cells:                  # cells the all-filled form masks: alone
        rec = out[key]
        rec.setdefault("presence", set())
        if rec["codes"] or rec["decides"]:
            continue
        sb, ss, d = _sparse(key, form, marker)
        d[key[2]] = marker
        first = helpers.run_mem(sb, ss)
        assert first.ok, (key, [p.what for p in first.problems])
        rec["codes"] |= _where(first.rows, marker)
        for v in ("Yes", "No"):                      # a different answer changes the import: decides
            d[key[2]] = v
            r = helpers.run_mem(sb, ss)
            rec["decides"] |= _changed(r.rows, first.rows) if r.ok else {"(build refused)"}
        d[key[2]] = None                             # only blank vs filled matters: the row / form exists
        r = helpers.run_mem(sb, ss)
        rec["presence"] |= _changed(r.rows, first.rows) - rec["decides"]
    for rec in out.values():
        rec["decides"] -= rec["codes"]
        rec["status"] = "sent" if rec["codes"] else ("decides" if rec["decides"] else
                                                     ("presence" if rec.get("presence") else "ignored"))
    return out


# ---------------------------------------------------------------- the yellow columns themselves
DEAD_TWINS = {   # yellow columns nothing reads (candidates to drop from the template)
    ("bmr_v2025", "s2b_q3", "c2"): "2B Q3 feeds section 6, which is sent empty",
    ("bmr_v2025", "s2c_q6", "c2"): "2C Q6 feeds section 6, which is sent empty",
    ("sfc", "s2_q13", "c1"): "S2 cell table protocol column: no On Site question reads it",
}
TWIN_VALUES = {"yes_no": ("Yes", "No"), "agent": ("Agent A", "Agent B"), "device_type": ("Dewars", "Freezers"),
               "space": ("Shared", "Assigned to PI Only"), "species": ("Zebrafish", "Drosophila melanogaster"),
               "route": ("Route A", "Route B"), "housing": ("Facility A", "Facility B"), "toxin": ("Toxin A", "Toxin B"),
               "protocol": ("M1111111", "M2222222"), "tick": ("X", None), "containment": ("Yes", "No")}
CONTEXT = {   # rows a yellow column needs around it to matter: sheet -> rows
    ("bmr_v2025", "master", "s2b_q4"): {"s2b_q2": {"c1": "Agent A"}},
    ("bmr_v2025", "master", "s2c_q4"): {"s2c_q2": {"c1": "Agent A"}},
    ("bmr_v2025", "master", "s2d_q3"): {"s2d_q5": {"c1": "Blood"}},
    ("bmr_v2025", "master", "s2d_q10"): {"s2d_q5": {"c1": "Blood"}},
    ("bmr_v2025", "master", "s2e_q5"): {"s2e_q2": {"c1": "Brain"}},
    ("bmr_v2025", "master", "s3_q3"): {"s3_q1": {"c1": "Room"}},
    ("bmr_v2025", "s2b_q5", "c1"): {"s2b_q2": [{"c1": "Agent A", "c2": "a"}, {"c1": "Agent B", "c2": "b"}]},
    ("bmr_v2025", "s2b_q9", "c1"): {"s2b_q2": [{"c1": "Agent A", "c2": "a"}, {"c1": "Agent B", "c2": "b"}]},
    ("bmr_v2025", "s2b_q10", "c1"): {"s2b_q2": [{"c1": "Agent A", "c2": "a"}, {"c1": "Agent B", "c2": "b"}]},
    ("bmr_v2025", "s2c_q2", "c1"): {"s2c_q5": [{"c1": "Agent A", "c2": "core A"}, {"c1": "Agent B", "c2": "core B"}]},
    ("bmr_v2025", "master", "s1_q16"): {"sfc:s5_q5": {"c1": "Tg line", "c2": "Mouse"}},
    ("bmr_v2025", "s2c_q5", "c1"): {"s2c_q2": [{"c1": "Agent A", "c2": "a"}, {"c1": "Agent B", "c2": "b"}]},
    ("sfc", "master", "s1_q2"): {"s1_q12": {"c2": "AAV"}},
    ("sfc", "master", "s1_q8"): {"s1_q12": {"c2": "AAV"}},
    ("sfc", "master", "s1_q10"): {"s1_q12": {"c2": "AAV"}},
    ("sfc", "master", "s2_q2"): {"s2_q13": {"c2": "HeLa"}},
    ("sfc", "master", "s3_q6"): {"s3_q9": {"c2": "CHO"}},
}


def twin_effects():
    """-> {(folder, sheet, column): True if filling its yellow column changes the import}"""
    out = {}
    for folder, norm in spec.NORMALIZED.items():
        for (sheet, col), kind in norm.items():
            runs = []
            for tv in TWIN_VALUES[kind]:
                B, S = helpers.empty("bmr_v2025"), helpers.empty("sfc")
                B["master"].append({"bmr_number": "300", "s1_q13": "one yellow column"})
                S["master"].append({"bmr_number": "300", "s1_q3": "M1", "s2_q3": "M1", "s3_q3": "M1", "s5_q3": "M1"})
                for sn in ("s1_q15", "s2_q16"):
                    for i, lab in enumerate(LABELLED[sn], 1):
                        S[sn].append({"bmr_number": "300", "row_index": i, "c1": lab})
                D = B if folder == "bmr_v2025" else S
                for sn, rows in CONTEXT.get((folder, sheet, col), {}).items():
                    T = S if sn.startswith("sfc:") else D
                    for i, r in enumerate(rows if isinstance(rows, list) else [rows], 1):
                        T[sn.replace("sfc:", "")].append({"bmr_number": "300", "row_index": i, **r})
                raw = {"yes_no": "Yes", "containment": "Yes", "tick": None}.get(kind, "as the lab wrote it")
                if sheet == "master":
                    d = D["master"][-1]
                elif sheet in LABELLED:
                    lab = LABELLED[sheet][0 if sheet == "s2b_q6" else 2]
                    d = next((x for x in D[sheet] if x.get("c1") == lab), None)
                    if d is None:
                        d = {"bmr_number": "300", "row_index": LABELLED[sheet].index(lab) + 1, "c1": lab}
                        D[sheet].append(d)
                else:
                    d = {"bmr_number": "300", "row_index": 1 if sheet in FIXED_ROWS else 9, "c1": "row"}
                    D[sheet].append(d)
                d[col] = raw if col != "c1" or sheet in ("s2b_q2", "s2c_q2") or kind != "agent" else "something"
                if kind == "agent" and sheet not in ("s2b_q2", "s2c_q2"):
                    d["c2"] = "an answer this row carries"
                if tv is not None:
                    d[col + spec.TWIN_SUFFIX] = tv
                if folder == "sfc" and sheet == "master" and col.startswith("s4"):
                    d["s4_q20"] = "hood"
                r = helpers.run_mem(B, S)
                runs.append(r.rows if r.ok else [("refused",)])
            out[(folder, sheet, col)] = runs[0] != runs[1]
    return out


def check_twins():
    fails = []
    for key, used in twin_effects().items():
        if used and key in DEAD_TWINS:
            fails.append(f"yellow {key}: listed as unused ({DEAD_TWINS[key]}) but changes the import")
        if not used and key not in DEAD_TWINS:
            fails.append(f"yellow {key}: filling it changes nothing")
    return fails


def plan_targets():
    """(book, sheet, column, row label) -> codes, for every column the team's mapping sends"""
    want = collections.defaultdict(set)
    sec_of = {code: sec for code, sec, _ in refdata.ask_order()}
    for p in refdata.stage1_plan():
        t = p.get("target")
        if not (t and p.get("exists")) or sec_of.get(p["code"]) in spec.EMPTY_SECTIONS:
            continue
        sheet, _, col = t.partition(".")
        if not col:
            sheet, col = "master", t
            if col in spec.export_layout("bmr_v2025"):          # a whole table: its rows are traced
                continue
        row = str(p["row"]) if p.get("row") else ""
        if sheet == "s2b_q6":
            row = RISK[int(row) - 1] if row else row
        want[("BMR", sheet, col, row)].add(p["code"])
    return want


def check(result=None):
    res = result or trace()
    fails = check_twins()
    for key, codes in plan_targets().items():
        hits = [k for k in res if k[:3] == key[:3] and (not key[3] or k[3] == key[3])]
        if not any(res[k]["status"] in ("sent", "decides") for k in hits):
            fails.append(f"{' '.join(key)}: the team's mapping sends it to {sorted(codes)}, nothing reaches the import")
    for key, rec in res.items():
        known = KNOWN_UNMAPPED.get(key) or (KNOWN_UNMAPPED.get(key[:3] + ("",)) if key[2] else None)
        if rec["status"] in ("ignored", "presence") and not known:
            fails.append(f"{' '.join(key)}: its value reaches nothing and it is not on the reviewed list")
        if rec["status"] in ("sent", "decides") and known:
            fails.append(f"{' '.join(key)}: listed as not sent ({known}) but reaches {sorted(rec['codes'] | rec['decides'])}")
    return fails, res


def write_markdown(res, path):
    notes_b, notes_s = spec.export_notes("bmr_v2025"), spec.export_notes("sfc")
    lines = ["# Where every input column goes", "",
             "Made by `tests/column_map.py`, which traces each export column of both workbooks through the "
             "mapper (a marker in every cell; each cell then blanked, set to Yes, set to No). "
             "**Sent** = the cell's text reaches these On Site codes. **Decides** = the cell only decides "
             "these codes (a Yes/No, a gate, a tick). **Not sent** = it changes nothing; the reason is from "
             "the reviewed list in the same file. The '... normalized' columns are not listed: each one "
             "stands in for the column it is next to.", ""]
    count = collections.Counter(r["status"] for r in res.values())
    lines += [f"{len(res)} columns: {count['sent']} sent, {count['decides']} decide, {count['ignored']} not sent.", ""]
    for book, notes in (("BMR", notes_b), ("SFC", notes_s)):
        lines += [f"## {book} workbook", "", "| Sheet | Column | Row | Question | On Site |", "|---|---|---|---|---|"]
        for key, rec in res.items():
            if key[0] != book:
                continue
            _, sheet, col, row = key
            q = (notes.get(sheet, {}).get(col) or "")
            q = re.sub(r"^(header|scalar|subpart|table)( · form #(\S+))?\n", lambda m: f"{m.group(3)} " if m.group(3) else "", q)
            q = re.split(r"\s*→", q)[0].replace("\n", " ").replace("|", "/")[:110]
            if rec["status"] == "sent":
                what = "sent: " + ", ".join(sorted(rec["codes"], key=lambda x: int(x)))
                if rec["decides"]:
                    what += "; decides " + ", ".join(sorted(rec["decides"], key=lambda x: int(x)))
            elif rec["status"] == "decides":
                what = "decides " + ", ".join(sorted(rec["decides"], key=lambda x: int(x)))
            else:
                what = "not sent: " + (KNOWN_UNMAPPED.get(key) or KNOWN_UNMAPPED.get(key[:3] + ("",)) or "?")
            lines.append(f"| {sheet} | {col} | {row[:28]} | {q} | {what} |")
        lines.append("")
    Path(path).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    fails, res = check()
    write_markdown(res, HERE / "COLUMN_MAP.md")
    c = collections.Counter(r["status"] for r in res.values())
    print(f"{len(res)} columns: {dict(c)}; {len(fails)} failures")
    for f in fails:
        print("  FAIL", f)
    sys.exit(1 if fails else 0)
