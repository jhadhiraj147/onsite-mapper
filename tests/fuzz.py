#!/usr/bin/env python3
"""RANDOM inputs: thousands of invented forms, valid by the input rules but otherwise anything
(real-looking answers, odd ones, empty ones, HTML, Greek letters, line breaks, numbers, leading '=').

For every random batch the mapper must
  P1 build it (a valid input is never refused) and never crash;
  P2 follow On Site's layout (every section in ask order, entries 1..n, Yes/No only Y/N, 5B/6 empty, ...);
  P3 never invent data: every word in the import comes from the input or from On Site's own vocabulary
     (option names, form titles, section names, the 'Lab/Core Personnel' style answers);
  P4 give the same import twice, and the same import from files as from memory.

And for the same batch changed in a way that must not matter (METAMORPHIC):
  M1 rows of every sheet shuffled (each keeps its row number): identical import;
  M2 Locations rows shuffled: the same entries (rooms named in one cell may swap places);
  M3 forms renumbered: identical import apart from the numbers;
  M4 the batch split in two: every form identical to its rows in the whole batch;
  M5 empty rows added: identical import;
  M6 a normalized column set to what the original already says: identical import;
  M7 every agent name upper-cased (both tables): the same rows line up;
  M8 no SFC file: every section the BMR alone fills is unchanged;
  M9 empty cells holding only spaces: identical import.

  python "mapper tool/tests/fuzz.py" [batches] [seed]
"""
import collections
import copy
import datetime
import random
import re
import sys
import tempfile
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import helpers  # noqa: E402
from onsite_mapper import build, refdata, spec, stage2, stage3  # noqa: E402

N = spec.TWIN_SUFFIX
VV_LABELS = ["Where will viral vector administration take place? (Building and room number)",
             "Is this location in the DAC animal facility or in your lab space?",
             "Will you be using a BSC? (YES or NO)",
             "What disinfectant will you be using? What is the contact time?",
             "If a BSC will not be used, please provide justification"]
HC_LABELS = [x.replace("viral vector administration", "cell administration") for x in VV_LABELS]
RISK = ["Use of sharps (needles, blades)", "Tissue collection", "Grinding or homogenizing",
        "Plating or transferring cultures", "Shaking incubation", "Sonicating or vortexing", "Centrifugation"]
FIXED = {"s2b_q3": 9, "s2c_q6": 7, "s2a1_q14": 5, "s3_q5": 4}
LABELLED = {"s2b_q6": RISK, "s1_q15": VV_LABELS, "s2_q16": HC_LABELS}
AGENTS = ["E. coli K-12", "e coli k12", "AAV2", "Adeno-associated virus 2", "Lentivirus", "HSV-1",
          "Salmonella enterica", "Tetrodotoxin", "TTX", "Ricin", "All agents", "N/A", "Vaccinia"]
SPECIES = ["Mouse", "mice", "Rat", "Zebrafish", "Drosophila melanogaster", "C. elegans", "Xenopus", "honey bee"]
YN = ["Yes", "No", "yes", "NO", "Y", "n", "N/A", "n/a", "No.", "Yes, sometimes", "No - never", "unsure",
      "Yes and no", "0", "3", "<p>Yes</p>", "  yes  ", "Not planned", "None"]
TEXT = ["Tissue culture", "BSL-2 work", "β-galactosidase in µL at 37 °C", "line one\nline two",
        "=SUM(A1:A2) is text", "<i>italic</i> words", "N/A", "None", "-", "Bleach 10% for 30 min",
        "Shared with Dr. Lee", "Assigned only to PI", "PI only", "Collaborative space", "15 L per batch",
        "500 mL", "Room 9415 and 9420", "MRB IV 7144A", "3 rd Floor Lab Cooridor", "Off-site", "x" * 300]
ROOMS = ["9415", "9420", "V3275", "v3275", "7144A", "3rd Floor Lab Corridor", "3 rd Floor Lab Cooridor",
         "Freezer farm", "B1302", "014"]
CODES = sorted(refdata.building_codes())
TG_LIST = {"021", "058", "112", "134"}


def gen(rng, nforms=6):
    """one random batch of valid normalized input -> (B, S)"""
    B, S = helpers.empty("bmr_v2025"), helpers.empty("sfc")
    lay_b, lay_s = spec.work_layout("bmr_v2025"), spec.work_layout("sfc")
    kinds_b, kinds_s = spec.NORMALIZED["bmr_v2025"], spec.NORMALIZED["sfc"]
    sfc_fields = spec.table_kinds("sfc")
    forms = sorted(rng.sample([f"{n:03d}" for n in range(100, 999) if f"{n:03d}" not in TG_LIST], nforms))

    def val(kind=None, col=""):
        if kind == "yes_no":
            return rng.choice(["Yes", "No", "n/a", "YES", "no."])
        if kind == "tick":
            return rng.choice(["X", "x"])
        if kind == "space":
            return rng.choice(["Assigned to PI Only", "Shared"])
        if kind == "device_type":
            return ", ".join(rng.sample(list(spec.DEVICE_TYPES), rng.randint(1, 2)))
        if kind == "agent":
            return rng.choice(AGENTS)
        if kind == "species":
            return rng.choice(SPECIES)
        if kind:
            return rng.choice(TEXT + ["Intravenous injection", "VGER", "M2000001", "Tetrodotoxin (TTX)"])
        r = rng.random()
        if r < 0.35:
            return rng.choice(YN)
        if r < 0.45:
            return rng.choice(AGENTS + SPECIES)
        if r < 0.5:
            return rng.choice([1, 2, 12, 0, 2.5])
        if r < 0.53:                                       # what Excel makes of '1-2' or TRUE
            return rng.choice([datetime.datetime(2026, 1, 2), True, False])
        return rng.choice(TEXT)

    def fill(row, hdr, kinds, sheet, p):
        for h in hdr:
            if h in ("bmr_number", "row_index") or h in row:
                continue
            if h.endswith(N):
                if rng.random() < p:
                    row[h] = val(kinds[(sheet, h[:-len(N)])])
            elif rng.random() < p:
                row[h] = val(col=h)

    for f in forms:
        m = {"bmr_number": f}
        fill(m, lay_b["master"], kinds_b, "master", 0.35)
        B["master"].append(m)
        for sn, hdr in lay_b.items():
            if sn in ("master", spec.LOCATIONS_SHEET):
                continue
            if sn in LABELLED or sn in FIXED:
                labels = LABELLED.get(sn) or [f"row {i}" for i in range(1, FIXED[sn] + 1)]
                if rng.random() < 0.5:
                    for i, lab in enumerate(labels, 1):
                        d = {"bmr_number": f, "row_index": i, "c1": lab}
                        fill(d, hdr, kinds_b, sn, 0.5)
                        B[sn].append(d)
                continue
            n = rng.choice([0, 0, 1, 1, 2, 3])
            idx = rng.sample(range(1, 9), n)
            for ri in idx:
                d = {"bmr_number": f, "row_index": ri}
                if sn in ("s2b_q2", "s2b_q5", "s2b_q9", "s2b_q10", "s2c_q2", "s2c_q5"):
                    d["c1"] = rng.choice(AGENTS)
                fill(d, hdr, kinds_b, sn, 0.6)
                B[sn].append(d)
            if n and rng.random() < 0.1:                      # a duplicated row number (a warning)
                B[sn].append(dict(B[sn][-1]))
        if rng.random() < 0.6:                                  # an SFC form for this BMR
            sm = {"bmr_number": f}
            secs = set(rng.sample(["S1", "S2", "S3", "S4", "S5", "S6", "S8"], rng.randint(1, 4)))
            for c in lay_s["master"]:
                fld = sfc_fields.get(c.replace(N, ""))
                if c == "bmr_number" or not fld or fld["section"] not in secs:
                    continue
                if c.endswith(N):
                    if rng.random() < 0.4:
                        sm[c] = val(kinds_s[("master", c[:-len(N)])])
                elif rng.random() < 0.6:
                    sm[c] = val(col=c)
            S["master"].append(sm)
            for sn, hdr in lay_s.items():
                if sn == "master":
                    continue
                if sn in LABELLED:
                    for i, lab in enumerate(LABELLED[sn], 1):
                        d = {"bmr_number": f, "row_index": i, "c1": lab}
                        if (sn == "s1_q15" and "S1" in secs) or (sn == "s2_q16" and "S2" in secs):
                            fill(d, hdr, kinds_s, sn, 0.5)
                        S[sn].append(d)
                    continue
                sec = sfc_fields.get(sn, {}).get("section")
                if sec not in secs:
                    continue
                for ri in rng.sample(range(1, 6), rng.choice([0, 1, 2, 3])):
                    d = {"bmr_number": f, "row_index": ri}
                    if sn in ("s5_q5", "s6_q5"):
                        d["c2"] = rng.choice(SPECIES)
                    fill(d, hdr, kinds_s, sn, 0.6)
                    S[sn].append(d)
    if rng.random() < 0.3:                                      # an SFC form with no BMR in the batch
        S["master"].append({"bmr_number": "999", "s1_q2": "mouse"})
    for sn, col in spec.LOCATION_CELLS:                        # people's Locations rows
        for d in B[sn]:
            if d.get(col) in (None, "") or rng.random() < 0.15:
                continue
            for _ in range(rng.choice([1, 1, 1, 2, 3])):
                B[spec.LOCATIONS_SHEET].append({
                    "bmr_number": d["bmr_number"], "sheet": sn, "row_index": d["row_index"], "column": col,
                    "original_entry": d[col], "building_code": rng.choice(CODES + [None]),
                    "room": rng.choice(ROOMS + [None])})
    return B, S


# ---------------------------------------------------------------- properties
def vocabulary():
    words = set()
    lrt, lopts = refdata.location_questions()
    texts = [o for v in lopts.values() for o in v] + list(stage2.FORM_TITLE.values()) + \
        list(refdata.section_names().values()) + ["Lab/Core Personnel", "Biological Toxins", "Long Term",
                                                    "Short Term", "Assigned to PI Only", "Shared", "Y", "N",
                                                    "No", "2D: Human-Derived Materials",
                                                    "2E: Non-Human Primate-Derived"]
    for t in texts:
        words.update(re.findall(r"[A-Za-z0-9]+", t))
    return words


VOCAB = vocabulary()


def input_words(B, S):
    words = set()
    for D in (B, S):
        for rows in D.values():
            for d in rows:
                for v in d.values():
                    if v not in (None, ""):
                        words.update(re.findall(r"[A-Za-z0-9]+", str(v.__int__() if isinstance(v, float) and v.is_integer() else v)))
    return words


def invented(rows, B, S):
    have = input_words(B, S) | VOCAB
    out = []
    for r in rows:
        for v in r[3:]:
            if v in (None, ""):
                continue
            for w in re.findall(r"[A-Za-z0-9]+", str(v)):
                if w not in have:
                    out.append(f"{r[0]} {r[1]}: '{w}' in {str(v)[:60]!r}")
    return out


def per_form(rows):
    out = collections.OrderedDict()
    for r in rows:
        out.setdefault(r[0], []).append(list(r[1:]))
    return out


def entries_multiset(rows):
    """form -> section -> sorted entries (each entry = its codes and values), ignoring entry numbers and
    which of two spellings of one merged place is shown (V3275 / v3275, Corridor / Cooridor)"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    tmp = collections.defaultdict(dict)
    for r in rows:
        if str(r[1]).startswith("587.") and r[9] and ":" in str(r[9]):
            code, _, room = str(r[9]).partition(":")
            r = list(r)
            r[9] = code + ":" + stage3.place_key(code, room, "descriptor")[1]
        q = str(r[1])
        if "." in q:
            code, k = q.split(".")
            tmp[(r[0], r[2], k)][code] = tuple(r[3:])
        else:
            out[r[0]][r[2]].append((q, tuple(r[3:])))
    for (f, sec, k), e in tmp.items():
        out[f][sec].append(tuple(sorted(e.items())))
    return {f: {s: sorted(map(repr, v)) for s, v in secs.items()} for f, secs in out.items()}


# ---------------------------------------------------------------- metamorphic changes
def shuffled(D, rng, sheets=None):
    D = copy.deepcopy(D)
    for sn in D:
        if sheets is None or sn in sheets:
            rng.shuffle(D[sn])
    return D


def renumbered(B, S, mapping):
    B, S = copy.deepcopy(B), copy.deepcopy(S)
    for D in (B, S):
        for rows in D.values():
            for d in rows:
                if d.get("bmr_number") in mapping:
                    d["bmr_number"] = mapping[d["bmr_number"]]
    return B, S


def subset(B, S, forms):
    keep = lambda D: {sn: [d for d in rows if d.get("bmr_number") in forms] for sn, rows in D.items()}
    return keep(B), keep(S)


def with_blank_rows(D, rng):
    D = copy.deepcopy(D)
    for sn, rows in D.items():
        if sn in ("master", spec.LOCATIONS_SHEET) or not rows:
            continue
        forms = {d["bmr_number"] for d in rows}
        for f in forms:
            used = {int(d["row_index"]) for d in rows if d["bmr_number"] == f}
            rows.append({"bmr_number": f, "row_index": max(used) + 1 + rng.randint(0, 3)})
    return D


def with_spaces(D, rng):
    """some empty cells hold only spaces (as copy-paste leaves them)"""
    D = copy.deepcopy(D)
    for sn, rows in D.items():
        hdr = spec.work_layout("bmr_v2025" if "Locations" in D else "sfc")[sn]
        for d in rows:
            for h in hdr[2:]:
                if d.get(h) in (None, "") and rng.random() < 0.1:
                    d[h] = rng.choice([" ", "  ", "\t"])
    return D


def with_redundant_twins(B):
    """a normalized Yes/No equal to an original that already is a plain Yes or No"""
    B = copy.deepcopy(B)
    n = 0
    for (sn, col), kind in spec.NORMALIZED["bmr_v2025"].items():
        if kind != "yes_no":
            continue
        for d in B.get(sn, []):
            raw = d.get(col)
            if raw in ("Yes", "No") and not d.get(col + N):
                d[col + N] = raw
                n += 1
    return B, n


def upper_agents(B):
    B = copy.deepcopy(B)
    for sn in ("s2b_q2", "s2b_q5", "s2b_q9", "s2b_q10", "s2c_q2", "s2c_q5"):
        for d in B[sn]:
            for c in ("c1", "c1" + N):
                if isinstance(d.get(c), str):
                    d[c] = d[c].upper()
    return B


def run_batch(B, S, rng, files_dir=None):
    """-> list of failures for one random batch"""
    fails = []
    res = helpers.run_mem(B, S)
    if not res.ok:
        return [f"P1 refused a valid input: {[(p.sheet, p.cell, p.what) for p in res.problems if p.level == 'block'][:3]}"]
    rows = res.rows
    forms = [d["bmr_number"] for d in B["master"]]
    fails += [f"P2 {x}" for x in helpers.structure_problems(rows)]
    if set(per_form(rows)) != set(forms):
        fails.append("P2 the import's forms differ from the BMR's forms")
    fails += [f"P3 invented {x}" for x in invented(rows, B, S)[:5]]
    again = helpers.run_mem(B, S)
    if again.rows != rows:
        fails.append("P4 a second run differs")
    if files_dir is not None:
        b, s = helpers.write_inputs(files_dir, B, S)
        fres = build.run(b, s)
        if not fres.ok or [list(r) for r in fres.rows] != [list(r) for r in rows]:
            fails.append("P4 the import from files differs from the import from memory")
    # metamorphic
    sheets = [sn for sn in B if sn != spec.LOCATIONS_SHEET]
    r1 = helpers.run_mem(shuffled(B, rng, sheets), shuffled(S, rng))
    if not r1.ok or r1.rows != rows:
        fails.append("M1 shuffling the rows of the sheets changed the import" + _where(rows, r1.rows))
    r2 = helpers.run_mem(shuffled(B, rng, [spec.LOCATIONS_SHEET]), S)
    if not r2.ok or entries_multiset(r2.rows) != entries_multiset(rows):
        fails.append("M2 shuffling the Locations rows changed the entries")
    free = [f"{n:03d}" for n in range(100, 999) if f"{n:03d}" not in TG_LIST and f"{n:03d}" not in forms]
    new = sorted(rng.sample(free, len(forms)))
    mapping = dict(zip(sorted(forms), new))
    r3 = helpers.run_mem(*renumbered(B, S, mapping))
    back = {v: k for k, v in mapping.items()}
    if not r3.ok or [[back.get(r[0], r[0])] + list(r[1:]) for r in r3.rows] != [list(r) for r in rows]:
        fails.append("M3 renumbering the forms changed more than the numbers")
    half = set(sorted(forms)[: len(forms) // 2])
    whole = per_form(rows)
    for part in (half, set(forms) - half):
        if not part:
            continue
        r4 = helpers.run_mem(*subset(B, S, part))
        if not r4.ok or any(per_form(r4.rows).get(f) != whole[f] for f in part):
            fails.append("M4 a form built on its own differs from the same form in the whole batch")
    r5 = helpers.run_mem(with_blank_rows(B, rng), with_blank_rows(S, rng))
    if not r5.ok or r5.rows != rows:
        fails.append("M5 empty rows changed the import" + _where(rows, r5.rows if r5.ok else []))
    B6, n6 = with_redundant_twins(B)
    if n6:
        r6 = helpers.run_mem(B6, S)
        if not r6.ok or r6.rows != rows:
            fails.append("M6 a normalized Yes/No equal to the original changed the import" + _where(rows, r6.rows))
    r7 = helpers.run_mem(upper_agents(B), S)
    if not r7.ok or [(r[0], r[1]) for r in r7.rows] != [(r[0], r[1]) for r in rows]:
        fails.append("M7 upper-casing the agent names changed how rows line up")
    r8 = helpers.run_mem(B, None)
    bmr_only = set(spec.STAGE2_SECTIONS) | {"226", "227"}
    keep = lambda rr: [list(r) for r in rr if r[2] not in bmr_only]
    if not r8.ok or keep(r8.rows) != keep(rows):
        fails.append("M8 without the SFC file, a section the BMR fills alone changed")
    r9 = helpers.run_mem(with_spaces(B, rng), with_spaces(S, rng))
    if not r9.ok or r9.rows != rows:
        fails.append("M9 cells holding only spaces changed the import" +
                     (_where(rows, r9.rows) if r9.ok else f": {[p.what for p in r9.problems][:2]}"))
    return fails


def _where(a, b):
    for x, y in zip(a, b):
        if x != y:
            return f" (first difference: form {x[0]} {x[1]} vs {y[0]} {y[1]})"
    return f" ({len(a)} vs {len(b)} rows)"


def run(batches=60, seed=20261201, files_every=10, verbose=False):
    """-> (number of batches, forms, failures [(seed, failure)])"""
    out, nforms = [], 0
    with tempfile.TemporaryDirectory() as td:
        for i in range(batches):
            s = seed + i
            rng = random.Random(s)
            B, S = gen(rng, nforms=rng.randint(3, 9))
            nforms += len(B["master"])
            try:
                fails = run_batch(B, S, rng, Path(td) / f"b{i}" if files_every and i % files_every == 0 else None)
            except Exception:
                fails = ["CRASH " + traceback.format_exc(limit=4).replace("\n", " | ")[-600:]]
            out += [(s, f) for f in fails]
            if verbose and fails:
                print(f"seed {s}: {fails[:3]}")
    return batches, nforms, out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261201
    t = time.time()
    batches, forms, fails = run(n, seed, verbose=True)
    kinds = collections.Counter(f.split(" ")[0] for _, f in fails)
    print(f"{batches} random batches, {forms} forms, {len(fails)} failures {dict(kinds)} in {time.time() - t:.0f} s")
    sys.exit(1 if fails else 0)
