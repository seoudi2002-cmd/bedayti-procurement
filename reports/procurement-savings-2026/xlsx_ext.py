# exec'd by build_xlsx.py before sheet ordering: KPI scorecard + SWOT/priorities sheets (rebuilt 2026-12-06)
kp = sheet('مؤشرات الأداء', [5, 40, 16, 16, 14, 16, 50], tab=GN)
band(kp, 'مؤشرات أداء المشتريات 2026', 'الفعلي 2026 · مقارنة 2025 حيث تتوفر · مستهدف 2027 فقط حيث حددت الخطوات القادمة رقمًا', 7)
header(kp, 5, ['م', 'المؤشر', 'الفعلي 2026', 'المقارنة', 'قيمة المقارنة', 'مستهدف 2027', 'طريقة الحساب'])
LIVE = {'sav_spend': f"='ملخص الوفر'!D25", 'sav_po': f"='ملخص الوفر'!D24"}
for i, k in enumerate(P['kpi']):
    r = 6 + i
    pct = k['f'] == 'pct'
    fm = ('0%' if k['d'] == 0 else PCT) if pct else ('0.0' if k['d'] == 1 else NUM)
    body(kp.cell(r, 1, i + 1), al=C); body(kp.cell(r, 2, k['k']), bold=True)
    body(kp.cell(r, 3, LIVE.get(k['id'], round(k['v'], 4) if pct else math.floor(k['v'] * 10 + 0.5) / 10)), fm, True, R)
    if k['y25'] is not None:
        body(kp.cell(r, 4, k['_c'][0] if k['_c'] else '2025'))
        body(kp.cell(r, 5, round(k['y25'], 4) if pct else math.floor(k['y25'] * 10 + 0.5) / 10), fm, al=R)
    if k['tgt'] is not None:
        body(kp.cell(r, 6, k['tgt']), fm, al=R)
    body(kp.cell(r, 7, k['note'] + (' · ' + k['sub'] if k.get('sub') else '')))
    kp.row_dimensions[r].height = 30
kp.cell(16, 2, 'المستهدف مكتوب فقط للمؤشرات التي حددت لها خطوات 2027 رقمًا (تغطية 85% وكشف مقارنة بثلاث عروض لكل أمر). نسبتا الوفر معادلات حية من «ملخص الوفر».').font = F(9, False, '6B6B6B')
kp.cell(16, 2).alignment = R; kp.merge_cells('B16:G16')

sw = sheet('تحليل SWOT وأولويات 2027', [18, 46, 18, 70, 42], tab=OR)
band(sw, 'استدامة وفر المشتريات وتحليل SWOT وأولويات 2027', 'نهائي بعد المطابقة الكاملة مع فولدر المعاملات (06/12/2026) · البيانات حتى ' + P['data_to'], 5)
sw.cell(4, 1, 'أساس قياس كل جنيه في الإجمالي').font = F(12, True, OR)
header(sw, 5, ['أساس القياس', 'الوصف', 'الوفر', 'نوع الإثبات · التكرار', 'الربط بملخص الوفر'])
LREF = {'comp': 'C11', 'rate': 'C12', 'list': 'C13', 'nego': 'C14', 'ar_inc': 'C16', 'ar_sur': 'C17', 'horus': 'C18', 'agora': 'C19', 'horus_own': 'C20'}
for i, b in enumerate(P['basis']):
    r = 6 + i
    body(sw.cell(r, 1, b['k']), bold=True); body(sw.cell(r, 2, b['d']))
    body(sw.cell(r, 3, '=' + '+'.join(f"'ملخص الوفر'!{LREF[x]}" for x in b['lines'])), NUM, True)
    body(sw.cell(r, 4, f"{b['ev']} · {b['rec']}")); body(sw.cell(r, 5, ' + '.join(LREF[x] for x in b['lines'])))
    sw.row_dimensions[r].height = 34
rb = 6 + len(P['basis'])
sw.cell(rb, 1, 'الإجمالي'); sw.cell(rb, 3, f'=SUM(C6:C{rb - 1})')
for k in range(1, 6):
    sw.cell(rb, k).fill = fill(OR); sw.cell(rb, k).font = F(11, True, 'FFFFFF'); sw.cell(rb, k).alignment = R
sw.cell(rb, 3).number_format = NUM
r = rb + 2
sw.cell(r, 1, 'ملاحظات القياس').font = F(12, True, OR)
for m in P['method_notes']:
    r += 1
    body(sw.cell(r, 1, m['h']), bold=True); sw.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5); body(sw.cell(r, 2, m['t']))
    sw.row_dimensions[r].height = 48
r += 2
sw.cell(r, 1, 'تحليل SWOT').font = F(12, True, OR); r += 1
header(sw, r, ['المحور', 'البند', 'الرقم', 'الدليل', 'لماذا يهم · المصدر'])
QN = {'S': 'نقاط القوة', 'W': 'نقاط الضعف', 'O': 'الفرص', 'T': 'التهديدات'}
for q in 'SWOT':
    for x in P['swot'][q]:
        r += 1
        for k, v in enumerate([QN[q], x['h'], f"{x['fig']} · {x['figs']}", x['ev'], x['why'] + ' · المصدر: ' + x['src']], 1):
            body(sw.cell(r, k, v), bold=k <= 2)
        sw.row_dimensions[r].height = 80
r += 2
sw.cell(r, 1, 'مصفوفة TOWS').font = F(12, True, OR); r += 1
header(sw, r, ['التقاطع', 'الاسم', 'الأولوية', 'الإجراء', 'التقاطع بين'])
for t in P['tows']:
    r += 1
    for k, v in enumerate([t['code'], t['name'], t['prio'], t['act'], t['pair']], 1):
        body(sw.cell(r, k, v), bold=k == 1, al=C if k in (1, 3) else R)
    sw.row_dimensions[r].height = 34
r += 2
sw.cell(r, 1, 'أولويات 2027 (ما لم يُعتمد بعد موسوم «مقترح»)').font = F(12, True, OR)
for p_ in P['prio']:
    r += 1
    body(sw.cell(r, 1, f"أولوية {p_['id']}"), bold=True); sw.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    body(sw.cell(r, 2, p_['t'] + ' · ' + p_['merged']), bold=True)
    for a in p_['acts']:
        r += 1; sw.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5); body(sw.cell(r, 2, '• ' + a)); sw.row_dimensions[r].height = 32
    r += 1; sw.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    body(sw.cell(r, 2, f"المسؤول: {p_['owner']} (مقترح) · التوقيت: {p_['timing']} (مقترح)"))
    r += 1; header(sw, r, ['', 'مؤشر القياس', 'الحالي 2026', 'طريقة الحساب', 'المستهدف (مقترح)'])
    for k_ in p_['kpis']:
        r += 1
        for k, v in enumerate(['', k_['k'], k_['now'], k_['den'], k_['tgt']], 1):
            body(sw.cell(r, k, v), bold=k == 2)
        sw.row_dimensions[r].height = 32
    r += 1
r += 1
body(sw.cell(r, 1, 'الأثر السنوي المتوقع للعقود من 2027'), bold=True); body(sw.cell(r, 3, round(P['sus']['recur_year'], 2)), NUM, True)
body(sw.cell(r, 4, 'حورس + أجورا · أثر سنة كاملة من 2027'))

# VP request (06/12/2026): supplier contracts register, supplier compliance, net savings after exit costs
cr = sheet('سجل عقود الموردين', [28, 18, 14, 50, 16, 14, 42], tab=GN)
band(cr, 'سجل عقود الموردين والتزامهم', 'عقود الخدمات المتكررة وحالتها في 2026 (جنيه شامل الضريبة) · التزام الموردين · صافي الوفر بعد تكاليف الخروج', 7)
header(cr, 5, ['المورد', 'الخدمة', 'الحالة', 'المدة والشروط', 'المدفوع 2026', 'وفر 2026', 'الإجراء القادم'])
for i, c_ in enumerate(P['contracts_reg']):
    r = 6 + i
    vals = [c_['sup'], c_['svc'], c_['status'], c_['term'], round(c_['paid'], 2), round(c_['sav'], 2) if c_['sav'] else '—',
            c_['nxt'] + ('' if c_['nxt'] == 'لا يوجد' else ' (مقترح)')]
    for k, v in enumerate(vals, 1):
        body(cr.cell(r, k, v), NUM if k in (5, 6) and v != '—' else None, k in (1, 6))
    cr.row_dimensions[r].height = 34
r = 6 + len(P['contracts_reg']) + 1
cr.cell(r, 1, 'التزام الموردين').font = F(12, True, OR)
for t in [P['compliance']['t'], P['compliance']['reg'], f"مؤشر 2027 (مقترح): {P['compliance']['kpi']}، {P['compliance']['kpi_now']}، والمستهدف يُحدد بعد قياس خط الأساس."]:
    r += 1; cr.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7); body(cr.cell(r, 1, t)); cr.row_dimensions[r].height = 24
r += 2
cr.cell(r, 1, 'صافي الوفر بعد خصم تكاليف الخروج').font = F(12, True, OR)
for lab, v in [('إجمالي وفر 2026', "='ملخص الوفر'!C21"), ('تكاليف الخروج من العقود', 0), ('صافي الوفر', None)]:
    r += 1; body(cr.cell(r, 1, lab), bold=True)
    body(cr.cell(r, 5, v if v is not None else f'=E{r-2}-E{r-1}'), NUM, lab == 'صافي الوفر')
r += 1; cr.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7); body(cr.cell(r, 1, P['net']['t']))
# cost avoided by the Horus contract vs owning and running the same fleet; inside the 2026 total since 08/12/2026
A = P['avoid']
r += 2
cr.cell(r, 1, f'تكلفة تم تجنبها بعقد حورس · مضافة لإجمالي وفر 2026 بقيمة {A["in_total"]:,.0f} جنيه (يناير–نوفمبر)').font = F(12, True, OR)
r += 1; header(cr, r, ['الموديل', 'الفئة', 'عدد الماكينات', 'سعر الحبر · العمر (صفحة)', 'الطباعة الشهرية', 'أحبار ودرامات (أدنى)', 'أحبار ودرامات (أعلى)'])
for x in A['rows']:
    r += 1
    for k, v in enumerate([x['model'], x['cls'], x['n'], f"{x['toner']:,} · {x['ty']:,}", x['pages'], round(x['c_lo'], 2), round(x['c_hi'], 2)], 1):
        body(cr.cell(r, k, v), NUM if k in (5, 6, 7) else None)
for lab, lo, hi in [('الأحبار والدرامات حسب الطباعة الفعلية', A['cons_lo'], A['cons_hi']),
                    (f"الماكينات موزعة على {A['life']} سنوات + صيانة {int(A['mnt']*100)}% (متوسط سعر {A['mp_lo']:,} – {A['mp_hi']:,} جنيه)", A['fleet_lo'], A['fleet_hi']),
                    ('تكلفة الملكية الذاتية في السنة', A['own_lo'], A['own_hi']),
                    ('تكلفة عقد حورس في السنة (شامل الضريبة)', A['horus'], A['horus']),
                    ('التكلفة التي تم تجنبها في السنة', A['lo'], A['hi'])]:
    r += 1; body(cr.cell(r, 1, lab), bold=True); cr.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    body(cr.cell(r, 6, round(lo, 2)), NUM, True); body(cr.cell(r, 7, round(hi, 2)), NUM, True)
for t in [A['method'], A['assume'] + ' ' + A['sep']]:
    r += 1; cr.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7); body(cr.cell(r, 1, t)); cr.row_dimensions[r].height = 34
