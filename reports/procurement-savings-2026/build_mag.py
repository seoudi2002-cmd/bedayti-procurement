"""«المجلة» — expanded A4 magazine (output 6), 2026-12-09.
Savings first (total 4,773,157 incl. the HQ vehicles line, user choice 2026-12-09), then every VP request
that is in scope (procurement spend, concentration, supplier/IT contracts, leases, renewals, branch cost,
utilities, spread, controllable opex, vehicles, maintenance), then sustainability/SWOT/2027, and all totals
gathered on the last page with the VP approval line.
Reuses: build_vp2.py (VP computations + vehicles line) and build_a4.py (existing magazine pages).
Run after build_pack.py + build_pack_ext.py:  python3 build_mag.py && node render_a4.js a4.html a4"""
import re, json, collections

# ------------------------------------------------ 1. VP computations (adds the vehicles line to P)
_v = open('build_vp2.py', encoding='utf-8').read()
exec(_v[:_v.index("# ================================================================ Excel")])
_b = open('build_vp.py', encoding='utf-8').read()
exec(_b[_b.index("def numwrap"):_b.index("STC = {OK")])
import ext

CAR = CAR_SAVE
SU['doc'] += CAR                       # vehicles line rests on the recorded vehicle expenses (direct record)
SU['doc_sh'] = SU['doc'] / T; SU['own_sh'] = SU['own'] / T; SU['docc'] = T
P['g_ct'] = P['g_ct'] + CAR
for m in P['monthly']:
    if 4 <= int(m['m']) <= 11:
        m['ct'] += _q1 - _vm[int(m['m']) - 1]['tot']
k0 = P['kpi'][0]
k0['v'] = T / P['spend']; k0['_v'] = f'‎{T / P["spend"] * 100:.1f}%‎'; k0['sub'] = f'{f0(T)} جنيه من {P["spend"]/1e6:.1f} مليون'
P['basis'].append(dict(id='b_cars', k='خفض مصروفات تشغيل سيارات المركز الرئيسي', v=CAR, lines=['cars'], rec='متكرر',
                       ev='مستند مباشر', d=f'متوسط الإنفاق الشهري في الربع الأول {f0(_q1)} × 8 أشهر − الإنفاق الفعلي أبريل–نوفمبر (تقرير مصروفات السيارات)'))
_ct0 = P['g_ct'] - CAR
P['method_notes'] = [
    dict(h='مطابقة كاملة مع ملفات المعاملات والسجلات',
         t=f'كل أمر شراء محسوب من عروضه الفعلية في ملف المعاملة، والعقود من فواتيرها، والسيارات من تقرير مصروفاتها الشهري. '
           f'الوفر المستند إلى كشوف المقارنة والعروض والعقود والفواتير والسجلات = {f0(SU["doc"])} جنيه ({SU["doc_sh"]*100:.1f}%)، '
           f'وتكلفة حورس المحسوبة بافتراض معلن {f0(SU["own"])} ({SU["own_sh"]*100:.1f}%).'),
    dict(h='الوفر المتكرر مقابل وفر المرة الواحدة',
         t=f'وفر أوامر الشراء ({f0(P["g_po"])}) وفر لمرة واحدة مرتبط بالأمر. وفر العقود والتشغيل في 2026 ({f0(P["g_ct"])}) أثره مستمر: '
           f'عقدا حورس وأجورا وأرامكس ({f0(_ct0)}) وخفض مصروفات السيارات ({f0(CAR)}). '
           f'الأثر السنوي المتوقع للعقود من 2027 ({f0(SU["recur_year"])}) رقم لسنة كاملة وغير داخل في إجمالي 2026.')]
ext.T = T
AR27 = P['ar_total'] / 11 * 12 * 0.25          # Aramex notified +25% for 2027 (email, Dec 2026), at 2026 volumes
_t0 = P['swot']['T'][0]
_t0.update(h='زيادة أسعار الشحن (أرامكس) والزيادات التعاقدية', fig='25%',
           figs=f'زيادة أعلنتها أرامكس لـ 2027 ≈ {f0(AR27)} جنيه سنويًا بحجم شحن 2026',
           ev=f'أخطرت أرامكس بالبريد الإلكتروني بزيادة أسعارها 25% في 2027، على مصروف شحن {f0(P["ar_total"])} جنيه يناير–نوفمبر 2026. ويتضمن عقد حورس الجديد زيادة سنوية 9%.',
           why='الشحن خدمة يومية لكل الفروع، وتطبيق الزيادة كما هي يرفع التكلفة ويستهلك وفر تثبيت الأسعار وخفض الرسوم المحقق في 2026.',
           src='بريد أرامكس (ديسمبر 2026) · فواتير الشحن 2026 · عقد حورس')
for _t in P['tows']:
    if _t['code'] == 'ST':
        _t['pair'] = 'التفاوض على العقود × زيادة أرامكس 25%'
        _t['act'] = 'التفاوض مع أرامكس على الزيادة قبل تطبيقها، وطلب عروض من شركتي شحن بديلتين على الأقل ومقارنتها على التكلفة الشاملة للشحنة، ومراجعة عقد حورس قبل زيادة أكتوبر 2027.'
_pb = next(p for p in P['prio'] if p['id'] == 'B')
_pb['acts'][1] = f'زيادة أرامكس 2027 (25% ≈ {f0(AR27)} جنيه): تفاوض، وعروض شحن بديلة بالتكلفة الشاملة للشحنة قبل التطبيق.'
for _c in P['contracts_reg']:
    if 'أرامكس' in _c['sup']:
        _c['nxt'] = 'التفاوض على زيادة 2027 المعلنة (25%) وطرح الشحن على شركات بديلة قبل تطبيقها'
ext.SUS_INTRO = ext.SUS_INTRO.replace('4,323,042', f0(T))

# ------------------------------------------------ 2. existing magazine pages (build_a4.py), patched
_a = open('build_a4.py', encoding='utf-8').read()
_a = _a[:_a.index("doc = f'''<!DOCTYPE")]
_rep = [
    ("['horus_own', 'ar_inc', 'ar_sur', 'horus', 'agora']", "['horus_own', 'cars', 'ar_inc', 'ar_sur', 'horus', 'agora']"),
    ("'أرامكس · حورس · أجورا', 'gr')", "'أرامكس · حورس · أجورا · السيارات', 'gr')"),
    ("""<div class="cbe">منها <span class="n">{f0(SU["doc"])}</span> بمستند مباشر (<span class="n">{SU["doc_sh"]*100:.1f}%</span>) و<span class="n">{f0(SU["own"])}</span> تكلفة تجنبها عقد حورس (حساب معلن)</div>""",
     """<div class="cbe">مفصل في <span class="n">{len(P["lines"])}</span> بنود · منها <span class="n">{f0(SU["doc"])}</span> بمستند وسجل مباشر و<span class="n">{f0(SU["own"])}</span> تكلفة تجنبها عقد حورس (حساب معلن)</div>"""),
    ("stat('وفر العقود والخدمات', N(GC)", "stat('وفر العقود والتشغيل', N(GC)"),
    ("<span>وفر العقود والخدمات <em>Contract Savings</em></span>", "<span>وفر العقود والتشغيل <em>Contract &amp; Operating Savings</em></span>"),
    ("page(f'عقود الخدمات وفّرت {f0(GC)} جنيه'", "page(f'عقود الخدمات وفّرت {f0(GC - CAR)} جنيه'"),
    ("<li>عقود وفواتير أرامكس وحورس وأجورا وتقارير الشحن الشهرية</li>", "<li>عقود وفواتير أرامكس وحورس وأجورا وتقارير الشحن الشهرية</li><li>تقرير مصروفات سيارات المركز الرئيسي الشهري <span class=\"n\">2026</span></li>"),
    ("<div><i style=\"background:#53565a\"></i>العقود والخدمات</div>", "<div><i style=\"background:#53565a\"></i>العقود والتشغيل</div>"),
    ("الوفر حسب المصدر (جنيه) · البرتقالي أوامر شراء، الرمادي عقود وخدمات", "الوفر حسب المصدر (جنيه) · البرتقالي أوامر شراء، الرمادي عقود وتشغيل"),
    ("محسوب من كشوف اللجنة والعقود والفواتير.", "محسوب من كشوف اللجنة والعقود والفواتير وسجلات المصروفات."),
]
for a_, b_ in _rep:
    assert a_ in _a, a_[:60]
    _a = _a.replace(a_, b_)
_ci = _a.index('<div class="close">')
_a = _a[:_ci] + "''')\n" + _a[_a.index("A4 = '''"):]
_a = _a.replace("page(f'تمن مصادر بنت الـ {f0(T)} جنيه'", "page(f'{len(P[\"lines\"])} مصادر بنت الـ {f0(T)} جنيه'")
exec(_a)
OLD = pages[:]                         # 0 cover … 14 vs-2025
assert len(OLD) == 15
pages.clear()

KICK = 'تقرير الوفر المحقق ومجهودات الشئون الإدارية والمشتريات · البيانات حتى 30/11/2026'
TAGM = '<span class="tg">مقترح</span>'
def tbl(head, rows, cls='tb vq'):
    return f'<table class="{cls}"><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>' + ''.join(
        '<tr' + (' class="tr"' if r and r[0] == '__tot__' else '') + '>' + ''.join(f'<td>{c}</td>' for c in (r[1:] if r and r[0] == '__tot__' else r)) + '</tr>' for r in rows) + '</table>'
def dmy(s): return numwrap(s[8:10] + '/' + s[5:7] + '/' + s[:4]) if s else '—'
NEW = {}
def newpage(key, title, body):
    page(title, body, kicker=KICK); NEW[key] = pages.pop()

# ------------------------------------------------ 3. new pages
# cover: itemised savings under the headline
LCOL = {'po': '#df5c16'}
items_cov = ''.join(f'<div class="ci"><span>{E(l["k"])}</span><b class="n">{f0(l["v"])}</b></div>' for l in sorted(P['lines'], key=lambda l: -l['v']))
COVER = OLD[0].replace('<h1>تقرير الوفر المحقق<br>من إدارة المشتريات</h1>', '<h1>تقرير الوفر المحقق<br>ومجهودات المشتريات</h1>')
COVER = COVER.replace('<div class="memo">', f'<div class="cits">{items_cov}</div><div class="memo">')
COVER = COVER.replace('<div class="cy n">2026</div>', '<div class="cy n">2026</div><div class="cvp">الشئون الإدارية والمشتريات · مع إجابات طلبات نائب الرئيس التنفيذي</div>')

# procurement spend + concentration (VP 2, 14)
cat_items = [dict(k=c_['k'].replace(' (هدايا المواسم ومتنوعات)', ' (هدايا المواسم)'), v=c_['v']) for c_ in cat]
def _cut(t, n=34): return t if len(t) <= n else t[:t.rfind(' ', 0, n)]
sup_items = [dict(k=_cut(s['k']), v=s['v'], c='#df5c16' if i < 3 else '#53565a') for i, s in enumerate(sup_all[:8])]
cat_rows = [[f'<b>{E(c_["k"])}</b>', f'<span class="n">{c_["n"]}</span>', N(c_['v']), f'<span class="n">{c_["v"]/po_v*100:.1f}%</span>'] for c_ in cat] + [['__tot__', 'الإجمالي', f'<span class="n">{P["po_n"]}</span>', N(po_v), '<span class="n">100%</span>']]
newpage('spend', f'مصروفات المشتريات {f0(P["spend"])} جنيه', f'''
<div class="g4">{stat('المدفوعات المُدارة', N(P["spend"]), f'<span class="n">{P["memos"]}</span> معاملة شيك وتحويل')}{stat('منها بأوامر شراء', f'<span class="n">{cov*100:.0f}%</span>', N(P["spend_po"]) + ' جنيه', 'gn')}
{stat('أوامر الشراء الصادرة', N(po_v), f'<span class="n">{P["po_n"]}</span> أمر · <span class="n">{P["po_sup"]}</span> مورد', 'gr')}{stat('أكبر 3 موردين', f'<span class="n">{P["top3_sh"]*100:.0f}%</span>', f'وأكبر <span class="n">5</span> = <span class="n">{top5_sh*100:.0f}%</span>')}</div>
<div class="card"><h3>أوامر الشراء حسب الفئة</h3><div class="sub">كل الأوامر الصادرة يناير–نوفمبر <span class="n">2026</span> (جنيه)</div>
{tbl(['الفئة', 'عدد الأوامر', 'القيمة', 'الحصة'], cat_rows)}</div>
<div class="callout">أكبر فئة <b>{E(cat[0]["k"])}</b> بـ <b>{N(cat[0]["v"])}</b> جنيه ({pc(cat[0]["v"], po_v, 0)} من قيمة الأوامر). تنويع الموردين في البنود الكبيرة جزء من أولويات <span class="n">2027</span>: طرح كل عقد قبل تجديده بـ<span class="n">90</span> يومًا على أكثر من مورد، وقائمة موردين بدلاء لكل بند رئيسي.</div>
<div class="card"><h3>تركز الإنفاق: أكبر <span class="n">8</span> موردين</h3><div class="sub">البرتقالي أكبر <span class="n">3</span> موردين (<span class="n">{P["top3_sh"]*100:.0f}%</span> من قيمة الأوامر)</div>{hbars(sup_items, label_w=300, fmt=f0, sub=lambda i: f'<span class="n">{i["v"]/po_v*100:.1f}%</span>')}</div>
''')

# IT / infra / cyber contracts (VP 5)
it_rows = [[f'<b>{E(i["k"])}</b><div class="bs">{E(i["d"])}</div>', E(i['sup']), '<span style="white-space:nowrap">' + ((N(i['egp']) + ' ج') if i['egp'] else (N(i['usd']) + ' $')) + '</span>', dmy(i['ren']), E(i['st'])] for i in IT]
newpage('it', 'عقود تقنية المعلومات والأمن السيبراني', f'''
<div class="g3">{stat('عقود التقنية والحماية', f'<span class="n">{len(IT)}</span> <small>عقود</small>', 'بنية تحتية · حماية · استضافة', 'gr')}{stat('القيمة بالجنيه', N(it_egp), 'شامل الضريبة')}{stat('القيمة بالدولار', N(it_usd) + ' <small>$</small>', 'VMware + اختبارات الاختراق', 'gn')}</div>
<div class="card"><h3>سجل العقود بالمورد والقيمة وموعد التجديد</h3><div class="sub">أقرب تجديد Kaspersky في <span class="n">12/01/2027</span> بقيمة <span class="n">887,000</span> جنيه، ويُطرح مبكرًا على أكثر من مورد</div>
{tbl(['البند', 'المورد', 'القيمة', 'التجديد القادم', 'الموقف'], it_rows)}</div>
<div class="g2"><div class="card"><h3>وفر محقق داخل العقود</h3><ul class="ul"><li>Kaspersky: وفر <b><span class="n">{f0(KAS["sav"])}</span></b> جنيه بالمنافسة (أمر <span class="n">{KAS["po"]}</span>).</li><li>Veeam: العرض المعتمد <span class="n">117,876</span> جنيه مقابل عروض منافسة <span class="n">154,470</span> و<span class="n">156,000</span>.</li></ul></div>
<div class="card"><h3>إجراءات التجديد {TAGM}</h3><ul class="ul"><li>جدول تجديد موحد لكل عقود التقنية مع الإدارة المختصة.</li><li>طلب عروض قبل التجديد بـ<span class="n">90</span> يومًا، وكشف مقارنة معتمد لكل عقد.</li></ul></div></div>''')

# leases register + rent per branch (VP 1, 6)
gov_rent = [dict(k=k, v=v['rent']) for k, v in sorted(gov.items(), key=lambda x: -x[1]['rent'])]
hq_rows = [[f'<b>{E(h["k"][:40])}</b>', dmy(h['start']), dmy(h['end']), N(h['rent_m'] or 0), N(h['p11'])] for h in HQ] + [['__tot__', f'الإجمالي (<span class="n">{len(HQ)}</span> مقرات)', '', '', N(sum(h['rent_m'] or 0 for h in HQ)), N(sum(h['p11'] for h in HQ))]]
newpage('lease', f'سجل عقود الإيجار: {NL} عقدًا', f'''
<div class="g4">{stat('عقود الإيجار السارية', f'<span class="n">{NL}</span>', f'<span class="n">{NB}</span> فرعًا + <span class="n">{len(HQ)}</span> مقرات')}{stat('الإيجار الشهري الحالي', N(rent_m), 'جنيه', 'gr')}
{stat('المسدد يناير–نوفمبر', N(rent11), f'الفروع <span class="n">{f0(sum(b["rent11"] for b in B))}</span>', 'gn')}{stat('متوسط إيجار الفرع', N(sum(b["rent_m"] or 0 for b in B) / NB), 'جنيه شهريًا')}</div>
<div class="card"><h3>الإيجار الشهري للفروع حسب المحافظة</h3><div class="sub">جنيه شهريًا · الإيجار لكل فرع في الملحق (صفحتي الإيجار والتكلفة لكل فرع)</div>{hbars(gov_rent, label_w=150, fmt=f0)}</div>
<div class="card"><h3>عقود مقرات المركز الرئيسي</h3>{tbl(['المقر', 'بداية العقد', 'نهاية العقد', 'الإيجار الشهري', 'المسدد يناير–نوفمبر'], hq_rows)}</div>''')

# renewals (VP 12) + contractual increase
ren_rows = [[dmy(x['end']), E(x['gov']), f'<b>{E(x["k"][:36])}</b>', N(x['rent']), dmy(x['notice'])] for x in REN]
r_top = [[f'<b>{E(t["k"])}</b>', E(t['gov']), N(t['a']), N(t['b']), f'<span class="n">+{t["p"]*100:.1f}%</span>'] for t in R25['top'][:6]]
newpage('ren', f'جدول تجديد الإيجار: {len(ren27)} عقدًا في 2027', f'''
<div class="g4">{stat('تنتهي حتى 2028', f'<span class="n">{len(REN)}</span> <small>عقدًا</small>', f'منها <span class="n">{len(ren27)}</span> في <span class="n">2027</span>')}{stat('موعد الإخطار', '<span class="n">90</span> <small>يومًا</small>', 'قبل نهاية كل عقد', 'gr')}
{stat('الزيادة التعاقدية 2025 → 2026', f'<span class="n">{inc*100:.1f}%</span>', f'نفس <span class="n">{R25["n"]}</span> فرعًا · يناير–سبتمبر', 'gr')}{stat('تجديد بإيجار أقل', '<span class="n">بنها</span>', '<span class="n">11,713</span> ← <span class="n">10,000</span> جنيه من ديسمبر', 'gn')}</div>
<div class="card"><h3>العقود التي تنتهي حتى <span class="n">2028</span></h3><div class="sub">الإخطار والتفاوض على التجديد يبدآن من موعد الإخطار</div>{tbl(['تاريخ النهاية', 'المحافظة', 'الفرع / المقر', 'الإيجار الشهري', 'موعد الإخطار'], ren_rows)}</div>
<div class="card"><h3>التفاوض على تجديدات <span class="n">2027</span> {TAGM}</h3><ul class="ul">
<li>بدء التفاوض من موعد الإخطار لكل عقد، بمقارنة إيجار الفرع بمتوسط المحافظة ومتوسط تكلفة المتر (<span class="n">{f0(pa)}</span> جنيه شهريًا للمتر شامل المصروفات).</li>
<li>هدف التجديد: الإبقاء على الإيجار الحالي أو أقل، كما تم في تجديد فرع بنها (<span class="n">11,713</span> ← <span class="n">10,000</span> جنيه شهريًا من ديسمبر <span class="n">2026</span>).</li>
<li>عرض كل تجديد على الإدارة قبل الإخطار بأسبوعين، مع بديل جاهز للفروع الأعلى تكلفة.</li></ul></div>''')

# branch cost (VP 8, 13)
hi_rows = [[f'<b>{E(b["br"])}</b>', E(b['gov']), N(b['pm']), f'<span class="n">{b["pm"]/AVG:.2f}×</span>', N(b['rent11'] / PN), N(b['ctl'] / PN), N(b['pm'] / b['emp']) if b['emp'] else '—', N(b['pm'] / b['area']) if b['area'] else '—'] for b in hi]
lo_rows = [[f'<b>{E(b["br"])}</b>', E(b['gov']), N(b['pm']), f'<span class="n">{b["pm"]/AVG:.2f}×</span>'] for b in lo]
newpage('cost', f'متوسط تكلفة الفرع {f0(AVG)} جنيه شهريًا', f'''
<div class="g4">{stat('متوسط تكلفة الفرع', N(AVG), f'جنيه شهريًا · <span class="n">{len(act)}</span> فرعًا عاملًا طوال الفترة')}{stat('للموظف شهريًا', N(pe), f'<span class="n">{f0(emp)}</span> موظفًا بالفروع', 'gr')}
{stat('للمتر شهريًا', N(pa), f'<span class="n">{f0(area)}</span> م²', 'gr')}{stat('المكونات', 'إيجار + مصروفات', 'قابلة للتحكم من دفاتر المالية', 'gn')}</div>
<div class="card"><h3>أعلى <span class="n">10</span> فروع تكلفة مقارنة بالمتوسط</h3><div class="sub">جنيه شهريًا · × المتوسط = تكلفة الفرع ÷ متوسط الفروع</div>
{tbl(['الفرع', 'المحافظة', 'التكلفة الشهرية', '× المتوسط', 'الإيجار', 'المصروفات', 'للموظف', 'للمتر'], hi_rows)}</div>
<div class="g2"><div class="card"><h3>أقل <span class="n">5</span> فروع تكلفة</h3>{tbl(['الفرع', 'المحافظة', 'شهريًا', '× المتوسط'], lo_rows)}</div>
<div class="card"><h3>طريقة الحساب</h3><ul class="ul"><li>الإيجار المسدد يناير–نوفمبر من سجل سداد الإيجارات.</li><li>المصروفات القابلة للتحكم لكل فرع من ميزان المراجعة (نوفمبر <span class="n">2026</span>).</li><li>المجموع ÷ <span class="n">{PN}</span> شهرًا، ثم للموظف وللمتر من بيان المساحات والعمالة.</li><li>التفصيل لكل فرع في الملحق.</li></ul></div></div>''')

# utilities + spread (VP 3, 16)
spread = [dict(k=k, v=v['n']) for k, v in GOV]
half = (len(spread) + 1) // 2
newpage('util', f'المرافق {f0(U["total"])} جنيه وانتشار الفروع', f'''
<div class="g4">{stat('المرافق يناير–نوفمبر', N(U["total"]), 'كهرباء ومياه وغاز')}{stat('الفروع', N(U["br"]), f'<span class="n">{U["br"]/U["total"]*100:.0f}%</span> من المرافق', 'gr')}
{stat('المركز الرئيسي', N(U["hq"]), f'<span class="n">{U["hq"]/U["total"]*100:.0f}%</span> من المرافق', 'gr')}{stat('مرافق الفرع شهريًا', N(U["br"] / NB / PN), 'جنيه في المتوسط', 'gn')}</div>
<div class="card"><h3>أعلى <span class="n">10</span> فروع في المرافق</h3><div class="sub">يناير–نوفمبر <span class="n">2026</span> · جنيه</div>{hbars([dict(k=f"{b['br']} ({b['gov']})", v=b['util']) for b in utilB[:10]], label_w=230, fmt=f0)}</div>
<div class="card"><h3><span class="n">{NB}</span> فرعًا في <span class="n">{len(GOV)}</span> محافظة</h3><div class="sub">عدد الفروع حسب المحافظة · <span class="n">{f0(emp)}</span> موظفًا على <span class="n">{f0(area)}</span> م²</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">{hbars(spread[:half], maxv=spread[0]['v'], label_w=105, fmt=lambda v: f'<span class="n">{v:.0f}</span>', color='#53565a')}{hbars(spread[half:], maxv=spread[0]['v'], label_w=105, fmt=lambda v: f'<span class="n">{v:.0f}</span>', color='#53565a')}</div></div>''')

# controllable opex (VP 7)
CM = V['ctl_month']
ctl_items = [dict(k=c_['k'], v=c_['v']) for c_ in CTL]
cser = [(str(int(k)), v) for k, v in sorted(CM.items(), key=lambda x: int(x[0]))]
newpage('ctl', f'المصروفات القابلة للتحكم {f0(CTLT)} جنيه', f'''
<div class="g3">{stat('القابل للتحكم يناير–نوفمبر', N(CTLT), f'<span class="n">{CTLT/OPX*100:.1f}%</span> من المصروفات التشغيلية والإدارية بدون الأجور')}{stat('أكبر بند', N(CTL[0]["v"]), E(CTL[0]["k"]), 'gr')}{stat('المتوسط الشهري', N(CTLT / PN), 'جنيه', 'gn')}</div>
<div class="card"><h3>القابل للتحكم حسب البند</h3><div class="sub">يناير–نوفمبر <span class="n">2026</span> · جنيه · من ميزان المراجعة</div>{hbars(ctl_items, label_w=200, fmt=f0, sub=lambda i: pc(i["v"], CTLT, 1))}</div>
<div class="card"><h3>القابل للتحكم شهريًا</h3><div class="sub">ألف جنيه · رقم الشهر</div>{mbars(cser, W=700, H=190)}</div>''')

# vehicles (VP 7 part)
q_rows = [[f'<b>{k}</b>', N(v), (f'<span class="n">{(v / VK["q1"] - 1) * 100:+.1f}%</span>' if i else '—')] for i, (k, v) in enumerate([('الربع الأول', VK['q1']), ('الربع الثاني', VK['q2']), ('الربع الثالث', VK['q3']), ('أكتوبر–نوفمبر', VK['q4'])])]
CU = json.load(open('cars_users.json', encoding='utf-8'))
def _who(c):
    u = CU.get(c['p'], {}); nm = u.get('user')
    return f'{E(c["role"])}' + (f'<div class="bs"><b>{E(nm)}</b></div>' if nm else '')
car_rows = [[f'<b>{E(c["m"])}</b> <span class="n">{E(c["p"])}</span>', _who(c), E(CU.get(c['p'], {}).get('driver') or '—'), N(c['maint'] + c['lic'] + c['fine'] + c['daily']), N(c['fuel']), f'<b>{N(c["tot"])}</b>'] for c in VCARS]
MS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11']
newpage('cars', f'سيارات المركز الرئيسي: انخفاض {v_drop*100:.1f}% ووفر {f0(CAR)} جنيه', f'''
<div class="g4">{stat('وفر أبريل–نوفمبر', N(CAR), 'مقابل متوسط الربع الأول', 'gn')}{stat('الوفر الشهري الحالي', N(v_save_m), f'انخفاض <span class="n">{v_drop*100:.1f}%</span>')}
{stat('الصيانة والتشغيل', f'<span class="n">-{v_mdrop*100:.0f}%</span>', f'<span class="n">{f0(VK["q1m"])}</span> ← <span class="n">{f0(VK["q4m"])}</span>', 'gr')}{stat('المسترد من التأمين', N(VK["acc_ins"]), f'<span class="n">{v_ins*100:.0f}%</span> من تكلفة الحوادث', 'gr')}</div>
<div class="g2"><div class="card"><h3>الإنفاق الشهري <span class="n">2026</span></h3><div class="sub">ألف جنيه · رقم الشهر</div>{mbars([(MS[i], m['tot']) for i, m in enumerate(VM[:11])], W=360, H=180)}</div>
<div class="card"><h3>المتوسط الشهري حسب الفترة</h3>{tbl(['الفترة', 'متوسط شهري', 'مقابل الربع الأول'], q_rows)}
<ul class="ul"><li>الانخفاض تحقق رغم ارتفاع سعر لتر الوقود <span class="n">{v_fuel_up*100:.0f}%</span> منذ يناير.</li><li>خفض متوسط تكلفة الأودي Q7 <span class="n">{VK["audi_cut"]*100:.0f}%</span>، والمخالفات <span class="n">{v_fine_sh*100:.1f}%</span> فقط من الإجمالي.</li></ul></div></div>
<div class="card"><h3>الإنفاق حسب السيارة</h3><div class="sub">جنيه · يناير – ديسمبر حتى تاريخه · <span class="n">{NCAR}</span> سيارات في الخدمة</div>{tbl(['السيارة', 'جهة الاستخدام والمستخدم', 'السائق', 'صيانة وتشغيل', 'وقود', 'الإجمالي'], car_rows)}</div>''')

# maintenance + SLA (VP 4, 10)
MM = {str(k): v for k, v in V['maint_month'].items()}
_FX = {'شحن بايوس + بطارية CMOS + إصلاح وتزييت مروحة قاعدة البروسيسور  + THERMAL PASTE FOR COOLING': 'بطارية BIOS وتنظيف وتزييت مروحة المعالج',
       'KEYBOARD': 'لوحة المفاتيح', 'NOT POWERING ON': 'الجهاز لا يعمل'}
mt_rows = [[f'<b>{E(m["k"])}</b>', f'<span class="n">{m["n"]}</span>', N(m['v'])] for m in MT] + [['__tot__', 'الإجمالي', f'<span class="n">{sum(m["n"] for m in MT)}</span>', N(sum(m['v'] for m in MT))]]
st_items = [dict(k=k, v=v, c='#007a55' if k == 'تم الإصلاح' else '#53565a') for k, v in DV['status'].items()]
newpage('maint', f'الصيانة: استعادة {DV["fixed"]/DV["n"]*100:.0f}% من الأجهزة للخدمة', f'''
<div class="g4">{stat('طلبات الصيانة المنفذة', f'<span class="n">{sum(m["n"] for m in MT)}</span>', f'بقيمة <span class="n">{f0(sum(m["v"] for m in MT))}</span> جنيه')}{stat('أجهزة استُلمت للصيانة', f'<span class="n">{DV["n"]}</span>', f'أُعيد <span class="n">{DV["fixed"]}</span> للخدمة', 'gr')}
{stat('نسبة الاستعادة', f'<span class="n">{DV["fixed"]/DV["n"]*100:.0f}%</span>', 'النصف الأول 2026', 'gn')}{stat('تكلفة الجهاز المُصلح', N(DV["paid"] / DV["fixed"]), f'المدفوع <span class="n">{f0(DV["paid"])}</span>', 'gr')}</div>
<div class="g2"><div class="card"><h3>طلبات الصيانة حسب النوع</h3>{tbl(['النوع', 'العدد', 'القيمة (جنيه)'], mt_rows)}</div>
<div class="card"><h3>حالة الأجهزة المستلمة</h3><div class="sub">النصف الأول <span class="n">2026</span></div>{hbars(st_items, label_w=150, fmt=lambda v: f'<span class="n">{v:.0f}</span>')}</div></div>
<div class="g2"><div class="card"><h3>طلبات الصيانة المنفذة شهريًا</h3><div class="sub">عدد الطلبات · رقم الشهر</div>{mbars([(str(m), MM.get(str(m), 0) * 1000) for m in range(1, 12)], W=360, H=170).replace('>0<', '><')}</div>
<div class="card"><h3>أكثر أعطال الأجهزة تكرارًا</h3>{tbl(['العطل', 'العدد'], [[E(_FX.get(f, f)), f'<span class="n">{n}</span>'] for f, n in DV['faults']])}</div></div>
<div class="card"><h3>مستوى خدمة الصيانة من <span class="n">2027</span> {TAGM}</h3>
<ul class="ul"><li>الإجراء المعتمد في دليل الإجراءات: نموذج بلاغ عطل ← التواصل مع الفني ← اعتماد مدير الشئون الإدارية والمشتريات ← التسوية.</li>
<li>مؤشر زمن الإصلاح = تاريخ الإغلاق − تاريخ البلاغ، بإضافة تاريخ الإغلاق لنموذج البلاغ القائم.</li>
<li>عقد صيانة إطاري بالمنافسة لأجهزة الحاسب بأسعار ومستوى خدمة ملزم.</li>
<li>مؤشر نسبة استعادة الأجهزة للخدمة يُتابع شهريًا (الحالي <span class="n">{DV["fixed"]/DV["n"]*100:.0f}%</span>).</li></ul></div>''')

# appendix: rent + cost per branch (all branches)
BS = sorted(B, key=lambda b: (b['gov'], b['br']))
def brow(b):
    return [E(b['gov']), f'<b>{E(b["br"])}</b>', dmy(b['start']), dmy(b['end']), N(b['rent_m'] or 0), N(b['rent11']), N(b['util']), ('—' if b['pm'] is None else N(b['pm']) if b['months'] >= PN else f'{N(b["pm"])}<sup>*</sup>')]
HB = ['المحافظة', 'الفرع', 'بداية العقد', 'نهاية العقد', 'الإيجار الشهري', 'إيجار يناير–نوفمبر', 'المرافق', 'التكلفة الشهرية']
cut = (len(BS) + 1) // 2
newpage('app1', 'ملحق: الإيجار والتكلفة لكل فرع (1)', tbl(HB, [brow(b) for b in BS[:cut]], 'tb ap'))
tot_row = ['__tot__', f'الإجمالي · <span class="n">{NB}</span> فرعًا', '', '', '', N(sum(b['rent_m'] or 0 for b in B)), N(sum(b['rent11'] for b in B)), N(sum(b['util'] for b in B)), f'متوسط {N(AVG)}']
newpage('app2', 'ملحق: الإيجار والتكلفة لكل فرع (2)', tbl(HB, [brow(b) for b in BS[cut:]] + [tot_row], 'tb ap') +
        '<div class="xfoot"><sup>*</sup> فرع بدأ خلال الفترة: التكلفة الشهرية محسوبة على أشهر تشغيله. المرافق من ميزان المراجعة يناير–نوفمبر <span class="n">2026</span>.</div>')

# totals page (all totals at the end) + approval
LN = sorted(P['lines'], key=lambda l: -l['v'])
tl_rows = [[f'<b>{E(l["k"])}</b><div class="bs">{E(l["proof"])}</div>', 'أوامر الشراء' if l['grp'] == 'po' else 'العقود والتشغيل', N(l['v']), f'<span class="n">{l["v"]/T*100:.1f}%</span>'] for l in LN]
tl_rows += [['__tot__', 'إجمالي الوفر المحقق 2026', '', N(T), '<span class="n">100%</span>']]
oth = [('المدفوعات المُدارة (يناير–نوفمبر)', N(P['spend'])), ('قيمة أوامر الشراء الصادرة', f'{N(po_v)} · <span class="n">{P["po_n"]}</span> أمر · <span class="n">{P["po_sup"]}</span> مورد'),
       ('الأثر السنوي للعقود من 2027', N(SU['recur_year'])), ('صافي الوفر بعد تكاليف الخروج', N(NT['net'])),
       ('الإيجار المسدد يناير–نوفمبر', f'{N(rent11)} · <span class="n">{NL}</span> عقدًا'), ('المرافق يناير–نوفمبر', N(U['total'])),
       ('المصروفات القابلة للتحكم', N(CTLT)), ('متوسط تكلفة الفرع شهريًا', N(AVG)), ('عقود التقنية والأمن السيبراني', f'{N(it_egp)} ج + {N(it_usd)} $'),
       ('غرامات تأخير على الموردين', '<span class="n">0</span>')]
oth_rows = ''.join(f'<div class="oi"><span>{k}</span><b>{v}</b></div>' for k, v in oth)
newpage('totals', 'الإجماليات والخلاصة', f'''
<div class="card"><h3>إجمالي الوفر المحقق بالبند</h3>{tbl(['البند والدليل', 'المجموعة', 'الوفر (جنيه)', 'النسبة'], tl_rows, 'tb tt')}
<div class="g3" style="margin-top:8px">{stat('وفر أوامر الشراء', N(GP), f'<span class="n">{GP/T*100:.1f}%</span> من الإجمالي')}{stat('وفر العقود والتشغيل', N(GC), f'<span class="n">{GC/T*100:.1f}%</span> من الإجمالي', 'gr')}{stat('نسبة الوفر من المدفوعات', f'<span class="n">{T/P["spend"]*100:.1f}%</span>', f'من {short(P["spend"])} جنيه', 'gn')}</div></div>
<div class="card"><h3>أرقام 2026 الرئيسية</h3><div class="ois">{oth_rows}</div></div>
<div class="close"><div class="cl1">الخلاصة</div><div class="cl2">{N(T)} جنيه وفر محقق في 2026</div>
<div class="cl3">كل <span class="n">100</span> جنيه عدّت على المشتريات وفّرت <span class="n">{T / P["spend"] * 100:.1f}</span> جنيه، وأثر ممتد <span class="n">{f0(SU["recur_year"])}</span> جنيه في السنة من العقود.</div></div>
<div class="sig"><div><b>اعتماد</b><span class="nm">أحمد بدوي</span>نائب رئيس قطاع الشئون الإدارية والمشتريات<i></i></div><div><b>التاريخ</b><i></i></div></div>''')

# 2025 comparison page: drop the old closing title, add the KPI comparison table
_kr = []
for k in P['kpi']:
    if k['_c'] or k['_t']:
        c25 = f'<span class="n">{k["_c"][1]}</span>' if k['_c'] else '—'
        chg = f'{k["_ar"]} <span class="n">{k["_c"][2].split(" ")[0]}</span> {" ".join(k["_c"][2].split(" ")[1:])}' if k['_c'] else '—'
        _kr.append([f'<b>{E(k["k"])}</b>', c25 if not k['_c'] or k['_c'][0] == '2025' else f'{c25} <span class="bs">({E(k["_c"][0])})</span>', f'<b><span class="n">{k["_v"]}</span></b>', chg, f'<span class="n">{k["_t"]}</span> {TAGM}' if k['_t'] else '—'])
CMPP = OLD[14].replace('<h2>مقارنة بـ 2025 والخلاصة</h2>', '<h2>مقارنة بـ 2025</h2>')
_i = CMPP.rindex('</div>\n<footer class="ft">')
CMPP = CMPP[:_i] + f'<div class="card"><h3>مؤشرات الأداء: قبل وبعد</h3><div class="sub">المقارنة بـ 2025 أو بالربع الأول 2026 حسب المتاح · المستهدف حيث حددته خطوات 2027</div>{tbl(["المؤشر", "المرجع", "2026", "التغير", "مستهدف 2027"], _kr)}</div>' + CMPP[_i:]

# ------------------------------------------------ 4. order, contents page, renumber
ORDER = [('cover', OLD[0] and COVER), ('toc', None),
         ('sav', OLD[4]), ('src', OLD[5]), ('stories', OLD[6]),
         ('nums', OLD[1]), ('kpi', OLD[2]), ('cycle', OLD[3]),
         ('spend', NEW['spend']), ('sups', OLD[9]), ('cats', OLD[10]),
         ('contracts', OLD[7]), ('vendor', OLD[8]), ('it', NEW['it']),
         ('lease', NEW['lease']), ('ren', NEW['ren']), ('cost', NEW['cost']), ('util', NEW['util']),
         ('ctl', NEW['ctl']), ('cars', NEW['cars']), ('maint', NEW['maint']),
         ('basis', OLD[11]), ('swot', OLD[12]), ('prio', OLD[13]), ('cmp', CMPP),
         ('app1', NEW['app1']), ('app2', NEW['app2']), ('totals', NEW['totals'])]
PG = {k: i + 1 for i, (k, _) in enumerate(ORDER)}
SECT = [('الوفر المحقق', [('تقرير الوفر المحقق بالبند وطريقة حسابه', 'sav'), ('مصادر الوفر والوفر الشهري', 'src'), ('قصص نجاح: أرقام قبل وبعد', 'stories')]),
        ('أداء المشتريات', [('المشتريات 2026 بالأرقام', 'nums'), ('مؤشرات الأداء', 'kpi'), ('دورة أمر الشراء ولائحة المشتريات', 'cycle'),
                            ('مصروفات المشتريات وتركز الإنفاق', 'spend'), ('الموردين والوفر', 'sups'), ('الوفر حسب البند وأكبر الأوامر', 'cats')]),
        ('العقود', [('عقود الخدمات: أرامكس وحورس وأجورا', 'contracts'), ('سجل عقود الموردين والتزامهم', 'vendor'), ('عقود تقنية المعلومات والأمن السيبراني', 'it')]),
        ('الشئون الإدارية والفروع', [('سجل عقود الإيجار', 'lease'), ('جدول تجديد الإيجار', 'ren'), ('تكلفة الفروع', 'cost'), ('المرافق وانتشار الفروع', 'util'),
                                      ('المصروفات القابلة للتحكم', 'ctl'), ('سيارات المركز الرئيسي', 'cars'), ('الصيانة ومستوى الخدمة', 'maint')]),
        ('الاستدامة والخطة', [('استدامة الوفر وأساس القياس', 'basis'), ('تحليل SWOT', 'swot'), ('أولويات 2027', 'prio'), ('مقارنة بـ 2025', 'cmp')]),
        ('الملحق والإجماليات', [('الإيجار والتكلفة لكل فرع', 'app1'), ('الإجماليات والخلاصة والاعتماد', 'totals')])]
toc = ''.join(f'<div class="ts"><div class="tsh">{s}</div>' + ''.join(f'<div class="te"><span>{t}</span><i></i><b class="n">{PG[k]:02d}</b></div>' for t, k in it_) + '</div>' for s, it_ in SECT)
# where each VP request is answered
REQP = ['lease', 'spend', 'util', 'maint', 'vendor', 'lease', 'ctl', 'cost', 'sav', 'maint', 'vendor', 'ren', 'cost', 'spend', 'vendor', 'util']
extra = {4: ['it'], 5: ['app1'], 6: ['cars'], 7: ['app1'], 8: ['totals'], 14: ['totals']}
req = ''.join(f'<tr><td class="num">{i+1}</td><td>{E(k)}</td><td class="fig">{numwrap(fig)}</td><td class="num">' + ' · '.join(f'{PG[x]:02d}' for x in [REQP[i]] + extra.get(i, [])) + '</td></tr>' for i, (k, ans, fig, ref) in enumerate(REQ))
newpage('toc', 'محتويات التقرير', f'''<div class="toc">{toc}</div>
<div class="card"><h3>طلبات نائب الرئيس التنفيذي الـ<span class="n">16</span> وأين تجدها</h3>
<table class="tb vq rq"><tr><th>م</th><th>الطلب</th><th>الرقم الرئيسي</th><th>الصفحة</th></tr>{req}</table></div>''')
ORDER[1] = ('toc', NEW['toc'])

pages = []
for i, (k, h) in enumerate(ORDER):
    h = re.sub(r'<span>PAGE \d+</span>', f'<span>PAGE {i+1}</span>', h)
    h = h.replace('تقرير الوفر المحقق · 2026 · البيانات حتى 30/11/2026', KICK)
    pages.append(h)

MCSS = '''
.cvp{font-size:14px;color:#b5470e;font-weight:500;margin-top:4px}
.cbig{margin-top:18px}.cits{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4px 10px;width:100%;margin-top:10px;text-align:right}
.ci{display:flex;justify-content:space-between;gap:6px;border-bottom:1px solid #eee;padding:3px 2px;font-size:11px;line-height:15px;color:var(--ink-b)}.ci b{color:var(--ink);font-size:12px}
.cover .memo{margin:12px 0 14px}
.toc{display:grid;grid-template-columns:1fr 1fr;gap:10px 22px}.ts{break-inside:avoid}.tsh{font-size:14px;font-weight:700;color:#fff;background:var(--orange);padding:3px 10px;margin-bottom:3px}
.ts:nth-child(even) .tsh{background:var(--gray)}
.te{display:flex;align-items:baseline;gap:6px;font-size:12.5px;line-height:21px;color:var(--ink)}.te i{flex:1;border-bottom:1px dotted #bbb}.te b{color:#b5470e;font-size:13px}
.vq td.fig{white-space:nowrap;font-weight:700;color:#007a55}.rq td{font-size:11.5px;padding:3px 6px}
.tg{display:inline-block;font-size:11px;font-weight:700;color:#b5470e;border:1px solid #b5470e;padding:0 5px;margin-right:4px}
.tb.ap{font-size:10.5px}.tb.ap th{font-size:10.5px;padding:3px 4px}.tb.ap td{padding:1px 4px;line-height:14px;font-size:10.3px}.tb sup{color:#b5470e}
.tb.tt td{font-size:12px;padding:3px 6px}
.ois{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}.oi{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid #eee;padding:4px 0;font-size:12.5px;color:var(--ink-b)}.oi b{color:var(--ink)}
.xfoot{font-size:11px;color:#6b6b6b}
'''
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>تقرير الوفر المحقق ومجهودات المشتريات 2026</title>
<style>{css}{ext.CSS}{A4.replace('PAT', b64('src/pattern-emblem.png'))}{MCSS}</style></head><body>{''.join(pages)}</body></html>'''
open('a4.html', 'w', encoding='utf-8').write(doc)
print('ok', len(pages), 'pages · total', f0(T))
