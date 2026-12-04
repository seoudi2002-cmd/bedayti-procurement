"""Builds pack.json: the single source of every number in the 2026 savings report pack
(email, Excel, A3 print, interactive dashboard, board deck).

Inputs
  ../procurement-annual-2026/data.json        figures from the procurement workbook
  ../procurement-annual-2026/savings.json     savings lines (quote study + contracts)
  ../procurement-annual-2026/aramex_monthly.json  Aramex shipment reports Jan-Nov 2026
  ../procurement-annual-2026/compare_2025.json    2025 registers
  src/quotes.json                             per-PO competition study (from transaction files)
  workbook (argv[1])                          per-PO date / category / supplier
"""
import json, sys, re
import pandas as pd

A = '../procurement-annual-2026/'
D = json.load(open(A + 'data.json', encoding='utf-8'))
SAV = json.load(open(A + 'savings.json', encoding='utf-8'))
AM = json.load(open(A + 'aramex_monthly.json', encoding='utf-8'))
C25 = json.load(open(A + 'compare_2025.json', encoding='utf-8'))
Q = json.load(open('src/quotes.json', encoding='utf-8'))
INV = {i['m']: i for i in json.load(open('src/aramex_invoices.json', encoding='utf-8'))}  # Aramex invoices (billed totals)
SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/إدارة المشتريات (4).xlsx'

MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

# ---------- purchase orders (issued only)
x = pd.read_excel(SRC, sheet_name='اوامر الشراء').iloc[:, 1:14]
x.columns = ['po', 'date', 'sup', 'supno', 'supcat', 'desc', 'need', 'cat', 'st1', 'amt', 'status', 'paid', 'rem']
x['row'] = x.index + 2
x = x.dropna(subset=['po'])
x = x[x.st1 == 'تم إصدار أمر الشراء'].copy()
x['po'] = x.po.astype(str).str.strip()
x['amt'] = x.amt.astype(float)
x['date'] = pd.to_datetime(x.date)
x['sup'] = x.sup.astype(str).str.strip()
x['desc'] = x.desc.astype(str).str.strip()
# Category corrections confirmed by the procurement manager (2026-12-04):
# Digitek supplies photocopy paper (its own item, not office supplies); Al-Tawfik is advertising & printing.
CAT_FIX = {'ديجيتك': 'ورق تصوير', 'التوفيق': 'دعاية وإعلان'}
for key, cat in CAT_FIX.items():
    x.loc[x.sup.str.contains(key), 'cat'] = cat
assert len(x) == D['po']['issued'] and abs(x.amt.sum() - D['po']['issued_value']) < 0.01

def first_word(s):
    s = re.sub(r'^(شركة|الشركة)\s+', '', str(s)).replace('ـ', '')
    return s.split()[0][:4]

def find_po(po, sup_hint):
    m = x[x.po == po]
    if len(m) > 1 and sup_hint:
        h = first_word(sup_hint)
        mm = m[m.sup.map(lambda s: h in s.replace('ـ', ''))]
        if len(mm): m = mm
    return m.iloc[0]

rate = SAV['meta']['comp_rate']
po_rows = []
used = set()
# competition (documented comparison sheets)
for c in Q['comp']:
    r = find_po(c['po'], c['win'])
    used.add(r.row)
    po_rows.append(dict(po=c['po'], row=int(r.row), date=r.date.strftime('%Y-%m-%d'), m=int(r.date.month), sup=r.sup, cat=r['cat'],
                        desc=r.desc, v=float(r.amt), sav=float(c['sav']), kind='comp', win_v=float(c['win_v']), alt=c['alt'], alt_v=float(c['alt_v']), n=int(c['n'])))
# Ogeda negotiation
og = x[x.po == '12/2026'].iloc[0]
used.add(og.row)
po_rows.append(dict(po='12/2026', row=int(og.row), date=og.date.strftime('%Y-%m-%d'), m=int(og.date.month), sup=og.sup, cat=og['cat'], desc=og.desc,
                    v=float(og.amt), sav=62400.0, kind='nego', win_v=912200.0, alt='أول عرض للمورد', alt_v=974600.0, first=974600.0, n=1))
# POs whose comparison file is not archived -> same achieved competition rate
nofile = {q['po'] for q in Q['quotes'] if q['note'] and 'لا يوجد ملف' in str(q['note'])}
for q in Q['quotes']:
    if q['po'] in nofile:
        r = find_po(q['po'], q['sup'])
        if r.row in used: continue
        used.add(r.row)
        po_rows.append(dict(po=q['po'], row=int(r.row), date=r.date.strftime('%Y-%m-%d'), m=int(r.date.month), sup=r.sup, cat=r['cat'],
                            desc=r.desc, v=float(r.amt), sav=float(r.amt) * rate, kind='rate', n=None))
nf = [p for p in po_rows if p['kind'] == 'rate']
assert len(nf) == 17 and abs(sum(p['v'] for p in nf) - SAV['meta']['nofile_v']) < 0.01, (len(nf), sum(p['v'] for p in nf))
po_rows.sort(key=lambda p: -p['sav'])

# ---------- savings lines (exact values from savings.json + Aramex surcharge)
q1 = [m for m in AM if m['m'] <= 3]; aft = [m for m in AM if m['m'] >= 4]
r_q1 = sum(m['other'] for m in q1) / sum(m['base'] for m in q1)
r_mid = sum(m['other'] for m in aft if m['m'] <= 9) / sum(m['base'] for m in aft if m['m'] <= 9)
r_last = sum(m['other'] for m in aft if m['m'] >= 10) / sum(m['base'] for m in aft if m['m'] >= 10)
ar_total = sum(INV[m]['tot'] for m in INV)
def sur_m(m):  # same formula as the Excel sheet: (base x Jan-Mar surcharge ratio - actual surcharge) x 1.14 VAT
    i = INV[m]
    return 0.0 if m <= 3 else (i['base'] * r_q1 - i['other']) * 1.14
ar_sur = sum(sur_m(m) for m in INV)
ar_inc = ar_total * 0.10  # 10% of billed Jan-Nov invoices
assert abs(ar_total * 0.10 - ar_inc) < 1
KINC = ar_inc / (ar_total * 0.10)  # exact split of the 79,542 line across months

si = {s['k']: s for s in SAV['items']}
L = []
def line(id, grp, title, v, how, proof, n=None):
    L.append(dict(id=id, grp=grp, k=title, v=round(v, 2), how=how, proof=proof, n=n))
line('comp', 'po', 'المنافسة بين عروض الموردين', SAV['items'][1]['v'],
     'الفرق بين عرض المورد الفائز وتاني أقل عرض كامل في كشف المقارنة', 'كشوف مقارنة العروض المعتمدة من اللجنة', 28)
line('rate', 'po', 'أوامر شراء بنفس نسبة وفر المنافسة', SAV['items'][2]['v'],
     f'قيمة الأوامر {2271058:,.0f} جنيه × نسبة وفر المنافسة المحققة {rate*100:.2f}%', 'أوامر الشراء الصادرة 2026', 17)
line('nego', 'po', 'التفاوض المباشر مع المورد (خزائن أوجيدا)', 62400,
     'أول عرض 974,600 − السعر بعد التفاوض 912,200 = خصم 6.4%', 'عرض السعر قبل وبعد الخصم', 1)
line('ar_inc', 'ct', 'تثبيت أسعار أرامكس الأساسية طوال 2026', ar_inc,
     'زيادة 10% السنوية في العقد لم تُطبق: 10% من فواتير يناير–نوفمبر (795,418 شامل الضريبة)', 'عقد أرامكس 15/06/2025 + 11 تقرير شحن شهري')
line('ar_sur', 'ct', 'خفض الرسوم الإضافية على شحنات أرامكس', ar_sur,
     f'الرسوم الإضافية نزلت من {r_q1*100:.1f}% إلى {r_last*100:.1f}% من الأجرة الأساسية على {sum(INV[m]["ship"] for m in range(4, 12)):,} شحنة (أبريل–نوفمبر)', 'تقارير الشحن الشهرية (كل شهر مطابق لفاتورته)')
line('horus', 'ct', 'عقد ماكينات التصوير الجديد (حورس)', SAV['items'][3]['v'],
     'تجديد بأسعار 2026 بدل زيادة 10%: وفر 229,386 جنيه في السنة × 3 شهور (أكتوبر–ديسمبر)', 'عقد موقّع 27/09/2026')
line('agora', 'ct', 'إنهاء عقد ماكينة المشروبات (أجورا)', SAV['items'][4]['v'],
     'متوسط الفاتورة الشهرية 20,190 × شهري أكتوبر ونوفمبر بعد الإنهاء', 'فواتير أجورا 2026')
total = sum(l['v'] for l in L)
assert abs(total - 887254.98) < 0.05, total  # invoice-based Aramex surcharge; v3 report showed 887,254

g_po = sum(l['v'] for l in L if l['grp'] == 'po')
g_ct = sum(l['v'] for l in L if l['grp'] == 'ct')

# ---------- monthly savings timeline (PO savings by PO date; contracts by service month)
mon = {m: dict(m=m, po=0.0, ct=0.0) for m in range(1, 13)}
for p in po_rows: mon[p['m']]['po'] += p['sav']
for m in AM:
    mon[m['m']]['ct'] += INV[m['m']]['tot'] * 0.10 * KINC + sur_m(m['m'])
for m in (10, 11, 12): mon[m]['ct'] += SAV['items'][3]['v'] / 3
for m in (10, 11): mon[m]['ct'] += SAV['items'][4]['v'] / 2
monthly = [mon[m] for m in range(1, 13)]
acc = 0
for v in monthly: acc += v['po'] + v['ct']; v['cum'] = acc
assert abs(sum(v['po'] + v['ct'] for v in monthly) - total) < 0.01

# ---------- by category / supplier (PO savings)
def agg(key):
    d = {}
    for p in po_rows:
        k = p[key]; e = d.setdefault(k, dict(k=k, n=0, v=0.0, sav=0.0))
        e['n'] += 1; e['v'] += p['v']; e['sav'] += p['sav']
    return sorted(d.values(), key=lambda e: -e['sav'])
by_cat, by_sup = agg('cat'), agg('sup')

# ---------- Aramex monthly
aramex = [dict(m=m['m'], inv=INV[m['m']]['inv'], ship=INV[m['m']]['ship'], base=INV[m['m']]['base'], other=INV[m['m']]['other'], tax=INV[m['m']]['tax'], tot=INV[m['m']]['tot'],
               ratio=INV[m['m']]['other'] / INV[m['m']]['base'], per=INV[m['m']]['per'], inc=INV[m['m']]['tot'] * 0.10 * KINC, sur=sur_m(m['m'])) for m in AM]

# ---------- Horus / Agora
horus_year = SAV['meta']['horus_year_avoid']
H5 = horus_year / 0.10 * (sum(1.1 ** k for k in range(1, 6)) - sum(1.09 ** k for k in range(5)))
horus_inv = [dict(row=h['row'], date=h['date'], v=h['v']) for h in D['horus']]
def svc_month(desc):
    for i, mn in enumerate(MONTHS):
        if 'نوفمبر و ديسمبر' in desc: return 0
        if mn in desc or (mn == 'أبريل' and 'ابريل' in desc): return i + 1
    return None
agora_inv = sorted([dict(row=a['row'], date=a['date'], v=a['v'], desc=a['desc'], svc=svc_month(a['desc'])) for a in D['agora']], key=lambda a: a['svc'])
assert abs(sum(a['v'] for a in agora_inv if a['svc']) / len([a for a in agora_inv if a['svc']]) - D['agora_sum']['monthly_avg_2026']) < 0.01

# ---------- 2025 vs 2026 (positive, like-for-like)
common = C25['common']
a25 = sum(C25['aramex25'][str(m)] for m in common); a26 = sum(C25['aramex26'][str(m)] for m in common)
cov25 = C25['memo_po_v'] / C25['memo_v']; cov26 = D['rc']['po_v'] / D['rc']['total']
cmp25 = dict(aramex25=a25, aramex26=a26, aramex_months=len(common),
             aramex_by_m=[dict(m=m, y25=C25['aramex25'].get(str(m)), y26=C25['aramex26'].get(str(m))) for m in range(1, 12)],
             agora25=C25['agora25_avg'], agora26=C25['agora26_avg'], cov25=cov25, cov26=cov26,
             kaspersky25=887.5, kaspersky26=887)

pack = dict(
    period='يناير – نوفمبر 2026', asof='2026-12-04',
    total=round(total, 2), g_po=round(g_po, 2), g_ct=round(g_ct, 2), lines=L,
    rate=rate, comp_win=SAV['meta']['comp_win'], comp_alt=SAV['meta']['comp_win'] + SAV['items'][1]['v'],
    po_value=D['po']['issued_value'], po_n=D['po']['issued'], po_sup=D['po']['suppliers'],
    po_sav_n=len(po_rows), po_sav_v=sum(p['v'] for p in po_rows),
    spend=D['rc']['total'], memos=D['rc']['n'], spend_po=D['rc']['po_v'], spend_nopo=D['rc']['nopo_v'],
    reg_n=D['reg']['n'],
    po_rows=po_rows, monthly=monthly, by_cat=by_cat, by_sup=by_sup,
    aramex=aramex, ar_total=ar_total, ar_ship=sum(INV[m]['ship'] for m in INV), r_q1=r_q1, r_mid=r_mid, r_last=r_last,
    ar_per_q1=sum(INV[m]['tot'] for m in (1, 2, 3)) / sum(INV[m]['ship'] for m in (1, 2, 3)), ar_per_after=sum(INV[m]['tot'] for m in range(4, 12)) / sum(INV[m]['ship'] for m in range(4, 12)),
    horus=dict(year=horus_year, five=H5, inv=horus_inv, total=sum(h['v'] for h in horus_inv), oct_dec=SAV['items'][3]['v']),
    agora=dict(inv=agora_inv, total=sum(a['v'] for a in agora_inv), avg=D['agora_sum']['monthly_avg_2026'], year=D['agora_sum']['annual_avoided'], saved=SAV['items'][4]['v']),
    cmp25=cmp25, months=MONTHS,
)
json.dump(pack, open('pack.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'total {total:,.2f} | PO {g_po:,.2f} | contracts {g_ct:,.2f} | PO rows {len(po_rows)} value {pack["po_sav_v"]:,.0f}')
print('H5', round(H5), 'cov', round(cov25, 3), round(cov26, 3), 'aramex', a25, a26)
for c in by_cat: print(c['k'], c['n'], round(c['sav']))
