#!/usr/bin/env python3
"""MOCK data for the On Site mapper: invented BMR 2025 + SFC forms (901-912, and SFC-only 950), each
built to exercise one rule, with the On Site value every rule must produce written down beforehand.

  build(folder) -> (bmr input path, sfc input path, expectations)
  check(rows, notes, expectations) -> list of failures (also checks rules that hold for every form)

Writes (when run): mapper tool/tests/mock/bmr_v2025_work.xlsx, sfc_work.xlsx, expected.json
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE.parents[1]                                   # mapper tool/
sys.path.insert(0, str(TOOL / "code"))
from onsite_mapper import refdata, spec, stage1  # noqa: E402
from onsite_mapper.prepare import write_work  # noqa: E402

TITLE_S1 = "Biological Materials & Practices Record: Viral Vectors Administered to Animals"
TITLE_S4 = "Biological Toxin Laboratory Standard Operating Procedure"
N = spec.TWIN_SUFFIX
VV_LABELS = ["Where will viral vector administration take place? (Building and room number)",
             "Is this location in the DAC animal facility or in your lab space?",
             "Will you be using a BSC? (YES or NO)",
             "What disinfectant will you be using? What is the contact time?",
             "If a BSC will not be used, please provide justification"]
HC_LABELS = [x.replace("viral vector administration", "cell administration") for x in VV_LABELS]
RISK = ["Use of sharps (needles, blades)", "Tissue collection", "Grinding or homogenizing",
        "Plating or transferring cultures", "Shaking incubation", "Sonicating or vortexing", "Centrifugation"]


def build(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    _, RT, RT2, OPEN = stage1.coding()
    B = {sn: [] for sn in spec.work_layout("bmr_v2025")}
    S = {sn: [] for sn in spec.work_layout("sfc")}
    E = []

    def expect(form, code, value, col=None, why=""):
        E.append({"form": form, "code": code, "col": col, "value": value, "why": why})

    def master(form, **kv):
        B["master"].append({"bmr_number": form, **kv})

    def row(book, sheet, form, ri, **kv):
        book[sheet].append({"bmr_number": form, "row_index": ri, **kv})

    def loc(form, sheet, ri, col, text, code, room):
        B[spec.LOCATIONS_SHEET].append({"bmr_number": form, "sheet": sheet, "row_index": ri, "column": col,
                                        "original_entry": text, "building_code": code, "room": room})

    def sfc_master(form, **kv):
        S["master"].append({"bmr_number": form, **kv})
        for i, lab in enumerate(VV_LABELS, 1):           # the exporter pre-seeds both containment grids
            row(S, "s1_q15", form, i, c1=lab)
        for i, lab in enumerate(HC_LABELS, 1):
            row(S, "s2_q16", form, i, c1=lab)

    def fill(sheet, form, ri, **kv):
        for r in S[sheet]:
            if r["bmr_number"] == form and r["row_index"] == ri:
                r.update(kv)

    # 901 minimal form: only a title
    master("901", s1_q13="Mock lab 901: nothing else answered")
    expect("901", "18", "Mock lab 901: nothing else answered", "Text", "title goes to code 18 as written")
    expect("901", "587", None, "single_location", "no room: Location Combined written once, bare")

    # 902 yes/no: the normalized column decides; plain answers are read; unclear ones keep the words
    undecided = next(cd for q, cd in (("s2d_q4", "163"), ("s2d_q2", "161"), ("s2a1_q2", "29")) if cd not in OPEN)
    q_und = {"163": "s2d_q4", "161": "s2d_q2", "29": "s2a1_q2"}[undecided]
    vals = {"s2d_q8": "YES.", "s2d_q8" + N: "No", "s2e_q3": "N/A", q_und: "Not sure, ask the PI"}
    if q_und == "s2d_q8":
        raise SystemExit("pick another column")
    master("902", s1_q13="Mock lab 902", **vals)
    expect("902", "294", "N", "yes_no", "normalized 'No' wins over the original 'YES.'")
    expect("902", "287", "N", "yes_no", "'N/A' reads as No")
    expect("902", undecided, None, "yes_no", "an answer that is neither yes nor no leaves Yes/No blank ...")
    dc = "Text_Short" if RT2.get(undecided, RT.get(undecided, "")) == "Text (short)" else "Text"
    expect("902", undecided, "Not sure, ask the PI", dc, "... and keeps the lab's words")

    # 903 2B.2: agent rows line up on the normalized name; a row naming no Q2 agent gets its own entry
    master("903", s1_q13="Mock lab 903")
    row(B, "s2b_q2", "903", 1, c1="E. coli K-12 strain MG1655", **{"c1" + N: "Escherichia coli"}, c2="BSL-1", c3="rodent only")
    row(B, "s2b_q5", "903", 1, c1="E coli MG1655 cultures", **{"c1" + N: "Escherichia coli"}, c2="10 L", c4="No")
    row(B, "s2b_q5", "903", 2, c1="Salmonella enterica serovar Typhimurium", **{"c1" + N: "Salmonella enterica"}, c2="1 L")
    row(B, "s2b_q10", "903", 1, c1="E. coli", **{"c1" + N: "Escherichia coli"}, c2="M1500001")
    expect("903", "575.1", "Escherichia coli", "dropdown_description", "agent name = the normalized Q2 name")
    expect("903", "81.1", "BSL-1", "Text_Short", "Q2 column 2")
    expect("903", "105.1", "10 L", "Text_Short", "Q4.a row joined by name")
    expect("903", "107.1", "N", "yes_no", "Q4.a yes/no joined by name")
    expect("903", "128.1", "E. coli", "Text_Short", "Q8 row joined by name (its own wording is kept)")
    expect("903", "129.1", "M1500001", "Text_Short", "Q8 column 2")
    expect("903", "127.1", "Y", "yes_no", "an animal-protocol (Q8) row joined -> Y")
    expect("903", "575.2", "Salmonella enterica", "dropdown_description", "Q4.a row with no Q2 agent -> own entry")
    expect("903", "105.2", "1 L", "Text_Short", "... carrying its answers")
    expect("903", "127.2", "N", "yes_no", "... and no animal-protocol row")

    # 904 the same without normalized names: different spellings do not line up; a table with ONE
    # answered row naming no Q2 agent applies to every agent (stage 1's rule)
    master("904", s1_q13="Mock lab 904")
    row(B, "s2b_q2", "904", 1, c1="E. coli K-12", c2="BSL-1")
    row(B, "s2b_q5", "904", 1, c1="E coli cultures", c2="5 L")
    row(B, "s2b_q5", "904", 2, c1="Salmonella cultures", c2="2 L")
    row(B, "s2b_q10", "904", 1, c1="All agents above", c2="M1500009")
    expect("904", "575.1", "E. coli K-12", "dropdown_description", "Q2 agent, nothing joined by name")
    expect("904", "105.1", None, "Text_Short", "'E coli cultures' != 'E. coli K-12': not joined")
    expect("904", "129.1", "M1500009", "Text_Short", "the single Q8 row applies to every agent")
    expect("904", "575.2", "E coli cultures", "dropdown_description", "unjoined Q4.a row -> own entry")
    expect("904", "575.3", "Salmonella cultures", "dropdown_description", "second unjoined Q4.a row -> own entry")

    # 905 rooms and storage (stage 3): one entry per room from the Locations sheet
    master("905", s1_q13="Mock lab 905", s3_q3="Yes", s3_q6="Not planned")
    row(B, "s3_q1", "905", 1, c1="MRB IV 9415 and 9420", c2="Assigned only to PI", c3="Cell culture", c4="BSL-2 work")
    row(B, "s3_q1", "905", 2, c1="Wilson Hall 014", c2="Shared")
    row(B, "s3_q2", "905", 1, c1="-80 freezer", **{"c1" + N: "Freezers"}, c2="9415", c3="Yes", c5="viral stocks", c6="Yes")
    row(B, "s3_q2", "905", 2, c1="Fridge", **{"c1" + N: "Refrigerators"}, c2="Room 9425", c3="No", c6="Yes")
    for i, lab in enumerate(RISK, 1):
        row(B, "s2b_q6", "905", i, c1=lab, c2={4: "Yes", 5: "No"}.get(i))
    loc("905", "s3_q1", 1, "c1", "MRB IV 9415 and 9420", "269", "9415")
    loc("905", "s3_q1", 1, "c1", "MRB IV 9415 and 9420", "269", "9420")
    loc("905", "s3_q1", 2, "c1", "Wilson Hall 014", "", "")
    loc("905", "s3_q2", 1, "c2", "9415", "269", "9415")
    loc("905", "s3_q2", 2, "c2", "Room 9425", "269", "9425")
    expect("905", "223", "N", "yes_no", "shipping 'Not planned' -> N")
    expect("905", "587.1", "269:9415", "single_location", "first room of the split cell")
    expect("905", "587.2", "269:9420", "single_location", "second room of the split cell")
    expect("905", "587.3", "Wilson Hall 014", "single_location", "no building code: the lab's entry as written")
    expect("905", "587.4", "269:9425", "single_location", "a storage location that is not a lab room -> own entry")
    expect("905", "328.1", "Assigned to PI Only", "custom_ddl", "space assignment wording -> On Site option")
    expect("905", "328.2", "Assigned to PI Only", "custom_ddl", "both rooms of the cell share the answer")
    expect("905", "328.3", "Shared", "custom_ddl", "")
    expect("905", "831.1", "Cell culture", "Text_Short", "the lab's words for the space")
    expect("905", "822.1", "BSL-2 work", "Text", "")
    expect("905", "337.1", "Y", "yes_no", "the freezer is in 9415")
    expect("905", "343.1", "Y", "yes_no", "device type Freezers -> freezer gate")
    expect("905", "360.1", "N", "yes_no", "no refrigerator in 9415")
    expect("905", "345.1", "Y", "yes_no", "locked")
    expect("905", "346.1", "Y", "yes_no", "inventory")
    expect("905", "834.1", "-80 freezer | viral stocks", "Text", "device + what it holds")
    expect("905", "337.2", "N", "yes_no", "9420 holds no device")
    expect("905", "360.4", "Y", "yes_no", "device type Refrigerators")
    expect("905", "345.4", "N", "yes_no", "not locked")
    expect("905", "367.1", "Long Term", "custom_ddl", "Q3 Yes -> Long Term, on every room")
    expect("905", "367.3", "Long Term", "custom_ddl", "")
    expect("905", "331.1", "Biological Safety Cabinet (Type II)", "Checklist", "2B Q5 plating = Yes -> BSC, every room")
    expect("905", "331.4", "Biological Safety Cabinet (Type II)", "Checklist", "")

    # 906 sharps: BMR 2D sharps first, then the SFC form's sharps
    master("906", s1_q13="Mock lab 906")
    row(B, "s2d_q7", "906", 1, c1="27G needle", c2="injection", c3="Subcutaneous injection of cells", c4="Yes")
    sfc_master("906")
    row(S, "s1_q14", "906", 1, c1="Scalpel", c2="Tissue harvest", c3="X")
    expect("906", "609.1", "27G needle", "Text_Short", "BMR 2D sharps first")
    expect("906", "Section Name (indicate the main section the sharps questions are in)@609.1",
           "2D: Human-Derived Materials", None, "BMR sharps carry their section")
    expect("906", "609.2", "Scalpel", "Text_Short", "SFC viral-vector sharps appended")
    expect("906", "612.2", "Y", "yes_no", "self-shielding ticked -> safety-engineered Y")
    expect("906", "Section Name (indicate the main section the sharps questions are in)@609.2",
           refdata.section_names()["217"], None, "SFC sharps carry the 13c.1 section")
    expect("906", "67", "Y", "yes_no", "a viral-vector form exists -> gate Y")

    # 907 viral vectors: one 13c.1 entry per vector, IACUC entry, BSC answer inverted
    master("907", s1_q13="Mock lab 907")
    sfc_master("907", s1_q2="mice", **{"s1_q2" + N: "Mouse"}, s1_q3="M1700001", s1_q8="No", s1_q10="No")
    row(S, "s1_q12", "907", 1, c1="M1700001", c2="AAV9-GFP", c4="GFP", c5="Yes", c6="No", c7="Intravenous")
    row(S, "s1_q12", "907", 2, c1="M1700001", c2="LV-Cre", c4="Cre", c5="Yes", c6="Yes", c7="Intracranial")
    fill("s1_q15", "907", 3, c2="No", c3="Yes")
    fill("s1_q15", "907", 5, c2="Animal does not fit in a BSC")
    expect("907", "67", "Y", "yes_no", "viral-vector form present")
    expect("907", "790", "Y", "yes_no", "")
    expect("907", "787.1", "M1700001", None, "one IACUC entry per form, as written")
    expect("907", "799.1", TITLE_S1, None, "described by the form title")
    expect("907", "415.1", "M1700001", None, "13c.1 entry 1")
    expect("907", "416.1", "AAV9-GFP", None, "")
    expect("907", "416.2", "LV-Cre", None, "13c.1 entry 2: one per vector")
    expect("907", "420.1", "Y", "yes_no", "")
    expect("907", "423.1", "Mouse", None, "species = the normalized SFC species (no BMR species)")
    expect("907", "747.1", "Mouse", None, "Vert T2 species")
    expect("907", "792.1", "Y", "yes_no", "'Will you use a BSC?' No -> 'outside a BSC?' Y")

    # 908 toxin SOP: section 4 and 13d
    master("908", s1_q13="Mock lab 908")
    sfc_master("908", s4_q4="TTX", **{"s4_q4" + N: "Tetrodotoxin (TTX)"}, s4_q7="M1800002", s4_q14="PI and staff",
               s4_q17="Stored in a locked box", s4_q20="Chemical fume hood", s4_q22="10% bleach",
               s4_q23="Lab coat, gloves", s4_q24="Syringe for dilution")
    expect("908", "595", "Y", "yes_no", "section 4: a toxin SOP exists")
    expect("908", "505", "Biological Toxins", "Checklist", "")
    expect("908", "537", "Biological Toxins", "Checklist", "")
    expect("908", "679", "10% bleach", None, "SOP Q7 surface decontaminant")
    expect("908", "669", "Lab coat, gloves", None, "SOP Q8 PPE")
    expect("908", "892", "Y", "yes_no", "13d gate")
    expect("908", "893.1", "Tetrodotoxin (TTX)", None, "normalized toxin name")
    expect("908", "903.1", "N", "yes_no", "a hood is named -> 'outside a hood?' N")
    expect("908", "921.1", "10% bleach", None, "")
    expect("908", "787.1", "M1800002", None, "IACUC entry for the toxin form")
    expect("908", "799.1", TITLE_S4, None, "")
    expect("908", "609.1", "Syringe for dilution", "Text_Short", "toxin sharps row")
    expect("908", "Section Name (indicate the main section the sharps questions are in)@609.1",
           refdata.section_names()["18"], None, "toxin sharps carry section 2C")

    # 909 transgenic rodents, gene drive from the BMR (export column s1_q16 = printed S1 Q4)
    master("909", s1_q13="Mock lab 909", s1_q16="No")
    sfc_master("909", s5_q3="M1900003")
    row(S, "s5_q5", "909", 1, c1="C57BL/6-Tg(Ins1-cre)", c2="mouse", **{"c2" + N: "Mouse"}, c5="VEGR", **{"c5" + N: "VGER"})
    expect("909", "571", "Y", "yes_no", "a transgenic-rodent form exists")
    expect("909", "68", "Y", "yes_no", "")
    expect("909", "480.1", "C57BL/6-Tg(Ins1-cre)", None, "Vert T1 line")
    expect("909", "481.1", "Mouse", None, "normalized species")
    expect("909", "484.1", "VGER", None, "normalized facility")
    expect("909", "486.1", "M1900003", None, "the form's IACUC number on every entry")
    expect("909", "642.1", "N", "yes_no", "gene drive = BMR S1 Q4 (s1_q16)")

    # 910 human cells + RDNA-modified cells stacked into 13b.1
    master("910", s1_q13="Mock lab 910")
    sfc_master("910", s2_q2="human", s3_q6="rat")
    row(S, "s2_q13", "910", 1, c2="HEK293", c3="iv", **{"c3" + N: "Intravenous injection"}, c6="2 weeks")
    row(S, "s3_q9", "910", 1, c2="CHO-K1", c7="ip", **{"c7" + N: "Intraperitoneal injection"}, c6="1 week")
    expect("910", "404.1", "HEK293", None, "human-cell row first")
    expect("910", "406.1", "Intravenous injection", None, "normalized route")
    expect("910", "404.2", "CHO-K1", None, "RDNA-cell row stacked after it")
    expect("910", "406.2", "Intraperitoneal injection", None, "")
    expect("910", "66", "Y", "yes_no", "human or RDNA cell form present")

    # 911 the lab's text kept as text: HTML tags and a leading '='
    master("911", s1_q13="=SUM(A1:A2) is a title, not a formula")
    row(B, "s2a1_q5", "911", 1, c1="<i>Escherichia coli</i> lacZ", c2="Y")
    expect("911", "18", "=SUM(A1:A2) is a title, not a formula", "Text", "a leading '=' stays text")
    expect("911", "34.1", "<i>Escherichia coli</i> lacZ", "Text_Short", "HTML tags kept, as in stage 1")
    expect("911", "35.1", "Y", "yes_no", "")

    # 912 a BMR with no SFC form at all
    master("912", s1_q13="Mock lab 912")
    expect("912", "790", "N", "yes_no", "no viral-vector form")
    expect("912", "892", "N", "yes_no", "no toxin form")
    expect("912", "572", "N", "yes_no", "no TG non-rodent form")

    # 950 an SFC form whose BMR is not in the batch
    sfc_master("950", s1_q2="mouse", s1_q3="M1999999")
    E.append({"form": "950", "code": "@left-out", "col": None, "value": "950", "why": "SFC form without its BMR: left out, listed"})

    bmr, sfc = folder / "bmr_v2025_work.xlsx", folder / "sfc_work.xlsx"
    write_work(bmr, "bmr_v2025", B)
    write_work(sfc, "sfc", S)
    (folder / "expected.json").write_text(json.dumps(E, indent=1))
    return bmr, sfc, E


def check(rows, notes, expectations):
    """failures: a stated expectation not met, or a rule every form must follow"""
    H = spec.OUTPUT_HEADER
    fails = []
    by = {(r[0], str(r[1])): r for r in rows}
    for e in expectations:
        if e["code"] == "@left-out":
            if not any(e["value"] in d and "left out" in t for t, d in notes):
                fails.append(f"{e['form']}: not reported as left out")
            if any(r[0] == e["form"] for r in rows):
                fails.append(f"{e['form']}: should not be in the import")
            continue
        code, col = e["code"], e["col"]
        if "@" in code:
            col, code = code.split("@")
        r = by.get((e["form"], code))
        if r is None:
            fails.append(f"{e['form']} {code}: row missing ({e['why']})")
            continue
        got = r[H.index(col)] if col else next((v for v in r[4:] if v not in (None, "")), None)
        if got != e["value"]:
            fails.append(f"{e['form']} {code} {col or 'value'}: got {got!r}, expected {e['value']!r} ({e['why']})")
    # rules for every form
    order = [(cd, sec) for cd, sec, _ in refdata.ask_order()]
    secs = list(dict.fromkeys(sec for _, sec in order))
    lrt, lopts = refdata.location_questions()
    for form in dict.fromkeys(r[0] for r in rows):
        mine = [r for r in rows if r[0] == form]
        got_secs = list(dict.fromkeys(r[2] for r in mine))
        if got_secs != secs:
            fails.append(f"{form}: sections not all present in On Site's ask order")
        for r in mine:
            if r[4] not in (None, "Y", "N"):
                fails.append(f"{form} {r[1]}: yes_no holds {r[4]!r}")
            if r[2] in spec.EMPTY_SECTIONS and any(v not in (None, "") for v in r[4:]):
                fails.append(f"{form} {r[1]}: 5B/6 must stay empty")
            base = str(r[1]).split(".")[0]
            if r[7] and base in lopts and not all(x in lopts[base] for x in str(r[7]).split("\n")):
                fails.append(f"{form} {r[1]}: checklist {r[7]!r} not an On Site option")
        codes = {}
        for r in mine:
            codes.setdefault(r[2], []).append(str(r[1]).split(".")[0])
        for sec in secs:
            want = [cd for cd, s in order if s == sec]
            have = list(dict.fromkeys(codes.get(sec, [])))
            if [c for c in have if c in want] != want:
                fails.append(f"{form} section {sec}: codes differ from the ask order")
    return fails


if __name__ == "__main__":
    b, s, e = build(HERE)
    print(f"wrote {b.relative_to(TOOL)}, {s.relative_to(TOOL)}, {len(e)} expectations")
