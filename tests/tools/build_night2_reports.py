#!/usr/bin/env python3
"""Build the morning reports of 2026-11-09: OVERNIGHT_WORK.html and OVERNIGHT_CONCLUSIONS.html (archived in reports/2026-11-09/).

usage: build_night2_reports.py [--out DIR]

Window: everything after the previous reports' final build (commit baa874e, 2026-11-08 14:44 CST) up to build time.
Every number is computed at build time from result files: referee summaries (tests/results/ablation/<run>/summary.json),
answer grades (#37/#38/#38b through answer_effects.py; #49/#50 through p47_report.py's loaders), the usage log, git
and the bibliography. Ledger entries are quoted verbatim from research/EXPERIMENTS.md. A run without results renders
as INCOMPLETE, never as a number. Interpretive text lives in tests/tools/night2_narrative.py (written after the
results were read; the pages say so where it is missing). Both pages are standalone (inline CSS and SVG, no network).
"""
import argparse, html, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import report_kit as K  # noqa: E402
import answer_effects as AE  # noqa: E402
import p47_report as P  # noqa: E402
from lme_answers import boot  # noqa: E402

E = html.escape
SINCE = 'baa874e'                                   # previous reports' final build, 2026-11-08 14:44 CST
AB = REPO / 'tests' / 'results' / 'ablation'
P47_SETS = ['D-shop', 'D-hack', 'LME-dev']
LME_RUNS = {'free': ['free', 'free-b', 'p54'], 'cap24000': ['cap24000', 'cap24000-b', 'p54']}
ARM_LABEL = {'grep': 'G: plain grep', 'cand': 'C: CORTEX candidate', 'gc-cand': 'G+C: grep + CORTEX candidate',
             'cand2': 'C2: candidate + lean rules (#50 bundle code absent)', 'gc-cand2': 'G+C2: grep + candidate + lean rules (#50 bundle code absent)',
             'gc-cand-sf': 'G+C run 2: #54 gate arm, gate inert (replicate of G+C)'}
SHORT = {'grep': 'G', 'cand': 'C', 'gc-cand': 'G+C', 'cand2': 'C2', 'gc-cand2': 'G+C2', 'gc-cand-sf': 'G+C run 2'}
P54_SETS = ['D-hack', 'LME-dev']                    # #54 primary reading: confirmatory sets only (D-shop generated the hypothesis)
GATE_MSG = 'CORTEX: search memory before reading the chat archive'
COND_LABEL = {'free': 'free search', 'cap24000': '24,000-character cap'}
REF_RUNS = [  # (run, base, experiment) — detail tables
    ('budget2000', 'grep-ranked', '#32 budget sweep at 2,000 chars (vs grep-ranked lines)'),
    ('budget4000', 'grep-ranked', '#32 budget sweep at 4,000 chars (vs grep-ranked lines)'),
    ('budget12000', 'grep-ranked', '#32 budget sweep at 12,000 chars (vs grep-ranked lines)'),
    ('fit2000', 'v9b-hyb+best+strip3000', '#34 budget-fitted pack at 2,000 chars'),
    ('fit4000', 'v9b-hyb+best+strip3000', '#34 budget-fitted pack at 4,000 chars'),
    ('fit12000', 'v9b-hyb+best+strip3000', '#34 budget-fitted pack at 12,000 chars'),
    ('fixes1108', 'best', '#39 / #42a / #46 diagnosis fixes (8,000 chars)'),
    ('candidate1108', 'best', '#48 candidate profile as a whole (8,000 chars)'),
    ('c7c9', 'cand', '#51 nomic embedder / convex fusion (8,000 chars, LongMemEval dev excluded)'),
]
REF_ROWS = [  # (run, config, label, set, metric, status) — the deciding metric of each pre-registered rule; status = recorded reading
    ('budget2000', 'v9b-hyb', '#32 2k: plain hybrid pack − grep lines', 'ALL', 'd_seen', 'control'),
    ('budget2000', 'v9b-hyb+best+strip3000', '#32 2k: best pack − grep lines', 'ALL', 'd_seen', 'control'),
    ('budget4000', 'v9b-hyb', '#32 4k: plain hybrid pack − grep lines', 'ALL', 'd_seen', 'control'),
    ('budget4000', 'v9b-hyb+best+strip3000', '#32 4k: best pack − grep lines', 'ALL', 'd_seen', 'control'),
    ('budget12000', 'v9b-hyb', '#32 12k: plain hybrid pack − grep lines', 'ALL', 'd_seen', 'control'),
    ('budget12000', 'v9b-hyb+best+strip3000', '#32 12k: best pack − grep lines', 'ALL', 'd_seen', 'control'),
    ('fit2000', 'v9b-hyb+best+strip3000+fit', '#34 fitted pack at 2k', 'ALL', 'd_seen', 'keep'),
    ('fit4000', 'v9b-hyb+best+strip3000+fit', '#34 fitted pack at 4k', 'ALL', 'd_seen', 'keep'),
    ('fit12000', 'v9b-hyb+best+strip3000+fit', '#34 fitted pack at 12k', 'ALL', 'd_seen', 'keep'),
    ('fixes1108', 'best+alts', '#39 dense query per alternative', 'ALL', 'd_seen', 'notkept'),
    ('fixes1108', 'best+alts-concat', '#39 dense query joined (concat)', 'ALL', 'd_seen', 'candidate'),
    ('fixes1108', 'best+tag-compact', '#42a compact tag (LME strict)', 'LME-dev100', 'd_strict', 'notkept'),
    ('fixes1108', 'best+tag-none', '#42a untagged lines (LME strict)', 'LME-dev100', 'd_strict', 'candidate'),
    ('fixes1108', 'best+chunkfix', '#46 chunk-order fix', 'ALL', 'd_seen', 'letter'),
    ('candidate1108', 'candidate', '#48 candidate profile', 'ALL', 'd_seen', 'candidate'),
    ('c7c9', 'cand+nomic', '#51 nomic embedder', 'ALL', 'd_seen', None),
    ('c7c9', 'cand+cc', '#51 convex fusion', 'ALL', 'd_seen', None),
    ('c7c9', 'cand+nomic+cc', '#51 nomic + convex fusion', 'ALL', 'd_seen', None),
]
PRIVATE = (('D-shop-project', 'D-shop'), ('D-shop', 'D-shop'), ('D-hack', 'D-hack'),
           ('D-bb', 'D-bb'), (str(Path.home()), '~'))


def load(p):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return None


def sh(*args):
    return subprocess.run(args, capture_output=True, text=True, cwd=REPO).stdout


# ---------- data ----------
def gitlog():
    out = sh('git', 'log', f'{SINCE}..HEAD', '--reverse', '--pretty=format:%h|%ad|%s', '--date=format:%m-%d %H:%M')
    return [l.split('|', 2) for l in out.splitlines() if l.count('|') >= 2]


def usage_rows():
    rows = []
    try:
        for line in open(REPO / 'tests' / 'eval-data' / 'round2' / 'logs' / 'usage.log'):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if (r.get('checked_at') or '') >= '2026-11-08T20:44' and r.get('seven_day') is not None:
                rows.append(r)
    except OSError:
        pass
    return rows


def new_refs():
    diff = sh('git', 'diff', SINCE, 'HEAD', '--', 'research/references.bib')
    keys = re.findall(r'^\+@\w+\{([^,]+),', diff, re.M)
    bib = (REPO / 'research' / 'references.bib').read_text(encoding='utf-8', errors='replace')
    out = []
    for k in keys:
        m = re.search(r'@(\w+)\{' + re.escape(k) + r',(.*?)\n\}', bib, re.S)
        body = m.group(2) if m else ''
        f = lambda name: (re.search(name + r'\s*=\s*[{"](.+?)[}"],?\s*\n', body, re.S | re.I) or [None, ''])[1]
        out.append({'key': k, 'title': re.sub(r'[{}]', '', f('title')).strip(), 'year': f('year'),
                    'author': re.sub(r'[{}]', '', f('author')).split(' and ')[0].strip()})
    return out


def ledger():
    """Top-level ledger bullets from the #30 run (2026-11-08 14:52) onward, each with its nested lines."""
    lines = (REPO / 'research' / 'EXPERIMENTS.md').read_text(encoding='utf-8').splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith('- **#30 event coverage in the strip — run pre-registered'))
    entries, cur = [], None
    for l in lines[start:]:
        if l.startswith('- '):
            cur = [l[2:]]
            entries.append(cur)
        elif l.startswith('### '):
            cur = None
            entries.append(['### ' + l[4:]])
        elif cur is not None and l.strip():
            cur.append(l)
    return entries


def md(t):
    t = E(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    return t


def entry_html(e):
    head = md(e[0])
    subs = [md(re.sub(r'^\s*-\s*', '', x)) for x in e[1:]]
    return head + (('<ul>' + ''.join(f'<li>{s}</li>' for s in subs) + '</ul>') if subs else '')


def find_entry(entries, prefix):
    for e in entries:
        if e[0].startswith(prefix):
            return e
    return None


def flags_tables():
    t = (REPO / 'skills' / 'cortex' / 'reference' / 'flags.md').read_text(encoding='utf-8')
    out = {}
    for sec in re.split(r'^## ', t, flags=re.M)[1:]:
        title, _, body = sec.partition('\n')
        rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in body.splitlines() if l.startswith('|')]
        if len(rows) > 2:
            out[title.strip()] = (rows[0], rows[2:])
    return out


def referee_rows():
    return {run: load(AB / run / 'summary.json') for run, _, _ in REF_RUNS}


def p47_data():
    """Per set and condition: per-question records for every arm (p47_report's loaders)."""
    out = {}
    for cond in ('free', 'cap24000'):
        for s in P47_SETS:
            for v in ARM_LABEL:
                out[(cond, s, v)] = P.arm(P.dirs_for(s, v, cond, LME_RUNS))
    return out


def p47_pair(D, cond, x, y, key='v1', sets=P47_SETS):
    """Paired difference x - y on the questions answered and graded in both arms: per set and pooled."""
    per, pooled = {}, []
    for s in sets:
        A, B = D.get((cond, s, x)) or {}, D.get((cond, s, y)) or {}
        qs = sorted(set(A) & set(B))
        d = [A[q][key] - B[q][key] for q in qs if A[q].get(key) is not None and B[q].get(key) is not None]
        if d:
            e, lo, hi = boot(d)
            per[s] = (e, lo, hi, len(d))
            pooled += d
    tot = None
    if pooled:
        e, lo, hi = boot(pooled)
        tot = (e, lo, hi, len(pooled))
    return per, tot


def arm_means(D, cond, s, arms, key):
    common = None
    for v in arms:
        qs = set(D.get((cond, s, v)) or {})
        common = qs if common is None else common & qs
    if not common:
        return [None] * len(arms), 0
    vals = []
    for v in arms:
        xs = [D[(cond, s, v)][q][key] for q in common if D[(cond, s, v)][q].get(key) is not None]
        vals.append(sum(xs) / len(xs) if xs else None)
    return vals, len(common)


# ---------- charts ----------
def line_chart(points, title, ylabel, ymax=1.0, width=760, marks=()):
    """points: [(label, value)] in time order -> SVG line (2px) with >= 8px markers, threshold lines, table view."""
    if not points:
        return '<p class="callout warn"><b>INCOMPLETE</b> — no data.</p>'
    left, right, top, bottom, h = 46, 16, 20, 46, 260
    pw, ph = width - left - right, h - top - bottom
    x = lambda i: left + (pw * i / max(1, len(points) - 1))
    y = lambda v: top + ph - v / ymax * ph
    out = [f'<svg viewBox="0 0 {width} {h}" role="img" aria-label="{E(title)}"><title>{E(title)}</title>']
    for k in range(5):
        v = ymax * k / 4
        out.append(f'<line class="grid" x1="{left}" x2="{width - right}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>'
                   f'<text x="{left - 6}" y="{y(v) + 4:.1f}" text-anchor="end">{v:.0%}</text>')
    for v, lab in marks:
        out.append(f'<line x1="{left}" x2="{width - right}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="var(--bad)" stroke-dasharray="4 4"/>'
                   f'<text x="{width - right - 4}" y="{y(v) - 5:.1f}" text-anchor="end">{E(lab)}</text>')
    d = ' '.join(f'{"M" if i == 0 else "L"}{x(i):.1f},{y(v):.1f}' for i, (_, v) in enumerate(points))
    out.append(f'<path d="{d}" fill="none" stroke="var(--s1)" stroke-width="2"/>')
    step = max(1, len(points) // 8)
    for i, (lab, v) in enumerate(points):
        out.append(f'<g><title>{E(lab)}: {v:.0%}</title><circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="4" fill="var(--s1)" stroke="var(--card)" stroke-width="2"/></g>')
        if i % step == 0 or i == len(points) - 1:
            out.append(f'<text x="{x(i):.1f}" y="{h - bottom + 16}" text-anchor="middle">{E(lab)}</text>')
    out.append(f'<text x="{left}" y="{h - 6}">{E(ylabel)}</text></svg>')
    tv = K.table(['Time', 'Value'], [[E(l), f'{v:.0%}'] for l, v in points], num_cols=(1,))
    return f'<figure class="card chart"><figcaption>{E(title)}</figcaption>{"".join(out)}<details><summary>Table view</summary>{tv}</details></figure>'


def sec(i, title, lead, body):
    return f'<section id="{i}"><h2>{E(title)}</h2>' + (f'<p class="lead">{lead}</p>' if lead else '') + body + '</section>'


def narrative(N, name, default='<p class="callout warn"><b>Narrative not written yet</b> — numbers on this page are current; the interpretation is added after the last runs are read.</p>'):
    return getattr(N, name, None) or default if N else default


def fmt3(t):
    return 'INCOMPLETE' if not t else f'{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]'


EXPECTED_N = {'D-shop': 90, 'D-hack': 81, 'LME-dev': 91}


def p47_readings(D):
    """The pre-registered readings of #47/#49 (CORTEX vs grep) and #50 (bundle), applied mechanically (primary judge)."""
    out = []
    for x, y, role in (('gc-cand', 'grep', '#49 primary (G+C − G)'), ('cand', 'grep', '#49 secondary (C − G)'),
                       ('gc-cand2', 'grep', 'G+C2 (candidate + lean rules) − G · descriptive'), ('cand2', 'grep', 'C2 (candidate + lean rules) − G · descriptive'),
                       ('gc-cand-sf', 'grep', 'G+C run 2 (gate inert) − G · replicate, descriptive')):
        per_c, tot_c = p47_pair(D, 'cap24000', x, y)
        per_f, tot_f = p47_pair(D, 'free', x, y)
        _, ch_f = p47_pair(D, 'free', x, y, 'chars')
        n_ok = all(per.get(s, (0, 0, 0, 0))[3] >= EXPECTED_N[s] * 0.97 for per in (per_c, per_f) for s in P47_SETS)
        r1 = bool(tot_c and tot_c[1] > 0)
        nonin = bool(tot_f and tot_f[1] >= -0.02)
        r2 = bool(nonin and ch_f and ch_f[2] < 0)
        worst = [f'{c} {s}' for c, per in (('24k', per_c), ('free', per_f)) for s, t in per.items() if t[2] < 0]
        r3 = r1 and nonin and not worst
        out.append({'pair': role, 'x': x, 'y': y, 'complete': n_ok, 'cap24000': tot_c, 'free': tot_f, 'chars_free': ch_f,
                    'n': {c: {s: per[s][3] for s in per} for c, per in (('cap24000', per_c), ('free', per_f))},
                    'more_accurate_24k': r1, 'non_inferior_free': nonin, 'same_acc_less_context_free': r2,
                    'sets_below_zero': worst, 'beats_grep_dev': r3})
    for x, y in (('cand2', 'cand'), ('gc-cand2', 'gc-cand')):
        for cond in ('free', 'cap24000'):
            per, tot = p47_pair(D, cond, x, y)
            _, ch = p47_pair(D, cond, x, y, 'chars')
            _, pr = p47_pair(D, cond, x, y, 'processed')
            n_ok = all(per.get(s, (0, 0, 0, 0))[3] >= EXPECTED_N[s] * 0.97 for s in P47_SETS)
            helps = bool(tot and ((tot[1] >= -0.02 and ((ch and ch[2] < 0) or (pr and pr[2] < 0))) or tot[1] > 0))
            hurts = bool(tot and tot[2] < 0)
            out.append({'pair': f'#50 bundle ({x} − {y}), {COND_LABEL[cond]}: lean rules only', 'x': x, 'y': y, 'cond': cond, 'complete': n_ok,
                        'score': tot, 'chars': ch, 'processed': pr, 'reading': 'void',
                        'rule_if_applied': 'helps' if helps else ('hurts' if hurts else 'not resolved')})
    return out


def readings_table(D):
    R = p47_readings(D)
    rows = []
    yes = lambda b: K.badge('holds' if b else 'fails')
    for r in R:
        inc = '' if r['complete'] else (' <span class="pill">D-shop free: run stopped at 21 answers, not graded</span>'
                                        if r['x'] == 'gc-cand-sf' else ' <span class="pill">grading incomplete</span>')
        if 'beats_grep_dev' in r:
            rows.append([E(r['pair']) + inc, fmt3(r['cap24000']), fmt3(r['free']),
                         'INCOMPLETE' if not r['chars_free'] else f"{r['chars_free'][0]:+,.0f} [{r['chars_free'][1]:+,.0f}, {r['chars_free'][2]:+,.0f}]",
                         yes(r['more_accurate_24k']), yes(r['same_acc_less_context_free']),
                         yes(r['beats_grep_dev']) + (f"<br><small>sets with upper bound &lt; 0: {E(', '.join(r['sets_below_zero']))}</small>" if r['sets_below_zero'] else '')])
    t1 = K.table(['Pair (pooled over the 3 sets)', 'Score Δ at 24k', 'Score Δ free', 'Chars Δ free',
                  '"More accurate at 24k"', '"Same accuracy, less context" (free)', '"Beats grep on dev"'], rows, num_cols=(1, 2, 3))
    rows = []
    for r in R:
        if 'reading' in r:
            inc = '' if r['complete'] else ' <span class="pill">grading incomplete</span>'
            st = {'helps': 'helpful', 'hurts': 'harmful', 'void': 'void'}.get(r['reading'], 'notresolved')
            f = lambda t: 'INCOMPLETE' if not t else f'{t[0]:+,.0f} [{t[1]:+,.0f}, {t[2]:+,.0f}]'
            rows.append([E(r['pair']) + inc, fmt3(r['score']), f(r['chars']), f(r['processed']), K.badge(st)])
    t2 = K.table(['#50 contrast as run (pooled): only the lean rules file differs', 'Score Δ', 'Chars Δ', 'Processed tokens Δ', 'Pre-registered bundle reading'], rows, num_cols=(1, 2, 3))
    return ('<h3>Pre-registered readings, applied mechanically (primary judge)</h3>'
            '<p class="lead">#47/#49: "more accurate at 24k" = pooled score lower bound &gt; 0 at the cap; "same accuracy with less context" = '
            'free-condition score lower bound ≥ −0.02 and characters upper bound &lt; 0; "beats grep on dev" = more accurate at 24k, non-inferior '
            'in free and no set\'s score upper bound &lt; 0 in either condition. #50: "helps" = score lower bound ≥ −0.02 with characters or '
            'processed tokens upper bound &lt; 0, or score lower bound &gt; 0; "hurts" = score upper bound &lt; 0. One run per arm: '
            'a development signal, not a claim. <b>#50 is void as a bundle test</b>: the arms\' skill snapshot lacked the code of '
            'duplicate folding, bounded opens and the lean tool surface, so C2 and G+C2 differ from C and G+C only by the lean rules '
            'file; their rows are descriptive (ledger 2026-11-09 06:41).</p>' + t1 + t2)


def p54_readings(D):
    """#54 (b) pre-registered reading, applied mechanically (primary judge): gc-cand-sf − gc-cand(#49) pooled over D-hack +
    LME-dev per condition; "gate helps" if a condition's pooled lower bound > 0 and no condition's pooled upper bound < 0,
    "gate hurts" if a condition's pooled upper bound < 0, otherwise not resolved. D-shop is reported separately."""
    conds = {}
    for cond in ('free', 'cap24000'):
        per, tot = p47_pair(D, cond, 'gc-cand-sf', 'gc-cand', sets=P54_SETS)
        per_s, _ = p47_pair(D, cond, 'gc-cand-sf', 'gc-cand', sets=['D-shop'])
        _, ch = p47_pair(D, cond, 'gc-cand-sf', 'gc-cand', 'chars', sets=P54_SETS)
        _, pr = p47_pair(D, cond, 'gc-cand-sf', 'gc-cand', 'processed', sets=P54_SETS)
        conds[cond] = {'score': tot, 'per_set': per, 'D-shop': per_s.get('D-shop'), 'chars': ch, 'processed': pr,
                       'complete': all(per.get(s, (0, 0, 0, 0))[3] >= EXPECTED_N[s] * 0.97 for s in P54_SETS)}
    tots = [c['score'] for c in conds.values()]
    hurts = any(t and t[2] < 0 for t in tots)
    helps = not hurts and any(t and t[1] > 0 for t in tots)
    g = gate_stats()
    fired = sum(r[4] for r in g)
    rule = 'gate hurts' if hurts else ('gate helps' if helps else 'not resolved')
    # ledger 2026-11-09 06:41: the gate failed open under the harness's --no-session-persistence; void when it never fired
    return {'conds': conds, 'complete': all(c['complete'] for c in conds.values()), 'gate_messages': fired,
            'answers': sum(r[2] for r in g), 'rule_if_applied': rule,
            'reading': rule if fired else 'void: the gate never fired (treatment not delivered)'}


def gate_stats():
    """Per set and condition of the gate arm: questions, questions with >= 1 gate denial, denials, first tool memory_search."""
    import first_tool as FT
    rows = []
    for cond in ('free', 'cap24000'):
        for s in P47_SETS:
            n = q_den = den = srch = 0
            for d in P.dirs_for(s, 'gc-cand-sf', cond, LME_RUNS):
                for st in sorted(d.glob('*.stream.jsonl')) if d.is_dir() else []:
                    n += 1
                    k = st.read_text(encoding='utf-8', errors='replace').count(GATE_MSG)
                    # the message appears once in the tool_result and may be echoed in the result's permission_denials
                    den += k
                    q_den += k > 0
                    srch += FT.first_tool(st) == FT.SEARCH
            rows.append((cond, s, n, q_den, den, srch))
    return rows


def strip_rows(D):
    """Strip-graded copies (recall line removed before judging) of the gate arm vs the same answers graded with it."""
    out = []
    for cond in ('free', 'cap24000'):
        for s, corpus in (('D-shop', 'D-shop'), ('D-hack', 'D-hack')):
            d = REPO / 'tests' / 'results' / '2026-11-09' / 'p47' / corpus / f'gc-cand-sf-{cond}-nr'
            A, B = P.arm([d]) if d.is_dir() else {}, D.get((cond, s, 'gc-cand-sf')) or {}
            qs = sorted(set(A) & set(B))
            if not qs:
                out.append((cond, s, 0, None, None, None))
                continue
            e, lo, hi = boot([A[q]['v1'] - B[q]['v1'] for q in qs])
            out.append((cond, s, len(qs), sum(A[q]['v1'] for q in qs) / len(qs), sum(B[q]['v1'] for q in qs) / len(qs), (e, lo, hi)))
    return out


def p54_section(D, N, for_conclusions=False):
    R = p54_readings(D)
    void = R['reading'].startswith('void')
    st = 'void' if void else {'gate helps': 'helpful', 'gate hurts': 'harmful'}.get(R['reading'], 'notresolved')
    inc = '' if R['complete'] else ' <span class="pill">grading incomplete: provisional</span>'
    frows = []
    for cond in ('free', 'cap24000'):
        c, cl = R['conds'][cond], ('free' if cond == 'free' else '24k cap')
        for s in P54_SETS:
            t = c['per_set'].get(s)
            frows.append((f'{s} · {cl}', t[:3] if t else None, 'control' if t else 'incomplete'))
        frows.append((f'POOLED D-hack + LME-dev · {cl}', c['score'][:3] if c['score'] else None,
                      ('replicate' if void else st) if c['score'] else 'incomplete'))
        frows.append((f'D-shop{"" if void else " (hypothesis set)"} · {cl}', c['D-shop'][:3] if c['D-shop'] else None,
                      'control' if c['D-shop'] else 'incomplete'))
    head = (f'<div class="card"><p>Pre-registered reading (#54 b, primary judge): {K.badge(st)} <b>{E(R["reading"])}</b>{inc}</p>' +
            (f'<p>{R["gate_messages"]} gate messages in {R["answers"]} answers of the gate arm. The answer harness runs agents without '
             'session persistence, so the gate (which reads the session transcript) could never see the transcript and, by design, '
             'never blocked. The arm is therefore a second run of G+C-cand under identical settings: the differences below measure '
             'run-to-run variation of one arm, not the gate.</p>' if void else '') + '</div>')
    title = ('G+C-cand run 2 (gate inert) − run 1 (#49): run-to-run variation, paired (primary judge)' if void else
             'Search-first gate: G+C-sf − G+C (#49), paired score differences (primary judge)')
    parts = [head, K.forest(frows, title, 'score difference (positive = run 2 higher)' if void else 'score difference (positive = gate better)')]
    if for_conclusions:
        return ''.join(parts)
    f = lambda t: 'INCOMPLETE' if not t else f'{t[0]:+,.0f} [{t[1]:+,.0f}, {t[2]:+,.0f}]'
    rows = [[E(COND_LABEL[c]), fmt3(R['conds'][c]['score']), str(R['conds'][c]['score'][3]) if R['conds'][c]['score'] else '0',
             f(R['conds'][c]['chars']), f(R['conds'][c]['processed']), fmt3(R['conds'][c]['D-shop'])] for c in ('free', 'cap24000')]
    parts.append('<h3>Reading inputs</h3>' + K.table(['Condition', 'Score Δ pooled (D-hack + LME-dev)', 'n', 'Tool chars Δ pooled',
                                                       'Processed tokens Δ pooled', 'D-shop score Δ (separate)'], rows, num_cols=(1, 2, 3, 4, 5)))
    g = gate_stats()
    parts.append('<h3>What the gate did</h3>' + K.table(
        ['Condition', 'Set', 'Answers', 'Questions with a gate denial', 'Gate messages in the stream', 'First tool = memory_search'],
        [[E(COND_LABEL[c]), E(s), str(n), f'{q} ({q / n:.0%})' if n else '0', str(dn), f'{sr} ({sr / n:.0%})' if n else '0']
         for c, s, n, q, dn, sr in g], num_cols=(2, 3, 4, 5)) +
        '<p class="note">Gate messages are counted as occurrences of the gate\'s fixed text in the recorded stream (a denial can appear twice: in the tool result and in the run\'s list of denials).</p>')
    sr = strip_rows(D)
    parts.append('<h3>Secondary: the same answers graded without the recall line</h3>' + K.table(
        ['Condition', 'Set', 'n', 'Score, recall line removed', 'Score, recall line kept', 'Δ removed − kept [95% CI]'],
        [[E(COND_LABEL[c]), E(s), str(n), 'INCOMPLETE' if a is None else f'{a:.3f}', 'INCOMPLETE' if b is None else f'{b:.3f}',
          fmt3(t)] for c, s, n, a, b, t in sr], num_cols=(2, 3, 4, 5)))
    return ''.join(parts)


# ---------- sections shared by both pages ----------
def p47_section(D, N, for_conclusions=False):
    parts = []
    missing = [f'{COND_LABEL[c]} · {s} · {ARM_LABEL[v]}' for (c, s, v), r in D.items() if not r]
    for cond in ('free', 'cap24000'):
        arms = ['grep', 'cand', 'gc-cand']
        vals, ns = [], []
        for s in P47_SETS:
            v, n = arm_means(D, cond, s, arms, 'v1')
            vals.append(v)
            ns.append(n)
        series_vals = [[vals[gi][si] for gi in range(len(P47_SETS))] for si in range(len(arms))]
        parts.append(K.bars([f'{s} (n={n})' for s, n in zip(P47_SETS, ns)], [ARM_LABEL[a] for a in arms], series_vals,
                            f'#49 answer score by arm, {COND_LABEL[cond]} (per-fact judge, primary)', 'mean score (0-1)'))
        rows = []
        for x, y in (('gc-cand', 'grep'), ('cand', 'grep'), ('gc-cand2', 'grep'), ('cand2', 'grep'), ('cand2', 'cand'), ('gc-cand2', 'gc-cand')):
            per, tot = p47_pair(D, cond, x, y)
            for s in P47_SETS:
                rows.append((f'{SHORT[x]} − {SHORT[y]} · {s}', per.get(s)[:3] if per.get(s) else None, 'control' if per.get(s) else 'incomplete'))
            rows.append((f'{SHORT[x]} − {SHORT[y]} · POOLED', tot[:3] if tot else None, 'control' if tot else 'incomplete'))
        if not for_conclusions:
            parts.append(K.forest(rows, f'Paired score differences, {COND_LABEL[cond]} (primary judge; per-set rows are descriptive, pooled rows carry the reading)', 'score difference (positive = first arm better)'))
        else:
            sel = [r for r in rows if r[0].startswith(('G+C − G ', 'C − G ', 'G+C2 − G ', 'C2 − G '))]
            parts.append(K.forest(sel, f'CORTEX vs plain grep, {COND_LABEL[cond]}', 'score difference vs grep (positive = CORTEX better)'))
    parts.append(readings_table(D))
    # context and tokens
    trs = []
    for cond in ('free', 'cap24000'):
        for s in P47_SETS:
            for v in ARM_LABEL:
                r = D.get((cond, s, v)) or {}
                if not r:
                    trs.append([E(COND_LABEL[cond]), E(s), E(ARM_LABEL[v]), '0', 'INCOMPLETE', '', '', '', '', '', ''])
                    continue
                m = lambda k: P.mean([x[k] for x in r.values()])
                f = lambda val, fmt: 'NOT MEASURED' if val is None else fmt.format(val)
                trs.append([E(COND_LABEL[cond]), E(s), E(ARM_LABEL[v]), str(len(r)), f(m('v1'), '{:.3f}'), f(m('v2'), '{:.3f}'),
                            f(m('chars'), '{:,.0f}'), f(m('calls'), '{:.2f}'), f(m('first'), '{:,.0f}'), f(m('peak'), '{:,.0f}'),
                            f(m('processed'), '{:,.0f}')])
    parts.append('<h3>Per arm: accuracy, context and tokens</h3>' + K.table(
        ['Condition', 'Set', 'Arm', 'n graded', 'Score v1', 'Score v2', 'Tool chars', 'Calls', 'First-turn tokens', 'Peak tokens', 'Tokens processed'],
        trs, num_cols=(3, 4, 5, 6, 7, 8, 9, 10)))
    # characters and processed tokens, paired
    crow = []
    for cond in ('free', 'cap24000'):
        for x, y in (('gc-cand', 'grep'), ('cand', 'grep'), ('cand2', 'cand'), ('gc-cand2', 'gc-cand')):
            for key, lab in (('chars', 'tool characters'), ('processed', 'tokens processed')):
                per, tot = p47_pair(D, cond, x, y, key)
                crow.append([E(COND_LABEL[cond]), E(f'{SHORT[x]} − {SHORT[y]}'), E(lab)] +
                            [('INCOMPLETE' if s not in per else f'{per[s][0]:+,.0f} [{per[s][1]:+,.0f}, {per[s][2]:+,.0f}]') for s in P47_SETS] +
                            ['INCOMPLETE' if not tot else f'{tot[0]:+,.0f} [{tot[1]:+,.0f}, {tot[2]:+,.0f}]'])
    parts.append('<h3>Context used: paired differences (negative = first arm uses less)</h3>' + K.table(
        ['Condition', 'Pair', 'Measure'] + P47_SETS + ['Pooled'], crow, num_cols=(3, 4, 5, 6)))
    if missing:
        parts.append(f'<details><summary>Arms without graded answers at build time ({len(missing)})</summary><ul>' +
                     ''.join(f'<li>{E(m)}</li>' for m in missing) + '</ul></details>')
    return ''.join(parts)


def effects_section(AEX):
    parts = []
    order = ['#38 code (kw-now - kw(r3))', '#38 strip (kw-strip - kw-now)', '#38 dense (hyb-nostrip - kw-now)', '#38 interaction',
             'strip inside hybrid (best - hyb-nostrip)', '#38b best-nogrep - best', '#37 best - grep(r3)', '#37 best - kw(r3)',
             'kw-now - grep(r3)', 'best-nogrep - grep(r3)']
    for key, r in AEX.items():
        rows = []
        for name in order:
            e = r['effects'].get(name)
            st = 'incomplete' if not e else {'harmful': 'harmful', 'helpful': 'helpful'}.get(e['reading'], 'notresolved')
            if name.startswith(('#37', 'kw-now -', 'best-nogrep - grep', 'strip inside')) and e:
                st = 'control'
            rows.append((name, tuple(e['est']) if e else None, st))
        parts.append(K.forest(rows, f'{key} judge, n = {r["n"]} (3-call budget; grey rows are descriptive; '
                                    f'left out, grading incomplete: {", ".join(r["incomplete_arms"]) or "none"})', 'score difference'))
    mrows = [[E(k), str(r['n'])] + [f"{r['means'].get(a):.3f}" if a in r['means'] else 'INCOMPLETE'
                                    for a in ('grep-r3', 'kw-r3', 'kw-now', 'kw-strip', 'hyb-nostrip', 'best', 'best-nogrep')]
             for k, r in AEX.items()]
    parts.append('<h3>Mean answer score per arm</h3>' + K.table(
        ['Set · judge', 'n', 'grep (r3)', 'kw (r3)', 'kw-now', 'kw-strip', 'hyb-nostrip', 'best (#37)', 'best-nogrep (#38b)'],
        mrows, num_cols=(1, 2, 3, 4, 5, 6, 7, 8)))
    return ''.join(parts)


def referee_section(R, N):
    parts, frows = [], []
    rs = getattr(N, 'REF_STATUS', {}) if N else {}
    for run, cfg, label, st_name, metric, status in REF_ROWS:
        r = ((R.get(run) or {}).get(cfg) or {}).get(st_name) or {}
        t = r.get(metric)
        st = status or rs.get(cfg) or ('unread' if t else 'incomplete')
        frows.append((label, tuple(t) if t else None, st))
    parts.append(K.forest(frows, 'Referee (judge-free), each row on its rule\'s deciding metric: pooled evidence seen unless marked '
                                 '"LME strict"; difference vs the run\'s base', 'difference vs base (positive = better)'))
    for run, base, exp in REF_RUNS:
        s = R.get(run)
        if not s:
            parts.append(f'<details><summary>{E(exp)} — <b>INCOMPLETE</b></summary><p>No summary at build time.</p></details>')
            continue
        rows = []
        for c, sets in s.items():
            for st_name in ('ALL', 'LME-dev100', 'D-shop', 'D-hack', 'D-bb', 'D-bb-lit', 'D-bb-graph'):
                r = sets.get(st_name)
                if not r:
                    continue
                rows.append([f'<code>{E(c)}</code>', E(st_name), str(r['n']), f"{r['seen']:.3f}",
                             '—' if c == base else K.fmt_ci(r.get('d_seen')), f"{r.get('strict', 0):.3f}",
                             '—' if c == base else K.fmt_ci(r.get('d_strict')), f"{r['chars']:,}"])
        parts.append(f'<details><summary>{E(exp)} <span class="pill">tests/results/ablation/{E(run)}</span></summary>' +
                     K.table(['Config', 'Set', 'n', 'Evidence seen', 'Δ vs base [95% CI]', 'Strict', 'Δ strict [95% CI]', 'Chars'],
                             rows, num_cols=(2, 3, 4, 5, 6, 7)) + '</details>')
    return ''.join(parts)


# ---------- pages ----------
def work_page(d, N):
    L, git, refs, use = d['ledger'], d['git'], d['refs'], d['usage']
    prereg = sum(1 for e in L if 'pre-registered' in e[0][:200].lower())
    graded = sum(len(r) for r in d['p47'].values())
    ae_n = sum(r['n'] for k, r in d['ae'].items() if k.endswith('v1'))
    kpis = ''.join([
        K.kpi('Commits on v8 since the last reports', str(len(git)), f'{git[0][1]} → {git[-1][1]} CST' if git else ''),
        K.kpi('Ledger entries in the window', str(len(L)), f'{prereg} open with a pre-registration'),
        K.kpi('Answers graded under protocol #47', f'{graded:,}', 'G, C, G+C (#49); C2, G+C2 (#50, void as a bundle test); G+C run 2 (#54 arm, gate inert); 3 sets, free + 24k'),
        K.kpi('Questions per arm, 3-call runs (#37/#38)', str(ae_n), 'D-shop 90 + D-hack 81'),
        K.kpi('Referee runs shown', str(sum(1 for v in d['ref'].values() if v)), 'judge-free, dev questions'),
        K.kpi('New references', str(len(refs)), 'research/references.bib'),
        K.kpi('7-day usage', f"{use[0]['seven_day']:.0%} → {use[-1]['seven_day']:.0%}" if use else 'NOT MEASURED', 'stop rule at 80%'),
    ])
    body = [sec('overview', 'Overview', narrative(N, 'WORK_LEAD', 'What was done after the morning reports of 2026-11-08: the beat-grep diagnosis, a fair answer protocol, new opt-in features, and answer runs that test them.'),
                f'<div class="grid g4">{kpis}</div>' + narrative(N, 'WORK_SUMMARY', ''))]
    tl = ''.join(f'<li><time>{E(t)}</time><code>{E(h)}</code> {E(s)}</li>' for h, t, s in git)
    body.append(sec('timeline', 'Timeline (every commit, CST)', 'Each line is a commit on the private v8 branch; the ledger entries below carry the full record.',
                    f'<div class="card"><ol class="timeline">{tl}</ol></div>'))
    prot = []
    for pre in ('**Evaluation protocol decision', '**Design principle', '**#47 context-budget answer protocol', '**Integrity finding',
                '**#47 enforcement verified', '**Protected-set protocol changed', '**New rule for #38 onward', '**One branch, profiles',
                '**Goal clarified by the user', '**Haiku at query time allowed', '**Decisions delegated by the user'):
        e = find_entry(L, pre)
        if e:
            prot.append(f'<div class="card">{entry_html(e)}</div>')
    body.append(sec('protocol', 'Protocol changes, rules and integrity', 'Quoted verbatim from the ledger (research/EXPERIMENTS.md). Rules apply only to experiments after their timestamp.',
                    '<div class="grid">' + ''.join(prot) + '</div>'))
    body.append(sec('referee', 'Referee results (judge-free)', 'Evidence seen = share of the cited evidence text that reaches the agent at a fixed character budget; paired bootstrap over questions. Decision badges are the pre-registered readings recorded in the ledger.',
                    referee_section(d['ref'], N)))
    body.append(sec('answers3', 'Answer runs at a 3-call budget (#37, #38, #38b)', 'Sonnet agents, memory tools only, 3 tool calls, Haiku ×3 per-fact judge (v1) with the v2 judge as a check; one run per new arm, round 3 has two. Comparisons against round-3 grep use the allowlist-handicapped grep arm (integrity finding) and are descriptive.',
                    effects_section(d['ae'])))
    body.append(sec('p47', 'Fair answer runs under protocol #47 (#49, #50)', narrative(N, 'P47_LEAD', 'Arms: G = plain grep with every read-only text tool and a careful search note; C = CORTEX only; G+C = the same grep plus CORTEX. Conditions: free search and a 24,000-character cap on tool output (same hook, same marker in every arm). Bundle (#50) = duplicate folding + bounded opens + lean tool surface.'),
                    p47_section(d['p47'], N)))
    body.append(sec('gate', 'Search-first gate (#54)', narrative(N, 'GATE_LEAD', 'G+C-sf = #49\'s grep + CORTEX candidate arm with CORTEX_SEARCH_FIRST=1: archive reads are denied until memory_search has run once, then grep is fully available. Same protocol, judges and sets as #49.'),
                    p54_section(d['p47'], N) + narrative(N, 'GATE', '')))
    ft = d['flags']
    frows = ''.join(f'<h3>{E(t)}</h3>' + K.table(h, [[md(c) for c in r] for r in rows]) for t, (h, rows) in ft.items())
    body.append(sec('features', 'Features and flags (registry)', 'From skills/cortex/reference/flags.md: every switch, its status and its evidence. New features stay opt-in until an answer run confirms them.', frows))
    meas = []
    for pre in ('**#40 replay result', '**C3 duplicate-folding replay', '**Evidence-size ceiling', '**Query-time Haiku latency pre-gate',
                '**C1 grep superset', '**#40 memory_grep v2', '**Diagnosis workflow'):
        e = find_entry(L, pre)
        if e:
            meas.append(f'<div class="card">{entry_html(e)}</div>')
    body.append(sec('measure', 'Replays, measurements and the diagnosis', 'Descriptive measurements (no keep decision), quoted from the ledger.', '<div class="grid">' + ''.join(meas) + '</div>'))
    led = ''.join((f'<h3>{E(e[0][4:])}</h3>' if e[0].startswith('### ') else
                   f'<details><summary>{md(re.sub(r"[*]", "", e[0])[:150])}…</summary><div>{entry_html(e)}</div></details>') for e in L)
    body.append(sec('ledger', 'Full ledger for the window (verbatim)', 'Every pre-registration, amendment, result and disclosure, in order.', led))
    lit = K.table(['Key', 'First author', 'Year', 'Title'], [[f'<code>{E(r["key"])}</code>', E(r['author']), E(r['year']), E(r['title'])] for r in refs], num_cols=(2,))
    body.append(sec('literature', f'Literature added ({len(refs)} references)', 'Entries added to research/references.bib in the window; each has a note in research/LITERATURE.md.', lit))
    pts = [(r['checked_at'][5:16].replace('T', ' ') + 'Z', r['seven_day']) for r in use]
    body.append(sec('usage', 'Usage (rolling 7-day allowance)', 'Read from the API rate-limit event; every runner stops new runs at 75%, all work stops at 80%.',
                    line_chart(pts, 'Rolling 7-day usage over the window (UTC)', 'share of the 7-day allowance', marks=((0.8, 'stop at 80%'), (0.75, 'runners stop at 75%')))))
    body.append(sec('failures', 'Failures, incidents and fixes', '', narrative(N, 'FAILURES')))
    body.append(sec('repro', 'Reproducibility', '', narrative(N, 'REPRO')))
    body.append(sec('next', 'Next steps', '', narrative(N, 'NEXT')))
    nav = [('overview', 'Overview'), ('timeline', 'Timeline'), ('protocol', 'Protocol'), ('referee', 'Referee'), ('answers3', '3-call'),
           ('p47', '#49/#50'), ('gate', 'Gate'), ('features', 'Features'), ('measure', 'Measures'), ('ledger', 'Ledger'),
           ('literature', 'Literature'), ('usage', 'Usage'), ('failures', 'Failures'), ('repro', 'Repro'), ('next', 'Next')]
    return K.page('CORTEX overnight work, 2026-11-09', f'v8 branch · built {d["built"]}', narrative(N, 'WORK_SUBTITLE', 'Everything done after the morning reports of 2026-11-08, with every number read from the result files at build time.'),
                  nav, ''.join(body), f'Built {E(d["built"])} by tests/tools/build_night2_reports.py from the result files; dev sets only (no protected set was opened). Previous reports: reports/2026-11-08/.')


def conclusions_page(d, N):
    body = [sec('bottom', 'Bottom line', '', narrative(N, 'BOTTOM'))]
    body.append(sec('vsgrep', 'CORTEX against plain grep, fairly measured (#49, #50)', narrative(N, 'VSGREP_LEAD', ''), p47_section(d['p47'], N, for_conclusions=True) + narrative(N, 'VSGREP', '')))
    body.append(sec('gate', 'Routing grep and CORTEX: the search-first gate (#54)', narrative(N, 'GATE_LEAD', ''), p54_section(d['p47'], N, for_conclusions=True) + narrative(N, 'GATE', '')))
    body.append(sec('worked', 'What worked, what failed, and why', '', narrative(N, 'WORKED')))
    body.append(sec('interactions', 'Interactions: the parts of the best configuration (#38)', '', narrative(N, 'INTERACTIONS') + effects_section({k: v for k, v in d['ae'].items() if k.endswith('v1')})))
    body.append(sec('refans', 'Referee versus answers', '', narrative(N, 'REFANS')))
    body.append(sec('architecture', 'Architectural findings', '', narrative(N, 'ARCH')))
    body.append(sec('limits', 'Limitations', '', narrative(N, 'LIMITS')))
    body.append(sec('recs', 'Recommendations and future research', '', narrative(N, 'RECS')))
    nav = [('bottom', 'Bottom line'), ('vsgrep', 'vs grep'), ('gate', 'Gate'), ('worked', 'What worked'), ('interactions', 'Interactions'),
           ('refans', 'Referee vs answers'), ('architecture', 'Architecture'), ('limits', 'Limitations'), ('recs', 'Recommendations')]
    return K.page('CORTEX overnight conclusions, 2026-11-09', f'Scientific synthesis · built {d["built"]}', narrative(N, 'CONC_SUBTITLE', 'What the night established about beating plain grep on the raw archive, with 95% intervals.'),
                  nav, ''.join(body), f'Built {E(d["built"])}; numbers from the result files, interpretation in tests/tools/night2_narrative.py. Dev sets only.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(REPO / 'reports' / '2026-11-09'))
    ap.add_argument('--readings', action='store_true', help='print the #49/#50 readings as JSON and exit')
    a = ap.parse_args()
    if a.readings:
        D = p47_data()
        print(json.dumps({'p47': p47_readings(D), 'p54': p54_readings(D)}, indent=1, default=str))
        return
    try:
        import night2_narrative as N
    except ImportError:
        N = None
    built = sh('date', '+%Y-%m-%d %H:%M %Z').strip()
    d = {'git': gitlog(), 'usage': usage_rows(), 'refs': new_refs(), 'ledger': ledger(), 'flags': flags_tables(),
         'ref': referee_rows(), 'ae': AE.effects(), 'p47': p47_data(), 'built': built}
    for name, fn in (('OVERNIGHT_WORK.html', work_page), ('OVERNIGHT_CONCLUSIONS.html', conclusions_page)):
        t = fn(d, N)
        for priv, pub in PRIVATE:                  # safety net: private names and home paths never leave the repo
            t = t.replace(priv, pub)
        Path(a.out, name).write_text(t, encoding='utf-8')
        print('wrote', Path(a.out, name), f'{len(t):,} chars')


if __name__ == '__main__':
    main()
