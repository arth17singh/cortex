"""Rule-based decomposition of multi-event questions into one sub-query per event (idea ledger #17).

"How many days passed between the day I bought the racket and the day I received it?" names two events; each
needs its own evidence, which usually sits in a different session. One query ranks passages by the words of both
events at once, so the event with the rarer words wins both slots. Sub-queries let each event get its own ranked
list, fused by reciprocal rank fusion with the question (cortex_search.search adds them like alternatives).
Deterministic, no model call. Returns [] unless at least two events are found.
"""
import re

LEAD = (r"(?:the\s+(?:first\s+|last\s+)?(?:day|time|date|week|weekend|month|night|morning|evening|moment)\s+"
        r"(?:when\s+|that\s+|on\s+which\s+)?|when\s+|that\s+)")
_STRIP_LEAD = re.compile(r'^\s*' + LEAD, re.I)
_STRIP_I = re.compile(r"^\s*(?:i|i've|i'd|i'm|we|my)\s+", re.I)


def _clean(part):
    p = _STRIP_LEAD.sub('', part.strip(' ,;:.?!"\''))
    p = _STRIP_I.sub('', p)
    return ' '.join(p.split())


def decompose(question):
    s = ' '.join((question or '').split()).rstrip('?.! ')
    parts = []
    m = re.search(r'\bbetween\s+(.+?)\s+and\s+(' + LEAD + r'.+)$', s, re.I) or \
        re.search(r'\bbetween\s+(' + LEAD + r'.+?)\s+and\s+(.+)$', s, re.I)
    if m:
        parts = [m.group(1), m.group(2)]
    if not parts:
        m = re.search(r'\b(?:since|after|before)\s+(.+?)\s+when\s+(.+)$', s, re.I)
        if m:
            parts = [m.group(1), m.group(2)]
    if not parts and ':' in s:
        tail = s.split(':', 1)[1]
        items = re.split(r',\s*(?:and\s+|or\s+)?|\s+(?:and|or)\s+(?=' + LEAD + ')', tail)
        if len([x for x in items if x.strip()]) >= 2:
            parts = items
    if not parts:
        m = re.search(r'\b(?:did|do|have|had|was|were)\s+(?:i|we)\s+(.+?)\s+or\s+(.+)$', s, re.I)
        if m and len(m.group(1).split()) >= 2 and len(m.group(2).split()) >= 2:
            parts = [m.group(1), m.group(2)]
    out = []
    for p in parts:
        c = _clean(p)
        if len(c.split()) >= 2 and c.lower() not in (x.lower() for x in out):
            out.append(c)
    return out if len(out) >= 2 else []
