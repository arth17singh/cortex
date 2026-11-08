"""Append-only key rows that vote for raw passages (idea ledger #22; the retrieval-side reading of ACE's itemised,
feedback-grown playbook, and of query association in classic IR).

A key is short text (a question that a passage once answered, later also generated questions) attached to a target
passage id. Keys live in their own FTS5 table, memory/.cache/keys-<name>.sqlite, so the main index and its BM25
statistics never change; keys are never shown to the reader, they only add a ranked list of targets that
cortex_search fuses by reciprocal rank fusion (CORTEX_KEYS=<name>, CORTEX_KEYS_W, default 1). Append-only: build()
adds rows, nothing is rewritten.
"""
import re
import sqlite3
from pathlib import Path


def _db(root, name):
    return Path(root) / 'memory' / '.cache' / f'keys-{re.sub(r"[^a-z0-9_-]", "", name.lower())}.sqlite'


def build(root, name, pairs, reset=False):
    """pairs: [(key text, target did)]. Returns the number of rows in the key table."""
    db = _db(root, name)
    if reset and db.exists():
        db.unlink()
    conn = sqlite3.connect(db)
    conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS kf USING fts5(text, target UNINDEXED, tokenize='unicode61')")
    with conn:
        conn.executemany('INSERT INTO kf(text, target) VALUES (?, ?)', [(t, d) for t, d in pairs if t and d])
    n = conn.execute('SELECT count(*) FROM kf').fetchone()[0]
    conn.close()
    return n


def query(root, name, text, k=200, stop=()):
    """Target passage ids ranked by the best BM25 score of any of their keys."""
    db = _db(root, name)
    if not db.exists():
        return []
    toks = [t for t in dict.fromkeys(re.findall(r'[a-z0-9]{3,}', (text or '').lower())) if t not in stop]
    if not toks:
        return []
    q = ' OR '.join(f'"{t}"' for t in toks[:40])
    conn = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    try:
        rows = conn.execute('SELECT target, bm25(kf) AS s FROM kf WHERE kf MATCH ? ORDER BY s LIMIT ?', (q, k * 3)).fetchall()
    except sqlite3.OperationalError:
        rows = []
    conn.close()
    out, seen = [], set()
    for d, _ in rows:
        if d not in seen:
            seen.add(d)
            out.append(d)
        if len(out) >= k:
            break
    return out
