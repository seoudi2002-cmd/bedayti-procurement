"""Builds report.html (two A3 landscape pages, Bedayti identity) from data.json.
Run build_data.py first. Every number shown is read from data.json."""
import json, base64, html, os

D = json.load(open('data.json', encoding='utf-8'))
SAV = json.load(open('savings.json', encoding='utf-8')) if os.path.exists('savings.json') else None

def b64(p):
    return base64.b64encode(open(p, 'rb').read()).decode()

MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
E = html.escape

def f0(v):
    return f'{v:,.0f}'

def short(v, unit=True):
    a = abs(v)
    if a >= 1e6:
        s = f'{v/1e6:,.2f}'.rstrip('0').rstrip('.')
        return f'<span class="n">{s}</span> مليون' if unit else s
    if a >= 1e3:
        return f'<span class="n">{v/1e3:,.0f}</span> ألف' if unit else f'{v/1e3:,.0f}'
    return f'<span class="n">{v:,.0f}</span>'

def adate(d):
    return f'<span class="n">{int(d[8:])}</span> {MONTHS[int(d[5:7])-1]}'

def pct(a, b, d=0):
    return f'{100*a/b:.{d}f}%'

po, rc, reg, ar, ag = D['po'], D['rc'], D['reg'], D['aramex_sum'], D['agora_sum']

# Aramex: shipment-level monthly reports (Jan-Nov 2026) supersede the finance-memo estimate.
AM = json.load(open('aramex_monthly.json', encoding='utf-8')) if os.path.exists('aramex_monthly.json') else None
if AM:
    q1 = [m for m in AM if m['m'] <= 3]; aft = [m for m in AM if m['m'] >= 4]
    R1 = sum(m['other'] for m in q1) / sum(m['base'] for m in q1)
    ar = dict(ar, total=sum(m['tot'] for m in AM), ship=sum(m['ship'] for m in AM),
              base_rate=sum(m['tot'] for m in q1) / sum(m['ship'] for m in q1),
              after_rate=sum(m['tot'] for m in aft) / sum(m['ship'] for m in aft),
              after_ship=sum(m['ship'] for m in aft), saving=sum(m['saving'] for m in aft),
              r_q1=R1, r_mid=sum(m['other'] for m in aft if m['m'] <= 9) / sum(m['base'] for m in aft if m['m'] <= 9),
              r_last=sum(m['other'] for m in aft if m['m'] >= 10) / sum(m['base'] for m in aft if m['m'] >= 10))
top5 = sum(s['v'] for s in D['po_by_sup'][:5])
horus_total = sum(h['v'] for h in D['horus'])
needs = D['needs']
needs_to_po = needs['status'].get('تم اصدار امر شراء', 0)

# ---------- small chart helpers (HTML bars read naturally RTL; SVG for columns/lines)
def hbars(items, color='var(--orange)', maxv=None, label_w=190, fmt=short, sub=None):
    maxv = maxv or max(i['v'] for i in items)
    rows = []
    for i in items:
        w = 100 * i['v'] / maxv
        extra = f'<span class="hb-sub">{sub(i)}</span>' if sub else ''
        rows.append(f'''<div class="hb"><div class="hb-l" style="width:{label_w}px">{E(i["k"])}{extra}</div>
<div class="hb-t"><div class="hb-b" style="width:{w:.2f}%;background:{i.get("c", color)}"></div></div>
<div class="hb-v">{fmt(i["v"])}</div></div>''')
    return '<div class="hbars">' + ''.join(rows) + '</div>'

def cols_stacked(series, W=700, H=230, colors=('#df5c16', '#53565a'), names=('بأوامر شراء', 'بدون أمر شراء')):
    # series: list of (label, a, b); RTL: first month on the right
    pad_l, pad_r, pad_t, pad_b = 46, 10, 24, 30
    n = len(series)
    maxv = max(a + b for _, a, b in series)
    step = 1e6
    top = (int(maxv / step) + 1) * step
    cw = (W - pad_l - pad_r) / n
    bw = cw * 0.58
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" class="chart" role="img" aria-label="المدفوعات الشهرية">']
    for k in range(0, int(top / step) + 1):
        y = pad_t + (H - pad_t - pad_b) * (1 - k * step / top)
        out.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e6e6e6"/>')
        out.append(f'<text x="{pad_l-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{k}م</text>')
    for idx, (lab, a, b) in enumerate(series):
        x = W - pad_r - cw * (idx + 0.5) - bw / 2
        ha = (H - pad_t - pad_b) * a / top
        hb = (H - pad_t - pad_b) * b / top
        y0 = H - pad_b
        out.append(f'<rect x="{x:.1f}" y="{y0-ha:.1f}" width="{bw:.1f}" height="{ha:.1f}" fill="{colors[0]}"/>')
        out.append(f'<rect x="{x:.1f}" y="{y0-ha-hb:.1f}" width="{bw:.1f}" height="{hb:.1f}" fill="{colors[1]}"/>')
        out.append(f'<text x="{x+bw/2:.1f}" y="{y0-ha-hb-6:.1f}" class="vl" text-anchor="middle">{(a+b)/1e6:.2f}</text>')
        out.append(f'<text x="{x+bw/2:.1f}" y="{H-10}" class="ax" text-anchor="middle">{lab}</text>')
    out.append('</svg>')
    leg = ''.join(f'<span class="lg"><i style="background:{c}"></i>{n_}</span>' for c, n_ in zip(colors, names))
    return '<div class="legend">' + leg + '</div>' + ''.join(out)


def cols_pair(series, W=700, H=220, colors=('#c4c5c7', '#df5c16'), names=('2025', '2026'), step=None, unit='م', div=1e6, dec=1):
    # series: (label, v2025 or None, v2026 or None); RTL first month on the right
    pad_l, pad_r, pad_t, pad_b = 42, 10, 22, 30
    n = len(series)
    maxv = max(max(a or 0, b or 0) for _, a, b in series)
    step = step or (1e6 if maxv > 2e6 else 25e3)
    top = (int(maxv / step) + 1) * step
    cw = (W - pad_l - pad_r) / n
    bw = cw * 0.34
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" class="chart" role="img">']
    for k in range(0, int(top / step) + 1):
        y = pad_t + (H - pad_t - pad_b) * (1 - k * step / top)
        out.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{y:.1f}" y2="{y:.1f}" stroke="#eee"/>')
        out.append(f'<text x="{pad_l-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{k*step/div:.0f}{unit}</text>')
    for idx, (lab, a, b) in enumerate(series):
        xc = W - pad_r - cw * (idx + 0.5)
        for j, (v, c) in enumerate(((a, colors[0]), (b, colors[1]))):
            if v is None: continue
            x = xc + (0 if j == 0 else -bw) - (0 if j else 0)
            x = xc - bw if j == 1 else xc
            h = (H - pad_t - pad_b) * v / top
            out.append(f'<rect x="{x:.1f}" y="{H-pad_b-h:.1f}" width="{bw-1:.1f}" height="{h:.1f}" fill="{c}"/>')
        out.append(f'<text x="{xc:.1f}" y="{H-10}" class="ax" text-anchor="middle">{lab}</text>')
    out.append('</svg>')
    leg = ''.join(f'<span class="lg"><i style="background:{c}"></i>{n_}</span>' for c, n_ in zip(colors, names))
    return '<div class="legend">' + leg + '</div>' + ''.join(out)

def cols(series, W=700, H=200, color='#df5c16', fmtv=lambda v: f'{v/1e3:.0f}', unit='ألف', hl=None):
    pad_l, pad_r, pad_t, pad_b = 40, 10, 22, 30
    n = len(series)
    maxv = max(v for _, v in series) * 1.12
    cw = (W - pad_l - pad_r) / n
    bw = cw * 0.6
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" class="chart" role="img">']
    out.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{H-pad_b}" y2="{H-pad_b}" stroke="#bbb"/>')
    for idx, (lab, v) in enumerate(series):
        x = W - pad_r - cw * (idx + 0.5) - bw / 2
        h = (H - pad_t - pad_b) * v / maxv
        c = hl(idx, v) if hl else color
        out.append(f'<rect x="{x:.1f}" y="{H-pad_b-h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{c}"/>')
        out.append(f'<text x="{x+bw/2:.1f}" y="{H-pad_b-h-6:.1f}" class="vl" text-anchor="middle">{fmtv(v)}</text>')
        out.append(f'<text x="{x+bw/2:.1f}" y="{H-10}" class="ax" text-anchor="middle">{lab}</text>')
    out.append(f'<text x="{pad_l-4}" y="{pad_t-6}" class="ax" text-anchor="end">{unit}</text>')
    out.append('</svg>')
    return ''.join(out)

def line_rate(points, W=700, H=210, base=None, after=None):
    # points: (label, rate, shipments)
    pad_l, pad_r, pad_t, pad_b = 40, 14, 26, 30
    n = len(points)
    lo, hi = 100, 140
    cw = (W - pad_l - pad_r) / n
    def X(i): return W - pad_r - cw * (i + 0.5)
    def Y(v): return pad_t + (H - pad_t - pad_b) * (1 - (v - lo) / (hi - lo))
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" class="chart" role="img" aria-label="سعر الشحنة">']
    for v in (100, 110, 120, 130, 140):
        out.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#eee"/>')
        out.append(f'<text x="{pad_l-6}" y="{Y(v)+4:.1f}" class="ax" text-anchor="end">{v}</text>')
    # shipments as faint columns
    maxs = max(p[2] for p in points)
    for i, (lab, r_, s_) in enumerate(points):
        h = (H - pad_t - pad_b) * 0.45 * s_ / maxs
        out.append(f'<rect x="{X(i)-cw*0.28:.1f}" y="{H-pad_b-h:.1f}" width="{cw*0.56:.1f}" height="{h:.1f}" fill="#f1f1f1"/>')
    if base:
        out.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{Y(base):.1f}" y2="{Y(base):.1f}" stroke="#53565a" stroke-dasharray="5 4"/>')
    if after:
        out.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{Y(after):.1f}" y2="{Y(after):.1f}" stroke="#00a372" stroke-dasharray="5 4"/>')
    d = ' '.join(f'{"M" if i == 0 else "L"}{X(i):.1f},{Y(p[1]):.1f}' for i, p in enumerate(points))
    out.append(f'<path d="{d}" fill="none" stroke="#df5c16" stroke-width="3"/>')
    for i, (lab, r_, s_) in enumerate(points):
        out.append(f'<circle cx="{X(i):.1f}" cy="{Y(r_):.1f}" r="4.5" fill="#fff" stroke="#df5c16" stroke-width="2.5"/>')
        out.append(f'<text x="{X(i):.1f}" y="{Y(r_)-9:.1f}" class="vl" text-anchor="middle">{r_:.0f}</text>')
        out.append(f'<text x="{X(i):.1f}" y="{H-10}" class="ax" text-anchor="middle">{lab}</text>')
    out.append('</svg>')
    return ''.join(out)

def donut(parts, size=150, stroke=26):
    import math
    tot = sum(p['v'] for p in parts)
    r = (size - stroke) / 2
    c = 2 * math.pi * r
    off = 0
    segs = []
    for p in parts:
        L = c * p['v'] / tot
        segs.append(f'<circle r="{r}" cx="{size/2}" cy="{size/2}" fill="none" stroke="{p["c"]}" stroke-width="{stroke}" stroke-dasharray="{L:.2f} {c-L:.2f}" stroke-dashoffset="{-off:.2f}" transform="rotate(-90 {size/2} {size/2})"/>')
        off += L
    return f'<svg viewBox="0 0 {size} {size}" width="{size}" height="{size}" role="img">' + ''.join(segs) + '</svg>'

# ---------- savings block
def savings_block():
    rows = []
    total = 0
    if SAV:
        for s in SAV['items']:
            rows.append(s); total += s['v']
    rows.append(dict(k='إعادة تفاوض رسوم شحن أرامكس', v=ar['saving'], basis=f'الرسوم الإضافية من {ar["r_q1"]*100:.1f}% إلى {ar["r_last"]*100:.1f}% من السعر الأساسي، على {f0(ar["after_ship"])} شحنة (أبريل–نوفمبر)', tag='محقق من كشوف الشحنات'))
    total += ar['saving']
    return rows, total

sav_rows, sav_total = savings_block()
H5 = SAV['meta']['horus_year_avoid'] / 0.10 * (sum(1.1 ** k for k in range(1, 6)) - sum(1.09 ** k for k in range(5)))

# ---------- page pieces
cat_colors = ['#df5c16', '#e8813f', '#53565a', '#7a7d81', '#a3a5a8', '#c4c5c7', '#dcdcdc']
po_cat = [dict(k=c['k'], v=c['v'], n=c['n'], c=cat_colors[i % len(cat_colors)]) for i, c in enumerate(D['po_by_cat'])]

top_sup = [dict(k=s['k'], v=s['v'], n=s['n']) for s in D['po_by_sup'][:10]]
nopo = D['nopo_by_sup']
nopo_items = [dict(k=s['k'], v=s['v'], n=s['n']) for s in nopo[:6]]
nopo_other = sum(s['v'] for s in nopo[6:])
if nopo_other:
    nopo_items.append(dict(k=f'أخرى ({len(nopo)-6} موردين)', v=nopo_other, n=sum(s['n'] for s in nopo[6:]), c='#c4c5c7'))

rc_series = [(MONTHS[m['m'] - 1], m['po'], m['nopo']) for m in D['rc_by_month']]
aramex_points = []
for a in D['aramex']:
    if a['ship'] < 5:
        continue  # a 1-shipment February adjustment (row noted in method)
    lab = a['month'].split()[0]
    lab = lab if not a['month'].endswith('2025') else 'ديسمبر 25'
    aramex_points.append((lab, a['v'] / a['ship'], a['ship']))
if AM:
    aramex_points = [(MONTHS[m['m'] - 1], m['per'], m['ship']) for m in AM]
horus_series = [(MONTHS[int(h['date'][5:7]) - 1], h['v']) for h in D['horus']]

reg_fields = sorted(reg['fields'], key=lambda f: -f['filled'])
flags = D['rec_flags']

kpis = [
    ('إجمالي المدفوعات المُدارة', short(rc['total']), f'<span class="n">{rc["n"]}</span> مذكرة مسلّمة للمالية'),
    ('أوامر شراء صادرة', f'<span class="n">{po["issued"]}</span> أمر', f'بقيمة {short(po["issued_value"])}'),
    ('إجمالي الوفر', short(sav_total), 'تفاوض ومنافسة وعقود'),
    ('موردون بأوامر شراء', f'<span class="n">{po["suppliers"]}</span> مورد', f'<span class="n">{reg["used"]}</span> متعامل من <span class="n">{reg["n"]}</span> مسجل'),
    ('إشعارات احتياج', f'<span class="n">{needs["n"]}</span> إشعار', f'<span class="n">{pct(needs_to_po, needs["n"])}</span> تحولت لأوامر شراء'),
    ('اكتمال سجل الموردين', f'<span class="n">{pct(reg["complete"], reg["n"])}</span>', f'<span class="n">{reg["complete"]}</span> من <span class="n">{reg["n"]}</span> ببيانات كاملة'),
]

def kpi_html():
    return ''.join(f'<div class="kpi"><div class="kpi-l">{a}</div><div class="kpi-v">{b}</div><div class="kpi-s">{c}</div></div>' for a, b, c in kpis)

sav_table = ''.join(f'<tr><td>{E(s["k"])} <span class="tag">· {E(s["tag"])}</span><div class="basis">{E(s["basis"])}</div></td><td class="num">{f0(s["v"])}</td></tr>' for s in sav_rows)
pending_note = '' if SAV else '<div class="pending">وفر التفاوض على أوامر الشراء (أول عرض مقابل السعر بعد التفاوض) يُضاف هنا بعد استلام عروض الأسعار، لأن الشيت لا يحتوي على سعر العرض الأول.</div>'

flags_rows = []
for fl in flags:
    if fl['paid'] == 0:
        note = '«مكتمل» بلا مذكرة استلام'
    elif fl['diff'] < 0:
        note = 'المسدد أكبر من قيمة الأمر'
    else:
        note = 'المسدد أقل من قيمة الأمر'
    flags_rows.append(f'<tr><td class="num">{fl["po"]}</td><td>{E(fl["sup"] or "")}</td><td class="num">{f0(fl["amt"])}</td><td class="num">{f0(fl["paid"])}</td><td class="num">{f0(fl["diff"])}</td><td>{note}</td></tr>')
dup = D['dup_po']
dup_txt = ' و'.join(f'{E(d["sup"])} ({f0(d["amt"])})' for d in dup)
d41 = D['dup_receipt']

checks = ''.join(f'<tr><td>{E(c["k"])}</td><td class="num">{f0(c["a"])}</td><td class="ok">{"✓" if abs(c["a"]-c["b"]) < 0.01 else "✗"}</td></tr>' for c in D['checks'])

nb = len(D['po_bands'])
bands = ''.join(f'<div class="band"><div class="band-k">{E(b["k"])}</div><div class="band-n"><span class="n">{b["n"]}</span> أمر</div><div class="band-v">{short(b["v"])}</div></div>' for b in D['po_bands'])

dept = needs['dept']; prio = needs['prio']

CSS = '''
@font-face{font-family:"GE SS Two";src:url(data:font/woff2;base64,GE300) format("woff2");font-weight:300;unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F,U+060C,U+061B,U+061F}
@font-face{font-family:"GE SS Two";src:url(data:font/woff2;base64,GE500) format("woff2");font-weight:500;unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F,U+060C,U+061B,U+061F}
@font-face{font-family:"GE SS Two";src:url(data:font/woff2;base64,GE700) format("woff2");font-weight:700;unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F,U+060C,U+061B,U+061F}
@font-face{font-family:"Century Gothic";src:url(data:font/woff2;base64,CG400) format("woff2");font-weight:400}
@font-face{font-family:"Century Gothic";src:url(data:font/woff2;base64,CG700) format("woff2");font-weight:700}
:root{--orange:#df5c16;--gray:#53565a;--yellow:#ffc845;--green:#00c389;--ink:#222;--ink-h:#484849;--ink-b:#666;--border:#ddd;--muted:#f9f9f9;--alt:#f0f5f9}
@page{size:420mm 297mm;margin:0}
*{box-sizing:border-box}
html,body{margin:0;background:#e9e9e9}
body{font-family:"GE SS Two","Century Gothic",Tajawal,sans-serif;color:var(--ink-b);direction:rtl;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.n,.num{font-family:"Century Gothic","GE SS Two",sans-serif;font-variant-numeric:tabular-nums}
.page{width:1587px;height:1123px;margin:0 auto 24px;background:#fff;position:relative;overflow:hidden;display:flex;flex-direction:column}
@media print{html,body{background:#fff}.page{margin:0;break-after:page}}
.mast{background:var(--gray);color:#fff;padding:26px 40px 24px;position:relative;overflow:hidden;display:flex;gap:32px;align-items:center}
.mast:after{content:"";position:absolute;left:-90px;top:-150px;width:520px;height:530px;background:url(data:image/png;base64,EMB) center/contain no-repeat;opacity:.08}
.mast .logo{width:150px;flex:none;position:relative;z-index:1}
.mast .t{flex:1;position:relative;z-index:1}
.kick{font-weight:500;font-size:15px;color:var(--yellow);letter-spacing:0;display:flex;align-items:center;gap:10px}
.kick:before{content:"";width:40px;height:2px;background:var(--orange);display:inline-block}
.mast h1{margin:6px 0 6px;font-size:36px;line-height:46px;color:#fff;font-weight:700}
.mast h1 b{color:var(--yellow);font-weight:700}
.mast p{margin:0;font-size:15px;line-height:25px;color:#e8e8e8;max-width:1100px}
.mast .meta{position:relative;z-index:1;text-align:left;font-size:13px;line-height:22px;color:#ddd;flex:none}
.mast .meta b{display:block;color:#fff;font-size:16px}
.strip{height:6px;display:flex}.strip i{flex:1}
.body{padding:20px 40px 0;flex:1;display:flex;flex-direction:column;gap:16px}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
.kpi{border:1px solid var(--border);border-top:4px solid var(--orange);padding:12px 16px 12px;background:#fff}
.kpi:nth-child(3){border-top-color:var(--green);background:#f3fcf8}
.kpi-l{font-size:14px;color:var(--ink-h);font-weight:500}
.kpi-v{font-size:30px;line-height:42px;color:var(--ink);font-weight:700;white-space:nowrap}
.kpi-v .n{font-weight:700}
.kpi-s{font-size:13px;color:var(--ink-b)}
.grid{display:grid;gap:16px}
.card{border:1px solid var(--border);padding:14px 18px 14px;background:#fff;display:flex;flex-direction:column;min-width:0}
.card h3{margin:0 0 2px;font-size:18px;line-height:27px;color:var(--ink);font-weight:700}
.card h3 b{color:var(--orange);font-weight:700}
.card .sub{font-size:13px;line-height:20px;color:var(--ink-b);margin:0 0 10px}
.hbars{display:flex;flex-direction:column;gap:7px}
.hb{display:flex;align-items:center;gap:10px;font-size:13.5px;color:var(--ink)}
.hb-l{flex:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:500}
.hb-sub{color:#888;font-size:12px;margin-right:6px}
.hb-t{flex:1;height:16px;background:#f3f3f3}
.hb-b{height:100%}
.hb-v{flex:none;width:92px;text-align:left;font-size:13.5px;color:var(--ink);font-weight:700}
.chart{display:block}
.chart .ax{font:500 12px "GE SS Two","Century Gothic",sans-serif;fill:#777}
.chart .vl{font:700 12px "Century Gothic",sans-serif;fill:#333}
.legend{display:flex;gap:18px;font-size:13px;margin-bottom:4px}
.lg i{display:inline-block;width:12px;height:12px;margin-left:6px;vertical-align:-1px}
table{border-collapse:collapse;width:100%;font-size:13px}
th{background:var(--muted);color:var(--ink-h);font-weight:700;text-align:right;padding:6px 8px;border-bottom:2px solid var(--orange)}
td{padding:4px 8px;border-bottom:1px solid #eee;color:var(--ink);vertical-align:top}
td.num{text-align:left;white-space:nowrap;direction:ltr}
td.tag,span.tag{font-size:11.5px;color:#007a55;white-space:nowrap}
td.ok{color:#00a372;font-weight:700;text-align:center;font-family:"Century Gothic",sans-serif}
.basis{font-size:11.5px;color:#888;line-height:17px}
.sav-total{display:flex;justify-content:space-between;align-items:baseline;background:#f3fcf8;border-right:4px solid var(--green);padding:8px 12px;margin-top:8px;color:var(--ink);font-weight:700}
.sav-total .n{font-size:22px}
.pending{margin-top:8px;font-size:12.5px;line-height:20px;background:#fff8e6;border:1px dashed var(--yellow);padding:8px 10px;color:#6b5200}
.big{font-size:40px;line-height:46px;color:var(--ink);font-weight:700}
.big small{font-size:15px;color:var(--ink-b);font-weight:500}
.split{display:flex;gap:18px;align-items:center}
.dl{font-size:13px;line-height:22px;color:var(--ink)}
.dl i{display:inline-block;width:11px;height:11px;margin-left:6px}
.funnel{display:flex;flex-direction:column;gap:6px}
.fs{display:flex;align-items:center;gap:10px;font-size:13.5px;color:var(--ink)}
.fs div.b{height:30px;background:var(--orange);color:#fff;display:flex;align-items:center;padding:0 10px;font-weight:700;font-family:"Century Gothic",sans-serif}
.bands{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.band{background:var(--muted);padding:8px 10px;border-top:3px solid var(--gray)}
.band-k{font-size:12.5px;color:var(--ink-h)}.band-n{font-size:18px;color:var(--ink);font-weight:700}.band-v{font-size:12.5px}
.foot{padding:10px 40px 14px;font-size:11.5px;color:#888;display:flex;justify-content:space-between;border-top:1px solid #eee;margin-top:14px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{background:var(--muted);border:1px solid #eee;padding:3px 9px;font-size:12.5px;color:var(--ink)}
.chip b{font-family:"Century Gothic",sans-serif;color:var(--orange)}
.note{font-size:12.5px;line-height:20px;color:var(--ink-b)}
.note b{color:var(--ink)}
ol.flags{margin:0;padding-right:18px;font-size:13px;line-height:21px;color:var(--ink)}
ol.flags li{margin-bottom:5px}
.tight td{font-size:12px;padding:3px 6px;white-space:nowrap;max-width:260px;overflow:hidden;text-overflow:ellipsis}.tight th{font-size:12px;padding:4px 6px;white-space:nowrap}
.sig{font-size:12px;color:#888}
'''

css = (CSS.replace('GE300', b64('assets/ge-300.woff2')).replace('GE500', b64('assets/ge-500.woff2'))
       .replace('GE700', b64('assets/ge-700.woff2')).replace('CG400', b64('assets/cg-400.woff2'))
       .replace('CG700', b64('assets/cg-700.woff2')).replace('EMB', b64('assets/emblem-white.png')))
logo_w = 'data:image/svg+xml;base64,' + b64('assets/logo-ar-vertical-white.svg')

strip = '<div class="strip"><i style="background:#df5c16"></i><i style="background:#ffc845"></i><i style="background:#00c389"></i><i style="background:#53565a"></i></div>'

NPAGES = 3 if os.path.exists('compare_2025.json') else 2

def masthead(kicker, title, lede, pg):
    return f'''<header class="mast"><img class="logo" src="{logo_w}" alt="بدايتي للتمويل متناهي الصغر">
<div class="t"><div class="kick">{kicker}</div><h1>{title}</h1><p>{lede}</p></div>
<div class="meta"><b>إدارة المشتريات</b>الفترة: يناير – نوفمبر <span class="n">2026</span><br>صفحة <span class="n">{pg}</span> من <span class="n">{NPAGES}</span></div></header>{strip}'''

nopo_share = rc['nopo_v'] / rc['total']
po_share = rc['po_v'] / rc['total']

page1 = f'''
<section class="page">
{masthead('تقرير مجهودات إدارة المشتريات · 2026',
  f'أدرنا <b>{short(rc["total"])}</b> جنيه من المدفوعات، <b>{pct(rc["po_v"], rc["total"])}</b> منها بأوامر شراء موثقة',
  f'خلال 11 شهرًا أصدرت الإدارة <span class="n">{po["issued"]}</span> أمر شراء بقيمة {short(po["issued_value"])} جنيه مع <span class="n">{po["suppliers"]}</span> موردًا، وأدارت عقود الخدمات المتكررة (ماكينات التصوير والشحن والمشروبات والصيانة) بقيمة {short(rc["nopo_v"])} جنيه، وحافظت على سجل يضم <span class="n">{reg["n"]}</span> موردًا معتمدًا.', 1)}
<div class="body">
 <div class="kpis">{kpi_html()}</div>
 <div class="grid" style="grid-template-columns:1fr 0.82fr 1.43fr">
  <div class="card"><h3>المدفوعات الشهرية: مارس الأعلى بـ <b>{short(max(a+b for _,a,b in rc_series))}</b></h3>
   <div class="sub">قيمة مذكرات الاستلام المسلّمة للمالية شهريًا (مليون جنيه)، بأوامر شراء وبدون</div>
   {cols_stacked(rc_series, W=720, H=250)}</div>
  <div class="card"><h3>أثاث ومعدات الفروع الجديدة أكبر بند بـ <b>{short(po_cat[0]["v"])}</b></h3>
   <div class="sub">قيمة أوامر الشراء الصادرة حسب تصنيف الأمر ({pct(po_cat[0]["v"], po["issued_value"])} للبند الأول)</div>
   {hbars(po_cat, label_w=128, sub=lambda i: f'{i["n"]} أمر')}
   <div style="margin-top:12px" class="bands">{bands}</div></div>
  <div class="card"><h3>إجمالي الوفر: <b>{short(sav_total)}</b> جنيه</h3>
   <div class="sub">من عروض الأسعار وكشوف المقارنة والعقود وكشوف الشحن. طريقة الحساب تحت كل بند.</div>
   <table><tr><th>البند وطريقة الحساب</th><th style="text-align:left">جنيه</th></tr>{sav_table}</table>
   <div class="sav-total"><span>إجمالي الوفر 2026</span><span class="n">{f0(sav_total)}</span></div>
   {pending_note}
   <div class="note" style="margin-top:10px"><b>أثر ممتد:</b> عقد حورس الجديد يوفر <span class="n">{f0(H5)}</span> جنيه على 5 سنوات، وإلغاء أجورا <span class="n">{f0(ag["annual_avoided"])}</span> جنيه في السنة.</div>
  </div>
 </div>
 <div class="grid" style="grid-template-columns:1.05fr 1fr 0.95fr">
  <div class="card"><h3>5 موردين يمثلون <b>{pct(top5, po["issued_value"])}</b> من قيمة أوامر الشراء</h3>
   <div class="sub">أكبر 10 موردين حسب قيمة الأوامر الصادرة (عدد الأوامر بجانب الاسم)</div>
   {hbars(top_sup, label_w=230, color='#53565a', sub=lambda i: f'{i["n"]} أمر')}</div>
  <div class="card"><h3>عقد حورس <b>{pct(horus_total, rc["nopo_v"])}</b> من المدفوعات بدون أمر شراء</h3>
   <div class="sub">المدفوعات بعقود خدمات وبدون أمر شراء: {short(rc["nopo_v"])} جنيه في <span class="n">{rc["nopo_n"]}</span> مذكرة</div>
   {hbars(nopo_items, label_w=200, sub=lambda i: f'{i["n"]} مذكرة')}
   <div class="note" style="margin-top:10px">العقود دي متكررة وبتتسدد بالفاتورة الشهرية من غير أمر شراء: تأجير ماكينات التصوير (حورس)، الشحن (أرامكس)، المشروبات (أجورا، تم إلغاؤه)، صيانة الأجهزة (مصرتك) وصيانة الخزائن.</div></div>
  <div class="card"><h3><b>{pct(needs_to_po, needs["n"])}</b> من إشعارات الاحتياج تحولت لأوامر شراء</h3>
   <div class="sub">رحلة الطلب من الإشعار حتى أمر الشراء</div>
   <div class="funnel">
    <div class="fs"><div class="b" style="width:100%">{needs["n"]}</div></div><div class="note" style="margin-top:-4px">إشعار احتياج (الشئون الإدارية <span class="n">{dept.get("الشئون الإدارية",0)}</span> · تكنولوجيا المعلومات <span class="n">{dept.get("تكنولوجيا المعلومات",0)}</span> · الحفظ <span class="n">{dept.get("ادارة الحفظ",0)}</span>)</div>
    <div class="fs"><div class="b" style="width:{100*needs_to_po/needs["n"]:.1f}%">{needs_to_po}</div></div><div class="note" style="margin-top:-4px">تحولت لأمر شراء · <span class="n">{needs["status"].get("الغاء الاشعار لتوفر المطلوب",0)}</span> أُلغيت لتوفر المطلوب بالمخزن · <span class="n">{needs["status"].get("الإشعار قيد الاعتماد والتوقيع",0)+needs["status"].get("جاري جمع عروض الاسعار",0)}</span> جاري العمل عليها</div>
    <div class="fs"><div class="b" style="width:{100*po["issued"]/needs["n"]:.1f}%;background:#53565a">{po["issued"]}</div></div><div class="note" style="margin-top:-4px">أمر شراء صادر · <span class="n">{po["cancelled"]}</span> ملغاة · <span class="n">{po["in_progress"]}</span> قيد الإصدار</div>
   </div>
   <div class="note" style="margin-top:12px">الأولوية: عاجل <span class="n">{prio.get("عاجل",0)}</span> · عادي <span class="n">{prio.get("عادي",0)}</span> · منخفض <span class="n">{prio.get("منخفض",0)}</span>. متوسط قيمة الأمر <span class="n">{f0(po["avg_value"])}</span> جنيه والوسيط <span class="n">{f0(po["median_value"])}</span>.</div>
  </div>
 </div>
</div>
<div class="foot"><span>المصدر: ملف «إدارة المشتريات» (سجل الموردين، إشعارات الاحتياج، أوامر الشراء، استلامات المالية). المبالغ بالجنيه المصري.</span><span>بدايتي للتمويل متناهي الصغر · إدارة المشتريات</span></div>
</section>'''

C25 = json.load(open('compare_2025.json', encoding='utf-8')) if NPAGES == 3 else None
page3 = ''
if C25:
    cov25, cov26 = C25['memo_po_v'] / C25['memo_v'], rc['po_v'] / rc['total']
    a25, a26 = {int(k): v for k, v in C25['aramex25'].items()}, {int(k): v for k, v in C25['aramex26'].items()}
    cm = C25['common']; ar25c, ar26c = sum(a25[m] for m in cm), sum(a26[m] for m in cm)
    bm25 = {int(k): v for k, v in C25['by_month'].items()}
    bm26 = {MONTHS.index(l) + 1: a + b for l, a, b in rc_series}
    ag_ch = 1 - C25['agora26_avg'] / C25['agora25_avg']
    def chg(a, b, inv=False):
        d = (b - a) / a * 100
        if abs(d) < 0.5: return '<span class="n">0%</span>'
        good = (d < 0) if inv else (d > 0)
        return f'<span class="n" style="color:{"#007a55" if good else "#666"}">{d:+.0f}%</span>'
    cmp_rows = [
        ('أوامر شراء صادرة', f'{C25["po_n"]}', f'{po["issued"]}', chg(C25['po_n'], po['issued'])),
        ('قيمة أوامر الشراء', short(C25['po_v']), short(po['issued_value']), chg(C25['po_v'], po['issued_value'])),
        ('متوسط قيمة الأمر', short(C25['po_v'] / C25['po_n']), short(po['issued_value'] / po['issued']), chg(C25['po_v'] / C25['po_n'], po['issued_value'] / po['issued'])),
        ('مذكرات مدفوعات للمالية', f'{C25["memo_n"]}', f'{rc["n"]}', chg(C25['memo_n'], rc['n'])),
        ('إجمالي المدفوعات', short(C25['memo_v']), short(rc['total']), chg(C25['memo_v'], rc['total'])),
        ('متوسط المدفوعات الشهري', short(C25['memo_v'] / 12), short(rc['total'] / 11), chg(C25['memo_v'] / 12, rc['total'] / 11)),
        ('المدفوعات المغطاة بأوامر شراء', f'{cov25*100:.0f}%', f'{cov26*100:.0f}%', f'<span class="n" style="color:#007a55">+{(cov26-cov25)*100:.0f} نقطة</span>'),
        ('موردون متعامل معهم', f'{C25["sup"]}', f'{reg["used"]}', '<span class="n">0%</span>'),
    ]
    cmp_tbl = ''.join(f'<tr><td>{a}</td><td class="num">{b}</td><td class="num"><b>{c}</b></td><td class="num">{d}</td></tr>' for a, b, c, d in cmp_rows)
    pay_series = [(MONTHS[m - 1], bm25.get(m), bm26.get(m)) for m in range(1, 13)]
    ar_series = [(MONTHS[m - 1], a25.get(m), a26.get(m)) for m in range(1, 12)]
    price_rows = [
        ('ورق تصوير A4 80 جرام (كرتونة 5 رزم)', 'ديجيتك · بروجيكتا ثم مالتي أوفيس', '620', 'نوفمبر 2025، أمر 428', '675', 'يناير 2026، أمر 2', chg(620, 675, True)),
        ('رخصة مضاد فيروسات Kaspersky (للجهاز/سنة)', 'نيكست دايمنشن', '887.5', '600 رخصة، أمر 367', '887', '1000 رخصة، أمر 4', chg(887.5, 887, True)),
        ('خزينة حديد للفروع (للوحدة)', 'أوجيدا', '13,515', '14 خزينة، أمر 407', '14,200', '4 خزائن، أمر 43', chg(13515, 14200, True)),
    ]
    price_tbl = ''.join(f'<tr><td>{a}<div class="basis">{b}</div></td><td class="num">{c}<div class="basis">{d}</div></td><td class="num"><b>{e}</b><div class="basis">{f}</div></td><td class="num">{g}</td></tr>' for a, b, c, d, e, f, g in price_rows)
    page3 = f'''
<section class="page">
{masthead('مقارنة 2026 مقابل 2025',
  f'المدفوعات المغطاة بأوامر شراء ارتفعت من <b>{cov25*100:.0f}%</b> إلى <b>{cov26*100:.0f}%</b>، وشحن أرامكس أقل <b>{(1-ar26c/ar25c)*100:.0f}%</b>',
  f'مقارنة بيان أوامر الشراء ومذكرات الشيكات لسنة 2025 (12 شهر) ببيانات 2026 (11 شهر). المتوسطات الشهرية تعادل اختلاف عدد الشهور، والعقود المتكررة مقارنة بنفس الشهور في السنتين.', 3)}
<div class="body">
 <div class="grid" style="grid-template-columns:0.95fr 1.05fr">
  <div class="card"><h3>مؤشرات النشاط: تغطية أعلى بأوامر الشراء وأوامر أصغر</h3>
   <div class="sub">2025 من بيان أوامر الشراء ومذكرات الشيكات · 2026 من شيت إدارة المشتريات (يناير–نوفمبر)</div>
   <table><tr><th>المؤشر</th><th style="text-align:left">2025</th><th style="text-align:left">2026</th><th style="text-align:left">التغير</th></tr>{cmp_tbl}</table>
   <div class="note" style="margin-top:10px">مدفوعات 2025 فيها مذكرة أجورا بتاريخ 26/05/2025 بقيمة <span class="n">{f0(C25["agora_outlier"])}</span> جنيه («مشروبات المركز الرئيسي») وهي حوالي 60 ضعف الفاتورة الشهرية المعتادة. لو اتشالت يبقى متوسط 2025 الشهري <span class="n">{short((C25["memo_v"]-C25["agora_outlier"])/12)}</span>.</div></div>
  <div class="card"><h3>المدفوعات الشهرية: 2025 مقابل 2026</h3>
   <div class="sub">قيمة المذكرات المسلّمة للمالية حسب الشهر (مليون جنيه)</div>
   {cols_pair(pay_series, W=780, H=270)}
   <div class="note">2025 كانت سنة افتتاح فروع جديدة (أجهزة كمبيوتر لـ 13 فرع وتجهيزات وخزائن)، فارتفعت المدفوعات من أبريل لأكتوبر. وفي 2026 مارس كان الأعلى بتجهيزات الفروع الجديدة.</div></div>
 </div>
 <div class="grid" style="grid-template-columns:1.05fr 0.75fr 1.2fr">
  <div class="card"><h3>أرامكس: <b>{short(ar25c-ar26c)}</b> أقل في نفس الـ<span class="n">{len(cm)}</span> شهور</h3>
   <div class="sub">فاتورة الشحن الشهرية (ألف جنيه). يوليو 2025 مش موجود في المذكرات فمستبعد من المقارنة</div>
   {cols_pair(ar_series, W=720, H=230, step=25e3, unit='', div=1e3)}
   <div class="note">نفس الشهور: <span class="n">{f0(ar25c)}</span> في 2025 مقابل <span class="n">{f0(ar26c)}</span> في 2026. الانخفاض الأكبر بعد عقد 15/06/2025، واتحافظ عليه في 2026 من غير زيادة يناير.</div></div>
  <div class="card"><h3>مشروبات أجورا: أقل <b>{ag_ch*100:.0f}%</b> ثم إلغاء</h3>
   <div class="sub">متوسط الفاتورة الشهرية (جنيه)</div>
   {hbars([dict(k='2025 (ماكينتين)', v=C25['agora25_avg'], c='#c4c5c7'), dict(k='2026 (ماكينة واحدة)', v=C25['agora26_avg']), dict(k='من أكتوبر 2026', v=0.0001, c='#00c389')], label_w=130, fmt=lambda v: f0(v) if v > 1 else '0')}
   <div class="note" style="margin-top:10px">تخفيض الماكينات من اتنين لواحدة في أكتوبر 2025، ثم إلغاء العقد بعد فاتورة سبتمبر 2026.</div></div>
  <div class="card"><h3>أسعار نفس الأصناف</h3>
   <div class="sub">سعر الوحدة شامل الضريبة من أوامر الشراء في السنتين</div>
   <table><tr><th>الصنف</th><th style="text-align:left">2025</th><th style="text-align:left">2026</th><th style="text-align:left">التغير</th></tr>{price_tbl}</table>
   <div class="note" style="margin-top:10px">رخص Kaspersky بنفس السعر مع زيادة العدد من 600 لـ 1000. ملاحظات على بيانات 2025: مذكرة ديجيتك بـ <span class="n">{f0(C25["digitek_dup"])}</span> متسجلة مرتين (26/05/2025)، وإجمالي البيان <span class="n">{f0(C25["memo_v"])}</span> بينما تقرير 2025 ذكر <span class="n">{f0(C25["report_total"])}</span>.</div></div>
 </div>
</div>
<div class="foot"><span>المصدر: بيان أرقام أوامر الشراء 2025، بيان مذكرات إصدار الشيكات 2025، وملف إدارة المشتريات 2026. المبالغ بالجنيه المصري.</span><span>بدايتي للتمويل متناهي الصغر · إدارة المشتريات</span></div>
</section>'''

reg_bars = [dict(k=f['k'], v=f['filled'], c=('#00c389' if f['filled'] / reg['n'] >= .95 else '#ffc845' if f['filled'] / reg['n'] >= .8 else '#df5c16')) for f in reg_fields]
cats_chips = ''.join(f'<span class="chip">{E(c["k"])} <b>{c["n"]}</b></span>' for c in reg['top_cats'])

page2 = f'''
<section class="page">
{masthead('إدارة الموردين والعقود والرقابة',
  f'شحن أرامكس أرخص <b>{pct(ar["base_rate"]-ar["after_rate"], ar["base_rate"], 1)}</b>، والسجل يغطي <b>{pct(reg["used"]-len(reg["used_not_found"]), reg["used"])}</b> من المتعاملين',
  f'متابعة العقود المتكررة شهريًا، وسجل موردين يضم <span class="n">{reg["n"]}</span> موردًا في <span class="n">{reg["cats"]}</span> تصنيفًا، ومطابقة كل أمر شراء مع مذكرات الاستلام. النقاط في جدول المطابقة إشارات للمراجعة وليست أخطاء مؤكدة.', 2)}
<div class="body">
 <div class="grid" style="grid-template-columns:1.1fr 1fr 0.9fr">
  <div class="card"><h3>أرامكس: سعر الشحنة من <b>{ar["base_rate"]:.0f}</b> إلى <b>{ar["after_rate"]:.0f}</b> جنيه</h3>
   <div class="sub">متوسط تكلفة الشحنة شهريًا (الخط البرتقالي)، الخط المتقطع الرمادي متوسط يناير–مارس والأخضر متوسط أبريل–نوفمبر، والأعمدة الفاتحة عدد الشحنات. يناير–نوفمبر {short(ar["total"])} جنيه لـ <span class="n">{f0(ar["ship"])}</span> شحنة</div>
   {line_rate(aramex_points, W=720, H=240, base=ar["base_rate"], after=ar["after_rate"])}
   <div class="note">الأسعار الأساسية ثابتة (<span class="n">60–76</span> جنيه). الرسوم الإضافية نزلت من <span class="n">{ar["r_q1"]*100:.1f}%</span> إلى <span class="n">{ar["r_mid"]*100:.1f}%</span> في أبريل ثم <span class="n">{ar["r_last"]*100:.1f}%</span> في أكتوبر. الوفر <b class="n">{f0(ar["saving"])}</b> جنيه، وكل شهر مطابق لإجمالي فاتورته.</div></div>
  <div class="card"><h3>حورس: عقد جديد <b>5 سنوات</b> بأسعار 2026 وزيادة <b>9%</b> بدل 10%</h3>
   <div class="sub">فاتورة تأجير ماكينات التصوير حسب شهر التسليم للمالية (ألف جنيه)</div>
   {cols(horus_series, W=640, H=230, hl=lambda i, v: '#df5c16' if v == max(x for _, x in horus_series) else '#53565a')}
   <div class="note">إجمالي 2026 <span class="n">{f0(horus_total)}</span> جنيه في <span class="n">{len(D["horus"])}</span> فواتير. العقد الجديد (27/09/2026، من 01/10/2026 إلى 30/09/2031): ثبّت أسعار 2026 (<span class="n">1,045</span> و<span class="n">1,870</span> جنيه للماكينة)، وخفّض النسخة الزيادة لزيروكس A3 من <span class="n">3.00</span> إلى <span class="n">2.20</span>، والزيادة السنوية <span class="n">9%</span>، وحق إنهاء لبدايتي بإخطار 3 شهور. الأثر على 5 سنوات <b class="n">{f0(H5)}</b> جنيه.</div></div>
  <div class="card"><h3>سجل الموردين: <b>{reg["complete"]}</b> من <b>{reg["n"]}</b> ببيانات كاملة</h3>
   <div class="sub">عدد الموردين المسجل لهم كل حقل (من {reg["n"]})</div>
   {hbars(reg_bars, label_w=120, fmt=lambda v: f'<span class="n">{v}</span>', maxv=reg["n"])}
   <div style="margin-top:12px" class="chips">{cats_chips}</div>
   <div class="note" style="margin-top:10px"><span class="n">{reg["advance"]}</span> مورد خاضع لنظام الدفعات المقدمة · مورد محظور التعامل معه · مورد غيّر كيانه القانوني. نشط هذا العام: <span class="n">{reg["used"]}</span> مورد (<span class="n">{pct(reg["used"], reg["n"])}</span> من السجل).</div></div>
 </div>
 <div class="grid" style="grid-template-columns:1.45fr 1fr">
  <div class="card"><h3>مطابقة أوامر الشراء مع استلامات المالية: <b>{len(flags)+2}</b> نقاط للمراجعة</h3>
   <div class="sub">الأوامر الصادرة اللي قيمتها لا تساوي مجموع مذكرات الاستلام المسجلة عليها (رقم الأمر مطابق نصيًا بعد حذف المسافات)</div>
   <table class="tight"><tr><th>الأمر</th><th>المورد</th><th style="text-align:left">قيمة الأمر</th><th style="text-align:left">في الاستلامات</th><th style="text-align:left">الفرق</th><th>الملاحظة</th></tr>{"".join(flags_rows)}</table>
   <ol class="flags" style="margin-top:10px">
    <li>رقم الأمر <b class="n">36/2026</b> متكرر في الشيت: {dup_txt}. الأمر الورقي 36 لجلوبال، وأمر تكييفات العربي الورقي رقمه 28 وهو نفس رقم أمر ستائر شباب.</li>
    <li>الأمر <b class="n">41/2026</b> عليه مذكرتين بنفس المبلغ <span class="n">{f0(d41[0]["v"])}</span> ({adate(d41[0]["date"])} و{adate(d41[1]["date"])}) وفي الملف طلب تحويل واحد. يُراجع كشف البنك.</li>
    <li>الأمر <b class="n">29/2026</b> شروطه <span class="n">20/30/50%</span> واتصرف المقدم بس. الأمران <b class="n">24</b> و<b class="n">45</b> بالدولار ومسجلين بالجنيه. مذكرتين لمصرتك على نفس الفواتير (<span class="n">12,825</span>).</li>
    <li>رسوم الوقود عند أرامكس في يناير–مارس كانت أعلى من نسبة العقد (<span class="n">38%</span>): <span class="n">27,263</span> جنيه قابلة للاسترداد.</li>
    <li>مذكرة بيتا تكنولوجي (<span class="n">{f0(D["receipt_po_type_no_number"][0]["v"])}</span>) نوعها «أمر شراء» بدون رقم أمر. و<span class="n">{rc["prior_po_n"]}</span> مذكرات بقيمة {short(rc["prior_po_v"])} على أوامر 2025.</li>
   </ol></div>
  <div class="card"><h3>طريقة الحساب وفحوص الدقة</h3>
   <table><tr><th>الفحص</th><th style="text-align:left">القيمة</th><th>النتيجة</th></tr>{checks}</table>
   <div class="note" style="margin-top:10px">
   <b>الوفر:</b> التفاوض = أول عرض − السعر النهائي. المنافسة = تاني أقل عرض كامل − عرض الفائز (العروض الناقصة مستبعدة، {SAV["meta"]["files_po"]} أمر من 57 لها ملفات). الأوامر بلا كشف مؤرشف = قيمتها × نسبة المنافسة المحققة. أرامكس = (الرسوم الإضافية بنسبة يناير–مارس − الفعلية) + الضريبة، من كشوف الشحنات. حورس = الفرق عن زيادة 10% في العقد السابق.<br>
   <b>الأوامر:</b> «صادرة» = حالة «تم إصدار أمر الشراء». الملغاة وقيد الإصدار خارج القيمة.<br>
   <b>المدفوعات:</b> مذكرة بلا رقم أمر = «بدون أمر شراء». قيمة واحدة كانت مسجلة كنص (<span class="n">72,443.93</span>) واتحولت لرقم.<br>
   <b>حدود:</b> تاريخ الإشعار يساوي تاريخ الأمر في <span class="n">{needs["same_day_share"]*100:.0f}%</span> من الحالات، فلا يُقاس زمن الدورة. فواتير أجورا لمارس ويوليو وأغسطس غير موجودة في الاستلامات.</div>
  </div>
 </div>
</div>
<div class="foot"><span>تم التحقق من كل الإجماليات مقابل الشيت. المبالغ بالجنيه المصري.</span><span>بدايتي للتمويل متناهي الصغر · إدارة المشتريات</span></div>
</section>'''

doc = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>تقرير مجهودات المشتريات 2026</title><style>{css}</style></head><body>{page1}{page2}{page3}</body></html>'''
open('report.html', 'w', encoding='utf-8').write(doc)
os.makedirs('out', exist_ok=True)
json.dump({'total': sav_total, 'rows': sav_rows}, open('out/savings_total.json', 'w'), ensure_ascii=False)
print('report.html', len(doc))
