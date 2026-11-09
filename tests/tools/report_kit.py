"""Offline HTML report toolkit for the overnight CORTEX reports: one inline stylesheet (light + dark + print), SVG charts
(forest plot of paired deltas with 95% CIs, grouped bars) that carry their own table view, KPI cards and status
badges (icon + label, never colour alone). No external assets: the files open without a network.
Colours: dataviz reference palette (categorical slots 1-4 and the status palette), validated for both modes."""
import html

E = html.escape

SERIES = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100']          # categorical slots 1-4 (light); dark steps in CSS
SERIES_DARK = ['#3987e5', '#d95926', '#199e70', '#c98500']
STATUS = {'keep': ('#0ca30c', '✓', 'KEEP'), 'drop': ('#d03b3b', '✕', 'DROP'),
          'inconclusive': ('#fab219', '?', 'INCONCLUSIVE'), 'incomplete': ('#898781', '…', 'INCOMPLETE'),
          'not-measured': ('#898781', '–', 'NOT MEASURED'), 'built': ('#ec835a', '◆', 'BUILT, UNMEASURED'),
          'control': ('#6f6d68', '○', 'CONTROL'), 'flagged': ('#ec835a', '!', 'REGRESSION FLAGGED'),
          'letter': ('#ec835a', '≈', 'KEEP BY LETTER ONLY'), 'notkept': ('#d03b3b', '✕', 'NOT KEPT'),
          'candidate': ('#0ca30c', '◇', 'REFEREE KEEP · CANDIDATE'), 'unread': ('#898781', '…', 'READING PENDING'),
          'holds': ('#0ca30c', '✓', 'HOLDS'), 'fails': ('#6f6d68', '✕', 'DOES NOT HOLD'),
          'helpful': ('#0ca30c', '✓', 'HELPFUL'), 'harmful': ('#d03b3b', '✕', 'HARMFUL'),
          'notresolved': ('#fab219', '?', 'NOT RESOLVED'),
          'void': ('#d03b3b', '⊘', 'VOID · TREATMENT NOT DELIVERED'), 'replicate': ('#6f6d68', '↻', 'REPLICATE (DESCRIPTIVE)')}

CSS = """
:root{--bg:#f9f9f7;--card:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--muted:#6f6d68;--line:#e1e0d9;--axis:#c3c2b7;
--accent:#2a78d6;--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;--s4:#eda100;--good:#0ca30c;--bad:#d03b3b;--warn:#fab219;
--shadow:0 1px 2px rgba(0,0,0,.04),0 4px 16px rgba(0,0,0,.05);color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#0d0d0d;--card:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--muted:#9a988f;
--line:#2c2c2a;--axis:#383835;--accent:#3987e5;--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;
--shadow:0 1px 2px rgba(0,0,0,.4);color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent)}code,kbd,.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.88em}
header.top{background:linear-gradient(135deg,#0e1b2e 0%,#17325a 60%,#1f4e8c 100%);color:#f4f6fb;padding:44px 0 36px}
header.top .wrap{display:grid;gap:10px}header.top h1{margin:0;font-size:clamp(26px,4vw,40px);line-height:1.15;letter-spacing:-.01em}
header.top p{margin:0;max-width:880px;color:#d6deeb}.eyebrow{text-transform:uppercase;letter-spacing:.14em;font-size:12px;color:#9fb8de}
.wrap{max-width:1180px;margin:0 auto;padding:0 24px}
nav.toc{position:sticky;top:0;z-index:5;background:color-mix(in oklab,var(--card) 92%,transparent);backdrop-filter:blur(8px);
border-bottom:1px solid var(--line)}nav.toc .wrap{display:flex;gap:4px;overflow-x:auto;padding-top:8px;padding-bottom:8px}
nav.toc a{white-space:nowrap;text-decoration:none;color:var(--ink2);font-size:13px;padding:6px 10px;border-radius:999px}
nav.toc a:hover,nav.toc a:focus{background:var(--line);color:var(--ink)}
main section{padding:34px 0 8px;scroll-margin-top:56px}main h2{font-size:24px;margin:0 0 6px;letter-spacing:-.01em}
main h3{font-size:17px;margin:18px 0 6px}.lead{color:var(--ink2);max-width:900px;margin:0 0 14px}
.grid{display:grid;gap:14px}.g2{grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}
.g3{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}.g4{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}
.grid>*{min-width:0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;box-shadow:var(--shadow)}
.kpi .label{color:var(--ink2);font-size:13px}.kpi .value{font-size:clamp(20px,2.3vw,30px);font-weight:650;line-height:1.15;margin:4px 0;overflow-wrap:anywhere}
.kpi .sub{color:var(--muted);font-size:12.5px}
.badge{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:600;padding:2px 9px;border-radius:999px;
border:1px solid currentColor;white-space:nowrap}.badge i{font-style:normal}
.callout{border-left:4px solid var(--accent);background:var(--card);padding:12px 16px;border-radius:0 12px 12px 0;margin:12px 0}
.callout.warn{border-left-color:var(--warn)}.callout.bad{border-left-color:var(--bad)}.callout.good{border-left-color:var(--good)}
table{border-collapse:collapse;width:100%;font-size:13.5px}th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);
vertical-align:top}th{font-weight:600;color:var(--ink2);background:color-mix(in oklab,var(--line) 35%,transparent)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}.tbl{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card)}
details{border:1px solid var(--line);border-radius:12px;background:var(--card);padding:10px 14px;margin:10px 0}
details summary{cursor:pointer;font-weight:600}figure{margin:0}figcaption{color:var(--ink2);font-size:13px;margin-bottom:6px}
.chart svg{width:100%;height:auto;display:block}.chart text{fill:var(--ink2);font-size:11px}
.chart .axis{stroke:var(--axis)}.chart .grid{stroke:var(--line)}.chart .zero{stroke:var(--muted);stroke-width:1.2}
.timeline{list-style:none;margin:0;padding:0;border-left:2px solid var(--line)}
.timeline li{position:relative;padding:4px 0 14px 18px}.timeline li::before{content:"";position:absolute;left:-7px;top:10px;
width:12px;height:12px;border-radius:50%;background:var(--accent);border:2px solid var(--card)}
.timeline time{font-weight:650;font-variant-numeric:tabular-nums;margin-right:8px}
.pill{display:inline-block;font-size:11.5px;padding:1px 8px;border-radius:999px;background:var(--line);color:var(--ink2)}
footer{color:var(--muted);font-size:12.5px;padding:30px 0 50px}
@media print{nav.toc{display:none}header.top{background:#fff;color:#000;padding:10px 0}header.top p{color:#333}
.card,.tbl,details{box-shadow:none;break-inside:avoid}details{display:block}details>*{display:block}
body{background:#fff;color:#000}a{color:#000}section{break-inside:auto}}
"""


def badge(status):
    c, icon, label = STATUS.get(status, STATUS['not-measured'])
    return f'<span class="badge" style="color:{c}"><i aria-hidden="true">{icon}</i>{E(label)}</span>'


def kpi(label, value, sub=''):
    return (f'<div class="card kpi"><div class="label">{E(label)}</div><div class="value">{E(value)}</div>'
            f'<div class="sub">{E(sub)}</div></div>')


def table(head, rows, num_cols=()):
    th = ''.join(f'<th class="{"n" if i in num_cols else ""}">{E(h)}</th>' for i, h in enumerate(head))
    body = ''.join('<tr>' + ''.join(f'<td class="{"n" if i in num_cols else ""}">{c}</td>' for i, c in enumerate(r)) + '</tr>'
                   for r in rows)
    return f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def fmt_ci(t, digits=3, scale=1.0, unit=''):
    if not t or t[0] is None:
        return 'NOT MEASURED'
    m, lo, hi = (x * scale for x in t)
    return f'{m:+.{digits}f}{unit} [{lo:+.{digits}f}, {hi:+.{digits}f}]'


def forest(rows, title, xlabel, width=760):
    """rows: [(label, (mean, lo, hi) or None, status)] -> SVG forest plot with a zero line and a table view."""
    vals = [v for _, t, _ in rows if t and t[0] is not None for v in t]
    lo = min(vals + [0.0])
    hi = max(vals + [0.0])
    pad = (hi - lo) * .12 or .01
    lo, hi = lo - pad, hi + pad
    left, right, top, rh = 250, 24, 26, 30
    h = top + rh * len(rows) + 40
    x = lambda v: left + (v - lo) / (hi - lo) * (width - left - right)
    out = [f'<svg viewBox="0 0 {width} {h}" role="img" aria-label="{E(title)}"><title>{E(title)}</title>']
    for k in range(5):                                          # gridlines at 5 clean ticks
        v = lo + (hi - lo) * k / 4
        out.append(f'<line class="grid" x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top - 8}" y2="{h - 34}"/>'
                   f'<text x="{x(v):.1f}" y="{h - 18}" text-anchor="middle">{v:+.3f}</text>')
    out.append(f'<line class="zero" x1="{x(0):.1f}" x2="{x(0):.1f}" y1="{top - 12}" y2="{h - 34}"/>')
    for i, (label, t, status) in enumerate(rows):
        y = top + rh * i + rh / 2
        c = STATUS.get(status, STATUS['not-measured'])[0]
        out.append(f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" style="font-size:12px">{E(label[:42])}</text>')
        if t and t[0] is not None:
            m, a, b = t
            out.append(f'<g><title>{E(label)}: {fmt_ci(t)}</title>'
                       f'<line x1="{x(a):.1f}" x2="{x(b):.1f}" y1="{y:.1f}" y2="{y:.1f}" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/>'
                       f'<circle cx="{x(m):.1f}" cy="{y:.1f}" r="5.5" fill="{c}" stroke="var(--card)" stroke-width="2"/></g>')
        else:
            out.append(f'<text x="{x(0) + 8:.1f}" y="{y + 4:.1f}" style="font-size:11px">{"INCOMPLETE" if status == "incomplete" else "NOT MEASURED"}</text>')
    out.append(f'<text x="{(left + width - right) / 2:.1f}" y="{h - 3}" text-anchor="middle">{E(xlabel)}</text></svg>')
    tv = table(['Item', 'Δ [95% CI]', 'Decision'], [[E(l), fmt_ci(t) if t else ('INCOMPLETE' if s == 'incomplete' else 'NOT MEASURED'), badge(s)] for l, t, s in rows], num_cols=(1,))
    used = list(dict.fromkeys(s for _, _, s in rows))
    legend = '<p style="margin:6px 0 0;font-size:12px">' + ' '.join(badge(s) for s in used) + '</p>'
    return (f'<figure class="card chart"><figcaption>{E(title)}</figcaption>{"".join(out)}{legend}'
            f'<details><summary>Table view</summary>{tv}</details></figure>')


def bars(groups, series, values, title, ylabel, ymax=1.0, width=760, fmt='{:.3f}'):
    """values[s][g] -> grouped bars (one colour per series, legend + table view). Bars start at 0 (no truncated axis)."""
    left, right, top, bottom = 46, 16, 30, 54
    h = 300
    pw, ph = width - left - right, h - top - bottom
    gw = pw / max(1, len(groups))
    bw = min(22, (gw - 14) / max(1, len(series)) - 3)
    y = lambda v: top + ph - (v / ymax) * ph
    out = [f'<svg viewBox="0 0 {width} {h}" role="img" aria-label="{E(title)}"><title>{E(title)}</title>']
    for k in range(5):
        v = ymax * k / 4
        out.append(f'<line class="grid" x1="{left}" x2="{width - right}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>'
                   f'<text x="{left - 6}" y="{y(v) + 4:.1f}" text-anchor="end">{fmt.format(v)}</text>')
    for gi, g in enumerate(groups):
        cx = left + gw * gi + gw / 2
        x0 = cx - (len(series) * (bw + 3)) / 2
        for si, s in enumerate(series):
            v = values[si][gi]
            if v is None:
                continue
            bx = x0 + si * (bw + 3)
            hgt = max(0.0, y(0) - y(v))
            out.append(f'<g><title>{E(s)} · {E(g)}: {fmt.format(v)}</title><path d="M{bx:.1f},{y(0):.1f} v{-max(0, hgt - 4):.1f} '
                       f'q0,-4 4,-4 h{bw - 8:.1f} q4,0 4,4 v{max(0, hgt - 4):.1f} z" fill="var(--s{si % 4 + 1})"/></g>')
        out.append(f'<text x="{cx:.1f}" y="{h - bottom + 16}" text-anchor="middle" style="font-size:11.5px">{E(g)}</text>')
    out.append(f'<line class="axis" x1="{left}" x2="{width - right}" y1="{y(0):.1f}" y2="{y(0):.1f}"/>')
    lx = left
    for si, s in enumerate(series):
        out.append(f'<rect x="{lx}" y="8" width="11" height="11" rx="3" fill="var(--s{si % 4 + 1})"/>'
                   f'<text x="{lx + 16}" y="18" style="font-size:11.5px">{E(s)}</text>')
        lx += 22 + 7 * len(s)
    out.append(f'<text x="{left}" y="{h - 8}">{E(ylabel)}</text></svg>')
    tv = table(['Set'] + list(series), [[E(g)] + ['NOT MEASURED' if values[si][gi] is None else fmt.format(values[si][gi])
                                                   for si in range(len(series))] for gi, g in enumerate(groups)],
               num_cols=tuple(range(1, len(series) + 1)))
    return (f'<figure class="card chart"><figcaption>{E(title)}</figcaption>{"".join(out)}'
            f'<details><summary>Table view</summary>{tv}</details></figure>')


def page(title, eyebrow, subtitle, nav, body, foot):
    links = ''.join(f'<a href="#{E(i)}">{E(t)}</a>' for i, t in nav)
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, '
            f'initial-scale=1"><link rel="icon" href="data:,"><title>{E(title)}</title><style>{CSS}</style></head><body>'
            f'<header class="top"><div class="wrap"><div class="eyebrow">{E(eyebrow)}</div><h1>{E(title)}</h1>'
            f'<p>{subtitle}</p></div></header><nav class="toc" aria-label="Sections"><div class="wrap">{links}</div></nav>'
            f'<main class="wrap">{body}</main><footer class="wrap">{foot}</footer></body></html>')
