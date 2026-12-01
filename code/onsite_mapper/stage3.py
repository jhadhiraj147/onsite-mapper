"""Stage 3: On Site section 4 (4A 226, 4B 227) and 5A (shipping 201 + the per-room Location Combined
group 209), from the BMR 2025 workbook and the SFC toxin SOP.

A port of scripts/build_onsite_stage3.py, which On Site accepted. Same rules; one input changes:
the rooms. Stage 3 parsed each S3 Q1 / S3 Q2 location cell itself; the mapper reads the
Locations sheet instead, where people give each room as building code + room (one row per room):
  * a code from the building table + a room number -> entry "Code:Room" (e.g. 23C:V3275);
  * a code + a name (corridor, floor) -> "Code:<name>";
  * no code (building without an On Site code, or nobody could tell) -> the lab's entry is sent
    exactly as written (user rule 2026-11-20), and listed for the team;
  * a location cell with no Locations row is treated the same way (kept as written, listed).
Entries merge per room with stage 3's own key (corridor spellings merge), in the order stage 3 used:
S3 Q1 rows first, then storage locations that are not yet a room.
"""
from __future__ import annotations

import collections
import re

from . import refdata, spec
from .spec import TWIN_SUFFIX

SECTIONS = list(spec.STAGE3_SECTIONS)
GROUP = "209"
TYPE_COL = {"Yes/No": "yes_no", "Text": "Text", "Text (short)": "Text_Short",
            "Checklist": "Checklist", "Custom Dropdown": "custom_ddl",
            "Single Location": "single_location"}
FILLED_CODES = {"595", "505", "679", "537", "669", "223", "332", "587", "328", "831", "822", "337", "343", "344",
                "356", "360", "364", "834", "835", "345", "346", "836", "367", "840", "331", "717", "718", "820"}
# the team's mapping also names S3 Q5.a (s3_q7) -> 332 "Materials to be shipped" and S3 Q3.a (s3_q4) -> 840
# "What kind of biomaterials are stored": sent as written, 840 on every room like 367 (Q3's answer).
# Every submitted form left both boxes empty, so the stage-3 files never carried them.
SPACE_OPTIONS = {"Assigned to PI Only", "Shared"}           # proven by On Site's test round trip
STORAGE_OPTIONS = {"Long Term", "Short Term"}
GATE = {"Freezers": "343", "Cold Rooms": "344", "Dewars": "356", "Refrigerators": "360"}
OTHER_GATE = "364"
RISK_ROWS = [("sharps", r"sharp"), ("collection", r"tissue collection"), ("grinding", r"grind"),
             ("plating", r"plating|transferring"), ("shaking", r"shaking"),
             ("sonicating", r"sonicat|vortex"), ("centrifugation", r"centrifug")]
EQUIP = {"331": [("plating", ["Biological Safety Cabinet (Type II)"])],
         "717": [("grinding", ["Homogenizer"]), ("shaking", ["Shaking incubator"]),
                 ("sonicating", ["Sonicator", "Vortex"])],
         "718": [("sharps", ["Cryostat"])]}
NOTHING = re.compile(r"^(n/?a|na|none|-+|—|not applicable)\.?$", re.I)
ROOMNO = re.compile(r"[A-Z]{0,2}\d{3,5}[A-Z]{0,3}\d{0,2}", re.I)

s = lambda v: "" if v is None else str(v).strip()
one_line = lambda v: " ".join(s(v).split())


def yn(v):
    """Y / N from a free answer ('N (the -80 freezer is locked)' -> N); None if empty."""
    t = one_line(re.sub(r"<[^>]+>", " ", s(v))).lower()
    if not t or NOTHING.match(t):
        return None
    if re.match(r"^(y|yes)\b", t):
        return "Y"
    if re.match(r"^(n|no)\b", t):
        return "N"
    return "MIXED"


def plain(t):
    return one_line(re.sub(r"<[^>]+>", " ", s(t)).replace(" ", " "))


def place_key(code, room, kind):
    """merge key: one entry per room; corridor spellings ('3 rd Floor Lab Cooridor') merge."""
    if kind == "room":
        return (code, room.lower())
    t = room.lower()
    t = re.sub(r"(\d)\s+(st|nd|rd|th)\b", r"\1\2", t)
    t = re.sub(r"coo?r+i?d+or|corrid+or", "corridor", t).replace("equipement", "equipment")
    t = re.sub(r"\b(esb|mrb\s*(iii|iv|3|4)|mrbiii|mrbiv|light hall|lh|prb|rrb|sc\s*\(?\d\)?)\b", " ", t)
    return (code, re.sub(r"[^a-z0-9]", "", t))


def space_option(v):
    t = plain(v).lower()
    if not t or NOTHING.match(t) or t in ("no", "yes"):
        return None
    if re.search(r"\bshar(e|ed|ing)\b|collaborat", t):
        return "Shared"
    if re.search(r"\bassigned\b|\bonly\b|\bp\.?i\b|\bpl\b|\(pi\)", t):
        return "Assigned to PI Only"
    return None


def nm(d, c):
    return d.get(f"{c}{TWIN_SUFFIX}")


def _rows_by_form(book, sheet):
    out = collections.defaultdict(list)
    for d in book.dicts(sheet):
        out[s(d["bmr_number"]).zfill(3)].append(d)
    for rs in out.values():
        rs.sort(key=lambda d: int(float(s(d["row_index"]) or 0)))
    return out


class Builder:
    def __init__(self, stage1_rows, bmr_book, sfc_book):
        self.notes, self.lists = collections.Counter(), collections.defaultdict(list)
        self.order = refdata.order_by_section(SECTIONS)
        self.rt, self.opts = self._types()
        self.hdr = list(spec.OUTPUT_HEADER)
        self.ans = self.hdr[4:]
        self.forms = []
        for r in stage1_rows:
            if r[0] not in self.forms:
                self.forms.append(r[0])
        self.M = {s(d["bmr_number"]).zfill(3): d for d in bmr_book.dicts("master")}
        self.Q1 = _rows_by_form(bmr_book, "s3_q1")
        self.Q2 = _rows_by_form(bmr_book, "s3_q2")
        self.RK = _rows_by_form(bmr_book, "s2b_q6")
        self.loc = collections.defaultdict(list)
        lh, lrows = bmr_book.sheets.get(spec.LOCATIONS_SHEET, ([], []))
        for r in lrows:
            b, sn, ri, col, _orig, code, room = r
            self.loc[(b, sn, ri, col)].append((code, room))
        self.codes = refdata.building_codes()
        self.team_list = []
        self.sop = {}
        if sfc_book is not None:
            from .stage2 import fold, presence
            M, T = fold(sfc_book)
            P = presence(M, T)
            for b, m in M.items():
                if "S4" in P.get(b, ()) and b in self.M:
                    self.sop[b] = (s(m.get("s4_q22")), s(m.get("s4_q23")))

    def _types(self):
        rt = {}
        single = self.order["226"] + self.order["227"] + self.order["201"]
        for code, types in refdata.coding_types().items():
            if code in single:
                for t in types:
                    if t not in rt.setdefault(code, []):
                        rt[code].append(t)
        opts = collections.defaultdict(list)
        # section 4 checklist options: 505 from On Site's own example; 537's list is not in any file,
        # the team names the same 'Biological Toxins'
        opts["505"] = ["Rec./Syn. Nucleic Acid", "Biological Toxins"]
        opts["537"] = ["Biological Toxins"]
        lrt, lopts = refdata.location_questions()
        rt.update(lrt)
        for k, v in lopts.items():
            opts[k].extend(v)
        missing = [c for sec in SECTIONS for c in self.order[sec] if c not in rt]
        assert not missing, f"no answer type for {missing}"
        return rt, opts

    # -- one cell ------------------------------------------------------------
    def put(self, cells, code, value, part=None):
        v = value if isinstance(value, str) else s(value)
        if v is None or s(v) == "":
            return
        assert code in FILLED_CODES, f"{code} is not a code this stage fills"
        types = self.rt[code]
        if part == "yn" or types == ["Yes/No"]:
            assert v in ("Y", "N"), (code, v)
            col = "yes_no"
        else:
            t = next(t for t in types if t != "Yes/No")
            col = TYPE_COL[t]
            if t == "Checklist":
                assert all(x in self.opts[code] for x in v.split("\n")), (code, v)
            if t == "Custom Dropdown":
                assert v in SPACE_OPTIONS | STORAGE_OPTIONS, (code, v)
        cells.setdefault(code, {})[col] = v

    # -- rooms ------------------------------------------------------------------
    def keys_for(self, b, sheet, d, col):
        """[(code, room, kind)] for one location cell, from the Locations sheet. Kind, room by room:
        room (a building code + a room number), descriptor (a code + a place name: corridor, floor),
        unresolved (no code: the lab's entry is sent as written)."""
        text = plain(d[col])
        ents = self.loc.get((b, sheet, int(float(s(d["row_index"]))), col), [])
        ents = [(c or None, r) for c, r in ents if c or r]
        if not ents:
            return [(None, text or "(no location given)", "unresolved")]
        keys = list(dict.fromkeys((code if code in self.codes else None, room or text) for code, room in ents))
        return [(code, room, "unresolved" if code is None else ("room" if ROOMNO.fullmatch(room) else "descriptor"))
                for code, room in keys]

    # -- one form ------------------------------------------------------------
    def form(self, b):
        m = self.M[b]
        Q1, Q2, RK = self.Q1.get(b, []), self.Q2.get(b, []), self.RK.get(b, [])
        shared = {}
        ship_raw = nm(m, "s3_q6") or m.get("s3_q6")
        ship = "N" if plain(ship_raw).lower() == "not planned" else yn(ship_raw)
        if plain(ship_raw).lower() == "not planned":
            self.lists["shipping 'Not planned' sent as N"].append(b)
        if ship == "MIXED":
            self.lists["shipping answer not Yes/No (223 blank)"].append(b)
            ship = None
        self.put(shared, "223", ship)
        self.put(shared, "332", s(m.get("s3_q7")))

        rooms = collections.OrderedDict()

        def locate(d, sheet, col, what):
            for code, room, kind in self.keys_for(b, sheet, d, col):
                k = place_key(code, room, kind)
                if k not in rooms:
                    rooms[k] = {"code": code, "room": room, "kind": kind, "q1": [], "dev": [],
                                "text": plain(d[col])}
                    self.notes[f"room entries: {kind}"] += 1
                rooms[k][what].append(d)

        for d in Q1:
            locate(d, "s3_q1", "c1", "q1")
        for d in Q2:
            locate(d, "s3_q2", "c2", "dev")

        long_term = yn(nm(m, "s3_q3") or m.get("s3_q3"))
        if long_term == "MIXED":
            self.lists["long-term answer not Yes/No (367 blank)"].append(b)
            long_term = None
        equip = self.equipment(b, RK)
        entries = []
        for k, R in rooms.items():
            e = {}
            if R["code"]:
                self.put(e, "587", f"{R['code']}:{R['room']}")
            else:                         # no On Site building: the lab's entry exactly as written
                self.put(e, "587", R["text"])
            if R["kind"] != "room":
                self.team_list.append(self.team_row(b, R, e.get("587", {}).get("single_location")))
            self.space(b, e, R["q1"])
            self.put(e, "822", "\n".join(dict.fromkeys(s(d["c4"]) for d in R["q1"] if s(d["c4"]))))
            self.storage(b, e, R["dev"])
            self.put(e, "367", {"Y": "Long Term", "N": "Short Term"}.get(long_term))
            self.put(e, "840", s(m.get("s3_q4")))
            for code, v in equip.items():
                self.put(e, code, v)
            entries.append(e)
        return shared, entries

    def space(self, b, e, q1rows):
        """328 option + 831 text from the S3 Q1 row(s) of one room."""
        opts, texts = [], []
        for d in q1rows:
            c2, c3 = s(d["c2"]), s(d["c3"])
            given = s(nm(d, "c2"))                       # people's option, when they gave one
            o2, o3 = (given if given in SPACE_OPTIONS else None) or space_option(c2), space_option(c3)
            if o2:
                opts.append(o2)
                texts.append(c3)
            elif o3:                      # PI put the techniques in col 2 and the answer in col 3
                opts.append(o3)
                self.notes["328 from column 3 (techniques written in column 2)"] += 1
            else:
                texts.append("\n".join(x for x in (c2, c3) if x))
                if c2 or c3:
                    self.lists["space assignment not 'Assigned to PI Only'/'Shared' (328 blank, text in 831)"].append(
                        f"{b} '{one_line(c2)[:40]}'")
        u = set(opts)
        if len(u) == 1:
            self.put(e, "328", u.pop())
        elif len(u) > 1:
            self.lists["room with two space answers (328 blank)"].append(b)
        self.put(e, "831", "\n".join(dict.fromkeys(t for t in texts if s(t))))

    def storage(self, b, e, devs):
        self.put(e, "337", "Y" if devs else "N")
        if not devs:
            return
        types, other = set(), []
        for d in devs:
            team = [t.strip() for t in s(nm(d, "c1")).split(",") if t.strip()]
            types.update(team)
            if not team:
                other.append(one_line(d["c1"]))
        for t, code in GATE.items():
            self.put(e, code, "Y" if t in types else "N")
        self.put(e, OTHER_GATE, "Y" if other else "N", part="yn")
        self.put(e, OTHER_GATE, "\n".join(dict.fromkeys(other)))

        def lines(fn):
            vals = [(one_line(d["c1"]), fn(d)) for d in devs]
            vals = [(n, v) for n, v in vals if v]
            if not vals:
                return None
            if len(devs) == 1:
                return vals[0][1]
            return "\n".join(f"{n}: {v}" if n else v for n, v in vals)

        word = lambda v: {"Y": "Yes", "N": "No"}.get(yn(v), one_line(v))
        self.put(e, "834", "\n".join(
            " | ".join(x for x in (one_line(d["c1"]), one_line(d["c5"])) if x) for d in devs
            if s(d["c1"]) or s(d["c5"])))
        inv = lines(lambda d: word(nm(d, "c6") or d["c6"]) if s(nm(d, "c6") or d["c6"]) else None)
        self.put(e, "835", inv)
        self.put(e, "836", inv)
        for code, col in (("345", "c3"), ("346", "c6")):
            # team's rule in the 26-Oct file: Y only when every device says Y, else N
            v = {yn(nm(d, col) or d[col]) for d in devs} - {None, "MIXED"}
            if v:
                self.put(e, code, "Y" if v == {"Y"} else "N")

    def equipment(self, b, rk):
        got = {}
        for d in rk:
            label = plain(d["c1"]).lower()
            k = next((k for k, rx in RISK_ROWS if re.search(rx, label)), None)
            ans = yn(d.get("c2" + TWIN_SUFFIX) or d["c2"])
            if k is None:
                assert ans in (None,), f"{b}: unknown 2B Q5 row {label!r} answered {ans}"
                continue
            got[k] = (ans, s(d["c3"]))
        out = {}
        for code, rules in EQUIP.items():
            ticks = [o for k, opts in rules if got.get(k, (None,))[0] == "Y" for o in opts]
            ticks = [o for o in self.opts[code] if o in ticks]            # On Site's order
            if ticks:
                out[code] = "\n".join(ticks)
        if got.get("centrifugation", (None,))[0] == "Y":
            self.lists["centrifugation = Yes, no On Site 'Centrifuge' option (717 not ticked)"].append(b)
        if got.get("sharps", (None,))[0] == "Y" or got.get("sharps", (None, ""))[1]:
            if got["sharps"][1]:
                out["820"] = got["sharps"][1]
        return out

    def team_row(self, b, R, sent):
        texts = list(dict.fromkeys([plain(d["c1"]) for d in R["q1"]] + [plain(d["c2"]) for d in R["dev"]]))
        where = " + ".join(x for x, rows in (("S3 Q1 rooms table", R["q1"]), ("S3 Q2 storage table", R["dev"])) if rows)
        if R["kind"] == "descriptor":
            why = "Building known, no room number (corridor, floor or building only)"
        elif not R["code"]:
            why = "No On Site building code given (the lab's entry is sent as written)"
        else:
            why = "Not a recognizable location"
        return [b, where, "\n".join(texts), sent, why]

    # -- rows ------------------------------------------------------------------
    def section4(self, b):
        cells = {}
        if b in self.sop:
            q22, q23 = self.sop[b]
            self.put(cells, "595", "Y")
            self.put(cells, "505", "Biological Toxins")
            self.put(cells, "679", q22)
            self.put(cells, "537", "Biological Toxins")
            self.put(cells, "669", q23)
            self.notes["section 4: forms with a toxin SOP"] += 1
        return cells

    def rows(self, b):
        shared, entries = self.form(b)
        out = []
        sec4 = self.section4(b)
        for sec in ("226", "227"):
            for c in self.order[sec]:
                out.append(self.row(b, c, sec, sec4.get(c, {})))
        for c in self.order["201"]:
            out.append(self.row(b, c, "201", shared.get(c, {})))
        if not entries:
            self.notes["forms with no room"] += 1
            for c in self.order[GROUP]:
                out.append(self.row(b, c, GROUP, {}))
        for c in self.order[GROUP] if entries else []:
            for k, e in enumerate(entries, 1):
                out.append(self.row(b, f"{c}.{k}", GROUP, e.get(c, {})))
        return out

    def row(self, b, code, sec, cells):
        r = [b, code, sec, None] + [None] * len(self.ans)
        for col, v in cells.items():
            r[4 + self.ans.index(col)] = v
        return r


def run(stage1_rows, bmr_book, sfc_book):
    B = Builder(stage1_rows, bmr_book, sfc_book)
    rows = []
    for b in B.forms:
        rows.extend(B.rows(b))
    return rows, B
