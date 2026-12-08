import math
"""Outlook-safe savings email body (copy & paste). Tables + inline styles only, no SVG, no images,
no web fonts, so it survives pasting into Outlook 2016/2019/365 and Gmail. Reads pack.json."""
import json, html
from email.message import EmailMessage

P = json.load(open('pack.json', encoding='utf-8'))
L = {l['id']: l for l in P['lines']}
T, gp, gc = P['total'], P['g_po'], P['g_ct']
E = html.escape
f0 = lambda v: f'{math.floor(v + 0.5):,}'
FF = "font-family:Tahoma,Arial,sans-serif;"
OR, GR, YE, GN = '#df5c16', '#53565a', '#ffc845', '#007a55'
W = 720

def td(c, style='', **a):
    at = ''.join(f' {k}="{v}"' for k, v in a.items())
    return f'<td{at} style="{FF}{style}">{c}</td>'

def bar(v, maxv, color, w=260):
    px = max(2, round(w * v / maxv))
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="{w}" style="border-collapse:collapse"><tr>'
            f'<td width="{px}" height="14" bgcolor="{color}" style="background:{color};font-size:0;line-height:0">&nbsp;</td>'
            f'<td width="{w-px}" height="14" bgcolor="#f1f1f1" style="background:#f1f1f1;font-size:0;line-height:0">&nbsp;</td></tr></table>')

def kpi(label, value, sub, top=OR, bg='#f7f7f7'):
    return (f'<td width="25%" valign="top" bgcolor="{bg}" style="{FF}background:{bg};border-top:4px solid {top};padding:12px 12px 12px" align="right">'
            f'<div style="{FF}font-size:12px;color:#666">{label}</div>'
            f'<div style="{FF}font-size:22px;font-weight:bold;color:#222;line-height:30px">{value}</div>'
            f'<div style="{FF}font-size:11px;color:#777">{sub}</div></td>')

def section(title):
    return (f'<tr><td style="{FF}padding:22px 24px 6px" align="right">'
            f'<div style="{FF}font-size:17px;font-weight:bold;color:#222;border-right:4px solid {OR};padding-right:10px">{title}</div></td></tr>')

lines = sorted(P['lines'], key=lambda l: -l['v'])
mx = lines[0]['v']
line_rows = ''.join(
    f'<tr>{td(E(l["k"]), "font-size:13px;color:#222;padding:7px 8px;border-bottom:1px solid #eeeeee", align="right")}'
    f'<td style="padding:7px 8px;border-bottom:1px solid #eeeeee" align="right">{bar(l["v"], mx, OR if l["grp"] == "po" else GR, 200)}</td>'
    f'{td(f0(l["v"]), "font-size:13px;font-weight:bold;color:#222;padding:7px 8px;border-bottom:1px solid #eeeeee;white-space:nowrap", align="left")}'
    f'{td(f"{100*l["v"]/T:.1f}%", "font-size:12px;color:#777;padding:7px 8px;border-bottom:1px solid #eeeeee", align="left")}</tr>' for l in lines)

top = P['po_rows'][:5]
top_rows = ''.join(
    f'<tr>{td(p["po"], "font-size:12px;color:#222;padding:6px 8px;border-bottom:1px solid #eeeeee;white-space:nowrap", align="right")}'
    f'{td(E(p["sup"]) + f"<div style=\"font-size:11px;color:#6b6b6b\">{E(p["desc"][:60])}</div>", "font-size:12px;color:#222;padding:6px 8px;border-bottom:1px solid #eeeeee", align="right")}'
    f'{td(f0(p["v"]), "font-size:12px;color:#444;padding:6px 8px;border-bottom:1px solid #eeeeee", align="left")}'
    f'{td(f0(p["sav"]), "font-size:12px;font-weight:bold;color:" + GN + ";padding:6px 8px;border-bottom:1px solid #eeeeee", align="left")}</tr>' for p in top)

X = P['cmp25']; HO, AG = P['horus'], P['agora']
SU, SW = P['sus'], P['swot']
TH = "font-size:12px;font-weight:bold;color:#444;padding:6px 8px;border-bottom:2px solid " + OR
TC = "font-size:12px;color:#222;padding:6px 8px;border-bottom:1px solid #eeeeee;vertical-align:top"
def tbl(head, rows, aligns):
    h = ''.join(td(x, TH, bgcolor="#f7f7f7", align=a) for x, a in zip(head, aligns))
    r = ''.join('<tr>' + ''.join(td(c, TC, align=a) for c, a in zip(row, aligns)) + '</tr>' for row in rows)
    return f'<tr><td style="padding:4px 24px 0"><table role="presentation" dir="rtl" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse"><tr>{h}</tr>{r}</table></td></tr>'
def kcell(k):
    if k['_c']:
        lab, val, chg, good = k['_c']; c = GN if good else '#b5470e'
        return f'{lab}: {val} · <b style="color:{c}">{"زيادة" if "+" in chg else "انخفاض"} {chg.replace("+", "").replace("−", "")}</b>'
    return E(k.get('sub') or '')
kpi_rows = [[f'<b>{E(k["k"])}</b><div style="font-size:11px;color:#6b6b6b">{E(k["note"])}</div>', f'<b>{k["_v"]}</b> {E(k["_u"])}', kcell(k), k['_t'] or '—'] for k in P['kpi']]
QN = {'S': ('نقاط القوة', GN), 'W': ('نقاط الضعف', '#b5470e'), 'O': ('الفرص', GN), 'T': ('التهديدات', '#b5470e')}
swot_rows = [[f'<b style="color:{QN[q][1]}">{QN[q][0]}</b>', f'<b>{E(x["h"])}</b> ({E(x["fig"])} {E(x["figs"])})<div style="font-size:11px;color:#555">{E(x["why"])}</div>'] for q in 'SWOT' for x in SW[q]]
tows_rows = [[f'<b>{t["code"]}</b> {E(t["name"])}', E(t['act']), f'أولوية {t["prio"]}'] for t in P['tows']]
prio_html = ''.join(f'<b>{p["id"]}. {E(p["t"])}</b><br>' + '<br>'.join('• ' + E(a) for a in p['acts']) + f'<br><span style="color:#6b6b6b">المسؤول: {E(p["owner"])} · التوقيت: {E(p["timing"])} (مقترح)</span><br>' + '<br>'.join(f'– {E(k["k"])}: الحالي {E(k["now"])} ← المستهدف {E(k["tgt"])} (مقترح)' for k in p['kpis']) + '<br><br>' for p in P['prio'])
ar_tot = L['ar_inc']['v'] + L['ar_sur']['v']

def card(title, big, rows):
    r = ''.join(f'<div style="{FF}font-size:12px;color:#555;line-height:19px">{x}</div>' for x in rows)
    return (f'<td width="33%" valign="top" style="{FF}border:1px solid #e3e3e3;padding:12px" align="right">'
            f'<div style="{FF}font-size:13px;font-weight:bold;color:#222">{title}</div>'
            f'<div style="{FF}font-size:22px;font-weight:bold;color:{OR};line-height:32px">{big}</div>{r}</td>')

_k = next(p for p in P['po_rows'] if p['po'] == '4/2026')
def _story(t, big, before, after):
    return f'''<tr>{td(f'<b style="color:#222">{t}</b><br><span style="color:#6b6b6b">قبل:</span> {before}<br><span style="color:#6b6b6b">بعد:</span> {after}', "font-size:13px;line-height:22px;color:#444;padding:9px 8px;border-bottom:1px solid #e3e3e3", align="right")}{td(big, "font-size:16px;font-weight:bold;color:" + OR + ";padding:9px 8px;border-bottom:1px solid #e3e3e3;white-space:nowrap", align="left", valign="top")}</tr>'''
story_rows = (_story('المنافسة: رخص Kaspersky (1,000 رخصة)', f0(_k['sav']), f"متوسط عرضي {_k['alt']}: {f0(_k['alt_v'])} جنيه", f"{_k['sup']} بـ {f0(_k['win_v'])} جنيه، وسعر الرخصة 887 زي 2025 · وفر {100*_k['sav']/_k['alt_v']:.1f}% من متوسط العروض")
  + _story('إعادة التفاوض: عقد حورس الجديد', f0(HO['year']) + '<br><span style="font-size:11px;color:#6b6b6b;font-weight:normal">في السنة</span>', 'تجديد العقد القديم: زيادة 10% سنويًا والنسخة الزيادة 3.00 جنيه', f"أسعار 2026 ثابتة، زيادة 9%، النسخة 2.20، وحق إنهاء بإخطار 3 شهور · {f0(HO['five'])} جنيه على 5 سنوات")
  + _story('خفض تكلفة الخدمة: أرامكس', f0(ar_tot), f"يناير–مارس: الرسوم الإضافية {P['r_q1']*100:.1f}% من الأجرة، والشحنة {P['ar_per_q1']:.0f} جنيه", f"من أبريل: الرسوم {P['r_mid']*100:.1f}% ثم {P['r_last']*100:.1f}%، والشحنة {P['ar_per_after']:.0f} جنيه على {f0(P['ar_ship'])} شحنة"))
body = f'''<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><title>وفر المشتريات 2026</title>
<!--[if mso]><style>table,td,div,p{{font-family:Tahoma,Arial,sans-serif !important}}</style><![endif]--></head>
<body dir="rtl" style="margin:0;padding:0;background:#ffffff">
<table role="presentation" dir="rtl" width="{W}" align="center" cellpadding="0" cellspacing="0" border="0" style="width:{W}px;border-collapse:collapse;direction:rtl">
<tr><td bgcolor="{GR}" style="{FF}background:{GR};padding:20px 24px 18px" align="right">
 <div style="{FF}font-size:13px;color:{YE}">بدايتي للتمويل متناهي الصغر · إدارة المشتريات · {P["period"]} · البيانات حتى 30/11/2026</div>
 <div style="{FF}font-size:24px;font-weight:bold;color:#ffffff;line-height:36px;margin-top:4px">وفّرنا <span style="color:{YE}">{f0(T)}</span> جنيه في 2026</div>
 <div style="{FF}font-size:14px;color:#e6e6e6;line-height:22px">تعادل <b style="color:#ffffff">{100*T/P["spend"]:.1f}%</b> من إجمالي المدفوعات المُدارة ({P["spend"]/1e6:,.2f} مليون جنيه)</div>
 <div style="{FF}font-size:16px;font-weight:bold;color:#ffffff;line-height:26px;margin-top:8px;border-right:4px solid {YE};padding-right:10px">كل <span style="color:{YE}">100</span> جنيه عدّت على المشتريات وفّرت <span style="color:{YE}">{100*T/P["spend"]:.1f}</span> جنيه</div></td></tr>
<tr><td height="5" bgcolor="{OR}" style="background:{OR};font-size:0;line-height:0;height:5px">&nbsp;</td></tr>
<tr><td style="{FF}padding:18px 24px 4px;font-size:14px;line-height:24px;color:#333" align="right">
السادة الأفاضل،<br>تحية طيبة وبعد،<br>
يسعدنا عرض نتائج وفر إدارة المشتريات عن الفترة {P["period"]}. تحقق الوفر من مصدرين: المنافسة والخصومات والتفاوض على <b>{P["po_sav_n"]}</b> أمر شراء، وإعادة ترتيب عقود الخدمات المتكررة مع أرامكس وحورس وأجورا.</td></tr>
<tr><td style="padding:10px 18px 0"><table role="presentation" dir="rtl" width="100%" cellpadding="0" cellspacing="6" border="0"><tr>
 {kpi("إجمالي الوفر", f0(T), f"جنيه · منها {f0(SU['est'])} وفر مقدّر ({SU['est_sh']*100:.1f}%)", GN, "#effaf5")}
 {kpi("وفر أوامر الشراء", f0(gp), f"{100*gp/P['po_value']:.1f}% من قيمة الأوامر")}
 {kpi("وفر العقود والخدمات", f0(gc), "أرامكس · حورس · أجورا")}
 {kpi("نسبة وفر المنافسة", f"{P['rate']*100:.2f}%", f"{L['comp']['n']} أمر بكشوف مقارنة")}
</tr></table></td></tr>
{section("الوفر حسب البند")}
<tr><td style="padding:4px 24px 0"><table role="presentation" dir="rtl" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse">
 {line_rows}
 <tr>{td("إجمالي الوفر 2026", "font-size:14px;font-weight:bold;color:#ffffff;padding:9px 8px", bgcolor=OR, colspan="2", align="right")}
 {td(f0(T), "font-size:14px;font-weight:bold;color:#ffffff;padding:9px 8px", bgcolor=OR, align="left")}{td("100%", "font-size:12px;color:#ffffff;padding:9px 8px", bgcolor=OR, align="left")}</tr>
</table>
<div style="{FF}font-size:11px;color:#6b6b6b;padding-top:6px">البرتقالي: أوامر الشراء ({f0(gp)} جنيه) · الرمادي: العقود والخدمات ({f0(gc)} جنيه)</div></td></tr>
{section("أكبر 5 أوامر شراء وفرًا")}
<tr><td style="padding:4px 24px 0"><table role="presentation" dir="rtl" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse">
 <tr>{td("الأمر", "font-size:12px;font-weight:bold;color:#444;padding:6px 8px;border-bottom:2px solid " + OR, bgcolor="#f7f7f7", align="right")}{td("المورد والطلب", "font-size:12px;font-weight:bold;color:#444;padding:6px 8px;border-bottom:2px solid " + OR, bgcolor="#f7f7f7", align="right")}
 {td("قيمة الأمر", "font-size:12px;font-weight:bold;color:#444;padding:6px 8px;border-bottom:2px solid " + OR, bgcolor="#f7f7f7", align="left")}{td("الوفر", "font-size:12px;font-weight:bold;color:#444;padding:6px 8px;border-bottom:2px solid " + OR, bgcolor="#f7f7f7", align="left")}</tr>
 {top_rows}</table></td></tr>
{section("ثلاث قصص نجاح")}
<tr><td style="padding:4px 24px 0"><table role="presentation" dir="rtl" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse">
 {story_rows}</table></td></tr>
{section("العقود والخدمات")}
<tr><td style="padding:4px 18px 0"><table role="presentation" dir="rtl" width="100%" cellpadding="0" cellspacing="6" border="0"><tr>
 {card("أرامكس", f0(ar_tot), [f"تثبيت الأسعار الأساسية طوال 2026: {f0(L['ar_inc']['v'])}", f"خفض الرسوم الإضافية: {f0(L['ar_sur']['v'])}", f"(نسبة الرسوم من {P['r_q1']*100:.1f}% إلى {P['r_last']*100:.1f}%)", f"متوسط الشحنة {P['ar_per_q1']:.0f} ← {P['ar_per_after']:.0f} جنيه"])}
 {card("حورس (ماكينات التصوير)", f0(HO["oct_dec"]), ["عقد جديد 5 سنوات من 01/10/2026 بأسعار 2026", f"وفر {f0(HO['year'])} جنيه في السنة", f"أثر العقد على 5 سنوات {f0(HO['five'])} جنيه"])}
 {card("أجورا (المشروبات)", f0(AG["saved"]), ["إنهاء العقد بعد فاتورة سبتمبر", f"متوسط الفاتورة {f0(AG['avg'])} جنيه شهريًا", f"وفر {f0(AG['year'])} جنيه في السنة"])}
</tr></table></td></tr>
{section("سجل عقود الموردين والتزامهم")}
{tbl(["المورد", "الحالة", "المدفوع 2026", "وفر 2026", "الإجراء القادم"], [[f"<b>{E(r['sup'])}</b><br><span style='font-size:11px;color:#6b6b6b'>{E(r['svc'])} · {E(r['term'])}</span>", E(r['status']), f0(r['paid']), f0(r['sav']) if r['sav'] else '—', E(r['nxt']) + ('' if r['nxt'] == 'لا يوجد' else ' (مقترح)')] for r in P['contracts_reg']], ["right", "right", "left", "left", "right"])}
<tr><td style="{FF}padding:8px 24px 0;font-size:13px;line-height:22px;color:#333" align="right"><b>التزام الموردين:</b> {E(P['compliance']['t'])} {E(P['compliance']['reg'])} ومؤشر 2027 المقترح: {E(P['compliance']['kpi'])}، والمستهدف يُحدد بعد قياس خط الأساس.<br><b>صافي الوفر بعد خصم تكاليف الخروج:</b> <b style="color:{GN}">{f0(P['net']['net'])}</b> جنيه. تكاليف الخروج 0 جنيه: {E(P['net']['t'])}<br><b>تكلفة تم تجنبها بعقد حورس (داخل إجمالي الوفر):</b> <b style="color:{GN}">{f0(P['avoid']['in_total'])}</b> جنيه عن يناير–نوفمبر (سنويًا {P['avoid']['lo']/1e6:.1f} – {P['avoid']['hi']/1e6:.1f} مليون). {E(P['avoid']['t'])} الملكية الذاتية {P['avoid']['own_lo']/1e6:.1f} – {P['avoid']['own_hi']/1e6:.1f} مليون في السنة مقابل عقد حورس {P['avoid']['horus']/1e6:.1f} مليون. {E(P['avoid']['method'])} {E(P['avoid']['assume'])} {E(P['avoid']['sep'])}</td></tr>
{section("مقارنة بسنة 2025")}
<tr><td style="{FF}padding:4px 24px 0;font-size:13px;line-height:23px;color:#333" align="right">
• شحن أرامكس في نفس الـ{X["aramex_months"]} شهور: <b>{f0(X["aramex25"])}</b> في 2025 مقابل <b>{f0(X["aramex26"])}</b> في 2026 (أقل <b style="color:{GN}">{(1-X["aramex26"]/X["aramex25"])*100:.0f}%</b>).<br>
• متوسط فاتورة المشروبات الشهرية: <b>{f0(X["agora25"])}</b> ← <b>{f0(X["agora26"])}</b> جنيه (أقل <b style="color:{GN}">{(1-X["agora26"]/X["agora25"])*100:.0f}%</b>).<br>
• المدفوعات المغطاة بأوامر شراء: <b>{X["cov25"]*100:.0f}%</b> ← <b>{X["cov26"]*100:.0f}%</b>.</td></tr>
{section("الالتزام بلائحة المشتريات والأعمال")}
<tr><td style="{FF}padding:4px 24px 0;font-size:13px;line-height:23px;color:#333" align="right">
• <b>{P["reg"]["q3_n"]}</b> أمر شراء بثلاث عروض أو أكتر حسب لائحة المشتريات والأعمال (نوفمبر 2024) وفّروا <b>{f0(P["reg"]["q3_sav"])}</b> جنيه، <b style="color:{GN}">{P["reg"]["q3_sav"]/P["total"]*100:.0f}%</b> من الوفر.<br>
• <b>{P["reg"]["big_n"]}</b> أمر فوق 100 ألف جنيه (<b>{P["reg"]["big_sh"]*100:.0f}%</b> من قيمة الأوامر) خاضعة لاعتماد الرئيس التنفيذي حسب المادة 9.</td></tr>
{section("مؤشرات أداء المشتريات 2026")}
{tbl(["المؤشر", "2026", "المقارنة", "مستهدف 2027"], kpi_rows, ["right", "left", "right", "left"])}
<tr><td style="{FF}padding:4px 24px 0;font-size:11px;color:#6b6b6b" align="right">المستهدف مكتوب بس للمؤشرات اللي خطوات 2027 حددت لها رقم.</td></tr>
{section("أساس قياس الوفر")}
{tbl(["أساس القياس", "الوفر", "النسبة", "الإثبات"], [[f"<b>{E(b['k'])}</b>", f0(b['v']), f"{b['v']/T*100:.1f}%", E(b['ev'])] for b in P['basis']], ["right", "left", "left", "right"])}
<tr><td style="{FF}padding:4px 24px 0;font-size:12px;color:#333" align="right">مدعوم بمستند مباشر <b style="color:{GN}">{f0(SU["doc"])}</b> ({SU["doc_sh"]*100:.1f}%) · تكلفة تم تجنبها بعقد حورس (حساب معلن) <b>{f0(SU["own"])}</b> ({SU["own_sh"]*100:.1f}%) · {E(SU["est_lbl"])} <b>{f0(SU["est"])}</b> ({SU["est_sh"]*100:.1f}%) {"على أمر واحد ليس له ملف" if SU["est_n"] == 1 else f'على {SU["est_n"]} أوامر ليس لها ملف'} في فولدر المعاملات.</td></tr>
{section("تحليل SWOT للمشتريات 2026")}
{tbl(["", "البند ولماذا يهم"], swot_rows, ["right", "right"])}
{section("مصفوفة TOWS: من التحليل إلى الإجراء")}
{tbl(["التقاطع", "الإجراء", "الأولوية"], tows_rows, ["right", "right", "right"])}
{section("أولويات المشتريات 2027")}
<tr><td style="{FF}padding:4px 24px 0;font-size:13px;line-height:22px;color:#333" align="right">{prio_html}الأثر السنوي المتوقع للعقود من 2027: <b>{f0(SU["recur_year"])}</b> جنيه (حورس + أجورا)، أثر سنة كاملة.</td></tr>
<tr><td style="{FF}padding:18px 24px 6px;font-size:11px;line-height:18px;color:#6b6b6b" align="right">
طريقة الاحتساب: المنافسة = متوسط العروض المنافسة في كشف المقارنة − العرض المعتمد (بدون العروض الناقصة أو الأعلى من المعتمد بأكتر من مرة ونص) · خصم القائمة = سعر القائمة في عرض المورد − السعر المعتمد (بسكو وسدرة) · الأوامر بلا ملف = قيمتها × نسبة وفر المنافسة المحققة {P["rate"]*100:.2f}% · الأوامر المباشرة (مادة 20) بدون وفر · التفاوض = أول عرض − السعر النهائي · أرامكس من تقارير الشحن الشهرية · حورس وأجورا من العقود والفواتير.<br>
مرفق ملف Excel بالتفاصيل الكاملة ونسخة الطباعة A3.</td></tr>
<tr><td style="{FF}padding:12px 24px 22px;font-size:14px;line-height:24px;color:#333" align="right">وتفضلوا بقبول وافر الاحترام،<br><b>إدارة المشتريات</b><br>بدايتي للتمويل متناهي الصغر</td></tr>
</table></body></html>'''
# Outlook ignores CSS bidi isolation: pin each percentage left-to-right with LRM marks (text only, not style values)
import re as _re
body = _re.sub(r'(?<=[\s>(])(\d[\d,.]*%)', '\u200e\\1\u200e\u200f', body)
open('out/email.html', 'w', encoding='utf-8').write(body)

msg = EmailMessage()
msg['Subject'] = f'وفر إدارة المشتريات 2026: {f0(T)} جنيه'
msg['X-Unsent'] = '1'
msg.set_content(f'وفر إدارة المشتريات 2026: {f0(T)} جنيه ({P["period"]}).')
msg.add_alternative(body, subtype='html')
import os
for fn, path, mt in [('تقرير وفر المشتريات 2026 - A3.pdf', 'out/a3.pdf', ('application', 'pdf')),
                     ('وفر المشتريات 2026.xlsx', 'out/وفر المشتريات 2026.xlsx', ('application', 'vnd.openxmlformats-officedocument.spreadsheetml.sheet'))]:
    if os.path.exists(path): msg.add_attachment(open(path, 'rb').read(), maintype=mt[0], subtype=mt[1], filename=fn)
open('out/email.eml', 'wb').write(bytes(msg))
print('ok', len(body))
