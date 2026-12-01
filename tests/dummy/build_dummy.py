#!/usr/bin/env python3
"""DUMMY DATA for the On Site mapper: invented BMR 2025 + SFC forms in the normalized-input layout, each
built to exercise one mapping mechanism, with the On Site value every rule must produce WRITTEN DOWN BY
HAND beforehand (from the rules, never copied from the mapper's output).

Areas (form numbers):
  1xx  Yes/No reading: plain answers, the normalized column deciding, unclear answers, numbers, HTML
  2xx  one-table groups (2.5, 2.6, 2.7, 2.11, 2.14): row order, blank and N/A rows, master answers on every entry
  3xx  table merging: 2B.2 (4 tables into one entry per agent) and Select Agent Toxins (2 tables)
  4xx  one row copied onto many: the 2D/2E core-facility tables; concatenation: Sharps, 13b.1
  5xx  fixed-row tables (2A Q13) and derived answers (section done?, volume, joined answers, constants)
  6xx  SFC forms: categorization (vertebrate / invertebrate, rodent / non-rodent), BSC answers inverted,
       IACUC entries, toxin SOP, gates, gene drive
  7xx  rooms and storage (Locations sheet): split cells, merging, unresolved buildings, corridor spellings,
       space options, device-type gates, equipment checklists, shipping, long-term storage
  9xx  the lab's text kept exactly; form numbers; a form with nothing; an SFC form without its BMR

  build(folder) -> (bmr path, sfc path, expectations, scenarios)     check(result, expectations) -> failures
  python build_dummy.py   writes bmr_v2025_work.xlsx, sfc_work.xlsx, expected.json, SCENARIOS.md here
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import helpers  # noqa: E402
from onsite_mapper import spec  # noqa: E402

N = spec.TWIN_SUFFIX
COL = {"yn": "yes_no", "T": "Text", "TS": "Text_Short", "CL": "Checklist", "LOC": "single_location",
       "DD": "custom_ddl", "SD": "dropdown_description", "UDL": "user_defined_locations",
       "NUM": "Number (QC 106 only)", "SEC": helpers.SECTION_NAME, None: None}
VV_LABELS = ["Where will viral vector administration take place? (Building and room number)",
             "Is this location in the DAC animal facility or in your lab space?",
             "Will you be using a BSC? (YES or NO)",
             "What disinfectant will you be using? What is the contact time?",
             "If a BSC will not be used, please provide justification"]
HC_LABELS = [x.replace("viral vector administration", "cell administration") for x in VV_LABELS]
RISK = ["Use of sharps (needles, blades)", "Tissue collection", "Grinding or homogenizing",
        "Plating or transferring cultures", "Shaking incubation", "Sonicating or vortexing", "Centrifugation"]
TITLE = {"S1": "Biological Materials & Practices Record: Viral Vectors Administered to Animals",
         "S2": "Biological Materials & Practices Record: Human Modified & Unmodified Cells Administered to Animals",
         "S4": "Biological Toxin Laboratory Standard Operating Procedure",
         "S5": "Transgenic Rodent Registration Form",
         "S6": "Transgenic Animal (Non-Rodent) Registration Form"}
SEC_2D, SEC_2E = "2D: Human-Derived Materials", "2E: Non-Human Primate-Derived"
SEC_VV, SEC_HC, SEC_TOX = "Animals: 13c.1 (Question Group)", "Animals: 13b.1 (Question Group)", "2C: Biological Toxins"


def _k(kv):
    """c1_n='x' -> 'c1 normalized': 'x' (the yellow column next to c1)"""
    return {(k[:-2] + N if k.endswith("_n") else k): v for k, v in kv.items()}


class Batch:
    def __init__(self):
        self.B, self.S = helpers.empty("bmr_v2025"), helpers.empty("sfc")
        self.E, self.scen = [], []
        self.area = ""

    # ---- inputs ----
    def scenario(self, form, title):
        self.scen.append((form, self.area, title))

    def master(self, form, **kv):
        self.B["master"].append({"bmr_number": form, **_k(kv)})

    def row(self, sheet, form, ri, **kv):
        self.B[sheet].append({"bmr_number": form, "row_index": ri, **_k(kv)})

    def sfc(self, form, **kv):
        """an SFC form: master row + the containment grid labels the exporter writes for every form"""
        self.S["master"].append({"bmr_number": form, **_k(kv)})
        for sheet, labels in (("s1_q15", VV_LABELS), ("s2_q16", HC_LABELS)):
            for i, lab in enumerate(labels, 1):
                self.S[sheet].append({"bmr_number": form, "row_index": i, "c1": lab})

    def srow(self, sheet, form, ri, **kv):
        self.S[sheet].append({"bmr_number": form, "row_index": ri, **_k(kv)})

    def grid(self, sheet, form, ri, **kv):
        for d in self.S[sheet]:
            if d["bmr_number"] == form and d["row_index"] == ri:
                d.update(_k(kv))

    def loc(self, form, sheet, ri, code, room, text=None):
        col = "c1" if sheet == "s3_q1" else "c2"
        if text is None:
            text = next(d[col] for d in self.B[sheet] if d["bmr_number"] == form and d["row_index"] == ri)
        self.B[spec.LOCATIONS_SHEET].append({"bmr_number": form, "sheet": sheet, "row_index": ri, "column": col,
                                             "original_entry": text, "building_code": code, "room": room})

    def risks(self, form, **answers):
        """2B Q5 'risk' table, pre-printed rows; answers by key: sharps=('Yes', 'trained by PI'), ..."""
        keys = ["sharps", "collection", "grinding", "plating", "shaking", "sonicating", "centrifugation"]
        for i, (k, lab) in enumerate(zip(keys, RISK), 1):
            a = answers.get(k, (None, None))
            self.row("s2b_q6", form, i, c1=lab, c2=a[0], c3=a[1])

    # ---- expectations ----
    def x(self, form, code, col, value, why=""):
        self.E.append({"kind": "value", "form": form, "code": code, "col": COL[col], "value": value, "why": why})

    def count(self, form, sec, n, why=""):
        self.E.append({"kind": "count", "form": form, "sec": sec, "value": n, "why": why})

    def note(self, form, topic, why=""):
        self.E.append({"kind": "note", "form": form, "topic": topic, "why": why})

    def team(self, form, sent, why=""):
        self.E.append({"kind": "team", "form": form, "value": sent, "why": why})


def scenarios(b: Batch):
    x = b.x
    # ======================================================================== 1xx Yes/No
    b.area = "Yes/No answers"
    b.scenario("101", "plain answers are read: Yes/No/Y/N/N/A, a leading Yes or No word; extra words kept")
    b.master("101", s1_q13="Dummy 101", s2a1_q2="Yes", s2a1_q15="no", s2d_q2="Y", s2d_q4="N/A", s2e_q3="No.",
             s1_q15="YES - we use plasmids", s2d_q8="No, we never do that")
    x("101", "29", "yn", "Y", "'Yes'")
    x("101", "29", "T", None, "a bare Yes adds no text")
    x("101", "270", "yn", "N", "'no'")
    x("101", "161", "yn", "Y", "'Y'")
    x("101", "163", "yn", "N", "'N/A' reads as No")
    x("101", "163", "T", None, "'N/A' adds no text")
    x("101", "287", "yn", "N", "'No.'")
    x("101", "256", "yn", "Y", "leading YES")
    x("101", "256", "T", "YES - we use plasmids", "the lab's extra words are kept as text")
    x("101", "294", "yn", "N", "leading No")
    x("101", "294", "T", "No, we never do that", "extra words kept")

    b.scenario("102", "the normalized column decides; the lab's own words still go along as text")
    b.master("102", s1_q13="Dummy 102", s2a1_q2="Yes (only plasmids)", s2a1_q2_n="No",
             s2a1_q15="We might", s2a1_q15_n="Yes", s2d_q2="Y", s2d_q2_n="No", s2d_q4_n="Yes",
             s2e_q3="unsure", s2e_q3_n="n/a", s1_q15="unsure", s1_q15_n="YES")
    x("102", "29", "yn", "N", "normalized No beats the written Yes")
    x("102", "29", "T", "Yes (only plasmids)", "what the lab wrote is still sent as text")
    x("102", "270", "yn", "Y", "normalized Yes decides an unclear answer")
    x("102", "270", "T", "We might", "")
    x("102", "161", "yn", "N", "normalized No beats 'Y'")
    x("102", "161", "T", None, "a bare 'Y' adds no text")
    x("102", "163", "yn", "Y", "a normalized answer alone (original blank) is enough")
    x("102", "287", "yn", "N", "normalized 'n/a' = No")
    x("102", "287", "T", "unsure", "")
    x("102", "256", "yn", "Y", "normalized 'YES' (any case)")

    b.scenario("103", "answers that are neither Yes nor No: Yes/No left blank, the words sent as text; numbers")
    b.master("103", s1_q13="Dummy 103", s2a1_q2="Not sure, ask the PI", s2a1_q15="Yes and no", s2d_q2="Nope",
             s2d_q4="3", s2e_q3="0", s1_q15="<p>Yes</p>", s2d_q8="  yes  ")
    x("103", "29", "yn", None, "unclear: no Yes/No")
    x("103", "29", "T", "Not sure, ask the PI", "the words are kept")
    x("103", "270", "yn", None, "both Yes and No: unclear")
    x("103", "270", "T", "Yes and no", "")
    x("103", "161", "yn", None, "'Nope' is not one of the words read (Yes/No/Y/N/N/A)")
    x("103", "161", "T", "Nope", "")
    x("103", "163", "yn", "Y", "a number above 0 = Yes (a count of things)")
    x("103", "287", "yn", "N", "0 = No")
    x("103", "256", "yn", "Y", "'<p>Yes</p>': the tags are ignored when reading")
    x("103", "256", "T", None, "nothing beyond the Yes")
    x("103", "294", "yn", "Y", "spaces around 'yes' do not matter")

    b.scenario("104", "a gated question where the lab wrote more than Yes/No: the gate opens (Y) so the words reach On Site")
    b.master("104", s1_q13="Dummy 104", s2d_q3="No, but we receive fixed tissue")
    b.row("s2d_q5", "104", 1, c1="Fixed tissue", c2="Histology", c3="Lab")
    b.row("s2d_q9", "104", 1, c1="Tissue", c2="Fixed", c3="No", c4="Fixed with formalin first", c5="Biopsy", c6="Yes")
    x("104", "162.1", "yn", "N", "2D Q3 'No, but ...' read as No (162 has no follow-up gate)")
    x("104", "162.1", "T", "No, but we receive fixed tissue", "")
    x("104", "291.1", "T", "No, but we receive fixed tissue", "291 is the 2D Q3 text, copied onto the 2D.4 entry")
    x("104", "566.1", "yn", "Y", "566 is a gated question: the lab's explanation opens it")
    x("104", "566.1", "T", "No, but we receive fixed tissue", "")
    x("104", "176.1", "yn", "Y", "2D Q6 col 3 'No' + an explanation in col 4: gate opened")
    x("104", "176.1", "TS", "Fixed with formalin first", "the explanation (176's follow-up is short text)")
    x("104", "178.1", "yn", "Y", "col 6 'Yes'")
    x("104", "177.1", "T", "Biopsy", "col 5 as written")

    b.scenario("105", "the normalized No of a gated question is opened again when the lab wrote an explanation")
    b.master("105", s1_q13="Dummy 105")
    b.row("s2d_q9", "105", 1, c1="Serum", c3="Yes but only for some samples", c3_n="No")
    x("105", "176.1", "yn", "Y", "stage 1's rule: the explanation is informative, so the gate is opened")
    x("105", "176.1", "TS", "Yes but only for some samples", "the lab's words")

    # ======================================================================== 2xx one-table groups
    b.area = "One-table groups"
    b.scenario("201", "2.5 species table: rows in row order (not sheet order); blank and N/A-only rows are no entry")
    b.master("201", s1_q13="Dummy 201")
    b.row("s2a1_q5", "201", 3, c1="Rat", c2="no", c2_n="Yes", c3="R. norvegicus")
    b.row("s2a1_q5", "201", 1, c1="Mouse", c2="Yes", c3="M. musculus", c4="BSL-1", c5="Cre lines")
    b.row("s2a1_q5", "201", 2)
    b.row("s2a1_q5", "201", 5, c1="N/A")
    b.row("s2a1_q5", "201", 4, c1="Zebrafish", c2="maybe")
    b.count("201", "5", 3, "rows 1, 3, 4; row 2 empty, row 5 only 'N/A'")
    x("201", "34.1", "TS", "Mouse", "row 1 first although written second")
    x("201", "35.1", "yn", "Y", "")
    x("201", "36.1", "TS", "M. musculus", "")
    x("201", "37.1", "TS", "BSL-1", "")
    x("201", "38.1", "TS", "Cre lines", "")
    x("201", "34.2", "TS", "Rat", "row 3 -> entry 2")
    x("201", "35.2", "yn", "Y", "normalized Yes beats 'no'")
    x("201", "34.3", "TS", "Zebrafish", "row 4 -> entry 3")
    x("201", "35.3", "yn", None, "'maybe': no Yes/No ...")
    x("201", "35.3", "T", "maybe", "... the word is kept")

    b.scenario("202", "2.6, 2.7, 2.11, 2.14 tables; 2A Q8/Q9 (master) copied onto every 2.7 entry")
    b.master("202", s1_q13="Dummy 202", s2a1_q8="Autoclave", s2a1_q9="N/A")
    b.row("s2a1_q6", "202", 1, c1="pUC19", c2="E. coli", c3="Amp resistance", c4="Cloning")
    b.row("s2a1_q6", "202", 2, c1="pLKO.1", c2="HEK293", c3="Puro", c4="Knockdown")
    b.row("s2a1_q7", "202", 1, c1="Lentivirus", c2="3rd gen", c3="HEK293T", c4="shRNA", c5="BSL-2")
    b.row("s2a1_q7", "202", 2, c1="AAV", c2="serotype 9", c3="HEK293", c4="GFP", c5="BSL-1")
    b.row("s2a1_q12", "202", 1, c1="CRISPR", c2="Cas9 knockout", c3="Cell lines")
    b.row("s2a1_q17", "202", 1, c1="Synthetic DNA", c2="Twist", c3="Gene fragments")
    b.count("202", "6", 2, "two 2.6 rows")
    x("202", "40.2", "TS", "pLKO.1", "")
    x("202", "41.2", "TS", "HEK293", "")
    x("202", "43.2", "T", "Puro", "")
    x("202", "44.2", "T", "Knockdown", "")
    b.count("202", "7", 2, "two 2.7 rows")
    x("202", "46.1", "TS", "Lentivirus", "")
    x("202", "47.1", "TS", "3rd gen", "")
    x("202", "48.1", "TS", "HEK293T", "")
    x("202", "50.1", "T", "shRNA", "")
    x("202", "51.1", "T", "BSL-2", "")
    x("202", "369.1", "T", "Autoclave", "2A Q8 on entry 1 ...")
    x("202", "369.2", "T", "Autoclave", "... and on entry 2")
    x("202", "370.2", "T", "N/A", "2A Q9 as written")
    x("202", "604.1", "yn", "Y", "604 'not applicable?' = Y because 2A Q9 says N/A")
    x("202", "56.1", "TS", "CRISPR", "2.11")
    x("202", "57.1", "T", "Cas9 knockout", "")
    x("202", "58.1", "T", "Cell lines", "")
    x("202", "71.1", "TS", "Synthetic DNA", "2.14")
    x("202", "73.1", "TS", "Gene fragments", "")

    b.scenario("203", "2A Q8/Q9 answered but the 2.7 table empty: nothing to copy them onto (stage 1 rule)")
    b.master("203", s1_q13="Dummy 203", s2a1_q8="Bleach", s2a1_q9="Ethanol")
    b.count("203", "7", 0, "no 2.7 rows")
    x("203", "369", None, None, "2.7 sent once, bare: 2A Q8 is not sent")

    # ======================================================================== 3xx merging
    b.area = "Table merging"
    b.scenario("301", "2B.2: Q2 + Q7.a + Q4.a + Q8 merged into one entry per Q2 agent, lined up on the agent name "
               "(normalized name, else as written; case and punctuation ignored), in any row order")
    b.master("301", s1_q13="Dummy 301", s2b_q1="Bacteria and viruses", s2b_q4="Yes")
    b.row("s2b_q2", "301", 1, c1="AAV2 (serotype 2)", c1_n="Adeno-associated virus 2", c2="AAV", c3="human",
          c4="unknown", c5="replication deficient")
    b.row("s2b_q2", "301", 2, c1="E. coli DH5a", c2="E. coli", c3="none")
    b.row("s2b_q2", "301", 3, c1="Lentivirus pLKO", c1_n="Lentivirus", c2="HIV-based", c3="mammalian")
    b.row("s2b_q9", "301", 1, c1="lenti", c1_n="Lentivirus", c2="Flow Cytometry Core", c3="Sorting")
    b.row("s2b_q5", "301", 1, c1="e. coli dh5a", c2="2 L", c3="4", c4="No", c5="10^9 cfu/mL")
    b.row("s2b_q5", "301", 2, c1="AAV2", c1_n="Adeno-associated virus 2", c2="50 mL", c3="2", c4="Yes")
    b.row("s2b_q10", "301", 2, c1="Lentivirus", c2="M1600002", c3="Rat")
    b.row("s2b_q10", "301", 1, c1="Adeno-associated virus 2", c2="M1600001", c3="Mouse")
    b.count("301", "12", 3, "one entry per Q2 agent, nothing left over")
    x("301", "575.1", "SD", "Adeno-associated virus 2", "agent name = the normalized Q2 name")
    x("301", "81.1", "TS", "AAV", "")
    x("301", "82.1", "TS", "human", "")
    x("301", "83.1", "TS", "unknown", "")
    x("301", "84.1", "T", "replication deficient", "")
    x("301", "105.1", "TS", "50 mL", "Q4.a row 2 joined by its normalized name")
    x("301", "106.1", "NUM", 2, "number of vessels as a number")
    x("301", "107.1", "yn", "Y", "")
    x("301", "128.1", "TS", "Adeno-associated virus 2", "Q8 row written exactly like Q2's normalized name: joined")
    x("301", "129.1", "TS", "M1600001", "")
    x("301", "130.1", "TS", "Mouse", "")
    x("301", "127.1", "yn", "Y", "an animal-protocol row joined")
    x("301", "723.1", "T", None, "no Q7.a row for AAV")
    x("301", "102.1", "yn", "Y", "2B Q4 on every entry")
    x("301", "575.2", "SD", "E. coli DH5a", "no normalized name: as written")
    x("301", "105.2", "TS", "2 L", "'e. coli dh5a' = 'E. coli DH5a' once case and punctuation are ignored")
    x("301", "106.2", "NUM", 4, "")
    x("301", "107.2", "yn", "N", "")
    x("301", "108.2", "TS", "10^9 cfu/mL", "")
    x("301", "127.2", "yn", "N", "no animal-protocol row")
    x("301", "575.3", "SD", "Lentivirus", "")
    x("301", "624.3", "UDL", "Flow Cytometry Core", "Q7.a: one row, naming Lentivirus -> only entry 3")
    x("301", "723.3", "T", "Sorting", "")
    x("301", "129.3", "TS", "M1600002", "Q8 row 2 (written first in the sheet)")
    x("301", "127.3", "yn", "Y", "")
    x("301", "77", "yn", "Y", "2B done")
    x("301", "78", "T", "Bacteria and viruses", "")

    b.scenario("302", "2B.2: rows naming no Q2 agent become entries of their own, after the agents "
               "(Q7.a leftovers, then Q4.a, then Q8)")
    b.master("302", s1_q13="Dummy 302")
    b.row("s2b_q2", "302", 1, c1="Salmonella enterica", c2="Salmonellosis")
    b.row("s2b_q9", "302", 1, c1="Listeria monocytogenes", c2="Core X", c3="Imaging")
    b.row("s2b_q9", "302", 2, c1="Salmonella enterica", c2="Core Y", c3="Sorting")
    b.row("s2b_q5", "302", 1, c1="Salmonella enterica", c2="1 L")
    b.row("s2b_q5", "302", 2, c1="Listeria monocytogenes", c2="500 mL")
    b.row("s2b_q10", "302", 1, c1="Salmonella enterica", c2="M1700001")
    b.row("s2b_q10", "302", 2, c1="Staphylococcus aureus", c2="M1700002")
    b.count("302", "12", 4, "1 agent + 3 rows that name no Q2 agent")
    x("302", "575.1", "SD", "Salmonella enterica", "")
    x("302", "624.1", "UDL", "Core Y", "Q7.a row 2 matched by name")
    x("302", "105.1", "TS", "1 L", "")
    x("302", "129.1", "TS", "M1700001", "")
    x("302", "575.2", "SD", "Listeria monocytogenes", "Q7.a leftover first")
    x("302", "624.2", "UDL", "Core X", "")
    x("302", "81.2", "TS", None, "nothing from Q2")
    x("302", "127.2", "yn", "N", "")
    x("302", "575.3", "SD", "Listeria monocytogenes", "Q4.a leftover: its own entry (not merged with the Q7.a one)")
    x("302", "105.3", "TS", "500 mL", "")
    x("302", "575.4", "SD", "Staphylococcus aureus", "Q8 leftover last")
    x("302", "129.4", "TS", "M1700002", "")
    x("302", "127.4", "yn", "Y", "an animal-protocol row")

    b.scenario("303", "2B.2: ONE row naming no agent of the form applies to every agent; two such rows do not")
    b.master("303", s1_q13="Dummy 303")
    b.row("s2b_q2", "303", 1, c1="Agent A")
    b.row("s2b_q2", "303", 2, c1="Agent B")
    b.row("s2b_q10", "303", 1, c1="All agents above", c2="M1800001")
    b.row("s2b_q5", "303", 1, c1="x culture", c2="1 L")
    b.row("s2b_q5", "303", 2, c1="y culture", c2="2 L")
    b.count("303", "12", 4, "2 agents + the two Q4.a rows")
    x("303", "129.1", "TS", "M1800001", "the single Q8 row applies to agent A ...")
    x("303", "129.2", "TS", "M1800001", "... and to agent B")
    x("303", "127.2", "yn", "Y", "")
    x("303", "105.1", "TS", None, "two Q4.a rows naming no agent are not copied")
    x("303", "575.3", "SD", "x culture", "they become entries of their own")
    x("303", "575.4", "SD", "y culture", "")

    b.scenario("304", "2B.2: the same agent twice in Q2 lines up with Q4.a rows in order")
    b.master("304", s1_q13="Dummy 304")
    b.row("s2b_q2", "304", 1, c1="HSV-1", c2="strain KOS")
    b.row("s2b_q2", "304", 2, c1="HSV-1", c2="strain 17")
    b.row("s2b_q5", "304", 1, c1="HSV-1", c2="100 mL")
    b.row("s2b_q5", "304", 2, c1="HSV-1", c2="200 mL")
    b.count("304", "12", 2, "")
    x("304", "105.1", "TS", "100 mL", "first with first")
    x("304", "105.2", "TS", "200 mL", "second with second")

    b.scenario("305", "2B.2 with no Q2 agent: each Q4.a row is an entry of its own (stage 1 lost a single one)")
    b.master("305", s1_q13="Dummy 305")
    b.row("s2b_q5", "305", 1, c1="Vaccinia", c2="1 L")
    b.count("305", "12", 1, "")
    x("305", "575.1", "SD", "Vaccinia", "its own name")
    x("305", "105.1", "TS", "1 L", "")
    x("305", "77", "yn", "Y", "2B has a table row")

    b.scenario("306", "2B rows holding only N/A are no rows; section 2B not done")
    b.master("306", s1_q13="Dummy 306", s2b_q1="N/A")
    b.row("s2b_q2", "306", 1, c1="N/A", c2="N/A")
    b.row("s2b_q5", "306", 1, c1="n/a")
    b.count("306", "12", 0, "")
    x("306", "77", "yn", "N", "no agent: 2B not done")
    x("306", "78", "T", "N/A", "2B Q1 as written")

    b.scenario("307", "2B Q4 (102) normalized, on every 2B.2 entry")
    b.master("307", s1_q13="Dummy 307", s2b_q4="We do not plan to", s2b_q4_n="No")
    b.row("s2b_q2", "307", 1, c1="Agent C")
    b.row("s2b_q2", "307", 2, c1="Agent D")
    x("307", "102.1", "yn", "N", "normalized No")
    x("307", "102.2", "yn", "N", "")
    x("307", "102.2", "T", "We do not plan to", "")

    b.scenario("351", "Select Agent Toxins: 2C Q2 + Q4.a merged on the toxin name; 2C Q1 and Q4 on every entry")
    b.master("351", s1_q13="Dummy 351", s2c_q1="Tetrodotoxin", s2c_q4="Yes")
    b.row("s2c_q2", "351", 1, c1="Tetrodotoxin (TTX)", c1_n="Tetrodotoxin", c2="10 ug/kg ip mouse",
          c4="Sigma T8024", c5="1 mg")
    b.row("s2c_q2", "351", 2, c1="Saxitoxin", c2="LD50 unknown", c5="0.5 mg")
    b.row("s2c_q5", "351", 1, c1="TTX 1 mM", c1_n="Tetrodotoxin", c2="Neuro Core", c3="Patch clamp",
          c4="Lab personnel")
    b.count("351", "207", 2, "one entry per 2C Q2 toxin")
    x("351", "308.1", "TS", "10 ug/kg ip mouse", "")
    x("351", "310.1", "TS", "Sigma T8024", "")
    x("351", "618.1", "yn", "Y", "a vendor is given")
    x("351", "618.1", "TS", "Sigma T8024", "")
    x("351", "311.1", "TS", "1 mg", "")
    x("351", "146.1", "TS", "TTX 1 mM", "Q4.a joined by the normalized name")
    x("351", "579.1", "UDL", "Neuro Core", "")
    x("351", "148.1", "T", "Patch clamp", "")
    x("351", "149.1", "DD", "Lab personnel", "")
    x("351", "306.1", "SD", "Tetrodotoxin", "2C Q1 on every entry")
    x("351", "145.1", "yn", "Y", "2C Q4 on every entry")
    x("351", "308.2", "TS", "LD50 unknown", "")
    x("351", "618.2", "yn", "N", "no vendor")
    x("351", "146.2", "TS", None, "no Q4.a row for Saxitoxin")
    x("351", "306.2", "SD", "Tetrodotoxin", "")
    x("351", "145.2", "yn", "Y", "")
    x("351", "133", "T", "Tetrodotoxin", "2C Q1 in section 2C")
    x("351", "229", "yn", "Y", "2C done")

    # ======================================================================== 4xx copies + concatenation
    b.area = "Copied rows and concatenation"
    b.scenario("401", "2D: the core-facility table cannot be joined to the materials, so its answers go on every "
               "2D.4 and 2D.6 entry")
    b.master("401", s1_q13="Dummy 401", s2d_q1="Human blood", s2d_q2="Yes", s2d_q3="Yes")
    b.row("s2d_q5", "401", 1, c1="Whole blood", c2="Phlebotomy", c3="Lab")
    b.row("s2d_q5", "401", 2, c1="PBMC", c2="Isolation", c3="Lab")
    b.row("s2d_q9", "401", 1, c1="Tissue", c2="Fixed", c3="Yes", c5="Biopsy core", c6="No")
    b.row("s2d_q11", "401", 1, c1="Fresh blood", c2="Flow Cytometry Core", c3="Cell sorting", c4="Core staff")
    b.row("s2d_q11", "401", 2, c1="Fixed cells", c2="Imaging Core", c3="Confocal imaging", c4="Lab staff")
    core = "Fresh blood – Flow Cytometry Core: Cell sorting\nFixed cells – Imaging Core: Confocal imaging"
    b.count("401", "23", 2, "two 2D.4 materials")
    b.count("401", "25", 1, "one 2D.6 row")
    x("401", "164.2", "TS", "PBMC", "")
    x("401", "165.2", "T", "Isolation", "")
    x("401", "166.2", "T", "Lab", "")
    x("401", "182.1", "yn", "Y", "2D Q7 blank: the core table has rows -> Y")
    x("401", "182.1", "T", core, "every core row: 'format – core: procedure'")
    x("401", "182.2", "T", core, "the same on the second material")
    x("401", "183.1", "DD", "Lab/Core Personnel", "two different 'performed by' answers")
    x("401", "183.2", "DD", "Lab/Core Personnel", "")
    x("401", "162.1", "yn", "Y", "2D Q3")
    x("401", "291.2", "T", "Yes", "")
    x("401", "174.1", "TS", "Tissue", "")
    x("401", "175.1", "TS", "Fixed", "")
    x("401", "176.1", "yn", "Y", "")
    x("401", "178.1", "yn", "N", "col 6 'No', nothing else written")
    x("401", "677.1", "yn", "Y", "2D.6 gets the core answers too")
    x("401", "677.1", "T", core, "")
    x("401", "678.1", "DD", "Lab/Core Personnel", "")
    x("401", "566.1", "yn", "Y", "")
    x("401", "566.1", "T", "Yes", "stage 1 also copies the 2D Q3 answer into 566's text")
    x("401", "160", "T", "Human blood", "")
    x("401", "161", "yn", "Y", "")
    x("401", "230", "yn", "Y", "2D done")

    b.scenario("402", "2D Q7 'No' but a core row is filled in: the core row's words open the gate (Y); one "
               "'performed by' answer is sent as is")
    b.master("402", s1_q13="Dummy 402", s2d_q10="No")
    b.row("s2d_q5", "402", 1, c1="Saliva")
    b.row("s2d_q11", "402", 1, c1="Swabs", c2="Genomics Core", c3="Sequencing", c4="Core personnel")
    x("402", "182.1", "yn", "Y", "the explanation opens the gated question")
    x("402", "182.1", "T", "Swabs – Genomics Core: Sequencing", "one core row")
    x("402", "183.1", "DD", "Core personnel", "one answer: as written")

    b.scenario("403", "2D Q7 'No' and no core row: No; 'Yes' and no core row: Yes, no text")
    b.master("403", s1_q13="Dummy 403", s2d_q10="No")
    b.row("s2d_q5", "403", 1, c1="Urine")
    b.master("404", s1_q13="Dummy 404", s2d_q10="Yes")
    b.row("s2d_q5", "404", 1, c1="Urine")
    x("403", "182.1", "yn", "N", "")
    x("403", "182.1", "T", None, "")
    x("403", "183.1", "DD", None, "no core rows: no personnel")
    x("404", "182.1", "yn", "Y", "")
    x("404", "182.1", "T", None, "")

    b.scenario("405", "2E: the NHP core table goes on every 2E.2 entry; 636 lists the cores")
    b.master("405", s1_q13="Dummy 405", s2e_q1="Macaque tissue", s2e_q3="No", s2e_q5="Yes")
    b.row("s2e_q2", "405", 1, c1="Brain", c2="Fixed", c3="Yerkes", c4="Sectioning")
    b.row("s2e_q2", "405", 2, c1="Liver", c2="Frozen", c3="Yerkes", c4="RNA")
    b.row("s2e_q6", "405", 1, c1="Fixed tissue", c2="Histology Core", c3="Staining", c4="Lab personnel")
    b.row("s2e_q6", "405", 2, c1="Frozen tissue", c2="Genomics Core", c3="RNA-seq", c4="Lab personnel")
    core2 = "Fixed tissue – Histology Core: Staining\nFrozen tissue – Genomics Core: RNA-seq"
    b.count("405", "28", 2, "")
    x("405", "188.1", "TS", "Brain", "")
    x("405", "191.2", "TS", "RNA", "")
    x("405", "199.1", "yn", "Y", "2E Q5 Yes")
    x("405", "199.2", "T", core2, "")
    x("405", "200.1", "DD", "Lab personnel", "both rows say the same")
    x("405", "636.2", "UDL", "Histology Core\nGenomics Core", "every core named")
    x("405", "186", "T", "Macaque tissue", "")
    x("405", "287", "yn", "N", "")
    x("405", "231", "yn", "Y", "2E done")

    b.scenario("451", "Sharps: 2D rows, then 2E rows (stage 1), then the SFC viral-vector, human-cell and toxin "
               "sharps (stage 2), numbered 1-6, each with its section")
    b.master("451", s1_q13="Dummy 451")
    b.row("s2d_q7", "451", 1, c1="27G needle", c2="Injection", c3="Sub-Q", c4="Yes")
    b.row("s2d_q7", "451", 2, c1="Scalpel", c2="Dissection", c3="Necropsy", c4="No, but we use a blunt tip when possible")
    b.row("s2e_q4", "451", 1, c1="Microtome blade", c2="Sectioning", c3="Histology")
    b.sfc("451", s4_q4="Ricin", s4_q24="Glass syringe for dilution")
    b.srow("s1_q12", "451", 1, c2="AAV-GFP")
    b.srow("s1_q14", "451", 1, c1="Hamilton syringe", c2="Intracranial injection", c3="X", c8="Used in stereotax")
    b.srow("s2_q13", "451", 1, c2="HEK293")
    b.srow("s2_q15", "451", 1, c1="26G needle", c2="IV injection", c4="X")
    b.count("451", "231", 6, "2 + 1 + 1 + 1 + 1")
    x("451", "609.1", "TS", "27G needle", "BMR 2D first")
    x("451", "610.1", "TS", "Injection", "")
    x("451", "611.1", "TS", "Sub-Q", "")
    x("451", "612.1", "yn", "Y", "")
    x("451", "609.1", "SEC", SEC_2D, "")
    x("451", "612.2", "yn", "N", "'No, but ...'")
    x("451", "612.2", "T", "No, but we use a blunt tip when possible", "")
    x("451", "613.2", "T", "No, but we use a blunt tip when possible", "613 = the words beyond Yes/No")
    x("451", "613.1", "T", None, "a bare Yes: no words")
    x("451", "609.3", "TS", "Microtome blade", "then 2E")
    x("451", "611.3", "TS", "Histology", "")
    x("451", "609.3", "SEC", SEC_2E, "")
    x("451", "609.4", "TS", "Hamilton syringe", "then the SFC viral-vector sharps")
    x("451", "610.4", "TS", "Hamilton syringe", "")
    x("451", "611.4", "TS", "Intracranial injection", "")
    x("451", "612.4", "yn", "Y", "the self-shielding box is ticked")
    x("451", "613.4", "T", "Used in stereotax", "")
    x("451", "609.4", "SEC", SEC_VV, "")
    x("451", "609.5", "TS", "26G needle", "then the human-cell sharps")
    x("451", "612.5", "yn", "N", "only another safety box ticked")
    x("451", "609.5", "SEC", SEC_HC, "")
    x("451", "609.6", "TS", "Glass syringe for dilution", "then the toxin SOP's sharps")
    x("451", "611.6", "TS", "Glass syringe for dilution", "")
    x("451", "610.6", "TS", None, "")
    x("451", "609.6", "SEC", SEC_TOX, "")

    b.scenario("452", "Sharps from the BMR only; the normalized Yes/No decides 612")
    b.master("452", s1_q13="Dummy 452")
    b.row("s2d_q7", "452", 1, c1="Lancet", c4="Sometimes", c4_n="No")
    b.count("452", "231", 1, "")
    x("452", "612.1", "yn", "N", "normalized No")
    x("452", "612.1", "T", "Sometimes", "")
    x("452", "613.1", "T", "Sometimes", "")
    x("452", "609.1", "SEC", SEC_2D, "")

    b.scenario("461", "13b.1: human-cell rows then RDNA-cell rows; species from the BMR's 2A Q13 when given; "
               "containment (BSC No when harvesting) inverted")
    b.master("461", s1_q13="Dummy 461")
    b.row("s2a1_q14", "461", 2, c1="Human cells", c2="Yes", c3="Mouse")
    b.sfc("461", s2_q2="mice", s2_q2_n="Mouse (Mus musculus)", s3_q6="rats")
    b.srow("s2_q13", "461", 1, c2="HEK293T", c3="iv", c3_n="Intravenous injection", c6="2 weeks")
    b.srow("s2_q13", "461", 2, c2="Jurkat", c3="Intraperitoneal injection", c6="1 week")
    b.srow("s3_q9", "461", 1, c2="CHO-K1", c7="sc", c7_n="Subcutaneous injection", c6="3 days")
    b.grid("s2_q16", "461", 3, c2="Yes", c3="No")
    b.grid("s2_q16", "461", 4, c2="Bleach 10 min", c3="Ethanol")
    b.grid("s2_q16", "461", 5, c3="Harvest done at the bench in the DAC")
    b.count("461", "216", 3, "2 human-cell rows + 1 RDNA-cell row")
    x("461", "404.1", "TS", "HEK293T", "")
    x("461", "405.1", "TS", "HEK293T", "")
    x("461", "406.1", "DD", "Intravenous injection", "normalized route")
    x("461", "827.1", "TS", "Intravenous injection", "")
    x("461", "410.1", "TS", "2 weeks", "")
    x("461", "411.1", "TS", "2 weeks", "")
    x("461", "413.1", "T", "Mouse", "species from the BMR (2A Q13 row 2), not the SFC form")
    x("461", "803.1", "yn", "N", "BSC used for dosing -> 'outside a BSC?' N")
    x("461", "406.2", "DD", "Intraperitoneal injection", "as written")
    x("461", "404.3", "TS", "CHO-K1", "RDNA cells after the human cells")
    x("461", "406.3", "DD", "Subcutaneous injection", "")
    x("461", "410.3", "TS", "3 days", "")
    x("461", "413.3", "T", "Mouse", "")
    x("461", "803.3", "yn", None, "no containment question for RDNA cells")
    x("461", "656.1", "yn", "Y", "13b Activities: BSC for dosing")
    x("461", "451.1", "T", "Bleach 10 min", "")
    x("461", "456.1", "yn", "N", "13b Terminal: no BSC when harvesting")
    x("461", "458.1", "T", "Harvest done at the bench in the DAC", "the justification")
    x("461", "457.1", "T", "Ethanol", "")
    x("461", "66", "yn", "Y", "")
    x("461", "453", "yn", "Y", "harvest answers given")

    b.scenario("462", "13b.1 species from the SFC form when the BMR gives none; the gate set by the SFC form")
    b.master("462", s1_q13="Dummy 462")
    b.sfc("462", s2_q2="mice", s2_q2_n="Mouse")
    b.srow("s2_q13", "462", 1, c2="HeLa")
    x("462", "413.1", "T", "Mouse", "normalized SFC species")
    x("462", "66", "yn", "Y", "stage 1 had nothing; the human-cell form is present")
    b.note("462", "stage 2 gate set by an SFC form", "listed for the team")

    # ======================================================================== 5xx fixed rows + derived
    b.area = "Fixed rows and derived answers"
    b.scenario("501", "2A Q13 animal table, pre-printed rows 1-5: rows 1-3 give 61/66/67 and the species of "
                       "13a.1/13b.1/13c.1; rows 4-5 give 571/68")
    b.master("501", s1_q13="Dummy 501")
    b.row("s2a1_q14", "501", 1, c1="Animals (RDNA)", c2="Yes", c3="Mouse")
    b.row("s2a1_q14", "501", 2, c1="Human cells", c2="No")
    b.row("s2a1_q14", "501", 3, c1="Viral vectors", c2="Y", c2_n="Yes", c3="Rat")
    b.row("s2a1_q14", "501", 4, c1="Transgenic", c2="No")
    b.row("s2a1_q14", "501", 5, c1="Knockout", c2="Yes")
    x("501", "61", "yn", "Y", "row 1")
    x("501", "66", "yn", "N", "row 2")
    x("501", "67", "yn", "Y", "row 3, normalized")
    x("501", "791", "yn", "Y", "row 3 also")
    x("501", "571", "yn", "Y", "row 4 or 5 Yes")
    x("501", "68", "yn", "Y", "")
    x("501", "744", "yn", "N", "constant")
    x("501", "764", "T", "No", "constant")
    x("501", "69", "yn", "N", "not on the team's list")
    b.count("501", "212", 1, "13a.1 entry from row 1's species")
    x("501", "478.1", "T", "Mouse", "")
    b.count("501", "216", 0, "row 2 has no species: no 13b.1 entry")
    b.count("501", "217", 1, "")
    x("501", "423.1", "TS", "Rat", "")

    b.scenario("058", "code 69 (transgenic non-rodent) follows the team's list of forms (021, 058, 112, 134)")
    b.master("058", s1_q13="Dummy 058")
    x("058", "69", "yn", "Y", "form 058 is on the list")

    b.scenario("502", "section done? (77/229/230/231), the 2.7 'not applicable' answer, volume over 10 L, "
                       "the two purpose answers joined (30)")
    b.master("502", s1_q13="Dummy 502", s2b_q1="None", s2d_q1="Human serum", s2a1_q4="Up to 15 L per batch",
             s2a1_q3="Plasmid cloning", s2a1_q13="N/A", s2a1_q9="None planned", s2a1_q1="E. coli cloning")
    b.row("s2c_q3", "502", 1, c1="Cholera toxin", c2="M1", c3="Mouse")
    b.row("s2a1_q7", "502", 1, c1="Plasmid")
    x("502", "77", "yn", "N", "2B Q1 'None' and no 2B rows")
    x("502", "78", "T", "None", "")
    x("502", "229", "yn", "Y", "a 2C Q3 row counts")
    x("502", "230", "yn", "Y", "2D Q1 answered")
    x("502", "231", "yn", "N", "nothing in 2E")
    x("502", "368", "yn", "Y", "15 L >= 10 L")
    x("502", "31", "TS", "Up to 15 L per batch", "")
    x("502", "30", "T", "Plasmid cloning", "2A Q13 'N/A' left out")
    x("502", "59", "TS", "N/A", "")
    x("502", "28", "T", "E. coli cloning", "")
    x("502", "604.1", "yn", "Y", "'None planned' starts with None")

    b.scenario("503", "volume 500 mL -> No; both purpose answers -> joined with ' | '")
    b.master("503", s1_q13="Dummy 503", s2a1_q4="500 mL", s2a1_q3="Cloning", s2a1_q13="Viral packaging",
             s2a1_q9="Bleach")
    b.row("s2a1_q7", "503", 1, c1="Plasmid")
    x("503", "368", "yn", "N", "")
    x("503", "30", "T", "Cloning | Viral packaging", "")
    x("503", "604.1", "yn", "N", "a real 2A Q9 answer")
    b.master("504", s1_q13="Dummy 504", s2a1_q4="10 liters")
    b.master("505", s1_q13="Dummy 505", s2a1_q4="9.5 L")
    b.master("506", s1_q13="Dummy 506", s2a1_q4="large volumes")
    b.master("509", s1_q13="Dummy 509", s2a1_q4="Max vol. less than 1 liter")
    b.scenario("504", "volume exactly 10 liters -> Yes; 9.5 L (505) -> No; no number (506) -> blank; "
                      "'vol. less than 1 liter' (509) -> No (stage 1 crashed on '. l')")
    x("504", "368", "yn", "Y", "")
    x("505", "368", "yn", "N", "")
    x("506", "368", "yn", None, "no number with a unit")
    x("509", "368", "yn", "N", "1 liter")

    b.scenario("507", "section 1: name, email, title")
    b.master("507", s1_q1="Dr. Ada Example", s1_q2="ada@example.edu", s1_q3="Biochemistry", s1_q4="555-0100",
             s1_q13="Example lab studies")
    x("507", "2", "TS", "Dr. Ada Example", "")
    x("507", "3", "TS", "Dr. Ada Example", "")
    x("507", "5", "TS", "ada@example.edu", "")
    x("507", "6", "SD", "Biochemistry", "")
    x("507", "7", "TS", "555-0100", "")
    x("507", "18", "T", "Example lab studies", "")

    b.scenario("508", "section 6 (PI Acknowledgment) stays empty even when 2B Q3 / 2C Q6 are filled")
    b.master("508", s1_q13="Dummy 508")
    for i in range(1, 10):
        b.row("s2b_q3", "508", i, c1=f"practice {i}", c2="Yes", c3="always")
    for i in range(1, 8):
        b.row("s2c_q6", "508", i, c1=f"toxin practice {i}", c2="No", c3="never")
    x("508", "86", None, None, "section 6 is sent empty (27 Oct decision)")
    x("508", "151", None, None, "")

    # ======================================================================== 6xx SFC forms
    b.area = "SFC forms"
    b.scenario("601", "viral vectors, vertebrate: one Vert T2 + one 13c.1 entry per vector; BSC answers inverted; "
                       "13c Activities/Terminal once per form; IACUC entry")
    b.master("601", s1_q13="Dummy 601")
    b.row("s2a1_q14", "601", 3, c1="Viral vectors", c2="Yes", c3="Mouse")
    b.sfc("601", s1_q2="mice", s1_q2_n="Mus musculus", s1_q3="M1900001", s1_q8="Yes",
          s1_q9="Shedding monitored for 72 h", s1_q10="No")
    b.srow("s1_q12", "601", 1, c1="M1900001", c2="AAV9-hSyn-GFP", c4="GFP", c5="Yes", c6="No", c7="Intracranial")
    b.srow("s1_q12", "601", 2, c1="M1900001", c2="AAV-PHP.eB-Cre", c4="Cre", c5="No", c6="Yes, HEK cells",
           c7="Retro-orbital")
    b.grid("s1_q15", "601", 2, c3="DAC")
    b.grid("s1_q15", "601", 3, c2="Yes", c3="No")
    b.grid("s1_q15", "601", 4, c2="Clidox 10 min", c3="70% ethanol")
    b.grid("s1_q15", "601", 5, c3="Perfusion on a downdraft table")
    b.count("601", "232", 2, "one Vert T2 entry per vector")
    b.count("601", "233", 0, "not invertebrate")
    x("601", "747.1", "TS", "Mus musculus", "normalized SFC species")
    x("601", "753.1", "yn", "N", "column 6 'No'")
    x("601", "753.1", "TS", "No", "column 6 as written")
    x("601", "753.2", "yn", None, "'Yes, HEK cells' is not a plain Yes")
    x("601", "753.2", "TS", "Yes, HEK cells", "")
    x("601", "755.2", "T", "Cre", "")
    x("601", "756.1", "yn", "N", "S1 shedding 'No'")
    x("601", "758.2", "TS", "M1900001", "")
    x("601", "759.1", "yn", "Y", "no BSC when harvesting -> 'outside a BSC?' Y")
    x("601", "760.1", "T", "Perfusion on a downdraft table", "")
    b.count("601", "217", 2, "one 13c.1 entry per vector")
    x("601", "415.2", "TS", "M1900001", "")
    x("601", "416.2", "TS", "AAV-PHP.eB-Cre", "")
    x("601", "419.1", "T", "GFP", "")
    x("601", "420.1", "yn", "Y", "")
    x("601", "420.2", "yn", "N", "")
    x("601", "422.2", "DD", "Retro-orbital", "")
    x("601", "423.1", "TS", "Mouse", "species from the BMR")
    x("601", "423.2", "TS", "Mouse", "")
    x("601", "238.1", "yn", "N", "")
    x("601", "792.1", "yn", "N", "BSC used for dosing -> 'outside a BSC?' N")
    x("601", "793.1", "T", None, "")
    x("601", "663.1", "yn", "Y", "13c Activities: BSC for dosing")
    x("601", "470.1", "T", "Clidox 10 min", "")
    x("601", "475.1", "yn", "N", "13c Terminal: no BSC")
    x("601", "477.1", "T", "Perfusion on a downdraft table", "")
    x("601", "476.1", "T", "70% ethanol", "")
    x("601", "474.1", "TS", "DAC", "")
    x("601", "67", "yn", "Y", "")
    x("601", "790", "yn", "Y", "")
    x("601", "237", "yn", "Y", "S1 Q? (s1_q8) Yes")
    x("601", "237", "T", "Shedding monitored for 72 h", "")
    x("601", "472", "yn", "Y", "harvest answers given")
    x("601", "573", "yn", "Y", "")
    b.count("601", "234", 1, "")
    x("601", "787.1", "TS", "M1900001", "")
    x("601", "799.1", "TS", TITLE["S1"], "")

    b.scenario("602", "viral vectors, invertebrate species -> Invert T2, not Vert T2")
    b.master("602", s1_q13="Dummy 602")
    b.sfc("602", s1_q2="Drosophila melanogaster", s1_q3="N/A")
    b.srow("s1_q12", "602", 1, c2="UAS-GFP", c4="GFP")
    b.count("602", "233", 1, "")
    b.count("602", "232", 0, "")
    x("602", "770.1", "TS", "Drosophila melanogaster", "")
    x("602", "779.1", "TS", "GFP", "")
    x("602", "423.1", "TS", "Drosophila melanogaster", "no BMR species: the SFC species")
    b.count("602", "234", 0, "IACUC 'N/A': no entry")

    b.scenario("603", "a BSC answer that differs by room: 'outside a BSC?' blank, the lab's words sent")
    b.master("603", s1_q13="Dummy 603")
    b.sfc("603", s1_q3="M1900003")
    b.srow("s1_q12", "603", 1, c2="LV-shRNA")
    b.grid("s1_q15", "603", 3, c2="Yes for 7144A; No for 7100B", c3="Yes")
    x("603", "792.1", "yn", None, "mixed answer")
    x("603", "793.1", "T", "Yes for 7144A; No for 7100B", "")
    x("603", "759.1", "yn", None, "")
    x("603", "760.1", "T", "Yes for 7144A; No for 7100B", "")
    x("603", "663.1", "yn", None, "")
    x("603", "471.1", "T", "Yes for 7144A; No for 7100B", "")
    x("603", "475.1", "yn", "Y", "harvest: Yes")

    b.scenario("604", "the containment column's normalized Yes/No decides")
    b.master("604", s1_q13="Dummy 604")
    b.sfc("604", s1_q3="M1900004")
    b.srow("s1_q12", "604", 1, c2="AAV-Cre")
    b.grid("s1_q15", "604", 3, c2="We always use the hood", c2_n="Yes")
    x("604", "792.1", "yn", "N", "normalized Yes -> 'outside a BSC?' N")
    x("604", "663.1", "yn", "Y", "")

    b.scenario("605", "transgenic rodents -> Vert T1; IACUC entry for S5 only (S1's is N/A, counted); gene drive "
                       "from the BMR (2025 S1 Q4 = export s1_q16)")
    b.master("605", s1_q13="Dummy 605", s1_q16="No")
    b.sfc("605", s1_q3="N/A", s5_q3="M2000001")
    b.srow("s1_q12", "605", 1, c2="AAV1")
    b.srow("s5_q5", "605", 1, c1="C57BL/6J-Tg(Thy1-GCaMP6s)", c2="mouse", c2_n="Mouse", c3="GCaMP6s", c4="Jackson",
           c5="MRB III vivarium", c5_n="VGER", c6="breeding")
    b.count("605", "224", 1, "")
    x("605", "480.1", "TS", "C57BL/6J-Tg(Thy1-GCaMP6s)", "")
    x("605", "481.1", "TS", "Mouse", "normalized")
    x("605", "482.1", "TS", "GCaMP6s", "")
    x("605", "483.1", "TS", "Jackson", "")
    x("605", "484.1", "TS", "VGER", "normalized facility")
    x("605", "485.1", "T", "breeding", "")
    x("605", "486.1", "TS", "M2000001", "")
    x("605", "642.1", "yn", "N", "gene drive No")
    b.count("605", "234", 1, "S1 'N/A' skipped")
    x("605", "787.1", "TS", "M2000001", "")
    x("605", "799.1", "TS", TITLE["S5"], "")
    x("605", "571", "yn", "Y", "transgenic-rodent form present")
    x("605", "68", "yn", "Y", "")
    b.note("605", "stage 2 gate set by an SFC form", "")

    b.scenario("606", "transgenic non-rodents: a vertebrate -> Vert T3, an invertebrate -> Invert T1 + T3; 2G gates; "
                       "gene drive normalized")
    b.master("606", s1_q13="Dummy 606", s1_q16="Yes, CRISPR gene drive in flies", s1_q16_n="Yes")
    b.sfc("606", s6_q3="M2100001")
    b.srow("s6_q5", "606", 1, c1="Tg(kdrl:GFP)", c2="zebrafish", c2_n="Zebrafish", c3="kdrl:GFP", c4="ZIRC",
           c5="Aquatics facility", c6="imaging")
    b.srow("s6_q5", "606", 2, c1="w1118; UAS-Cas9", c2="Drosophila melanogaster", c3="Cas9", c4="Bloomington",
           c5="Fly room", c6="crosses")
    b.count("606", "220", 1, "")
    x("606", "428.1", "TS", "Tg(kdrl:GFP)", "")
    x("606", "429.1", "TS", "Zebrafish", "")
    x("606", "430.1", "TS", "kdrl:GFP", "")
    x("606", "431.1", "TS", "Aquatics facility", "")
    x("606", "432.1", "T", "imaging", "")
    x("606", "433.1", "TS", "M2100001", "")
    x("606", "641.1", "yn", "Y", "normalized gene-drive Yes")
    b.count("606", "225", 1, "")
    x("606", "489.1", "TS", "w1118; UAS-Cas9", "")
    x("606", "490.1", "TS", "Drosophila melanogaster", "")
    x("606", "492.1", "TS", "Bloomington", "")
    x("606", "494.1", "TS", "crosses", "")
    x("606", "495.1", "TS", "M2100001", "")
    x("606", "646.1", "yn", "Y", "")
    b.count("606", "221", 1, "")
    x("606", "434.1", "TS", "w1118; UAS-Cas9", "")
    x("606", "436.1", "TS", "Cas9", "")
    x("606", "439.1", "T", "crosses", "")
    x("606", "702.1", "TS", "Fly room", "")
    x("606", "437.1", "yn", "Y", "")
    x("606", "440.1", "TS", "M2100001", "")
    x("606", "767.1", "yn", "Y", "")
    x("606", "572", "yn", "Y", "2G: the non-rodent form is filled")
    x("606", "424", "yn", "Y", "")
    x("606", "425", "yn", "Y", "")
    x("606", "768", "yn", "N", "")
    x("606", "799.1", "TS", TITLE["S6"], "")

    b.scenario("607", "toxin SOP: 13d entries once per form; a fume hood -> 'outside a hood?' N; section 4 filled")
    b.master("607", s1_q13="Dummy 607")
    b.sfc("607", s4_q4="TTX", s4_q4_n="Tetrodotoxin (TTX)", s4_q7="M2200001", s4_q14="Trained lab staff",
          s4_q17="Locked cabinet", s4_q20="Chemical fume hood", s4_q22="10% bleach 30 min",
          s4_q23="Lab coat, double gloves")
    x("607", "893.1", "SD", "Tetrodotoxin (TTX)", "normalized toxin name")
    x("607", "903.1", "yn", "N", "a hood is named")
    x("607", "914.1", "SD", "Tetrodotoxin (TTX)", "")
    x("607", "917.1", "yn", "Y", "")
    x("607", "921.1", "T", "10% bleach 30 min", "")
    x("607", "927.1", "TS", "Trained lab staff", "")
    x("607", "934.1", "T", "10% bleach 30 min", "")
    x("607", "892", "yn", "Y", "")
    x("607", "911", "T", "Locked cabinet", "")
    x("607", "595", "yn", "Y", "section 4A: a toxin SOP exists")
    x("607", "505", "CL", "Biological Toxins", "")
    x("607", "679", "T", "10% bleach 30 min", "")
    x("607", "537", "CL", "Biological Toxins", "")
    x("607", "669", "T", "Lab coat, double gloves", "")
    x("607", "787.1", "TS", "M2200001", "")
    x("607", "799.1", "TS", TITLE["S4"], "")
    b.count("607", "231", 0, "no sharps")

    b.scenario("608", "toxin SOP with no hood ('N/A'): 'outside a hood?' left blank")
    b.master("608", s1_q13="Dummy 608")
    b.sfc("608", s4_q4="Ricin", s4_q20="N/A")
    x("608", "903.1", "yn", None, "")
    x("608", "917.1", "yn", None, "")
    x("608", "893.1", "SD", "Ricin", "")
    x("608", "595", "yn", "Y", "")

    b.scenario("609", "human cells: 'transgenic mice with human gene inserts?' Yes -> a 13a.1 entry (710) with the "
                       "BMR species")
    b.master("609", s1_q13="Dummy 609")
    b.row("s2a1_q14", "609", 1, c1="Animals (RDNA)", c2="Yes", c3="Mouse")
    b.sfc("609", s2_q9="Yes")
    b.srow("s2_q13", "609", 1, c2="HeLa")
    b.count("609", "212", 1, "")
    x("609", "710.1", "yn", "Y", "")
    x("609", "478.1", "T", "Mouse", "")
    b.master("610", s1_q13="Dummy 610")
    b.row("s2a1_q14", "610", 1, c1="Animals (RDNA)", c2="Yes", c3="Rat")
    b.sfc("610", s2_q9="Possibly", s2_q9_n="No")
    b.srow("s2_q13", "610", 1, c2="HeLa")
    b.scenario("610", "the same question normalized to No: no 710; the BMR's 13a.1 species entry stays")
    x("610", "710.1", "yn", None, "")
    x("610", "478.1", "T", "Rat", "")

    b.scenario("611", "the SFC form beats the BMR: 2A Q13 row 3 'No' but a viral-vector form is present -> 67 Y")
    b.master("611", s1_q13="Dummy 611")
    b.row("s2a1_q14", "611", 3, c1="Viral vectors", c2="No")
    b.sfc("611", s1_q3="M1900011")
    b.srow("s1_q12", "611", 1, c2="AAV-DIO")
    x("611", "67", "yn", "Y", "")
    x("611", "573", "yn", "Y", "")
    b.note("611", "stage 2 gate set by an SFC form", "listed for the team")

    b.scenario("612", "573 ('any of these?') No when all four gates are No; blank when one is unknown (613)")
    b.master("612", s1_q13="Dummy 612")
    for i in (1, 2, 3):
        b.row("s2a1_q14", "612", i, c1=f"row {i}", c2="No")
    b.master("613", s1_q13="Dummy 613")
    for i in (1, 2):
        b.row("s2a1_q14", "613", i, c1=f"row {i}", c2="No")
    x("612", "573", "yn", "N", "61, 66, 67, 892 all No")
    x("613", "573", "yn", None, "67 unknown")
    x("613", "790", "yn", "N", "no viral-vector form")
    x("613", "892", "yn", "N", "no toxin form")
    x("613", "572", "yn", "N", "no non-rodent form")

    # ======================================================================== 7xx rooms and storage
    b.area = "Rooms and storage"
    b.scenario("701", "rooms from the Locations sheet: a cell naming two rooms -> two entries; the same room in two "
                       "rows -> one entry; storage merged into its room; a storage-only room -> its own entry; "
                       "device-type gates; equipment checklists on every room")
    b.master("701", s1_q13="Dummy 701", s3_q3="Yes", s3_q6="No")
    b.row("s3_q1", "701", 1, c1="MRB IV 9415 & 9420", c2="Assigned only to PI", c3="Tissue culture", c4="BSL-2")
    b.row("s3_q1", "701", 2, c1="Light Hall 512", c2="Shared with Dr. Smith", c3="Microscopy")
    b.row("s3_q1", "701", 3, c1="9415", c2="Assigned to PI only", c3="Freezer room")
    b.row("s3_q2", "701", 1, c1="-80 freezer", c1_n="Freezers", c2="9415", c3="Yes", c5="cell lines", c6="Yes")
    b.row("s3_q2", "701", 2, c1="LN2 dewar", c1_n="Dewars", c2="MRB IV 9416", c3="No", c6="N")
    b.row("s3_q2", "701", 3, c1="Fridge + freezer combo", c1_n="Freezers, Refrigerators", c2="9415", c3="Y",
          c5="media", c6="Yes")
    b.loc("701", "s3_q1", 1, "269", "9415")
    b.loc("701", "s3_q1", 1, "269", "9420")
    b.loc("701", "s3_q1", 2, "123", "512")
    b.loc("701", "s3_q1", 3, "269", "9415")
    b.loc("701", "s3_q2", 1, "269", "9415")
    b.loc("701", "s3_q2", 2, "269", "9416")
    b.loc("701", "s3_q2", 3, "269", "9415")
    b.risks("701", sharps=("Yes", "Trained by the PI"), grinding=("Yes", None), plating=("No", None),
            shaking=("No", None), sonicating=("Yes", None), centrifugation=("Yes", None))
    b.count("701", "209", 4, "9415, 9420, 512, then the storage-only 9416")
    x("701", "587.1", "LOC", "269:9415", "")
    x("701", "587.2", "LOC", "269:9420", "")
    x("701", "587.3", "LOC", "123:512", "")
    x("701", "587.4", "LOC", "269:9416", "")
    x("701", "328.1", "DD", "Assigned to PI Only", "both rows for 9415 say assigned")
    x("701", "328.2", "DD", "Assigned to PI Only", "9420 shares row 1's answer")
    x("701", "328.3", "DD", "Shared", "")
    x("701", "328.4", "DD", None, "storage only: no space question answered")
    x("701", "831.1", "TS", "Tissue culture\nFreezer room", "both rows' words")
    x("701", "822.1", "T", "BSL-2", "")
    x("701", "822.2", "T", "BSL-2", "")
    x("701", "337.1", "yn", "Y", "devices in 9415")
    x("701", "343.1", "yn", "Y", "Freezers")
    x("701", "360.1", "yn", "Y", "Refrigerators (second device)")
    x("701", "344.1", "yn", "N", "")
    x("701", "356.1", "yn", "N", "")
    x("701", "364.1", "yn", "N", "every device typed")
    x("701", "834.1", "T", "-80 freezer | cell lines\nFridge + freezer combo | media", "")
    x("701", "835.1", "T", "-80 freezer: Yes\nFridge + freezer combo: Yes", "inventory, one line per device")
    x("701", "836.1", "T", "-80 freezer: Yes\nFridge + freezer combo: Yes", "")
    x("701", "345.1", "yn", "Y", "every device locked")
    x("701", "346.1", "yn", "Y", "")
    x("701", "337.2", "yn", "N", "9420 has no device")
    x("701", "343.2", "yn", None, "no device: no gates")
    x("701", "337.4", "yn", "Y", "")
    x("701", "356.4", "yn", "Y", "Dewars")
    x("701", "343.4", "yn", "N", "")
    x("701", "345.4", "yn", "N", "not locked")
    x("701", "346.4", "yn", "N", "'N'")
    x("701", "834.4", "T", "LN2 dewar", "")
    x("701", "835.4", "T", "No", "one device: just the answer")
    for k in (1, 2, 3, 4):
        x("701", f"367.{k}", "DD", "Long Term", "S3 Q3 Yes, on every room")
        x("701", f"717.{k}", "CL", "Sonicator\nHomogenizer\nVortex", "grinding + sonicating, in On Site's order")
        x("701", f"718.{k}", "CL", "Cryostat", "sharps Yes")
        x("701", f"820.{k}", "T", "Trained by the PI", "")
        x("701", f"331.{k}", "CL", None, "plating No: no BSC")
    x("701", "223", "yn", "N", "")
    x("701", "626", "yn", "Y", "2B Q5 sharps row (stage 1, section 2B)")
    b.note("701", "centrifugation = Yes", "listed: On Site has no centrifuge option")

    b.scenario("702", "rooms with no On Site building: the lab's entry as written, listed for the team; a corridor "
                       "named two ways is one place")
    b.master("702", s1_q13="Dummy 702")
    b.row("s3_q1", "702", 1, c1="Wilson Hall 014")
    b.row("s3_q1", "702", 2, c1="Off-site warehouse")
    b.row("s3_q1", "702", 3, c1="Medical Center North B1302")
    b.row("s3_q1", "702", 4, c1="3rd floor lab corridor, MRB III")
    b.row("s3_q2", "702", 1, c1="Shared freezer", c1_n="Freezers", c2="3 rd Floor Lab Cooridor")
    b.loc("702", "s3_q1", 1, "", "")
    b.loc("702", "s3_q1", 3, "", "B1302")
    b.loc("702", "s3_q1", 4, "23C", "3rd Floor Lab Corridor")
    b.loc("702", "s3_q2", 1, "23C", "3 rd Floor Lab Cooridor")
    b.count("702", "209", 4, "corridor merged with the storage row")
    x("702", "587.1", "LOC", "Wilson Hall 014", "Locations row with neither code nor room")
    x("702", "587.2", "LOC", "Off-site warehouse", "no Locations row at all")
    x("702", "587.3", "LOC", "Medical Center North B1302", "a room but no code: the lab's entry, not the room")
    x("702", "587.4", "LOC", "23C:3rd Floor Lab Corridor", "a building + a place name")
    x("702", "343.4", "yn", "Y", "the corridor freezer lands on the corridor entry")
    b.team("702", "Wilson Hall 014", "")
    b.team("702", "Off-site warehouse", "")
    b.team("702", "Medical Center North B1302", "")
    b.team("702", "23C:3rd Floor Lab Corridor", "no room number: checked by the team")

    b.scenario("703", "the same room written in different case in Q1 and Q2 is one room; a storage cell naming two "
                       "rooms puts the device in both")
    b.master("703", s1_q13="Dummy 703")
    b.row("s3_q1", "703", 1, c1="MCN II V3275")
    b.row("s3_q1", "703", 2, c1="MCN II V3276")
    b.row("s3_q2", "703", 1, c1="Cold room", c1_n="Cold Rooms", c2="v3275")
    b.row("s3_q2", "703", 2, c1="Freezer", c1_n="Freezers", c2="V3275/V3276")
    b.loc("703", "s3_q1", 1, "23D", "V3275")
    b.loc("703", "s3_q1", 2, "23D", "V3276")
    b.loc("703", "s3_q2", 1, "23D", "v3275")
    b.loc("703", "s3_q2", 2, "23D", "V3275")
    b.loc("703", "s3_q2", 2, "23D", "V3276")
    b.count("703", "209", 2, "")
    x("703", "344.1", "yn", "Y", "cold room in V3275")
    x("703", "343.1", "yn", "Y", "freezer in both rooms")
    x("703", "343.2", "yn", "Y", "")
    x("703", "344.2", "yn", "N", "")

    b.scenario("704", "space answers: the option from column 3, the normalized option, unrecognized words, two "
                       "different answers for one room")
    b.master("704", s1_q13="Dummy 704")
    b.row("s3_q1", "704", 1, c1="Room 1001", c2="Yes", c3="Assigned to PI")
    b.row("s3_q1", "704", 2, c1="Room 1002", c2="Shared", c2_n="Assigned to PI Only")
    b.row("s3_q1", "704", 3, c1="Room 1003", c2="Lab bench")
    b.row("s3_q1", "704", 4, c1="Room 1004", c2="Shared")
    b.row("s3_q1", "704", 5, c1="Room 1004 again", c2="PI only")
    for ri, room in ((1, "1001"), (2, "1002"), (3, "1003"), (4, "1004"), (5, "1004")):
        b.loc("704", "s3_q1", ri, "215", room)
    b.count("704", "209", 4, "")
    x("704", "328.1", "DD", "Assigned to PI Only", "the answer was in column 3")
    x("704", "328.2", "DD", "Assigned to PI Only", "the normalized option beats 'Shared'")
    x("704", "328.3", "DD", None, "'Lab bench' is no option ...")
    x("704", "831.3", "TS", "Lab bench", "... the words go to 831")
    x("704", "328.4", "DD", None, "Shared and PI-only for the same room: blank")
    b.note("704", "room with two space answers", "listed")
    b.note("704", "space assignment not", "listed")

    b.scenario("705", "devices: untyped device -> 'Other' gate with its name; 345 N when one device is unlocked; "
                       "346 ignores a blank; the normalized lock answer decides")
    b.master("705", s1_q13="Dummy 705")
    b.row("s3_q1", "705", 1, c1="ESB 4120")
    b.row("s3_q2", "705", 1, c1="Incubator", c2="ESB 4120", c3="Locked when unattended", c3_n="Yes", c6="Yes")
    b.row("s3_q2", "705", 2, c1="Walk-in", c1_n="Cold Rooms", c2="ESB 4120", c3="No")
    b.loc("705", "s3_q1", 1, "299", "4120")
    b.loc("705", "s3_q2", 1, "299", "4120")
    b.loc("705", "s3_q2", 2, "299", "4120")
    x("705", "364.1", "yn", "Y", "an untyped device")
    x("705", "364.1", "TS", "Incubator", "its name")
    x("705", "344.1", "yn", "Y", "")
    x("705", "343.1", "yn", "N", "")
    x("705", "345.1", "yn", "N", "Yes + No -> N")
    x("705", "346.1", "yn", "Y", "Yes + blank -> Y")
    x("705", "835.1", "T", "Incubator: Yes", "only the device with an answer")

    b.scenario("706", "shipping 'Not planned' -> N (listed); long-term answer unclear -> 367 blank (listed); the "
                       "shipping and long-term descriptions sent")
    b.master("706", s1_q13="Dummy 706", s3_q6="Not planned", s3_q3="Maybe later", s3_q4="Old viral stocks",
             s3_q7="Frozen DNA to Emory, monthly")
    b.row("s3_q1", "706", 1, c1="PRB 220")
    b.row("s3_q1", "706", 2, c1="PRB 222")
    b.loc("706", "s3_q1", 1, "215", "220")
    b.loc("706", "s3_q1", 2, "215", "222")
    x("706", "223", "yn", "N", "")
    x("706", "332", "T", "Frozen DNA to Emory, monthly", "S3 Q5.a -> 332 'Materials to be shipped'")
    x("706", "367.1", "DD", None, "")
    x("706", "840.1", "T", "Old viral stocks", "S3 Q3.a on every room, like 367")
    x("706", "840.2", "T", "Old viral stocks", "")
    b.note("706", "shipping 'Not planned' sent as N", "")
    b.note("706", "long-term answer not Yes/No", "")

    b.scenario("707", "shipping 'Yes, occasionally' -> Y; long-term normalized No -> Short Term")
    b.master("707", s1_q13="Dummy 707", s3_q6="Yes, occasionally", s3_q3="Not really", s3_q3_n="No")
    b.row("s3_q1", "707", 1, c1="RRB 101")
    b.loc("707", "s3_q1", 1, "200", "101")
    x("707", "223", "yn", "Y", "")
    x("707", "367.1", "DD", "Short Term", "")
    x("707", "587.1", "LOC", "200:101", "")

    b.scenario("708", "a room cell left blank in a filled row: entry without a location, other answers kept")
    b.master("708", s1_q13="Dummy 708")
    b.row("s3_q1", "708", 1, c2="Shared", c3="Behavior testing")
    x("708", "587.1", "LOC", None, "nothing written")
    x("708", "328.1", "DD", "Shared", "")

    b.scenario("709", "one cell, three kinds of place (each room judged on its own): a room number -> 'Code:Room'; "
                       "a place name -> 'Code:<name>', listed; no building code -> the lab's entry, listed")
    b.master("709", s1_q13="Dummy 709")
    b.row("s3_q1", "709", 1, c1="MRB IV 9415, Freezer farm (MRB III) and MCN B1302", c2="Shared")
    b.loc("709", "s3_q1", 1, "269", "9415")
    b.loc("709", "s3_q1", 1, "23C", "Freezer farm")
    b.loc("709", "s3_q1", 1, "", "B1302")
    b.count("709", "209", 3, "")
    x("709", "587.1", "LOC", "269:9415", "the room keeps its code although another place in the cell has none")
    x("709", "587.2", "LOC", "23C:Freezer farm", "")
    x("709", "587.3", "LOC", "MRB IV 9415, Freezer farm (MRB III) and MCN B1302", "no code: the lab's entry")
    x("709", "328.3", "DD", "Shared", "every place of the cell gets the row's answers")
    b.team("709", "23C:Freezer farm", "a place name is checked by the team")
    b.team("709", "MRB IV 9415, Freezer farm (MRB III) and MCN B1302", "")

    b.scenario("710", "rows holding only their form and row number are no rows (rooms, storage, SFC tables); SFC rows "
                       "written out of order are taken in row order")
    b.master("710", s1_q13="Dummy 710")
    b.row("s3_q1", "710", 1, c1="PRB 300")
    b.row("s3_q1", "710", 2)
    b.row("s3_q2", "710", 1)
    b.loc("710", "s3_q1", 1, "215", "300")
    b.sfc("710", s5_q3="M2300001", s1_q3="M2300002")
    b.srow("s5_q5", "710", 1)
    b.srow("s5_q5", "710", 2, c1="Rag1-KO", c2="Mouse")
    b.srow("s1_q12", "710", 2, c2="Second vector")
    b.srow("s1_q12", "710", 1, c2="First vector")
    b.count("710", "209", 1, "the empty room row is no room")
    x("710", "337.1", "yn", "N", "the empty storage row is no device")
    b.count("710", "224", 1, "the empty transgenic row is no entry")
    x("710", "480.1", "TS", "Rag1-KO", "")
    x("710", "416.1", "TS", "First vector", "row 1 first, although written second")
    x("710", "416.2", "TS", "Second vector", "")

    b.scenario("711", "a cell holding only spaces is empty: a space in a yellow column does not hide the original; "
                       "a row of spaces is no room")
    b.master("711", s1_q13="Dummy 711", s3_q6="No", s3_q6_n="  ")
    b.row("s3_q1", "711", 1, c1="FEL 210")
    b.row("s3_q1", "711", 2, c1="  ", c2=" ", c3="\t")
    b.row("s3_q2", "711", 1, c1="Freezer", c1_n="Freezers", c2="FEL 210", c6="Yes", c6_n=" ")
    b.loc("711", "s3_q1", 1, "186", "210")
    b.loc("711", "s3_q2", 1, "186", "210")
    b.risks("711", sharps=("Yes", None))
    next(d for d in b.B["s2b_q6"] if d["bmr_number"] == "711" and d["row_index"] == 1)["c2" + N] = " "
    b.count("711", "209", 1, "the row of spaces is no room")
    x("711", "223", "yn", "N", "the original 'No' is used")
    x("711", "835.1", "T", "Yes", "")
    x("711", "718.1", "CL", "Cryostat", "sharps 'Yes' is used")

    # ======================================================================== 9xx text, numbers, forms
    b.area = "Text, numbers and forms"
    b.scenario("901", "the lab's text kept: a leading '=', HTML tags, Greek letters, line breaks; runs of spaces "
                       "collapsed (stage 1); numbers as numbers or as text")
    b.master("901", s1_q13="=SUM(A1:A2) is a title,   not a formula", s2a1_q1="Uses β-gal and µL volumes at 37 °C")
    b.row("s2a1_q5", "901", 1, c1="<i>Escherichia coli</i> lacZ", c2="Y", c3="line 1\nline 2")
    b.row("s2b_q2", "901", 1, c1="Agent N")
    b.row("s2b_q5", "901", 1, c1="Agent N", c3=12)
    b.row("s2b_q2", "901", 2, c1="Agent M")
    b.row("s2b_q5", "901", 2, c1="Agent M", c3="12 flasks")
    x("901", "18", "T", "=SUM(A1:A2) is a title, not a formula", "a leading '=' stays text")
    x("901", "28", "T", "Uses β-gal and µL volumes at 37 °C", "")
    x("901", "34.1", "TS", "<i>Escherichia coli</i> lacZ", "HTML tags kept, as in stage 1")
    x("901", "36.1", "TS", "line 1\nline 2", "line breaks kept")
    x("901", "106.1", "NUM", 12, "a number")
    x("901", "106.2", "NUM", None, "'12 flasks' is not a number ...")
    x("901", "106.2", "T", "12 flasks", "... so it goes to Text")

    b.scenario("902", "a form with nothing but its number: every section present, nothing filled but constants")
    b.master("902")
    x("902", "744", "yn", "N", "constants are always sent")
    x("902", "77", "yn", "N", "")
    x("902", "587", "LOC", None, "no rooms: Location Combined once, bare")

    b.scenario("960", "an SFC form whose BMR is not in this batch is left out and listed")
    b.sfc("960", s1_q2="mouse", s1_q3="M1999999")
    b.srow("s1_q12", "960", 1, c2="AAV")
    b.E.append({"kind": "left-out", "form": "960", "why": "SFC without its BMR"})


def build(folder=None):
    b = Batch()
    scenarios(b)
    if folder is None:
        return None, None, b.E, b.scen, b
    bmr, sfc = helpers.write_inputs(folder, b.B, b.S)
    return bmr, sfc, b.E, b.scen, b


def check(res, E):
    """failures: an expectation not met, or a rule every form must follow"""
    return check_expectations(res, E) + helpers.structure_problems(res.rows)


def check_expectations(res, E):
    """failures: the written-down expectations not met"""
    H = helpers.H
    fails = []
    ix = helpers.by_code(res.rows)
    for e in E:
        k, f = e["kind"], e["form"]
        if k == "value":
            r = ix.get((f, e["code"]))
            if r is None:
                fails.append(f"{f} {e['code']}: row missing ({e['why']})")
                continue
            got = r[H.index(e["col"])] if e["col"] else next((v for v in r[4:] if v not in (None, "")), None)
            if got != e["value"]:
                fails.append(f"{f} {e['code']} {e['col'] or 'any column'}: got {got!r}, expected {e['value']!r} ({e['why']})")
        elif k == "count":
            n = len(helpers.entries(res.rows, f, e["sec"]))
            if n != e["value"]:
                fails.append(f"{f} section {e['sec']}: {n} entries, expected {e['value']} ({e['why']})")
        elif k == "note":
            if not any(e["topic"] in t and f in d for t, d in res.notes):
                fails.append(f"{f}: no report note '{e['topic']}' ({e['why']})")
        elif k == "team":
            if not any(r[0] == f and r[3] == e["value"] for r in res.team_locations):
                fails.append(f"{f}: '{e['value']}' not in 'Locations for the team' ({e['why']})")
        elif k == "left-out":
            if not any("left out" in t and f in d for t, d in res.notes):
                fails.append(f"{f}: not reported as left out")
            if any(r[0] == f for r in res.rows):
                fails.append(f"{f}: should not be in the import")
    return fails


def mutants(E):
    """each expectation made wrong, one at a time (to prove every check can fail)"""
    for e in E:
        bad = dict(e)
        if e["kind"] == "value":
            bad["value"] = "WRONG"
        elif e["kind"] == "count":
            bad["value"] = e["value"] + 1
        elif e["kind"] in ("note", "team"):
            bad["form"] = "999"
        elif e["kind"] == "left-out":
            bad["form"] = "101"
        yield e, bad


def write_catalog(scen, E, path):
    by = {}
    for e in E:
        by.setdefault(e["form"], []).append(e)
    lines = ["# Dummy data: what each invented form tests", "",
             "Made by `build_dummy.py`. Every value below was written down by hand from the mapping rules "
             "before the mapper was run; `run_full_test.py` (section 9) and `pytest` check that the mapper "
             "produces exactly these. Column names are the On Site import's.", "",
             f"{len({f for f, _, _ in scen})} forms, {len(E)} checks, plus the layout rules every form must "
             "follow (all sections in On Site's ask order, entries numbered 1..n, Yes/No only Y or N, "
             "sections 5B and 6 empty, checklist answers from On Site's options).", ""]
    area = None
    for form, ar, title in scen:
        if ar != area:
            lines += [f"## {ar}", ""]
            area = ar
        lines.append(f"**{form}**: {title}")
        lines.append("")
        rows = by.get(form, [])
        if rows:
            lines += ["| Code | Column | Expected | Why |", "|---|---|---|---|"]
            for e in rows:
                if e["kind"] == "value":
                    v = "(empty)" if e["value"] is None else str(e["value"]).replace("\n", " ⏎ ").replace("|", "/")
                    lines.append(f"| {e['code']} | {e['col'] or 'any'} | {v} | {e['why']} |")
                elif e["kind"] == "count":
                    lines.append(f"| section {e['sec']} | entries | {e['value']} | {e['why']} |")
                elif e["kind"] == "note":
                    lines.append(f"| report | Notes | mentions this form: '{e['topic']}' | {e['why']} |")
                elif e["kind"] == "team":
                    lines.append(f"| report | Locations for the team | {e['value']} | {e['why']} |")
                elif e["kind"] == "left-out":
                    lines.append(f"| report | Notes | left out, not in the import | {e['why']} |")
            lines.append("")
    Path(path).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    bmr, sfc, E, scen, _ = build(HERE)
    (HERE / "expected.json").write_text(json.dumps(E, indent=1, ensure_ascii=False))
    write_catalog(scen, E, HERE / "SCENARIOS.md")
    print(f"wrote {bmr.name}, {sfc.name}, expected.json ({len(E)} checks), SCENARIOS.md")
