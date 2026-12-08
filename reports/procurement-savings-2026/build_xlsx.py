"""Excel savings workbook (Bedayti identity). Every total is a live formula over the detail rows,
so the file reconciles itself. Reads pack.json only."""
import json, math
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference, PieChart
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import DataBarRule
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.table import Table, TableStyleInfo

P = json.load(open('pack.json', encoding='utf-8'))
M = P['months']
OR, GR, YE, GN, LT = 'DF5C16', '53565A', 'FFC845', '00C389', 'F4F4F4'
FN = 'Arial'

def F(sz=10, b=False, c='222222'): return Font(name=FN, size=sz, bold=b, color=c)
def fill(c): return PatternFill('solid', start_color=c, end_color=c)
thin = Side(style='thin', color='DDDDDD')
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
R = Alignment(horizontal='right', vertical='center', wrap_text=True, readingOrder=2, indent=1)
C = Alignment(horizontal='center', vertical='center', wrap_text=True)
NUM = '#,##0;[Red]-#,##0'
PCT = '0.0%'

wb = Workbook()

def sheet(title, widths, tab=OR):
    ws = wb.create_sheet(title)
    ws.sheet_view.rightToLeft = True
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = tab
    for i, w in enumerate(widths, 1): ws.column_dimensions[CL(i)].width = w
    return ws

def band(ws, title, sub, ncol):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncol)
    c = ws.cell(1, 1, title); c.font = F(18, True, 'FFFFFF'); c.alignment = R
    c = ws.cell(2, 1, sub); c.font = F(10, False, YE); c.alignment = R
    for r in (1, 2):
        for k in range(1, ncol + 1): ws.cell(r, k).fill = fill(GR)
    ws.row_dimensions[1].height = 34; ws.row_dimensions[2].height = 20
    for k in range(1, ncol + 1): ws.cell(3, k).fill = fill(OR)
    ws.row_dimensions[3].height = 4

def header(ws, row, cols):
    for k, h in enumerate(cols, 1):
        c = ws.cell(row, k, h); c.font = F(10, True, 'FFFFFF'); c.fill = fill(GR); c.alignment = C; c.border = BOX
    ws.row_dimensions[row].height = 30

def body(c, fmt=None, bold=False, al=R):
    c.font = F(10, bold); c.alignment = al; c.border = BOX
    if fmt: c.number_format = fmt

lines_ = {l['id']: l for l in P['lines']}
# ======================= detail: PO savings
po = sheet('وفر أوامر الشراء', [11, 12, 30, 16, 46, 15, 20, 15, 22, 15, 15, 10])
band(po, 'وفر أوامر الشراء 2026', f'{P["po_sav_n"]} أمر شراء · يناير – نوفمبر 2026 · مرتبة من الأعلى وفرًا', 12)
po['A4'] = 'نسبة وفر المنافسة المحققة'; po['A4'].font = F(10, True); po['A4'].alignment = R
po.merge_cells('A4:C4')
po['D4'] = P['rate']; po['D4'].number_format = '0.00%'; po['D4'].font = F(11, True, OR)
po['E4'] = f'وفر المنافسة على {lines_["comp"]["n"]} أمر (متوسط العروض المنافسة − المعتمد) ÷ قيمة العروض المعتمدة فيها'; po['E4'].font = F(9, False, '6B6B6B'); po['E4'].alignment = R
cols = ['رقم الأمر', 'التاريخ', 'المورد', 'البند', 'تفاصيل الطلب', 'قيمة الأمر', 'طريقة الوفر', 'العرض المعتمد', 'أساس المقارنة', 'قيمة الأساس', 'الوفر', 'نسبة الوفر']
header(po, 6, cols)
KIND = {'comp': 'المنافسة بين العروض', 'rate': 'وفر مقدّر (متوسط نسبة المنافسة)', 'list': 'خصم من سعر القائمة', 'nego': 'تفاوض مباشر', 'direct': 'أمر مباشر (مادة 20) بدون وفر'}
r0 = 7
for i, p in enumerate(P['po_rows']):
    r = r0 + i
    import datetime as _dt
    vals = [p['po'], _dt.datetime.strptime(p['date'], '%Y-%m-%d'), p['sup'], p['cat'], p['desc'], p['v'], KIND[p['kind']], p.get('win_v'), (('متوسط: ' if p.get('alt_k', 1) > 1 else '') + p['alt']) if p.get('alt') else None, p.get('alt_v')]
    for k, v in enumerate(vals, 1):
        c = po.cell(r, k, v); body(c, NUM if k in (6, 8, 10) else ('yyyy/mm/dd' if k == 2 else None), al=C if k in (1, 2) else R)
    f = f'=F{r}*$D$4' if p['kind'] == 'rate' else (0 if p['kind'] == 'direct' else f'=J{r}-H{r}')
    body(po.cell(r, 11, f), NUM, True)
    body(po.cell(r, 12, f'=IF(H{r}="",K{r}/(F{r}+K{r}),K{r}/J{r})'), PCT, al=C)
    if i % 2: [setattr(po.cell(r, k), 'fill', fill('FAFAFA')) for k in range(1, 13)]
rl = r0 + len(P['po_rows']) - 1
rt = rl + 1
po.cell(rt, 1, 'الإجمالي'); po.merge_cells(start_row=rt, start_column=1, end_row=rt, end_column=5)
for k in range(1, 13): po.cell(rt, k).fill = fill(OR); po.cell(rt, k).font = F(11, True, 'FFFFFF'); po.cell(rt, k).alignment = R
po.cell(rt, 6, f'=SUM(F{r0}:F{rl})').number_format = NUM
po.cell(rt, 11, f'=SUM(K{r0}:K{rl})').number_format = NUM
po.cell(rt, 12, f'=K{rt}/(F{rt}+K{rt})').number_format = PCT
po.conditional_formatting.add(f'K{r0}:K{rl}', DataBarRule(start_type='min', end_type='max', color=OR))
po.freeze_panes = 'A7'
po.auto_filter.ref = f'A6:L{rl}'
PO_RNG = dict(first=r0, last=rl, total=rt)

# ======================= detail: contracts
ct = sheet('وفر العقود', [14, 14, 11, 14, 16, 12, 14, 16, 14, 14, 14], tab=GR)
band(ct, 'وفر العقود والخدمات المتكررة 2026', 'أرامكس · حورس · أجورا', 11)
ct['A5'] = 'أرامكس: فواتير يناير – نوفمبر 2026'; ct['A5'].font = F(12, True, OR); ct['A5'].alignment = R
header(ct, 6, ['الشهر', 'رقم الفاتورة', 'الشحنات', 'الأجرة الأساسية', 'الرسوم الإضافية', 'نسبة الرسوم', 'الضريبة', 'إجمالي الفاتورة', 'متوسط الشحنة', 'تثبيت الأسعار (10%)', 'خفض الرسوم'])
a0 = 7
for i, a in enumerate(P['aramex']):
    r = a0 + i
    vals = [M[a['m'] - 1], str(a['inv']), a['ship'], a['base'], a['other']]
    for k, v in enumerate(vals, 1): body(ct.cell(r, k, v), NUM if k >= 3 else None, al=C if k <= 2 else R)
    body(ct.cell(r, 6, f'=E{r}/D{r}'), PCT, al=C)
    body(ct.cell(r, 7, a['tax']), NUM)
    body(ct.cell(r, 8, a['tot']), NUM)
    body(ct.cell(r, 9, f'=H{r}/C{r}'), '#,##0.0')
    body(ct.cell(r, 10, f'=H{r}*$C$22'), NUM, True)
    body(ct.cell(r, 11, 0 if a['m'] <= 3 else f'=(D{r}*$C$20-E{r})*(1+$G$22)'), NUM, True)
al_ = a0 + len(P['aramex']) - 1
at = al_ + 1
ct.cell(at, 1, 'الإجمالي')
for k in range(1, 12): ct.cell(at, k).fill = fill(OR); ct.cell(at, k).font = F(10, True, 'FFFFFF'); ct.cell(at, k).alignment = R
for col in 'CDEGHJK': ct[f'{col}{at}'] = f'=SUM({col}{a0}:{col}{al_})'; ct[f'{col}{at}'].number_format = NUM
ct[f'F{at}'] = f'=E{at}/D{at}'; ct[f'F{at}'].number_format = PCT
ct[f'I{at}'] = f'=H{at}/C{at}'; ct[f'I{at}'].number_format = '#,##0.0'
assert at == 18
ct['A20'] = 'نسبة الرسوم الإضافية يناير–مارس'; ct.merge_cells('A20:B20'); ct['A20'].font = F(10, True); ct['A20'].alignment = R
ct['C20'] = f'=SUM(E{a0}:E{a0+2})/SUM(D{a0}:D{a0+2})'; ct['C20'].number_format = PCT; ct['C20'].font = F(11, True, OR)
ct['D20'] = 'خفض الرسوم = (الأجرة الأساسية × نسبة يناير–مارس − الرسوم الفعلية) × 1.14 ضريبة، من أبريل'; ct['D20'].font = F(9, False, '6B6B6B'); ct.merge_cells('D20:K20'); ct['D20'].alignment = R
ct['A21'] = 'تثبيت الأسعار = زيادة 10% السنوية في عقد 15/06/2025 لم تُطبق على فواتير 2026'; ct.merge_cells('A21:K21'); ct['A21'].font = F(9, False, '6B6B6B'); ct['A21'].alignment = R
ct['A22'] = 'افتراضات الحساب: الزيادة السنوية المتجنبة'; ct.merge_cells('A22:B22'); ct['A22'].font = F(10, True); ct['A22'].alignment = R
ct['C22'] = 0.10; ct['C22'].number_format = '0%'; ct['C22'].font = F(11, True, OR)
ct['E22'] = 'ضريبة القيمة المضافة'; ct.merge_cells('E22:F22'); ct['E22'].font = F(10, True); ct['E22'].alignment = R
ct['G22'] = 0.14; ct['G22'].number_format = '0%'; ct['G22'].font = F(11, True, OR)
ct.conditional_formatting.add(f'K{a0+3}:K{al_}', DataBarRule(start_type='num', start_value=0, end_type='max', color=GN))

ct['A24'] = 'حورس: عقد ماكينات التصوير الجديد (27/09/2026)'; ct['A24'].font = F(12, True, OR); ct['A24'].alignment = R
rows = [('وفر سنوي بتثبيت أسعار 2026 بدل زيادة 10%', P['horus']['year']),
        ('شهور 2026 تحت العقد الجديد (أكتوبر ونوفمبر)', 2),
        ('وفر 2026', '=B25*B26/12'),
        ('أثر العقد على 5 سنوات (01/10/2026 – 30/09/2031)', round(P['horus']['five'], 2))]
for i, (k, v) in enumerate(rows):
    r = 25 + i
    ct.cell(r, 1, k); ct.merge_cells(start_row=r, start_column=1, end_row=r, end_column=1)
    body(ct.cell(r, 1), bold=True); body(ct.cell(r, 2, v), NUM, i == 2)
ct.column_dimensions['A'].width = 44
ct['C28'] = 'الأسعار ثابتة (1,045 و1,870 جنيه للماكينة)، النسخة الزيادة لزيروكس A3 من 3.00 إلى 2.20، زيادة سنوية 9% بدل 10%، وحق إنهاء بإخطار 3 شهور'
ct.merge_cells('C28:K28'); ct['C28'].font = F(9, False, '6B6B6B'); ct['C28'].alignment = R

ct['A31'] = 'أجورا: إنهاء عقد ماكينة المشروبات'; ct['A31'].font = F(12, True, OR); ct['A31'].alignment = R
rows = [('متوسط الفاتورة الشهرية 2026', P['agora']['avg']), ('شهور بعد الإنهاء (أكتوبر–نوفمبر)', 2), ('وفر 2026', '=B32*B33'), ('الوفر على سنة كاملة', P['agora']['year'])]
for i, (k, v) in enumerate(rows):
    r = 32 + i
    body(ct.cell(r, 1, k), bold=True); body(ct.cell(r, 2, v), NUM, i == 2)

# ======================= summary
sm = wb.active; sm.title = 'ملخص الوفر'
sm.sheet_view.rightToLeft = True; sm.sheet_view.showGridLines = False; sm.sheet_properties.tabColor = OR
for i, w in enumerate([5, 46, 18, 12, 62], 1): sm.column_dimensions[CL(i)].width = w
band(sm, 'وفر إدارة المشتريات 2026', f'بدايتي للتمويل متناهي الصغر · {P["period"]} · كل الأرقام محسوبة بمعادلات من شيتات التفصيل', 5)
TOT = 21
tiles = [('B', 'إجمالي الوفر (جنيه)', f'=C{TOT}', NUM, OR, 22), ('C', 'من المدفوعات المُدارة', f'=C{TOT}/C25', PCT, '222222', 18),
         ('D', 'أوامر بوفر', f"=COUNT('وفر أوامر الشراء'!K{r0}:K{rl})", '0', '222222', 18),
         ('E', 'وفر أوامر الشراء  |  وفر العقود', '=TEXT(C10,"#,##0")&"  |  "&TEXT(C15,"#,##0")', None, '222222', 15)]
sm.row_dimensions[4].height = 3; sm.row_dimensions[5].height = 18; sm.row_dimensions[6].height = 38
for col, lab, f, fmt, colr, sz in tiles:
    sm[f'{col}4'].fill = fill(OR)
    c = sm[f'{col}5']; c.value = lab; c.font = F(9, False, '6B6B6B'); c.alignment = R; c.fill = fill(LT)
    c = sm[f'{col}6']; c.value = f; c.font = F(sz, True, colr); c.alignment = R; c.fill = fill(LT)
    if fmt: c.number_format = fmt
header(sm, 8, ['م', 'بند الوفر', 'الوفر (جنيه)', 'النسبة', 'طريقة الاحتساب'])
lines = {l['id']: l for l in P['lines']}
def grow(r, title, f):
    sm.cell(r, 2, title); sm.cell(r, 3, f); sm.cell(r, 4, f'=C{r}/$C${TOT}')
    for k in range(1, 6):
        c = sm.cell(r, k); c.fill = fill(GR); c.font = F(11, True, 'FFFFFF'); c.alignment = R; c.border = BOX
    sm.cell(r, 3).number_format = NUM; sm.cell(r, 4).number_format = PCT; sm.row_dimensions[r].height = 24
def lrow(r, n, lid, f):
    l = lines[lid]
    for k, v in enumerate([n, l['k'], f, f'=C{r}/$C${TOT}', l['how']], 1):
        body(sm.cell(r, k, v), NUM if k == 3 else (PCT if k == 4 else None), k == 3, C if k in (1, 4) else R)
    sm.row_dimensions[r].height = 34
POS = "'وفر أوامر الشراء'"
sumif = lambda kind: f'=SUMIF({POS}!G{r0}:G{rl},"{kind}",{POS}!K{r0}:K{rl})'
sm.row_dimensions[9].height = 4
grow(10, 'وفر أوامر الشراء', '=SUM(C11:C14)')
lrow(11, 1, 'comp', sumif('المنافسة بين العروض'))
lrow(12, 2, 'rate', sumif('وفر مقدّر (متوسط نسبة المنافسة)'))
lrow(13, 3, 'list', sumif('خصم من سعر القائمة'))
lrow(14, 4, 'nego', sumif('تفاوض مباشر'))
grow(15, 'وفر العقود والخدمات', '=SUM(C16:C20)')
lrow(16, 5, 'ar_inc', "='وفر العقود'!J18")
lrow(17, 6, 'ar_sur', "='وفر العقود'!K18")
lrow(18, 7, 'horus', "='وفر العقود'!B27")
lrow(19, 8, 'agora', "='وفر العقود'!B34")
lrow(20, 9, 'horus_own', round(lines['horus_own']['v'], 2))  # inside the total since 08/12/2026 (detail in «سجل عقود الموردين»)
sm.cell(TOT, 2, 'إجمالي الوفر 2026'); sm.cell(TOT, 3, '=C10+C15'); sm.cell(TOT, 4, f'=C{TOT}/C{TOT}')
for k in range(1, 6):
    c = sm.cell(TOT, k); c.fill = fill(OR); c.font = F(13, True, 'FFFFFF'); c.alignment = R
sm.cell(TOT, 3).number_format = NUM; sm.cell(TOT, 4).number_format = PCT; sm.row_dimensions[TOT].height = 30
sm.cell(23, 2, 'نطاق العمل 2026').font = F(12, True, OR); sm.cell(23, 2).alignment = R
for r, k, v in [(24, 'قيمة أوامر الشراء الصادرة', P['po_value']), (25, 'إجمالي المدفوعات المُدارة (مذكرات المالية)', P['spend']),
                (26, 'عدد مذكرات المدفوعات', P['memos']), (27, 'عدد أوامر الشراء الصادرة', P['po_n'])]:
    body(sm.cell(r, 2, k)); body(sm.cell(r, 3, v), NUM)
body(sm.cell(24, 4, '=C10/C24'), PCT, True, C); body(sm.cell(24, 5, 'وفر أوامر الشراء من قيمة الأوامر الصادرة'))
body(sm.cell(25, 4, f'=C{TOT}/C25'), PCT, True, C); body(sm.cell(25, 5, 'إجمالي الوفر من المدفوعات المُدارة'))
sm.freeze_panes = 'A8'

# chart: savings by line
ch = BarChart(); ch.type = 'bar'; ch.style = 10
ch.title = 'الوفر حسب البند (جنيه)'; ch.y_axis.numFmt = '#,##0'; ch.legend = None
# chart helper table (contiguous, no subtotal rows)
sm.column_dimensions['G'].width = 34; sm.column_dimensions['H'].width = 12
sm['G9'] = 'بيانات الرسم'; sm['G9'].font = F(8, False, '999999')
for j, src in enumerate([11, 12, 13, 14, 16, 17, 18, 19, 20]):
    sm.cell(10 + j, 7, f'=B{src}').font = F(8, False, '999999')
    c = sm.cell(10 + j, 8, f'=C{src}'); c.font = F(8, False, '999999'); c.number_format = NUM
data = Reference(sm, min_col=8, min_row=10, max_row=18); cats = Reference(sm, min_col=7, min_row=10, max_row=18)
ch.add_data(data, titles_from_data=False); ch.set_categories(cats)
ch.series[0].graphicalProperties.solidFill = OR; ch.series[0].graphicalProperties.line.solidFill = OR
ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True; ch.dataLabels.showCatName = False; ch.dataLabels.showSerName = False; ch.dataLabels.showLegendKey = False; ch.dataLabels.numFmt = '#,##0'
ch.height = 9; ch.width = 22; ch.x_axis.delete = False; ch.y_axis.delete = False; ch.gapWidth = 60
sm.add_chart(ch, 'B31')

# memorable line + three success stories (formula-driven where possible)
sm.merge_cells('B29:E29')
c = sm['B29']; c.value = f'="كل 100 جنيه عدّت على المشتريات وفّرت "&TEXT(C{TOT}/C25*100,"0.0")&" جنيه"'
c.font = F(14, True, 'FFFFFF'); c.fill = fill(GR); c.alignment = R; sm.row_dimensions[29].height = 30
_k = next(p for p in P['po_rows'] if p['po'] == '4/2026'); _H = P['horus']
sm.cell(51, 2, 'قصص نجاح 2026 (قبل ← بعد)').font = F(12, True, OR); sm.cell(51, 2).alignment = R
header(sm, 52, ['', 'القصة', 'الوفر', '', 'قبل ← بعد'])
for i, (t, v, b, a2) in enumerate([
    ('المنافسة: رخص Kaspersky (1,000 رخصة)', _k['sav'], f'متوسط عرضي {_k["alt"]}: {_k["alt_v"]:,.0f} جنيه', f'{_k["sup"]}: {_k["win_v"]:,.0f} جنيه · سعر الرخصة 887 زي 2025'),
    ('إعادة التفاوض: عقد حورس الجديد (وفر سنوي)', _H['year'], 'تجديد القديم: زيادة 10% سنويًا، النسخة الزيادة 3.00', f'أسعار 2026 ثابتة، زيادة 9%، النسخة 2.20، إخطار 3 شهور · {_H["five"]:,.0f} على 5 سنوات'),
    ('خفض تكلفة الخدمة: أرامكس', "=C17+C16", f'يناير–مارس: رسوم {P["r_q1"]*100:.1f}% من الأجرة، الشحنة {P["ar_per_q1"]:.0f} جنيه', f'من أبريل: رسوم {P["r_mid"]*100:.1f}% ثم {P["r_last"]*100:.1f}%، الشحنة {P["ar_per_after"]:.0f} جنيه')], 53):
    for k, val in enumerate([i - 52, t, v, '', f'قبل: {b}\nبعد: {a2}'], 1):
        body(sm.cell(i, k, val), NUM if k == 3 else None, k == 3, C if k == 1 else R)
        sm.cell(i, k).alignment = R.__class__(horizontal='center' if k == 1 else 'right', vertical='center', wrap_text=True, readingOrder=2)
    sm.row_dimensions[i].height = 48

# ======================= monthly
mo = sheet('الوفر الشهري', [14, 18, 18, 18, 4], tab=YE)
band(mo, 'الوفر حسب الشهر', 'وفر الأوامر بتاريخ أمر الشراء · وفر العقود بشهر الخدمة', 4)
header(mo, 5, ['الشهر', 'وفر أوامر الشراء', 'وفر العقود', 'الإجمالي'])
for i, m in enumerate(P['monthly']):
    r = 6 + i
    body(mo.cell(r, 1, M[i]), al=C)
    body(mo.cell(r, 2, f"=SUMPRODUCT((MONTH('وفر أوامر الشراء'!B{r0}:B{rl})={i+1})*'وفر أوامر الشراء'!K{r0}:K{rl})"), NUM)
    body(mo.cell(r, 3, round(m['ct'], 2)), NUM)
    body(mo.cell(r, 4, f'=B{r}+C{r}'), NUM, True)
mo.cell(18, 1, 'الإجمالي')
for k in range(1, 5): mo.cell(18, k).fill = fill(OR); mo.cell(18, k).font = F(11, True, 'FFFFFF'); mo.cell(18, k).alignment = R
for col in 'BCD': mo[f'{col}18'] = f'=SUM({col}6:{col}16)'; mo[f'{col}18'].number_format = NUM
mo['A20'] = 'البيانات حتى 30/11/2026. وفر ديسمبر المتوقع من عقد حورس (19,116 جنيه) غير محسوب في الإجمالي.'; mo['A20'].font = F(9, False, '6B6B6B'); mo.merge_cells('A20:D20'); mo['A20'].alignment = R
ch = BarChart(); ch.type = 'col'; ch.grouping = 'stacked'; ch.overlap = 100; ch.title = 'الوفر الشهري 2026 (جنيه)'
ch.add_data(Reference(mo, min_col=2, max_col=3, min_row=5, max_row=16), titles_from_data=True)
ch.set_categories(Reference(mo, min_col=1, min_row=6, max_row=16))
ch.series[0].graphicalProperties.solidFill = OR; ch.series[1].graphicalProperties.solidFill = GR
ch.y_axis.numFmt = '#,##0'; ch.height = 9; ch.width = 20; ch.x_axis.delete = False; ch.y_axis.delete = False
mo.add_chart(ch, 'F5')

# ======================= by category / supplier
bc = sheet('حسب البند والمورد', [30, 10, 18, 16, 10, 4, 44, 10, 18, 16], tab=GN)
band(bc, 'وفر أوامر الشراء حسب البند والمورد', 'محسوب بمعادلات SUMIF من شيت وفر أوامر الشراء', 10)
header(bc, 5, ['البند', 'أوامر', 'قيمة الأوامر', 'الوفر', 'النسبة'])
for i, c in enumerate(P['by_cat']):
    r = 6 + i
    body(bc.cell(r, 1, c['k']))
    body(bc.cell(r, 2, f"=COUNTIF('وفر أوامر الشراء'!D{r0}:D{rl},A{r})"), '0', al=C)
    body(bc.cell(r, 3, f"=SUMIF('وفر أوامر الشراء'!D{r0}:D{rl},A{r},'وفر أوامر الشراء'!F{r0}:F{rl})"), NUM)
    body(bc.cell(r, 4, f"=SUMIF('وفر أوامر الشراء'!D{r0}:D{rl},A{r},'وفر أوامر الشراء'!K{r0}:K{rl})"), NUM, True)
    body(bc.cell(r, 5, f'=D{r}/(C{r}+D{r})'), PCT, al=C)
bc.conditional_formatting.add(f'D6:D{5+len(P["by_cat"])}', DataBarRule(start_type='num', start_value=0, end_type='max', color=OR))
for k, h in enumerate(['المورد', 'أوامر', 'قيمة الأوامر', 'الوفر'], 7):
    c = bc.cell(5, k, h); c.font = F(10, True, 'FFFFFF'); c.fill = fill(GR); c.alignment = C; c.border = BOX
for i, s in enumerate(P['by_sup'][:15]):
    r = 6 + i
    body(bc.cell(r, 7, s['k']))
    body(bc.cell(r, 8, f"=COUNTIF('وفر أوامر الشراء'!C{r0}:C{rl},G{r})"), '0', al=C)
    body(bc.cell(r, 9, f"=SUMIF('وفر أوامر الشراء'!C{r0}:C{rl},G{r},'وفر أوامر الشراء'!F{r0}:F{rl})"), NUM)
    body(bc.cell(r, 10, f"=SUMIF('وفر أوامر الشراء'!C{r0}:C{rl},G{r},'وفر أوامر الشراء'!K{r0}:K{rl})"), NUM, True)
bc.conditional_formatting.add('J6:J20', DataBarRule(start_type='num', start_value=0, end_type='max', color=OR))
nb = len(P['by_cat'])
cb = BarChart(); cb.type = 'bar'; cb.style = 10; cb.title = 'الوفر حسب البند (جنيه)'
cb.add_data(Reference(bc, min_col=4, min_row=6, max_row=5 + nb), titles_from_data=False)
cb.set_categories(Reference(bc, min_col=1, min_row=6, max_row=5 + nb))
cb.legend = None; cb.gapWidth = 45
cb.x_axis.scaling.orientation = 'maxMin'      # largest item on top
cb.y_axis.scaling.orientation = 'maxMin'      # bars grow right-to-left (RTL)
cb.y_axis.delete = True; cb.y_axis.majorGridlines = None; cb.x_axis.delete = False
cb.series[0].graphicalProperties.solidFill = OR; cb.series[0].graphicalProperties.line.solidFill = OR
cb.dataLabels = DataLabelList(); cb.dataLabels.showVal = True; cb.dataLabels.numFmt = '#,##0'
cb.dataLabels.showCatName = False; cb.dataLabels.showSerName = False; cb.dataLabels.showLegendKey = False
cb.height = 9; cb.width = 15
bc.add_chart(cb, f'A{8 + nb}')

# ======================= 2025 comparison
cm = sheet('مقارنة 2025', [40, 18, 18, 14], tab=GR)
band(cm, 'تحسن 2026 مقابل 2025', 'نفس الشهور في السنتين للعقود المتكررة', 4)
X = P['cmp25']
header(cm, 5, ['المؤشر', '2025', '2026', 'التغير'])
rows = [(f'شحن أرامكس ({X["aramex_months"]} شهور مشتركة)', X['aramex25'], X['aramex26'], NUM),
        ('متوسط فاتورة المشروبات الشهرية (أجورا)', X['agora25'], X['agora26'], NUM),
        ('المدفوعات المغطاة بأوامر شراء', X['cov25'], X['cov26'], PCT),
        ('سعر رخصة Kaspersky للجهاز في السنة', X['kaspersky25'], X['kaspersky26'], '#,##0.0')]
for i, (k, a, b, f) in enumerate(rows):
    r = 6 + i
    body(cm.cell(r, 1, k)); body(cm.cell(r, 2, a), f); body(cm.cell(r, 3, b), f, True)
    body(cm.cell(r, 4, f'=C{r}-B{r}' if f == PCT else f'=C{r}/B{r}-1'), '+0.0%;-0.0%' if f != PCT else '+0.0%;-0.0%', True, C)
cm['A11'] = 'شحن أرامكس شهريًا'; cm['A11'].font = F(12, True, OR); cm['A11'].alignment = R
header(cm, 12, ['الشهر', '2025', '2026', 'التغير'])
for i, a in enumerate(X['aramex_by_m']):
    r = 13 + i
    body(cm.cell(r, 1, M[a['m'] - 1]), al=C)
    body(cm.cell(r, 2, a['y25']), NUM); body(cm.cell(r, 3, a['y26']), NUM, True)
    body(cm.cell(r, 4, f'=IF(OR(B{r}="",C{r}=""),"",C{r}/B{r}-1)'), '+0.0%;-0.0%', al=C)
ch = BarChart(); ch.type = 'col'; ch.title = 'أرامكس 2025 مقابل 2026 (جنيه)'
ch.add_data(Reference(cm, min_col=2, max_col=3, min_row=12, max_row=23), titles_from_data=True)
ch.set_categories(Reference(cm, min_col=1, min_row=13, max_row=23))
ch.series[0].graphicalProperties.solidFill = 'C4C5C7'; ch.series[1].graphicalProperties.solidFill = OR
ch.y_axis.numFmt = '#,##0'; ch.height = 8; ch.width = 18; ch.x_axis.delete = False; ch.y_axis.delete = False
cm.add_chart(ch, 'F5')

# ======================= method
me = sheet('طريقة الاحتساب', [28, 90], tab='C4C5C7')
band(me, 'طريقة احتساب الوفر', 'مصادر كل بند', 2)
for i, l in enumerate(P['lines']):
    r = 5 + i * 2
    me.cell(r, 1, l['k']).font = F(10, True, OR); me.cell(r, 1).alignment = R
    me.cell(r, 2, l['how']).font = F(10); me.cell(r, 2).alignment = R
    me.cell(r + 1, 2, 'المصدر: ' + l['proof']).font = F(9, False, '6B6B6B'); me.cell(r + 1, 2).alignment = R
r = 5 + len(P['lines']) * 2 + 1
me.cell(r, 1, 'مصدر البيانات').font = F(10, True, OR)
me.cell(r, 2, 'شيت إدارة المشتريات 2026 (أوامر الشراء ومذكرات المالية)، كشوف مقارنة العروض وعروض الأسعار في ملفات المعاملات، تقارير شحن أرامكس الشهرية، عقود حورس وأرامكس، وبيانات 2025.').alignment = R

# ======================= next steps + indicators
nx = sheet('الخطوات القادمة', [6, 34, 90], tab=OR)
band(nx, 'الخطوات القادمة 2027 ومؤشرات الإدارة', 'البيانات حتى ' + P['data_to'], 3)
ind = [('وفر سنوي متكرر من عقدي حورس وأجورا (جنيه)', round(P['recurring'], 2), NUM),
       ('متوسط عدد العروض لكل أمر في كشوف المقارنة', math.floor(P['avg_quotes'] * 10 + 0.5) / 10, '0.0'),
       ('نصيب أكبر 3 موردين من قيمة الأوامر', P['top3_sh'], PCT)] + [(f'   {t["k"]}', t['sh'], PCT) for t in P['top3']]
nx.cell(5, 2, 'مؤشرات').font = F(12, True, OR)
for i, (k, v, fm) in enumerate(ind):
    r = 6 + i; body(nx.cell(r, 2, k), bold=not k.startswith('   ')); body(nx.cell(r, 3, v), fm, al=R)
r0 = 7 + len(ind)
nx.cell(r0, 2, 'الخطوات القادمة').font = F(12, True, OR)
header(nx, r0 + 1, ['م', 'الخطوة', 'التفاصيل'])
for i, n in enumerate(P['next']):
    r = r0 + 2 + i
    body(nx.cell(r, 1, i + 1), al=C); body(nx.cell(r, 2, n['t']), bold=True); body(nx.cell(r, 3, n['d']))
    nx.row_dimensions[r].height = 30

rg0 = r0 + 3 + len(P['next'])
nx.cell(rg0, 2, 'الالتزام بلائحة المشتريات والأعمال (نوفمبر 2024)').font = F(12, True, OR)
RG = P['reg']
rgi = [('أوامر بثلاث عروض أو أكتر', RG['q3_n'], '0'), ('وفر هذه الأوامر (جنيه)', round(RG['q3_sav'], 2), NUM), ('نسبتها من إجمالي الوفر', RG['q3_sav'] / P['total'], PCT),
       ('أوامر فوق 100,000 جنيه (مادة 9: اعتماد الرئيس التنفيذي)', RG['big_n'], '0'), ('نسبتها من قيمة الأوامر', RG['big_sh'], PCT)]
for i, (k, v, fm) in enumerate(rgi):
    body(nx.cell(rg0 + 1 + i, 2, k), bold=True); body(nx.cell(rg0 + 1 + i, 3, v), fm, al=R)
header(nx, rg0 + 7, ['م', 'المرجع', 'المضمون'])
for i, a in enumerate([(x['a'] + ' · ' + x['t'], x['d']) for x in RG['arts']]):
    r = rg0 + 8 + i
    body(nx.cell(r, 1, i + 1), al=C); body(nx.cell(r, 2, a[0]), bold=True); body(nx.cell(r, 3, a[1]))

exec(open('xlsx_ext.py', encoding='utf-8').read())
wb.move_sheet('تحليل SWOT وأولويات 2027', offset=-wb.index(wb['تحليل SWOT وأولويات 2027']))
wb.move_sheet('مؤشرات الأداء', offset=-wb.index(wb['مؤشرات الأداء']))
wb.move_sheet('ملخص الوفر', offset=-wb.index(wb['ملخص الوفر']))
wb.move_sheet('سجل عقود الموردين', offset=3 - wb.index(wb['سجل عقود الموردين']))
for ws in wb:
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.print_options.horizontalCentered = True
sm.print_area = 'A1:E46'
wb.calculation.fullCalcOnLoad = True
out = 'out/وفر المشتريات 2026.xlsx'
import os; os.makedirs('out', exist_ok=True)
wb.save(out); print('saved', out, PO_RNG)
