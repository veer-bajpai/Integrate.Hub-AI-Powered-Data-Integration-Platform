"""Generate 10 IntegrateHub dashboard design concepts from the real demo-seed numbers."""
from pathlib import Path

OUT = Path(__file__).parent / "designs"
OUT.mkdir(exist_ok=True)

# ---- Demo workspace data (matches demo/seed_demo.py results) ----
DAYS = ["Nov 17", "Nov 18", "Nov 19", "Nov 20", "Nov 21", "Nov 22", "Nov 23",
        "Nov 24", "Nov 25", "Nov 26", "Nov 27", "Nov 28", "Nov 29", "Nov 30"]
REC = [6, 6, 6, 6, 4, 3, 4, 3, 4, 4, 4, 3, 3, 2]          # 58 total
DUP7 = [1, 2, 2, 1, 1, 0, 1]                                  # Nov 24-30
SOURCES = [("CSV", 38), ("REST", 12), ("Webhook", 8)]
CONNECTORS = [
    # name, kind, records, rate, status, last
    ("crm_export_contacts.csv", "CSV", 38, 100.0, "healthy", "Nov 20, 5:00 PM"),
    ("Partner API · contacts", "REST", 12, 100.0, "healthy", "Nov 27, 5:00 PM"),
    ("Website demo requests", "Webhook", 8, 100.0, "healthy", "Nov 30, 5:00 PM"),
    ("Legacy reseller feed", "REST", 0, 99.0, "degraded", "Nov 29, 2:00 PM"),
]
FIELDS = [("email", 100), ("first_name", 100), ("last_name", 100), ("company", 100), ("role", 100), ("phone", 86)]
ACTIVITY = [
    ("error", "Legacy reseller feed", "REST sync failed: 503 Service Unavailable", "Nov 29"),
    ("ok", "Website demo requests", "Webhook accepted · 1 duplicate", "Nov 30"),
    ("warn", "Website demo requests", "Tampered event rejected · 401 signature", "Nov 30"),
    ("comment", "Lena Fischer", "@Aarav routing to you as the account owner", "Nov 30"),
    ("ok", "Partner API · contacts", "Imported 7 records · 5 duplicates", "Nov 27"),
    ("audit", "Veer Bajpai", "Signing secret rotated", "Nov 27"),
]
DUPES = [
    ("Erik Jansen", "erik.jansen@quillon.example", "Quillon Legal Tech BV", "Webhook", "REST"),
    ("Johan Brandt", "johan.brandt@vireo-mobility.example", "Vireo Mobility GmbH", "REST", "CSV"),
    ("Hanna Andersen", "hanna.andersen@northwind-logistics.example", "Northwind Logistics GmbH", "REST", "CSV"),
    ("Laura Becker", "Laura.Becker@lumen-retail.example", "Lumen Retail SL", "CSV", "CSV"),
    ("Luca Romero", "luca.romero@alpenblick.example", "Alpenblick Software AG", "REST", "CSV"),
]
TOTAL, DUPS, VALID = 58, 12, 46


def bars(vals, w, h, fill, cap=None, hi=None, gap=4, radius=3, labels=None, label_color="#888", font="Inter"):
    n = len(vals)
    m = max(vals) or 1
    lh = 16 if labels else 0
    bw = (w - gap * (n - 1)) / n
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    for i, v in enumerate(vals):
        bh = max((h - lh - 4) * v / m, 2)
        x = i * (bw + gap)
        y = h - lh - bh
        c = hi if (hi and i == n - 1) else fill
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{radius}" fill="{c}"/>')
        if cap and not (hi and i == n - 1):
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="3" rx="1.5" fill="{cap}"/>')
        if labels and i % 2 == 0:
            out.append(f'<text x="{x + bw / 2:.1f}" y="{h - 2}" font-size="10" text-anchor="middle" fill="{label_color}" font-family="{font}">{labels[i]}</text>')
    out.append("</svg>")
    return "".join(out)


def line(vals, w, h, stroke, fill=None, sw=2, dots=False):
    n = len(vals)
    m = max(vals) or 1
    pts = [(i * w / (n - 1), h - 4 - (h - 8) * v / m) for i, v in enumerate(vals)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    s = f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
    if fill:
        s += f'<path d="{d} L{w},{h} L0,{h} Z" fill="{fill}"/>'
    s += f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
    if dots:
        x, y = pts[-1]
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{stroke}"/>'
    return s + "</svg>"


def uptime(n=30, fail=(28,), ok="#22c55e", bad="#f59e0b", w=4, h=22, gap=2):
    return "".join(f'<i style="display:inline-block;width:{w}px;height:{h}px;margin-right:{gap}px;border-radius:2px;background:{bad if i in fail else ok}"></i>' for i in range(n))


def page(title, css, body):
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<style>*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1440px;height:900px;overflow:hidden}}{css}</style></head><body>{body}</body></html>"""


designs = {}

# ============ 1. Frost Refined (evolution of current UI) ============
css = """body{font-family:Inter;background:#eef1fb;color:#1d2140;font-size:13px;position:relative}
.blob{position:absolute;border-radius:50%;filter:blur(80px);opacity:.8}
.app{position:relative;display:grid;grid-template-columns:232px 1fr;height:900px}
.side{background:rgba(255,255,255,.55);border-right:1px solid #fff;padding:20px 14px;backdrop-filter:blur(20px)}
.brand{display:flex;gap:10px;align-items:center;font-weight:700;font-size:15px;margin-bottom:20px}
.mark{width:30px;height:30px;border-radius:9px;background:linear-gradient(135deg,#4f6bff,#7b5cff)}
.ws{border:1px solid #fff;background:rgba(255,255,255,.7);border-radius:12px;padding:9px 10px;display:flex;gap:9px;align-items:center;margin-bottom:18px}
.ws b{width:28px;height:28px;border-radius:8px;background:linear-gradient(135deg,#4f6bff,#7b5cff);color:#fff;display:grid;place-items:center;font-size:12px}
.nl{color:#8d93ad;font-size:10px;font-weight:650;letter-spacing:.1em;margin:14px 10px 6px}
.ni{padding:8px 10px;border-radius:9px;color:#59607e;display:flex;justify-content:space-between}
.ni.a{background:#fff;color:#3d4fe0;font-weight:600;box-shadow:0 4px 14px rgba(79,107,255,.14)}
.ni em{font-style:normal;background:#4f6bff;color:#fff;border-radius:99px;padding:0 7px;font-size:10px;line-height:18px}
.ni em.w{background:#f59e0b}
.main{padding:22px 28px;overflow:hidden}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}
.pill{border:1px solid #fff;background:rgba(255,255,255,.7);border-radius:99px;padding:7px 13px;color:#59607e;font-size:12px;display:inline-flex;gap:7px;align-items:center;margin-left:6px}
.dot{width:7px;height:7px;border-radius:50%;background:#10b981;display:inline-block}
h1{font-size:26px;letter-spacing:-.02em}
.k{color:#3d4fe0;font-size:10px;font-weight:650;letter-spacing:.1em}
.g{background:rgba(255,255,255,.62);border:1px solid #fff;border-radius:18px;box-shadow:inset 0 1px 0 #fff,0 12px 36px rgba(60,70,140,.08);padding:18px}
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:16px 0 12px}
.kpi strong{display:block;font-size:28px;letter-spacing:-.03em;margin:8px 0 2px}
.kpi small{color:#59607e}.up{color:#059669;font-weight:600}.warn{color:#d97706;font-weight:600}
.row{display:grid;grid-template-columns:1.6fr 1fr;gap:12px;margin-bottom:12px}
.row3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
.ph{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px}
.ph h2{font-size:14px;margin-top:3px}
.cr{display:flex;align-items:center;gap:10px;padding:9px 0;border-top:1px solid rgba(80,90,150,.1)}
.sym{width:32px;height:32px;border-radius:9px;background:#e6eaff;color:#4f6bff;display:grid;place-items:center;font-size:9px;font-weight:700}
.cr div{flex:1}.cr small{color:#8d93ad;display:block}
.st{border-radius:99px;padding:2px 9px;font-size:11px;font-weight:650;background:#dcfaf0;color:#059669}
.st.bad{background:#fff1dc;color:#d97706}
.fq{display:grid;grid-template-columns:80px 1fr 36px;gap:8px;align-items:center;margin:7px 0;font-size:12px}
.tr{height:6px;border-radius:9px;background:#e6eaff;overflow:hidden}.tr i{display:block;height:100%;background:linear-gradient(90deg,#4f6bff,#7b5cff)}
.tr i.o{background:#f59e0b}
.btn{background:linear-gradient(135deg,#4f6bff,#7b5cff);color:#fff;border-radius:10px;padding:9px 15px;font-weight:600;display:inline-block}
.ai{display:flex;gap:12px;align-items:center;padding:12px 16px}
.orb{width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 32% 28%,#fff,#a5b4ff 40%,#f0abfc 85%)}
.chip{border:1px solid #fff;background:#fff;border-radius:99px;padding:6px 11px;font-size:11.5px;color:#3d4fe0;font-weight:600;margin-left:6px}
.new{font-size:9px;font-weight:700;color:#fff;background:#db2777;border-radius:4px;padding:1px 5px;margin-left:6px;vertical-align:middle}
"""
crow = "".join(f'<div class="cr"><span class="sym">{k[:3].upper() if k!="Webhook" else "WH"}</span><div><b>{n}</b><small>{r} records · {last}</small></div><span class="st {"bad" if s!="healthy" else ""}">{"Degraded" if s!="healthy" else f"{rate:.0f}%"}</span></div>' for n, k, r, rate, s, last in CONNECTORS)
fq = "".join(f'<div class="fq"><span>{f}</span><span class="tr"><i class="{"o" if p<100 else ""}" style="width:{p}%"></i></span><b>{p}%</b></div>' for f, p in FIELDS)
body = f"""<span class="blob" style="width:520px;height:520px;background:#c9d6ff;top:-160px;left:-100px"></span>
<span class="blob" style="width:420px;height:420px;background:#ffd6ec;top:-80px;right:-80px"></span>
<span class="blob" style="width:560px;height:420px;background:#c8f3ea;bottom:-220px;left:420px"></span>
<div class="app"><aside class="side"><div class="brand"><span class="mark"></span>IntegrateHub</div>
<div class="ws"><b>V</b><div><span style="font-size:12.5px;font-weight:650">Veer's workspace</span><br><small style="color:#8d93ad">Owner access</small></div></div>
<p class="nl">WORKSPACE</p><div class="ni a">Overview</div><div class="ni">Connectors <em>4</em></div><div class="ni">Records</div><div class="ni">Review queue <em class="w">12</em></div><div class="ni">Documents</div>
<p class="nl">CONNECTIONS</p><div class="ni">Destinations</div><div class="ni">Alerts &amp; rules</div>
<p class="nl">ADVANCED</p><div class="ni">Team &amp; Roles</div><div class="ni">Audit Log</div><div class="ni">AI &amp; Automation</div></aside>
<section class="main"><div class="top"><div><p class="k">WORKSPACE / MON, NOV 30, 2026</p><h1>Hello, Veer.</h1></div>
<div><span class="pill">Last 14 days</span><span class="pill">All sources</span><span class="pill"><i class="dot"></i>Updated 2 min ago</span><span class="btn" style="margin-left:8px">Import data</span></div></div>
<div class="g ai"><span class="orb"></span><div style="flex:1"><b>Ask IntegrateHub</b><br><small style="color:#59607e">"Which connector is failing and why?"</small></div><span class="chip">Merge 12 duplicates</span><span class="chip">Retry Legacy feed</span><span class="chip">Map a new source</span></div>
<div class="kpis"><div class="g kpi"><small>Total records</small><strong>58</strong><small><span class="up">+8</span> vs prev 7d</small></div>
<div class="g kpi"><small>Unique contacts</small><strong>46</strong><small>79% of records</small></div>
<div class="g kpi"><small>Needs review</small><strong style="color:#d97706">12</strong><small><span class="warn">duplicates</span> open</small></div>
<div class="g kpi"><small>Data quality<span class="new">NEW</span></small><strong>97.7%</strong><small>field completeness</small></div>
<div class="g kpi"><small>Connectors</small><strong>3/4</strong><small><span class="warn">1 degraded</span></small></div></div>
<div class="row"><div class="g"><div class="ph"><div><p class="k">RECORD FLOW</p><h2>Records over time</h2></div><span class="pill">14 days</span></div>{bars(REC, 760, 190, "#c7d0ff", cap="#4f6bff", hi="#4f6bff", labels=DAYS, gap=10, radius=6)}</div>
<div class="g"><div class="ph"><div><p class="k">DATA SOURCES</p><h2>Connector health</h2></div></div>{crow}</div></div>
<div class="row3"><div class="g"><div class="ph"><div><p class="k">FIELD QUALITY <span class="new">NEW</span></p><h2>Completeness by field</h2></div></div>{fq}</div>
<div class="g"><div class="ph"><div><p class="k">SOURCE MIX</p><h2>Records by source</h2></div></div>
{"".join(f'<div class="fq" style="grid-template-columns:70px 1fr 30px"><span>{s}</span><span class="tr"><i style="width:{c/58*100:.0f}%"></i></span><b>{c}</b></div>' for s,c in SOURCES)}
<p class="k" style="margin-top:16px">DUPLICATES · 7 DAYS</p>{bars(DUP7, 330, 50, "#ffd6a8", hi="#f59e0b", gap=8)}</div>
<div class="g"><div class="ph"><div><p class="k">LIVE FEED</p><h2>Recent activity</h2></div></div>
{"".join(f'<div class="cr" style="padding:7px 0"><i class="dot" style="background:{ {"error":"#e11d48","ok":"#10b981","warn":"#f59e0b","comment":"#db2777","audit":"#7b5cff"}[t]}"></i><div><b style="font-size:12px">{a}</b><small>{m}</small></div></div>' for t,a,m,d in ACTIVITY[:5])}</div></div>
</section></div>"""
designs["01_frost_refined"] = ("Frost Refined", page("Frost Refined", css, body))

# ============ 2. Midnight Ops (Linear-style dark) ============
css = """body{font-family:Inter;background:#0a0b0f;color:#e6e7eb;font-size:13px}
.app{display:grid;grid-template-columns:220px 1fr;height:900px}
.side{border-right:1px solid #1c1e26;padding:16px 10px;background:#0d0e13}
.brand{display:flex;gap:9px;align-items:center;font-weight:600;padding:4px 8px 16px}
.mark{width:20px;height:20px;border-radius:5px;background:#5e6ad2}
.search{border:1px solid #23252f;border-radius:7px;padding:6px 10px;color:#6b6f7e;display:flex;justify-content:space-between;margin-bottom:14px}
kbd{font-family:Inter;font-size:10px;border:1px solid #2c2f3b;border-radius:4px;padding:0 5px;color:#8a8f9e}
.ni{padding:6px 8px;border-radius:6px;color:#9a9eac;display:flex;justify-content:space-between;margin:1px 0}
.ni.a{background:#1a1c25;color:#fff}.ni em{font-style:normal;color:#6b6f7e;font-size:11px}
.nl{color:#5a5e6c;font-size:11px;padding:14px 8px 4px}
.main{padding:0}
.bar{height:48px;border-bottom:1px solid #1c1e26;display:flex;align-items:center;justify-content:space-between;padding:0 24px}
.seg{display:inline-flex;border:1px solid #23252f;border-radius:7px;overflow:hidden}.seg span{padding:5px 11px;color:#8a8f9e;font-size:12px}.seg span.a{background:#1d1f29;color:#fff}
.content{padding:22px 24px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);border:1px solid #1c1e26;border-radius:10px;margin-bottom:16px}
.kpi{padding:16px 18px;border-right:1px solid #1c1e26}.kpi:last-child{border:0}
.kpi small{color:#7c8090;font-size:12px}.kpi strong{display:block;font-size:26px;font-weight:600;letter-spacing:-.02em;margin:6px 0}
.d{font-size:12px;color:#7c8090}.g{color:#4cb782}.o{color:#f2994a}
.grid{display:grid;grid-template-columns:1.5fr 1fr;gap:16px}
.card{border:1px solid #1c1e26;border-radius:10px;background:#0e1016;padding:16px}
.card h3{font-size:13px;font-weight:600;display:flex;justify-content:space-between;margin-bottom:14px}.card h3 span{color:#6b6f7e;font-weight:400}
table{width:100%;border-collapse:collapse}td,th{padding:9px 6px;border-top:1px solid #1a1c24;text-align:left;font-weight:400}th{color:#6b6f7e;font-size:11px;border:0}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.tag{font-size:10.5px;border:1px solid #2c2f3b;border-radius:4px;padding:1px 6px;color:#9a9eac}
.s{display:inline-flex;align-items:center;gap:6px}.s i{width:7px;height:7px;border-radius:50%;background:#4cb782}.s.bad i{background:#f2994a}
.act{display:flex;gap:10px;padding:8px 0;border-top:1px solid #1a1c24;font-size:12.5px}.act i{width:6px;height:6px;border-radius:50%;margin-top:6px;flex:none}.act small{color:#6b6f7e;display:block}
.alert{border:1px solid #3a2a17;background:#1a140c;border-radius:10px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}
.btn{border:1px solid #2c2f3b;border-radius:6px;padding:5px 11px;font-size:12px;margin-left:6px;background:#15171f}.btn.p{background:#5e6ad2;border-color:#5e6ad2;color:#fff}
.new{font-size:9.5px;color:#5e6ad2;border:1px solid #5e6ad2;border-radius:4px;padding:0 4px;margin-left:6px}
"""
rows = "".join(f'<tr><td>{n}</td><td><span class="tag">{k}</span></td><td class="n">{r}</td><td><span class="s {"bad" if s!="healthy" else ""}"><i></i>{"Degraded" if s!="healthy" else "Healthy"}</span></td><td style="color:#6b6f7e">{last}</td><td>{uptime(20, fail=(18,19) if s!="healthy" else (), ok="#2a5c45", bad="#f2994a", w=3, h=14)}</td></tr>' for n,k,r,rate,s,last in CONNECTORS)
body = f"""<div class="app"><aside class="side"><div class="brand"><span class="mark"></span>IntegrateHub</div>
<div class="search">Search or jump to… <kbd>⌘K</kbd></div>
<div class="ni a">Overview</div><div class="ni">Connectors <em>4</em></div><div class="ni">Records <em>58</em></div><div class="ni">Review queue <em>12</em></div><div class="ni">Pipelines<span class="new">NEW</span></div><div class="ni">Documents <em>3</em></div>
<p class="nl">Connections</p><div class="ni">Destinations</div><div class="ni">Webhooks inspector</div>
<p class="nl">Workspace</p><div class="ni">Team</div><div class="ni">Audit log</div><div class="ni">AI &amp; automation</div><div class="ni">Settings</div></aside>
<section class="main"><div class="bar"><span style="color:#9a9eac">Veer's workspace <span style="color:#4a4e5c">/</span> <b style="color:#fff">Overview</b></span>
<div><span class="seg"><span>24h</span><span>7d</span><span class="a">14d</span><span>30d</span></span><span class="btn">Filter</span><span class="btn p">New connector</span></div></div>
<div class="content"><div class="alert"><span><b class="o">Legacy reseller feed is degraded</b> <span style="color:#9a8a70"> · 503 from upstream · last success never · auto-retry in 12 min</span></span><span><span class="btn">View logs</span><span class="btn p">Retry now</span></span></div>
<div class="kpis"><div class="kpi"><small>Records</small><strong>58</strong><span class="d"><span class="g">+8</span> vs prev 7d</span><div style="margin-top:8px">{line(REC,260,34,"#5e6ad2")}</div></div>
<div class="kpi"><small>Duplicates open</small><strong class="o">12</strong><span class="d">20.7% of records</span><div style="margin-top:8px">{bars(DUP7,260,34,"#3a2e22",hi="#f2994a",gap=6)}</div></div>
<div class="kpi"><small>Sync success · 7d</small><strong>94.4%</strong><span class="d">17 of 18 runs</span><div style="margin-top:8px">{uptime(18,fail=(16,),ok="#2a5c45",bad="#f2994a",w=10,h=30,gap=3)}</div></div>
<div class="kpi"><small>Field completeness</small><strong>97.7%</strong><span class="d">phone 86% · webhook omits</span><div style="margin-top:8px">{bars([100,100,100,100,100,86],260,34,"#2a2d3a",gap=8)}</div></div></div>
<div class="grid"><div class="card"><h3>Connectors <span>4 sources · 30-day uptime</span></h3><table><tr><th>Name</th><th>Type</th><th style="text-align:right">Records</th><th>Status</th><th>Last sync</th><th>Uptime</th></tr>{rows}</table>
<h3 style="margin-top:22px">Ingestion · 14 days <span>58 records</span></h3>{bars(REC,780,150,"#20233a",cap="#5e6ad2",hi="#5e6ad2",labels=DAYS,gap=12,radius=3,label_color="#5a5e6c")}</div>
<div class="card"><h3>Activity <span>live</span></h3>{"".join(f'<div class="act"><i style="background:{ {"error":"#eb5757","ok":"#4cb782","warn":"#f2994a","comment":"#bb87fc","audit":"#5e6ad2"}[t]}"></i><div>{m}<small>{a} · {d}</small></div></div>' for t,a,m,d in ACTIVITY)}
<h3 style="margin-top:18px">Source mix</h3><div style="display:flex;height:8px;border-radius:4px;overflow:hidden;gap:2px"><i style="flex:38;background:#5e6ad2"></i><i style="flex:12;background:#4cb782"></i><i style="flex:8;background:#bb87fc"></i></div>
<p style="color:#7c8090;font-size:12px;margin-top:8px">CSV 38 · REST 12 · Webhook 8</p></div></div></div></section></div>"""
designs["02_midnight_ops"] = ("Midnight Ops (Linear-style dark)", page("Midnight Ops", css, body))

# ============ 3. Bento Grid ============
css = """body{font-family:Inter;background:#f4f4f0;color:#18181b;font-size:13px;padding:22px 26px}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}
.nav span{padding:8px 14px;border-radius:99px;color:#52525b;font-weight:500}.nav span.a{background:#18181b;color:#fff}
.bento{display:grid;grid-template-columns:repeat(6,1fr);grid-template-rows:200px 220px 300px;gap:12px}
.b{background:#fff;border-radius:22px;padding:20px;position:relative;overflow:hidden;border:1px solid #e7e5e0}
.k{font-size:11px;color:#71717a;font-weight:600;letter-spacing:.04em;text-transform:uppercase}
.big{font-size:64px;font-weight:700;letter-spacing:-.05em;line-height:1;margin-top:14px}
.lime{background:#d9f99d;border-color:#c4ec7c}.ink{background:#18181b;color:#fafafa;border-color:#18181b}.peach{background:#fed7aa;border-color:#fdba74}.lav{background:#e0e7ff;border-color:#c7d2fe}
.ink .k{color:#a1a1aa}
.c{display:flex;gap:10px;align-items:center;padding:8px 0;border-top:1px solid #f0efe9}.c b{flex:1;font-weight:500}
.dot{width:8px;height:8px;border-radius:50%;background:#65a30d}
.btn{background:#18181b;color:#fff;border-radius:99px;padding:9px 16px;font-weight:600;display:inline-block}
.chip{display:inline-block;background:rgba(0,0,0,.06);border-radius:99px;padding:6px 12px;margin:4px 4px 0 0;font-size:12px;font-weight:500}
.ink .chip{background:rgba(255,255,255,.1)}
.dp{display:flex;gap:10px;align-items:center;padding:7px 0;border-top:1px solid rgba(0,0,0,.08)}.dp small{color:#71717a;display:block}
.av{width:30px;height:30px;border-radius:50%;background:#18181b;color:#fff;display:grid;place-items:center;font-size:11px;font-weight:600}
"""
body = f"""<div class="top"><div style="display:flex;gap:18px;align-items:center"><b style="font-size:18px;letter-spacing:-.02em">integratehub.</b><span class="nav"><span class="a">Overview</span><span>Connectors</span><span>Records</span><span>Review</span><span>Destinations</span><span>Docs</span></span></div>
<div><span class="chip">Last 14 days</span><span class="chip">Veer's workspace</span> <span class="btn">+ Import</span></div></div>
<div class="bento">
<div class="b lime" style="grid-column:span 2"><p class="k">Total records</p><div class="big">58</div><p style="margin-top:10px;font-weight:500">+8 vs previous week · 46 unique</p></div>
<div class="b peach" style="grid-column:span 1"><p class="k">To review</p><div class="big">12</div><p style="margin-top:10px;font-weight:500">duplicates</p></div>
<div class="b" style="grid-column:span 3"><p class="k">Record flow · 14 days</p><div style="margin-top:14px">{bars(REC,620,130,"#e4e4dc",hi="#18181b",labels=DAYS,gap=9,radius=8)}</div></div>
<div class="b ink" style="grid-column:span 2;grid-row:span 2"><p class="k">Copilot</p><p style="font-size:22px;font-weight:600;letter-spacing:-.02em;margin:12px 0 8px;line-height:1.25">5 duplicates came from the Partner API re-sending contacts already in your CRM export.</p>
<p style="color:#a1a1aa;margin-bottom:14px">Same email, different field names. Mapping caught them.</p><span class="chip">Merge all 5</span><span class="chip">Show records</span><span class="chip">Explain dedupe</span>
<div style="position:absolute;left:20px;right:20px;bottom:20px;border:1px solid #3f3f46;border-radius:14px;padding:12px;color:#71717a">Ask about your data…</div></div>
<div class="b lav" style="grid-column:span 2"><p class="k">Data quality score</p><div style="display:flex;align-items:flex-end;gap:16px"><div class="big">98</div><div style="padding-bottom:6px">{bars([100,100,100,100,100,86],170,60,"#a5b4fc",hi=None,gap=6,radius=4)}<p style="font-size:11px;color:#4338ca">email · name · co · role · phone</p></div></div></div>
<div class="b" style="grid-column:span 2"><p class="k">Sources</p><div style="display:flex;height:44px;border-radius:12px;overflow:hidden;margin:14px 0 10px"><i style="flex:38;background:#18181b"></i><i style="flex:12;background:#a3e635"></i><i style="flex:8;background:#fb923c"></i></div><p style="font-weight:500">CSV 38 · REST 12 · Webhook 8</p></div>
<div class="b" style="grid-column:span 2"><p class="k">Connectors</p>{"".join(f'<div class="c"><i class="dot" style="background:{"#65a30d" if s=="healthy" else "#ea580c"}"></i><b>{n}</b><span>{r}</span></div>' for n,k,r,rate,s,l in CONNECTORS)}</div>
<div class="b" style="grid-column:span 2"><p class="k">Review queue</p>{"".join(f'<div class="dp"><span class="av">{n.split()[0][0]}{n.split()[1][0]}</span><div style="flex:1"><b>{n}</b><small>{a} ↔ {b_}</small></div><span class="chip">Merge</span></div>' for n,e,c,a,b_ in DUPES[:4])}</div>
</div>"""
designs["03_bento_grid"] = ("Bento Grid", page("Bento", css, body))

# ============ 4. Pipeline Flow (lineage-first) ============
css = """body{font-family:Inter;background:#fafbfc;color:#0f172a;font-size:13px}
.top{height:60px;border-bottom:1px solid #e5e7eb;background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 28px}
.tabs span{padding:20px 14px;color:#64748b;font-weight:500}.tabs span.a{color:#0f172a;box-shadow:inset 0 -2px 0 #2563eb}
.wrap{padding:22px 28px}
.flow{background:#fff;border:1px solid #e5e7eb;border-radius:14px;padding:22px;position:relative;height:430px}
.col{position:absolute;top:60px}.lab{font-size:11px;color:#64748b;font-weight:600;letter-spacing:.06em;position:absolute;top:22px}
.node{width:250px;border:1px solid #e2e8f0;border-radius:12px;padding:12px 14px;background:#fff;margin-bottom:14px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.node b{display:block}.node small{color:#64748b}
.node.bad{border-color:#fdba74;background:#fff7ed}
.hub{position:absolute;left:560px;top:110px;width:270px;border:2px solid #2563eb;border-radius:16px;padding:18px;background:#eff6ff}
.hub .st{display:flex;justify-content:space-between;padding:6px 0;border-top:1px solid #dbeafe}
.tag{font-size:10.5px;font-weight:600;border-radius:5px;padding:1px 6px;background:#f1f5f9;color:#475569;margin-right:6px}
.ok{color:#16a34a;font-weight:600}.w{color:#ea580c;font-weight:600}
.row{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:16px}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:16px}
.card small{color:#64748b}.card strong{display:block;font-size:26px;font-weight:650;margin:4px 0}
.btn{background:#2563eb;color:#fff;border-radius:8px;padding:8px 14px;font-weight:600;margin-left:8px}
.btn2{border:1px solid #e2e8f0;border-radius:8px;padding:7px 13px;font-weight:500;margin-left:8px}
"""
srcs = "".join(f'<div class="node {"bad" if s!="healthy" else ""}"><span class="tag">{k}</span><b style="display:inline">{n}</b><br><small>{r} records · {"<span class=w>503 · retrying</span>" if s!="healthy" else last}</small></div>' for n,k,r,rate,s,last in CONNECTORS)
dests = "".join(f'<div class="node"><b>{n}</b><small>{m}</small></div>' for n,m in [("HubSpot CRM","46 contacts pushed · Nov 30"),("Google Sheets","GTM master sheet · live"),("Slack #data-ops","3 alerts sent today"),("REST export","not configured")])
paths = ""
for i in range(4):
    y1 = 60 + 22 + i * 75 + 30
    paths += f'<path d="M290,{y1} C420,{y1} 430,240 560,240" stroke="{"#fdba74" if i==3 else "#93c5fd"}" stroke-width="2" fill="none" {"stroke-dasharray=\"5 5\"" if i==3 else ""}/>'
    y2 = 60 + 22 + i * 64 + 26
    paths += f'<path d="M830,240 C960,240 960,{y2} 1090,{y2}" stroke="{"#cbd5e1" if i==3 else "#86efac"}" stroke-width="2" fill="none" {"stroke-dasharray=\"5 5\"" if i==3 else ""}/>'
body = f"""<div class="top"><div style="display:flex;align-items:center;gap:26px"><b style="font-size:16px">◆ IntegrateHub</b><span class="tabs"><span class="a">Pipeline</span><span>Records</span><span>Review queue</span><span>Connectors</span><span>Documents</span><span>Team</span></span></div>
<div><span class="btn2">Last 14 days</span><span class="btn2">Run all syncs</span><span class="btn">+ Add source</span></div></div>
<div class="wrap"><div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:14px"><div><h1 style="font-size:22px">Data pipeline</h1><p style="color:#64748b">Sources → normalize &amp; dedupe → destinations</p></div><p style="color:#64748b">Live · updated 2 min ago</p></div>
<div class="flow"><svg width="1384" height="430" style="position:absolute;left:0;top:0">{paths}</svg>
<span class="lab" style="left:22px">SOURCES · 4</span><span class="lab" style="left:560px">NORMALIZE</span><span class="lab" style="left:1090px">DESTINATIONS · 3 ACTIVE</span>
<div class="col" style="left:22px">{srcs}</div>
<div class="hub"><b style="font-size:15px">Canonical contact schema</b><p style="color:#475569;margin:4px 0 12px">6 fields · email dedupe key</p>
<div class="st"><span>Received</span><b>58</b></div><div class="st"><span>Mapped</span><b class="ok">58</b></div><div class="st"><span>Duplicates flagged</span><b class="w">12</b></div><div class="st"><span>Unique contacts</span><b>46</b></div><div class="st"><span>Rejected (bad signature)</span><b>1</b></div></div>
<div class="col" style="left:1090px;top:60px">{dests}</div></div>
<div class="row"><div class="card"><small>Throughput · 14d</small><strong>58</strong>{line(REC,300,40,"#2563eb",fill="#eff6ff")}</div>
<div class="card"><small>Dedupe rate</small><strong>20.7%</strong>{bars(DUP7,300,40,"#fed7aa",hi="#ea580c",gap=6)}</div>
<div class="card"><small>Destination delivery<span class="tag" style="margin-left:6px;background:#dbeafe;color:#1d4ed8">NEW</span></small><strong>100%</strong><small>46 / 46 pushed to HubSpot</small></div>
<div class="card"><small>Schema drift<span class="tag" style="margin-left:6px;background:#dbeafe;color:#1d4ed8">NEW</span></small><strong>1</strong><small>new field "interest" seen in webhook</small></div></div></div>"""
designs["04_pipeline_flow"] = ("Pipeline Flow (lineage view)", page("Pipeline", css, body))

# ============ 5. Terminal / Dev Console ============
css = """body{font-family:'DejaVu Sans Mono',monospace;background:#0c0f0c;color:#b7f5c0;font-size:12.5px;padding:18px 22px}
.hd{display:flex;justify-content:space-between;border:1px solid #1f3a24;padding:8px 12px;margin-bottom:12px;color:#6fbf7d}
.g{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
.box{border:1px solid #1f3a24;padding:12px;position:relative}
.box h4{position:absolute;top:-9px;left:10px;background:#0c0f0c;padding:0 6px;color:#3ddc84;font-weight:400}
.dim{color:#4b7a55}.y{color:#f5d76e}.r{color:#ff6b6b}.c{color:#7fdbff}
pre{font-family:inherit;white-space:pre;line-height:1.55}
.big{font-size:40px;color:#3ddc84;line-height:1}
"""
def asciibar(v, m, n=24): return "█" * round(v / m * n) + "░" * (n - round(v / m * n))
hist = "\n".join(f"{d}  {asciibar(v,6,30)} {v}" for d, v in zip(DAYS, REC))
conn = "\n".join(f"{('●' if s=='healthy' else '▲')} {n[:24]:<24} {k:<7} {r:>3}  {rate:5.1f}%" for n,k,r,rate,s,l in CONNECTORS)
logs = """<span class="dim">[11-30 17:00:12]</span> <span class="c">POST</span> /api/webhooks/3  <span>200</span> accepted dup=1
<span class="dim">[11-30 16:58:40]</span> <span class="c">POST</span> /api/webhooks/3  <span class="r">401</span> invalid signature
<span class="dim">[11-29 14:00:03]</span> <span class="c">SYNC</span> legacy-reseller  <span class="r">502</span> upstream 503
<span class="dim">[11-29 14:12:03]</span> <span class="y">RETRY</span> legacy-reseller scheduled +12m
<span class="dim">[11-27 17:00:01]</span> <span class="c">SYNC</span> partner-api      <span>200</span> +7 dup=5
<span class="dim">[11-27 16:41:22]</span> <span class="y">AUDIT</span> connector_secret_rotated by veer
<span class="dim">[11-24 15:20:10]</span> <span class="c">CSV </span> event_leads_berlin <span>200</span> +10 dup=4
<span class="dim">[11-20 17:00:00]</span> <span class="c">CSV </span> crm_export         <span>200</span> +23 dup=1"""
body = f"""<div class="hd"><span>integratehub@veer-workspace:~$ <span style="color:#b7f5c0">watch overview --range 14d</span></span><span>● api ok  ● db ok  <span class="y">▲ 1 connector degraded</span>  [⌘K] palette  [?] help</span></div>
<div class="g" style="grid-template-columns:repeat(4,1fr);margin-bottom:12px">
<div class="box"><h4>records</h4><div class="big">58</div><span class="dim">+8 vs prev 7d</span></div>
<div class="box"><h4>unique</h4><div class="big">46</div><span class="dim">dedupe key: lower(email)</span></div>
<div class="box"><h4>duplicates</h4><div class="big y">12</div><span class="dim">open in review queue</span></div>
<div class="box"><h4>sync success 7d</h4><div class="big">94.4%</div><span class="dim">17/18 runs</span></div></div>
<div class="g" style="grid-template-columns:1.2fr 1fr;margin-bottom:12px"><div class="box"><h4>ingest / day</h4><pre>{hist}</pre></div>
<div><div class="box" style="margin-bottom:12px"><h4>connectors</h4><pre><span class="dim">  NAME                     KIND    REC  RATE</span>
{conn}</pre></div>
<div class="box"><h4>field completeness</h4><pre>{chr(10).join(f"{f:<11} {asciibar(p,100,22)} {p}%" for f,p in FIELDS)}</pre></div></div></div>
<div class="g" style="grid-template-columns:1.4fr 1fr"><div class="box"><h4>tail -f ingestion.log</h4><pre>{logs}</pre></div>
<div class="box"><h4>copilot</h4><pre><span class="c">&gt;</span> why is legacy-reseller failing?
<span class="dim">upstream returns 503 since 11-29 14:00.
0 records ever imported. auto-retry
with backoff is scheduled (+12m).</span>
<span class="c">&gt;</span> <span class="y">/retry legacy-reseller</span>   <span class="y">/merge --all</span>
<span class="c">&gt;</span> █</pre></div></div>"""
designs["05_terminal_console"] = ("Terminal Dev Console", page("Terminal", css, body))

# ============ 6. Data Quality Command Center (heatmap) ============
css = """body{font-family:Inter;background:#f6f7f9;color:#111827;font-size:13px}
.app{display:grid;grid-template-columns:68px 1fr 320px;height:900px}
.rail{background:#111827;display:flex;flex-direction:column;align-items:center;padding:16px 0;gap:14px}
.rail i{width:36px;height:36px;border-radius:10px;background:#1f2937;display:block}.rail i.a{background:#3e63dd}
.main{padding:22px 26px}
.pills span{display:inline-block;border:1px solid #e5e7eb;background:#fff;border-radius:99px;padding:6px 12px;margin-left:6px;font-size:12px;color:#4b5563}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:14px;padding:16px}
.card small{color:#6b7280}.card strong{display:block;font-size:28px;font-weight:600;margin:6px 0 2px;letter-spacing:-.02em}
.sq{width:28px;height:28px;border-radius:8px;background:#f3f4f6;float:right}
.hm{display:grid;grid-template-columns:200px repeat(14,1fr);gap:4px;align-items:center}
.hm span{height:30px;border-radius:7px;display:grid;place-items:center;font-size:11px;font-variant-numeric:tabular-nums}
.hm .l{justify-content:start;height:auto;font-size:12.5px;display:block}
.hm .h{height:auto;color:#9ca3af;font-size:10px}
.side{background:#fff;border-left:1px solid #e5e7eb;padding:22px 18px}
.side h3{font-size:14px;margin-bottom:12px}
.iss{border:1px solid #e5e7eb;border-radius:12px;padding:12px;margin-bottom:10px}
.iss b{display:block;margin-bottom:3px}.iss small{color:#6b7280;display:block;margin-bottom:9px}
.btn{display:inline-block;background:#3e63dd;color:#fff;border-radius:8px;padding:6px 11px;font-size:12px;font-weight:600;margin-right:6px}.btn.s{background:#fff;color:#374151;border:1px solid #e5e7eb}
.sev{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}
.fld{display:grid;grid-template-columns:90px 1fr 40px;gap:10px;align-items:center;margin:9px 0}
.tk{height:8px;background:#eef2ff;border-radius:9px;position:relative}.tk i{position:absolute;inset:0 auto 0 0;background:#3e63dd;border-radius:9px}.tk b{position:absolute;left:95%;top:-4px;width:2px;height:16px;background:#111827}
"""
# heatmap: rows connectors, cols 14 days; values = records per day per connector
hm_data = {
    "crm_export_contacts.csv": [6,6,6,6,4,3,4,3,0,0,0,0,0,0],
    "Partner API · contacts": [0,0,0,0,0,0,0,0,4,4,4,0,0,0],
    "Website demo requests": [0,0,0,0,0,0,0,0,0,0,0,3,3,2],
    "Legacy reseller feed": [None]*12 + ["!", "!"],
}
def cell(v):
    if v is None: return '<span style="background:#f3f4f6;color:#d1d5db">—</span>'
    if v == "!": return '<span style="background:#fb923c;color:#fff;font-weight:700">503</span>'
    if v == 0: return '<span style="background:#f3f4f6;color:#d1d5db">·</span>'
    a = 0.18 + v / 6 * 0.6
    return f'<span style="background:rgba(62,99,221,{a:.2f});color:{"#fff" if a>.5 else "#1e3a8a"}">{v}</span>'
hm = '<div class="hm"><span class="l"></span>' + "".join(f'<span class="h">{d.split()[1]}</span>' for d in DAYS)
for name, vals in hm_data.items():
    hm += f'<span class="l">{name}</span>' + "".join(cell(v) for v in vals)
hm += "</div>"
dup_hm = '<div class="hm" style="grid-template-columns:200px repeat(7,1fr)"><span class="l"></span>' + "".join(f'<span class="h">{d}</span>' for d in DAYS[7:])
for name, vals in [("CSV", [1,0,0,0,0,0,0]), ("REST", [0,2,2,1,0,0,0]), ("Webhook", [0,0,0,0,1,0,1])]:
    dup_hm += f'<span class="l">{name}</span>' + "".join(f'<span style="background:{"#fff7ed" if v==0 else ("#fdba74" if v==1 else "#f97316")};color:{"#fed7aa" if v==0 else "#7c2d12"}">{v or "·"}</span>' for v in vals)
dup_hm += "</div>"
body = f"""<div class="app"><nav class="rail"><i class="a"></i><i></i><i></i><i></i><i></i><i></i></nav>
<section class="main"><div style="display:flex;justify-content:space-between;align-items:center"><div><h1 style="font-size:22px;font-weight:650">Data health</h1><p style="color:#6b7280">Is the data clean and flowing today?</p></div>
<div class="pills"><span>Nov 17 – Nov 30</span><span>All connectors</span><span><i class="sev" style="background:#22c55e"></i>Updated 2 min ago</span></div></div>
<div class="kpis"><div class="card"><span class="sq"></span><small>Records</small><strong>58</strong><small><b style="color:#16a34a">+8</b> vs prev 7d</small></div>
<div class="card"><span class="sq"></span><small>Duplicate rate</small><strong style="color:#ea580c">20.7%</strong><small>12 of 58 · target &lt; 10%</small></div>
<div class="card"><span class="sq"></span><small>Completeness</small><strong>97.7%</strong><small>goal 99% · 1.3 pts left</small></div>
<div class="card"><span class="sq"></span><small>Healthy connectors</small><strong>3 / 4</strong><small style="color:#ea580c">Legacy feed failing</small></div></div>
<div class="card" style="margin-bottom:12px"><div style="display:flex;justify-content:space-between;margin-bottom:12px"><b>Records per connector per day</b><small>darker = more · orange = failed sync</small></div>{hm}</div>
<div style="display:grid;grid-template-columns:1.2fr 1fr;gap:12px"><div class="card"><b style="display:block;margin-bottom:12px">Duplicates by source · 7 days</b>{dup_hm}</div>
<div class="card"><b style="display:block;margin-bottom:6px">Field completeness vs 99% goal</b>{"".join(f'<div class="fld"><span>{f}</span><span class="tk"><i style="width:{p}%;background:{"#3e63dd" if p>=99 else "#f97316"}"></i><b></b></span><span style="text-align:right">{p}%</span></div>' for f,p in FIELDS)}</div></div></section>
<aside class="side"><h3>Needs attention · 3</h3>
<div class="iss"><b><i class="sev" style="background:#f97316"></i>Legacy reseller feed down</b><small>HTTP 503 since Nov 29 · 0 records ever</small><span class="btn">Retry now</span><span class="btn s">Logs</span></div>
<div class="iss"><b><i class="sev" style="background:#f97316"></i>12 duplicates open</b><small>5 from Partner API re-sends</small><span class="btn">Open review queue</span></div>
<div class="iss"><b><i class="sev" style="background:#facc15"></i>Phone missing on 8 records</b><small>Webhook source doesn't send phone</small><span class="btn s">Add enrichment rule</span></div>
<h3 style="margin-top:22px">Alert rules <span style="font-size:10px;color:#3e63dd;border:1px solid #3e63dd;border-radius:4px;padding:0 4px">NEW</span></h3>
<div class="iss"><b style="font-weight:500">Connector degraded → Slack #data-ops</b><small style="margin:0">Fired 1× today</small></div>
<div class="iss"><b style="font-weight:500">Dup rate &gt; 15% → email owner</b><small style="margin:0">Fired 1× this week</small></div></aside></div>"""
designs["06_data_health_heatmap"] = ("Data Health Command Center", page("Data health", css, body))

# ============ 7. Editorial Swiss ============
css = """body{font-family:Inter;background:#fbfaf7;color:#111;font-size:13px;padding:30px 44px}
.mast{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #111;padding-bottom:12px}
.mast h1{font-family:'DejaVu Serif',serif;font-size:34px;font-weight:400;letter-spacing:-.02em}
.nav span{margin-left:22px;font-weight:500}.nav span.a{border-bottom:2px solid #e63312}
.hero{display:grid;grid-template-columns:1.1fr 1fr;gap:44px;padding:28px 0;border-bottom:1px solid #d9d6cf}
.num{font-size:150px;font-weight:800;letter-spacing:-.06em;line-height:.85}
.cap{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#6b6760;font-weight:600}
.lede{font-family:'DejaVu Serif',serif;font-size:21px;line-height:1.4;margin-top:16px}
.red{color:#e63312}
.cols{display:grid;grid-template-columns:repeat(4,1fr);gap:0;padding-top:22px}
.c{padding:0 22px;border-left:1px solid #d9d6cf}.c:first-child{padding-left:0;border:0}
.c strong{display:block;font-size:44px;font-weight:700;letter-spacing:-.04em;margin:8px 0 4px}
.lst{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #e8e5de}
"""
body = f"""<div class="mast"><h1>IntegrateHub <span style="font-size:16px;color:#6b6760">— Veer's workspace</span></h1><div class="nav"><span class="a">Today</span><span>Sources</span><span>Records</span><span>Review</span><span>Library</span><span style="color:#6b6760">Mon 30 Nov 2026</span></div></div>
<div class="hero"><div><p class="cap">Records in the last 14 days</p><div class="num">58</div><p class="lede">Forty-six unique contacts from four sources. <span class="red">Twelve need a human</span> — and one feed hasn't delivered at all.</p></div>
<div><p class="cap" style="margin-bottom:14px">Daily intake</p>{bars(REC,620,250,"#d9d6cf",hi="#e63312",labels=DAYS,gap=14,radius=0,label_color="#6b6760")}</div></div>
<div class="cols"><div class="c"><p class="cap">Duplicates</p><strong class="red">12</strong><p>Matched on email, never dropped.</p>{bars(DUP7,240,40,"#e8e5de",hi="#e63312",gap=6,radius=0)}</div>
<div class="c"><p class="cap">Sources</p>{"".join(f'<div class="lst"><span>{s}</span><b>{c}</b></div>' for s,c in SOURCES)}</div>
<div class="c"><p class="cap">Connector status</p>{"".join(f'<div class="lst"><span>{n[:22]}</span><b class="{"red" if s!="healthy" else ""}">{"Down" if s!="healthy" else "OK"}</b></div>' for n,k,r,rate,s,l in CONNECTORS)}</div>
<div class="c"><p class="cap">Completeness</p><strong>97.7%</strong>{"".join(f'<div class="lst"><span>{f}</span><b class="{"red" if p<100 else ""}">{p}%</b></div>' for f,p in FIELDS[4:])}</div></div>"""
designs["07_editorial_swiss"] = ("Editorial / Swiss", page("Editorial", css, body))

# ============ 8. Review Queue (Kanban triage) ============
css = """body{font-family:Inter;background:#f7f7fb;color:#1e1b4b;font-size:13px}
.top{background:#fff;border-bottom:1px solid #ececf3;padding:14px 28px;display:flex;justify-content:space-between;align-items:center}
.tabs span{padding:7px 13px;border-radius:8px;color:#6b6b85;font-weight:500}.tabs span.a{background:#efeefe;color:#4f46e5}
.strip{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;padding:18px 28px 0}
.s{background:#fff;border:1px solid #ececf3;border-radius:12px;padding:14px}.s small{color:#6b6b85}.s strong{font-size:24px;display:block;margin-top:4px}
.board{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;padding:18px 28px}
.colm{background:#efeff6;border-radius:14px;padding:12px;height:610px}
.colm h3{font-size:13px;display:flex;justify-content:space-between;margin:2px 4px 12px}.colm h3 em{font-style:normal;background:#fff;border-radius:99px;padding:0 8px;font-size:11px;line-height:20px}
.t{background:#fff;border-radius:11px;padding:12px;margin-bottom:10px;border:1px solid #e6e6f0;box-shadow:0 1px 2px rgba(30,27,75,.05)}
.t b{display:block}.t small{color:#6b6b85;display:block;margin:2px 0 8px}
.pair{display:flex;gap:6px;margin-bottom:8px}.pair span{font-size:10.5px;font-weight:600;border-radius:5px;padding:1px 7px;background:#f1f0fb;color:#4f46e5}
.ft{display:flex;justify-content:space-between;align-items:center}
.av{width:22px;height:22px;border-radius:50%;display:inline-grid;place-items:center;color:#fff;font-size:9.5px;font-weight:700}
.btn{background:#4f46e5;color:#fff;border-radius:7px;padding:4px 10px;font-size:11.5px;font-weight:600}
.conf{font-size:11px;font-weight:600;color:#16a34a}
"""
def tcard(n, e, c, a, b_, who="LF", col="#db2777", conf="100% email match", btn="Merge"):
    return f'<div class="t"><div class="pair"><span>{a}</span><span>↔</span><span>{b_}</span></div><b>{n}</b><small>{e}<br>{c}</small><div class="ft"><span class="conf">{conf}</span><span><span class="av" style="background:{col}">{who}</span> <span class="btn">{btn}</span></span></div></div>'
body = f"""<div class="top"><div style="display:flex;gap:22px;align-items:center"><b style="font-size:16px">IntegrateHub</b><span class="tabs"><span>Overview</span><span>Connectors</span><span>Records</span><span class="a">Review queue · 12</span><span>Destinations</span></span></div>
<div><span style="color:#6b6b85;margin-right:12px">Group by: status ▾</span><span class="btn" style="padding:8px 14px;font-size:12.5px">Auto-merge exact matches (7)</span></div></div>
<div class="strip"><div class="s"><small>Open duplicates</small><strong style="color:#ea580c">12</strong></div><div class="s"><small>Merged this week</small><strong>4</strong></div><div class="s"><small>Avg time to resolve</small><strong>6.2 h</strong></div><div class="s"><small>Unique contacts</small><strong>46</strong></div>
<div class="s"><small>Records · 14d</small>{line(REC,220,34,"#4f46e5")}</div></div>
<div class="board">
<div class="colm"><h3>New <em>5</em></h3>{tcard(*DUPES[0],who="VB",col="#4f46e5")}{tcard(*DUPES[4],who="VB",col="#4f46e5")}{tcard("Lukas Brandt","lukas.brandt@brightline-pay.example","Brightline Payments SAS","Webhook","CSV",who="VB",col="#4f46e5")}</div>
<div class="colm"><h3>In review <em>4</em></h3>{tcard(*DUPES[3],conf="Email casing differs")}{tcard(*DUPES[2],who="AM",col="#059669")}<div class="t"><b>Comment · Lena Fischer</b><small>"Berlin event list re-sent a contact we already have… @Lena please merge before the sequence starts."</small></div></div>
<div class="colm"><h3>Needs decision <em>3</em></h3>{tcard(*DUPES[1],conf="Phone differs",btn="Compare")}<div class="t" style="border:1.5px dashed #c7c6f0;background:#fafaff"><b>Side-by-side compare</b><small>firstName → first_name · organization → company · mobile differs: +43 1 891 5741 vs —</small><span class="btn">Keep newest</span> <span class="btn" style="background:#fff;color:#4f46e5;border:1px solid #c7c6f0">Keep CRM</span></div></div>
<div class="colm"><h3>Merged <em>4</em></h3>{"".join(f'<div class="t" style="opacity:.7"><b>{n}</b><small>Merged by Lena · pushed to HubSpot</small></div>' for n in ["Anna Becker","Sofie Holm","Mateo Nieminen","Paula Bauer"])}</div></div>"""
designs["08_review_queue_kanban"] = ("Review Queue (Kanban triage)", page("Review", css, body))

# ============ 9. AI Copilot split ============
css = """body{font-family:Inter;background:#ffffff;color:#1a1a1a;font-size:13px}
.app{display:grid;grid-template-columns:420px 1fr;height:900px}
.chat{background:#faf8f5;border-right:1px solid #ece8e1;display:flex;flex-direction:column;padding:20px}
.msg{border-radius:14px;padding:12px 14px;margin-bottom:12px;line-height:1.5;max-width:92%}
.u{background:#1a1a1a;color:#fff;align-self:flex-end}
.a{background:#fff;border:1px solid #ece8e1}
.act{display:inline-block;border:1px solid #d9d3c8;border-radius:8px;padding:5px 10px;margin:8px 6px 0 0;font-size:12px;font-weight:600;background:#fff}
.act.p{background:#c2410c;border-color:#c2410c;color:#fff}
.input{margin-top:auto;border:1px solid #d9d3c8;background:#fff;border-radius:14px;padding:14px;color:#8a8478;display:flex;justify-content:space-between}
.main{padding:24px 30px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0}
.card{border:1px solid #ece8e1;border-radius:14px;padding:16px}
.card small{color:#8a8478}.card strong{display:block;font-size:30px;font-weight:600;letter-spacing:-.03em;margin:6px 0 2px}
.hl{outline:2px solid #c2410c;outline-offset:2px}
.mini{display:flex;justify-content:space-between;padding:9px 0;border-top:1px solid #f1ede6}
.suggest{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:12px}
.sg{border:1px solid #ece8e1;border-radius:14px;padding:14px;background:linear-gradient(180deg,#fff,#fdf7f1)}
.sg b{display:block;margin-bottom:4px}.sg small{color:#8a8478}
"""
body = f"""<div class="app"><aside class="chat"><div style="display:flex;justify-content:space-between;margin-bottom:18px"><b style="font-size:15px">✳ IntegrateHub Copilot</b><span style="color:#8a8478">Gemini · grounded</span></div>
<div class="msg u">What happened this week?</div>
<div class="msg a">58 records came in over 14 days — 8 this week. <b>12 are duplicates</b>; 5 of them came from the Partner API re-sending contacts already in your CRM export.<br><br><b style="color:#c2410c">Legacy reseller feed</b> has returned HTTP 503 since Nov 29 and has never imported a record.
<div><span class="act p">Merge 5 Partner dupes</span><span class="act">Retry Legacy feed</span><span class="act">Show me</span></div></div>
<div class="msg u">Which records are missing phone numbers?</div>
<div class="msg a">8 records — all from <b>Website demo requests</b>. The webhook payload doesn't send a phone field.<div><span class="act">Open 8 records</span><span class="act">Create enrichment rule</span></div></div>
<div class="input">Ask about records, connectors, duplicates… <span>↵</span></div></aside>
<section class="main"><div style="display:flex;justify-content:space-between;align-items:center"><div><h1 style="font-size:24px;font-weight:650">Overview</h1><p style="color:#8a8478">Veer's workspace · Nov 17 – 30</p></div><div><span class="act">14 days ▾</span><span class="act p">Import data</span></div></div>
<div class="kpis"><div class="card"><small>Records</small><strong>58</strong><small>+8 vs prev 7d</small></div><div class="card hl"><small>Duplicates</small><strong style="color:#c2410c">12</strong><small>Copilot is referencing this</small></div><div class="card"><small>Unique contacts</small><strong>46</strong><small>79%</small></div><div class="card hl"><small>Connectors healthy</small><strong>3/4</strong><small style="color:#c2410c">Legacy feed down</small></div></div>
<div style="display:grid;grid-template-columns:1.5fr 1fr;gap:12px"><div class="card"><b>Records over time</b><div style="margin-top:14px">{bars(REC,560,200,"#f1e6da",cap="#c2410c",hi="#c2410c",labels=DAYS,gap=10,radius=6,label_color="#8a8478")}</div></div>
<div class="card"><b>Connectors</b>{"".join(f'<div class="mini"><span>{n}</span><b style="color:{"#c2410c" if s!="healthy" else "#15803d"}">{"503" if s!="healthy" else r}</b></div>' for n,k,r,rate,s,l in CONNECTORS)}
<b style="display:block;margin-top:16px">Source mix</b><div style="display:flex;height:10px;border-radius:6px;overflow:hidden;gap:2px;margin-top:10px"><i style="flex:38;background:#1a1a1a"></i><i style="flex:12;background:#c2410c"></i><i style="flex:8;background:#e7c9a9"></i></div><small style="color:#8a8478">CSV 38 · REST 12 · Webhook 8</small></div></div>
<p style="margin-top:22px;font-weight:600">Copilot suggestions</p><div class="suggest">
<div class="sg"><b>Auto-map new source</b><small>Paste a CSV header — get a canonical mapping with confidence scores.</small></div>
<div class="sg"><b>Schedule REST syncs</b><small>Partner API last synced Nov 27. Sync every 6 h?</small></div>
<div class="sg"><b>Weekly digest to Slack</b><small>Post records, dupes and failures every Monday.</small></div></div></section></div>"""
designs["09_ai_copilot_split"] = ("AI Copilot Split View", page("Copilot", css, body))

# ============ 10. Neo-Brutalist ============
css = """body{font-family:Inter;background:#fff6e5;color:#000;font-size:13px;padding:22px 26px}
.b{border:3px solid #000;box-shadow:6px 6px 0 #000;background:#fff;border-radius:0;padding:16px}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}
.logo{font-size:26px;font-weight:900;letter-spacing:-.04em;background:#ffde59;border:3px solid #000;padding:2px 10px;box-shadow:4px 4px 0 #000}
.nav span{border:3px solid #000;padding:7px 12px;font-weight:800;margin-left:8px;background:#fff}.nav span.a{background:#000;color:#fff}
.g{display:grid;gap:18px}
.k{font-weight:900;text-transform:uppercase;font-size:12px;letter-spacing:.04em}
.n{font-size:56px;font-weight:900;letter-spacing:-.05em;line-height:1;margin-top:8px}
.y{background:#ffde59}.p{background:#ff90e8}.gr{background:#90f0a8}.bl{background:#9fd8ff}.o{background:#ff6b35}
.row{display:flex;justify-content:space-between;padding:8px 0;border-top:2px solid #000;font-weight:700}
.btn{border:3px solid #000;background:#ffde59;padding:6px 12px;font-weight:900;box-shadow:3px 3px 0 #000;display:inline-block}
"""
body = f"""<div class="top"><span class="logo">INTEGRATEHUB</span><span class="nav"><span class="a">OVERVIEW</span><span>SOURCES</span><span>RECORDS</span><span>REVIEW (12)</span><span>DOCS</span><span class="y" style="background:#ffde59">+ IMPORT</span></span></div>
<div class="g" style="grid-template-columns:repeat(4,1fr);margin-bottom:22px">
<div class="b y"><p class="k">Records</p><p class="n">58</p><p style="font-weight:700">+8 THIS WEEK</p></div>
<div class="b p"><p class="k">Duplicates</p><p class="n">12</p><p style="font-weight:700">NEED REVIEW →</p></div>
<div class="b gr"><p class="k">Unique</p><p class="n">46</p><p style="font-weight:700">CLEAN CONTACTS</p></div>
<div class="b o"><p class="k">Broken feeds</p><p class="n">1</p><p style="font-weight:700">LEGACY RESELLER · 503</p></div></div>
<div class="g" style="grid-template-columns:1.6fr 1fr;margin-bottom:22px"><div class="b"><p class="k" style="margin-bottom:12px">Records / day — 14 days</p>{bars(REC,780,230,"#9fd8ff",hi="#ff6b35",labels=DAYS,gap=8,radius=0,label_color="#000")}</div>
<div class="b bl"><p class="k" style="margin-bottom:8px">Connectors</p>{"".join(f'<div class="row"><span>{n.upper()[:24]}</span><span>{"DOWN" if s!="healthy" else r}</span></div>' for n,k,r,rate,s,l in CONNECTORS)}<div style="margin-top:12px"><span class="btn">RETRY FEED</span> <span class="btn" style="background:#fff">LOGS</span></div></div></div>
<div class="g" style="grid-template-columns:1fr 1fr 1fr"><div class="b"><p class="k" style="margin-bottom:8px">Source mix</p><div style="display:flex;height:40px;border:3px solid #000"><i style="flex:38;background:#ffde59;border-right:3px solid #000"></i><i style="flex:12;background:#ff90e8;border-right:3px solid #000"></i><i style="flex:8;background:#90f0a8"></i></div><p style="font-weight:800;margin-top:8px">CSV 38 / REST 12 / WEBHOOK 8</p></div>
<div class="b"><p class="k" style="margin-bottom:8px">Field completeness</p>{"".join(f'<div class="row" style="font-size:12px"><span>{f.upper()}</span><span>{p}%</span></div>' for f,p in FIELDS[3:])}</div>
<div class="b p"><p class="k" style="margin-bottom:8px">Ask the copilot</p><p style="font-weight:800;font-size:16px;line-height:1.3">"5 dupes are Partner API re-sends. Merge them?"</p><div style="margin-top:12px"><span class="btn">MERGE 5</span> <span class="btn" style="background:#fff">SHOW</span></div></div></div>"""
designs["10_neo_brutalist"] = ("Neo-Brutalist", page("Brutalist", css, body))

for key, (name, html) in designs.items():
    (OUT / f"{key}.html").write_text(html, encoding="utf-8")
print("\n".join(designs))
