import openpyxl,json,re,sys
F='/mnt/user-data/uploads/Downloads/(مصحح ) تحليلي العهدة المستديمة 2026مجمع فورم.xlsx'
wb=openpyxl.load_workbook(F,data_only=True)
CATS=['انتقالات','نظافة','ضيافه وبوفيه','كهرباء','مياه','غاز','نت','تليفون','اكراميات و جراج','رسوم ودمغات','مصروفات مكتب','مصروفات نظم المعلومات','تراخيص','أدوات مكتبية','تدريب','إقامة','وجبات','الرسوم القانونية']
C=json.load(open('opex.json'))['C']
def nk(s): return re.sub(r'[^a-z]','',str(s).lower())
en2ar={nk(c['en']):c['ar'] for c in C if c.get('en')}
FEB={'Catring & Cleaning Exp':'نظافة','Commissions':'اكراميات و جراج','Communication Exp':'نت','Governmental Fees':'رسوم ودمغات','Meals Exp':'وجبات','Office Exp':'مصروفات مكتب','Stationary Exp':'أدوات مكتبية','Transportation & Carriage Exp':'انتقالات','Utilities Exp':'كهرباء'}
out=[];unm=[]
for ws in wb.worksheets:
  t=ws.title.strip()
  if t.startswith('total') or t=='Sheet1': continue
  m=re.sub(r'^(شهر|تحليلي( الشهر| شهر)?)\s*','',t).strip()
  if 'فبراير' in t:
    hdr=[c.value for c in ws[1]]
    for r in ws.iter_rows(min_row=2,values_only=True):
      if not r[0] or re.search(r'total|presentage',str(r[0]),re.I): continue
      k=nk(r[0]); ar=en2ar.get(k)
      if not ar:
        cand=[v for kk,v in en2ar.items() if kk and (kk in k or k in kk)]
        ar=cand[0] if cand else None
      if not ar: unm.append(r[0]); ar=str(r[0]).strip()
      vals={c:0 for c in CATS}
      for i,h in enumerate(hdr[1:-1],1):
        if h in FEB and isinstance(r[i],(int,float)): vals[FEB[h]]+=r[i]
      out.append({'m':'فبراير','br':ar,'vals':vals,'total':r[-1] if isinstance(r[-1],(int,float)) else sum(vals.values())})
    continue
  for r in ws.iter_rows(min_row=3,values_only=True):
    if not isinstance(r[0],(int,float)) or not r[1]: continue
    vals={c:(r[3+i] if isinstance(r[3+i],(int,float)) else 0) for i,c in enumerate(CATS)}
    out.append({'m':m,'br':str(r[1]).strip(),'vals':vals,'total':r[21] if isinstance(r[21],(int,float)) else 0})
json.dump(out,open('custody.json','w'),ensure_ascii=False)
import collections
s=collections.defaultdict(float)
for o in out: s[o['m']]+=o['total']
print({k:round(v) for k,v in s.items()}, round(sum(s.values())))
print('unmatched feb',unm)
