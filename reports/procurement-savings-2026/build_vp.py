"""VP (Deputy CEO) requirements pack: standalone Excel + 2-page A3 print dashboard.
Answers the procurement items of the VP's 16-item admin list from pack.json; the rest are listed as out of scope.
Run after build_pack.py + build_pack_ext.py; render the A3 with: node render.js vp_a3.html vp"""
import re, sys
from theme import *
import ext

L = {l['id']: l for l in P['lines']}
T = P['total']
SU, CR, CP, NT = P['sus'], P['contracts_reg'], P['compliance'], P['net']
cov = P['spend_po'] / P['spend']
TOP3 = P['top3']
po_v = P['po_value']
# all 57 issued POs (pack by_cat/by_sup hold only the POs with a savings calculation)
import pandas as pd
_x = pd.read_excel('/mnt/project-files/إدارة المشتريات (4).xlsx', sheet_name='اوامر الشراء').iloc[:, 1:14]
_x.columns = ['po', 'date', 'sup', 'supno', 'supcat', 'desc', 'need', 'cat', 'st1', 'amt', 'status', 'paid', 'rem']
_x = _x.dropna(subset=['po']); _x = _x[_x.st1 == 'تم إصدار أمر الشراء'].copy()
_x['amt'] = _x.amt.astype(float); _x['sup'] = _x.sup.astype(str).str.strip()
for _k, _c in {'ديجيتك': 'ورق تصوير', 'التوفيق': 'دعاية وإعلان'}.items(): _x.loc[_x.sup.str.contains(_k), 'cat'] = _c
_CN = {'اخري': 'أخرى (هدايا المواسم ومتنوعات)', 'اثاث ومعدات': 'أثاث ومعدات', 'اجهزة IT': 'أجهزة IT', 'اجهزة اخري': 'أجهزة أخرى', 'سوفتوير': 'سوفتوير'}
_x['cat'] = _x['cat'].map(lambda c: _CN.get(c, c))
assert len(_x) == P['po_n'] and abs(_x.amt.sum() - po_v) < 0.01 and _x.sup.nunique() == P['po_sup']
def _agg(col):
    g = _x.groupby(col).amt.agg(['count', 'sum']).sort_values('sum', ascending=False)
    return [dict(k=k, n=int(r['count']), v=float(r['sum'])) for k, r in g.iterrows()]
cat, sup_all = _agg('cat'), _agg('sup')
assert abs(sum(s['v'] for s in sup_all[:3]) / po_v - P['top3_sh']) < 1e-9
top5_sh = sum(s['v'] for s in sup_all[:5]) / po_v
NP = 2

# ---------------------------------------------------------------- the 16 requirements, in the VP's order
OK, PART, OUT = 'مُجاب في التقرير', 'جزئي (من زاوية المشتريات)', 'خارج نطاق المشتريات'
REQ = [
    ('سجل عقود الإيجار', OUT, 'يتبع الشئون الإدارية (العقارات والفروع).', '', ''),
    ('مصروفات المشتريات', OK, f'المدفوعات المُدارة {f0(P["spend"])} جنيه، منها {f0(P["spend_po"])} بأوامر شراء ({cov*100:.0f}%). أوامر الشراء الصادرة {f0(po_v)} جنيه على {P["po_n"]} أمر و{P["po_sup"]} مورد.', f0(P['spend']), 'A4 ص2 و3 · الإكسل «ملخص الوفر»'),
    ('مرافق (كهرباء ومياه وغيرها)', OUT, 'يتبع الشئون الإدارية (فواتير المرافق للفروع).', '', ''),
    ('طلبات الصيانة', PART, f'من زاوية المشتريات: صيانة أجهزة الحاسب مع مصرتك {SU["mt_n"]} دفعة بقيمة {f0(SU["mt_v"])} جنيه بدون عقد، والأولوية أ لـ2027 طرح عقد صيانة إطاري بالمنافسة. أعداد طلبات الصيانة نفسها عند الشئون الإدارية.', f0(SU['mt_v']), 'A4 ص9 و12 و13'),
    ('عقود الموردين', OK, 'سجل عقود الخدمات المتكررة: أرامكس (ساري)، حورس (عقد جديد 5 سنوات)، أجورا (منتهي)، مصرتك (بدون عقد)، بالمدفوع والوفر والإجراء القادم.', f'{len(CR)} عقود', 'A4 ص9 · الإكسل «سجل عقود الموردين»'),
    ('الإيجار لكل فرع', OUT, 'يتبع الشئون الإدارية.', '', ''),
    ('المصروفات التشغيلية القابلة للتحكم', PART, f'من زاوية المشتريات: مدفوعات متكررة خارج أوامر الشراء والعقود {f0(SU["np_v"])} جنيه (صيانة الحاسب، سفر، صيانة خزائن، أعمال بناء) قابلة للتحويل لأوامر شراء أو عقود. باقي بنود التشغيل عند الإدارة المالية.', f0(SU['np_v']), 'A4 ص12 و13'),
    ('التكلفة لكل فرع نشط', OUT, 'تحتاج تكاليف كل فرع من الإدارة المالية.', '', ''),
    ('وفورات المشتريات', OK, f'وفر محقق {f0(T)} جنيه = {T/P["spend"]*100:.1f}% من المدفوعات، منه {SU["doc_sh"]*100:.1f}% مدعوم بمستند مباشر و{f0(SU["own"])} تكلفة تم تجنبها بعقد حورس (حساب معلن مقابل شراء وتشغيل الماكينات ذاتيًا).', f0(T), 'A4 ص5 و6 · كل ملفات التقرير'),
    ('الالتزام بمستوى خدمة الصيانة', PART, 'لا يوجد عقد صيانة بمستوى خدمة محدد حاليًا؛ عقد الصيانة الإطاري المقترح في 2027 يتضمن مستوى الخدمة. قياس الالتزام نفسه عند الشئون الإدارية.', '', 'A4 ص13'),
    ('مدى التزام الموردين', OK, f'{CP["t"]} مؤشر 2027 المقترح: {CP["kpi"]}، والمستهدف يُحدد بعد قياس خط الأساس.', 'صفر غرامات', 'A4 ص9 و13'),
    ('جدول تجديد عقود الإيجار', OUT, 'يتبع الشئون الإدارية.', '', ''),
    ('مقارنة الفروع مرتفعة التكلفة', OUT, 'تحتاج تكاليف كل فرع من الإدارة المالية.', '', ''),
    ('مدى تركز الإنفاق لدى الموردين', OK, f'أكبر 3 موردين = {P["top3_sh"]*100:.0f}% من قيمة أوامر الشراء ({"، ".join(t["k"] for t in TOP3)})، وأكبر 5 = {top5_sh*100:.0f}%.', f'{P["top3_sh"]*100:.0f}%', 'A4 ص3 و10'),
    ('صافي الوفورات بعد خصم تكاليف الخروج', OK, f'تكاليف الخروج صفر: {NT["t"]}', f0(NT['net']), 'A4 ص9'),
    ('انتشار الفروع ومواقعها', OUT, 'يتبع الشئون الإدارية.', '', ''),
]
assert len(REQ) == 16
n_ok = sum(r[1] == OK for r in REQ); n_part = sum(r[1] == PART for r in REQ); n_out = sum(r[1] == OUT for r in REQ)

# ================================================================ Excel
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.formatting.rule import DataBarRule
ORc, GRc, YEc, GNc = 'DF5C16', '53565A', 'FFC845', '007A55'
def F(sz=10, b=False, c='222222'): return Font(name='Arial', size=sz, bold=b, color=c)
def fill(c): return PatternFill('solid', start_color=c, end_color=c)
thin = Side(style='thin', color='DDDDDD'); BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
R = Alignment(horizontal='right', vertical='center', wrap_text=True, readingOrder=2, indent=1)
C = Alignment(horizontal='center', vertical='center', wrap_text=True)
NUM = '#,##0'; PCT = '0.0%'
wb = Workbook(); wb.remove(wb.active)
def sheet(title, widths, tab=ORc):
    ws = wb.create_sheet(title); ws.sheet_view.rightToLeft = True; ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = tab
    for i, w in enumerate(widths, 1): ws.column_dimensions[CL(i)].width = w
    return ws
def band(ws, title, sub, ncol):
    for r_, t_, f_ in ((1, title, F(18, True, 'FFFFFF')), (2, sub, F(10, False, YEc))):
        ws.merge_cells(start_row=r_, start_column=1, end_row=r_, end_column=ncol)
        c = ws.cell(r_, 1, t_); c.font = f_; c.alignment = R
        for k in range(1, ncol + 1): ws.cell(r_, k).fill = fill(GRc)
    ws.row_dimensions[1].height = 34; ws.row_dimensions[2].height = 20
    for k in range(1, ncol + 1): ws.cell(3, k).fill = fill(ORc)
    ws.row_dimensions[3].height = 4
def header(ws, row, cols):
    for k, h in enumerate(cols, 1):
        c = ws.cell(row, k, h); c.font = F(10, True, 'FFFFFF'); c.fill = fill(GRc); c.alignment = C; c.border = BOX
    ws.row_dimensions[row].height = 30
def body(c, fmt=None, bold=False, al=R, color='222222'):
    c.font = F(10, bold, color); c.alignment = al; c.border = BOX
    if fmt: c.number_format = fmt
SUB = 'إدارة المشتريات · يناير – نوفمبر 2026 · البيانات حتى 30/11/2026'

# 1. requirements map
rq = sheet('طلبات نائب الرئيس', [5, 34, 22, 78, 16, 30])
band(rq, 'طلبات نائب الرئيس التنفيذي · إجابات إدارة المشتريات', SUB, 6)
rq.cell(4, 2, f'{n_ok} طلبات مُجابة بالكامل · {n_part} جزئيًا من زاوية المشتريات · {n_out} خارج نطاق المشتريات').font = F(11, True, ORc)
header(rq, 5, ['م', 'الطلب', 'الحالة', 'الإجابة', 'الرقم', 'التفاصيل في'])
col = {OK: GNc, PART: 'B5470E', OUT: '6B6B6B'}
for i, (k, st, ans, fig, ref) in enumerate(REQ):
    r = 6 + i
    for j, v in enumerate([i + 1, k, st, ans, fig, ref], 1):
        body(rq.cell(r, j, v), bold=j in (2, 3, 5), al=C if j == 1 else R, color=col[st] if j == 3 else '222222')
    rq.row_dimensions[r].height = 46 if len(ans) > 90 else 30
rq.freeze_panes = 'A6'

# 2. spend and concentration (live formulas)
sp = sheet('المصروفات والتركز', [5, 46, 12, 18, 14], tab=GNc)
band(sp, 'مصروفات المشتريات ومدى تركز الإنفاق لدى الموردين', SUB + ' · جنيه شامل الضريبة', 5)
header(sp, 5, ['', 'البند', '', 'القيمة', 'النسبة'])
rows_ = [('إجمالي المدفوعات المُدارة (مذكرات المالية)', P['spend']), ('منها مدفوعات بأوامر شراء', P['spend_po']), ('قيمة أوامر الشراء الصادرة', po_v)]
for i, (k, v) in enumerate(rows_):
    r = 6 + i; body(sp.cell(r, 1, i + 1), al=C); body(sp.cell(r, 2, k), bold=True); body(sp.cell(r, 3, '')); body(sp.cell(r, 4, round(v, 2)), NUM, True)
    body(sp.cell(r, 5, '=D7/D6' if i == 1 else ''), PCT)
body(sp.cell(9, 2, f'عدد أوامر الشراء {P["po_n"]} أمر · عدد الموردين {P["po_sup"]} مورد'), bold=True); sp.merge_cells('B9:E9')
r0 = 11
sp.cell(r0, 2, 'قيمة أوامر الشراء حسب الفئة').font = F(12, True, ORc)
header(sp, r0 + 1, ['م', 'الفئة', 'الأوامر', 'القيمة', 'النسبة'])
for i, c_ in enumerate(cat):
    r = r0 + 2 + i
    body(sp.cell(r, 1, i + 1), al=C); body(sp.cell(r, 2, c_['k'])); body(sp.cell(r, 3, c_['n']), al=C); body(sp.cell(r, 4, round(c_['v'], 2)), NUM)
    body(sp.cell(r, 5, f'=D{r}/$D${r0 + 2 + len(cat)}'), PCT)
rt = r0 + 2 + len(cat)
body(sp.cell(rt, 2, 'الإجمالي'), bold=True); body(sp.cell(rt, 3, f'=SUM(C{r0+2}:C{rt-1})'), al=C, bold=True); body(sp.cell(rt, 4, f'=SUM(D{r0+2}:D{rt-1})'), NUM, True); body(sp.cell(rt, 5, f'=D{rt}/D{rt}'), PCT, True)
sp.conditional_formatting.add(f'D{r0+2}:D{rt-1}', DataBarRule(start_type='num', start_value=0, end_type='max', color=ORc))
r1 = rt + 2
sp.cell(r1, 2, 'تركز الإنفاق: الموردين حسب قيمة أوامر الشراء').font = F(12, True, ORc)
header(sp, r1 + 1, ['م', 'المورد', 'الأوامر', 'قيمة الأوامر', 'الحصة'])
for i, s_ in enumerate(sup_all):
    r = r1 + 2 + i
    body(sp.cell(r, 1, i + 1), al=C); body(sp.cell(r, 2, s_['k']), bold=i < 3); body(sp.cell(r, 3, s_['n']), al=C); body(sp.cell(r, 4, round(s_['v'], 2)), NUM)
    body(sp.cell(r, 5, f'=D{r}/{round(po_v, 2)}'), PCT, i < 3)
rs = r1 + 2 + len(sup_all)
sp.conditional_formatting.add(f'D{r1+2}:D{rs-1}', DataBarRule(start_type='num', start_value=0, end_type='max', color=GRc))
for lab, n_ in (('حصة أكبر 3 موردين', 3), ('حصة أكبر 5 موردين', 5)):
    body(sp.cell(rs, 2, lab), bold=True); body(sp.cell(rs, 5, f'=SUM(E{r1+2}:E{r1+1+n_})'), PCT, True); rs += 1

# 3. savings and net
sv = sheet('الوفورات وصافيها', [5, 58, 16, 12, 22])
band(sv, 'وفورات المشتريات 2026 وصافيها بعد تكاليف الخروج', SUB, 5)
header(sv, 5, ['م', 'بند الوفر', 'الوفر', 'النسبة', 'نوع الإثبات'])
ls = sorted(P['lines'], key=lambda l: -l['v'])
for i, l_ in enumerate(ls):
    r = 6 + i
    body(sv.cell(r, 1, i + 1), al=C); body(sv.cell(r, 2, l_['k'])); body(sv.cell(r, 3, round(l_['v'], 2)), NUM)
    body(sv.cell(r, 4, f'=C{r}/$C${6 + len(ls)}'), PCT); body(sv.cell(r, 5, 'تقدير' if l_['id'] == 'rate' else 'مستند مباشر'), color='B5470E' if l_['id'] == 'rate' else GNc)
rt = 6 + len(ls)
body(sv.cell(rt, 2, 'إجمالي وفر 2026'), bold=True); body(sv.cell(rt, 3, f'=SUM(C6:C{rt-1})'), NUM, True); body(sv.cell(rt, 4, f'=C{rt}/C{rt}'), PCT, True)
body(sv.cell(rt + 1, 2, 'نسبة الوفر من إجمالي المدفوعات المُدارة')); body(sv.cell(rt + 1, 4, f'=C{rt}/{round(P["spend"], 2)}'), PCT, True)
r = rt + 3
sv.cell(r, 2, 'صافي الوفر بعد خصم تكاليف الخروج').font = F(12, True, ORc)
body(sv.cell(r + 1, 2, 'إجمالي وفر 2026')); body(sv.cell(r + 1, 3, f'=C{rt}'), NUM)
body(sv.cell(r + 2, 2, 'تكاليف الخروج من العقود (أجورا والتحويل لحورس)')); body(sv.cell(r + 2, 3, 0), NUM)
body(sv.cell(r + 3, 2, 'صافي الوفر'), bold=True, color=GNc); body(sv.cell(r + 3, 3, f'=C{r+1}-C{r+2}'), NUM, True, color=GNc)
body(sv.cell(r + 4, 2, NT['t'])); sv.merge_cells(start_row=r + 4, start_column=2, end_row=r + 4, end_column=5); sv.row_dimensions[r + 4].height = 32
body(sv.cell(r + 5, 2, f'الأثر السنوي المتوقع للعقود من 2027: {f0(SU["recur_year"])} جنيه (حورس + أجورا)، أثر سنة كاملة.')); sv.merge_cells(start_row=r + 5, start_column=2, end_row=r + 5, end_column=5)

# 4. contracts register + compliance
cr = sheet('عقود الموردين والتزامهم', [28, 18, 12, 50, 15, 13, 42], tab=GNc)
band(cr, 'سجل عقود الموردين ومدى التزامهم', SUB + ' · جنيه شامل الضريبة', 7)
header(cr, 5, ['المورد', 'الخدمة', 'الحالة', 'المدة والشروط', 'المدفوع 2026', 'وفر 2026', 'الإجراء القادم'])
for i, c_ in enumerate(CR):
    r = 6 + i
    vals = [c_['sup'], c_['svc'], c_['status'], c_['term'], round(c_['paid'], 2), round(c_['sav'], 2) if c_['sav'] else '—', c_['nxt'] + ('' if c_['nxt'] == 'لا يوجد' else ' (مقترح)')]
    for k, v in enumerate(vals, 1):
        body(cr.cell(r, k, v), NUM if k in (5, 6) and v != '—' else None, k in (1, 6), color='B5470E' if (k == 3 and v == 'بدون عقد') else '222222')
    cr.row_dimensions[r].height = 34
r = 6 + len(CR)
body(cr.cell(r, 1, 'الإجمالي'), bold=True); body(cr.cell(r, 5, f'=SUM(E6:E{r-1})'), NUM, True); body(cr.cell(r, 6, f'=SUM(F6:F{r-1})'), NUM, True)
r += 2; cr.cell(r, 1, 'مدى التزام الموردين').font = F(12, True, ORc)
for t_ in [CP['t'], CP['reg'], f'مؤشر 2027 (مقترح): {CP["kpi"]} · الحالي: {CP["kpi_now"]} · المستهدف يُحدد بعد قياس خط الأساس.',
           'طريقة الحساب المقترحة: أوامر سُلّمت في موعدها ÷ كل أوامر الشراء المستلمة خلال الفترة.']:
    r += 1; cr.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7); body(cr.cell(r, 1, t_)); cr.row_dimensions[r].height = 24

for ws in wb:
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.calculation.fullCalcOnLoad = True
XL = 'out/طلبات نائب الرئيس - إجابات المشتريات.xlsx'
wb.save(XL); print('saved', XL)

# ================================================================ A3 (2 pages)
N = lambda v: f'<span class="n">{f0(v)}</span>'
def masthead(kicker, title, lede, pg):
    return f'''<header class="mast"><img class="logo" src="{logo_w}" alt="بدايتي للتمويل متناهي الصغر">
<div class="t"><div class="kick">{kicker}</div><h1>{title}</h1><p>{lede}</p></div>
<div class="meta"><b>إدارة المشتريات</b>الفترة: يناير – نوفمبر <span class="n">2026</span><br>صفحة <span class="n">{pg}</span> من <span class="n">{NP}</span></div></header>{strip}'''
def foot(txt=''):
    return f'<div class="foot"><span>بدايتي للتمويل متناهي الصغر · إدارة المشتريات · إجابات طلبات نائب الرئيس التنفيذي · البيانات حتى 30/11/2026</span><span>{txt}</span></div>'
def kpis(items):
    return '<div class="kpis">' + ''.join(f'<div class="kpi{" hl" if h else ""}"><div class="kpi-l">{a}</div><div class="kpi-v">{b}</div><div class="kpi-s">{c}</div></div>' for a, b, c, h in items) + '</div>'
def numwrap(t):  # isolate numbers and percentages inside running Arabic text
    return re.sub(r'(\d[\d,./]*%?)', r'<span class="n">\1</span>', E(t))

STC = {OK: 'ok', PART: 'pt', OUT: 'out'}
req_rows = ''.join(f'<tr><td class="num">{i+1}</td><td><b>{E(k)}</b></td><td><span class="st {STC[st]}">{E(st)}</span></td><td>{numwrap(ans) if st != OUT else E(ans)}</td><td>{E(ref)}</td></tr>'
                   for i, (k, st, ans, fig, ref) in enumerate(REQ) if st != OUT)
out_items = ''.join(f'<li>{E(k)}</li>' for k, st, *_ in REQ if st == OUT)
cat_items = [dict(k=c['k'].replace(' (هدايا المواسم ومتنوعات)', ' (هدايا المواسم)'), v=c['v']) for c in cat]
sup_items = [dict(k=s['k'][:34], v=s['v'], c='#df5c16' if i < 3 else '#53565a') for i, s in enumerate(sup_all[:8])]

page1 = f'''<section class="page">
{masthead('طلبات نائب الرئيس التنفيذي · إجابات إدارة المشتريات',
  f'<b>{n_ok}</b> طلبات مُجابة بالكامل، و<b>{n_part}</b> جزئيًا من زاوية المشتريات',
  f'من <span class="n">16</span> طلبًا للشئون الإدارية، <span class="n">{n_ok + n_part}</span> تخص المشتريات وإجاباتها هنا بالأرقام. الباقي (<span class="n">{n_out}</span>) يتبع الشئون الإدارية والفروع.', 1)}
<div class="body">
{kpis([('وفورات المشتريات 2026', N(T) + ' <small>جنيه</small>', f'<span class="n">{T/P["spend"]*100:.1f}%</span> من المدفوعات · <span class="n">{SU["doc_sh"]*100:.1f}%</span> بمستند مباشر', True),
       ('صافي الوفر بعد تكاليف الخروج', N(NT['net']) + ' <small>جنيه</small>', 'تكاليف الخروج من العقود = صفر', False),
       ('مصروفات المشتريات', N(P['spend']) + ' <small>جنيه</small>', f'<span class="n">{cov*100:.0f}%</span> منها بأوامر شراء', False),
       ('أوامر الشراء الصادرة', N(po_v) + ' <small>جنيه</small>', f'<span class="n">{P["po_n"]}</span> أمر · <span class="n">{P["po_sup"]}</span> مورد', False),
       ('تركز الإنفاق: أكبر 3 موردين', f'<span class="n">{P["top3_sh"]*100:.0f}%</span>', f'وأكبر <span class="n">5</span> = <span class="n">{top5_sh*100:.0f}%</span> من قيمة الأوامر', False),
       ('التزام الموردين', '<span class="n">0</span> <small>غرامات تأخير</small>', 'في 2026 · مادة 16 من اللائحة', False)])}
<div class="card"><h3>الطلبات الخاصة بالمشتريات وإجاباتها</h3>
<table class="tb vq"><tr><th>م</th><th>الطلب</th><th>الحالة</th><th>الإجابة</th><th>التفاصيل في</th></tr>{req_rows}</table></div>
<div class="grid" style="grid-template-columns:1fr 1fr 0.7fr;align-items:start">
<div class="card"><h3>مصروفات المشتريات: أوامر الشراء حسب الفئة</h3><div class="sub">قيمة الأوامر الصادرة <span class="n">{f0(po_v)}</span> جنيه</div>{hbars(cat_items, label_w=200)}</div>
<div class="card"><h3>تركز الإنفاق: أكبر <span class="n">8</span> موردين</h3><div class="sub">البرتقالي = أكبر <span class="n">3</span> موردين (<span class="n">{P["top3_sh"]*100:.0f}%</span> من قيمة الأوامر)</div>{hbars(sup_items, label_w=230)}</div>
<div class="card vout"><h3>خارج نطاق المشتريات</h3><div class="sub">تتبع الشئون الإدارية والفروع والإدارة المالية</div><ul class="ul">{out_items}</ul></div>
</div>
</div>
{foot('الحالة «جزئي» = إجابة من زاوية المشتريات فقط')}
</section>'''

line_items = [dict(k=l['k'], v=l['v'], c='#b5470e' if l['id'] == 'rate' else ('#df5c16' if l['grp'] == 'po' else '#53565a')) for l in sorted(P['lines'], key=lambda l: -l['v'])]
page2 = f'''<section class="page">
{masthead('طلبات نائب الرئيس التنفيذي · العقود والالتزام وصافي الوفر',
  f'صافي الوفر <b>{f0(NT["net"])}</b> جنيه، و<b>صفر</b> غرامات تأخير',
  'سجل عقود الموردين بحالتها والمدفوع والوفر، ومدى التزام الموردين، ومصادر الوفر في 2026. الإجراءات القادمة موسومة «مقترح» لحين الاعتماد.', 2)}
<div class="body">
{ext.vendor_section()}
<div class="grid" style="grid-template-columns:1.2fr 1fr;align-items:start">
<div class="card"><h3>وفورات المشتريات حسب المصدر</h3><div class="sub">الإجمالي <span class="n">{f0(T)}</span> جنيه · البني الغامق = وفر مقدّر (<span class="n">{SU["est_sh"]*100:.1f}%</span>)</div>{hbars(line_items, label_w=330, fmt=f0)}</div>
<div class="card"><h3>المدفوعات المتكررة خارج أوامر الشراء والعقود</h3><div class="sub">جزء من «المصروفات القابلة للتحكم» من زاوية المشتريات: <span class="n">{f0(SU["np_v"])}</span> جنيه</div>{hbars([dict(k=s["k"][:34], v=s["v"]) for s in SU["np_sup"]], color="#53565a", label_w=230, fmt=f0)}
<p class="note" style="font-size:12px;color:#6b6b6b;margin:6px 0 0">الأولوية أ لـ<span class="n">2027</span>: عقد صيانة إطاري بالمنافسة وتحويل المدفوعات المتكررة لأوامر شراء أو عقود، لرفع التغطية من <span class="n">{cov*100:.0f}%</span> إلى <span class="n">85%</span>.</p></div>
</div>
</div>
{foot('الإجراءات الموسومة «مقترح» لحين الاعتماد')}
</section>'''

EXTRA = '''
.kpis{grid-template-columns:repeat(6,minmax(0,1fr))!important}.kpi.hl{border-top-color:var(--green);background:#f3fcf8}.kpi-v small{font-size:14px;color:var(--ink-b);font-weight:500}
.mast,.strip,.foot{flex:none}.body{min-height:0;gap:12px;padding-top:16px}.kpi{padding:10px 14px}.kpi-v{line-height:38px;font-size:30px}.card{padding:12px 16px}.foot{margin-top:8px}
.n,.num{unicode-bidi:isolate;direction:ltr;display:inline-block}td.num{display:table-cell}
.vq td{font-size:12.5px;line-height:17px;vertical-align:top;padding:4px 7px}.vq th{font-size:12.5px}.vq td:nth-child(2){white-space:nowrap}.vq td:nth-child(5){font-size:11.5px;color:#6b6b6b;white-space:nowrap}
.st{display:inline-block;font-size:11px;font-weight:700;padding:1px 6px;white-space:nowrap}.st.ok{color:#007a55;border:1px solid #007a55}.st.pt{color:#b5470e;border:1px solid #b5470e}
ul.ul{margin:6px 0 0;padding-right:18px;font-size:13px;line-height:22px;color:var(--ink)}.vout{border-top:4px solid #6b6b6b}
.hb-l{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
'''
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>طلبات نائب الرئيس · إجابات المشتريات</title><style>{css}{ext.CSS}{EXTRA}</style></head><body>{page1}{page2}</body></html>'''
open('vp_a3.html', 'w', encoding='utf-8').write(doc); print('ok vp_a3.html', len(doc))
