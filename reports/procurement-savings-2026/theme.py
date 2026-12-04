"""Shared Bedayti print theme + SVG chart helpers for the savings pack."""
import base64, html, json, math
E = html.escape
P = json.load(open('pack.json', encoding='utf-8'))
MONTHS = P['months']
def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()
def f0(v): return f'{math.floor(v + 0.5):,}'  # half-up, same as Excel and the dashboard
def short(v, unit=True):
    a = abs(v)
    if a >= 1e6:
        s = f'{v/1e6:,.2f}'.rstrip('0').rstrip('.')
        return f'<span class="n">{s}</span> مليون' if unit else s
    if a >= 1e3:
        return f'<span class="n">{math.floor(v/1e3 + 0.5):,}</span> ألف' if unit else f'{math.floor(v/1e3 + 0.5):,}'
    return f'<span class="n">{math.floor(v + 0.5):,}</span>'
def pc(a, b, d=1): return f'<span class="n">{100*a/b:.{d}f}%</span>'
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
.hb-sub{color:#6b6b6b;font-size:12px;margin-right:6px}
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
.basis{font-size:11.5px;color:#6b6b6b;line-height:17px}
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
.foot{padding:10px 40px 14px;font-size:11.5px;color:#6b6b6b;display:flex;justify-content:space-between;border-top:1px solid #eee;margin-top:14px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{background:var(--muted);border:1px solid #eee;padding:3px 9px;font-size:12.5px;color:var(--ink)}
.chip b{font-family:"Century Gothic",sans-serif;color:var(--orange)}
.note{font-size:12.5px;line-height:20px;color:var(--ink-b)}
.note b{color:var(--ink)}
ol.flags{margin:0;padding-right:18px;font-size:13px;line-height:21px;color:var(--ink)}
ol.flags li{margin-bottom:5px}
.tight td{font-size:12px;padding:3px 6px;white-space:nowrap;max-width:260px;overflow:hidden;text-overflow:ellipsis}.tight th{font-size:12px;padding:4px 6px;white-space:nowrap}
.sig{font-size:12px;color:#6b6b6b}
'''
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

css = (CSS.replace('GE300', b64('src/ge-300.woff2')).replace('GE500', b64('src/ge-500.woff2'))
       .replace('GE700', b64('src/ge-700.woff2')).replace('CG400', b64('src/cg-400.woff2'))
       .replace('CG700', b64('src/cg-700.woff2')).replace('EMB', b64('src/emblem-white.png')))
logo_w = 'data:image/svg+xml;base64,' + b64('src/logo-ar-vertical-white.svg')
logo_c = 'data:image/svg+xml;base64,' + b64('src/logo-ar-vertical.svg')
strip = '<div class="strip"><i style="background:#df5c16"></i><i style="background:#ffc845"></i><i style="background:#00c389"></i><i style="background:#53565a"></i></div>'
