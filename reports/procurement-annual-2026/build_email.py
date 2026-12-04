"""Outlook 2019-safe email: table layout, inline CID images of the two A3 pages, A3 PDF attached.
Opens in Outlook as an unsent draft (X-Unsent: 1)."""
import json, html
from email.message import EmailMessage
from email.utils import make_msgid
from PIL import Image

D = json.load(open('data.json', encoding='utf-8'))
po, rc, reg, ar = D['po'], D['rc'], D['reg'], D['aramex_sum']
total_sav = json.load(open('out/savings_total.json'))['total']

def sm(v):
    return f'{v/1e6:,.2f} مليون' if v >= 1e6 else f'{v/1e3:,.0f} ألف'

imgs = []
for i in (1, 2):
    im = Image.open(f'out/page{i}@2x.png').convert('RGB')
    im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
    p = f'out/email-page{i}.png'; im.save(p, optimize=True); imgs.append(p)

cids = [make_msgid(domain='bedayti.local') for _ in imgs]
F = 'font-family:Arial,Tahoma,sans-serif;'
kp = [('إجمالي المدفوعات المُدارة', sm(rc['total'])), ('أوامر شراء صادرة', f'{po["issued"]} أمر · {sm(po["issued_value"])}'),
      ('إجمالي الوفر', f'{total_sav:,.0f} جنيه'), ('سجل الموردين', f'{reg["n"]} مورد · {reg["complete"]} مكتمل البيانات')]
kpi_cells = ''.join(f'''<td width="25%" valign="top" style="border-top:4px solid #df5c16;background:#f9f9f9;padding:10px 12px;{F}">
<div style="font-size:12px;color:#666;{F}">{html.escape(a)}</div><div style="font-size:18px;font-weight:bold;color:#222;{F}">{html.escape(b)}</div></td>''' for a, b in kp)

body = f'''<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">
<!--[if mso]><style>table,td,div,p{{font-family:Arial,sans-serif !important}}</style><![endif]--></head>
<body dir="rtl" style="margin:0;padding:0;background:#ffffff">
<table role="presentation" dir="rtl" width="1000" align="center" cellpadding="0" cellspacing="0" border="0" style="width:1000px;border-collapse:collapse">
<tr><td style="background:#53565a;padding:18px 24px;{F}" align="right">
<div style="font-size:13px;color:#ffc845;{F}">تقرير مجهودات إدارة المشتريات · 2026</div>
<div style="font-size:22px;font-weight:bold;color:#ffffff;{F}">أدرنا {sm(rc["total"])} جنيه من المدفوعات، {100*rc["po_v"]/rc["total"]:.0f}% منها بأوامر شراء موثقة</div></td></tr>
<tr><td style="height:5px;line-height:5px;font-size:0;background:#df5c16">&nbsp;</td></tr>
<tr><td style="padding:16px 24px 6px;font-size:14px;line-height:24px;color:#333;{F}" align="right">
السادة الأفاضل،<br>تحية طيبة وبعد،<br>
مرفق تقرير مجهودات إدارة المشتريات عن الفترة من يناير حتى نوفمبر 2026. التقرير بالكامل معروض أدناه، ونسخة الطباعة بحجم A3 مرفقة بصيغة PDF.</td></tr>
<tr><td style="padding:8px 24px"><table role="presentation" dir="rtl" width="100%" cellpadding="0" cellspacing="6" border="0"><tr>{kpi_cells}</tr></table></td></tr>
<tr><td style="padding:8px 24px" align="center"><img src="cid:{cids[0][1:-1]}" width="952" style="display:block;width:952px;height:auto;border:1px solid #dddddd" alt="تقرير مجهودات المشتريات - صفحة 1"></td></tr>
<tr><td style="padding:8px 24px" align="center"><img src="cid:{cids[1][1:-1]}" width="952" style="display:block;width:952px;height:auto;border:1px solid #dddddd" alt="تقرير مجهودات المشتريات - صفحة 2"></td></tr>
<tr><td style="padding:12px 24px 20px;font-size:14px;line-height:24px;color:#333;{F}" align="right">وتفضلوا بقبول وافر الاحترام،<br><b>إدارة المشتريات</b><br>بدايتي للتمويل متناهي الصغر</td></tr>
</table></body></html>'''

msg = EmailMessage()
msg['Subject'] = 'تقرير مجهودات إدارة المشتريات 2026'
msg['X-Unsent'] = '1'
msg.set_content('مرفق تقرير مجهودات إدارة المشتريات 2026 (يناير – نوفمبر). نسخة الطباعة A3 مرفقة PDF.')
msg.add_alternative(body, subtype='html')
html_part = msg.get_payload()[1]
for p, cid in zip(imgs, cids):
    html_part.add_related(open(p, 'rb').read(), 'image', 'png', cid=cid, filename=p.split('/')[-1])
msg.add_attachment(open('out/report-A3.pdf', 'rb').read(), maintype='application', subtype='pdf', filename='تقرير مجهودات المشتريات 2026 - A3.pdf')
open('out/email-outlook.eml', 'wb').write(bytes(msg))
open('out/email-outlook.html', 'w', encoding='utf-8').write(body.replace(f'cid:{cids[0][1:-1]}', 'email-page1.png').replace(f'cid:{cids[1][1:-1]}', 'email-page2.png'))
import os; print({f: os.path.getsize('out/'+f) for f in os.listdir('out')})
