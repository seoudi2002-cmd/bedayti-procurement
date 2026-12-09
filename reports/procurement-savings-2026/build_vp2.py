"""VP (Deputy CEO) pack, all 16 items: Excel (file 7) + multi-page A3 (file 8).
Procurement figures from pack.json; admin/branch figures from vp2.json (built by /home/user/vp/vp2data.py).
Render: node render.js vp_a3.html vp"""
import re, json, ast, collections
_parts = ast.literal_eval(open('/tmp/parts.py').read()) if False else None
src = open('build_vp.py', encoding='utf-8').read()
exec(src[:src.index("NP = 2")])                      # theme, ext, procurement aggregates (cat, sup_all, top5_sh ...)
src = src.replace("'حساب معلن' if l_['id'] == 'horus_own' else 'مستند مباشر'", "'حساب معلن' if l_['id'] in ('horus_own', 'cars') else 'مستند مباشر'")
# HQ vehicles cost reduction (user choice 2026-12-09): Apr–Nov actual vs Q1 monthly average
_vc = json.load(open('cars.json', encoding='utf-8')); _vm = _vc['mon']; _q1 = sum(m['tot'] for m in _vm[:3]) / 3
CAR_SAVE = round(sum(_q1 - m['tot'] for m in _vm[3:11]), 2)
_T0 = T
P['lines'].append(dict(id='cars', grp='ct', k='خفض مصروفات تشغيل سيارات المركز الرئيسي', v=CAR_SAVE,
    how=f'متوسط الإنفاق الشهري في الربع الأول {f0(_q1)} × 8 أشهر − الإنفاق الفعلي أبريل–نوفمبر', proof='تقرير مصروفات سيارات المركز الرئيسي 2026', n=None))
T = T + CAR_SAVE; P['total'] = T; NT['gross'] = T; NT['net'] = T
SU['doc_sh'] = (SU['doc_sh'] * _T0 + CAR_SAVE) / T
V = json.load(open('vp2.json', encoding='utf-8'))
B = V['branches']; HQ = V['hq_leases']
NB = len(B)
PN = V['per']['n']
act = [b for b in B if b['months'] >= PN]
AVG = V['avg_pm']
rent9 = sum(b['rent9'] for b in B) + sum(h['p9'] for h in HQ)
rent11 = sum(b['rent11'] for b in B) + sum(h['p11'] for h in HQ)
rent_m = sum(b['rent_m'] or 0 for b in B) + sum(h['rent_m'] or 0 for h in HQ)
NL = NB + len(HQ)
REN = V['ren']; ren27 = [r for r in REN if r['end'].startswith('2027')]
R25 = V['r2526']; inc = R25['b'] / R25['a'] - 1
U = V['util']
emp = sum(b['emp'] or 0 for b in B); area = sum(b['area'] or 0 for b in B)
withA = [b for b in act if b['emp'] and b['area']]
pe = sum(b['pm'] for b in withA) / sum(b['emp'] for b in withA)
pa = sum(b['pm'] for b in withA) / sum(b['area'] for b in withA)
hi = sorted(act, key=lambda b: -b['pm'])[:10]
lo = sorted(act, key=lambda b: b['pm'])[:5]
gov = collections.defaultdict(lambda: dict(n=0, emp=0, area=0, rent=0.0, cost=0.0))
for b in B:
    g = gov[b['gov']]; g['n'] += 1; g['emp'] += b['emp'] or 0; g['area'] += b['area'] or 0; g['rent'] += b['rent_m'] or 0; g['cost'] += b['tot']
GOV = sorted(gov.items(), key=lambda x: -x[1]['n'])
CTL, CTLT, OPX = V['ctl'], V['ctl_total'], V['opex_total']
MT = V['maint_types']; DV = V['dev']
IT = V['it']; it_egp = sum(i['egp'] or 0 for i in IT); it_usd = sum(i['usd'] or 0 for i in IT)
utilB = sorted(B, key=lambda b: -b['util'])
DOCSH = SU['doc_sh']
VC = json.load(open('cars.json', encoding='utf-8')); VK = VC['K']; VM = VC['mon']; VCARS = VC['cars']
v_drop = 1 - VK['q4'] / VK['q1']; v_mdrop = 1 - VK['q4m'] / VK['q1m']; v_save_m = VK['q1'] - VK['q4']
v_fuel_up = VK['p_now'] / VK['p_jan'] - 1; v_fine_sh = VK['fines'] / VK['total']; v_ins = VK['acc_ins'] / VK['acc']
VCARS = sorted(VCARS, key=lambda c: -c['tot'])
v_fkm = sum(m['fuel'] for m in VM if m['km']) / sum(m['km'] for m in VM if m['km'])
NCAR = sum(1 for c in VCARS if not c['role'].startswith('بيعت'))

# ---------------------------------------------------------------- the 16 items, in the VP's order
REQ = [
    ('سجل عقود الإيجار', f'{NL} عقد إيجار ساري: {NB} فرعًا و{len(HQ)} مقرات للمركز الرئيسي، بتاريخ البداية والنهاية والتأمين والمقدم والإيجار الشهري لكل عقد.', f'{NL} عقد', 'سجل عقود الإيجار'),
    ('مصروفات المشتريات', f'المدفوعات المُدارة {f0(P["spend"])} جنيه، منها {f0(P["spend_po"])} بأوامر شراء ({cov*100:.0f}%). أوامر الشراء الصادرة {f0(po_v)} جنيه على {P["po_n"]} أمر و{P["po_sup"]} مورد.', f0(P['spend']), 'المصروفات والتركز'),
    ('المرافق (كهرباء ومياه وغيرها)', f'المرافق يناير–نوفمبر {f0(U["total"])} جنيه: المركز الرئيسي {f0(U["hq"])} والفروع {f0(U["br"])}، بمتوسط {f0(U["br"]/NB/PN)} جنيه للفرع شهريًا.', f0(U['total']), 'المرافق'),
    ('طلبات الصيانة', f'{sum(m["n"] for m in MT)} طلب صيانة منفذ بقيمة {f0(sum(m["v"] for m in MT))} جنيه، و{DV["n"]} جهازًا تقنيًا استُلم للصيانة أُعيد منها {DV["fixed"]} للخدمة ({DV["fixed"]/DV["n"]*100:.0f}%).', f'{sum(m["n"] for m in MT)} طلب', 'الصيانة'),
    ('عقود الموردين', f'{len(CR)} عقود خدمات متكررة (أرامكس وحورس وأجورا) و{len(IT)} عقود تقنية معلومات وأمن سيبراني بقيمة {f0(it_egp)} جنيه و{f0(it_usd)} دولار، بالحالة وموعد التجديد.', f'{len(CR) + len(IT)} عقدًا', 'عقود الموردين والتزامهم'),
    ('الإيجار لكل فرع', f'الإيجار الشهري الحالي لكل فرع ومقر. إجمالي الإيجار الشهري {f0(rent_m)} جنيه، والمسدد يناير–نوفمبر {f0(rent11)} جنيه.', f0(rent_m), 'سجل عقود الإيجار'),
    ('المصروفات التشغيلية القابلة للتحكم', f'القابل للتحكم {f0(CTLT)} جنيه يناير–نوفمبر = {CTLT/OPX*100:.1f}% من المصروفات التشغيلية والإدارية بدون الأجور، وأكبره الطباعة والضيافة والنظافة والانتقالات. ومصروفات سيارات المركز الرئيسي انخفض متوسطها الشهري {v_drop*100:.1f}% في أكتوبر–نوفمبر عن الربع الأول.', f0(CTLT), 'المصروفات القابلة للتحكم'),
    ('التكلفة لكل فرع نشط', f'متوسط تكلفة الفرع {f0(AVG)} جنيه شهريًا (إيجار + مصروفات قابلة للتحكم)، أي {f0(pe)} جنيه للموظف و{f0(pa)} جنيه للمتر شهريًا.', f0(AVG), 'تكلفة الفروع'),
    ('وفورات المشتريات', f'وفر محقق {f0(T)} جنيه = {T/P["spend"]*100:.1f}% من المدفوعات، مفصل في {len(P["lines"])} بنود، منه {f0(SU["own"])} تكلفة تم تجنبها بعقد حورس و{f0(CAR_SAVE)} خفض مصروفات سيارات المركز الرئيسي.', f0(T), 'الوفورات وصافيها'),
    ('الالتزام بمستوى خدمة الصيانة', f'نسبة استعادة الأجهزة للخدمة {DV["fixed"]/DV["n"]*100:.0f}% في النصف الأول. من 2027 يُقاس زمن الإصلاح من تاريخ البلاغ حتى الإغلاق وفق دليل الإجراءات، بمستوى خدمة ملزم في عقد الصيانة الإطاري.', f'{DV["fixed"]/DV["n"]*100:.0f}%', 'الصيانة'),
    ('مدى التزام الموردين', f'{CP["t"]} مؤشر 2027: {CP["kpi"]}.', 'صفر غرامات', 'عقود الموردين والتزامهم'),
    ('جدول تجديد عقود الإيجار', f'{len(REN)} عقدًا تنتهي حتى 2028، منها {len(ren27)} في 2027، بموعد إخطار قبل الانتهاء بـ90 يومًا لكل عقد.', f'{len(ren27)} في 2027', 'جدول التجديد'),
    ('مقارنة الفروع مرتفعة التكلفة', f'أعلى 10 فروع تكلفة بين {f0(hi[-1]["pm"])} و{f0(hi[0]["pm"])} جنيه شهريًا مقابل متوسط {f0(AVG)}، مع تفصيل الإيجار والمصروفات والتكلفة للموظف والمتر.', f'{hi[0]["pm"]/AVG:.1f}×', 'تكلفة الفروع'),
    ('مدى تركز الإنفاق لدى الموردين', f'أكبر 3 موردين = {P["top3_sh"]*100:.0f}% من قيمة أوامر الشراء ({"، ".join(t["k"] for t in TOP3)})، وأكبر 5 = {top5_sh*100:.0f}%.', f'{P["top3_sh"]*100:.0f}%', 'المصروفات والتركز'),
    ('صافي الوفورات بعد خصم تكاليف الخروج', f'تكاليف الخروج صفر، فصافي الوفر = {f0(NT["net"])} جنيه. {NT["t"]}', f0(NT['net']), 'الوفورات وصافيها'),
    ('انتشار الفروع ومواقعها', f'{NB} فرعًا في {len(GOV)} محافظة، {f0(emp)} موظفًا على {f0(area)} م². أكبر انتشار: ' + '، '.join(f'{k} {v["n"]}' for k, v in GOV[:3]) + '.', f'{NB} فرعًا', 'انتشار الفروع'),
]
assert len(REQ) == 16

# ================================================================ Excel
exec(src[src.index("# ================================================================ Excel"):src.index("# 1. requirements map")])
SUB = 'بدايتي للتمويل متناهي الصغر · المشتريات: يناير – نوفمبر 2026 · الشئون الإدارية والفروع: دفاتر المالية والإيجارات يناير – نوفمبر 2026'
def table(ws, r0, cols, data, fmts, bold_first=False):
    header(ws, r0, cols)
    for i, row in enumerate(data):
        for j, v in enumerate(row, 1):
            body(ws.cell(r0 + 1 + i, j, v), fmts.get(j), bold=(j == 1 and bold_first), al=C if isinstance(v, (int, float)) and fmts.get(j) is None else R)
    return r0 + 1 + len(data)

# 0. executive summary: big savings number first
ex = sheet('الملخص التنفيذي', [5, 34, 82, 16, 26])
band(ex, 'طلبات نائب الرئيس التنفيذي · الملخص التنفيذي', SUB, 5)
ex.merge_cells('B4:E4'); c = ex.cell(4, 2, f'إجمالي الوفر المحقق 2026: {f0(T)} جنيه'); c.font = F(22, True, GNc); c.alignment = R; ex.row_dimensions[4].height = 40
ex.merge_cells('B5:E5'); c = ex.cell(5, 2, f'{T/P["spend"]*100:.1f}% من المدفوعات المُدارة · صافي الوفر بعد تكاليف الخروج {f0(NT["net"])} جنيه · الأثر السنوي المتوقع للعقود من 2027 {f0(SU["recur_year"])} جنيه'); c.font = F(11, True, GRc); c.alignment = R
header(ex, 7, ['م', 'بند الوفر', 'طريقة الحساب', 'الوفر', 'الإثبات'])
for i, l_ in enumerate(sorted(P['lines'], key=lambda l: -l['v'])):
    r = 8 + i
    for j, v in enumerate([i + 1, l_['k'], l_['how'], round(l_['v'], 2), l_['proof']], 1):
        body(ex.cell(r, j, v), NUM if j == 4 else None, j in (2, 4), C if j == 1 else R)
    ex.row_dimensions[r].height = 34
r = 8 + len(P['lines'])
body(ex.cell(r, 2, 'إجمالي الوفر المحقق 2026'), bold=True, color=GNc); body(ex.cell(r, 4, f'=SUM(D8:D{r-1})'), NUM, True, color=GNc)
r += 2
ex.cell(r, 2, 'الطلبات الـ16 وإجاباتها').font = F(13, True, ORc)
header(ex, r + 1, ['م', 'الطلب', 'الإجابة', 'الرقم', 'التفاصيل في ورقة'])
for i, (k, ans, fig, ref) in enumerate(REQ):
    rr = r + 2 + i
    for j, v in enumerate([i + 1, k, ans, fig, ref], 1):
        body(ex.cell(rr, j, v), bold=j in (2, 4), al=C if j == 1 else R)
    ex.row_dimensions[rr].height = 46 if len(ans) > 100 else 32
ex.freeze_panes = 'A4'

# 1-3. savings, spend & concentration, contracts (same as before)
exec(src[src.index("# 2. spend and concentration"):src.index("for ws in wb:\n    ws.page_setup")])
r = cr.max_row + 2
cr.cell(r, 1, 'عقود البنية التحتية وتقنية المعلومات والأمن السيبراني').font = F(12, True, ORc)
r = table(cr, r + 1, ['البند', 'الوصف', 'المورد', 'أمر الشراء', 'جنيه', 'دولار', 'التجديد القادم'],
          [[i['k'], i['d'], i['sup'], i['po'], i['egp'], i['usd'], i['ren'] or '—'] for i in IT], {5: NUM, 6: NUM})
body(cr.cell(r, 1, 'الإجمالي'), bold=True); body(cr.cell(r, 5, round(it_egp)), NUM, True); body(cr.cell(r, 6, round(it_usd)), NUM, True)

# 4. leases register + rent per branch
ls_ = sheet('سجل عقود الإيجار', [13, 30, 12, 12, 14, 16, 16], tab=GNc)
band(ls_, 'سجل عقود الإيجار والإيجار لكل فرع ومقر', SUB, 7)
ls_.merge_cells('A4:G4'); ls_.cell(4, 1, f'{NL} عقدًا ({NB} فرعًا + {len(HQ)} مقرات للمركز الرئيسي) · الإيجار الشهري الحالي {f0(rent_m)} جنيه · المسدد يناير–سبتمبر {f0(rent9)} · يناير–نوفمبر {f0(rent11)} جنيه').font = F(11, True, ORc)
data = [[b['gov'], b['br'], b['start'], b['end'], b['rent_m'], b['rent9'], b['rent11']] for b in sorted(B, key=lambda b: (b['gov'], b['br']))]
data += [['المركز الرئيسي', h['k'], h['start'], h['end'], h['rent_m'], h['p9'], h['p11']] for h in HQ]
r = table(ls_, 5, ['المحافظة', 'الفرع / المقر', 'بداية العقد', 'نهاية العقد', 'الإيجار الشهري الحالي', 'المسدد يناير–سبتمبر', 'المسدد يناير–نوفمبر'], data, {5: NUM, 6: NUM, 7: NUM})
body(ls_.cell(r, 2, 'الإجمالي'), bold=True)
for j, L_ in ((5, 'E'), (6, 'F'), (7, 'G')): body(ls_.cell(r, j, f'=SUM({L_}6:{L_}{r-1})'), NUM, True)
r += 2
ls_.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
ls_.cell(r, 1, f'الزيادة التعاقدية في الإيجار: نفس {R25["n"]} فرعًا يناير–سبتمبر {f0(R25["a"])} في 2025 → {f0(R25["b"])} في 2026 (+{inc*100:.1f}%)، وهي الزيادات السنوية المنصوص عليها في العقود.').font = F(10, True, GRc)
ls_.freeze_panes = 'A6'

# 5. renewal schedule
rn = sheet('جدول التجديد', [13, 13, 36, 16, 16, 18])
band(rn, 'جدول تجديد عقود الإيجار حتى 2028', SUB, 6)
rn.merge_cells('A4:F4'); rn.cell(4, 1, f'{len(REN)} عقدًا تنتهي حتى نهاية 2028، منها {len(ren27)} في 2027 · موعد الإخطار قبل الانتهاء بـ90 يومًا · التفاوض على التجديد يبدأ من موعد الإخطار').font = F(11, True, ORc)
table(rn, 5, ['تاريخ النهاية', 'المحافظة', 'الفرع / المقر', 'الإيجار الشهري الحالي', 'سنة التجديد', 'موعد الإخطار'], [[x['end'], x['gov'], x['k'], x['rent'], x['st'].replace('يتجدد ', ''), x['notice']] for x in REN], {4: NUM})
rn.freeze_panes = 'A6'

# 6. branch cost + high-cost comparison
bc = sheet('تكلفة الفروع', [13, 18, 9, 14, 13, 15, 15, 13, 9, 9, 9, 12, 12], tab=GNc)
band(bc, 'التكلفة لكل فرع نشط ومقارنة الفروع مرتفعة التكلفة', SUB, 13)
bc.merge_cells('A4:M4'); bc.cell(4, 1, f'التكلفة = الإيجار المسدد + المصروفات القابلة للتحكم في دفاتر المالية (يناير–نوفمبر 2026) · متوسط الفرع {f0(AVG)} جنيه شهريًا · {f0(pe)} جنيه للموظف · {f0(pa)} جنيه للمتر · مرتبة من الأعلى').font = F(11, True, ORc)
data = [[b['gov'], b['br'], b['months'], b['rent11'], b['util'], b['ctl'], b['tot'], b['pm'], (b['pm'] / AVG) if b['pm'] else None, b['emp'], b['area'],
         (b['pm'] / b['emp']) if b['pm'] and b['emp'] else None, (b['pm'] / b['area']) if b['pm'] and b['area'] else None] for b in sorted(B, key=lambda b: -(b['pm'] or 0))]
r = table(bc, 5, ['المحافظة', 'الفرع', 'شهور النشاط', 'الإيجار المسدد', 'منها: المرافق', 'المصروفات القابلة للتحكم', 'إجمالي التكلفة', 'متوسط شهري', '× المتوسط', 'الموظفون', 'المساحة م²', 'للموظف شهريًا', 'للمتر شهريًا'], data,
          {4: NUM, 5: NUM, 6: NUM, 7: NUM, 8: NUM, 9: '0.00', 12: NUM, 13: NUM})
for i in range(10):
    for j in range(1, 14): bc.cell(6 + i, j).fill = fill('FDEDE3')
bc.freeze_panes = 'C6'

# 7. utilities
ut = sheet('المرافق', [13, 22, 18])
band(ut, 'المرافق: كهرباء ومياه وغاز', SUB, 3)
ut.merge_cells('A4:C4'); ut.cell(4, 1, f'يناير–نوفمبر 2026 من دفاتر المالية: الإجمالي {f0(U["total"])} = المركز الرئيسي {f0(U["hq"])} + الفروع {f0(U["br"])} · الإنترنت والتليفون ضمن بند الاتصالات').font = F(11, True, ORc)
data = [['المركز الرئيسي', 'المركز الرئيسي', U['hq']]] + [[b['gov'], b['br'], b['util']] for b in utilB]
r = table(ut, 5, ['المحافظة', 'الجهة', 'المرافق يناير–نوفمبر'], data, {3: NUM})
body(ut.cell(r, 2, 'الإجمالي'), bold=True); body(ut.cell(r, 3, f'=SUM(C6:C{r-1})'), NUM, True)
ut.freeze_panes = 'A6'

# 8. controllable opex
oc = sheet('المصروفات القابلة للتحكم', [34, 18, 12])
band(oc, 'المصروفات التشغيلية القابلة للتحكم', SUB, 3)
oc.merge_cells('A4:C4'); oc.cell(4, 1, f'يناير–نوفمبر 2026 · القابل للتحكم {f0(CTLT)} جنيه = {CTLT/OPX*100:.1f}% من المصروفات التشغيلية والإدارية بدون الأجور ({OPX/1e6:.1f} مليون)').font = F(11, True, ORc)
r = table(oc, 5, ['البند', 'يناير–نوفمبر 2026', 'النسبة'], [[c_['k'], c_['v'], None] for c_ in CTL], {2: NUM, 3: PCT})
for i in range(len(CTL)): body(oc.cell(6 + i, 3, f'=B{6+i}/$B${r}'), PCT)
body(oc.cell(r, 1, 'الإجمالي'), bold=True); body(oc.cell(r, 2, f'=SUM(B6:B{r-1})'), NUM, True)

# 8b. HQ vehicles
vc = sheet('سيارات المركز الرئيسي', [16, 22, 30, 14, 12, 12, 12, 12, 13, 9, 12, 10])
band(vc, 'مصروفات سيارات المركز الرئيسي 2026', 'بدايتي للتمويل متناهي الصغر · الشئون الإدارية · يناير – ديسمبر 2026 (ديسمبر حتى تاريخه) · المصدر: تقرير مصروفات سيارات المركز الرئيسي', 12)
vc.merge_cells('A4:L4'); vc.cell(4, 1, f'متوسط الإنفاق الشهري في أكتوبر–نوفمبر {f0(VK["q4"])} جنيه مقابل {f0(VK["q1"])} في الربع الأول: انخفاض {v_drop*100:.1f}% ووفر شهري {f0(v_save_m)} جنيه · متوسط الصيانة والتشغيل الشهري أقل {v_mdrop*100:.0f}%').font = F(11, True, GNc)
vkp = [('الإجمالي حتى تاريخه', VK['total'], NUM), ('منه الصيانة والتشغيل', VK['maint'], NUM), ('منه الوقود', VK['fuel'], NUM), ('التشغيل بدون الحوادث', VK['noacc'], NUM),
       ('المسترد من التأمين', VK['acc_ins'], NUM), ('تغطية التأمين للحوادث', v_ins, PCT), ('المسافة المقطوعة (كم)', VK['km'], NUM), ('الوقود (لتر)', VK['lit'], NUM),
       ('خفض متوسط تكلفة الأودي Q7 (يوليو–نوفمبر)', VK['audi_cut'], PCT), ('المخالفات من الإجمالي', v_fine_sh, PCT)]
r = table(vc, 6, ['المؤشر', 'القيمة'], [[k, v] for k, v, _ in vkp], {})
for i, (_, _, fm) in enumerate(vkp): vc.cell(7 + i, 2).number_format = fm
r += 1; vc.cell(r, 1, 'الإنفاق الشهري').font = F(12, True, ORc)
r0 = r + 1
r = table(vc, r0, ['الشهر', 'صيانة وتشغيل', 'وقود', 'الإجمالي', 'لترات', 'المسافة (كم)'], [[m['m'], m['maint'], m['fuel'], None, m['lit'], m['km']] for m in VM], {2: NUM, 3: NUM, 4: NUM, 5: NUM, 6: NUM})
for i in range(12): body(vc.cell(r0 + 1 + i, 4, f'=B{r0+1+i}+C{r0+1+i}'), NUM, True)
body(vc.cell(r, 1, 'الإجمالي'), bold=True)
for j, L_ in ((2, 'B'), (3, 'C'), (4, 'D'), (5, 'E'), (6, 'F')): body(vc.cell(r, j, f'=SUM({L_}{r0+1}:{L_}{r-1})'), NUM, True)
r += 2; vc.cell(r, 1, 'المقارنة الربع سنوية (متوسط شهري)').font = F(12, True, ORc)
r = table(vc, r + 1, ['الفترة', 'صيانة وتشغيل', 'وقود', 'الإجمالي', 'مقابل الربع الأول'],
          [[k, a, b, a + b, (a + b) / VK['q1'] - 1] for k, a, b in [('الربع الأول', VK['q1m'], VK['q1f']), ('الربع الثاني', VK['q2'] - sum(m['fuel'] for m in VM[3:6]) / 3, sum(m['fuel'] for m in VM[3:6]) / 3),
           ('الربع الثالث', VK['q3'] - sum(m['fuel'] for m in VM[6:9]) / 3, sum(m['fuel'] for m in VM[6:9]) / 3), ('أكتوبر–نوفمبر', VK['q4m'], VK['q4f'])]], {2: NUM, 3: NUM, 4: NUM, 5: PCT})
vc.cell(r, 1, f'سعر لتر الوقود ارتفع {v_fuel_up*100:.0f}% منذ يناير ({VK["p_jan"]:.2f} ← {VK["p_now"]:.2f} جنيه)، والانخفاض تحقق رغم ذلك من الصيانة والتشغيل.').font = F(10, True, GRc)
r += 2; vc.cell(r, 1, 'الإنفاق حسب السيارة').font = F(12, True, ORc)
r0 = r + 1
r = table(vc, r0, ['رقم السيارة', 'الطراز', 'جهة الاستخدام', 'صيانة وإصلاحات', 'تراخيص وتأمين', 'مخالفات', 'تشغيل يومي', 'وقود', 'الإجمالي', 'الحصة', 'متوسط شهري', 'وقود / كم'],
          [[c['p'], c['m'], c['role'], c['maint'], c['lic'], c['fine'], c['daily'], c['fuel'], None, None, c['pm'], c['fkm']] for c in VCARS],
          {4: NUM, 5: NUM, 6: NUM, 7: NUM, 8: NUM, 11: NUM, 12: '0.00'})
for i in range(len(VCARS)):
    rr = r0 + 1 + i; body(vc.cell(rr, 9, f'=SUM(D{rr}:H{rr})'), NUM, True); body(vc.cell(rr, 10, f'=I{rr}/$I${r}'), PCT)
body(vc.cell(r, 1, 'إجمالي الأسطول'), bold=True)
for j in range(4, 10): L_ = CL(j); body(vc.cell(r, j, f'=SUM({L_}{r0+1}:{L_}{r-1})'), NUM, True)
r += 2; vc.cell(r, 1, 'الإنفاق الشهري لكل سيارة').font = F(12, True, ORc)
MON12 = [m['m'] for m in VM]
r0 = r + 1
r = table(vc, r0, ['رقم السيارة', 'الطراز'] + MON12[:10], [[c['p'], c['m']] + c['mon'][:10] for c in VCARS], {j: NUM for j in range(3, 13)})
r = table(vc, r + 1, ['رقم السيارة', 'الطراز', MON12[10], MON12[11], 'الإجمالي'], [[c['p'], c['m'], c['mon'][10], c['mon'][11], sum(c['mon'])] for c in VCARS], {3: NUM, 4: NUM, 5: NUM})
r += 1; vc.cell(r, 1, 'أكبر بنود الإنفاق (10 آلاف جنيه فأكثر)').font = F(12, True, ORc)
r = table(vc, r + 1, ['الشهر', 'رقم السيارة', 'الطراز', 'البند', 'المبلغ'], [[b['mo'], b['p'], b['m'], b['k'], b['v']] for b in VC['big']], {5: NUM})
body(vc.cell(r, 1, f'الإجمالي ({len(VC["big"])} بندًا)'), bold=True); body(vc.cell(r, 5, f'=SUM(E{r-len(VC["big"])}:E{r-1})'), NUM, True)

# 9. maintenance
mn = sheet('الصيانة', [30, 14, 16, 60], tab=GNc)
band(mn, 'طلبات الصيانة والالتزام بمستوى الخدمة', SUB, 4)
r = table(mn, 5, ['نوع الصيانة', 'القيمة', '', ''], [[m['k'], m['v'], '', ''] for m in MT], {2: NUM})
body(mn.cell(r, 1, f'الإجمالي ({sum(m["n"] for m in MT)} طلبًا)'), bold=True); body(mn.cell(r, 2, f'=SUM(B6:B{r-1})'), NUM, True)
r += 2; mn.cell(r, 1, 'صيانة الأجهزة التقنية (النصف الأول 2026)').font = F(12, True, ORc)
r = table(mn, r + 1, ['المؤشر', 'القيمة', '', ''], [['أجهزة استُلمت للصيانة', DV['n'], '', ''], ['أُعيدت للخدمة', DV['fixed'], '', ''], ['نسبة الاستعادة', DV['fixed'] / DV['n'], '', ''], ['المدفوع', DV['paid'], '', '']], {})
mn.cell(r - 2, 2).number_format = PCT; mn.cell(r - 1, 2).number_format = NUM
r += 1; mn.cell(r, 1, 'مستوى الخدمة من 2027 (مقترح)').font = F(12, True, ORc)
for t_ in ['دليل الإجراءات المعتمد: نموذج طلب صيانة (إبلاغ عن عطل) ← التواصل مع الفني ← اعتماد مدير الشئون الإدارية والمشتريات ← التسوية.',
           'مؤشر زمن الإصلاح = تاريخ الإغلاق − تاريخ البلاغ، بإضافة تاريخ الإغلاق لنموذج البلاغ القائم.',
           'عقد صيانة إطاري بالمنافسة لأجهزة الحاسب بأسعار ومستوى خدمة ملزم (الأولوية أ لـ2027).']:
    r += 1; mn.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4); body(mn.cell(r, 1, t_)); mn.row_dimensions[r].height = 24

# 10. branch spread
gs = sheet('انتشار الفروع', [16, 10, 12, 12, 16, 16])
band(gs, 'انتشار الفروع ومواقعها حسب المحافظة', SUB, 6)
gs.merge_cells('A4:F4'); gs.cell(4, 1, f'{NB} فرعًا في {len(GOV)} محافظة · {f0(emp)} موظفًا · {f0(area)} م²').font = F(11, True, ORc)
r = table(gs, 5, ['المحافظة', 'الفروع', 'الموظفون', 'المساحة م²', 'الإيجار الشهري', 'التكلفة يناير–نوفمبر'], [[k, v['n'], v['emp'], v['area'], v['rent'], v['cost']] for k, v in GOV], {3: NUM, 4: NUM, 5: NUM, 6: NUM})
body(gs.cell(r, 1, 'الإجمالي'), bold=True)
for j, L_ in ((2, 'B'), (3, 'C'), (4, 'D'), (5, 'E'), (6, 'F')): body(gs.cell(r, j, f'=SUM({L_}6:{L_}{r-1})'), NUM, True)

for ws in wb:
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.calculation.fullCalcOnLoad = True
XL = 'out/طلبات نائب الرئيس - إجابات كاملة.xlsx'
wb.save(XL); print('saved', XL)

# ================================================================ A3
NP = 6
exec(src[src.index("N = lambda v"):src.index("STC = {OK")])
foot = lambda txt='': f'<div class="foot"><span>بدايتي للتمويل متناهي الصغر · طلبات نائب الرئيس التنفيذي · المشتريات حتى 30/11/2026 · دفاتر المالية والإيجارات حتى 30/11/2026</span><span>{txt}</span></div>'
def masthead(kicker, title, lede, pg):
    return f'''<header class="mast"><img class="logo" src="{logo_w}" alt="بدايتي للتمويل متناهي الصغر">
<div class="t"><div class="kick">{kicker}</div><h1>{title}</h1><p>{lede}</p></div>
<div class="meta"><b>الشئون الإدارية والمشتريات</b>الفترة: يناير – نوفمبر <span class="n">2026</span><br>صفحة <span class="n">{pg}</span> من <span class="n">{NP}</span></div></header>{strip}'''
def tbl(head, rows, cls='tb vq'):
    return f'<table class="{cls}"><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>' + ''.join('<tr>' + ''.join(f'<td{" class=num" if isinstance(c, str) and c.startswith("<span class=\"n\">") else ""}>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table>'
TAGM = '<span class="tg">مقترح</span>'

# page 1: savings headline + the 16 answers
line_items = [dict(k=l['k'], v=l['v'], c='#007a55' if l['id'] == 'horus_own' else '#ffc845' if l['id'] == 'cars' else ('#df5c16' if l['grp'] == 'po' else '#53565a')) for l in sorted(P['lines'], key=lambda l: -l['v'])]
req_rows = ''.join(f'<tr><td class="num">{i+1}</td><td><b>{E(k)}</b></td><td>{numwrap(ans)}</td><td class="fig">{numwrap(fig)}</td></tr>' for i, (k, ans, fig, ref) in enumerate(REQ))
page1 = f'''<section class="page">
{masthead('طلبات نائب الرئيس التنفيذي · الإجابات الكاملة للطلبات الـ16',
  f'وفر محقق <b>{f0(T)}</b> جنيه في <span class="n">2026</span>',
  f'<span class="n">{T/P["spend"]*100:.1f}%</span> من المدفوعات المُدارة، مفصل في <span class="n">{len(P["lines"])}</span> بنود بمستند أو حساب معلن. وإجابات الطلبات الـ<span class="n">16</span> كلها بالأرقام.', 1)}
<div class="body">
{kpis([('إجمالي الوفر المحقق 2026', N(T) + ' <small>جنيه</small>', f'<span class="n">{T/P["spend"]*100:.1f}%</span> من المدفوعات المُدارة', True),
       ('بمستند مباشر أو حساب معلن', f'<span class="n">{(SU["doc_sh"]+SU["own"]/T)*100:.1f}%</span>', 'من إجمالي الوفر', False),
       ('الأثر السنوي للعقود من 2027', N(SU['recur_year']) + ' <small>جنيه</small>', 'حورس + أجورا · سنة كاملة', False),
       ('عقود الإيجار', f'<span class="n">{NL}</span> <small>عقدًا</small>', f'الإيجار الشهري <span class="n">{f0(rent_m)}</span> جنيه', False),
       ('متوسط تكلفة الفرع شهريًا', N(AVG) + ' <small>جنيه</small>', f'<span class="n">{NB}</span> فرعًا في <span class="n">{len(GOV)}</span> محافظة', False),
       ('التزام الموردين', '<span class="n">0</span> <small>غرامات تأخير</small>', 'في 2026', False)])}
<div class="grid" style="grid-template-columns:1fr 1.55fr;align-items:start">
<div class="card"><h3>الوفر المحقق حسب المصدر</h3><div class="sub">الإجمالي <span class="n">{f0(T)}</span> جنيه · البرتقالي أوامر شراء · الرمادي عقود وخدمات · الأخضر تكلفة تم تجنبها · الأصفر السيارات</div>{hbars(line_items, label_w=300, fmt=f0)}
<div class="big"><span>الإجمالي</span><b><span class="n">{f0(T)}</span> جنيه</b></div></div>
<div class="card"><h3>الطلبات الـ<span class="n">16</span> وإجاباتها</h3>
<table class="tb vq"><tr><th>م</th><th>الطلب</th><th>الإجابة</th><th>الرقم</th></tr>{req_rows}</table></div>
</div>
</div>
{foot('التفاصيل في الصفحات 2–6 وملف الإكسل')}
</section>'''

# page 2: procurement spend, concentration, contracts, compliance
cat_items = [dict(k=c['k'].replace(' (هدايا المواسم ومتنوعات)', ' (هدايا المواسم)'), v=c['v']) for c in cat]
sup_items = [dict(k=s['k'][:34], v=s['v'], c='#df5c16' if i < 3 else '#53565a') for i, s in enumerate(sup_all[:8])]
it_rows = [[f'<b>{E(i["k"])}</b>', E(i['sup']), (N(i['egp']) + ' ج') if i['egp'] else (N(i['usd']) + ' $'), numwrap(i['ren'][8:10] + '/' + i['ren'][5:7] + '/' + i['ren'][:4]) if i['ren'] else '—', E(i['st'])] for i in IT]
page2 = f'''<section class="page">
{masthead('الطلبات 2 و5 و9 و11 و14 و15 · المشتريات وعقود الموردين',
  f'مصروفات المشتريات <b>{f0(P["spend"])}</b> جنيه، و<b>صفر</b> غرامات تأخير',
  f'<span class="n">{cov*100:.0f}%</span> من المدفوعات بأوامر شراء. أكبر <span class="n">3</span> موردين <span class="n">{P["top3_sh"]*100:.0f}%</span> من قيمة الأوامر. سجل العقود بالحالة والمدفوع والوفر وموعد التجديد.', 2)}
<div class="body">
<div class="grid" style="grid-template-columns:1fr 1fr;align-items:start">
<div class="card"><h3>أوامر الشراء حسب الفئة</h3><div class="sub">قيمة الأوامر الصادرة <span class="n">{f0(po_v)}</span> جنيه على <span class="n">{P["po_n"]}</span> أمر</div>{hbars(cat_items, label_w=200)}</div>
<div class="card"><h3>تركز الإنفاق: أكبر <span class="n">8</span> موردين</h3><div class="sub">البرتقالي أكبر <span class="n">3</span> (<span class="n">{P["top3_sh"]*100:.0f}%</span>) · أكبر <span class="n">5</span> = <span class="n">{top5_sh*100:.0f}%</span></div>{hbars(sup_items, label_w=230)}</div>
</div>
{ext.vendor_section(compact=True)}
</div>
{foot('الإجراءات القادمة «مقترح» لحين الاعتماد')}
</section>'''

# page 3: leases
gov_rent = [dict(k=k, v=v['rent']) for k, v in sorted(gov.items(), key=lambda x: -x[1]['rent'])]
ren_rows = [[numwrap(x['end'][8:10] + '/' + x['end'][5:7] + '/' + x['end'][:4]), E(x['gov']), f'<b>{E(x["k"][:34])}</b>', N(x['rent']), numwrap(x['notice'][8:10] + '/' + x['notice'][5:7] + '/' + x['notice'][:4])] for x in REN]
top_rent = sorted(B, key=lambda b: -(b['rent_m'] or 0))[:10]
page3 = f'''<section class="page">
{masthead('الطلبات 1 و6 و12 · عقود الإيجار',
  f'<b>{NL}</b> عقد إيجار، و<b>{len(ren27)}</b> عقدًا تتجدد في <span class="n">2027</span>',
  f'سجل كامل بتواريخ العقود والإيجار لكل فرع ومقر، وجدول التجديد بموعد الإخطار قبل الانتهاء بـ<span class="n">90</span> يومًا. الإيجارات المسددة حتى نوفمبر <span class="n">2026</span>.', 3)}
<div class="body">
{kpis([('عقود الإيجار السارية', f'<span class="n">{NL}</span>', f'<span class="n">{NB}</span> فرعًا + <span class="n">{len(HQ)}</span> مقرات للمركز الرئيسي', True),
       ('الإيجار الشهري الحالي', N(rent_m) + ' <small>جنيه</small>', f'متوسط الفرع <span class="n">{f0(sum(b["rent_m"] or 0 for b in B)/NB)}</span> جنيه', False),
       ('المسدد يناير–نوفمبر', N(rent11) + ' <small>جنيه</small>', f'يناير–سبتمبر <span class="n">{f0(rent9)}</span>', False),
       ('الزيادة التعاقدية 2025 → 2026', f'<span class="n">{inc*100:.1f}%</span>', f'نفس <span class="n">{R25["n"]}</span> فرعًا · بنود العقود', False),
       ('تتجدد في 2027', f'<span class="n">{len(ren27)}</span> <small>عقدًا</small>', f'و<span class="n">{len(REN) - len(ren27)}</span> في <span class="n">2028</span>', False),
       ('موعد الإخطار', '<span class="n">90</span> <small>يومًا</small>', 'قبل نهاية كل عقد', False)])}
<div class="grid" style="grid-template-columns:1.35fr 1fr;align-items:start">
<div class="card"><h3>جدول تجديد عقود الإيجار حتى <span class="n">2028</span></h3><div class="sub">الإخطار والتفاوض على التجديد يبدآن من موعد الإخطار</div>{tbl(['تاريخ النهاية', 'المحافظة', 'الفرع / المقر', 'الإيجار الشهري', 'موعد الإخطار'], ren_rows)}</div>
<div class="card"><h3>الإيجار الشهري حسب المحافظة</h3><div class="sub">جنيه شهريًا · الفروع فقط</div>{hbars(gov_rent, label_w=150, fmt=f0)}</div>
</div>
</div>
{foot('السجل الكامل لكل عقد في ملف الإكسل «سجل عقود الإيجار»')}
</section>'''

# page 4: branch cost, high-cost comparison, utilities, spread
hi_rows = [[f'<b>{E(b["br"])}</b>', E(b['gov']), N(b['pm']), f'<span class="n">{b["pm"]/AVG:.2f}×</span>', N(b['rent11'] / PN), N(b['ctl'] / PN), N(b['pm'] / b['emp']) if b['emp'] else '—', N(b['pm'] / b['area']) if b['area'] else '—'] for b in hi]
spread = [dict(k=k, v=v['n']) for k, v in GOV]
page4 = f'''<section class="page">
{masthead('الطلبات 3 و8 و13 و16 · تكلفة الفروع والمرافق والانتشار',
  f'متوسط تكلفة الفرع <b>{f0(AVG)}</b> جنيه شهريًا',
  f'التكلفة = الإيجار المسدد + المصروفات القابلة للتحكم من دفاتر المالية (يناير–نوفمبر <span class="n">2026</span>)، لكل فرع وللموظف وللمتر، مع مقارنة الفروع الأعلى تكلفة.', 4)}
<div class="body">
{kpis([('متوسط تكلفة الفرع شهريًا', N(AVG) + ' <small>جنيه</small>', f'<span class="n">{len(act)}</span> فرعًا عاملًا طوال الفترة', True),
       ('التكلفة للموظف شهريًا', N(pe) + ' <small>جنيه</small>', f'<span class="n">{f0(emp)}</span> موظفًا بالفروع', False),
       ('التكلفة للمتر شهريًا', N(pa) + ' <small>جنيه</small>', f'<span class="n">{f0(area)}</span> م² · <span class="n">{area/emp:.1f}</span> م² للموظف', False),
       ('المرافق يناير–نوفمبر', N(U['total']) + ' <small>جنيه</small>', f'الفروع <span class="n">{f0(U["br"])}</span> · المركز الرئيسي <span class="n">{f0(U["hq"])}</span>', False),
       ('مرافق الفرع شهريًا', N(U['br'] / NB / PN) + ' <small>جنيه</small>', 'كهرباء ومياه وغاز', False),
       ('انتشار الفروع', f'<span class="n">{NB}</span> <small>فرعًا</small>', f'في <span class="n">{len(GOV)}</span> محافظة', False)])}
<div class="card"><h3>الفروع الأعلى تكلفة مقارنة بالمتوسط</h3><div class="sub">جنيه شهريًا · × المتوسط = تكلفة الفرع ÷ متوسط الفروع (<span class="n">{f0(AVG)}</span>)</div>
{tbl(['الفرع', 'المحافظة', 'التكلفة الشهرية', '× المتوسط', 'منها الإيجار', 'منها المصروفات', 'للموظف', 'للمتر'], hi_rows)}</div>
<div class="grid" style="grid-template-columns:1fr 1fr;align-items:start">
<div class="card"><h3>أعلى <span class="n">10</span> فروع في المرافق</h3><div class="sub">يناير–نوفمبر <span class="n">2026</span> · جنيه</div>{hbars([dict(k=f"{b['br']} ({b['gov']})", v=b['util']) for b in utilB[:10]], label_w=240, fmt=f0)}</div>
<div class="card"><h3>انتشار الفروع حسب المحافظة</h3><div class="sub">عدد الفروع</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">{hbars(spread[:8], maxv=spread[0]['v'], label_w=110, fmt=lambda v: f'{v:.0f}', color='#53565a')}{hbars(spread[8:], maxv=spread[0]['v'], label_w=110, fmt=lambda v: f'{v:.0f}', color='#53565a')}</div></div>
</div>
</div>
{foot('التفصيل لكل فرع في ملف الإكسل «تكلفة الفروع» و«المرافق» و«انتشار الفروع»')}
</section>'''

# page 5: controllable opex + maintenance & SLA
ctl_items = [dict(k=c_['k'], v=c_['v']) for c_ in CTL]
mt_rows = [[f'<b>{E(m["k"])}</b>', N(m['v'])] for m in MT] + [[f'<b>الإجمالي (<span class="n">{sum(m["n"] for m in MT)}</span> طلبًا)</b>', N(sum(m['v'] for m in MT))]]
page5 = f'''<section class="page">
{masthead('الطلبات 4 و5 و7 و10 · المصروفات القابلة للتحكم والصيانة وعقود التقنية',
  f'القابل للتحكم <b>{f0(CTLT)}</b> جنيه، ونسبة استعادة الأجهزة <b>{DV["fixed"]/DV["n"]*100:.0f}%</b>',
  f'المصروفات التشغيلية القابلة للتحكم من دفاتر المالية (يناير–نوفمبر <span class="n">2026</span>)، وطلبات الصيانة المنفذة، ومستوى خدمة الصيانة وقياسه من <span class="n">2027</span>.', 5)}
<div class="body">
{kpis([('المصروفات القابلة للتحكم', N(CTLT) + ' <small>جنيه</small>', f'<span class="n">{CTLT/OPX*100:.1f}%</span> من المصروفات التشغيلية والإدارية بدون الأجور', True),
       ('أكبر بند قابل للتحكم', N(CTL[0]['v']) + ' <small>جنيه</small>', E(CTL[0]['k']), False),
       ('طلبات الصيانة المنفذة', f'<span class="n">{sum(m["n"] for m in MT)}</span> <small>طلبًا</small>', f'بقيمة <span class="n">{f0(sum(m["v"] for m in MT))}</span> جنيه', False),
       ('أجهزة تقنية استُلمت للصيانة', f'<span class="n">{DV["n"]}</span> <small>جهازًا</small>', f'أُعيد <span class="n">{DV["fixed"]}</span> للخدمة', False),
       ('نسبة الاستعادة', f'<span class="n">{DV["fixed"]/DV["n"]*100:.0f}%</span>', 'النصف الأول 2026', False),
       ('تكلفة الجهاز المُصلح', N(DV['paid'] / DV['fixed']) + ' <small>جنيه</small>', f'المدفوع <span class="n">{f0(DV["paid"])}</span>', False)])}
<div class="grid" style="grid-template-columns:0.85fr 1.15fr;align-items:start">
<div class="card"><h3>المصروفات القابلة للتحكم حسب البند</h3><div class="sub">يناير–نوفمبر <span class="n">2026</span> · جنيه</div>{hbars(ctl_items, label_w=170, fmt=f0)}</div>
<div style="display:flex;flex-direction:column;gap:12px">
<div class="card"><h3>طلبات الصيانة المنفذة حسب النوع</h3>{tbl(['النوع', 'القيمة (جنيه)'], mt_rows)}</div>
<div class="card"><h3>مستوى خدمة الصيانة من <span class="n">2027</span> {TAGM}</h3>
<ul class="ul"><li>الإجراء المعتمد في دليل الإجراءات: نموذج بلاغ عطل ← التواصل مع الفني ← اعتماد مدير الشئون الإدارية والمشتريات ← التسوية.</li>
<li>مؤشر زمن الإصلاح = تاريخ الإغلاق − تاريخ البلاغ، بإضافة تاريخ الإغلاق لنموذج البلاغ القائم.</li>
<li>عقد صيانة إطاري بالمنافسة لأجهزة الحاسب بأسعار ومستوى خدمة ملزم.</li>
<li>مؤشر نسبة استعادة الأجهزة للخدمة يُتابع شهريًا (الحالي <span class="n">{DV["fixed"]/DV["n"]*100:.0f}%</span>).</li></ul></div>
<div class="card it"><h3>عقود البنية التحتية وتقنية المعلومات والأمن السيبراني</h3><div class="sub"><span class="n">{f0(it_egp)}</span> جنيه + <span class="n">{f0(it_usd)}</span> دولار · أقرب تجديد Kaspersky <span class="n">12/01/2027</span> ويُطرح مبكرًا على أكثر من مورد</div>
{tbl(['البند', 'المورد', 'القيمة', 'التجديد القادم', 'الموقف'], it_rows)}</div>
</div>
</div>
</div>
{foot('المستهدفات الموسومة «مقترح» لحين الاعتماد')}
</section>'''

# page 6: HQ vehicles
MS = ['ينا', 'فبر', 'مار', 'أبر', 'ماي', 'يون', 'يول', 'أغس', 'سبت', 'أكت', 'نوف', 'ديس']
v_cols = cols([(MS[i], m['tot']) for i, m in enumerate(VM)], H=210, hl=lambda i, v: '#007a55' if i in (9, 10) else ('#c4c5c7' if i == 11 else '#df5c16'))
q_rows = [[f'<b>{k}</b>', N(v), (f'<span class="n">{(v / VK["q1"] - 1) * 100:+.1f}%</span>' if i else '—')] for i, (k, v) in enumerate([('الربع الأول', VK['q1']), ('الربع الثاني', VK['q2']), ('الربع الثالث', VK['q3']), ('أكتوبر–نوفمبر', VK['q4'])])]
car_rows = [[f'<b>{E(c["m"])}</b> <span class="n">{E(c["p"])}</span>', E(c['role']), N(c['maint'] + c['lic'] + c['fine'] + c['daily']), N(c['fuel']), f'<b>{N(c["tot"])}</b>', f'<span class="n">{c["sh"]*100:.1f}%</span>', N(c['pm'])] for c in VCARS]
cat_v = [dict(k='صيانة وإصلاحات', v=VK['maintcat']), dict(k='وقود', v=VK['fuel'], c='#53565a'), dict(k='تشغيل يومي', v=VK['daily']), dict(k='تراخيص وتأمين', v=VK['lic']), dict(k='مخالفات مرورية', v=VK['fines'])]
grp_v = [dict(k=g['k'].split(' (')[0], v=g['v'], c='#53565a') for g in VC['grp'] if g['k'] != 'الإجمالي']
page6 = f'''<section class="page">
{masthead('ضمن الطلب 7 · مصروفات سيارات المركز الرئيسي',
  f'متوسط الإنفاق الشهري على السيارات انخفض <b>{v_drop*100:.1f}%</b>',
  f'أكتوبر–نوفمبر <span class="n">{f0(VK["q4"])}</span> جنيه شهريًا مقابل <span class="n">{f0(VK["q1"])}</span> في الربع الأول، بوفر شهري <span class="n">{f0(v_save_m)}</span> جنيه، رغم ارتفاع سعر لتر الوقود <span class="n">{v_fuel_up*100:.0f}%</span> منذ يناير.', 6)}
<div class="body">
{kpis([('الوفر الشهري في الإنفاق', N(v_save_m) + ' <small>جنيه</small>', f'انخفاض <span class="n">{v_drop*100:.1f}%</span> عن الربع الأول', True),
       ('متوسط الصيانة والتشغيل الشهري', f'<span class="n">-{v_mdrop*100:.0f}%</span>', f'<span class="n">{f0(VK["q1m"])}</span> ← <span class="n">{f0(VK["q4m"])}</span> جنيه', False),
       ('خفض متوسط تكلفة الأودي Q7', f'<span class="n">-{VK["audi_cut"]*100:.0f}%</span>', 'يوليو–نوفمبر مقابل يناير–يونيو', False),
       ('المسترد من التأمين', N(VK['acc_ins']) + ' <small>جنيه</small>', f'<span class="n">{v_ins*100:.0f}%</span> من تكلفة الحوادث', False),
       ('الإجمالي حتى تاريخه', N(VK['total']) + ' <small>جنيه</small>', f'<span class="n">{NCAR}</span> سيارات في الخدمة · <span class="n">{f0(VK["km"])}</span> كم', False),
       ('المخالفات المرورية', f'<span class="n">{v_fine_sh*100:.1f}%</span>', 'فقط من إجمالي التكلفة', False)])}
<div class="grid" style="grid-template-columns:1.5fr 1fr;align-items:start">
<div class="card"><h3>الإنفاق الشهري على السيارات <span class="n">2026</span></h3><div class="sub">ألف جنيه · الأخضر أكتوبر–نوفمبر · ديسمبر حتى تاريخه · فبراير وأبريل ويوليو صيانات كبيرة للأودي Q7 والجراند شيروكي</div>{v_cols}</div>
<div class="card"><h3>المتوسط الشهري حسب الفترة</h3><div class="sub">جنيه شهريًا · التغير مقابل الربع الأول</div>{tbl(['الفترة', 'متوسط شهري', 'مقابل الربع الأول'], q_rows)}
<ul class="ul"><li>الصيانة والتشغيل: الربع الثاني أقل <span class="n">{(1-(VK["q2"]-sum(m["fuel"] for m in VM[3:6])/3)/VK["q1m"])*100:.0f}%</span> والربع الثالث أقل <span class="n">{(1-(VK["q3"]-sum(m["fuel"] for m in VM[6:9])/3)/VK["q1m"])*100:.0f}%</span> وأكتوبر–نوفمبر أقل <span class="n">{v_mdrop*100:.0f}%</span> عن الربع الأول.</li>
<li>سعر لتر الوقود <span class="n">{VK["p_jan"]:.2f}</span> ← <span class="n">{VK["p_now"]:.2f}</span> جنيه، وتكلفة الوقود <span class="n">{v_fkm:.2f}</span> جنيه للكيلومتر (الأشهر المسجل فيها العداد).</li></ul></div>
</div>
<div class="grid" style="grid-template-columns:1.5fr 1fr;align-items:start">
<div class="card"><h3>الإنفاق حسب السيارة</h3><div class="sub">جنيه · يناير – ديسمبر حتى تاريخه · مرتبة من الأعلى</div>{tbl(['السيارة', 'جهة الاستخدام', 'صيانة وتشغيل', 'وقود', 'الإجمالي', 'الحصة', 'متوسط شهري'], car_rows)}</div>
<div style="display:flex;flex-direction:column;gap:12px">
<div class="card"><h3>هيكل التكلفة</h3><div class="sub">الإجمالي <span class="n">{f0(VK["total"])}</span> جنيه</div>{hbars(cat_v, label_w=200, fmt=f0)}</div>
<div class="card"><h3>التكلفة التشغيلية حسب جهة الاستخدام</h3><div class="sub">وقود + صيانة دورية + تشغيل يومي · بدون الحوادث</div>{hbars(grp_v, label_w=200, fmt=f0)}</div>
</div>
</div>
</div>
{foot('التفصيل الشهري لكل سيارة وأكبر البنود في ملف الإكسل «سيارات المركز الرئيسي»')}
</section>'''

exec(src[src.index("EXTRA = '''"):src.index("doc = f'''")])
EXTRA += '''
.vq td.fig{white-space:nowrap;font-weight:700;color:#007a55}.vq td:nth-child(3){white-space:normal}
.big{display:flex;justify-content:space-between;align-items:baseline;border-top:2px solid var(--green);margin-top:8px;padding-top:6px}.big span{font-size:14px;color:var(--ink-h)}.big b{font-size:28px;color:#007a55}
.tg{display:inline-block;font-size:11px;font-weight:700;color:#b5470e;border:1px solid #b5470e;padding:0 5px;margin-right:4px}
.vq td:nth-child(2){white-space:normal}.it .vq td{font-size:11.5px;padding:3px 6px}
'''
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>طلبات نائب الرئيس · الإجابات الكاملة</title><style>{css}{ext.CSS}{EXTRA}</style></head><body>{page1}{page2}{page3}{page4}{page5}{page6}</body></html>'''
open('vp_a3.html', 'w', encoding='utf-8').write(doc); print('ok vp_a3.html', len(doc))
