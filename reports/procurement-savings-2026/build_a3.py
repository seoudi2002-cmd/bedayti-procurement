"""A3 landscape print dashboard of 2026 procurement savings (5 pages). Reads pack.json via theme."""
from theme import *
import ext

L = {l['id']: l for l in P['lines']}
T = P['total']
NP = 7
G = '#007a55'

def stack(series, W=700, H=230, colors=('#df5c16', '#53565a'), names=('أ', 'ب'), step=50e3, div=1e3, unit='ألف', labels=True):
    pad_l, pad_r, pad_t, pad_b = 44, 10, 24, 30
    n = len(series)
    maxv = max(a + b for _, a, b in series)
    top = (int(maxv / step) + 1) * step
    cw = (W - pad_l - pad_r) / n; bw = cw * 0.58
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" class="chart" role="img">']
    for k in range(0, int(top / step) + 1):
        y = pad_t + (H - pad_t - pad_b) * (1 - k * step / top)
        o.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{y:.1f}" y2="{y:.1f}" stroke="#eee"/>')
        o.append(f'<text x="{pad_l-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{k*step/div:.0f}</text>')
    o.append(f'<text x="{pad_l-6}" y="{pad_t-10}" class="ax" text-anchor="end">{unit}</text>')
    for i, (lab, a, b) in enumerate(series):
        x = W - pad_r - cw * (i + 0.5) - bw / 2
        ha = (H - pad_t - pad_b) * a / top; hb = (H - pad_t - pad_b) * b / top; y0 = H - pad_b
        o.append(f'<rect x="{x:.1f}" y="{y0-ha:.1f}" width="{bw:.1f}" height="{ha:.1f}" fill="{colors[0]}"/>')
        o.append(f'<rect x="{x:.1f}" y="{y0-ha-hb:.1f}" width="{bw:.1f}" height="{hb:.1f}" fill="{colors[1]}"/>')
        if labels and a + b > 0:
            o.append(f'<text x="{x+bw/2:.1f}" y="{y0-ha-hb-6:.1f}" class="vl" text-anchor="middle">{(a+b)/div:,.0f}</text>')
        o.append(f'<text x="{x+bw/2:.1f}" y="{H-10}" class="ax" text-anchor="middle">{lab}</text>')
    o.append('</svg>')
    leg = ''.join(f'<span class="lg"><i style="background:{c}"></i>{n_}</span>' for c, n_ in zip(colors, names))
    return '<div class="legend">' + leg + '</div>' + ''.join(o)

def masthead(kicker, title, lede, pg):
    return f'''<header class="mast"><img class="logo" src="{logo_w}" alt="بدايتي للتمويل متناهي الصغر">
<div class="t"><div class="kick">{kicker}</div><h1>{title}</h1><p>{lede}</p></div>
<div class="meta"><b>إدارة المشتريات</b>الفترة: يناير – نوفمبر <span class="n">2026</span><br>صفحة <span class="n">{pg}</span> من <span class="n">{NP}</span></div></header>{strip}'''

def foot(txt=''):
    return f'<div class="foot"><span>بدايتي للتمويل متناهي الصغر · إدارة المشتريات · تقرير الوفر 2026 · البيانات حتى 30/11/2026</span><span>{txt}</span></div>'

def kpis(items):
    return '<div class="kpis">' + ''.join(f'<div class="kpi{" hl" if h else ""}"><div class="kpi-l">{a}</div><div class="kpi-v">{b}</div><div class="kpi-s">{c}</div></div>' for a, b, c, h in items) + '</div>'

N = lambda v: f'<span class="n">{f0(v)}</span>'

TOPL = max(P['lines'], key=lambda l: l['v'])
TOPN = {'comp': 'المنافسة بين العروض', 'list': 'خصم سعر القائمة في عرض المورد'}.get(TOPL['id'], TOPL['k'])
SU = P['sus']
# ======================================================== page 1: summary
line_items = [dict(k=l['k'], v=l['v'], c='#df5c16' if l['grp'] == 'po' else '#53565a') for l in sorted(P['lines'], key=lambda l: -l['v'])]
mon = [(MONTHS[m['m'] - 1], m['po'], m['ct']) for m in P['monthly']]
top6 = P['po_rows'][:5]
top6_rows = ''.join(f'<tr><td class="num">{p["po"]}</td><td>{E(p["sup"])}<div class="basis">{E(p["desc"][:70])}</div></td><td class="num">{f0(p["v"])}</td><td class="num"><b>{f0(p["sav"])}</b></td></tr>' for p in top6)
_mx = max(P['monthly'], key=lambda m: m['po'] + m['ct'])
_tp = max((p for p in P['po_rows'] if p['m'] == _mx['m']), key=lambda p: p['sav'])
_why = {'52/2026': 'خصم كميات حلوى المولد (سدرة)', '21/2026': 'خصم كميات كحك العيد (بسكو)', '4/2026': 'تجديد رخص Kaspersky'}.get(_tp['po'], f'أمر {_tp["po"]} ({_tp["sup"]})')
TOPM = (P['months'][_mx['m'] - 1], _why)
gp, gc = P['g_po'], P['g_ct']
page1 = f'''
<section class="page">
{masthead('تقرير وفر إدارة المشتريات · 2026',
  f'وفّرنا <b>{f0(T)}</b> جنيه في 2026، تعادل <b>{pc(T, P["spend"])}</b> من المدفوعات المُدارة',
  f'<b style="color:#ffc845">كل 100 جنيه عدّت على المشتريات وفّرت <span class="n">{T / P["spend"] * 100:.1f}</span> جنيه.</b> الوفر تحقق من مصدرين: المنافسة والخصومات والتفاوض على <span class="n">{P["po_sav_n"]}</span> أمر شراء ({short(gp)} جنيه، <span class="n">{pc(gp, P["po_value"])}</span> من قيمة الأوامر الصادرة)، وعقود الخدمات مع أرامكس وحورس وأجورا ({short(gc)} جنيه، منها {short(L["horus_own"]["v"])} تكلفة تجنبها عقد حورس مقابل شراء الماكينات وتشغيلها ذاتيًا).', 1)}
<div class="body">
 {kpis([('إجمالي الوفر 2026', N(T) + ' <small>جنيه</small>', f'<span class="n">{pc(T, P["spend"])}</span> من {short(P["spend"])} جنيه مدفوعات مُدارة<br>منها <span class="n">{f0(SU["est"])}</span> {E(SU["est_lbl"])} (<span class="n">{SU["est_sh"]*100:.1f}%</span>)', True),
        ('وفر أوامر الشراء', N(gp), f'<span class="n">{pc(gp, P["po_value"])}</span> من قيمة الأوامر الصادرة', False),
        ('وفر العقود والخدمات', N(gc), 'أرامكس · حورس · أجورا', False),
        ('نسبة وفر المنافسة', f'<span class="n">{P["rate"]*100:.2f}%</span>', f'<span class="n">{L["comp"]["n"]}</span> أمر بكشوف مقارنة معتمدة', False),
        ('أوامر حققت وفرًا', f'<span class="n">{P["po_sav_n"]}</span> <small>من</small> <span class="n">{P["po_n"]}</span>', f'بقيمة {short(P["po_sav_v"])} جنيه', False),
        ('أثر عقد حورس الممتد', short(P['horus']['five']), 'على 5 سنوات حتى 30/09/2031', False)])}
 <div class="grid" style="grid-template-columns:1.25fr 0.75fr">
  <div class="card"><h3>{TOPN} أكبر مصدر للوفر بـ <b>{f0(TOPL["v"])}</b> جنيه ({pc(TOPL["v"], T, 0)})</h3>
   <div class="sub">الوفر حسب البند (جنيه) · البرتقالي أوامر شراء، الرمادي عقود وخدمات</div>
   {hbars(line_items, label_w=330, fmt=lambda v: f'<span class="n">{f0(v)}</span>', sub=lambda i: f'<span class="n">{pc(i["v"], T, 1)}</span>')}
   <div class="sav-total"><span>إجمالي الوفر 2026</span><span class="n">{f0(T)}</span></div></div>
  <div class="card"><h3>أوامر الشراء <b>{pc(gp, T, 0)}</b> من الوفر، والعقود <b>{pc(gc, T, 0)}</b></h3>
   <div class="sub">توزيع الوفر على المصدرين</div>
   <div class="split" style="justify-content:center;gap:26px;margin:6px 0 10px">{donut([dict(v=gp, c='#df5c16'), dict(v=gc, c='#53565a')], size=170, stroke=32)}
    <div class="dl"><div><i style="background:#df5c16"></i>أوامر الشراء</div><div class="big" style="font-size:30px"><span class="n">{f0(gp)}</span></div>
    <div style="margin-top:10px"><i style="background:#53565a"></i>العقود والخدمات</div><div class="big" style="font-size:30px"><span class="n">{f0(gc)}</span></div></div></div>
   <div class="note">وفر أوامر الشراء محسوب على <span class="n">{P["po_sav_n"]}</span> أمر من أصل <span class="n">{P["po_n"]}</span> (<span class="n">{pc(P["po_sav_v"], P["po_value"], 0)}</span> من قيمة الأوامر). وفر العقود محسوب من فواتير أرامكس الشهرية وعقد حورس الجديد وإنهاء عقد أجورا.</div></div>
 </div>
 <div class="grid" style="grid-template-columns:1.1fr 0.9fr">
  <div class="card"><h3>{TOPM[0]} الأعلى وفرًا بـ <b>{short(max(a+b for _,a,b in mon))}</b> جنيه بفضل {TOPM[1]}</h3>
   <div class="sub">الوفر الشهري (ألف جنيه) · أوامر الشراء بتاريخ الأمر، والعقود بشهر الخدمة</div>
   {stack(mon, W=760, H=215, names=('أوامر الشراء', 'العقود والخدمات'), step=50e3)}</div>
  <div class="card"><h3>أكبر 5 أوامر وفرًا = <b>{f0(sum(p["sav"] for p in top6))}</b> جنيه</h3>
   <div class="sub">رقم الأمر · المورد الفائز · قيمة الأمر · الوفر (جنيه)</div>
   <table><tr><th>الأمر</th><th>المورد والطلب</th><th>قيمة الأمر</th><th>الوفر</th></tr>{top6_rows}</table></div>
 </div>
</div>
{foot('كل رقم في التقرير مطابق لشيت إدارة المشتريات 2026 وملفات المعاملات')}
</section>'''

# ======================================================== page 2: purchase orders
comp_rows = [p for p in P['po_rows'] if p['kind'] == 'comp']
rate_rows = [p for p in P['po_rows'] if p['kind'] == 'rate']
og = [p for p in P['po_rows'] if p['kind'] == 'nego'][0]
bis = next(p for p in P['po_rows'] if p['po'] == '21/2026')
sid = next((p for p in P['po_rows'] if p['po'] == '52/2026' and p['kind'] == 'list'), None)
LISTN = 'كحك بسكو وحلوى المولد (سدرة)' if sid else 'كحك بسكو'
kas = next(p for p in P['po_rows'] if p['po'] == '4/2026')
SN = lambda k: 'هدايا المواسم' if k.startswith('أخرى') else k
cat_items = [dict(k=c['k'], v=c['sav'], n=c['n']) for c in P['by_cat']]
sup_items = [dict(k=s['k'][:34], v=s['sav'], n=s['n']) for s in P['by_sup'][:10]]
top12 = comp_rows[:5]
t12 = ''.join(f'<tr><td class="num">{p["po"]}</td><td>{E(p["sup"][:30])}</td><td class="num">{f0(p["win_v"])}</td><td>{E(str(p["alt"])[:26])}</td><td class="num">{f0(p["alt_v"])}</td><td class="num"><b>{f0(p["sav"])}</b></td><td class="num">{pc(p["sav"], p["alt_v"], 1)}</td><td class="num">{p["n"]}</td></tr>' for p in top12)
page2 = f'''
<section class="page">
{masthead('وفر أوامر الشراء',
  f'أوامر الشراء وفّرت <b>{f0(gp)}</b> جنيه في 2026',
  f'كل أمر من الـ<span class="n">{L["comp"]["n"]}</span> له كشف مقارنة معتمد من لجنة المشتريات، والوفر هو الفرق بين متوسط العروض المنافسة والعرض المعتمد (نسبة <span class="n">{P["rate"]*100:.2f}%</span>). بعد المطابقة الكاملة مع فولدر المعاملات تبقّى {"أمر واحد بلا ملف وفره مقدّر" if L["rate"]["n"] == 1 else f'<span class="n">{L["rate"]["n"]}</span> أوامر بلا ملف وفرها مقدّر'} بنفس النسبة (<span class="n">{f0(L["rate"]["v"])}</span> جنيه). وأضاف خصم سعر القائمة في عرض المورد لـ{LISTN} <span class="n">{f0(L["list"]["v"])}</span> جنيه، والتفاوض مع أوجيدا <span class="n">{f0(og["sav"])}</span> جنيه.', 2)}
<div class="body">
 {kpis([('وفر أوامر الشراء', N(gp), f'<span class="n">{pc(gp, P["po_value"])}</span> من {short(P["po_value"])} جنيه أوامر صادرة', True),
        ('المنافسة بين العروض', N(L['comp']['v']), f'<span class="n">{L["comp"]["n"]}</span> أمر · نسبة <span class="n">{P["rate"]*100:.2f}%</span>', False),
        ('وفر مقدّر (متوسط نسبة المنافسة)', N(L['rate']['v']), ('أمر واحد بلا ملف' if L["rate"]["n"] == 1 else f'<span class="n">{L["rate"]["n"]}</span> أوامر بلا ملف') + f' بقيمة {short(sum(p["v"] for p in rate_rows))}', False),
        ('خصم سعر القائمة', N(L['list']['v']), LISTN, False),
        ('التفاوض المباشر', N(og['sav']), f'خزائن أوجيدا · خصم {pc(og["sav"], og["first"])}', False),
        ('أكبر وفر منافسة', N(kas['sav']), f'أمر {kas["po"]} · رخص Kaspersky', False)])}
 <div class="grid" style="grid-template-columns:0.9fr 1fr 0.8fr">
  <div class="card"><h3>{E(SN(cat_items[0]["k"]))} و{E(SN(cat_items[1]["k"]))} <b>{pc(cat_items[0]["v"]+cat_items[1]["v"], gp, 0)}</b> من وفر الأوامر</h3>
   <div class="sub">وفر أوامر الشراء حسب البند (جنيه) · عدد الأوامر</div>
   {hbars(cat_items, label_w=150, fmt=lambda v: f'<span class="n">{f0(v)}</span>', sub=lambda i: f'<span class="n">{i["n"]}</span> أمر')}</div>
  <div class="card"><h3>نيكست دايمنشن أكبر مورد في الوفر بـ <b>{f0(P["by_sup"][0]["sav"])}</b> جنيه</h3>
   <div class="sub">أعلى 10 موردين في وفر أوامر الشراء (جنيه)</div>
   {hbars(sup_items, label_w=230, fmt=lambda v: f'<span class="n">{f0(v)}</span>')}</div>
  <div class="card"><h3>التفاوض مع أوجيدا خفّض الصفقة <b>{pc(og["sav"], og["first"])}</b></h3>
   <div class="sub">أمر {og["po"]} · {E(og["desc"][:60])}</div>
   <table><tr><td>أول عرض من المورد</td><td class="num">{f0(og["first"])}</td></tr><tr><td>المدفوع فعليًا (الخزينة الفندقية مجانًا)</td><td class="num">{f0(og["win_v"])}</td></tr>
   <tr><td><b>الوفر</b></td><td class="num"><b style="color:{G}">{f0(og["sav"])}</b></td></tr></table>
   {(f'<h3 style="margin-top:14px">حلوى المولد (سدرة): خصم <b>{pc(sid["sav"], sid["alt_v"], 0)}</b> من سعر العرض</h3><table><tr><td>سعر العبوة في عرض المورد ({sid["alt_v"]/2000:,.0f} × 2,000)</td><td class="num">{f0(sid["alt_v"])}</td></tr><tr><td>السعر المعتمد ({sid["win_v"]/2000:,.0f} للعلبة)</td><td class="num">{f0(sid["win_v"])}</td></tr><tr><td><b>الوفر</b></td><td class="num"><b style="color:{G}">{f0(sid["sav"])}</b></td></tr></table>') if sid else ''}
   <h3 style="margin-top:14px">كحك بسكو: خصم <b>23%</b> من سعر القائمة</h3>
   <table><tr><td>سعر القائمة (590 × 2,200 علبة)</td><td class="num">{f0(bis["alt_v"])}</td></tr><tr><td>السعر المعتمد (454.30 للعلبة)</td><td class="num">{f0(bis["win_v"])}</td></tr>
   <tr><td><b>الوفر</b></td><td class="num"><b style="color:{G}">{f0(bis["sav"])}</b></td></tr></table>
</div>
 </div>
 <div class="card"><h3>أعلى 5 أوامر في وفر المنافسة = <b>{f0(sum(p["sav"] for p in top12))}</b> جنيه</h3>
  <div class="sub">العرض المعتمد مقابل متوسط العروض المنافسة في كشف المقارنة (جنيه)</div>
  <table class="tight"><tr><th>الأمر</th><th>المورد الفائز</th><th>العرض المعتمد</th><th>العروض المنافسة</th><th>متوسطها</th><th>الوفر</th><th>النسبة</th><th>العروض</th></tr>{t12}</table></div>
</div>
{foot('النسبة = الوفر ÷ متوسط العروض المنافسة · العروض الأقل من المعتمد (ناقصة) والأعلى منه بأكتر من مرة ونص مستبعدة من المتوسط')}
</section>'''

# ======================================================== page 3: full register
rows = P['po_rows']
KIND = {'comp': 'منافسة', 'rate': 'مقدّر', 'list': 'خصم القائمة', 'nego': 'تفاوض', 'direct': 'أمر مباشر'}
def reg_tbl(rs, start):
    return '<table class="tight reg"><tr><th>#</th><th>الأمر</th><th>المورد</th><th>البند</th><th>قيمة الأمر</th><th>الطريقة</th><th>الوفر</th></tr>' + ''.join(
        f'<tr><td class="num">{start+i}</td><td class="num">{p["po"]}</td><td>{E(p["sup"][:28])}</td><td>{E(p["cat"])}</td><td class="num">{f0(p["v"])}</td><td>{KIND[p["kind"]]}</td><td class="num"><b>{f0(p["sav"])}</b></td></tr>' for i, p in enumerate(rs)) + '</table>'
h = (len(rows) + 1) // 2
page3 = f'''
<section class="page">
{masthead('سجل وفر أوامر الشراء',
  f'<b>{P["po_sav_n"]}</b> أمر شراء حققت <b>{f0(gp)}</b> جنيه وفرًا',
  f'السجل الكامل مرتب من الأعلى وفرًا. قيمة الأوامر {short(P["po_value"])} جنيه، منها {short(P["po_sav_v"])} جنيه في الأوامر الموضحة. التفاصيل بالعروض المنافسة في ملف Excel المرفق.', 3)}
<div class="body">
 <div class="grid" style="grid-template-columns:1fr 1fr">
  <div class="card">{reg_tbl(rows[:h], 1)}</div>
  <div class="card">{reg_tbl(rows[h:], h + 1)}
   <div class="sav-total"><span>الإجمالي · {P["po_sav_n"]} أمر · قيمة {f0(P["po_sav_v"])}</span><span class="n">{f0(gp)}</span></div></div>
 </div>
 <div class="note" style="margin-top:8px;border-right:4px solid #007a55;padding:6px 12px;background:#f3fcf8"><b>حسب لائحة المشتريات والأعمال (نوفمبر 2024):</b> <span class="n">{P["reg"]["q3_n"]}</span> أمر بثلاث عروض أو أكتر وفّرت <b class="n">{f0(P["reg"]["q3_sav"])}</b> جنيه (<span class="n">{P["reg"]["q3_sav"]/T*100:.0f}%</span> من الوفر) · <span class="n">{P["reg"]["big_n"]}</span> أمر فوق 100 ألف (<span class="n">{P["reg"]["big_sh"]*100:.0f}%</span> من القيمة) خاضعة لاعتماد الرئيس التنفيذي (مادة 9).</div>
</div>
{foot('منافسة = متوسط العروض المنافسة − العرض المعتمد · خصم القائمة = سعر القائمة في عرض المورد − المعتمد · مقدّر = قيمة الأمر × ' + f'<span class="n">{P["rate"]*100:.2f}%</span>' + ' · تفاوض = أول عرض − السعر النهائي')}
</section>'''

# ======================================================== page 4: contracts
AR = P['aramex']
ar_series = [(MONTHS[a['m'] - 1], a['inc'], a['sur']) for a in AR]
ar_rows = ''.join(f'<tr><td>{MONTHS[a["m"]-1]}</td><td class="num">{a["ship"]}</td><td class="num">{f0(a["tot"])}</td><td class="num">{a["ratio"]*100:.1f}%</td><td class="num">{f0(a["inc"])}</td><td class="num">{f0(a["sur"])}</td><td class="num"><b>{f0(a["inc"]+a["sur"])}</b></td></tr>' for a in AR)
ar_tot = L['ar_inc']['v'] + L['ar_sur']['v']
HO, AG = P['horus'], P['agora']
ag_series = [(MONTHS[a['svc'] - 1], a['v']) for a in AG['inv'] if a['svc']]
page4 = f'''
<section class="page">
{masthead('وفر العقود والخدمات المتكررة',
  f'عقود الخدمات وفّرت <b>{f0(gc)}</b> جنيه، منها <b>{f0(ar_tot)}</b> من أرامكس',
  f'ثبّتنا أسعار أرامكس الأساسية طوال 2026 وخفّضنا الرسوم الإضافية من <span class="n">{P["r_q1"]*100:.1f}%</span> إلى <span class="n">{P["r_last"]*100:.1f}%</span>، وجددنا عقد ماكينات التصوير مع حورس لخمس سنوات بأسعار 2026، وأنهينا عقد ماكينة المشروبات مع أجورا.', 4)}
<div class="body">
 {kpis([('وفر العقود والخدمات', N(gc), 'يناير – نوفمبر 2026', True),
        ('تثبيت أسعار أرامكس', N(L['ar_inc']['v']), '10% زيادة سنوية لم تُطبق', False),
        ('خفض رسوم أرامكس', N(L['ar_sur']['v']), f'على <span class="n">{sum(a["ship"] for a in AR if a["m"]>=4):,}</span> شحنة (أبريل–نوفمبر)', False),
        ('متوسط تكلفة الشحنة', f'<span class="n">{P["ar_per_q1"]:.0f}</span> ← <span class="n">{P["ar_per_after"]:.0f}</span>', 'جنيه · يناير–مارس ← أبريل–نوفمبر', False),
        ('عقد حورس الجديد', N(HO['oct_dec']), f'2026 · و{short(HO["year"])} في السنة', False),
        ('إنهاء عقد أجورا', N(AG['saved']), f'2026 · و{short(AG["year"])} في السنة', False)])}
 <div class="grid" style="grid-template-columns:1.2fr 0.8fr">
  <div class="card"><h3>أرامكس: <b>{f0(ar_tot)}</b> جنيه وفر على <span class="n">{P["ar_ship"]:,}</span> شحنة</h3>
   <div class="sub">الوفر الشهري (ألف جنيه) · تثبيت الأسعار الأساسية + خفض الرسوم الإضافية من أبريل</div>
   {stack(ar_series, W=820, H=215, colors=('#53565a', '#df5c16'), names=('تثبيت الأسعار الأساسية (10%)', 'خفض الرسوم الإضافية'), step=5e3)}
   <table class="tight" style="margin-top:6px"><tr><th>الشهر</th><th>الشحنات</th><th>الفاتورة</th><th>الرسوم الإضافية</th><th>تثبيت الأسعار</th><th>خفض الرسوم</th><th>الوفر</th></tr>{ar_rows}
   <tr><td><b>الإجمالي</b></td><td class="num"><b>{P["ar_ship"]:,}</b></td><td class="num"><b>{f0(P["ar_total"])}</b></td><td></td><td class="num"><b>{f0(L["ar_inc"]["v"])}</b></td><td class="num"><b>{f0(L["ar_sur"]["v"])}</b></td><td class="num"><b>{f0(ar_tot)}</b></td></tr></table></div>
  <div style="display:flex;flex-direction:column;gap:16px">
   <div class="card"><h3>حورس: عقد 5 سنوات بأثر <b>{short(HO["five"])}</b> جنيه</h3>
    <div class="sub">عقد موقّع 27/09/2026 · من 01/10/2026 إلى 30/09/2031</div>
    <table><tr><td>وفر 2026 (أكتوبر ونوفمبر)</td><td class="num"><b style="color:{G}">{f0(HO["oct_dec"])}</b></td></tr>
    <tr><td>الوفر في السنة الأولى</td><td class="num">{f0(HO["year"])}</td></tr>
    <tr><td>الأثر على 5 سنوات</td><td class="num"><b>{f0(HO["five"])}</b></td></tr></table>
    <ul class="ul">
     <li>تثبيت أسعار 2026: <span class="n">1,045</span> و<span class="n">1,870</span> جنيه للماكينة شهريًا.</li>
     <li>النسخة الزيادة لزيروكس A3 من <span class="n">3.00</span> إلى <span class="n">2.20</span> جنيه.</li>
     <li>زيادة سنوية <span class="n">9%</span> بدل <span class="n">10%</span>، وحق إنهاء لبدايتي بإخطار 3 شهور.</li></ul></div>
   <div class="card"><h3>أجورا: إنهاء العقد يوفر <b>{short(AG["year"])}</b> جنيه في السنة</h3>
    <div class="sub">فواتير ماكينة المشروبات 2026 حسب شهر الخدمة (ألف جنيه) · آخر فاتورة عن سبتمبر</div>
    {cols(ag_series, W=520, H=150, fmtv=lambda v: f'{v/1e3:.0f}', hl=lambda i, v: '#53565a')}
    <div class="note">متوسط الفاتورة <span class="n">{f0(AG["avg"])}</span> جنيه شهريًا × شهري أكتوبر ونوفمبر = <b class="n">{f0(AG["saved"])}</b> جنيه في 2026.</div></div>
  </div>
 </div>
</div>
{foot('أرامكس من 11 تقرير شحن شهري مطابق لفواتيره · حورس من العقد الموقّع · أجورا من فواتير 2026')}
</section>'''

# ======================================================== page 5: 2025 comparison + method
X = P['cmp25']
ar_pair = [(MONTHS[a['m'] - 1], a['y25'], a['y26'] if a['y25'] else None) for a in X['aramex_by_m'] if a['y25']]
rec_year = HO['year'] + AG['year']
def cum_svg(W=900, H=175):
    pts = [(MONTHS[m['m'] - 1], m['cum']) for m in P['monthly']]
    pad_l, pad_r, pad_t, pad_b = 44, 20, 26, 30; top = max(1e6, -(-P['total'] // 2e5) * 2e5); n = len(pts); cw = (W - pad_l - pad_r) / n
    X_ = lambda i: W - pad_r - cw * (i + 0.5); Y_ = lambda v: pad_t + (H - pad_t - pad_b) * (1 - v / top)
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" class="chart" role="img" aria-label="الوفر التراكمي">']
    for k in range(0, int(top / 1e5) + 1, 4 if top > 1.2e6 else 2):
        v = k * 1e5; o.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{Y_(v):.1f}" y2="{Y_(v):.1f}" stroke="#eee"/><text x="{pad_l-6}" y="{Y_(v)+4:.1f}" class="ax" text-anchor="end">{v/1e3:.0f}</text>')
    area = f'M{X_(0):.1f},{Y_(0):.1f} ' + ' '.join(f'L{X_(i):.1f},{Y_(v):.1f}' for i, (_, v) in enumerate(pts)) + f' L{X_(n-1):.1f},{Y_(0):.1f} Z'
    o.append(f'<path d="{area}" fill="#df5c16" opacity=".12"/>')
    o.append('<path d="' + ' '.join(f'{"M" if i == 0 else "L"}{X_(i):.1f},{Y_(v):.1f}' for i, (_, v) in enumerate(pts)) + '" fill="none" stroke="#df5c16" stroke-width="3"/>')
    for i, (lab, v) in enumerate(pts):
        o.append(f'<circle cx="{X_(i):.1f}" cy="{Y_(v):.1f}" r="4" fill="#fff" stroke="#df5c16" stroke-width="2.5"/><text x="{X_(i):.1f}" y="{Y_(v)-10:.1f}" class="vl" text-anchor="middle">{v/1e3:,.0f}</text><text x="{X_(i):.1f}" y="{H-10}" class="ax" text-anchor="middle">{lab}</text>')
    return ''.join(o) + '</svg>'
cum_chart = cum_svg(W=660)
meth = ''.join(f'<tr><td><b>{E(l["k"])}</b></td><td class="num">{f0(l["v"])}</td><td>{E(l["how"])}<div class="basis">المصدر: {E(l["proof"])}</div></td></tr>' for l in P['lines'])
page5 = f'''
<section class="page">
{masthead('2026 مقابل 2025 · طريقة الاحتساب',
  f'شحن أرامكس أقل <b><span class="n">{(1-X["aramex26"]/X["aramex25"])*100:.0f}%</span></b> من 2025، والمدفوعات بأوامر شراء <b><span class="n">{X["cov26"]*100:.0f}%</span></b>',
  f'المقارنة بنفس الشهور في السنتين للعقود المتكررة. الأرقام من بيان أوامر الشراء ومذكرات الشيكات لسنة 2025 وشيت إدارة المشتريات 2026.', 5)}
<div class="body">
 {ext.kpi_strip()}
 <div class="grid" style="grid-template-columns:1fr 1fr">
  <div class="card"><h3>أرامكس أقل بـ <b>{short(X["aramex25"]-X["aramex26"])}</b> جنيه عن نفس شهور 2025</h3>
   <div class="sub">فواتير أرامكس الشهرية (ألف جنيه) · 2025 رمادي، 2026 برتقالي · الشهور المشتركة</div>
   {cols_pair(ar_pair, W=740, H=235, step=20e3, unit='', div=1e3)}</div>
  <div class="card"><h3>طريقة احتساب كل بند</h3>
   <div class="sub">البند · الوفر (جنيه) · الطريقة والمصدر</div>
   <table class="tight meth"><tr><th>البند</th><th>الوفر</th><th>الطريقة</th></tr>{meth}
   <tr><td><b>الإجمالي</b></td><td class="num"><b>{f0(T)}</b></td><td></td></tr></table></div>
 </div>
 <div class="grid" style="grid-template-columns:0.9fr 0.55fr 0.75fr">
  <div class="card"><h3>الوفر التراكمي وصل <b>{f0(T)}</b> جنيه بنهاية نوفمبر</h3>
   <div class="sub">الوفر المتراكم شهريًا (ألف جنيه)</div>
   {cum_chart}</div>
  <div class="card"><h3>العقود تضيف <b>{short(rec_year)}</b> جنيه كل سنة</h3>
   <div class="sub">وفر سنوي متكرر من عقود موقّعة أو منتهية</div>
   <table><tr><td>عقد حورس الجديد (تثبيت أسعار 2026)</td><td class="num">{f0(HO["year"])}</td></tr>
   <tr><td>إنهاء عقد أجورا</td><td class="num">{f0(AG["year"])}</td></tr>
   <tr><td><b>الإجمالي في السنة</b></td><td class="num"><b style="color:#007a55">{f0(rec_year)}</b></td></tr></table>
   <div class="note" style="margin-top:8px">ويستمر أثر عقد حورس حتى 30/09/2031 بإجمالي <b class="n">{f0(HO["five"])}</b> جنيه.</div></div>
  <div class="card"><h3>الخطوات القادمة 2027</h3>
   <ol class="flags" style="font-size:11.5px;line-height:16px;margin-top:4px">{''.join(f'<li><b>{E(n["t"])}</b>: {E(n["d"])}</li>' for n in P["next"])}</ol></div>
 </div>
</div>
{foot('بدايتي للتمويل متناهي الصغر')}
</section>'''

EXTRA = '''
.kpi.hl{border-top-color:var(--green);background:#f3fcf8}.kpi:nth-child(3){border-top-color:var(--orange);background:#fff}
.kpi-v small{font-size:15px;color:var(--ink-b);font-weight:500}
.meth td{white-space:normal;max-width:none;font-size:11px;line-height:14px;padding:2px 6px}.meth .basis{font-size:10.5px;line-height:14px}
ul.ul{margin:8px 0 0;padding-right:18px;font-size:13px;line-height:21px;color:var(--ink)}
.hb-l{white-space:nowrap}
.mast,.strip,.foot{flex:none}.body{min-height:0;gap:12px;padding-top:16px}.kpi{padding:10px 14px}.kpi-v{line-height:38px}.card{padding:12px 16px}.foot{margin-top:8px}
.n,.num{unicode-bidi:isolate;direction:ltr;display:inline-block}td.num{display:table-cell}table:has(th) td.num{text-align:right}
.reg td{padding:5px 6px;font-size:13.5px;line-height:19px}.reg th{font-size:13px}
'''
page6 = f'''
<section class="page">
{masthead('استدامة الوفر وأولويات 2027',
  f'تحليل SWOT · <b><span class="n">{int(SU["docc_sh"]*1000)/10:.1f}%</span></b> من الوفر بمستند أو حساب معلن',
  ext.SUS_INTRO, 6)}
<div class="body">
 <div class="grid" style="grid-template-columns:1.15fr 0.85fr;align-items:start">{ext.swot_grid(full=False)}<div style="display:flex;flex-direction:column;gap:10px">{ext.basis_table()}<div class="xmn" style="grid-template-columns:1fr">{''.join(f'<div class="xmi"><b>{E(m["h"])}</b><p>{E(m["t"])}</p></div>' for m in P['method_notes'])}</div></div></div>
 <div class="xfoot">{ext.SWOT_FOOT}</div>
</div>
{foot('الفئات غير متداخلة ومجموعها = الإجمالي')}
</section>'''
page7 = f'''
<section class="page">
{masthead('أولويات المشتريات 2027',
  'أولويتان تدمجان الخطوات الأربع: <b>وفر بمستندات مباشرة</b> و<b>حماية وفر العقود</b>',
  ext.PRIO_INTRO, 7)}
<div class="body">
 {ext.tows_row()}
 <div class="grid" style="grid-template-columns:1fr 1fr;align-items:start">{ext.prio_blocks()}</div>
 {ext.prio_foot(avoid=True)}
 <div class="grid" style="grid-template-columns:1.25fr 1fr;align-items:start"><div>{ext.vendor_section(compact=True).split('<div class="xvc">')[0]}</div><div class="xvc" style="grid-template-columns:1fr">{ext.vendor_section(compact=True).split('<div class="xvc">')[1].replace(ext.avoid_box(compact=True), '')}</div>
</div>
{foot('المسؤول والتوقيت والمستهدف موسومة «مقترح» لحين الاعتماد')}
</section>'''
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>تقرير وفر المشتريات 2026</title><style>{css}{EXTRA}{ext.CSS}.xsi p{{font-size:10.5px;line-height:15px}}.xmi p{{font-size:10.5px;line-height:14px}}.xmi{{padding:5px 9px}}.xdlg{{font-size:10px;gap:6px}}.xmi b{{font-size:12.5px}}.xbasis .tb td{{padding:2px 6px}}.xbasis .xbs{{line-height:14px}}.xvb>b{{font-size:19px;line-height:26px}}.xvc .xvb{{padding:6px 12px}}</style></head><body>{page1}{page2}{page3}{page4}{page5}{page6}{page7}</body></html>'''
open('a3.html', 'w', encoding='utf-8').write(doc)
print('ok', len(doc))
