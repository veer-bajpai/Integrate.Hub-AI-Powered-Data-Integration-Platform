"""IntegrateHub — design set 2 (11–20), built only from the dashboard-design and ui-ux-pro-max skills.

Each design = one named layout from dashboard-design/layout-ideas.md × one style row from
ui-ux-pro-max (styles.csv / colors.csv / typography.csv).

Screen question: "Is every source flowing, and is the data clean?"
Numbers (demo seed): records 14d 58 · this week 23 (was 35) · unique 46 · open duplicates 12
(8 this week, was 4) · sync success 7d 10/14 = 71.4% (4 Legacy retries failed) · completeness 340/348 = 97.7% (phone 86%).
Problem rules: connector failing (Legacy feed 503) · duplicate rate > 10% (20.7%) ·
field completeness < 99% (phone) · REST source not synced > 72 h (Partner API, Nov 27).
Actions: Retry · Review · Add rule · Sync now.
Company and role counts are illustrative sample data (they sum to the 46 unique contacts).
"""
from pathlib import Path

OUT = Path(__file__).parent / "designs2"
OUT.mkdir(exist_ok=True)

DAYS = ["Nov 17", "Nov 18", "Nov 19", "Nov 20", "Nov 21", "Nov 22", "Nov 23",
        "Nov 24", "Nov 25", "Nov 26", "Nov 27", "Nov 28", "Nov 29", "Nov 30"]
REC = [6, 6, 6, 6, 4, 3, 4, 3, 4, 4, 4, 3, 3, 2]
DUP14 = [0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 1, 1, 0, 1]
UNIQ = [6, 12, 18, 23, 26, 28, 31, 33, 35, 37, 40, 42, 45, 46]
COMPANIES = [("Northwind Logistics GmbH", 6, "+2"), ("Alpenblick Software AG", 5, "+2"), ("Quillon Legal Tech BV", 5, "+1"),
             ("Lumen Retail SL", 4, "+1"), ("Vireo Mobility GmbH", 4, "+1"), ("Corvid Robotics GmbH", 4, "+1"),
             ("Brightline Payments SAS", 4, "+1"), ("Fjord Analytics AS", 3, "new"), ("Kestrel Health BV", 3, "0"),
             ("Saffron Foods SpA", 3, "0")]
FIELDS = [("email", 100), ("first_name", 100), ("last_name", 100), ("company", 100), ("role", 100), ("phone", 86)]
CONN = [  # name, kind, records, last sync, state, 30-day pattern (u=up, w=warn, d=down, n=no data)
    ("crm_export_contacts.csv", "CSV", 38, "Nov 24", "ok", "n" * 6 + "u" * 24),
    ("Partner API · contacts", "REST", 12, "Nov 27", "stale", "n" * 25 + "u" * 5),
    ("Website demo requests", "Webhook", 8, "Nov 30", "ok", "n" * 27 + "uuw"),
    ("Legacy reseller feed", "REST", 0, "Nov 29", "down", "n" * 28 + "dd"),
]


def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")


def bars(vals, w, h, pale, solid, lit=None, labels=None, gap=8, radius=5, lab="#66666d", font="inherit",
         cap=True, partial_last=True, tip=None, tipbg="#1f2530", lab_every=2, maxv=None):
    """Pastel bars with a solid cap; one lit bar; today's unfinished bar dashed (dashboard-design rules)."""
    n, m = len(vals), maxv or max(vals) or 1
    lh = 18 if labels else 0
    top = 44 if tip else 4
    bw = (w - gap * (n - 1)) / n
    s = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible">']
    for i, v in enumerate(vals):
        bh = max((h - lh - top) * v / m, 2)
        x, y = i * (bw + gap), h - lh - bh
        is_lit = (i == lit)
        if partial_last and i == n - 1:
            s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{radius}" fill="{solid if is_lit else pale}" fill-opacity="{0.35 if is_lit else 1}" stroke="{solid}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        else:
            s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{radius}" fill="{solid if is_lit else pale}"/>')
            if cap and not is_lit:
                s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="3" rx="1.5" fill="{solid}"/>')
        if labels and (i % lab_every == 0 or i == n - 1):
            s.append(f'<text x="{x + bw / 2:.1f}" y="{h - 3}" font-size="11" text-anchor="middle" fill="{lab}" font-family="{font}">{labels[i]}</text>')
        if tip and is_lit:
            cx = x + bw / 2
            tw = max(len(tip[0]) * 8.2, len(tip[1]) * 6.2) + 22
            s.append(f'<g transform="translate({cx - tw / 2:.1f},{max(y - 46, 0):.1f})"><rect width="{tw:.0f}" height="38" rx="8" fill="{tipbg}"/>'
                     f'<text x="10" y="17" font-size="14" font-weight="600" fill="#fff" font-family="{font}">{tip[0]}</text>'
                     f'<text x="10" y="31" font-size="10.5" fill="#b8bfcc" font-family="{font}">{tip[1]}</text></g>')
    return "".join(s) + "</svg>"


def spark(vals, w, h, color, sw=1.5, fill=None, dashed_last=True):
    n, m = len(vals), max(vals) or 1
    pts = [(i * w / (n - 1), h - 3 - (h - 6) * v / m) for i, v in enumerate(vals)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts[:-1])
    s = f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
    if fill:
        s += f'<path d="{d} L{pts[-2][0]:.1f},{h} L0,{h} Z" fill="{fill}"/>'
    s += f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
    if dashed_last:
        s += f'<path d="M{pts[-2][0]:.1f},{pts[-2][1]:.1f} L{pts[-1][0]:.1f},{pts[-1][1]:.1f}" stroke="{color}" stroke-width="{sw}" stroke-dasharray="3 3" fill="none"/>'
    return s + "</svg>"


def uptime(pattern, up, warn, down, none, w=7, h=26, gap=3):
    col = {"u": up, "w": warn, "d": down, "n": none}
    out = []
    for c in pattern:
        st = f"background:{col[c]}" if c != "n" else f"border:1px dashed {none};background:transparent"
        out.append(f'<i style="display:inline-block;width:{w}px;height:{h}px;margin-right:{gap}px;border-radius:2px;{st}"></i>')
    return "".join(out)


def ticks(pct, color, empty, n=60, h=26, marker=None, mcolor="#17171a"):
    filled = round(pct / 100 * n)
    out = []
    for i in range(n):
        c = color if i < filled else empty
        if marker is not None and i == marker:
            c = mcolor
        out.append(f'<i style="display:inline-block;width:2px;height:{h}px;margin-right:3px;background:{c};border-radius:1px"></i>')
    return "".join(out)


def page(title, css, body, w=1440, h=900):
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<style>*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:{w}px;min-height:{h}px}}
.tnum{{font-variant-numeric:tabular-nums}}{css}</style></head><body>{body}</body></html>"""


D = {}

# =====================================================================================
# 11 · STATUS BOARD × Real-Time Monitoring  (house tokens, Inter)
#   layout-ideas §3 · ui-ux-pro-max style "real-time-monitoring" (pulse live dot, status colours)
# =====================================================================================
css = """:root{--page:#f8f8f6;--card:#fff;--soft:#f1f1ef;--ink:#17171a;--ink2:#48484d;--muted:#66666d;--line:rgba(0,0,0,.075);
--accent:#3e63dd;--warn:#c98a00;--down:#d23f45;--live:#12a150}
body{font-family:Inter;background:var(--page);color:var(--ink);font-size:14px;letter-spacing:-.1px}
.top{display:flex;justify-content:space-between;align-items:center;padding:18px 32px;border-bottom:1px solid var(--line);background:#fff}
.nav{display:flex;gap:4px}.nav span{padding:7px 12px;border-radius:8px;color:var(--ink2)}.nav span.a{background:var(--soft);color:var(--ink);font-weight:500}
.pill{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line);background:#fff;border-radius:99px;padding:6px 12px;font-size:13px;color:var(--ink2);margin-left:6px}
.live{width:7px;height:7px;border-radius:50%;background:var(--live);box-shadow:0 0 0 3px rgba(18,161,80,.18)}
.wrap{padding:22px 32px;display:grid;gap:16px}
.banner{display:flex;justify-content:space-between;align-items:center;background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 18px}
.state{display:flex;align-items:center;gap:10px;font-weight:500}.state i{width:10px;height:10px;border-radius:50%;background:var(--down);box-shadow:0 0 0 4px rgba(210,63,69,.15)}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.strip{display:grid;grid-template-columns:repeat(5,1fr)}
.tile{padding:16px 18px;border-right:1px solid var(--line)}.tile:last-child{border:0}
.lbl{color:var(--ink2);font-size:13px}.val{font-size:30px;font-weight:600;letter-spacing:-.03em;margin:6px 0 2px}
.base{color:var(--muted);font-size:13px}.wn{color:var(--warn);font-weight:500}.dn{color:var(--down);font-weight:500}
.inc{display:grid;grid-template-columns:1fr 360px;gap:0}
.inc .l{padding:18px 20px;border-right:1px solid var(--line)}
.chip{display:inline-block;font-size:12px;font-weight:500;border-radius:6px;padding:2px 8px}
.chip.d{background:rgba(210,63,69,.1);color:var(--down)}.chip.w{background:rgba(201,138,0,.12);color:#8a5f00}.chip.g{background:var(--soft);color:var(--ink2)}
.tl{margin-top:14px;border-left:2px solid var(--line);padding-left:16px}
.tl div{position:relative;padding:6px 0;font-size:13.5px}.tl div:before{content:"";position:absolute;left:-21px;top:12px;width:8px;height:8px;border-radius:50%;background:var(--muted)}
.tl div.r:before{background:var(--down)}.tl time{color:var(--muted);font-size:12.5px;margin-left:8px}
.btn{display:inline-block;border-radius:8px;padding:7px 12px;font-size:13px;font-weight:500;border:1px solid var(--line);background:#fff;margin-left:6px}
.btn.p{background:var(--accent);color:#fff;border-color:var(--accent)}
.row{display:grid;grid-template-columns:250px 1fr 110px 80px;align-items:center;gap:16px;padding:12px 20px;border-top:1px solid var(--line)}
.row:first-child{border:0}.nm b{font-weight:500;display:block}.nm small{color:var(--muted);font-size:12.5px}
.axis{display:grid;grid-template-columns:250px 1fr 110px 80px;gap:16px;padding:4px 20px 12px;color:var(--muted);font-size:12px}
"""
rows = ""
for n, k, r, last, st, pat in CONN:
    pct = {"ok": "100%", "stale": "100%", "down": "0%"}[st]
    chip = {"ok": '<span class="chip g">Operational</span>', "stale": '<span class="chip w">Stale · 3 d</span>', "down": '<span class="chip d">Down</span>'}[st]
    if k == "Webhook": chip = '<span class="chip w">1 rejected</span>'
    rows += f'<div class="row"><span class="nm"><b>{n}</b><small>{k} · {r} records</small></span><span>{uptime(pat, "#c9d3f5", "#e3b23c", "#d23f45", "#cfcfd4", w=22, gap=5)}</span><span>{chip}</span><span class="tnum" style="text-align:right;font-weight:500">{pct}</span></div>'
body = f"""<div class="top"><div style="display:flex;gap:28px;align-items:center"><b style="font-size:15px">IntegrateHub</b><div class="nav"><span class="a">Status</span><span>Records</span><span>Review · 12</span><span>Connectors</span><span>Destinations</span></div></div>
<div><span class="pill">Last 30 days</span><span class="pill"><i class="live"></i>Live · 17:02</span></div></div>
<div class="wrap">
<div class="banner"><span class="state"><i></i>1 connector down · 1 stale</span><span><span class="btn">Alert rules</span><span class="btn">Status page</span></span></div>
<div class="card strip">
<div class="tile"><div class="lbl">Records · 14 d</div><div class="val tnum">58</div><div class="base">23 this week · was 35</div></div>
<div class="tile"><div class="lbl">Unique contacts</div><div class="val tnum">46</div><div class="base">79% of records</div></div>
<div class="tile"><div class="lbl">Open duplicates</div><div class="val tnum wn">12</div><div class="base">rate 20.7% · goal 10%</div></div>
<div class="tile"><div class="lbl">Sync success · 7 d</div><div class="val tnum">71.4%</div><div class="base">10 of 14 runs</div></div>
<div class="tile"><div class="lbl">Completeness</div><div class="val tnum">97.7%</div><div class="base">goal 99% · phone 86%</div></div></div>
<div class="card inc"><div class="l"><div style="display:flex;justify-content:space-between;align-items:center"><div><span class="chip d">Open incident</span> <b style="margin-left:8px;font-weight:600">Legacy reseller feed · HTTP 503</b></div><span><span class="btn">Logs</span><span class="btn p">Retry now</span></span></div>
<div class="tl"><div class="r">Retry 3 failed · 503<time>Nov 30 · 14:12</time></div><div class="r">Retry 2 failed · 503<time>Nov 30 · 02:12</time></div><div class="r">Retry 1 failed · 503<time>Nov 29 · 14:12</time></div><div>First sync failed · 503<time>Nov 29 · 14:00</time></div></div></div>
<div style="padding:18px 20px"><div class="lbl" style="margin-bottom:10px">Since</div><div class="val tnum" style="font-size:26px">27 h</div><div class="base" style="margin-bottom:16px">0 records ever</div>
<div class="lbl" style="margin-bottom:8px">Next retry</div><div style="font-weight:500;margin-bottom:16px">in 12 min · backoff 12 h</div>
<div class="lbl" style="margin-bottom:8px">Alerted</div><div><span class="chip g">Slack #data-ops</span> <span class="chip g">veer@</span></div></div></div>
<div class="card" style="padding-top:12px">{rows}<div class="axis"><span></span><span style="display:flex;justify-content:space-between"><span>30 days ago</span><span>today</span></span><span></span><span style="text-align:right">uptime</span></div></div>
</div>"""
D["11_status_board"] = ("Status Board", "layout §3 Status board", "real-time-monitoring", page("11", css, body))

# =====================================================================================
# 12 · MONITOR GRID × Data-Dense Dashboard  (colors.csv "B2B Service": navy #0F172A + blue #0369A1, Fira Sans)
# =====================================================================================
css = """:root{--page:#f8fafc;--card:#fff;--ink:#0f172a;--ink2:#334155;--muted:#5b6678;--line:#e2e8f0;--accent:#0369a1;--warn:#c98a00}
body{font-family:'Fira Sans';background:var(--page);color:var(--ink);font-size:13px}
.app{display:grid;grid-template-columns:220px 1fr}
.side{background:#0f172a;color:#cbd5e1;min-height:100vh;padding:16px 12px}
.side b{color:#fff;display:block;padding:4px 8px 18px;font-size:15px}
.side span{display:flex;justify-content:space-between;padding:7px 8px;border-radius:6px}.side span.a{background:#1e293b;color:#fff}
.side em{font-style:normal;color:#94a3b8;font-size:12px}
.main{padding:14px 18px;display:grid;gap:10px;align-content:start}
.hdr{display:flex;justify-content:space-between;align-items:center}
.pill{border:1px solid var(--line);background:#fff;border-radius:6px;padding:5px 10px;margin-left:6px;color:var(--ink2)}
.card{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px}
.strip{display:grid;grid-template-columns:repeat(6,1fr);padding:0}
.t{padding:12px 14px;border-right:1px solid var(--line)}.t:last-child{border:0}
.t small{color:var(--ink2)}.t strong{display:block;font-size:24px;font-weight:600;margin:4px 0 2px}
.t span{color:var(--muted);font-size:12px}.w{color:#8a5f00}
.g2{display:grid;grid-template-columns:1fr 300px;gap:10px}
.hm{display:grid;grid-template-columns:190px repeat(14,1fr);gap:5px;align-items:center}
.hm span{height:32px;border-radius:9px;display:grid;place-items:center;font-size:12px;color:var(--ink)}
.hm .l{display:block;height:auto;place-items:unset}.hm .h{height:auto;color:var(--muted);font-size:11px}
.hm .h.now{color:var(--accent);font-weight:600}
.leg{display:flex;gap:12px;align-items:center;color:var(--muted);font-size:12px}.leg i{display:inline-block;width:16px;height:10px;border-radius:3px;margin-right:4px;vertical-align:middle}
.att div{display:flex;justify-content:space-between;align-items:center;padding:10px 0;border-top:1px solid var(--line)}
.att b{font-weight:500}.att small{display:block;color:var(--muted)}
.btn{border-radius:6px;padding:5px 10px;font-size:12px;font-weight:500;background:var(--accent);color:#fff}
.btn.s{background:#fff;color:var(--ink);border:1px solid var(--line)}
.bul{display:grid;grid-template-columns:110px 1fr 50px;gap:12px;align-items:center;padding:7px 0}
.track{position:relative;height:18px;border-radius:3px;background:linear-gradient(90deg,#e2e8f0 0 90%,#eef2f7 90% 99%,#f6f8fb 99%)}
.track i{position:absolute;left:0;top:6px;height:6px;border-radius:2px;background:var(--ink2)}
.track b{position:absolute;top:2px;width:2px;height:14px;background:var(--ink)}
table{width:100%;border-collapse:collapse}td,th{padding:7px 6px;border-top:1px solid var(--line);text-align:left;font-weight:400}th{color:var(--muted);font-size:11.5px;border:0}
td.n{text-align:right;font-variant-numeric:tabular-nums}
"""
def tier(v, mx=6):
    if v is None: return '<span style="border:1.5px dashed #cbd5e1;color:#94a3b8">—</span>'
    if v == "x": return '<span style="background:rgba(201,138,0,.30);font-weight:700;text-decoration:underline">▲ 503</span>'
    if v == 0: return '<span style="background:#f1f5f9;color:#94a3b8">0</span>'
    a = {1: .07, 2: .07, 3: .15, 4: .15, 5: .26, 6: .26}[v]
    return f'<span style="background:rgba(3,105,161,{a})">{v}</span>'
grid = {"crm_export_contacts.csv": [6, 6, 6, 6, 4, 3, 4, 3, 0, 0, 0, 0, 0, 0],
        "Partner API · contacts": [None] * 8 + [4, 4, 4, "x0", "x0", "x0"],
        "Website demo requests": [None] * 11 + [3, 3, 2],
        "Legacy reseller feed": [None] * 12 + ["x", "x"]}
hm = '<div class="hm"><span class="l"></span>' + "".join(f'<span class="h{" now" if i == 13 else ""}">{d.split()[1]}{" ●" if i == 13 else ""}</span>' for i, d in enumerate(DAYS))
for name, vals in grid.items():
    hm += f'<span class="l">{name}</span>'
    for v in vals:
        hm += '<span style="background:rgba(201,138,0,.14);color:#8a5f00;font-weight:600">late</span>' if v == "x0" else tier(v)
hm += "</div>"
bul = "".join(f'<div class="bul"><span>{f}</span><span class="track"><i style="width:{p}%;{"background:#c98a00" if p < 99 else ""}"></i><b style="left:99%"></b></span><span class="tnum" style="text-align:right">{p}%</span></div>' for f, p in FIELDS)
body = f"""<div class="app"><aside class="side"><b>IntegrateHub</b><span class="a">Monitor</span><span>Connectors <em>4</em></span><span>Records <em>58</em></span><span>Review <em>12</em></span><span>Destinations <em>3</em></span><span>Alert rules</span><span>Documents <em>3</em></span><span>Team</span><span>Audit log</span></aside>
<section class="main"><div class="hdr"><b style="font-size:17px;font-weight:600">Monitor</b><div><span class="pill">Nov 17 – 30</span><span class="pill">All connectors</span><span class="pill">● as of 17:02</span></div></div>
<div class="card strip"><div class="t"><small>Records</small><strong class="tnum">58</strong><span>23 wk · was 35</span></div><div class="t"><small>Unique</small><strong class="tnum">46</strong><span>79%</span></div>
<div class="t"><small>Duplicates</small><strong class="tnum w">12</strong><span>20.7% · goal 10%</span></div><div class="t"><small>Sync success 7 d</small><strong class="tnum">71.4%</strong><span>10 / 14</span></div>
<div class="t"><small>Completeness</small><strong class="tnum">97.7%</strong><span>goal 99%</span></div><div class="t"><small>Delivered</small><strong class="tnum">46</strong><span>HubSpot · 100%</span></div></div>
<div class="g2"><div class="card"><div style="display:flex;justify-content:space-between;margin-bottom:12px"><b style="font-weight:500">Records per connector · day</b><span class="leg"><span><i style="background:rgba(3,105,161,.07)"></i>1–2</span><span><i style="background:rgba(3,105,161,.15)"></i>3–4</span><span><i style="background:rgba(3,105,161,.26)"></i>5+</span><span><i style="background:rgba(201,138,0,.3)"></i>failed</span><span><i style="border:1px dashed #94a3b8"></i>not set up</span></span></div>{hm}</div>
<div class="card att"><b style="font-weight:500;display:block;margin-bottom:6px">Needs attention · 3</b>
<div><span><b>Legacy reseller feed</b><small>503 · since Nov 29</small></span><span class="btn">Retry</span></div>
<div><span><b>Partner API · contacts</b><small>no sync · 3 d</small></span><span class="btn">Sync now</span></div>
<div><span><b>12 duplicates</b><small>8 this week · was 4</small></span><span class="btn">Review</span></div>
<div><span><b>phone · 86%</b><small>8 webhook records</small></span><span class="btn s">Add rule</span></div></div></div>
<div class="g2" style="grid-template-columns:1fr 1fr"><div class="card"><b style="font-weight:500">Completeness by field · goal 99%</b>{bul}</div>
<div class="card"><b style="font-weight:500">Duplicates by source</b><table><tr><th>Source</th><th style="text-align:right">Records</th><th style="text-align:right">Duplicates</th><th style="text-align:right">Rate</th><th>14 d</th></tr>
<tr><td>CSV</td><td class="n">38</td><td class="n">5</td><td class="n">13.2%</td><td>{spark([0,0,0,1,1,1,1,1,0,0,0,0,0,0],110,20,"#94a3b8")}</td></tr>
<tr><td>REST</td><td class="n">12</td><td class="n w">5</td><td class="n w">41.7%</td><td>{spark([0,0,0,0,0,0,0,0,2,2,1,0,0,0],110,20,"#c98a00")}</td></tr>
<tr><td>Webhook</td><td class="n">8</td><td class="n">2</td><td class="n">25.0%</td><td>{spark([0,0,0,0,0,0,0,0,0,0,0,1,0,1],110,20,"#94a3b8")}</td></tr>
<tr><td><b style="font-weight:500">Total</b></td><td class="n">58</td><td class="n">12</td><td class="n">20.7%</td><td></td></tr></table></div></div></section></div>"""
D["12_monitor_grid"] = ("Monitor Grid", "layout §4 Monitor grid", "data-dense-dashboard + B2B Service palette", page("12", css, body))

# =====================================================================================
# 13 · CLASSIC STRIP × Minimalism & Swiss  (0 radius, no shadow, single accent)
# =====================================================================================
css = """:root{--ink:#000;--ink2:#3d3d3d;--muted:#666;--line:#e6e6e6;--accent:#3e63dd;--warn:#c98a00}
body{font-family:Inter;background:#fff;color:var(--ink);font-size:14px}
.top{display:flex;justify-content:space-between;align-items:center;padding:20px 48px;border-bottom:1px solid var(--ink)}
.top nav span{margin-right:26px;color:var(--ink2)}.top nav span.a{color:var(--ink);font-weight:600}
.tb span{border:1px solid var(--line);padding:6px 12px;margin-left:-1px;font-size:13px}.tb span.a{background:#000;color:#fff;border-color:#000}
.wrap{padding:28px 48px}
.strip{display:grid;grid-template-columns:repeat(5,1fr);border-top:1px solid var(--ink);border-bottom:1px solid var(--line)}
.t{padding:16px 16px 18px;border-right:1px solid var(--line)}.t:last-child{border:0}
.t.sel{background:rgba(62,99,221,.06);box-shadow:inset 0 0 0 1px rgba(62,99,221,.2)}
.t small{font-size:12px;color:var(--ink2);text-transform:uppercase;letter-spacing:.06em}.t strong{display:block;font-size:40px;font-weight:600;letter-spacing:-.04em;margin:8px 0 4px}
.t span{color:var(--muted);font-size:13px}.t.sel small{color:var(--accent)}
.chart{padding:26px 0 8px;border-bottom:1px solid var(--line)}
.lists{display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:40px;padding-top:24px}
.lists h3{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid var(--ink)}
.li{display:flex;justify-content:space-between;padding:8px 0;position:relative;font-size:13.5px}
.li:after{content:"";position:absolute;left:0;bottom:0;height:3px;border-radius:2px;background:rgba(62,99,221,.18);width:var(--w)}
.li b{font-weight:500;font-variant-numeric:tabular-nums}
.w{color:var(--warn)}
"""
def lst(title, items, mx):
    return f'<div><h3>{title}</h3>' + "".join(f'<div class="li" style="--w:{v / mx * 100:.0f}%"><span>{n}</span><b class="{c}">{lbl}</b></div>' for n, v, lbl, c in items) + "</div>"
body = f"""<div class="top"><div style="display:flex;align-items:center;gap:40px"><b style="font-size:16px;letter-spacing:-.02em">IntegrateHub</b><nav><span class="a">Overview</span><span>Records</span><span>Review</span><span>Connectors</span><span>Documents</span></nav></div>
<div class="tb"><span>7 d</span><span class="a">14 d</span><span>30 d</span><span style="margin-left:12px">All sources ▾</span></div></div>
<div class="wrap"><div class="strip"><div class="t sel"><small>Records</small><strong class="tnum">58</strong><span>23 this week · was 35</span></div>
<div class="t"><small>Unique</small><strong class="tnum">46</strong><span>79%</span></div><div class="t"><small>Duplicates</small><strong class="tnum w">12</strong><span>goal &lt; 10%</span></div>
<div class="t"><small>Sync success</small><strong class="tnum">71.4%</strong><span>10 / 14 runs</span></div><div class="t"><small>Completeness</small><strong class="tnum">97.7%</strong><span>goal 99%</span></div></div>
<div class="chart">{bars(REC, 1344, 230, "rgba(62,99,221,.14)", "#3e63dd", lit=10, labels=DAYS, gap=18, radius=0, lab="#666", tip=("4 records", "Nov 27 · Partner API"), lab_every=1)}</div>
<div class="lists">{lst("Sources", [("CSV", 38, "38", ""), ("REST", 12, "12", ""), ("Webhook", 8, "8", "")], 38)}
{lst("Connectors", [("crm_export_contacts.csv", 38, "38", ""), ("Partner API · contacts", 12, "12", ""), ("Website demo requests", 8, "8", ""), ("Legacy reseller feed", 0, "503", "w")], 38)}
{lst("Accounts", [(n, v, str(v), "") for n, v, d in COMPANIES[:5]], 6)}
{lst("Fields filled", [(f, p, f"{p}%", "w" if p < 99 else "") for f, p in FIELDS[3:]], 100)}</div></div>"""
D["13_classic_strip_swiss"] = ("Classic Strip · Swiss", "layout §1 Classic strip", "minimalism-and-swiss-style", page("13", css, body))

# =====================================================================================
# 14 · WALL × Dark Mode OLED  (TV / on-call screen, only the bad number coloured)
# =====================================================================================
css = """body{font-family:'Inter Display',Inter;background:#000;color:#e0e0e0;font-size:16px;padding:34px 40px}
.top{display:flex;justify-content:space-between;color:#8c8c95;font-size:18px;margin-bottom:28px}
.g{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-bottom:20px}
.c{background:#0b0b0d;border:1px solid #1c1c20;border-radius:18px;padding:26px 28px;position:relative;overflow:hidden;height:250px}
.c small{font-size:18px;color:#8c8c95}.c strong{display:block;font-size:110px;font-weight:600;letter-spacing:-.05em;line-height:1;margin-top:18px;color:#f3f3f5}
.c .sp{position:absolute;left:0;right:0;bottom:0;opacity:.6}
.c.bad strong{color:#ff6b70}.c.bad{border-color:#3a1517}
.c.warn strong{color:#f6b100}
.g2{display:grid;grid-template-columns:1.4fr 1fr;gap:20px}
.c2{background:#0b0b0d;border:1px solid #1c1c20;border-radius:18px;padding:24px 28px}
.c2 small{font-size:18px;color:#8c8c95}
.r{display:flex;justify-content:space-between;align-items:center;padding:14px 0;border-top:1px solid #1c1c20;font-size:20px}
.r b{font-weight:500}.r i{width:12px;height:12px;border-radius:50%;display:inline-block;margin-right:12px;background:#3a3a40}
"""
body = f"""<div class="top"><span>IntegrateHub · Veer's workspace</span><span>Mon 30 Nov · 17:02 · auto-refresh 60 s</span></div>
<div class="g"><div class="c"><small>Records · 14 d</small><strong class="tnum">58</strong><div class="sp">{spark(REC, 330, 70, "#5a5a62", sw=2, fill="rgba(255,255,255,.03)")}</div></div>
<div class="c"><small>Unique contacts</small><strong class="tnum">46</strong><div class="sp">{spark(UNIQ, 330, 70, "#5a5a62", sw=2, fill="rgba(255,255,255,.03)")}</div></div>
<div class="c warn"><small>Open duplicates</small><strong class="tnum">12</strong><div class="sp">{spark(DUP14, 330, 70, "#6b5410", sw=2, fill="rgba(246,177,0,.05)")}</div></div>
<div class="c bad"><small>Connectors down</small><strong class="tnum">1</strong><div class="sp">{spark([0]*12+[1,1], 330, 70, "#5c2224", sw=2, fill="rgba(255,107,112,.06)")}</div></div></div>
<div class="g2"><div class="c2"><small>Records per day</small><div style="margin-top:18px">{bars(REC, 780, 280, "#1c1c22", "#7b96ff", lit=12, labels=DAYS, gap=14, radius=6, lab="#8c8c95", cap=False, tip=("3 records","Nov 29"), tipbg="#2a3548")}</div></div>
<div class="c2"><small>Connectors</small><div style="margin-top:10px">{"".join(f'<div class="r"><span><i style="background:{"#ff6b70" if s=="down" else ("#f6b100" if s=="stale" else "#3a3a40")}"></i>{n}</span><b class="tnum" style="color:{"#ff6b70" if s=="down" else ("#f6b100" if s=="stale" else "#e0e0e0")}">{"503" if s=="down" else ("3 d" if s=="stale" else r)}</b></div>' for n,k,r,l,s,p in CONN)}</div></div></div>"""
D["14_wall_oled"] = ("Wall · OLED TV mode", "layout §7 Wall", "dark-mode-oled", page("14", css, body))

# =====================================================================================
# 15 · LIST AND DETAIL × Drill-down Analytics  (colors.csv "Productivity Tool": teal #0D9488 + orange #EA580C, DM Sans)
# =====================================================================================
css = """:root{--page:#f0fdfa;--card:#fff;--ink:#0f1d1b;--ink2:#3c4a48;--muted:#5d6b69;--line:#d7ebe7;--accent:#0d9488;--act:#ea580c;--warn:#c98a00;--down:#d23f45}
body{font-family:'DM Sans';background:var(--page);color:var(--ink);font-size:14px}
.top{display:flex;justify-content:space-between;align-items:center;padding:16px 28px;background:#fff;border-bottom:1px solid var(--line)}
.crumb{color:var(--muted)}.crumb b{color:var(--ink);font-weight:600}
.app{display:grid;grid-template-columns:460px 1fr;height:840px}
.list{background:#fff;border-right:1px solid var(--line);padding:16px}
.search{border:1px solid var(--line);border-radius:10px;padding:9px 12px;color:var(--muted);margin-bottom:12px}
.seg{display:flex;background:#f1f7f6;border-radius:9px;padding:3px;margin-bottom:12px}.seg span{flex:1;text-align:center;padding:6px;border-radius:7px;color:var(--ink2);font-size:13px}.seg span.a{background:#fff;color:var(--ink);font-weight:500;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.it{display:grid;grid-template-columns:1fr 90px 54px;align-items:center;gap:10px;padding:12px;border-radius:12px;margin-bottom:4px}
.it.sel{background:rgba(13,148,136,.07);box-shadow:inset 0 0 0 1px rgba(13,148,136,.22)}
.it b{font-weight:500;display:block}.it small{color:var(--muted);font-size:12.5px}
.dp{font-size:12px;font-weight:500;border-radius:99px;padding:2px 8px;text-align:center}
.dp.g{background:#eef4f3;color:var(--ink2)}.dp.d{background:rgba(210,63,69,.1);color:var(--down)}.dp.w{background:rgba(201,138,0,.13);color:#8a5f00}
.det{padding:22px 28px;display:grid;gap:14px;align-content:start}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px}
.h{display:flex;justify-content:space-between;align-items:flex-start}
.btn{display:inline-block;border-radius:9px;padding:8px 14px;font-weight:500;font-size:13px;border:1px solid var(--line);background:#fff;margin-left:6px}.btn.p{background:var(--act);border-color:var(--act);color:#fff}
.kv{display:grid;grid-template-columns:repeat(4,1fr)}.kv div{padding:4px 16px;border-left:1px solid var(--line)}.kv div:first-child{border:0;padding-left:0}
.kv small{color:var(--ink2);font-size:13px}.kv strong{display:block;font-size:24px;font-weight:600;margin-top:4px}
.run{display:grid;grid-template-columns:120px 90px 1fr 90px;gap:12px;padding:10px 0;border-top:1px solid var(--line);font-size:13.5px}
.run:first-of-type{border:0}.mono{font-family:'DejaVu Sans Mono';font-size:12px;color:var(--ink2)}
.cfg{display:grid;grid-template-columns:170px 1fr;gap:8px 16px;font-size:13.5px}.cfg span:nth-child(odd){color:var(--muted)}
"""
items = [("Legacy reseller feed", "REST · Nov 29", [0]*14, "503", "d", True),
         ("Partner API · contacts", "REST · Nov 27", [0]*8+[4,4,4,0,0,0], "3 d", "w", False),
         ("Website demo requests", "Webhook · Nov 30", [0]*11+[3,3,2], "8", "g", False),
         ("crm_export_contacts.csv", "CSV · Nov 24", [6,6,6,6,4,3,4,3,0,0,0,0,0,0], "38", "g", False)]
lst15 = "".join(f'<div class="it{" sel" if sel else ""}"><span><b>{n}</b><small>{sub}</small></span>{spark(sp, 90, 26, "#d23f45" if c=="d" else ("#c98a00" if c=="w" else "#0d9488"))}<span class="dp {c}">{v}</span></div>' for n, sub, sp, v, c, sel in items)
body = f"""<div class="top"><span class="crumb">IntegrateHub / Connectors / <b>Legacy reseller feed</b></span><span><span class="btn">⌘K</span><span class="btn">+ Connector</span></span></div>
<div class="app"><div class="list"><div class="search">Search connectors, records, events</div><div class="seg"><span class="a">Connectors 4</span><span>Records 58</span><span>Duplicates 12</span></div>{lst15}
<div style="margin-top:18px;padding-top:14px;border-top:1px solid var(--line)"><div style="display:flex;justify-content:space-between;color:var(--muted);font-size:13px;margin-bottom:8px"><span>Records · 14 d</span><b class="tnum" style="color:var(--ink)">58</b></div>{bars(REC, 428, 90, "rgba(13,148,136,.16)", "#0d9488", labels=DAYS, gap=6, radius=4, lab="#5d6b69", font="DM Sans", lab_every=13)}</div></div>
<div class="det"><div class="card"><div class="h"><div><span class="dp d" style="display:inline-block">Down · 27 h</span><h2 style="font-size:24px;font-weight:600;margin-top:8px">Legacy reseller feed</h2><span style="color:var(--muted)">REST · GET 127.0.0.1:8765/flaky</span></div><div><span class="btn">Edit mapping</span><span class="btn">Pause</span><span class="btn p">Retry now</span></div></div>
<div class="kv" style="margin-top:18px"><div><small>Records</small><strong class="tnum">0</strong></div><div><small>Runs · 7 d</small><strong class="tnum">4</strong></div><div><small>Failures</small><strong class="tnum" style="color:var(--down)">4</strong></div><div><small>Next retry</small><strong class="tnum">12 min</strong></div></div></div>
<div class="card"><b style="font-weight:600">Runs</b><div style="margin-top:8px"><div class="run"><span class="mono">Nov 30 14:12</span><span class="dp d">503</span><span class="mono">partner API temporarily unavailable</span><span class="mono" style="text-align:right">212 ms</span></div>
<div class="run"><span class="mono">Nov 30 02:12</span><span class="dp d">503</span><span class="mono">partner API temporarily unavailable</span><span class="mono" style="text-align:right">198 ms</span></div>
<div class="run"><span class="mono">Nov 29 14:12</span><span class="dp d">503</span><span class="mono">partner API temporarily unavailable</span><span class="mono" style="text-align:right">205 ms</span></div>
<div class="run"><span class="mono">Nov 29 14:00</span><span class="dp d">503</span><span class="mono">partner API temporarily unavailable</span><span class="mono" style="text-align:right">231 ms</span></div></div></div>
<div class="card"><b style="font-weight:600;display:block;margin-bottom:12px">Configuration</b><div class="cfg"><span>Schedule</span><span>every 12 h · backoff ×2</span><span>Auth</span><span>Bearer · rotated Nov 27</span><span>Mapping</span><span>none · raw fields</span><span>Alerts</span><span>Slack #data-ops · email owner</span><span>Destination</span><span>HubSpot contacts</span></div></div></div></div>"""
D["15_list_detail"] = ("List & Detail · Connector drill-down", "layout §8 List and detail", "drill-down-analytics + Productivity Tool palette", page("15", css, body))

# =====================================================================================
# 16 · CONTROL CENTER × Bento Box Grid  (colors.csv "Analytics Dashboard": #1E40AF + amber #D97706; Montserrat + Inter)
# =====================================================================================
css = """:root{--page:#f5f5f7;--ink:#111827;--ink2:#3f4654;--muted:#626a78;--line:rgba(0,0,0,.07);--accent:#1e40af;--amber:#d97706}
body{font-family:Inter;background:var(--page);color:var(--ink);font-size:14px;padding:22px 28px}
h1,.mh{font-family:Montserrat}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}
.pill{background:#fff;border-radius:99px;padding:7px 13px;font-size:13px;margin-left:6px;color:var(--ink2);box-shadow:0 4px 6px rgba(0,0,0,.05)}
.g{display:grid;grid-template-columns:1fr 1fr 360px;grid-template-rows:auto auto;gap:16px}
.b{background:#fff;border-radius:24px;padding:20px;box-shadow:0 4px 6px rgba(0,0,0,.05)}
.b small{color:var(--ink2)}.big{font-size:36px;font-weight:600;letter-spacing:-.03em;margin:6px 0 2px;font-family:Montserrat}
.from{color:var(--muted);font-size:13px}
.acc{background:var(--accent);color:#fff}.acc small,.acc .from{color:#c7d2fe}
.mv{display:flex;justify-content:space-between;padding:10px 0;border-top:1px solid var(--line)}.mv b{font-weight:500}
.feed div{display:flex;gap:10px;padding:9px 0;border-top:1px solid var(--line);font-size:13px}.feed i{width:7px;height:7px;border-radius:50%;margin-top:6px;flex:none;background:#c4c8d0}
.feed small{color:var(--muted);display:block}
.ws{color:#8a5f00}
"""
body = f"""<div class="top"><div><h1 style="font-size:24px;font-weight:600">Hello, Veer</h1></div><div><span class="pill">14 days</span><span class="pill">All sources</span><span class="pill">● 17:02</span><span class="pill" style="background:#111827;color:#fff">Import</span></div></div>
<div class="g">
<div class="b acc"><small>Unique contacts</small><div class="big tnum">46</div><div class="from">from 31 · Nov 23</div><div style="margin-top:14px">{bars(UNIQ, 380, 110, "rgba(255,255,255,.18)", "#ffffff", lit=13, gap=6, radius=4, cap=False)}</div></div>
<div class="b"><small>Records</small><div class="big tnum">58</div><div class="from">23 this week · was 35</div><div style="margin-top:14px">{bars(REC, 380, 110, "rgba(30,64,175,.14)", "#1e40af", gap=6, radius=4)}</div></div>
<div class="b" style="grid-row:span 2"><b class="mh" style="font-weight:600">New unique · 7 d</b><div style="margin-top:10px">
<div class="mv"><span>Partner API</span><b class="tnum">+7</b></div><div class="mv"><span>Website webhook</span><b class="tnum">+6</b></div><div class="mv"><span>Berlin event CSV</span><b class="tnum">+2</b></div><div class="mv"><span>Duplicates</span><b class="tnum ws">+8</b></div><div class="mv"><span>Legacy feed</span><b class="tnum ws">503</b></div></div>
<b class="mh" style="font-weight:600;display:block;margin-top:18px">Live</b><div class="feed">
<div><i style="background:#d97706"></i><span>Legacy reseller feed · retry failed<small>14:12</small></span></div>
<div><i></i><span>Webhook accepted · Erik Jansen<small>17:00 · duplicate</small></span></div>
<div><i style="background:#d97706"></i><span>Webhook rejected · signature<small>16:58</small></span></div>
<div><i></i><span>Lena merged Anna Becker<small>15:40</small></span></div>
<div><i></i><span>46 contacts → HubSpot<small>15:41</small></span></div></div></div>
<div class="b"><small>Open duplicates</small><div class="big tnum" style="color:var(--amber)">12</div><div class="from">8 this week · was 4</div><div style="margin-top:14px">{bars(DUP14, 380, 90, "rgba(217,119,6,.16)", "#d97706", gap=6, radius=4)}</div></div>
<div class="b"><small>Sync success · 7 d</small><div class="big tnum">71.4%</div><div class="from">10 of 14 runs · goal 99%</div><div style="margin-top:22px">{ticks(71.4, "#1e40af", "#e5e7eb", n=70, h=44, marker=69)}</div><div style="display:flex;justify-content:space-between;color:var(--muted);font-size:13px;margin-top:8px"><span style="color:#8a5f00">4 failed · Legacy feed</span><span class="tnum">71.4%</span></div></div>
</div>"""
D["16_control_center_bento"] = ("Control Center · Bento", "layout §2 Control center", "bento-box-grid + Analytics Dashboard palette", page("16", css, body))

# =====================================================================================
# 17 · LEADERBOARD × Flat Design  (accounts by contacts; solid fills, no shadow, 2px radius)
# =====================================================================================
css = """:root{--ink:#1b1b1f;--ink2:#45454d;--muted:#64646c;--line:#ececee;--accent:#3e63dd;--money:#0f7f57}
body{font-family:'DM Sans';background:#fafafa;color:var(--ink);font-size:14px;padding:24px 32px}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}
.tabs span{padding:8px 14px;color:var(--ink2);border-radius:2px}.tabs span.a{background:var(--ink);color:#fff}
.card{background:#fff;border:1px solid var(--line);border-radius:2px;padding:20px;margin-bottom:16px}
.lb{display:grid;grid-template-columns:1fr 1fr;gap:0 40px}
.row{display:grid;grid-template-columns:26px 34px 1fr 90px 50px 56px;align-items:center;gap:12px;padding:12px 0;border-top:1px solid var(--line)}
.rk{color:var(--muted);font-variant-numeric:tabular-nums}
.av{width:34px;height:34px;border-radius:2px;display:grid;place-items:center;font-weight:700;font-size:12px;color:#1b1b1f}
.row b{font-weight:500}.row small{display:block;color:var(--muted);font-size:12.5px}
.val{font-weight:600;font-size:18px;text-align:right;font-variant-numeric:tabular-nums}
.dp{font-size:12px;font-weight:500;padding:2px 7px;border-radius:2px;text-align:center;background:#f1f1f3;color:var(--ink2)}
.dp.n{background:rgba(62,99,221,.12);color:var(--accent)}
.legend span{margin-left:16px;color:var(--ink2);font-size:13px}.legend i{display:inline-block;width:10px;height:10px;margin-right:6px;vertical-align:middle}
"""
tints = ["#dbe4ff", "#d3f0e4", "#fde7c8", "#f6d7e4", "#e5dcfb"]
stack = '<svg width="1330" height="170" viewBox="0 0 1330 170">'
bw = (1330 - 13 * 14) / 14
cum = UNIQ
for i, tot in enumerate(cum):
    x = i * (bw + 14); y0 = 150
    parts = [tot * f for f in (0.13, 0.11, 0.11, 0.09)]
    parts.append(tot - sum(parts))
    for j, p in enumerate(parts):
        hh = p / 46 * 140
        stack += f'<rect x="{x:.1f}" y="{y0 - hh:.1f}" width="{bw:.1f}" height="{hh:.1f}" fill="{["#3e63dd", "#6f8ae6", "#9fb1ef", "#c7d2f7", "#e4e8f5"][j]}"/>'
        y0 -= hh
    if i % 2 == 0 or i == 13:
        stack += f'<text x="{x + bw / 2:.1f}" y="166" font-size="11" text-anchor="middle" fill="#64646c" font-family="DM Sans">{DAYS[i]}</text>'
stack += "</svg>"
def lbrow(i, n, v, d):
    dc = "n" if d == "new" else ""
    dl = "new" if d == "new" else (f"↑{d[1:]} wk" if d.startswith("+") else "—")
    return f'<div class="row"><span class="rk">{i}</span><span class="av" style="background:{tints[i % 5]}">{n[0]}{n.split()[1][0]}</span><span><b>{n}</b><small>{["CISO","CTO","Head of IT","Compliance","COO"][i % 5]} · {["CSV · REST","CSV","CSV · Webhook","REST","CSV"][i % 5]}</small></span><span>{spark([max(0, v - 3 + k // 4) for k in range(14)], 90, 22, "#9fb1ef")}</span><span class="val">{v}</span><span class="dp {dc}">{dl}</span></div>'
left = "".join(lbrow(i + 1, *COMPANIES[i]) for i in range(5))
right = "".join(lbrow(i + 1, *COMPANIES[i]) for i in range(5, 10))
body = f"""<div class="top"><div style="display:flex;gap:24px;align-items:center"><b style="font-size:17px">IntegrateHub</b><span class="tabs"><span>Overview</span><span class="a">Accounts</span><span>Records</span><span>Review · 12</span><span>Connectors</span></span></div><span class="tabs"><span>7 d</span><span class="a">14 d</span><span>30 d</span></span></div>
<div class="card"><div style="display:flex;justify-content:space-between;margin-bottom:14px"><div><b style="font-size:16px">Unique contacts by account</b> <span style="color:var(--muted);margin-left:8px" class="tnum">46 · 12 accounts</span></div><div class="legend"><span><i style="background:#3e63dd"></i>Northwind</span><span><i style="background:#6f8ae6"></i>Alpenblick</span><span><i style="background:#9fb1ef"></i>Quillon</span><span><i style="background:#c7d2f7"></i>Lumen</span><span><i style="background:#e4e8f5"></i>Other 8</span></div></div>{stack}</div>
<div class="card"><div style="display:flex;justify-content:space-between;margin-bottom:6px"><b style="font-size:16px">Top accounts</b><span style="color:var(--muted)">contacts · change vs last week</span></div><div class="lb"><div>{left}</div><div>{right}</div></div><div style="text-align:center;margin-top:12px;color:var(--accent);font-weight:500">Show all 12</div></div>"""
D["17_leaderboard_flat"] = ("Leaderboard · Accounts (Flat)", "layout §5 Leaderboard", "flat-design", page("17", css, body))

# =====================================================================================
# 18 · TARGET TILES × Soft UI (Neumorphism)  — "Are we hitting our data-quality goals?"
# =====================================================================================
css = """:root{--bg:#e9edf2;--ink:#1f2633;--ink2:#465062;--muted:#5d6676;--accent:#4a6fd1;--warn:#c98a00;--down:#d23f45}
body{font-family:Inter;background:var(--bg);color:var(--ink);font-size:14px;padding:26px 34px}
.neo{background:var(--bg);border-radius:16px;box-shadow:-6px -6px 14px rgba(255,255,255,.9),6px 6px 14px rgba(163,177,198,.55)}
.in{border-radius:14px;box-shadow:inset -3px -3px 7px rgba(255,255,255,.9),inset 3px 3px 7px rgba(163,177,198,.5)}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:22px}
.seg{display:inline-flex;padding:5px;gap:4px}.seg span{padding:7px 14px;border-radius:10px;color:var(--ink2);font-size:13px}.seg span.a{background:var(--bg);box-shadow:-3px -3px 7px rgba(255,255,255,.9),3px 3px 7px rgba(163,177,198,.55);color:var(--ink);font-weight:500}
.g{display:grid;grid-template-columns:repeat(2,1fr);gap:22px;margin-bottom:22px}
.shell{padding:14px}.lab{display:flex;justify-content:space-between;color:var(--ink2);font-size:13px;padding:2px 6px 12px}
.inner{padding:18px 20px}
.num{font-size:34px;font-weight:500;letter-spacing:-.03em}.num span{font-size:14px;color:var(--muted);font-weight:400;margin-left:6px;letter-spacing:0}
.foot{display:flex;justify-content:space-between;margin-top:12px;font-size:13px;color:var(--muted)}
.wn{color:#8a5f00;font-weight:500}.dn{color:var(--down);font-weight:500}
.btn{display:inline-block;padding:8px 14px;border-radius:10px;font-size:13px;font-weight:500;margin-left:8px}
"""
def target(label, right, val, suffix, pct, color, foot_l, foot_r, marker=None, fcls=""):
    return f'''<div class="neo shell"><div class="lab"><span>{label}</span><span>{right}</span></div><div class="in inner"><div class="num tnum">{val}<span>{suffix}</span></div>
<div style="margin-top:14px">{ticks(pct, color, "#cfd6e0", n=64, h=30, marker=marker, mcolor="#1f2633")}</div><div class="foot"><span class="{fcls}">{foot_l}</span><span class="tnum">{foot_r}</span></div></div></div>'''
body = f"""<div class="top"><div style="display:flex;align-items:center;gap:22px"><b style="font-size:17px">IntegrateHub</b><div class="neo seg"><span class="a">Goals</span><span>Records</span><span>Review</span><span>Connectors</span></div></div><div><span class="neo btn">Nov · month to date</span><span class="neo btn" style="color:var(--accent)">Edit goals</span></div></div>
<div class="g">{target("Field completeness", "Goal 99%", "97.7%", "of 99%", 97.7, "#4a6fd1", "1.3 pts to go · phone", "97.7%", marker=63, fcls="wn")}
{target("Duplicate rate", "Warn above 10%", "20.7%", "of 58 records", 20.7, "#c98a00", "10.7 pts above warning", "12 open", marker=6, fcls="wn")}
{target("Sync success · 7 d", "Goal 99%", "71.4%", "10 of 14 runs", 71.4, "#4a6fd1", "4 failed runs · Legacy feed", "71.4%", marker=63, fcls="dn")}
{target("Delivered to HubSpot", "Goal 100%", "46", "of 46 unique", 100, "#4a6fd1", "On target", "100%")}</div>
<div class="g" style="grid-template-columns:1.5fr 1fr"><div class="neo" style="padding:20px"><div class="lab" style="padding:0 0 10px"><span>Records · 14 d</span><span class="tnum">58 · 23 this week · was 35</span></div>{bars(REC, 760, 170, "#d3dae5", "#4a6fd1", lit=13, labels=DAYS, gap=12, radius=6, lab="#5d6676")}</div>
<div class="neo" style="padding:20px"><div class="lab" style="padding:0 0 10px"><span>Completeness by field</span><span>goal 99%</span></div>{"".join(f'<div style="display:grid;grid-template-columns:90px 1fr 44px;gap:10px;align-items:center;margin:11px 0"><span>{f}</span><span class="in" style="height:12px;border-radius:9px;position:relative"><i style="position:absolute;left:2px;top:2px;bottom:2px;width:calc({p}% - 4px);border-radius:9px;background:{"#c98a00" if p < 99 else "#4a6fd1"}"></i></span><span class="tnum" style="text-align:right">{p}%</span></div>' for f, p in FIELDS)}</div></div>"""
D["18_target_tiles_soft"] = ("Goal Tiles · Soft UI", "components §Target tiles (tick bar)", "neumorphism", page("18", css, body))

# =====================================================================================
# 19 · CLASSIC STRIP + FUNNEL + AI panel × Glassmorphism (design-system output: dark tech + status green, Fira)
# =====================================================================================
css = """:root{--bg:#0f172a;--card:rgba(27,35,54,.72);--ink:#f8fafc;--ink2:#cbd5e1;--muted:#94a3b8;--line:rgba(255,255,255,.09);--accent:#22c55e;--warn:#f6b100;--down:#ff6b70}
body{font-family:'Fira Sans';background:var(--bg);color:var(--ink);font-size:14px;position:relative;overflow:hidden}
.blob{position:absolute;border-radius:50%;filter:blur(90px);opacity:.35}
.app{position:relative;display:grid;grid-template-columns:1fr 340px;gap:18px;padding:22px 26px}
.gl{background:var(--card);border:1px solid rgba(255,255,255,.12);border-radius:16px;backdrop-filter:blur(16px)}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}
.code{font-family:'DejaVu Sans Mono';font-size:13px}
.pill{border:1px solid rgba(255,255,255,.14);border-radius:99px;padding:6px 12px;color:var(--ink2);font-size:13px;margin-left:6px}
.strip{display:grid;grid-template-columns:repeat(4,1fr);padding:6px}
.t{padding:12px 14px;border-radius:12px}.t.sel{background:rgba(34,197,94,.08);box-shadow:inset 0 0 0 1px rgba(34,197,94,.25)}
.t small{color:var(--ink2)}.t strong{display:block;font-size:28px;font-weight:600;margin:4px 0 2px;letter-spacing:-.02em}.t span{color:var(--muted);font-size:12.5px}
.fun{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;align-items:start}
.st small{color:var(--ink2);display:block;margin-bottom:8px}.bar{height:34px;border-radius:8px;background:rgba(34,197,94,.75)}
.st b{display:block;margin-top:8px;font-size:18px;font-weight:600}.st span{color:var(--muted);font-size:12.5px}
.drop{display:inline-block;margin-top:6px;font-size:12px;border-radius:6px;padding:1px 7px;background:rgba(255,255,255,.07);color:var(--ink2)}
.drop.w{background:rgba(246,177,0,.16);color:var(--warn)}
.q{display:block;border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:11px 13px;margin-bottom:8px;color:var(--ink)}
.q small{display:block;color:var(--muted);font-size:12px}
.act{display:flex;justify-content:space-between;align-items:center;padding:11px 0;border-top:1px solid var(--line)}
.btn{background:var(--accent);color:#0f172a;border-radius:8px;padding:6px 11px;font-size:12.5px;font-weight:600}
"""
fun = [("Received", 59, 100, ""), ("Signed / valid", 58, 98, "−1 rejected"), ("Mapped", 58, 98, "0"), ("Unique", 46, 78, "−12 duplicates"), ("Delivered", 46, 78, "0")]
funh = "".join(f'<div class="st"><small>{n}</small><div class="bar" style="width:{p}%;{"background:rgba(246,177,0,.75)" if "dup" in d else ""}"></div><b class="tnum">{v}</b><span>{p}% of received</span><br>{f"<span class=\"drop {"w" if "dup" in d else ""}\">{d}</span>" if d else ""}</div>' for n, v, p, d in fun)
body = f"""<span class="blob" style="width:520px;height:520px;background:#22c55e;top:-200px;left:200px"></span><span class="blob" style="width:480px;height:480px;background:#3b82f6;bottom:-240px;right:200px"></span>
<div class="app"><div><div class="top"><div><span class="code" style="color:var(--accent)">integratehub</span> <span style="color:var(--muted)">/ veer / overview</span></div><div><span class="pill">14 d</span><span class="pill">All sources</span><span class="pill">● 17:02</span></div></div>
<div class="gl strip" style="margin-bottom:16px"><div class="t sel"><small>Records</small><strong class="tnum">58</strong><span>23 wk · was 35</span></div><div class="t"><small>Unique</small><strong class="tnum">46</strong><span>79%</span></div><div class="t"><small>Duplicates</small><strong class="tnum" style="color:var(--warn)">12</strong><span>goal 10%</span></div><div class="t"><small>Sync 7 d</small><strong class="tnum">71.4%</strong><span>10 / 14</span></div></div>
<div class="gl" style="padding:18px;margin-bottom:16px"><div style="display:flex;justify-content:space-between;margin-bottom:10px"><b style="font-weight:500">Records · 14 d</b><span class="code" style="color:var(--muted)">58</span></div>{bars(REC, 1000, 200, "rgba(34,197,94,.18)", "#22c55e", lit=10, labels=DAYS, gap=14, radius=6, lab="#94a3b8", font="Fira Sans", tip=("4 records", "Nov 27 · REST"), tipbg="#2a3548")}</div>
<div class="gl" style="padding:18px"><div style="display:flex;justify-content:space-between;margin-bottom:14px"><b style="font-weight:500">Pipeline · received → delivered</b><span style="color:var(--muted)">14 d</span></div><div class="fun">{funh}</div></div></div>
<aside class="gl" style="padding:18px;align-self:start"><b style="font-weight:500;display:block;margin-bottom:12px">Ask IntegrateHub</b>
<span class="q">Why did duplicates double this week?<small>8 vs 4</small></span><span class="q">Which accounts came in via webhook?<small>8 records</small></span><span class="q">Summarize my week<small>Slack digest</small></span>
<div style="border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:11px 13px;color:var(--muted);margin:4px 0 18px">Ask about your data…</div>
<b style="font-weight:500;display:block;margin-bottom:4px">Suggested actions</b>
<div class="act"><span>Merge 7 exact matches</span><span class="btn">Merge</span></div><div class="act"><span>Retry Legacy feed</span><span class="btn">Retry</span></div><div class="act"><span>Sync Partner API</span><span class="btn">Sync</span></div><div class="act"><span>Rule: phone ← enrich</span><span class="btn">Create</span></div></aside></div>"""
D["19_glass_funnel_ai"] = ("Glass · Funnel + AI actions", "layout §1 Classic strip + components §Funnel", "glassmorphism (--design-system output)", page("19", css, body))

# =====================================================================================
# 20 · LIST AND DETAIL (duplicate review) × Claymorphism  (pastels, 3px borders, bubbly)
# =====================================================================================
css = """:root{--bg:#fbf7f2;--ink:#2b2433;--ink2:#4c4458;--muted:#6b6276;--peach:#fdbcb4;--blue:#add8e6;--mint:#b8f2c8;--lilac:#e6e6fa;--warn:#c98a00}
body{font-family:'DM Sans';background:var(--bg);color:var(--ink);font-size:14px;padding:22px 28px}
.clay{border:3px solid #2b2433;border-radius:22px;box-shadow:inset -3px -3px 8px rgba(0,0,0,.08),5px 5px 0 #2b2433}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}
.tabs span{display:inline-block;padding:8px 14px;border-radius:14px;margin-right:6px;font-weight:500;color:var(--ink2)}.tabs span.a{background:var(--lilac);border:2px solid #2b2433}
.app{display:grid;grid-template-columns:420px 1fr;gap:22px}
.list{background:#fff;padding:14px}
.it{display:grid;grid-template-columns:40px 1fr auto;gap:10px;align-items:center;padding:10px;border-radius:16px;margin-bottom:4px}
.it.sel{background:var(--lilac);box-shadow:inset 0 0 0 2px rgba(43,36,51,.25)}
.av{width:40px;height:40px;border-radius:14px;border:2px solid #2b2433;display:grid;place-items:center;font-weight:700;font-size:13px}
.it b{font-weight:600;display:block}.it small{color:var(--muted);font-size:12.5px}
.tag{font-size:11.5px;font-weight:600;border-radius:9px;padding:2px 8px;border:2px solid #2b2433;background:#fff}
.cmp{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.side{padding:18px}
.f{display:grid;grid-template-columns:110px 1fr;padding:9px 0;border-top:2px dashed rgba(43,36,51,.15)}
.f span:first-child{color:var(--muted)}.diff{background:#fff3c4;border-radius:6px;padding:0 6px;font-weight:600}
.btn{display:inline-block;padding:10px 16px;border-radius:14px;font-weight:700;border:3px solid #2b2433;box-shadow:3px 3px 0 #2b2433;margin-right:10px;background:#fff}
.kp{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-bottom:18px}
.kp div{padding:14px 16px}.kp small{font-weight:500;color:var(--ink2)}.kp strong{display:block;font-size:30px;font-weight:700;margin-top:4px}
"""
dupl = [("EJ", "Erik Jansen", "Webhook ↔ REST", "exact", "#add8e6", True), ("JB", "Johan Brandt", "REST ↔ CSV", "phone differs", "#fdbcb4", False),
        ("HA", "Hanna Andersen", "REST ↔ CSV", "exact", "#b8f2c8", False), ("LB", "Laura Becker", "CSV ↔ CSV", "case differs", "#e6e6fa", False),
        ("LR", "Luca Romero", "REST ↔ CSV", "exact", "#add8e6", False), ("LB", "Lukas Brandt", "Webhook ↔ CSV", "exact", "#fdbcb4", False),
        ("ZB", "Zofia Berg", "REST ↔ CSV", "exact", "#b8f2c8", False)]
dl = "".join(f'<div class="it{" sel" if s else ""}"><span class="av" style="background:{c}">{a}</span><span><b>{n}</b><small>{src}</small></span><span class="tag">{t}</span></div>' for a, n, src, t, c, s in dupl)
def side(title, bg, rows):
    return f'<div class="clay side" style="background:{bg}"><div style="display:flex;justify-content:space-between;margin-bottom:8px"><b style="font-size:16px">{title[0]}</b><span class="tag">{title[1]}</span></div>' + "".join(f'<div class="f"><span>{k}</span><span>{v}</span></div>' for k, v in rows) + "</div>"
body = f"""<div class="top"><div style="display:flex;align-items:center;gap:20px"><b style="font-size:20px">IntegrateHub</b><div class="tabs"><span>Overview</span><span class="a">Review · 12</span><span>Records</span><span>Connectors</span></div></div><span class="btn" style="background:#b8f2c8;margin:0">Merge 7 exact matches</span></div>
<div class="app"><div class="clay list"><div style="display:flex;justify-content:space-between;padding:4px 8px 10px"><b>Duplicates</b><span style="color:var(--muted)" class="tnum">12 open · 4 merged</span></div>{dl}</div>
<div><div class="kp"><div class="clay" style="background:#fdbcb4"><small>Open</small><strong class="tnum">12</strong></div><div class="clay" style="background:#b8f2c8"><small>Exact matches</small><strong class="tnum">7</strong></div><div class="clay" style="background:#add8e6"><small>Merged · 7 d</small><strong class="tnum">4</strong></div></div>
<div class="cmp">{side(("Website demo requests", "Webhook · Nov 30"), "#fff", [("first_name", "Erik"), ("last_name", "Jansen"), ("email", "erik.jansen@quillon.example"), ("company", "Quillon Legal Tech BV"), ("role", "Operations Director"), ("phone", '<span class="diff">—</span>'), ("interest", '<span class="diff">TISAX</span>')])}
{side(("Partner API · contacts", "REST · Nov 27"), "#fff", [("first_name", "Erik"), ("last_name", "Jansen"), ("email", "erik.jansen@quillon.example"), ("company", "Quillon Legal Tech BV"), ("role", "Operations Director"), ("phone", '<span class="diff">+31 20 987 2654</span>'), ("interest", '<span class="diff">—</span>')])}</div>
<div class="clay" style="background:#e6e6fa;padding:16px 18px;margin-top:18px;display:flex;justify-content:space-between;align-items:center"><span><b>Merged result</b> <span style="color:var(--muted);margin-left:8px">phone from REST · interest from Webhook</span></span><span><span class="btn">Keep both</span><span class="btn" style="background:#b8f2c8;margin:0">Merge</span></span></div></div></div>"""
D["20_review_clay"] = ("Duplicate Review · Clay", "layout §8 List and detail (queue)", "claymorphism", page("20", css, body))

for k, (name, layout, style, html) in D.items():
    (OUT / f"{k}.html").write_text(html, encoding="utf-8")
    print(f"{k} | {name} | {layout} | {style}")
