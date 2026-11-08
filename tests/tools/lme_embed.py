#!/usr/bin/env python3
"""Embed LongMemEval-S passages once and reuse the vectors across projects (many projects share sessions).

usage: python3 -I lme_embed.py --count                       how many unique passages would be embedded (no Ollama)
       python3 -I lme_embed.py --run [--model M] [--limit N]  embed unique texts (Ollama) and fill every project's `vec`

Every project's index (memory/.cache/index.sqlite) already holds its docs; a doc's embedded text is exactly what
cortex_embed.update would send (prefix + doc_text). Texts are deduplicated by sha1 over all projects. NOTE: every haystack re-dates its sessions (each of the 23,867
session occurrences has its own date), so identical sessions never have identical text; by default the date in the
`[L<n> date ROLE]` tags is removed before embedding (--exact keeps it, and then nothing is shared). --count reports both; vectors live in a
shared cache (<data>/embed-cache-<model>.sqlite: hash -> normalised float32 blob) and are then copied into each project's
`vec` table for the docs whose text matches (same doc id and same text hash), so a session shared by 40 projects is
embedded once. Resumable: the shared cache is committed per batch. --count never touches the network.
"""
import argparse, hashlib, json, re, sqlite3, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
DATA = REPO / 'tests' / 'eval-data' / 'public' / 'longmemeval'


def project_docs(project):
    """[(did, embedded text without model prefix)] for one project, read straight from its index."""
    import cortex_embed as X
    db = Path(project) / 'memory' / '.cache' / 'index.sqlite'
    conn = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    rows = conn.execute('SELECT did, kind, text, rec FROM docs').fetchall()
    conn.close()
    return [(d, X.doc_text(k, t, json.loads(r) if r else None)) for d, k, t, r in rows]


DATE_TAG = re.compile(r'(\[L\d+) \d{4}-\d\d-\d\d \d\d:\d\d ')


def undate(text):
    """`[L3 2023-05-20 02:21 USER]` -> `[L3 USER]`: every haystack re-dates its sessions, so exact texts never repeat."""
    return DATE_TAG.sub(r'\1 ', text)


def key(model, text):
    return hashlib.sha1((model + '\0' + text).encode('utf-8')).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default=str(DATA))
    ap.add_argument('--model', default='all-minilm:l6-v2')
    ap.add_argument('--count', action='store_true')
    ap.add_argument('--run', action='store_true')
    ap.add_argument('--exact', action='store_true', help='embed the exact passage text (dates included; no sharing)')
    ap.add_argument('--limit', type=int)
    ap.add_argument('--batch', type=int, default=32)
    ap.add_argument('--questions', help='only the projects of these question ids (e.g. questions-dev100.json)')
    ap.add_argument('--shard', default='', help='i/n: embed only every n-th text starting at i (parallel workers)')
    a = ap.parse_args()
    if not (a.count or a.run):
        sys.exit('give --count or --run')
    import cortex_embed as X
    data = Path(a.data)
    projects = sorted(p for p in (data / 'projects').iterdir() if (p / 'memory' / '.cache' / 'index.sqlite').exists())
    if a.questions:
        ids = {q['id'] for q in json.load(open(a.questions))}
        projects = [p for p in projects if p.name in ids]
    pre = X._prefix(X.DOC_PREFIX, a.model)
    unique, exact, total = {}, set(), 0           # hash -> text
    per_project = {}
    for p in projects:
        raw = [(d, pre + t) for d, t in project_docs(p)]
        exact.update(hashlib.sha1(t.encode('utf-8')).hexdigest() for _, t in raw)
        docs = raw if a.exact else [(d, undate(t)) for d, t in raw]
        total += len(docs)
        per_project[p] = [(d, key(a.model, t)) for d, t in docs]
        for (d, t), (_, h) in zip(docs, per_project[p]):
            unique.setdefault(h, t)
    print(json.dumps({'projects': len(projects), 'docs_total': total, 'unique_passages': len(unique), 'unique_passages_exact_text': len(exact), 'mode': 'exact' if a.exact else 'dates-removed',
                      'saved_by_sharing': total - len(unique), 'unique_chars': sum(len(t) for t in unique.values())}))
    if a.count:
        return
    cache = sqlite3.connect(data / f'embed-cache-{a.model.replace(":", "_").replace("/", "_")}.sqlite', timeout=120)
    cache.execute('CREATE TABLE IF NOT EXISTS v(h TEXT PRIMARY KEY, v BLOB)')
    have = {h for (h,) in cache.execute('SELECT h FROM v')}
    todo = [(h, t) for h, t in unique.items() if h not in have][:a.limit]
    if a.shard:
        si, sn = (int(x) for x in a.shard.split('/'))
        todo = [x for x in todo if int(x[0][:8], 16) % sn == si]      # by text hash: stable across restarts
    t0 = time.time()
    for i in range(0, len(todo), a.batch):
        part = todo[i:i + a.batch]
        vecs = X.embed(a.model, [t for _, t in part])
        with cache:
            cache.executemany('INSERT OR REPLACE INTO v(h, v) VALUES (?,?)', [(h, X._norm(v).tobytes()) for (h, _), v in zip(part, vecs)])
        if (i // a.batch) % 20 == 0:
            print(f'{i + len(part)}/{len(todo)} ({(i + len(part)) / max(1e-9, time.time() - t0):.1f}/s)', flush=True)
    vec = dict(cache.execute('SELECT h, v FROM v'))
    for p, items in per_project.items():
        conn = sqlite3.connect(p / 'memory' / '.cache' / 'index.sqlite', timeout=120)
        X.ensure_table(conn)
        with conn:
            conn.executemany('INSERT OR REPLACE INTO vec(did, model, v) VALUES (?,?,?)',
                             [(d, a.model, vec[h]) for d, h in items if h in vec])
        conn.close()
    print(json.dumps({'embedded_now': len(todo), 'seconds': round(time.time() - t0), 'projects_filled': len(per_project)}))


if __name__ == '__main__':
    main()
