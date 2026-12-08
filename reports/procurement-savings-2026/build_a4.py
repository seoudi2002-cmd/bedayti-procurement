"""A4 portrait 'efforts report' edition of the 2026 savings, modelled on the 2025 efforts report
(white pages, Bedayti logo on top, orange footer band with PAGE n, big-number statements,
PO process cycle, supplier list, achieved-savings page). Reads pack.json via theme."""
import math, re
from theme import *
import ext

L = {l['id']: l for l in P['lines']}
T, GP, GC = P['total'], P['g_po'], P['g_ct']
PO = {p['po']: p for p in P['po_rows']}
KAS, BIS = PO['4/2026'], PO['21/2026']
SID = PO['52/2026'] if PO.get('52/2026', {}).get('kind') == 'list' else None
TOPL = max(P['lines'], key=lambda l: l['v'])
TOPN = {'comp': 'المنافسة بين العروض', 'list': 'خصم سعر القائمة في عرض المورد'}.get(TOPL['id'], TOPL['k'])
SU = P['sus']
OG = next(p for p in P['po_rows'] if p['kind'] == 'nego')
HO, AG, X = P['horus'], P['agora'], P['cmp25']
AR = P['aramex']
AR_T = L['ar_inc']['v'] + L['ar_sur']['v']
N = lambda v: f'<span class="n">{f0(v)}</span>'
pages = []

def page(title, body, kicker='تقرير الوفر المحقق · 2026 · البيانات حتى 30/11/2026'):
    n = len(pages) + 1
    pages.append(f'''<section class="pg"><header class="hd"><img src="{logo_c}" class="lg" alt="بدايتي">
<div class="ht"><div class="hk">{kicker}</div><h2>{title}</h2></div><div class="en">ADMIN AFFAIRS &amp;<br>PROCUREMENT</div></header>
<div class="bd">{body}</div>
<footer class="ft"><span>ADMINISTRATION AFFAIRS &amp; PURCHASING</span><span>PAGE {n}</span></footer></section>''')

def stat(lab, val, sub='', c='or'):
    return f'<div class="st {c}"><div class="sl">{lab}</div><div class="sv">{val}</div><div class="ss">{sub}</div></div>'

# ---------------------------------------------------------------- 1 cover
cover = f'''<section class="pg cover"><div class="cv-top"><img src="{logo_c}" class="cl" alt="بدايتي للتمويل متناهي الصغر"><div class="en">ADMIN AFFAIRS &amp;<br>PROCUREMENT</div></div>
<div class="cv-mid"><div class="ck">إدارة الشئون الإدارية والمشتريات</div>
<h1>تقرير الوفر المحقق<br>من إدارة المشتريات</h1><div class="cy n">2026</div>
<div class="cp">عن الفترة: يناير – نوفمبر <span class="n">2026</span></div>
<div class="cbig"><div class="cbl">إجمالي الوفر المحقق</div><div class="cbv">{N(T)} <small>جنيه</small></div>
<div class="cbs"><span class="n">{T / P["spend"] * 100:.1f}%</span> من المدفوعات المُدارة ({short(P["spend"])} جنيه)</div>
<div class="cbe">منها <span class="n">{f0(SU["doc"])}</span> بمستند مباشر (<span class="n">{SU["doc_sh"]*100:.1f}%</span>) و<span class="n">{f0(SU["own"])}</span> تكلفة تجنبها عقد حورس (حساب معلن) و<span class="n">{f0(SU["est"])}</span> {E(SU["est_lbl"])} {"على أمر واحد ليس له ملف" if SU["est_n"] == 1 else f'على <span class="n">{SU["est_n"]}</span> أوامر ليس لها ملف'}</div></div>
<div class="memo">كل <span class="n">100</span> جنيه عدّت على المشتريات وفّرت <span class="n">{T / P["spend"] * 100:.1f}</span> جنيه</div>
<div class="c3">{stat('وفر أوامر الشراء', N(GP), f'<span class="n">{P["po_sav_n"]}</span> أمر شراء')}{stat('وفر العقود والخدمات', N(GC), 'أرامكس · حورس · أجورا', 'gr')}{stat('نسبة وفر المنافسة', f'<span class="n">{P["rate"]*100:.2f}%</span>', f'<span class="n">{L["comp"]["n"]}</span> أمر بكشوف مقارنة', 'gn')}</div></div>
{strip}<footer class="ft"><span>ADMINISTRATION AFFAIRS &amp; PURCHASING</span><span>PAGE 1</span></footer></section>'''
pages.append(cover)

# ---------------------------------------------------------------- 2 in numbers
avg_tx = P['spend'] / P['memos']
page('المشتريات 2026 بالأرقام', f'''
<div class="hero"><div class="hl">أوامر الشراء <span class="n">2026</span></div><div class="hp">من <span class="n">01/01/2026</span> حتى <span class="n">30/11/2026</span></div>
<div class="hn">إجمالي <span class="n">{P["po_n"]}</span> أمر شراء</div><div class="hs">بقيمة {short(P["po_value"])} جنيه مع <span class="n">{P["po_sup"]}</span> مورد</div></div>
<div class="hero h2"><div class="hl">معاملات إصدار الشيكات والتحويل البنكي</div><div class="hn"><span class="n">{P["memos"]}</span> معاملة</div>
<div class="hv">{N(P["spend"])} <small>جم</small></div><div class="hs">متوسط قيمة المعاملة الواحدة ≈ {short(avg_tx)} جنيه</div></div>
<div class="g3">{stat('مدفوعات بأوامر شراء', f'<span class="n">{P["spend_po"]/P["spend"]*100:.0f}%</span>', f'كانت <span class="n">{X["cov25"]*100:.0f}%</span> في 2025')}
{stat('أوامر حققت وفرًا', f'<span class="n">{P["po_sav_n"]}</span> <small>من</small> <span class="n">{P["po_n"]}</span>', f'بقيمة {short(P["po_sav_v"])} جنيه', 'gr')}
{stat('شحنات أرامكس', N(P["ar_shpp"] if "ar_shpp" in P else P["ar_ship"]), f'متوسط الشحنة نزل من <span class="n">{P["ar_per_q1"]:.0f}</span> إلى <span class="n">{P["ar_per_after"]:.0f}</span> جنيه', 'gn')}</div>
<div class="g2">{stat('متوسط العروض لكل أمر', f'<span class="n">{P["avg_quotes"]:.1f}</span> عرض', 'في الأوامر اللي ليها كشف مقارنة')}{stat('وفر سنوي متكرر من العقود', N(P["recurring"]), 'حورس + أجورا، من 2027', 'gn')}</div>
<div class="callout" style="border-right-color:#53565a;background:#f6f6f6;margin-bottom:10px"><b>ترشيد الطلبات قبل الشراء:</b> من <span class="n">64</span> إشعار احتياج في <span class="n">2026</span>، اتلغى إشعاران لتوفر المطلوب في المخزن. مثال: إشعار <span class="n">38/2026</span> لشراء <span class="n">5</span> لابتوب للفروع الجديدة، وكانت تكلفته هتبقى حوالي <b><span class="n">144,500</span> جنيه</b> بسعر أمر <span class="n">30/2026</span> (<span class="n">28,900</span> للجهاز). المبلغ ده مش محسوب ضمن إجمالي الوفر.</div>
<div class="callout">والنتيجة: <b>{N(T)} جنيه وفر محقق</b> = <b><span class="n">{T / P["spend"] * 100:.1f}%</span></b> من إجمالي المدفوعات المُدارة، محسوب من كشوف اللجنة والعقود والفواتير.</div>''')

# ---------------------------------------------------------------- 3 KPI scorecard
page('مؤشرات أداء المشتريات 2026', f'''<p class="xintro">{ext.KPI_INTRO} التغطية بأوامر الشراء طلعت من <span class="n">60%</span> لـ <span class="n">73%</span>، ومصروف أرامكس نزل <span class="n">18%</span> عن نفس الشهور في 2025.</p>
{ext.kpi_cards()}<div class="xfoot">{ext.KPI_FOOT}</div>''')

# ---------------------------------------------------------------- 4 process cycle
STEPS = [('تلقي الطلبات', 'إشعار احتياج من الإدارة الطالبة بالخدمة المطلوبة', 'الإدارة الطالبة'),
         ('طلب عروض الأسعار', 'من الجهات الخارجية والموردين المسجلين لدينا', 'الشئون الإدارية'),
         ('مقارنة عروض الأسعار', 'كشف مقارنة للوصول لأفضل سعر مطابق للمواصفات الفنية', 'الشئون الإدارية'),
         ('تحرير أمر الشراء', 'بالسعر والمورد المعتمدين', 'الشئون الإدارية'),
         ('اعتماد أمر الشراء', 'من لجنة المشتريات: نائب رئيس قطاع الشئون الإدارية والمشتريات، رئيس القطاع المالي، المدير المالي', 'لجنة المشتريات'),
         ('حفظ أمر الشراء', 'في ملف المعاملة', 'الشئون الإدارية'),
         ('بدء الخدمة والأعمال', 'توجيه الشركة بالبدء في الأعمال', 'الشئون الإدارية'),
         ('متابعة تنفيذ الأعمال', 'متابعة التنفيذ حتى التسليم', 'الشئون الإدارية'),
         ('الاستلام', 'بموجب محضر استلام ومطابقته لأمر الشراء', 'الشئون الإدارية'),
         ('استلام فاتورة الأعمال', 'من المورد', 'الشئون الإدارية'),
         ('مراجعة الفاتورة', 'مطابقة الفاتورة مع أمر الشراء', 'الشئون الإدارية'),
         ('الصرف', 'توجيه الإدارة المالية بالصرف', 'الإدارة المالية'),
         ('حفظ المستندات', 'كل المستندات والمخاطبات المتعلقة بالعملية', 'الشئون الإدارية')]
SAV = {2, 3, 5}
def cycle(S=290):
    c, r = S / 2, S / 2 - 34
    o = [f'<svg viewBox="0 0 {S} {S}" width="{S}" height="{S}" role="img">',
         f'<circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="#eee" stroke-width="14"/>']
    for i in range(13):
        a0, a1 = -math.pi / 2 + 2 * math.pi * i / 13, -math.pi / 2 + 2 * math.pi * (i + 1) / 13
        col = '#df5c16' if (i + 1) in SAV else ('#00c389' if i < 6 else '#53565a')
        x0, y0, x1, y1 = c + r * math.cos(a0), c + r * math.sin(a0), c + r * math.cos(a1), c + r * math.sin(a1)
        o.append(f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f}" stroke="{col}" stroke-width="14" fill="none" opacity=".9"/>')
    for i in range(13):
        a = -math.pi / 2 + 2 * math.pi * i / 13
        x, y = c + r * math.cos(a), c + r * math.sin(a)
        hl = (i + 1) in SAV
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="{"#df5c16" if hl else "#fff"}" stroke="{"#df5c16" if hl else "#53565a"}" stroke-width="2"/>')
        o.append(f'<text x="{x:.1f}" y="{y+5:.1f}" text-anchor="middle" class="cn" fill="{"#fff" if hl else "#333"}">{i+1:02d}</text>')
    o.append(f'<text x="{c}" y="{c-8}" text-anchor="middle" class="cc1">13</text><text x="{c}" y="{c+20}" text-anchor="middle" class="cc2">خطوة لكل أمر شراء</text></svg>')
    return ''.join(o)
RG = P['reg']
def rgrid(items, key_t, key_a=None, c='or'):
    return '<div class="rgd">' + ''.join(f'<div class="rgi {c}"><b>{E(i[key_t])}{(" <em>" + E(i[key_a]) + "</em>") if key_a else ""}</b><span>{E(i["d"])}</span></div>' for i in items) + '</div>'
REG_BLOCK = f'''<div class="sec rgs"><h3>الدورة دي تطبيق للائحة المشتريات والأعمال المعتمدة (نوفمبر 2024)</h3>

{rgrid([RG['arts'][k] for k in (0, 1, 4, 5)], 't', 'a')}</div>'''
HO_, AG_ = P['horus'], P['agora']
CAMP_BLOCK = f'''<div class="card rgs"><h3>عقدا حورس وأجورا يضيفوا <b>{f0(P["recurring"])}</b> جنيه وفر كل سنة</h3><div class="sub">وفر سنوي متكرر من عقود موقّعة أو منتهية، يبدأ أثره الكامل من 2027</div>
<div class="mini3">{stat('عقد حورس الجديد (سنويًا)', N(HO_["year"]), f'أثره <span class="n">{f0(HO_["five"])}</span> جنيه على 5 سنوات', 'gn')}{stat('إنهاء عقد أجورا (سنويًا)', N(AG_["year"]), 'ماكينة المشروبات، من أكتوبر 2026', 'gr')}</div></div>'''
lst = ''.join(f'<li class="{"svs" if i + 1 in SAV else ""}"><b class="sn n">{i+1:02d}</b><div><b>{t}</b><span>{d}</span><em>{w}</em></div></li>' for i, (t, d, w) in enumerate(STEPS))
page('دليل إجراءات عمل إنشاء أوامر الشراء', f'''
<div class="cyc">{cycle()}<div class="cyl"><div class="legend"><span class="lg"><i style="background:#df5c16"></i>خطوات بيتحقق فيها الوفر</span></div>
<p class="lead">الوفر مش صدفة: بيتحقق في الخطوات <b>02</b> و<b>03</b> و<b>05</b>، لما نطلب أكتر من عرض، ونقارنهم في كشف معتمد، واللجنة تعتمد الأفضل سعرًا والمطابق للمواصفات.</p>
<div class="mini">{stat('أوامر بثلاث عروض أو أكتر', f'<span class="n">{RG["q3_n"]}</span>', f'وفّرت <span class="n">\u200e{RG["q3_sav"] / T * 100:.0f}%\u200e</span> من إجمالي الوفر', 'gn')}{stat('أوامر فوق 100 ألف (مادة 9)', f'<span class="n">{RG["big_n"]}</span>', f'<span class="n">\u200e{RG["big_sh"] * 100:.0f}%\u200e</span> من قيمة الأوامر')}</div></div></div>
<ol class="steps">{lst}</ol>{REG_BLOCK}''')

# ---------------------------------------------------------------- 4 achieved-savings report
def item(l, en):
    return f'<div class="it"><div class="ith"><b>{E(l["k"])}</b><span class="n">{f0(l["v"])}</span></div><div class="itm">{re.sub(r'(\d[\d,.]*%)', r'<span class="n">\1</span>', E(l["how"]))}</div><div class="itp">الدليل: {E(l["proof"])}</div></div>'
po_ids, ct_ids = ['comp', 'list', 'rate', 'nego'], ['horus_own', 'ar_inc', 'ar_sur', 'horus', 'agora']
page('تقرير الوفر المحقق من إدارة المشتريات', f'''
<div class="sec"><h3>أولًا: مصادر البيانات</h3><ul class="src"><li>كشوف مقارنة العروض المعتمدة من لجنة المشتريات (<span class="n">{L["comp"]["n"]}</span> أمر)</li><li>سجل أوامر الشراء الصادرة <span class="n">2026</span> (<span class="n">{P["po_n"]}</span> أمر) وملفات المعاملات</li>
<li>بيان معاملات إصدار الشيكات والتحويل البنكي (<span class="n">{P["memos"]}</span> معاملة)</li><li>عقود وفواتير أرامكس وحورس وأجورا وتقارير الشحن الشهرية</li></ul></div>
<div class="facts">{stat('المعاملات', f'<span class="n">{P["memos"]}</span>', 'شيكات وتحويلات')}{stat('الموردين بأوامر شراء', f'<span class="n">{P["po_sup"]}</span>', 'مورد', 'gr')}{stat('المصروف الفعلي', N(P["spend"]), 'جنيه', 'gn')}</div>
<div class="sec"><h3>ثانيًا: منهجية احتساب الوفر</h3><p class="lead">الوفر هنا <b>محقق فعليًا</b> مش سيناريو افتراضي: محسوب كفرق بين السعر اللي اتدفع وسعر مرجعي من ملف المعاملة (متوسط العروض المنافسة، سعر القائمة الرسمي، أول عرض قبل التفاوض، أو شروط العقد السابق). {"الأمر الوحيد اللي ملهوش ملف وفره مقدّر" if L["rate"]["n"] == 1 else f'الأوامر الـ<span class="n">{L["rate"]["n"]}</span> اللي ملهاش ملف وفرها مقدّر'} بمتوسط نسبة المنافسة، والأوامر المباشرة (مادة <span class="n">20</span>) مالهاش وفر.</p></div>
<div class="sec"><h3>ثالثًا: عناصر الوفر المحقق</h3>
<div class="grp"><div class="gh or"><span>وفر أوامر الشراء <em>Procurement Savings</em></span><span class="n">{f0(GP)}</span></div>{''.join(item(L[i], '') for i in po_ids)}</div>
<div class="grp"><div class="gh gy"><span>وفر العقود والخدمات <em>Contract Savings</em></span><span class="n">{f0(GC)}</span></div>{''.join(item(L[i], '') for i in ct_ids)}</div>
<div class="tot"><span>إجمالي الوفر المحقق</span><span><span class="n">{f0(T)}</span> جنيه</span></div></div>''')

# ---------------------------------------------------------------- 5 by source
items = [dict(k=l['k'], v=l['v'], c='#df5c16' if l['grp'] == 'po' else '#53565a') for l in sorted(P['lines'], key=lambda l: -l['v'])]
cum = [(str(m['m']), m['po'] + m['ct']) for m in P['monthly']]
def mbars(series, W=700, H=210):
    pl, pr, pt, pb = 10, 10, 22, 26
    top = max(v for _, v in series) * 1.12
    cw = (W - pl - pr) / len(series); bw = cw * .62
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" class="chart">']
    for i, (lab, v) in enumerate(series):
        x = W - pr - cw * (i + .5) - bw / 2; h = (H - pt - pb) * v / top
        o.append(f'<rect x="{x:.1f}" y="{H-pb-h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="#df5c16"/>')
        o.append(f'<text x="{x+bw/2:.1f}" y="{H-pb-h-5:.1f}" class="vl" text-anchor="middle">{v/1e3:,.0f}</text>')
        o.append(f'<text x="{x+bw/2:.1f}" y="{H-8}" class="ax" text-anchor="middle">{lab}</text>')
    return ''.join(o) + '</svg>'
mx = max(cum, key=lambda x: x[1])
page(f'تمن مصادر بنت الـ {f0(T)} جنيه', f'''
<div class="card"><h3>{TOPN} أكبر مصدر بـ <b>{f0(TOPL["v"])}</b> جنيه ({pc(TOPL["v"], T, 0)})</h3><div class="sub">الوفر حسب المصدر (جنيه) · البرتقالي أوامر شراء، الرمادي عقود وخدمات</div>
{hbars(items, label_w=300, fmt=lambda v: f'<span class="n">{f0(v)}</span>', sub=lambda i: pc(i["v"], T, 1))}
<div class="sav-total"><span>إجمالي الوفر 2026</span><span class="n">{f0(T)}</span></div></div>
<div class="g2"><div class="card"><h3>أوامر الشراء <b>{pc(GP, T, 0)}</b> من الوفر</h3><div class="sub">توزيع الوفر على المصدرين</div>
<div class="split">{donut([dict(v=GP, c='#df5c16'), dict(v=GC, c='#53565a')], size=130, stroke=26)}<div class="dl"><div><i style="background:#df5c16"></i>أوامر الشراء</div><div class="bn">{N(GP)}</div><div><i style="background:#53565a"></i>العقود والخدمات</div><div class="bn">{N(GC)}</div></div></div></div>
<div class="card"><h3>{P['months'][int(mx[0]) - 1]} الأعلى بـ <b>{short(mx[1])}</b> جنيه</h3><div class="sub">الوفر الشهري (ألف جنيه) · رقم الشهر</div>{mbars(cum, W=360, H=170)}</div></div>{CAMP_BLOCK}''')

# ---------------------------------------------------------------- 6 stories
def story(n, kick, h, before, after, res):
    bl = ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in before); al = ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in after)
    return f'<div class="sto"><div class="sk">قصة نجاح {n} · {kick}</div><h4>{h}</h4><div class="sb"><dl class="be"><div class="bt">قبل</div>{bl}</dl><div class="ar">←</div><dl class="af"><div class="bt">بعد</div>{al}</dl></div><div class="sr">{res}</div></div>'
page('قصص نجاح: أرقام قبل وبعد', story(1, 'المنافسة', f'رخص Kaspersky: وفر {N(KAS["sav"])} جنيه في أمر واحد',
      [('متوسط العرضين المنافسين', f'{N(KAS["alt_v"])} جنيه'), ('الموردين', E(KAS['alt']))],
      [('العرض المعتمد', f'{N(KAS["win_v"])} جنيه'), ('سعر الرخصة', f'{N(X["kaspersky26"])} جنيه، نفس سعر 2025 تقريبًا')],
      f'وفر <b>{N(KAS["sav"])}</b> جنيه = <b>{pc(KAS["sav"], KAS["alt_v"])}</b> من متوسط العروض · 1,000 رخصة · أمر <span class="n">{KAS["po"]}</span>')
 + (story(2, 'خصم الكميات الموسمية', f'حلوى المولد وكحك العيد: خصم {N(L["list"]["v"])} جنيه من سعر القائمة',
      [('حلوى المولد · سدرة', f'<span class="n">{SID["alt_v"]/2000:,.0f}</span> جنيه للعلبة في عرض المورد'), ('كحك العيد · بسكو', '<span class="n">590</span> جنيه للعلبة بسعر القائمة')],
      [('حلوى المولد · سدرة', f'<span class="n">{SID["win_v"]/2000:,.0f}</span> جنيه معتمد لـ <span class="n">2,000</span> علبة'), ('كحك العيد · بسكو', '<span class="n">454.30</span> جنيه معتمد لـ <span class="n">2,200</span> علبة')],
      f'وفر <b>{N(SID["sav"])}</b> (أمر <span class="n">{SID["po"]}</span>) + <b>{N(BIS["sav"])}</b> (أمر <span class="n">{BIS["po"]}</span>) · الدليل: عرض المورد ومذكرة اللجنة في ملف المعاملة') if SID else
story(2, 'خصم من سعر القائمة', f'كحك بسكو: خصم <span class="n">23%</span> من سعر القائمة الرسمي',
      [('سعر القائمة', '<span class="n">590</span> جنيه للعلبة'), ('القيمة بسعر القائمة', f'{N(BIS["alt_v"])} جنيه')],
      [('السعر المعتمد', '<span class="n">454.30</span> جنيه للعلبة'), ('قيمة الأمر', f'{N(BIS["win_v"])} جنيه لـ <span class="n">2,200</span> علبة')],
      f'وفر <b>{N(BIS["sav"])}</b> جنيه · الدليل: عرض بسكو الرسمي في ملف المعاملة · أمر <span class="n">{BIS["po"]}</span>'))
 + story(3, 'إعادة التعاقد', f'عقد حورس الجديد: أثر {short(HO["five"])} جنيه على 5 سنوات',
      [('العقد السابق', 'زيادة سنوية <span class="n">10%</span>'), ('التكلفة المتوقعة', f'+{N(HO["year"])} جنيه في السنة')],
      [('العقد الجديد', 'أسعار 2026 ثابتة، وزيادة <span class="n">9%</span> بدل <span class="n">10%</span>'), ('المدة', '<span class="n">01/10/2026</span> – <span class="n">30/09/2031</span>')],
      f'وفر 2026 (أكتوبر ونوفمبر) <b>{N(L["horus"]["v"])}</b> جنيه، و<b>{N(HO["year"])}</b> جنيه في السنة')
 + story(4, 'إدارة العقد', f'أرامكس: {N(AR_T)} جنيه وفر على {N(P["ar_ship"])} شحنة',
      [('الرسوم الإضافية', f'<span class="n">{P["r_q1"]*100:.1f}%</span> من الأجرة الأساسية'), ('متوسط الشحنة', f'<span class="n">{P["ar_per_q1"]:.0f}</span> جنيه')],
      [('الرسوم الإضافية', f'<span class="n">{P["r_last"]*100:.1f}%</span> من الأجرة الأساسية'), ('متوسط الشحنة', f'<span class="n">{P["ar_per_after"]:.0f}</span> جنيه، وتثبيت الأسعار طول السنة')],
      f'تثبيت الأسعار <b>{N(L["ar_inc"]["v"])}</b> + خفض الرسوم <b>{N(L["ar_sur"]["v"])}</b> = <b>{N(AR_T)}</b> جنيه'))

# ---------------------------------------------------------------- 7 contracts
ar_rows = ''.join(f'<tr><td>{MONTHS[a["m"]-1]}</td><td class="num">{f0(a["ship"])}</td><td class="num">{f0(a["base"])}</td><td class="num">{f0(a["other"])}</td><td class="num">{a["ratio"]*100:.1f}%</td><td class="num">{f0(a["tot"])}</td><td class="num"><b>{f0(a["inc"] + a["sur"])}</b></td></tr>' for a in AR)
page(f'عقود الخدمات وفّرت {f0(GC)} جنيه', f'''
<div class="g4">{stat('تثبيت أسعار أرامكس', N(L["ar_inc"]["v"]), 'زيادة 10% لم تُطبق')}{stat('خفض رسوم أرامكس', N(L["ar_sur"]["v"]), 'أبريل – نوفمبر')}{stat('عقد حورس الجديد', N(L["horus"]["v"]), f'و{short(HO["year"])} في السنة', 'gr')}{stat('إنهاء عقد أجورا', N(L["agora"]["v"]), f'و{short(AG["year"])} في السنة', 'gr')}</div>
<div class="card"><h3>أرامكس: <b>{f0(AR_T)}</b> جنيه وفر على <b>{f0(P["ar_ship"])}</b> شحنة</h3><div class="sub">فواتير الشحن الشهرية 2026 (جنيه شامل الضريبة)</div>
<table class="tb"><tr><th>الشهر</th><th>الشحنات</th><th>الأجرة الأساسية</th><th>الرسوم الإضافية</th><th>النسبة</th><th>الفاتورة</th><th>الوفر</th></tr>{ar_rows}
<tr class="tr"><td>الإجمالي</td><td class="num">{f0(P["ar_ship"])}</td><td class="num">{f0(sum(a["base"] for a in AR))}</td><td class="num">{f0(sum(a["other"] for a in AR))}</td><td></td><td class="num">{f0(P["ar_total"])}</td><td class="num">{f0(AR_T)}</td></tr></table></div>
<div class="g2"><div class="card"><h3>حورس (ماكينات التصوير)</h3><ul class="ul"><li>عقد موقّع <span class="n">27/09/2026</span> لخمس سنوات.</li><li>أسعار 2026 ثابتة للماكينة والنسخة.</li><li>زيادة سنوية <span class="n">9%</span> بدل <span class="n">10%</span>، وحق إنهاء بإخطار 3 شهور.</li><li>الأثر الممتد: <b>{short(HO["five"])}</b> جنيه حتى 2031.</li></ul></div>
<div class="card"><h3>أجورا (ماكينة المشروبات)</h3><ul class="ul"><li>إنهاء العقد من أكتوبر <span class="n">2026</span>.</li><li>متوسط الفاتورة الشهرية: {N(AG["avg"])} جنيه.</li><li>وفر 2026 (أكتوبر ونوفمبر): <b>{N(AG["saved"])}</b> جنيه.</li><li>وفر سنوي: <b>{N(AG["year"])}</b> جنيه.</li></ul></div></div>''')

# ---------------------------------------------------------------- 7b supplier contracts register (VP request 06/12/2026)
page('سجل عقود الموردين والتزامهم', f'''<p class="xintro">العقود المتكررة مع حالتها والمدفوع والوفر في 2026، ومدى <b>التزام الموردين</b>، و<b>صافي الوفر</b> بعد أي تكاليف خروج من العقود.</p>{ext.vendor_section()}
<div class="xfoot">حصة أكبر <span class="n">3</span> موردين من قيمة أوامر الشراء <span class="n">{P["top3_sh"]*100:.0f}%</span>، ومراجعة كل عقد قبل تجديده بـ<span class="n">90</span> يومًا جزء من أولويات <span class="n">2027</span> (الأولوية ب).</div>''')

# ---------------------------------------------------------------- 8 suppliers
sup_rows = ''.join(f'<tr><td class="num">{i+1}</td><td>{E(s["k"])}</td><td class="num">{s["n"]}</td><td class="num">{f0(s["v"])}</td><td class="num"><b>{f0(s["sav"])}</b></td></tr>' for i, s in enumerate(P['by_sup']))
page('قائمة الموردين والوفر المحقق', f'''
<p class="lead">الموردين اللي اتحقق معاهم وفر في 2026، مرتبين بقيمة الوفر. أكبر <span class="n">3</span> موردين عندهم <b><span class="n">{P["top3_sh"]*100:.0f}%</span></b> من قيمة الأوامر ({' · '.join(E(t['k'][:18]) + ' ' + f'<span class="n">{t["sh"]*100:.0f}%</span>' for t in P['top3'])}). أكبر مورد وفرًا <b>{E(P["by_sup"][0]["k"])}</b> بـ <b>{N(P["by_sup"][0]["sav"])}</b> جنيه.</p>
<table class="tb sup"><tr><th>#</th><th>اسم الشركة</th><th>عدد الأوامر</th><th>قيمة الأوامر</th><th>الوفر</th></tr>{sup_rows}
<tr class="tr"><td></td><td>الإجمالي · <span class="n">{len(P["by_sup"])}</span> مورد</td><td class="num">{sum(s["n"] for s in P["by_sup"])}</td><td class="num">{f0(sum(s["v"] for s in P["by_sup"]))}</td><td class="num">{f0(GP)}</td></tr></table>''')

# ---------------------------------------------------------------- 9 categories + top POs
cat_items = [dict(k=c['k'].replace(' (هدايا المواسم ومتنوعات)', ' (هدايا المواسم)'), v=c['sav']) for c in P['by_cat']]
top = P['po_rows'][:12]
KIND = {'comp': 'منافسة', 'rate': 'مقدّر', 'list': 'خصم القائمة', 'nego': 'تفاوض', 'direct': 'أمر مباشر'}
top_rows = ''.join(f'<tr><td class="num">{p["po"]}</td><td>{E(p["sup"][:38])}<div class="bs">{E(p["desc"][:60])}</div></td><td>{KIND[p["kind"]]}</td><td class="num">{f0(p["v"])}</td><td class="num"><b>{f0(p["sav"])}</b></td></tr>' for p in top)
page('الوفر حسب البند وأكبر الأوامر', f'''
<div class="card"><h3>هدايا المواسم أكبر بند في الوفر بـ <b>{f0(P["by_cat"][0]["sav"])}</b> جنيه</h3><div class="sub">وفر أوامر الشراء حسب البند (جنيه)</div>
{hbars(cat_items, label_w=210, fmt=lambda v: f'<span class="n">{f0(v)}</span>')}</div>
<div class="card"><h3>أكبر <span class="n">12</span> أمر = <b>{f0(sum(p["sav"] for p in top))}</b> جنيه وفر</h3>
<table class="tb"><tr><th>الأمر</th><th>المورد</th><th>الطريقة</th><th>قيمة الأمر</th><th>الوفر</th></tr>{top_rows}</table></div>''')

# ---------------------------------------------------------------- 11 basis + sustainability
page('استدامة وفر المشتريات وأولويات 2027', f'''<p class="xintro">{ext.SUS_INTRO}</p>{ext.basis_table()}{ext.method_notes()}<div class="xfoot gn">{ext.SUS_FOOT}</div>''')
# ---------------------------------------------------------------- 12 SWOT
page('تحليل SWOT للمشتريات 2026', f'''{ext.swot_grid()}<div class="xfoot">{ext.SWOT_FOOT}</div>''')
# ---------------------------------------------------------------- 13 TOWS + priorities
page('أولويات المشتريات 2027', f'''<p class="xintro">{ext.PRIO_INTRO}</p>{ext.tows_row()}{ext.prio_blocks()}{ext.prio_foot()}''')

# ---------------------------------------------------------------- 14 vs 2025 + closing
page('مقارنة بـ 2025 والخلاصة', f'''
<div class="g3">{stat('مدفوعات بأوامر شراء', f'<span class="n">{X["cov25"]*100:.0f}%</span> ← <span class="n">{X["cov26"]*100:.0f}%</span>', '2025 ← 2026')}
{stat('شحن أرامكس', f'<span class="n">−{(1 - X["aramex26"]/X["aramex25"])*100:.0f}%</span>', f'{short(X["aramex25"])} ← {short(X["aramex26"])} ({X["aramex_months"]} شهور)', 'gn')}
{stat('سعر رخصة Kaspersky', f'<span class="n">{X["kaspersky25"]:g}</span> ← <span class="n">{X["kaspersky26"]}</span>', 'جنيه · ثابت رغم التضخم', 'gr')}</div>
<div class="callout" style="border-right-color:#53565a;background:#f6f6f6;margin-top:8px"><b>قيمة مضافة من التفاوض:</b> طابعة زيروكس مع ورق تصوير هدية من ديجيتك، وشاشة عرض أصلية اتركبت لرئيس القطاع وأخرى. كلهم اتضافوا لأصول الشركة من غير تكلفة، ومش محسوبين ضمن إجمالي الوفر.</div>
<div class="sec"><h3>الفرق بين تقرير 2025 وتقرير 2026</h3><table class="tb cmp"><tr><th></th><th>2025</th><th>2026</th></tr>
<tr><td>طريقة الاحتساب</td><td>سيناريو افتراضي بنسب ثابتة على إجمالي الصرف</td><td>وفر محقق من كشوف المقارنة والعروض والعقود</td></tr>
<tr><td>المرجع</td><td>نسبة <span class="n">12%</span> و<span class="n">8%</span> متوقعة</td><td>كشوف المقارنة وعروض الموردين والعقود والفواتير</td></tr>
<tr><td>التتبع</td><td>رقم إجمالي</td><td>كل بند مربوط بأمر شراء أو عقد أو فاتورة، وطريقة احتسابه مكتوبة</td></tr></table></div>
<div class="close"><div class="cl1">الخلاصة</div><div class="cl2">{N(T)} جنيه وفر محقق في 2026</div>
<div class="cl3">{N(GP)} من أوامر الشراء + {N(GC)} من العقود والخدمات = <span class="n">{T / P["spend"] * 100:.1f}%</span> من المدفوعات المُدارة، وأثر ممتد {short(HO["year"] + AG["year"])} جنيه في السنة من العقود.</div></div>
<div class="sig"><div><b>اعتماد</b><span class="nm">أحمد بدوي</span>نائب رئيس قطاع الشئون الإدارية والمشتريات<i></i></div><div><b>التاريخ</b><span class="n">{P["asof"]}</span><i></i></div></div>''')

A4 = '''
@page{size:210mm 297mm;margin:0}
html,body{background:#ddd}
.pg{width:794px;height:1123px;margin:0 auto 20px;background:#fff;position:relative;overflow:hidden;display:flex;flex-direction:column}
.pg:before{content:"";position:absolute;left:-140px;bottom:20px;width:420px;height:430px;background:url(data:image/png;base64,PAT) center/contain no-repeat;opacity:.06;pointer-events:none}
@media print{html,body{background:#fff}.pg{margin:0;break-after:page}}
.hd{display:flex;align-items:center;gap:16px;padding:22px 34px 12px;border-bottom:3px solid var(--orange);flex:none}
.hd .lg{width:92px}.ht{flex:1}.hk{font-size:12px;color:#b5470e;font-weight:500}.hd h2{margin:2px 0 0;font-size:23px;line-height:32px;color:var(--ink);font-weight:700}
.en{font:700 10.5px/14px "Century Gothic",sans-serif;color:var(--gray);text-align:left;direction:ltr;letter-spacing:.3px}
.bd{flex:1;padding:16px 34px 0;display:flex;flex-direction:column;gap:12px;min-height:0;position:relative}
.ft{flex:none;background:#b5470e;color:#fff;display:flex;justify-content:space-between;padding:11px 34px;font:700 12px "Century Gothic",sans-serif;letter-spacing:1.5px;direction:ltr}
.st{border:1px solid var(--border);border-top:4px solid var(--orange);padding:9px 12px;background:#fff}
.st.gr{border-top-color:var(--gray)}.st.gn{border-top-color:var(--green);background:#f3fcf8}
.sl{font-size:12.5px;color:var(--ink-h);font-weight:500}.sv{font-size:24px;line-height:34px;color:var(--ink);font-weight:700;white-space:nowrap}.sv small{font-size:13px;font-weight:500;color:var(--ink-b)}.ss{font-size:11.5px;color:var(--ink-b);line-height:17px}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:12px}.g3,.c3,.facts,.mini{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.mini{grid-template-columns:1fr 1fr}
.g4 .sv{font-size:20px}
.card h3{font-size:16px;line-height:24px}.card{padding:11px 14px}
.lead{margin:0;font-size:13.5px;line-height:23px;color:var(--ink)}.lead b{color:var(--orange)}
/* cover */
.cover{background:#fff}.cover:before{left:auto;right:-160px;bottom:auto;top:250px;width:620px;height:630px;opacity:.07}
.cv-top{display:flex;justify-content:space-between;align-items:center;padding:34px 40px 0}.cl{width:150px}
.cv-mid{flex:1;padding:40px 48px 0;display:flex;flex-direction:column;align-items:center;text-align:center;position:relative}
.ck{font-size:15px;color:var(--gray);font-weight:500;border-bottom:3px solid var(--orange);padding-bottom:6px}
.cover h1{margin:22px 0 4px;font-size:42px;line-height:58px;color:var(--ink);font-weight:700}
.cy{font-size:78px;line-height:84px;color:var(--orange);font-weight:700}
.cp{font-size:16px;color:var(--ink-h);margin-top:6px}
.cbig{margin-top:30px;background:var(--gray);color:#fff;padding:18px 34px;width:100%}.cbl{font-size:15px;color:var(--yellow)}.cbv{font-size:50px;line-height:64px;font-weight:700}.cbv small{font-size:18px;font-weight:500}.cbs{font-size:14px;color:#e6e6e6}
.cbe{font-size:12.5px;color:#ffc845;margin-top:4px}
.memo{margin:18px 0 22px;font-size:20px;font-weight:700;color:var(--orange)}
.c3{width:100%;text-align:right}
/* numbers page */
.hero{text-align:center;padding:30px 10px 28px;border:1px solid var(--border);border-top:5px solid var(--orange)}
.hero.h2{border-top-color:var(--gray)}
.hl{font-size:26px;line-height:36px;color:var(--orange);font-weight:700}.hero.h2 .hl{font-size:20px;color:var(--gray)}
.hp{font-size:15px;color:var(--ink-h);margin-top:2px}.hn{font-size:40px;line-height:54px;color:var(--ink);font-weight:700;margin-top:6px}
.hv{font-size:44px;line-height:56px;color:var(--orange);font-weight:700}.hv small{font-size:20px}.hs{font-size:14px;color:var(--ink-b);margin-top:2px}
.bd:has(.hero){gap:22px}.callout{background:#f3fcf8;border-right:5px solid var(--green);padding:14px 16px;font-size:16px;line-height:27px;color:var(--ink)}
/* cycle */
.cyc{display:flex;gap:18px;align-items:center}.cyl{flex:1;display:flex;flex-direction:column;gap:10px}
.cn{font:700 12px "Century Gothic",sans-serif}.cc1{font:700 44px "Century Gothic",sans-serif;fill:#df5c16}.cc2{font:500 14px "GE SS Two",sans-serif;fill:#53565a}
ol.steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:5px 14px;grid-auto-flow:column;grid-template-rows:repeat(7,auto)}
ol.steps li{display:flex;gap:8px;align-items:flex-start;padding:4px 7px;min-width:0;border-right:3px solid #ddd;background:#fafafa}
ol.steps li.svs{border-right-color:var(--orange);background:#fff4ee}
.sn{font-size:16px;color:var(--gray);min-width:24px}li.svs .sn{color:#b5470e}
ol.steps li div{display:flex;flex-direction:column;min-width:0;flex:1;overflow-wrap:anywhere;font-size:11.5px;line-height:16px;color:var(--ink-b)}ol.steps li b{font-size:13px;color:var(--ink);line-height:19px}ol.steps em{font-style:normal;color:#007a55;font-size:10.5px}
/* report page */
.sec h3{margin:0 0 6px;font-size:16.5px;color:var(--ink);display:flex;align-items:center;gap:8px}.sec h3:before{content:"";width:6px;height:18px;background:var(--orange)}
ul.src{margin:0;padding-right:20px;font-size:13px;line-height:21px;color:var(--ink)}
.grp{border:1px solid var(--border);margin-bottom:6px}.gh{display:flex;justify-content:space-between;color:#fff;padding:6px 12px;font-weight:700;font-size:14px}.gh em{font:400 11.5px "Century Gothic",sans-serif;opacity:.85;margin-right:6px}.gh.or{background:var(--orange)}.gh.gy{background:var(--gray)}
.it{padding:3px 12px;border-bottom:1px solid #f0f0f0}.it:last-child{border:0}.ith{display:flex;justify-content:space-between;font-size:13px;color:var(--ink)}.ith .n{font-weight:700}
.itm{font-size:11px;line-height:15px;color:var(--ink-b)}.itp{font-size:11px;color:#007a55}
.tot{display:flex;justify-content:space-between;background:#007a55;color:#fff;padding:8px 14px;font-size:17px;font-weight:700}
/* charts */
.split{display:flex;gap:16px;align-items:center}.bn{font-size:20px;font-weight:700;color:var(--ink);margin-bottom:6px}
/* stories */
.sto{border:1px solid var(--border);border-right:5px solid var(--orange);padding:9px 14px}.sk{font-size:12px;color:#b5470e;font-weight:500}.sto h4{margin:1px 0 6px;font-size:16px;line-height:24px;color:var(--ink)}
.sb{display:flex;gap:8px;align-items:stretch}.sb dl{flex:1;margin:0;padding:6px 10px;background:#f6f6f6;font-size:12px;line-height:18px}.sb dl.af{background:#fff4ee}
.bt{font-weight:700;color:var(--gray);font-size:12.5px;margin-bottom:2px}.af .bt{color:var(--orange)}
.sb dt{color:#6b6b6b;font-size:11px}.sb dd{margin:0 0 3px;color:var(--ink);font-weight:500}.ar{align-self:center;color:var(--orange);font-size:20px}
.sr{margin-top:6px;background:#f3fcf8;padding:5px 10px;font-size:13px;color:var(--ink)}.sr b{color:#007a55}
/* tables */
.tb{font-size:12px}.tb th{font-size:12px;padding:5px 6px}.tb td{padding:3px 6px}.tb tr.tr td{background:var(--orange);color:#fff;font-weight:700}
.tb.sup td{padding:5px 6px;font-size:12.5px}.tb.cmp td{font-size:12.5px;padding:6px}
.bs{font-size:10.5px;color:#6b6b6b;line-height:14px}
ul.ul{margin:4px 0 0;padding-right:18px;font-size:12.5px;line-height:21px;color:var(--ink)}
.close{background:var(--gray);color:#fff;padding:16px 20px;text-align:center}.cl1{color:var(--yellow);font-size:14px}.cl2{font-size:26px;font-weight:700;line-height:38px}.cl3{font-size:13.5px;line-height:22px;color:#eee}
.sig{display:grid;grid-template-columns:1.6fr 1fr;gap:12px;font-size:11.5px;line-height:16px;color:var(--ink)}.sig b{display:block;color:#b5470e;font-size:12.5px}.sig .nm{display:block;font-size:14px;font-weight:700;color:var(--ink);line-height:20px}.sig i{display:block;border-bottom:1px solid #999;height:26px}

.rgs{margin-top:10px}.mini3{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:6px 0 8px}
.rgd{display:grid;grid-template-columns:1fr 1fr;gap:6px}.rgi{border:1px solid var(--border);border-right:4px solid #b5470e;padding:6px 9px;background:#fff}.rgi.gn{border-right-color:#007a55}
.rgi b{display:block;font-size:12.5px;color:var(--ink)}.rgi b em{font-style:normal;color:#b5470e;font-size:11px;margin-right:4px}.rgi span{display:block;font-size:11px;line-height:16px;color:var(--ink-b)}
ol.nx{margin:0;padding-right:20px;font-size:12px;line-height:18px;color:var(--ink)}ol.nx li{margin-bottom:4px}ol.nx b{display:block;font-size:13px}ol.nx span{color:var(--ink-b)}
.xsw{gap:8px}.xq{padding:6px 10px}.xsi{padding:3px 0}.xsi p{font-size:10px;line-height:14.2px;margin:1px 0}.xsh b{font-size:12.5px;line-height:17px}.xsrc{font-size:9.5px;line-height:13px}.xqh span{font-size:15px}
.n,.num{unicode-bidi:isolate;direction:ltr;display:inline-block}td.num{display:table-cell;text-align:right}
'''
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>تقرير الوفر المحقق 2026</title>
<style>{css}{ext.CSS}{A4.replace('PAT', b64('src/pattern-emblem.png'))}</style></head><body>{''.join(pages)}</body></html>'''
open('a4.html', 'w', encoding='utf-8').write(doc)
print('ok', len(pages), 'pages')
