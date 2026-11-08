"""Time-aware re-ranking for current-state and explicit as-of questions (idea ledger #20; parameters fixed before
any result: top-K 30, boost 0.5, after-cutoff penalty 0.5).

"What is the title of the walkthrough right now?" wants the newest of several versions; "As of 19 May 2026, how did
X work?" wants the newest version on or before that date. Keyword and dense ranking ignore time, so an older
version with more matching words can outrank the current one and fill the pack. This re-orders only the top 30
candidates; nothing is removed.
"""
import re
from datetime import date

CUE = re.compile(r"\b(?:current(?:ly)?|at present|nowadays|today|right now|at this point|most recent(?:ly)?|latest|"
                 r"these days|still|now)\b", re.I)
_M = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov',
                                        'dec'])}
_MON = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?"
DATE = (r"(\d{4}-\d\d-\d\d|\d{1,2}\s+" + _MON + r"\s+\d{4}|" + _MON + r"\s+\d{1,2},?\s+\d{4}|" + _MON + r"\s+\d{4}|"
        r"\d{4}/\d\d/\d\d)")
ASOF = re.compile(r"\b(?:as of|before|until|by|prior to)\s+" + DATE, re.I)
TAG_DATE = re.compile(r'\[L\d+ (\d{4}-\d\d-\d\d)')


def _last_day(y, m):
    return (date(y + (m == 12), m % 12 + 1, 1) - date(y, m, 1)).days


def parse_date(s):
    s = s.strip().lower().replace(',', '')
    m = re.fullmatch(r'(\d{4})[-/](\d\d)[-/](\d\d)', s)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.fullmatch(r'(\d{1,2})\s+([a-z]+)\.?\s+(\d{4})', s)
    if m and m.group(2)[:3] in _M:
        return date(int(m.group(3)), _M[m.group(2)[:3]], int(m.group(1)))
    m = re.fullmatch(r'([a-z]+)\.?\s+(\d{1,2})\s+(\d{4})', s)
    if m and m.group(1)[:3] in _M:
        return date(int(m.group(3)), _M[m.group(1)[:3]], int(m.group(2)))
    m = re.fullmatch(r'([a-z]+)\.?\s+(\d{4})', s)
    if m and m.group(1)[:3] in _M:
        y, mo = int(m.group(2)), _M[m.group(1)[:3]]
        return date(y, mo, _last_day(y, mo))
    return None


def intent(question):
    """('asof', cutoff date) | ('latest', None) | (None, None)"""
    m = ASOF.search(question or '')
    if m:
        d = parse_date(m.group(1))
        if d:
            return 'asof', d
    if CUE.search(question or ''):
        return 'latest', None
    return None, None


def doc_date(doc):
    if not doc:
        return None
    if doc.get('kind') == 'record' and doc.get('rec'):
        v = (doc['rec'].get('valid_from') or '')[:10]
    else:
        m = TAG_DATE.search(doc.get('text') or '')
        v = m.group(1) if m else ''
    try:
        return date.fromisoformat(v) if v else None
    except ValueError:
        return None


def rerank(ranked, docs, mode, cutoff, k=30, alpha=0.5, penalty=0.5):
    head = ranked[:k]
    dates = {d: doc_date(docs.get(d)) for d in head}
    known = [x for x in dates.values() if x]
    pool = [x for x in known if mode != 'asof' or x <= cutoff]
    if not pool:
        return ranked
    lo, hi = min(pool), max(pool)
    span = max(1, (hi - lo).days)
    scored = []
    for i, d in enumerate(head):
        sc = 1.0 / (60 + i)
        dt = dates.get(d)
        if dt:
            if mode == 'asof' and dt > cutoff:
                sc *= penalty
            else:
                sc *= 1 + alpha * max(0, (dt - lo).days) / span
        scored.append((sc, -i, d))
    scored.sort(reverse=True)
    return [d for _, _, d in scored] + ranked[k:]
