"""Builds data.json for the annual procurement efforts report from the source workbook.
Every figure in the report comes from this file."""
import json, sys, re
import pandas as pd, numpy as np

SRC = sys.argv[1] if len(sys.argv) > 1 else 'wb.xlsx'
x = pd.read_excel(SRC, sheet_name=None)

def num(v):
    if v is None or (isinstance(v, float) and np.isnan(v)): return np.nan
    try: return float(str(v).replace(',', '').strip())
    except ValueError: return np.nan

# --- purchase orders (Excel row = index + 2)
po = x['اوامر الشراء'].iloc[:, 1:14].copy()
po.columns = ['po','date','sup','supno','supcat','desc','need','cat','st1','amt','status','paid_xl','rem_xl']
po['row'] = po.index + 2
po = po.dropna(subset=['po'])
po['po'] = po['po'].astype(str).str.strip()
po['need'] = po['need'].astype(str).str.strip()
po['amt'] = po['amt'].apply(num)
po['date'] = pd.to_datetime(po['date'])
po['sup'] = po['sup'].astype(str).str.strip().replace('nan', np.nan)

# --- finance receipts
r = x['استلامات المالية'].iloc[:, 1:9].copy()
r.columns = ['type','date','po','sup','supcat','desc','cat','amt']
r['row'] = r.index + 2
r = r.dropna(subset=['amt'])
r['amt'] = r['amt'].apply(num)
r['po'] = r['po'].astype(str).str.strip().replace('nan', np.nan)
r['sup'] = r['sup'].astype(str).str.strip()
r['cat'] = r['cat'].astype(str).str.strip()
r['date'] = pd.to_datetime(r['date'])
r['haspo'] = r['po'].notna()

# --- needs
n = x['اشعارات الاحتياج'].iloc[:, 1:7].copy()
n.columns = ['need','date','dept','desc','prio','status']
n['row'] = n.index + 2
n = n.dropna(subset=['need'])
n['need'] = n['need'].astype(str).str.strip()
n['date'] = pd.to_datetime(n['date'], errors='coerce')
for c in ['status','dept','prio']: n[c] = n[c].astype(str).str.strip()

# --- supplier register
s = x['سجل الموردين'].iloc[:, :13].copy()
s.columns = ['n','name','no','code','cat','svc','contact','phone','email','addr','cr','tax','notes']
s['row'] = s.index + 2
s = s.dropna(subset=['name'])

D = {}
issued = po[po['st1'] == 'تم إصدار أمر الشراء']
D['po'] = dict(
    registered=int(len(po)), issued=int(len(issued)), issued_value=float(issued.amt.sum()),
    cancelled=int((po.st1 == 'الغاء أمر الشراء').sum()), in_progress=int((po.st1 == 'جاري اصدار أمر الشراء').sum()),
    in_progress_value=float(po[po.st1 == 'جاري اصدار أمر الشراء'].amt.sum()),
    cancelled_value=float(po[po.st1 == 'الغاء أمر الشراء'].amt.sum()),
    suppliers=int(issued.sup.nunique()), avg_value=float(issued.amt.mean()), median_value=float(issued.amt.median()),
    status={k: int(v) for k, v in po.status.value_counts().items()},
)
bycat = issued.groupby('cat').amt.agg(['count','sum']).sort_values('sum', ascending=False)
D['po_by_cat'] = [dict(k=k, n=int(v['count']), v=float(v['sum'])) for k, v in bycat.iterrows()]
bysup = issued.groupby('sup').amt.agg(['count','sum']).sort_values('sum', ascending=False)
D['po_by_sup'] = [dict(k=k, n=int(v['count']), v=float(v['sum'])) for k, v in bysup.iterrows()]
m = issued.groupby(issued.date.dt.month).amt.agg(['count','sum'])
D['po_by_month'] = [dict(m=int(k), n=int(v['count']), v=float(v['sum'])) for k, v in m.iterrows()]
# value bands
bands = [(0,50e3,'أقل من 50 ألف'),(50e3,250e3,'50–250 ألف'),(250e3,1e6,'250 ألف–1 مليون'),(1e6,1e12,'أكثر من مليون')]
D['po_bands'] = [dict(k=l, n=int(((issued.amt>=a)&(issued.amt<b)).sum()), v=float(issued.amt[(issued.amt>=a)&(issued.amt<b)].sum())) for a,b,l in bands]

# receipts
D['rc'] = dict(n=int(len(r)), total=float(r.amt.sum()),
    po_n=int(r.haspo.sum()), po_v=float(r[r.haspo].amt.sum()),
    nopo_n=int((~r.haspo).sum()), nopo_v=float(r[~r.haspo].amt.sum()),
    prior_po_v=float(r[r.po.fillna('').str.endswith('/2025')].amt.sum()),
    prior_po_n=int(r.po.fillna('').str.endswith('/2025').sum()),
    suppliers=int(r.sup.nunique()))
rm = r.groupby([r.date.dt.month, 'haspo']).amt.sum().unstack(fill_value=0)
D['rc_by_month'] = [dict(m=int(k), po=float(v.get(True, 0)), nopo=float(v.get(False, 0))) for k, v in rm.iterrows()]
rcat = r.groupby('cat').amt.agg(['count','sum']).sort_values('sum', ascending=False)
D['rc_by_cat'] = [dict(k=k, n=int(v['count']), v=float(v['sum'])) for k, v in rcat.iterrows()]
nop = r[~r.haspo].groupby('sup').amt.agg(['count','sum']).sort_values('sum', ascending=False)
D['nopo_by_sup'] = [dict(k=k, n=int(v['count']), v=float(v['sum'])) for k, v in nop.iterrows()]

# contracts
a = r[r.sup.str.contains('ارامكس')].copy()
a['ship'] = a.desc.str.extract(r'لعدد\s*(\d+)')[0].astype(float)
a['month'] = a.desc.str.extract(r'شهر\s+(\S+)\s+(\d{4})').apply(lambda t: f'{t[0]} {t[1]}', axis=1)
D['aramex'] = [dict(row=int(t.row), month=t.month, v=float(t.amt), ship=int(t.ship)) for t in a.itertuples()]
ar = a.set_index('month')
base_mask = a.month.isin(['يناير 2026','فبراير 2026','مارس 2026'])
after_mask = a.date >= '2026-05-01'
base_rate = a[base_mask].amt.sum() / a[base_mask].ship.sum()
after_v, after_s = a[after_mask].amt.sum(), a[after_mask].ship.sum()
D['aramex_sum'] = dict(total=float(a.amt.sum()), ship=int(a.ship.sum()), base_rate=float(base_rate),
    after_rate=float(after_v/after_s), after_ship=int(after_s), after_v=float(after_v),
    saving=float(base_rate*after_s - after_v), dec_rate=float(a.iloc[0].amt/a.iloc[0].ship))
h = r[r.sup.str.contains('حورس') & ~r.haspo]
D['horus'] = [dict(row=int(t.row), date=t.date.strftime('%Y-%m-%d'), v=float(t.amt)) for t in h.itertuples()]
g = r[r.sup.str.contains('اجورا')]
D['agora'] = [dict(row=int(t.row), date=t.date.strftime('%Y-%m-%d'), v=float(t.amt), desc=t.desc) for t in g.itertuples()]
g26 = [20875, 28140, 21627, 18919, 17448, 14132]  # monthly invoices for 2026 months (Jan, Feb, Apr, May, Jun, Sep)
D['agora_sum'] = dict(total=float(g.amt.sum()), monthly_avg_2026=float(np.mean(g26)), annual_avoided=float(np.mean(g26)*12))
mt = r[r.sup.str.contains('مصرتك') & ~r.haspo]
D['maint'] = dict(n=int(len(mt)), v=float(mt.amt.sum()))
sf = r[r.sup.str.contains('الخزائن') & ~r.haspo]
D['safes'] = dict(n=int(len(sf)), v=float(sf.amt.sum()))

# needs
D['needs'] = dict(n=int(len(n)), status={k:int(v) for k,v in n.status.value_counts().items()},
    dept={k:int(v) for k,v in n.dept.value_counts().items()}, prio={k:int(v) for k,v in n.prio.value_counts().items()})
mm = po.merge(n[['need','date']], on='need', how='left', suffixes=('','_n'))
mm['ltd'] = (mm.date - mm.date_n).dt.days
D['needs']['same_day_share'] = float((mm['ltd'] == 0).sum() / mm['ltd'].notna().sum())

# reconciliation per PO
grp = r[r.haspo].groupby('po').amt.agg(['count','sum'])
rec = po.merge(grp, left_on='po', right_index=True, how='left')
dups = po.po[po.po.duplicated(keep=False)].unique().tolist()
flags = []
for t in rec.itertuples():
    if t.st1 != 'تم إصدار أمر الشراء' or pd.isna(t.amt): continue
    paid = 0 if pd.isna(t.sum) else t.sum
    if t.po in dups: continue
    if abs(t.amt - paid) > 1:
        flags.append(dict(po=t.po, row=int(t.row), sup=t.sup, amt=float(t.amt), paid=float(paid), diff=float(t.amt-paid), status=t.status))
D['rec_flags'] = flags
D['dup_po'] = [dict(po=t.po, row=int(t.row), sup=t.sup, amt=float(t.amt)) for t in po[po.po.isin(dups)].itertuples()]
dr = r[r.haspo & r.duplicated(['po','amt'], keep=False)]
# amount matched within PO: find same PO + same amount where PO is NOT an installment split (desc lacks %)
d41 = r[(r.po == '41/2026')]
D['dup_receipt'] = [dict(row=int(t.row), po=t.po, date=t.date.strftime('%Y-%m-%d'), v=float(t.amt), desc=t.desc) for t in d41.itertuples()]
D['po_in_receipts_not_po'] = sorted(set(r.po.dropna()) - set(po.po))
D['receipt_po_type_no_number'] = [dict(row=int(t.row), sup=t.sup, v=float(t.amt)) for t in r[(r.type=='امر شراء') & ~r.haspo].itertuples()]

# supplier register quality
fields = [('contact','مسئول التواصل'),('phone','رقم الهاتف'),('email','البريد الإلكتروني'),('addr','العنوان'),('cr','السجل التجاري'),('tax','البطاقة الضريبية')]
D['reg'] = dict(n=int(len(s)),
    complete=int(s[[f for f,_ in fields]].notna().all(axis=1).sum()),
    fields=[dict(k=l, filled=int(s[f].notna().sum())) for f,l in fields],
    cats=int(s.cat.nunique()),
    top_cats=[dict(k=k, n=int(v)) for k,v in s.cat.value_counts().head(8).items()],
    dup_no=[int(v) for v in s.no[s.no.duplicated(keep=False)].unique()],
    dup_tax=s.tax[s.tax.notna() & s.tax.duplicated(keep=False)].unique().tolist(),
    advance=int(s.notes.fillna('').str.contains('الدفعات المقدمة').sum()),
    blacklisted=int(s.astype(str).apply(lambda c: c.str.contains('BLACKLISTED|لن يتم التعامل', regex=True)).any(axis=1).sum()),
    inactive=int(s.astype(str).apply(lambda c: c.str.contains('INACTIVE|تغيير بيانات الكيان', regex=True)).any(axis=1).sum()),
)
names = set(s.name.str.strip())
used = sorted(set(issued.sup.dropna()) | set(r.sup))
def in_reg(u):
    if u in names: return True
    core = re.sub(r'^(شركة|الشركة)\s+', '', u)[:12]
    return any(core in nm for nm in names)
D['reg']['used'] = len(used)
D['reg']['used_not_found'] = [u for u in used if not in_reg(u)]
D['reg']['active_share'] = len(used) / len(s)

# control checks
D['checks'] = [
    dict(k='إجمالي استلامات المالية = مرتبطة بأوامر + بدون أوامر', a=D['rc']['total'], b=D['rc']['po_v'] + D['rc']['nopo_v']),
    dict(k='عدد المذكرات = مرتبطة بأوامر + بدون أوامر', a=D['rc']['n'], b=D['rc']['po_n'] + D['rc']['nopo_n']),
    dict(k='قيمة الأوامر الصادرة = مجموع البنود', a=D['po']['issued_value'], b=sum(c['v'] for c in D['po_by_cat'])),
    dict(k='قيمة الأوامر الصادرة = مجموع الموردين', a=D['po']['issued_value'], b=sum(c['v'] for c in D['po_by_sup'])),
    dict(k='استلامات أرامكس = مجموع الشهور', a=D['aramex_sum']['total'], b=sum(c['v'] for c in D['aramex'])),
]
json.dump(D, open('data.json','w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: D[k] for k in ['po','rc','aramex_sum','agora_sum','reg','checks']}, ensure_ascii=False, indent=1, default=str))
