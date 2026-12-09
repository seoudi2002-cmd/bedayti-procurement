import openpyxl,json,re
def num(x):
  if isinstance(x,(int,float)): return float(x)
  try: return float(str(x).replace(',','').strip())
  except: return 0.0
def norm(s):
  s=re.sub(r'\(.*?\)','',str(s)).replace('\n',' ')
  for a,b in [('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),(' ','')]: s=s.replace(a,b)
  return s.replace('فرع','').replace('ال','').replace('زقاريق','زقازيق').replace('باورد','بارود').replace('بيلينا','بلينا').replace('مينا','منيه').replace('خطارهصغري','خطاره').strip()
F="/mnt/user-data/uploads/Downloads/الايجار بالتفاصيل/سداد الايجارات    2026-2027 حتي الان.xlsx"
wb=openpyxl.load_workbook(F,data_only=True)
ws=wb['بيان عقود الفروع']; h=[c.value for c in ws[2]]; j0=h.index('يناير 2026')
out=[]
for r in ws.iter_rows(min_row=3,values_only=True):
  if isinstance(r[0],(int,float)) and r[1]:
    out.append(dict(branch=str(r[1]).strip(),k=norm(r[1]),start=str(r[4]),end=str(r[5]),rent=num(r[7]),m26=[num(x) for x in r[j0:j0+12]],note=r[j0+13] if len(r)>j0+13 else None))
hq=[]
ws=wb['بيان عقود المركز الرئيسي ']; h=[c.value for c in ws[2]]; j=h.index('يناير 2026')
for r in ws.iter_rows(min_row=3,values_only=True):
  if r[0] and not str(r[0]).startswith('الإجمالي') and any(isinstance(x,(int,float)) for x in r[j:j+12]):
    hq.append(dict(branch=str(r[0]).strip(),end=str(r[5]),m26=[num(x) for x in r[j:j+12]]))
json.dump(dict(br=out,hq=hq),open('rents_new.json','w'),ensure_ascii=False)
mt=[sum(b['m26'][i] for b in out) for i in range(12)]
print(len(out),[round(x) for x in mt]); print('Jan-Sep',round(sum(mt[:9])),'Jan-Nov',round(sum(mt[:11])))
for x in hq: print(x['branch'],round(sum(x['m26'][:11])))
old={norm(x['branch']):x for x in json.load(open('rents.json')) if x['gov']!='المركز الرئيسي'}
d=[(b['branch'],round(sum(b['m26'][:9])),round(old[b['k']]['paid_total'])) for b in out if b['k'] in old and abs(sum(b['m26'][:9])-old[b['k']]['paid_total'])>1]
print('diffs',len(d),d[:15]); print('unmatched new',[b['branch'] for b in out if b['k'] not in old]); print('unmatched old',[o['branch'] for k,o in old.items() if k not in {b['k'] for b in out}])
