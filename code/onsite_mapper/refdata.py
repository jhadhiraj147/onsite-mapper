"""Frozen reference data shipped with the mapper (On Site's template and coding sheet, the location
question list On Site exported, stage 1's resolved mapping, the building-code table).

Each loader parses its file exactly the way the stage that used it did, so behavior is unchanged.
"""
from __future__ import annotations

import collections
import functools
import json
import re
from pathlib import Path

import openpyxl

DATA = Path(__file__).resolve().parent / "data"
TEMPLATE_X = DATA / "onsite_template.xlsx"
CODING_X = DATA / "onsite_coding.xlsx"
LOCQ_X = DATA / "onsite_location_questions.xlsx"
PLAN_JSON = DATA / "stage1_plan.json"
BUILDINGS_JSON = DATA / "buildings.json"


def _c(v):
    if v is None:
        return ""
    return re.sub(r"\s+", " ", str(v)).strip()


def _s(v):
    return "" if v is None else str(v).strip()


@functools.lru_cache(maxsize=None)
def template_header() -> tuple:
    wb = openpyxl.load_workbook(TEMPLATE_X, data_only=True)
    h = tuple(_c(x.value) for x in wb["Blank Import Template"][1])
    wb.close()
    return h


@functools.lru_cache(maxsize=None)
def ask_order() -> tuple:
    """(code, section code, section name) in On Site's ask order."""
    wb = openpyxl.load_workbook(TEMPLATE_X, data_only=True)
    rows = [[_c(x) for x in z] for z in wb["Reference-Sections in Ask Order"].iter_rows(values_only=True)][1:]
    wb.close()
    return tuple((r[1], r[2], r[3]) for r in rows)


def sections_in_order() -> list:
    out = []
    for _, sec, _ in ask_order():
        if sec not in out:
            out.append(sec)
    return out


def order_by_section(sections) -> "collections.OrderedDict[str, list]":
    """section -> codes in ask order, for the given sections (stage 2/3 load_template)."""
    order = collections.OrderedDict((k, []) for k in sections)
    for code, sec, _ in ask_order():
        if sec in order:
            order[sec].append(code)
    return order


@functools.lru_cache(maxsize=None)
def section_names() -> dict:
    names = {}
    for _, sec, name in ask_order():
        names.setdefault(sec, name)
    return names


@functools.lru_cache(maxsize=None)
def coding_blocks() -> dict:
    """On Site's coding sheet as blocks (sections and question groups), exactly as stage 1 parsed it."""
    wb = openpyxl.load_workbook(CODING_X, read_only=True, data_only=True)
    blocks, cur = [], None
    for r in wb["Sheet1"].iter_rows(values_only=True):
        v = [_c(x) for x in r] + [""] * 4
        if v[0] and not v[1] and not v[2]:
            cur = {"label": v[0], "is_group": "(Question Group)" in v[0], "items": []}
            blocks.append(cur)
            continue
        if not v[1] and not v[2] or cur is None:
            continue
        cur["items"].append({"code": v[1], "desc": v[2], "rt": v[3]})
    wb.close()
    return {"sections": [b for b in blocks if not b["is_group"]],
            "groups": [b for b in blocks if b["is_group"]]}


@functools.lru_cache(maxsize=None)
def coding_types() -> dict:
    """code -> [response types] (every coding row; stage 2's reading)."""
    wb = openpyxl.load_workbook(CODING_X, data_only=True)
    rt = collections.defaultdict(list)
    for r in wb["Sheet1"].iter_rows(min_row=2, values_only=True):
        if _s(r[1]):
            rt[_s(r[1])].append(_s(r[3]))
    wb.close()
    return dict(rt)


@functools.lru_cache(maxsize=None)
def location_questions() -> tuple:
    """On Site's own export of the Location Combined questions: (types by code, options by code)."""
    wb = openpyxl.load_workbook(LOCQ_X, read_only=True)
    rt, opts, cur = {}, collections.defaultdict(list), None
    for r in list(wb.worksheets[0].iter_rows(values_only=True))[2:]:
        if _s(r[1]):
            cur = _s(r[1])
            rt[cur] = [t.strip() for t in _s(r[3]).split(",")]
        if _s(r[4]):
            opts[cur].append(_s(r[4]))
    wb.close()
    return rt, dict(opts)


@functools.lru_cache(maxsize=None)
def stage1_plan() -> list:
    return json.load(open(PLAN_JSON))


@functools.lru_cache(maxsize=None)
def building_codes() -> frozenset:
    """the team's building table (every code stage 3 sent is in it)"""
    return frozenset(json.load(open(BUILDINGS_JSON))["buildings"].values())
