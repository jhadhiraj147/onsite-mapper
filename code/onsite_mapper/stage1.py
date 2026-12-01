"""Stage 1: On Site sections 1-2E, plus the BMR answers stages 2 builds on (2F-3 gates, animal
species, BMR sharps), from the BMR 2025 workbook.

A port of the recovered stage-1 pipeline (stage1data/code/pipeline: stage.py, flatten.py, rules.py,
empty_tail.py), which On Site accepted. Rules are unchanged except where people's normalized columns
now carry what the pipeline used to work out itself:
  * yes/no: no hidden word list; a "<col> normalized" Yes/No decides, else the answer as written
    is read (bare token or leading Yes/No word), exactly as before for everything else;
  * agent rows of 2B.2 / Select Agent Toxins line up on the normalized agent name (column 1's
    "c1 normalized", else column 1), not on fuzzy name similarity; code 575 is that name;
  * Location Combined (section 5A) is left to stage 3, which builds it.
"""
from __future__ import annotations

import re
from collections import defaultdict

from . import refdata, spec

# ============================================================================ rules.py
def c(v):
    """a cell as text: newlines kept, runs of blanks collapsed, empty tag pairs and placeholder-only cells removed"""
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = str(v).replace('\r\n', '\n').replace('\r', '\n')
    s = re.sub(r'<(\w+)[^>]*>(\s|&nbsp;)*</\1>', '', s)
    s = re.sub(r'[ \t\xa0]+', ' ', s)
    s = re.sub(r' *\n *', '\n', s).strip()
    return s if re.sub(r'&nbsp;', ' ', re.sub(r'<[^>]+>', '', s)).strip() else ""


def cl(s):
    return re.sub(r'&nbsp;', ' ', re.sub(r'<[^>]+>', '', s)).strip()


def key(s):
    return re.sub(r'[^a-z0-9]', '', cl(s).lower())


NOANSWER = re.compile(r'(?i)^\s*(n/?a\.?|none|not applicable|-|—)\s*$')
BARE = re.compile(r'^\W*(yes|no|y|n|n/?a|n\.a\.?)\W*$', re.I)
NOINFO = re.compile(r'^\s*(n/?a|none|no|yes|not applicable)\s*[\.\!]?\s*$', re.I)


def yn(v):
    """Y/N of an answer: a bare token, then a leading yes/no word; anything else is undecided"""
    v = c(v)
    if not v:
        return ""
    k = key(v)
    if k in ('y', 'yes'):
        return 'Y'
    if k in ('n', 'no', 'na', 'n/a'):
        return 'N'
    w = cl(v).lower()
    hasy = bool(re.match(r'\W*(yes|y)\b', w))
    hasn = bool(re.match(r'\W*(no|n|n/?a)\b', w))
    if hasy and not re.search(r'\bno\b', w):
        return 'Y'
    if hasn and not re.search(r'\byes\b', w):
        return 'N'
    return v


def prose(raw):
    """the PI's wording beyond a bare yes/no / no-answer token"""
    raw = c(raw)
    return "" if (not raw or BARE.match(cl(raw)) or NOANSWER.match(cl(raw))) else raw


def informative(det):
    return bool(det) and not NOINFO.match(cl(det)) and not NOANSWER.match(cl(det))


def coding():
    X = refdata.coding_blocks()
    RT, RT2, OPEN, DESC = {}, {}, {}, {}
    for blk in X['sections'] + X['groups']:
        for it in blk['items']:
            cd = it['code']
            d = re.sub(r'<[^>]+>', '', it['desc'])
            if cd in RT:
                RT2.setdefault(cd, it['rt'])
                if RT[cd].startswith('Yes/No'):
                    OPEN.setdefault(cd, 'N' if re.search(r'if\s+no\b', d, re.I) else 'Y')
            else:
                RT[cd] = it['rt']
                DESC[cd] = d
    return X, RT, RT2, OPEN


# ============================================================================ stage.py
FIXEDLABEL = {'s2b_q3', 's2c_q6', 's2b_q6', 's2a1_q14', 's3_q5'}
TG_NONRODENT = {'021', '112', '134', '058'}     # the team's list for code 69 (a per-form rule; see D7)


def staged(book):
    """The staged model: {'master': (headers, rows), group slug: (headers, rows)} with c()'d values."""
    X, RT, RT2, OPEN = coding()
    isyn = lambda cd: RT.get(cd, '').startswith('Yes/No')
    ynlike = lambda cd: isyn(cd) or cd == '367'
    PLAN = refdata.stage1_plan()

    # ---------- source ----------
    D = {}
    for sn, (hdr, raw) in book.sheets.items():
        if sn == spec.LOCATIONS_SHEET:
            continue
        h = [c(x) for x in hdr]
        ci = [j for j, hh in enumerate(h) if re.fullmatch(r'c\d+', hh)]
        D[sn] = (h, [[c(x) for x in list(z)[:len(h)]] + [''] * len(h) for z in raw
                     if any(c(x) for x in z) and (sn == 'master' or not ci or any(c(z[j]) for j in ci if j < len(z)))])
    MH, MR = D['master']
    BMRS = [r[0].zfill(3) for r in MR if r[0]]

    def mval(bmr, q):
        if q not in MH:
            return ""
        i = MH.index(q)
        for r in MR:
            if r[0].zfill(3) == bmr:
                return r[i]
        return ""

    def rowsof(sn, bmr):
        if sn not in D:
            return []
        h, rs = D[sn]
        bi = h.index('bmr_number')
        out_ = [r for r in rs if r[bi].zfill(3) == bmr]
        if 'row_index' in h:
            ri = h.index('row_index')

            def _k(r):
                try:
                    return float(r[ri])
                except ValueError:
                    return float('inf')
            out_ = sorted(out_, key=_k)
        return out_

    def col(sn, r, cn):
        h, _ = D[sn]
        if cn not in h:
            return ""
        return r[h.index(cn)]

    def fixedrows(sn, bmr, rw):
        return [r for r in rowsof(sn, bmr) if c(col(sn, r, 'row_index')) == str(rw)]

    def twin(sn, cn):
        h, _ = D[sn]
        k = key(cn)
        for hh in h:
            if hh != cn and 'normali' in hh.lower() and re.sub(r"normali[sz]ed?'?", '', key(hh)) == k:
                return hh
        return None

    def mrow(bmr):
        for r in MR:
            if r[0].zfill(3) == bmr:
                return r
        return None

    def ynv(raw):
        raw = c(raw)
        if not raw:
            return "", ""
        if re.fullmatch(r'\d+', raw):
            return ('Y' if int(raw) > 0 else 'N'), ""
        v = yn(raw)
        det = prose(raw)
        if v not in ('Y', 'N'):
            return "", raw
        return v, det

    def val(code, raw):
        return ynv(raw) if ynlike(code) else (c(raw), "")

    def valt(code, sn, r, cn):
        if r is None or cn not in D[sn][0]:
            return "", ""
        raw = col(sn, r, cn)
        if not ynlike(code):
            return c(raw), ""
        tw = twin(sn, cn)
        tv = col(sn, r, tw) if tw else ""
        if tv and yn(tv) in ('Y', 'N'):
            return yn(tv), prose(raw)
        return ynv(raw)

    def join(*parts):
        seen = []
        for p in parts:
            if p and p not in seen:
                seen.append(p)
        return "\n".join(seen)

    def fixedval(code, sn, bmr, rw, cn):
        vals = [valt(code, sn, r, cn) for r in fixedrows(sn, bmr, rw)]
        if not vals:
            return "", ""
        if ynlike(code):
            ys = [v for v, _ in vals if v]
            v = 'Y' if 'Y' in ys else ('N' if 'N' in ys else "")
            return v, join(*[d for _, d in vals])
        return join(*[v for v, _ in vals]), join(*[d for _, d in vals])

    def fixedrow(bmr, sh, rix, cn):
        hit = [r for r in rowsof(sh, bmr) if c(col(sh, r, 'row_index')) == str(rix)]
        if not hit:
            return ""
        tw = twin(sh, cn)                                   # people's decision first
        return c(col(sh, hit[0], tw)) if (tw and c(col(sh, hit[0], tw))) else c(col(sh, hit[0], cn))

    # ---------- the team's targets ----------
    TGT = defaultdict(list)
    for p in PLAN:
        if p['target'] and p['exists']:
            TGT[p['code']].append((p['target'], p.get('row')))

    def pick(code):
        for t, row in TGT.get(code, []):
            if '.' in t:
                sn, cn = t.split('.', 1)
                if sn in D and cn in D[sn][0]:
                    return sn, cn, row
            elif t in D and t != 'master':
                return t, None, None
            elif t in MH:
                return 'master', t, None
        return None, None, None

    def name(sn, r):
        """the agent name a row lines up on (people's normalized name, else what the lab wrote)"""
        return c(col(sn, r, 'c1' + spec.TWIN_SUFFIX)) or c(col(sn, r, 'c1'))

    def content(sn, r):
        h, _ = D[sn]
        skip = {'c1'} if sn in FIXEDLABEL else set()
        return [r[j] for j, hh in enumerate(h) if re.fullmatch(r'c\d+', hh) and hh not in skip and r[j]
                and not NOANSWER.match(cl(r[j]))]

    def anyrows(bmr, *tabs):
        return any(content(t, r) for t in tabs for r in rowsof(t, bmr))

    def nrows(bmr, sn):
        return sum(1 for r in rowsof(sn, bmr) if content(sn, r))

    def has(bmr, q):
        v = c(mval(bmr, q))
        return bool(v) and not NOANSWER.match(cl(v))

    def sec_done(bmr, q, tabs):
        return 'Y' if (has(bmr, q) or anyrows(bmr, *tabs)) else 'N'

    def personnel(sn, bmr):
        u = list(dict.fromkeys(c(col(sn, r, 'c4')) for r in rowsof(sn, bmr) if c(col(sn, r, 'c4'))))
        return "" if not u else (u[0] if len(u) == 1 else "Lab/Core Personnel")

    def joinq(bmr, *qs):
        parts = [x for x in (c(mval(bmr, q)) for q in qs) if x]
        real = [x for x in parts if not NOANSWER.match(cl(x))]
        return " | ".join(real or parts[:1])

    def vol_gt10(bmr):
        v = c(mval(bmr, 's2a1_q4')).lower()
        m = re.search(r'(\d*\.?\d+)\s*(ml|l|liter|litre)', v)     # a number ('Dr. Lee' crashed [\d.]+)
        if not m:
            return ""
        n = float(m.group(1))
        n = n / 1000 if m.group(2) == 'ml' else n
        return 'Y' if n >= 10 else 'N'

    def gate_or_rows(code, bmr, q, tabs):
        """the form's yes/no box when answered (through its normalized column), else presence of rows"""
        if c(mval(bmr, q)) or c(col('master', mrow(bmr), q + spec.TWIN_SUFFIX)):
            return valt(code, 'master', mrow(bmr), q)
        return ('Y' if anyrows(bmr, *tabs) else 'N'), ""

    DER = {
        '77': lambda bmr, **k: sec_done(bmr, 's2b_q1', ('s2b_q2', 's2b_q5', 's2b_q9', 's2b_q10')),
        '229': lambda bmr, **k: sec_done(bmr, 's2c_q1', ('s2c_q2', 's2c_q3', 's2c_q5')),
        '230': lambda bmr, **k: sec_done(bmr, 's2d_q1', ('s2d_q5', 's2d_q7', 's2d_q9', 's2d_q11')),
        '231': lambda bmr, **k: sec_done(bmr, 's2e_q1', ('s2e_q2', 's2e_q4', 's2e_q6')),
        '127': lambda bmr, **k: 'Y' if anyrows(bmr, 's2b_q10') else 'N',
        '368': lambda bmr, **k: vol_gt10(bmr),
        '604': lambda bmr, **k: ("" if not c(mval(bmr, 's2a1_q9')) else (
            'Y' if (NOANSWER.match(cl(c(mval(bmr, 's2a1_q9')))) or re.match(
                r'(?i)\W*(n/?a|none|not applicable)\b', cl(c(mval(bmr, 's2a1_q9'))))) else 'N')),
        '618': lambda bmr, row=None, **k: 'Y' if row is not None and c(col('s2c_q2', row, 'c4')) else 'N',
        '183': lambda bmr, **k: personnel('s2d_q11', bmr),
        '678': lambda bmr, **k: personnel('s2d_q11', bmr),
        '200': lambda bmr, **k: personnel('s2e_q6', bmr),
        '30': lambda bmr, **k: joinq(bmr, 's2a1_q3', 's2a1_q13'),
        '575': lambda bmr, row=None, **k: name('s2b_q2', row) if row is not None else "",
        '571': lambda bmr, **k: 'Y' if 'Y' in (yn(fixedrow(bmr, 's2a1_q14', '4', 'c2')),
                                             yn(fixedrow(bmr, 's2a1_q14', '5', 'c2'))) else 'N',
        '68': lambda bmr, **k: 'Y' if 'Y' in (yn(fixedrow(bmr, 's2a1_q14', '4', 'c2')),
                                            yn(fixedrow(bmr, 's2a1_q14', '5', 'c2'))) else 'N',
        '69': lambda bmr, **k: 'Y' if bmr in TG_NONRODENT else 'N',
    }
    # derived yes/no that already come as (value, follow-up): the form's box, else presence of rows
    DERV = {
        '182': lambda bmr: gate_or_rows('182', bmr, 's2d_q10', ('s2d_q11',)),
        '677': lambda bmr: gate_or_rows('677', bmr, 's2d_q10', ('s2d_q11',)),
        '199': lambda bmr: gate_or_rows('199', bmr, 's2e_q5', ('s2e_q6',)),
    }
    DERQ = {'162': 's2d_q3', '566': 's2d_q3', '293': 's2d_q6', '367': 's3_q3', '102': 's2b_q4'}
    GROUPDETAIL = {'176': ('s2d_q9', 'c4'), '618': ('s2c_q2', 'c4'), '566': ('master', 's2d_q3')}
    CORE = {'s2d_q11', 's2e_q6'}

    def corelines(sn, bmr, cn):
        rows_ = [r for r in rowsof(sn, bmr) if content(sn, r)]
        if not rows_:
            return ""

        def line(r):
            v = c(col(sn, r, cn))
            core = c(col(sn, r, 'c2')) if cn != 'c2' else ""
            fmt = cl(c(col(sn, r, 'c1')))
            if cn == 'c2':
                return v
            head = " – ".join(x for x in (fmt, core) if x)
            return f"{head}: {v}" if (head and v) else (v or head)
        if len(rows_) == 1:
            return line(rows_[0])
        return "\n".join(line(r) for r in rows_ if c(col(sn, r, cn)) or c(col(sn, r, 'c2')))

    COREDETAIL = {'182': ('s2d_q11', 'c3'), '677': ('s2d_q11', 'c3'), '199': ('s2e_q6', 'c3')}
    DUAL = {'s2b_q3': {'1': ['86', '553'], '2': ['88', '554'], '3': ['90'], '4': ['92'], '5': ['94'], '6': ['96'],
                       '7': ['98', '100'], '8': ['371'], '9': ['257']},
            's2c_q6': {'1': ['151'], '2': ['152'], '3': ['153'], '4': ['154'], '5': ['155'], '6': ['156'], '7': ['157']}}
    DU = {cd: (sh, rix) for sh, mp in DUAL.items() for rix, cds in mp.items() for cd in cds}
    CONST = {'744': 'N', '764': 'No'}

    out = {}

    def slug(lab):
        return re.sub(r'[^A-Za-z0-9]+', '_', re.sub(r'\s*\(Question Group\)', '', lab)).strip('_')[:31]

    def emit(nm, keys, items, rows):
        codes = [it['code'] for it in items]
        dets = [cd for cd in codes if any(r.get(cd + '_detail') for r in rows)]
        hs = keys + codes + [cd + '_detail' for cd in dets]
        out[nm] = (hs, [[c(r.get(h, "")) for h in hs] for r in rows])

    def setv(row, code, v, det=""):
        # the PI wrote more than yes/no on a gated question: open the gate so On Site keeps the wording
        if code in OPEN and code != '364' and informative(det):
            v = OPEN[code]
        if v != "" and v is not None:
            row[code] = v
        if det:
            row[code + '_detail'] = join(row.get(code + '_detail', ''), det)

    # ---- master ----
    mitems, seen = [], set()
    for s in X['sections']:
        for it in s['items']:
            if it['code'] not in seen:
                seen.add(it['code'])
                mitems.append(it)
    rows = []
    for bmr in BMRS:
        row = {'bmr_number': bmr}
        for it in mitems:
            code = it['code']
            v = det = ""
            if code in DERQ:
                v, det = valt(code, 'master', mrow(bmr), DERQ[code])
            elif code in DERV:
                v, det = DERV[code](bmr)
            elif code in DER:
                v, det = val(code, DER[code](bmr))
            elif code in CONST:
                v = CONST[code]
            elif code in DU:
                sh, rix = DU[code]
                hit = [r for r in rowsof(sh, bmr) if c(col(sh, r, 'row_index')) == rix]
                if hit:
                    v, det = valt(code, sh, hit[0], 'c2')
                    det = join(det, c(col(sh, hit[0], 'c3')))
            else:
                sn, cn, rw = pick(code)
                if sn == 'master':
                    v, det = valt(code, 'master', mrow(bmr), cn)
                elif sn and cn and rw:
                    v, det = fixedval(code, sn, bmr, rw, cn)
                elif sn and cn is None:
                    n = nrows(bmr, sn)
                    v = ('Y' if n else 'N') if isyn(code) else ((n or "") if RT.get(code, '').startswith('Question Group') else "")
                elif sn and cn:
                    v = ('Y' if nrows(bmr, sn) else 'N') if isyn(code) else ""
            if code in GROUPDETAIL and GROUPDETAIL[code][0] == 'master':
                det = join(det, c(mval(bmr, GROUPDETAIL[code][1])))
            setv(row, code, v, det)
        rows.append(row)
    emit("master", ["bmr_number"], mitems, rows)

    # ---- groups ----
    PRIMARY = {'2.5': 's2a1_q5', '2.6': 's2a1_q6', '2.7': 's2a1_q7', '2.11': 's2a1_q12', '2.14': 's2a1_q17',
               '2B.2': 's2b_q2', 'Select Agent Toxins': 's2c_q2', '2D.4': 's2d_q5', '2D.6': 's2d_q9',
               '2E.2': 's2e_q2', 'Animals: 13a.1': 's2a1_q14', 'Animals: 13b.1': 's2a1_q14',
               'Animals: 13c.1': 's2a1_q14'}
    FIXEDROW = {'Animals: 13a.1': '1', 'Animals: 13b.1': '2', 'Animals: 13c.1': '3'}
    for g in X['groups']:
        lab = g['label']
        nm = slug(lab)
        keys = ["bmr_number", "row_index"] + (["context"] if lab.startswith('Sharps') else [])
        seen = set()
        items = [it for it in g['items'] if not (it['code'] in seen or seen.add(it['code']))]
        rows = []
        if lab.startswith('Location Combined'):
            continue                                     # section 5A: stage 3
        if lab.startswith('Sharps'):
            cmap = {'609': 'c1', '610': 'c2', '611': 'c3', '612': 'c4', '613': 'c4'}
            for bmr in BMRS:
                idx = 0
                for ctx, sn in (('2D', 's2d_q7'), ('2E', 's2e_q4')):
                    for r in rowsof(sn, bmr):
                        idx += 1
                        row = {'bmr_number': bmr, 'row_index': idx, 'context': ctx}
                        for it in items:
                            cn = cmap.get(it['code'])
                            if cn and cn in D[sn][0]:
                                if it['code'] == '613':
                                    setv(row, '613', prose(col(sn, r, cn)))
                                else:
                                    setv(row, it['code'], *valt(it['code'], sn, r, cn))
                        rows.append(row)
            emit(nm, keys, items, rows)
            continue
        base = next((v for k, v in PRIMARY.items() if lab.startswith(k)), None)
        if not base:
            continue
        fx = next((v for k, v in FIXEDROW.items() if lab.startswith(k)), None)
        sibtabs = []
        for it in items:
            sn, cn, rw = pick(it['code'])
            if sn and cn and sn not in ('master', base) and sn not in CORE and sn not in sibtabs:
                sibtabs.append(sn)
        for bmr in BMRS:
            prs = [r for r in rowsof(base, bmr) if content(base, r)]
            if fx:
                prs = [r for r in prs if c(col(base, r, 'row_index')) == fx]

            def score(bsn, a, ssn, b):
                """agent rows line up when their names (normalized, else as written) are the same"""
                ka, kb = key(name(bsn, a)), key(name(ssn, b))
                if not ka or not kb or NOANSWER.match(cl(name(bsn, a))) or NOANSWER.match(cl(name(ssn, b))):
                    return 0.0
                return 1.0 if ka == kb else 0.0

            specs = [(pr, {}, None) for pr in prs]
            leftovers = []
            for sn in sibtabs:
                sib = rowsof(sn, bmr)
                taken = set()
                pairs = sorted(((score(base, pr, sn, r), i, j) for i, (pr, _, _) in enumerate(specs)
                                for j, r in enumerate(sib)), key=lambda x: (-x[0], x[1], x[2]))
                for sc, i, j in pairs:
                    if sc <= 0:
                        break
                    pr, srows, _ = specs[i]
                    r = sib[j]
                    if srows.get(sn) is not None or id(r) in taken:
                        continue
                    srows[sn] = r
                    taken.add(id(r))
                # one answered row that names no agent of this form (e.g. 'all pathogens') applies to every agent;
                # with no agent at all it is a row of its own below (stage 1 lost it: no 2025 form had this case)
                if prs and len(sib) == 1 and content(sn, sib[0]) and not any(score(base, p, sn, sib[0]) > 0 for p in prs):
                    for pr, srows, _ in specs:
                        if srows.get(sn) is None:
                            srows[sn] = sib[0]
                    taken.add(id(sib[0]))
                for r in sib:                            # sibling rows that matched nothing still carry answers
                    if id(r) not in taken and content(sn, r):
                        leftovers.append((None, {sn: r}, sn))
            specs += leftovers
            for idx, (pr, srows, left) in enumerate(specs, 1):
                row = {'bmr_number': bmr, 'row_index': idx}
                for it in items:
                    code = it['code']
                    v = det = ""
                    if left and code == '575':
                        v = name(left, srows[left])
                    elif code == '127' and lab.startswith('2B.2'):
                        v = 'Y' if (srows.get('s2b_q10') is not None and content('s2b_q10', srows['s2b_q10'])) \
                            or left == 's2b_q10' else 'N'
                    elif code in DERQ:
                        v, det = valt(code, 'master', mrow(bmr), DERQ[code])
                    elif code in DERV:
                        v, det = DERV[code](bmr)
                    elif code in DER:
                        v, det = val(code, DER[code](bmr, row=pr))
                    elif code == '636':
                        v = corelines('s2e_q6', bmr, 'c2')
                    else:
                        sn, cn, rw = pick(code)
                        if sn == base and cn:
                            v, det = valt(code, base, pr, cn)
                        elif sn in srows and cn:
                            v, det = valt(code, sn, srows[sn], cn)
                        elif sn == 'master' and cn:
                            v, det = valt(code, 'master', mrow(bmr), cn)
                        elif sn and cn and rw:
                            v, det = fixedval(code, sn, bmr, rw, cn)
                        elif sn and cn is None and isyn(code):
                            v = 'Y' if anyrows(bmr, sn) else 'N'
                    if code in GROUPDETAIL:
                        sh2, cn2 = GROUPDETAIL[code]
                        dv = ""
                        if sh2 == 'master':
                            dv = c(mval(bmr, cn2))
                        elif sh2 == base and pr is not None:
                            dv = c(col(base, pr, cn2))
                        elif sh2 in srows and srows[sh2] is not None:
                            dv = c(col(sh2, srows[sh2], cn2))
                        det = join(dv, det)
                    if code in COREDETAIL:
                        det = join(det, corelines(COREDETAIL[code][0], bmr, COREDETAIL[code][1]))
                    setv(row, code, v, det)
                if fx and not any(k not in keys for k in row):
                    continue                             # fixed animal row with nothing answered: no group row
                rows.append(row)
        emit(nm, keys, items, rows)
    return out, BMRS


# ============================================================================ flatten.py + empty_tail.py
TAIL = {'227', '201', '209', '230', '210', '205'}       # the 27 Oct decision: present but empty
CTX = {'2D': '2D: Human-Derived Materials', '2E': '2E: Non-Human Primate-Derived'}


def target_cols(code, RT):
    rt = RT.get(code, '')
    if code == '667':
        return ['Radio Button (QC 667 only)']
    if code == '106':
        return ['Number (QC 106 only)']
    if rt.startswith('Yes/No'):
        return ['yes_no']
    if rt == 'Text':
        return ['Text']
    if rt == 'Text (short)':
        return ['Text_Short']
    if rt == 'Checklist':
        return ['Checklist']
    if rt == 'Custom Dropdown':
        return ['custom_ddl']
    if rt == 'System Dropdown':
        return ['dropdown_description']
    if rt == 'User Defined Locations':
        return ['user_defined_locations']
    if rt == 'User Defined Workers':
        return ['user_defined_workers']
    if rt == 'Single Location':
        return ['single_location']
    if rt == 'Signature Verification':
        return ['single_worker']
    if rt == 'Text, Attachment':
        return ['Text']
    if rt.startswith('Attachment'):
        return ['attachment_name']
    return []


def flatten(DATA, BMRS):
    X, RT, RT2, OPEN = coding()
    slug = lambda lab: re.sub(r'[^A-Za-z0-9]+', '_', re.sub(r'\s*\(Question Group\)', '', lab)).strip('_')[:31]
    SHEET = {}
    for blk in X['sections']:
        for it in blk['items']:
            SHEET.setdefault(it['code'], 'master')
    for blk in X['groups']:
        for it in blk['items']:
            SHEET.setdefault(it['code'], slug(blk['label']))
    COLS = list(refdata.template_header())
    assert COLS == spec.OUTPUT_HEADER, "On Site template header changed"
    IDX = {h: i for i, h in enumerate(COLS)}
    REF = refdata.ask_order()
    mh, mr = DATA['master']
    mrow = {r[0]: r for r in mr if r[0]}

    def mget(bmr, code):
        if code not in mh:
            return ""
        r = mrow.get(bmr)
        return r[mh.index(code)] if r else ""
    grp = defaultdict(lambda: defaultdict(list))
    for sn, (h, rs) in DATA.items():
        if sn != 'master':
            for r in rs:
                grp[sn][r[0]].append(r)
    out = []
    for bmr in BMRS:
        for code, sec, _ in REF:
            sheet = SHEET.get(code)
            tc = target_cols(code, RT)
            if sheet == 'master' or sheet is None:
                vals = [(code, mget(bmr, code), mget(bmr, f"{code}_detail"), "")]
            else:
                rs = grp.get(sheet, {}).get(bmr, [])
                h, _ = DATA.get(sheet, ([], []))
                if not rs:
                    vals = [(code, "", "", "")]
                else:
                    vals = []
                    dcl = f"{code}_detail"
                    for r in rs:
                        ri = r[h.index('row_index')] if 'row_index' in h else ''
                        vals.append((f"{code}.{ri}" if ri else code, r[h.index(code)] if code in h else "",
                                     r[h.index(dcl)] if dcl in h else "", r[h.index('context')] if 'context' in h else ""))
            for qc, v, det, ctx in vals:
                row = [None] * len(COLS)
                row[IDX['Unique Form #']] = bmr
                row[IDX['question_code']] = str(qc)
                row[IDX['Section Code']] = sec
                if ctx:
                    row[IDX[COLS[3]]] = CTX.get(ctx, ctx)
                if v and tc:
                    if tc == ['yes_no'] and v not in ('Y', 'N'):
                        row[IDX['Text']] = v                       # not a clean yes/no: keep the wording
                    elif tc == ['Number (QC 106 only)'] and not re.fullmatch(r'\d+(\.0+)?', v):
                        row[IDX['Text']] = v
                    else:
                        for t in tc:
                            row[IDX[t]] = int(float(v)) if t == 'Number (QC 106 only)' else v
                if det:
                    dc = 'Text_Short' if RT2.get(code, RT.get(code, '')) == 'Text (short)' else 'Text'
                    row[IDX[dc]] = det
                out.append(row)
    return out


def empty_tail(rows):
    """sections 4B, 5A, 5B, 6: one bare row per code, nothing filled (27 Oct decision)"""
    out = []
    for r in rows:
        if r[2] in TAIL:
            base, dot, suf = str(r[1]).partition('.')
            if dot and suf != '1':
                continue
            out.append([r[0], base, r[2], r[3]] + [None] * (len(r) - 4))
        else:
            out.append(r)
    return out


def run(book) -> list:
    """BMR workbook -> stage-1 Import rows, forms in number order, each form in On Site's ask order."""
    DATA, BMRS = staged(book)
    rows = empty_tail(flatten(DATA, BMRS))
    order = {b: i for i, b in enumerate(sorted(BMRS))}
    return sorted(rows, key=lambda r: order[r[0]])          # stable: ask order kept inside a form
