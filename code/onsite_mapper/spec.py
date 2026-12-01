"""The mapper's fixed input and output definitions.

Input = the extractor's two workbooks (bmr_v2025.xlsx, sfc.xlsx) in exactly the exporter's layout,
plus a FIXED set of additions where people do the normalizing:

  * "<column> normalized" columns, each placed immediately right of the column it normalizes.
    Blank means "the original is already fine"; a value replaces the original for the mapper.
  * one "Locations" sheet in the BMR workbook: one row per room for every location cell.

Nothing else may be added, renamed, moved or deleted. Every addition below exists because a stage
that On Site accepted read that value (stage 1, 2 or 3); the human guide is
"normalized input template/README.md".
"""
from __future__ import annotations

import functools
import json
from pathlib import Path

# the extractor's own layout (sheets, headers, hover text, field kinds), frozen from its registry
LAYOUTS_JSON = Path(__file__).resolve().parent / "data" / "export_layouts.json"

TWIN_SUFFIX = " normalized"

# --------------------------------------------------------------------------- normalized columns
# kind -> what people write in the normalized column (shown as the header's hover text)
KINDS = {
    "yes_no": "Yes or No. Leave blank when the original already is a plain Yes or No.",
    "agent": "The agent's name, written identically in every 2B/2C table where the agent appears "
             "(the mapper lines rows up on this name). Blank = use the original.",
    "device_type": "Device type(s): Freezers, Refrigerators, Cold Rooms, Dewars (comma-separated). "
                   "Blank = Other.",
    "space": "On Site option: Assigned to PI Only, or Shared. Blank = read from the original.",
    "species": "On Site species name, e.g. Mouse, Rat, Zebrafish. Blank = use the original.",
    "route": "On Site route wording, e.g. Intracranial injection. Blank = use the original.",
    "housing": "On Site facility name, e.g. VGER. Blank = use the original.",
    "toxin": "On Site toxin name, e.g. Tetrodotoxin (TTX). Blank = use the original.",
    "protocol": "IACUC protocol number(s) only, e.g. M2000052 (several: comma-separated).",
    "tick": "X when the box is ticked, blank when not.",
    "containment": "Only on the 'Will you be using a BSC?' row: Yes or No; an answer that differs by "
                   "room may stay as written (e.g. Yes for 7144A; No for 7100B). Other rows: blank.",
}

# (sheet, source column) -> kind.  BMR 2025 workbook.
BMR_NORMALIZED: dict[tuple[str, str], str] = {
    **{("master", q): "yes_no" for q in (
        "s1_q15", "s1_q16", "s2a1_q2", "s2a1_q15", "s2b_q4", "s2c_q4", "s2d_q2", "s2d_q3",
        "s2d_q4", "s2d_q6", "s2d_q8", "s2d_q10", "s2e_q3", "s2e_q5", "s3_q3", "s3_q6")},
    ("s2a1_q5", "c2"): "yes_no",
    ("s2a1_q14", "c2"): "yes_no",
    ("s2b_q2", "c1"): "agent",
    ("s2b_q3", "c2"): "yes_no",
    ("s2b_q5", "c1"): "agent",
    ("s2b_q5", "c4"): "yes_no",
    ("s2b_q6", "c2"): "yes_no",
    ("s2b_q9", "c1"): "agent",
    ("s2b_q10", "c1"): "agent",
    ("s2c_q2", "c1"): "agent",
    ("s2c_q5", "c1"): "agent",
    ("s2c_q6", "c2"): "yes_no",
    ("s2d_q7", "c4"): "yes_no",
    ("s2d_q9", "c3"): "yes_no",
    ("s2d_q9", "c6"): "yes_no",
    ("s3_q1", "c2"): "space",
    ("s3_q2", "c1"): "device_type",
    ("s3_q2", "c3"): "yes_no",
    ("s3_q2", "c6"): "yes_no",
}

# SFC workbook.
SFC_NORMALIZED: dict[tuple[str, str], str] = {
    ("master", "s1_q2"): "species",
    ("master", "s1_q8"): "yes_no",
    ("master", "s1_q10"): "yes_no",
    ("master", "s2_q2"): "species",
    ("master", "s2_q9"): "yes_no",
    ("master", "s3_q6"): "species",
    ("master", "s4_q4"): "toxin",
    ("s1_q12", "c1"): "protocol",
    ("s1_q12", "c5"): "yes_no",
    ("s1_q12", "c6"): "yes_no",
    **{("s1_q14", f"c{i}"): "tick" for i in range(3, 8)},
    ("s1_q15", "c2"): "containment",
    ("s1_q15", "c3"): "containment",
    ("s2_q13", "c1"): "protocol",
    ("s2_q13", "c3"): "route",
    **{("s2_q15", f"c{i}"): "tick" for i in range(3, 8)},
    ("s2_q16", "c2"): "containment",
    ("s2_q16", "c3"): "containment",
    ("s3_q9", "c7"): "route",
    ("s5_q5", "c2"): "species",
    ("s5_q5", "c5"): "housing",
    ("s6_q5", "c2"): "species",
}

NORMALIZED = {"bmr_v2025": BMR_NORMALIZED, "sfc": SFC_NORMALIZED}
DEVICE_TYPES = ("Freezers", "Refrigerators", "Cold Rooms", "Dewars")   # stage 3's storage gates 343/360/344/356

# --------------------------------------------------------------------------- Locations sheet
LOCATIONS_SHEET = "Locations"
LOCATIONS_COLUMNS = ["bmr_number", "sheet", "row_index", "column", "original_entry",
                     "building_code", "room"]
LOCATION_CELLS = [("s3_q1", "c1"), ("s3_q2", "c2")]       # S3 Q1 lab rooms, S3 Q2 storage location
LOCATIONS_HELP = {
    "bmr_number": "Form number (filled by the tool).",
    "sheet": "Sheet of the location cell (filled by the tool).",
    "row_index": "Row of the location cell (filled by the tool).",
    "column": "Column of the location cell (filled by the tool).",
    "original_entry": "What the lab wrote (filled by the tool; do not edit).",
    "building_code": "On Site building code, e.g. 23C, 269, SC5. Leave blank only when the building "
                     "has no On Site code: the lab's entry is then sent as written.",
    "room": "Room as On Site writes it, e.g. V3275, 9415, 5614, or the name of a corridor/floor. "
            "A cell naming several rooms: copy the row once per room.",
}

# --------------------------------------------------------------------------- output
OUTPUT_HEADER = [
    "Unique Form #", "question_code", "Section Code",
    "Section Name (indicate the main section the sharps questions are in)",
    "yes_no", "Text", "Text_Short", "Checklist", "single_worker", "single_location", "custom_ddl",
    "system_ddl", "dropdown_description", "user_defined_locations", "user_defined_workers", "Date",
    "Radio Button (QC 667 only)", "Number (QC 106 only)", "attachment_name",
]
STAGE2_SECTIONS = ["218", "224", "232", "220", "219", "225", "233", "221", "211", "234", "212",
                   "239", "240", "216", "237", "238", "217", "235", "236", "241", "242", "243", "231"]
STAGE3_SECTIONS = ["226", "227", "201", "209"]
EMPTY_SECTIONS = ["230", "210", "205"]       # 5B Personnel and 6 PI Acknowledgment: bare rows


def section_owner(sec: str) -> int:
    if sec in STAGE2_SECTIONS:
        return 2
    if sec in STAGE3_SECTIONS:
        return 3
    return 1


# --------------------------------------------------------------------------- layouts
@functools.lru_cache(maxsize=None)
def _layouts() -> dict:
    return json.load(open(LAYOUTS_JSON, encoding="utf-8"))


def export_layout(folder: str) -> dict[str, list[str]]:
    """The exporter's own layout: sheet -> header list."""
    return {sn: list(h) for sn, h in _layouts()[folder]["sheets"].items()}


def export_notes(folder: str) -> dict[str, dict[str, str]]:
    """The hover text the exporter puts on each header (the printed question): sheet -> column -> text."""
    return _layouts()[folder]["notes"]


def work_layout(folder: str) -> dict[str, list[str]]:
    """The fixed mapper input: the export layout with the normalized columns inserted."""
    norm = NORMALIZED[folder]
    out = {}
    for sheet, hdr in export_layout(folder).items():
        h = []
        for col in hdr:
            h.append(col)
            if (sheet, col) in norm:
                h.append(col + TWIN_SUFFIX)
        out[sheet] = h
    for (sheet, col) in norm:
        assert col in export_layout(folder)[sheet], f"{folder}: {sheet}.{col} is not an export column"
    if folder == "bmr_v2025":
        out[LOCATIONS_SHEET] = list(LOCATIONS_COLUMNS)
    return out


def table_kinds(folder: str) -> dict[str, dict]:
    """master field name -> its record in the extractor's registry (kind, section, printed number, label)."""
    return _layouts()[folder]["fields"]
