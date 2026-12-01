"""Stage 2: On Site sections 2F, 2G and 3 (in vivo), from the SFC workbook plus stage 1's BMR answers.

A port of scripts/build_onsite_stage2.py, which On Site accepted. Same rules; the inputs change:
  * stage 1's rows come from the mapper's stage 1, not from the sent file;
  * the SFC values are people's normalized values where given (else the original), which is what
    stage 2 read from SFC_normalized.xlsx;
  * which SFC forms a lab filled in is worked out from the data (any answer, any table row; the
    pre-printed labels of the two containment grids do not count), replacing the team's 8 gate
    columns (identical on all 46 forms);
  * gene drive (printed 2025 S1 Q4) comes from the BMR workbook, export column s1_q16 (its
    normalized value, else as written), not from a database lookup. (The database calls it
    master_2025.s1_q4; the export numbers every field, so s1_q4 there is the PI's phone.)

See the original for the agreed rules (one entry per SFC table row, species from stage 1, IACUC one
entry per form, Sharps_ALL keeps the BMR entries first, BSC answers inverted, ...).
"""
from __future__ import annotations

import collections
import re

from . import refdata, spec
from .spec import TWIN_SUFFIX

S2_SECTIONS = list(spec.STAGE2_SECTIONS)
NON_GROUP = {"218", "219", "211"}
TYPE_COL = {"Yes/No": "yes_no", "Text": "Text", "Text (short)": "Text_Short",
            "Checklist": "Checklist", "Custom Dropdown": "custom_ddl",
            "System Dropdown": "dropdown_description", "Date": "Date"}
DEFERRED = {"User Defined Locations", "User Defined Workers"}
FORM_TITLE = {
    "S1": "Biological Materials & Practices Record: Viral Vectors Administered to Animals",
    "S2": "Biological Materials & Practices Record: Human Modified & Unmodified Cells "
          "Administered to Animals",
    "S3": "Best Practices for the Administration of Recombinant DNA-modified Cells "
          "(Other Than Human or Nonhuman Primate-derived)",
    "S4": "Biological Toxin Laboratory Standard Operating Procedure",
    "S5": "Transgenic Rodent Registration Form",
    "S6": "Transgenic Animal (Non-Rodent) Registration Form",
    "S7": "Animal Biosafety Level 2 (ABSL-2) Study Activity Summary",
}
IACUC_COL = {"S1": "s1_q3", "S2": "s2_q3", "S3": "s3_q3", "S4": "s4_q7", "S5": "s5_q3",
             "S6": "s6_q3", "S7": "s7_q1"}
NOTHING = re.compile(r"^(n/?a|na|none|-+|—|not applicable)\.?$", re.I)
INVERTEBRATE = re.compile(
    r"drosophila|fruit ?fl|\bfl(y|ies)\b|elegans|nematode|\bworms?\b|honey ?bee|\bbees?\b|"
    r"mosquito|planari|daphnia|urchin|ciona|hydra|aplysia|squid|octopus|crayfish|shrimp|"
    r"insect|invertebrate", re.I)
EXTRA_CODES = [("212", "383", "710", ["Yes/No"])]
TYPE_OVERRIDES = {"423": ["Text (short)"]}
SFC_SHARPS_SECTION = {"S1": "217", "S2": "216"}
TOXIN_SHARPS_SECTION = "18"
CONTAINMENT_LABELS = {"s1_q15", "s2_q16"}      # pre-printed row labels in column 1, for every form
GENE_DRIVE = "s1_q16"                           # BMR 2025 printed S1 Q4 (gene drive modified organisms)

s = lambda v: "" if v is None else str(v).strip()
real = lambda v: s(v) != "" and not NOTHING.match(s(v))


class MappingError(Exception):
    """input the mapper must not map (it would silently drop data)"""


def yn(v):
    t = s(v).lower().rstrip(".")
    if t in ("yes", "y"):
        return "Y"
    if t in ("no", "n"):
        return "N"
    return None if (t == "" or NOTHING.match(t)) else "MIXED"


def outside_bsc(bsc_answers):
    p = [yn(a) for a in bsc_answers]
    known = [x for x in p if x]
    if "MIXED" in known:
        return None
    if "N" in known:
        return "Y"
    return "N" if known and all(x == "Y" for x in known) else None


def explain(bsc_answers, why_answers):
    parts = [s(b) for b in bsc_answers if yn(b) == "MIXED"]
    parts += [s(w) for w in why_answers if s(w)]
    out = []
    for p in parts:
        if p not in out:
            out.append(p)
    return "\n".join(out) or None


def containment(rows):
    keys = [("using a BSC", "bsc"), ("will not be used", "why"), ("disinfectant", "dis"),
            ("Who will be performing", "who"), ("take place", "where"), ("DAC", "dac")]
    out = {"admin": {}, "harvest": {}}
    for d in rows:
        label = re.sub(r"\s+", " ", s(d["c1"]))
        k = next((k for frag, k in keys if frag in label), None)
        if not k:
            raise MappingError(f"unknown containment row {label!r}")
        if k in out["admin"]:
            raise MappingError(f"two containment rows matched {k!r}: {label!r}")
        out["admin"][k], out["harvest"][k] = d["c2"], d["c3"]
    return out


def fold(book):
    """SFC workbook -> (master by form, tables by form), each value people's normalized one if given."""
    sheets = {}
    for sn in book.sheets:
        out = []
        for d in book.dicts(sn):
            f = {k: v for k, v in d.items() if not k.endswith(TWIN_SUFFIX)}
            for k in f:
                tv = d.get(k + TWIN_SUFFIX)
                if tv is not None and s(tv) != "":
                    f[k] = tv
            out.append(f)
        sheets[sn] = out
    master = {d["bmr_number"]: d for d in sheets["master"]}
    tables = {n: collections.defaultdict(list) for n in sheets if n != "master"}
    for n in tables:
        for d in sorted(sheets[n], key=lambda d: float(d["row_index"])):   # row order, however the sheet is sorted
            tables[n][d["bmr_number"]].append(d)
    return master, tables


def presence(master, tables):
    """form -> set of SFC sections the lab filled in (S1..S8)"""
    kinds = spec.table_kinds("sfc")
    by_sec = collections.defaultdict(list)
    tabs = collections.defaultdict(list)
    for nm, f in kinds.items():
        if f["kind"] in ("header", "scalar", "subpart"):
            by_sec[f["section"]].append(nm)
        elif f["kind"] == "table":
            tabs[f["section"]].append(nm)
    out = {}
    for b, m in master.items():
        got = set()
        for sec in set(by_sec) | set(tabs):
            if any(s(m.get(nm)) for nm in by_sec[sec]):
                got.add(sec)
                continue
            for t in tabs[sec]:
                for d in tables.get(t, {}).get(b, []):
                    if any(s(v) for k, v in d.items() if re.fullmatch(r"c\d+", k)
                           and not (t in CONTAINMENT_LABELS and k == "c1")):
                        got.add(sec)
                        break
                if sec in got:
                    break
        out[b] = got
    return out


class Builder:
    def __init__(self, stage1_rows, sfc_book, bmr_book):
        self.log, self.flags, self.skipped = [], collections.Counter(), []
        self.order = refdata.order_by_section(S2_SECTIONS)
        assert list(self.order) == S2_SECTIONS
        self.sec_names = refdata.section_names()
        self.rt = collections.defaultdict(list, {k: list(v) for k, v in refdata.coding_types().items()})
        for sec, after, code, types in EXTRA_CODES:
            assert code not in self.order[sec], f"{code} already in the template"
            self.order[sec].insert(self.order[sec].index(after) + 1, code)
            self.rt.setdefault(code, types)
        self.rt.update(TYPE_OVERRIDES)
        self.hdr = list(spec.OUTPUT_HEADER)
        self.ans_cols = self.hdr[4:]
        self.forms = []
        self.st1 = collections.defaultdict(list)
        for r in stage1_rows:
            if r[0] not in self.forms:
                self.forms.append(r[0])
            if s(r[2]) in S2_SECTIONS:
                self.st1[(r[0], s(r[2]))].append(tuple(r))
        if sfc_book is not None:
            self.M, self.T = fold(sfc_book)
        else:
            self.M, self.T = {}, collections.defaultdict(lambda: collections.defaultdict(list))
        for n in spec.export_layout("sfc"):
            if n != "master" and n not in self.T:
                self.T[n] = collections.defaultdict(list)
        self.P = presence(self.M, self.T)
        for b in sorted(set(self.M) - set(self.forms)):       # D8: an SFC form without its BMR
            self.skipped.append(b)
            del self.M[b]
        abs2 = [b for b in self.M if "S7" in self.P.get(b, ())]
        if abs2:
            raise MappingError(f"ABSL-2 (SFC S7) data present for {abs2}: no On Site mapping exists for it yet")
        bmr_m = {d["bmr_number"]: d for d in bmr_book.dicts("master")} if bmr_book is not None else {}
        self.gd = {}
        for b in self.M:
            if self.T["s5_q5"].get(b) or self.T["s6_q5"].get(b):
                d = bmr_m.get(b, {})
                tv = d.get(GENE_DRIVE + TWIN_SUFFIX)
                self.gd[b] = tv if s(tv) else d.get(GENE_DRIVE)

    def put(self, cells, code, value, part=None):
        v = s(value)
        if v == "":
            return
        types = self.rt.get(code) or ["?"]
        assert not (set(types) & DEFERRED), f"{code} is a location/personnel field"
        if part == "yn" or types == ["Yes/No"]:
            assert v in ("Y", "N"), (code, v)
            col = "yes_no"
        else:
            col = TYPE_COL[next(t for t in types if t != "Yes/No")]
        cells[code][col] = v

    def present(self, b, sec):
        return b in self.M and sec in self.P.get(b, ())

    # -- stage-1 views -----------------------------------------------------
    def st1_cells(self, form, sec):
        out = collections.defaultdict(dict)
        for r in self.st1.get((form, sec), []):
            for col, v in zip(self.ans_cols, r[4:]):
                if v not in (None, ""):
                    out[s(r[1])][col] = v
        return out

    def st1_entries(self, form, sec):
        ents = collections.OrderedDict()
        for r in self.st1.get((form, sec), []):
            code = s(r[1])
            if "." not in code:
                continue
            base, k = code.split(".")
            e = ents.setdefault(int(k), [collections.defaultdict(dict), r[3]])
            for col, v in zip(self.ans_cols, r[4:]):
                if v not in (None, ""):
                    e[0][base][col] = v
        return [tuple(ents[k]) for k in sorted(ents)]

    def st1_species(self, form, sec, code):
        ents = self.st1_entries(form, sec)
        return ents[0][0].get(code, {}).get("Text") if ents else None

    # -- non-group sections --------------------------------------------------
    def nongroup(self, form):
        b, m = form, self.M.get(form)
        res = {}
        for sec in ("218", "219", "211"):
            res[sec] = self.st1_cells(form, sec)
        gate_logged = set()

        def gate_or(sec, code, flag):
            if flag and res[sec][code].get("yes_no") != "Y":
                self.log.append(f"{form} code {code}: stage 1 sent "
                                f"{res[sec][code].get('yes_no') or 'blank'}, SFC form present -> Y")
                res[sec][code]["yes_no"] = "Y"
                gate_logged.add(code)
            return res[sec][code].get("yes_no")

        def setv(sec, code, value, part=None):
            cells = collections.defaultdict(dict, {code: dict(res[sec][code])})
            self.put(cells, code, value, part)
            res[sec][code] = cells[code]

        # 2F
        gate_or("218", "571", self.present(b, "S5"))
        gate_or("218", "68", self.present(b, "S5"))
        # 2G — literally as the team wrote it: "Yes if form is completed" (TG Non-Rodent form)
        for code in ("572", "424", "425"):
            setv("219", code, "Y" if self.present(b, "S6") else "N")
        setv("219", "768", "N")
        # 3
        g61 = gate_or("211", "61", self.present(b, "S7"))
        g66 = gate_or("211", "66", self.present(b, "S2") or self.present(b, "S3"))
        g67 = gate_or("211", "67", self.present(b, "S1"))
        g892 = "Y" if self.present(b, "S4") else "N"
        setv("211", "892", g892)
        gates = [g61, g66, g67, g892]
        setv("211", "573", "Y" if "Y" in gates else ("N" if all(g == "N" for g in gates) else None))
        setv("211", "790", "Y" if self.present(b, "S1") else "N")
        if self.present(b, "S1"):
            setv("211", "237", yn(m["s1_q8"]) if yn(m["s1_q8"]) in ("Y", "N") else None, "yn")
            setv("211", "237", m["s1_q9"], "text")
            vv = containment(self.T["s1_q15"].get(b, []))
            setv("211", "472", "Y" if any(s(v) for v in vv["harvest"].values()) else "N")
        if self.present(b, "S2"):
            setv("211", "459", m["s2_q8"])
            hc = containment(self.T["s2_q16"].get(b, []))
            setv("211", "453", "Y" if any(s(v) for v in hc["harvest"].values()) else "N")
        if self.present(b, "S4"):
            setv("211", "911", m["s4_q17"])
        return res

    # -- group sections ------------------------------------------------------
    def entry(self):
        return collections.defaultdict(dict)

    def groups(self, form):
        b, m, P = form, self.M.get(form), self.put
        G = {sec: [] for sec in S2_SECTIONS if sec not in NON_GROUP}
        if not m:
            return G
        gd = yn(self.gd.get(b)) if yn(self.gd.get(b)) in ("Y", "N") else None

        # Vert T1 <- TG Rodent table
        for d in self.T["s5_q5"].get(b, []):
            e = self.entry()
            for code, col in (("480", "c1"), ("481", "c2"), ("482", "c3"), ("483", "c4"),
                              ("484", "c5"), ("485", "c6")):
                P(e, code, d[col])
            P(e, "486", m["s5_q3"]); P(e, "642", gd, "yn")
            G["224"].append((e, None))

        # TG Non-Rodent table -> Vert T3 (vertebrates) / Invert T1 + T3 (invertebrates)
        for d in self.T["s6_q5"].get(b, []):
            if INVERTEBRATE.search(s(d["c2"])):
                e = self.entry()
                for code, col in (("489", "c1"), ("490", "c2"), ("491", "c3"), ("492", "c4"),
                                  ("493", "c5"), ("494", "c6")):
                    P(e, code, d[col])
                P(e, "495", m["s6_q3"]); P(e, "646", gd, "yn")
                G["225"].append((e, None))
                e = self.entry()
                for code, col in (("434", "c1"), ("435", "c2"), ("436", "c3"), ("439", "c6")):
                    P(e, code, d[col])
                P(e, "702", d["c5"], "text"); P(e, "437", "Y", "yn")
                P(e, "440", m["s6_q3"]); P(e, "767", gd, "yn")
                G["221"].append((e, None))
            else:
                e = self.entry()
                for code, col in (("428", "c1"), ("429", "c2"), ("430", "c3"), ("431", "c5"),
                                  ("432", "c6")):
                    P(e, code, d[col])
                P(e, "433", m["s6_q3"]); P(e, "641", gd, "yn")
                G["220"].append((e, None))

        # Viral Vectors -> Vert/Invert T2 + 13c.1 (+ 13c Activities / Terminal per form)
        if self.present(b, "S1"):
            vv = containment(self.T["s1_q15"].get(b, []))
            ad, hv = vv["admin"], vv["harvest"]
            sp423 = self.st1_species(b, "217", "423") or m["s1_q2"]
            invert = bool(INVERTEBRATE.search(s(m["s1_q2"])))
            t2 = ("233", {"sp": "770", "other": "776", "ins": "779", "shed": "713", "shedx": "714",
                          "iacuc": "780", "out": "781", "outx": "782"}) if invert else \
                 ("232", {"sp": "747", "other": "753", "ins": "755", "shed": "756", "shedx": "757",
                          "iacuc": "758", "out": "759", "outx": "760"})
            for d in self.T["s1_q12"].get(b, []):
                sec, cc = t2
                e = self.entry()
                P(e, cc["sp"], m["s1_q2"])
                if yn(d["c6"]) in ("Y", "N"):
                    P(e, cc["other"], yn(d["c6"]), "yn")
                P(e, cc["other"], d["c6"], "text")
                P(e, cc["ins"], d["c4"])
                P(e, cc["shed"], yn(m["s1_q10"]) if yn(m["s1_q10"]) in ("Y", "N") else None)
                P(e, cc["shedx"], m["s1_q11"])
                P(e, cc["iacuc"], m["s1_q3"])
                P(e, cc["out"], outside_bsc([ad.get("bsc"), hv.get("bsc")]))
                P(e, cc["outx"], explain([ad.get("bsc"), hv.get("bsc")], [ad.get("why"), hv.get("why")]))
                G[sec].append((e, None))

                e = self.entry()
                P(e, "415", d["c1"]); P(e, "416", d["c2"]); P(e, "419", d["c4"])
                P(e, "420", yn(d["c5"]) if yn(d["c5"]) in ("Y", "N") else None)
                P(e, "422", d["c7"]); P(e, "423", sp423)
                P(e, "238", yn(m["s1_q10"]) if yn(m["s1_q10"]) in ("Y", "N") else None, "yn")
                P(e, "238", m["s1_q11"], "text")
                P(e, "792", outside_bsc([ad.get("bsc")]))
                P(e, "793", explain([ad.get("bsc")], [ad.get("why")]))
                G["217"].append((e, None))
            e = self.entry()
            P(e, "663", yn(ad.get("bsc")) if yn(ad.get("bsc")) in ("Y", "N") else None)
            P(e, "471", explain([ad.get("bsc")], [ad.get("why")])); P(e, "470", ad.get("dis"))
            if e:
                G["235"].append((e, None))
            e = self.entry()
            P(e, "475", yn(hv.get("bsc")) if yn(hv.get("bsc")) in ("Y", "N") else None)
            P(e, "477", explain([hv.get("bsc")], [hv.get("why")])); P(e, "476", hv.get("dis"))
            P(e, "474", hv.get("dac"))
            if e:
                G["236"].append((e, None))

        # Human Cells + RDNA Cells -> 13b.1 (+ 13b Activities / Terminal per HC form)
        sp413_bmr = self.st1_species(b, "216", "413")
        if self.present(b, "S2"):
            hc = containment(self.T["s2_q16"].get(b, []))
            ad, hv = hc["admin"], hc["harvest"]
            for d in self.T["s2_q13"].get(b, []):
                e = self.entry()
                for code, col in (("404", "c2"), ("405", "c2"), ("406", "c3"), ("827", "c3"),
                                  ("410", "c6"), ("411", "c6")):
                    P(e, code, d[col])
                P(e, "413", sp413_bmr or m["s2_q2"])
                P(e, "803", outside_bsc([ad.get("bsc")]))
                P(e, "804", explain([ad.get("bsc")], [ad.get("why")]))
                G["216"].append((e, None))
            e = self.entry()
            P(e, "656", yn(ad.get("bsc")) if yn(ad.get("bsc")) in ("Y", "N") else None)
            x = explain([ad.get("bsc")], [ad.get("why")])
            P(e, "709", x); P(e, "658", x); P(e, "451", ad.get("dis")); P(e, "449", ad.get("dac"))
            if e:
                G["237"].append((e, None))
            e = self.entry()
            P(e, "456", yn(hv.get("bsc")) if yn(hv.get("bsc")) in ("Y", "N") else None)
            P(e, "458", explain([hv.get("bsc")], [hv.get("why")])); P(e, "457", hv.get("dis"))
            P(e, "455", hv.get("dac"))
            if e:
                G["238"].append((e, None))
        # 710 (13a.1) <- Human Cells Q2 "transgenic mice that contain human gene inserts?" — Yes only
        if self.present(b, "S2") and yn(m["s2_q9"]) == "Y":
            e = self.entry(); P(e, "710", "Y")
            P(e, "478", self.st1_species(b, "212", "478"))
            G["212"].append((e, None))
        if self.present(b, "S3"):
            for d in self.T["s3_q9"].get(b, []):
                e = self.entry()
                for code, col in (("404", "c2"), ("405", "c2"), ("406", "c7"), ("827", "c7"),
                                  ("410", "c6"), ("411", "c6")):
                    P(e, code, d[col])
                P(e, "413", sp413_bmr or m["s3_q6"])
                G["216"].append((e, None))

        # IACUC Protocol Numbers — one entry per form with a real protocol value
        for sec in ("S1", "S2", "S3", "S4", "S5", "S6", "S7"):
            if self.present(b, sec):
                v = m[IACUC_COL[sec]]
                if real(v):
                    e = self.entry(); P(e, "787", v); P(e, "799", FORM_TITLE[sec])
                    G["234"].append((e, None))
                else:
                    self.flags[f"IACUC skipped ({sec} protocol field blank or N/A)"] += 1

        # Toxin SOP -> 13d.1 / Activities / Terminal (one entry per form)
        if self.present(b, "S4"):
            hood = m["s4_q20"]
            e = self.entry(); P(e, "893", m["s4_q4"]); P(e, "903", "N" if real(hood) else None)
            G["241"].append((e, None))
            e = self.entry(); P(e, "914", m["s4_q4"]); P(e, "917", "Y" if real(hood) else None)
            P(e, "921", m["s4_q22"]); P(e, "927", m["s4_q14"])
            G["242"].append((e, None))
            e = self.entry(); P(e, "934", m["s4_q22"])
            if e:
                G["243"].append((e, None))

        # Sharps_ALL — SFC sharps (BMR entries from stage 1 are prepended in assemble())
        for sec, sheet in (("S1", "s1_q14"), ("S2", "s2_q15")):
            for d in self.T[sheet].get(b, []):
                e = self.entry()
                P(e, "609", d["c1"]); P(e, "610", d["c1"]); P(e, "611", d["c2"])
                mark = lambda v: real(v) and yn(v) != "N"
                safe = "Y" if mark(d["c3"]) else ("N" if any(mark(d[cc]) for cc in
                                                         ("c4", "c5", "c6", "c7")) else None)
                P(e, "612", safe); P(e, "613", d["c8"])
                G["231"].append((e, self.sec_names[SFC_SHARPS_SECTION[sec]]))
        if self.present(b, "S4") and real(m["s4_q24"]):
            e = self.entry(); P(e, "609", m["s4_q24"]); P(e, "611", m["s4_q24"])
            G["231"].append((e, self.sec_names[TOXIN_SHARPS_SECTION]))
        return G

    # -- assemble one form ----------------------------------------------------
    def assemble(self, form):
        ng = self.nongroup(form)
        G = self.groups(form)
        for sec in G:
            st1 = self.st1_entries(form, sec)
            if sec == "231":
                G[sec] = st1 + G[sec]                    # BMR sharps keep their numbers
            elif st1 and not G[sec]:
                G[sec] = st1                             # e.g. 035 / 102 / 013 species entries
            elif st1:
                extra = {cc for e, _ in st1 for cc in e} - {"413", "423", "478"}
                if extra:
                    raise MappingError(f"{form} {sec}: stage-1 entries hold {extra}; would be lost")
            for e, _ in G[sec]:                          # re-sent stage-1 cells follow TYPE_OVERRIDES
                for code, types in TYPE_OVERRIDES.items():
                    want = TYPE_COL[types[0]]
                    for col in [cc for cc in list(e.get(code, {})) if cc != want and cc != "yes_no"]:
                        e[code][want] = e[code].pop(col)
        rows = []
        for sec in S2_SECTIONS:
            codes = self.order[sec]
            if sec in NON_GROUP:
                for cc in codes:
                    rows.append(self.row(form, cc, sec, None, ng[sec].get(cc, {})))
            elif not G[sec]:
                for cc in codes:
                    rows.append(self.row(form, cc, sec, None, {}))
            else:
                for cc in codes:
                    for k, (e, name) in enumerate(G[sec], 1):
                        rows.append(self.row(form, f"{cc}.{k}", sec, name, e.get(cc, {})))
        return rows

    def row(self, form, code, sec, name, cells):
        r = [form, code, sec, name] + [None] * len(self.ans_cols)
        for col, v in cells.items():
            r[4 + self.ans_cols.index(col)] = v
        return r


def run(stage1_rows, sfc_book, bmr_book):
    """-> (rows for sections 2F-3 of every form, the Builder for its notes)"""
    B = Builder(stage1_rows, sfc_book, bmr_book)
    rows = []
    for form in B.forms:
        rows.extend(B.assemble(form))
    return rows, B
