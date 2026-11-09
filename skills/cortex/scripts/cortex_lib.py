#!/usr/bin/env python3
"""CORTEX v7 shared library: the record store, subjects (entities), the graph and ranked search.

Records live in memory/records.jsonl, one JSON object per line, append-only. Nothing is ever rewritten:
a record is "superseded" when a later record names it in `supersedes`, so history is never lost.
Only scripts write the file (cortex_write.py); the PreToolUse hook denies direct edits.

Stdlib only; Python 3.9+.
"""
import fcntl, json, math, os, re, secrets, time
from datetime import date, datetime, timezone
from pathlib import Path

# Named flag profiles: one switch for a tested combination, so it is never lost or half-applied. CORTEX_PROFILE=<name>
# fills in the profile's CORTEX_* values; any variable set explicitly still wins. Every flag's status and evidence:
# skills/cortex/reference/flags.md. Applied here because every CORTEX module imports this one before reading flags.
PROFILES = {
    # the referee's best combination on 2026-11-08 (#15d strip + #24 dense weight + strip cap); the #37 answer arm
    'best-referee': {'CORTEX_EMBED': 'all-minilm:l6-v2', 'CORTEX_STRIP': 'fill', 'CORTEX_STRIP_DEDUPE': '1',
                     'CORTEX_STRIP_REFILL': '1', 'CORTEX_EMBED_W_HI': '2', 'CORTEX_STRIP_CHARS': '3000'},
    # best-referee + the 2026-11-08 referee candidates (#39 concat dense query, #42a untagged strip lines, #46 chunk
    # order): what the next answer runs test against the default; promoted to default only if they confirm it
    'candidate': {'CORTEX_EMBED': 'all-minilm:l6-v2', 'CORTEX_STRIP': 'fill', 'CORTEX_STRIP_DEDUPE': '1',
                  'CORTEX_STRIP_REFILL': '1', 'CORTEX_EMBED_W_HI': '2', 'CORTEX_STRIP_CHARS': '3000',
                  'CORTEX_EMBED_ALTS': 'concat', 'CORTEX_STRIP_TAG': 'none', 'CORTEX_CHUNK_FIX': '1'},
}


def apply_profile(name=None):
    """Fill in a profile's flags without overriding explicitly set ones; returns the keys it set."""
    name = name or os.environ.get('CORTEX_PROFILE')
    done = []
    for k, v in PROFILES.get(name or '', {}).items():
        if k not in os.environ:
            os.environ[k] = v
            done.append(k)
    return done


apply_profile()

TYPES = ('decision', 'rejection', 'fact', 'preference', 'status', 'lesson', 'open', 'relation')
RELS = ('uses', 'depends-on', 'part-of', 'owned-by', 'rejected-for', 'decided-in')
NEEDS_WHY = ('decision', 'rejection')
# record types that can contradict each other on the same subject
CLAIMS = {'decision', 'fact', 'status', 'preference', 'rejection'}
INVERSE = {'uses': 'used by', 'depends-on': 'needed by', 'part-of': 'contains', 'owned-by': 'owns',
           'rejected-for': 'had rejected', 'decided-in': 'where was decided'}
# What and how to extract: shared by the transcript backfill and the live capture hook, so both write alike.
# Shaped by the 2026-11-02 failure analysis: details inside long replies, list members, derived numbers, trailing
# caveats and consequences were being dropped, and proposals were stored as decisions.
EXTRACT_GUIDE = """What to keep: anything a teammate would want weeks later: decisions and why, options rejected and why,
project facts (numbers, names, versions, ports, paths, dates, owners, measurements), the user's preferences, status
changes, lessons, open questions, and how components connect. Skip chit-chat, generic explanations and tool noise.
How to write items:
- One claim per item, one self-contained sentence. Look inside long replies too: details there are often the
  ones asked about later.
- Keep every member of a list (options, steps, components, criteria, numbers): one item each, or one item that
  names them all.
- Keep exact numbers with units, names, versions, paths, ports and dates, including derived figures (totals,
  counts, durations, budgets).
- Keep caveats and conditions inside the statement ("only if ...", "unverified", "estimated, not measured").
- Keep consequences: when changing, removing or failing X would affect Y, say so.
- Status comes from the user. Type `decision` only when the user chose or confirmed it, or it was built or done.
  An assistant suggestion not yet accepted is type `open`, its statement starting "Proposed:". An option the user
  or the chat ruled out is a `rejection` with why.
- When a line answers an earlier open question or replaces an earlier plan, say so in the statement.
- Relations: whenever the text says X uses, depends on, is part of, or is owned by Y, or was rejected for Y, add a
  `relation` item (subjects exactly [X, Y], rel = uses|depends-on|part-of|owned-by|rejected-for|decided-in) as
  well as the fact itself.
- subjects: 1-3 things the item is about (a named product, service, component, file, person, team or event) by
  the shortest common name. Aspects (deadline, rules, cost, setup) go in the statement, not the subject."""

STOP = set('a an and are as at be but by for from has have i if in into is it its of on or our so that the their '
           'then there these this to was we were what when which will with you your can should would could do does '
           'did not no yes use used using also just only than very more most about over under after before'.split())


# ------------------------------------------------------------------ paths

def find_root(start=None, explicit=False):
    """The project root holding CORTEX memory. Hooks: CLAUDE_PROJECT_DIR wins, then `start`, then cwd.
    CLIs given an explicit --root (explicit=True): only `start` is searched, so a script run never writes elsewhere."""
    env = os.environ.get('CLAUDE_PROJECT_DIR')
    for s in ((start,) if explicit and start else (env, start, os.getcwd())):
        if not s:
            continue
        p = Path(s).resolve()
        for d in [p, *p.parents]:
            if (d / 'memory' / 'INDEX.md').is_file():
                return d
    return None


def is_v7(root):
    """True when the project's CLAUDE.md carries the v7 CORTEX block. The v7-only hooks (inject, guard, capture)
    stay silent in v5 projects, so a global install changes nothing there until `/cortex upgrade`."""
    try:
        head = (Path(root) / 'CLAUDE.md').read_text(encoding='utf-8', errors='replace')
        return '<!-- CORTEX:BEGIN v7' in head or '<!-- CORTEX:BEGIN v8' in head
    except OSError:
        return False


def blocked_ranges(raw, n):
    """Ledger ranges never to read: 'mined 1-300; skipped 301-400; paused 500-' -> [(301, 400), (500, n)]."""
    out, kind = [], None
    t = re.sub(r'\([^)]*\)', ' ', (raw or '').replace('`', '').replace('*', '')).replace('–', '-').replace('—', '-').lower()
    for part in re.split(r'[;,]', t):
        m = re.fullmatch(r'\s*(?:([a-z]+)\s+)?(\d+)\s*-\s*(\d*)\s*', part)
        if not m:
            continue
        kind = m.group(1) or kind
        if kind in ('skipped', 'paused'):
            out.append((int(m.group(2)), int(m.group(3)) if m.group(3) else n))
    return out


def records_path(root):
    return Path(root) / 'memory' / 'records.jsonl'


# ------------------------------------------------------------------ text

def tokens(text):
    """Lowercased content tokens; keeps identifiers like `billing-gate`, `p99`, `16`, `postgres-16` intact."""
    text = (text or '').lower()
    out = []
    for t in re.findall(r'[a-z0-9][a-z0-9._/-]*[a-z0-9]|[a-z0-9]', text):
        t = t.strip('.-/')
        if t and t not in STOP:
            out.append(t)
            if '-' in t or '/' in t:  # also index the parts of compound identifiers
                out += [p for p in re.split(r'[-/]', t) if p and p not in STOP]
    return out


def norm_subject(s):
    return re.sub(r'\s+', ' ', (s or '').strip().lower().strip('`"\''))


def overlap(a, b):
    """Jaccard overlap of the content tokens of two texts."""
    x, y = set(tokens(a)), set(tokens(b))
    return len(x & y) / len(x | y) if x and y else 0.0


# ------------------------------------------------------------------ records

def load_records(root):
    p = records_path(root)
    out = []
    if not p.is_file():
        return out
    for line in p.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict) and r.get('id') and r.get('type') in TYPES:
            out.append(r)
    return out


def superseded_ids(records):
    """{old id: id of the record that replaced it}."""
    return {r['supersedes']: r['id'] for r in records if r.get('supersedes')}


def is_current(r, sup):
    return r['id'] not in sup


def append_record(root, rec):
    """Append one record under an exclusive lock, so concurrent chats never interleave or clobber lines."""
    p = records_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'a', encoding='utf-8') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            f.flush()
            os.fsync(f.fileno())
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def new_id(records):
    taken = {r['id'] for r in records}
    while True:
        i = 'r-' + secrets.token_hex(3)
        if i not in taken:
            return i


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')


# ------------------------------------------------------------------ subjects (entities) and the graph

def load_aliases(root):
    """{alias: canonical subject} from memory/aliases.json (script-owned)."""
    p = Path(root) / 'memory' / 'aliases.json'
    try:
        data = json.loads(p.read_text())
        return {norm_subject(k): norm_subject(v) for k, v in data.items()}
    except (OSError, ValueError, AttributeError):
        return {}


def entities(records):
    """{subject: {'records': [ids], 'types': {type: n}, 'last': date}} over all records."""
    ents = {}
    for r in records:
        for s in r.get('subjects', []):
            e = ents.setdefault(s, {'records': [], 'types': {}, 'last': ''})
            e['records'].append(r['id'])
            e['types'][r['type']] = e['types'].get(r['type'], 0) + 1
            e['last'] = max(e['last'], r.get('valid_from') or '')
    return ents


def graph(records):
    """Weighted subject graph: {subject: {neighbour: {'weight': n, 'rels': set()}}}.

    Edges come from typed relation records (weight 3 each, labelled) and from subjects that share a record
    (co-occurrence, weight 1 each). Nothing is declared by hand.
    """
    sup = superseded_ids(records)
    g = {}

    def add(a, b, w, rel=None):
        if a == b:
            return
        for x, y in ((a, b), (b, a)):
            e = g.setdefault(x, {}).setdefault(y, {'weight': 0, 'rels': set()})
            e['weight'] += w
            if rel:
                e['rels'].add(rel if x == a else INVERSE.get(rel, f'{rel} (inverse)'))

    for r in records:
        if not is_current(r, sup):
            continue
        subs = r.get('subjects', [])
        if r['type'] == 'relation' and len(subs) == 2:
            add(subs[0], subs[1], 3, r.get('rel'))
        else:
            for i, a in enumerate(subs):
                for b in subs[i + 1:]:
                    add(a, b, 1)
    return g


def link_subject(name, ents, aliases):
    """(canonical, exact?, suggestions) for a subject name against known subjects and aliases."""
    n = norm_subject(name)
    if n in ents:
        return n, True, []
    if n in aliases:
        return aliases[n], True, []
    scored = []
    for s in ents:
        score = max(overlap(n, s), 0.9 if (n in s or s in n) and min(len(n), len(s)) >= 4 else 0)
        if score >= 0.34:
            scored.append((round(score, 2), s))
    scored.sort(reverse=True)
    return n, False, [s for _, s in scored[:3]]


# ------------------------------------------------------------------ ranked search (BM25 with an mtime-keyed cache)

class BM25:
    def __init__(self, docs, k1=1.4, b=0.75):
        """docs: list of (doc_id, text)."""
        self.ids = [d for d, _ in docs]
        self.toks = [tokens(t) for _, t in docs]
        self.n = len(docs)
        self.avg = sum(len(t) for t in self.toks) / self.n if self.n else 0
        df = {}
        for t in self.toks:
            for w in set(t):
                df[w] = df.get(w, 0) + 1
        self.idf = {w: math.log(1 + (self.n - f + .5) / (f + .5)) for w, f in df.items()}
        self.k1, self.b = k1, b
        self.tf = [{} for _ in self.toks]
        for i, t in enumerate(self.toks):
            for w in t:
                self.tf[i][w] = self.tf[i].get(w, 0) + 1

    def scores(self, query_terms):
        q = set(query_terms)
        out = []
        for i, tf in enumerate(self.tf):
            s, ln = 0.0, len(self.toks[i]) or 1
            for w in q:
                f = tf.get(w)
                if f:
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * ln / (self.avg or 1)))
            if s > 0:
                out.append((s, self.ids[i]))
        out.sort(reverse=True)
        return out


def today():
    return date.today().isoformat()
