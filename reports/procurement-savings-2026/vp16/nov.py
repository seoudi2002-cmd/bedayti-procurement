# Updates branches_clean.json + vp2.json to Jan–Nov 2026 from the trial balance «New Mapping Nov - 2026.xlsx»
import openpyxl, json, collections, datetime, re, sys
exec(open('clean.py').read().split("def nk")[0].split("WB=")[0])  # imports
def norm(s):
  s=re.sub(r'\(.*?\)|\d','',str(s))
  for a,b in [('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),('ـ',''),(' ','')]: s=s.replace(a,b)
  s=s.replace('فرع','').replace('ال','')
  for a,b in [('زقاريق','زقازيق'),('باورد','بارود'),('بيلينا','بلينا'),('خطارهصغري','خطاره'),('منيهنصر','مينانصر'),('منيانصر','مينانصر')]: s=s.replace(a,b)
  return s.strip()
O=json.load(open('opex.json')); K=O['K']; C=O['C']
keys=[k['key'] for k in K]; KA={k['key']:k for k in K}
def mapk(s):
  sl=str(s).strip().lower()
  for k in keys:
    if k.lower().strip()==sl: return k
  return 'Collection fees' if sl.startswith('collection fees') else None
wb=openpyxl.load_workbook('tb_nov.xlsx',read_only=True,data_only=True)
rows=[r[:8] for r in wb['Trial Nov"26'].iter_rows(min_row=2,values_only=True) if r[0] is not None]
CTRL={'Printing Exp','Catring & Cleaning Exp','Transportation & Carriage Exp','Communication Exp','Utilities Exp','Fuel & Vehicles Exp','Training & Hosting Exp','Office Exp','Meals Exp','IT Exp','Stationary Exp','Bussiness Entertainment','Infrastructure Exp','Public Relation','Safety Exp','Advertising Exp','Software Exp'}
kt=collections.defaultdict(float); cc=collections.defaultdict(lambda: collections.defaultdict(float)); mon=collections.defaultdict(float)
for r in rows:
  k=mapk(r[3]);
  if not k: continue
  kt[k]+=r[0]; c=str(r[4]).strip() if r[4] is not None else 'None'
  cc[c][k]+=r[0]
  if k in CTRL: mon[r[7].month]+=r[0]
opx=sum(kt.values()); ctlT=sum(kt[k] for k in CTRL)
ctl=sorted([dict(k=KA[k]['ar'],v=kt[k]) for k in CTRL if kt[k]],key=lambda x:-x['v'])
codes={c['code']:c for c in C}
hq=[c for c in cc if c in codes and codes[c]['type']=='ho']
uh=sum(cc[c]['Utilities Exp'] for c in hq); ut=kt['Utilities Exp']
# branch mapping by cost-center Arabic name
bycc=collections.defaultdict(lambda:[0.0,0.0])
for c,d in cc.items():
  if c in codes and codes[c]['type']=='br':
    a=bycc[norm(codes[c]['ar'])]; a[0]+=sum(v for k,v in d.items() if k in CTRL); a[1]+=d['Utilities Exp']
CB=json.load(open('branches_clean.json')); B=CB['B']
miss=[]
for b in B:
  a=bycc.get(norm(b['br']))
  if a is None: miss.append(b['br']); a=[0.0,0.0]
  st=datetime.date.fromisoformat(b['start']) if b['start'] not in ('None',None) else datetime.date(2020,1,1)
  m=11 if st<=datetime.date(2026,1,1) else max(0,(2026-st.year)*12+11-st.month+1)
  b.update(ctl=a[0],util=a[1],tot=b['rent11']+a[0],months=m)
  b['pm']=b['tot']/m if m else None
act=[b for b in B if b['months']>=11]
avg=sum(b['tot'] for b in act)/sum(b['months'] for b in act)
CB['avg']=avg; json.dump(CB,open('branches_clean_nov.json','w'),ensure_ascii=False,default=str)
V=json.load(open('/home/user/rep/reports/procurement-savings-2026/vp2.json'))
V.update(branches=B,avg_pm=avg,ctl=ctl,ctl_total=ctlT,opex_total=opx,opex_excl_wages=True,util=dict(total=ut,hq=uh,br=ut-uh),
         per=dict(n=11,lab='يناير–نوفمبر',lab2='يناير – نوفمبر'),ctl_month={str(k):v for k,v in sorted(mon.items())})
json.dump(V,open('/home/user/rep/reports/procurement-savings-2026/vp2.json','w'),ensure_ascii=False,default=str)
print('miss',miss); print('opx(no wages)',round(opx),'ctl',round(ctlT),f'{ctlT/opx:.1%}','util',round(ut),round(uh),round(ut-uh),'avg',round(avg),'act',len(act))
print('ctl by month',{k:round(v) for k,v in sorted(mon.items())})
for b in sorted(act,key=lambda b:-b['pm'])[:10]: print(b['br'],round(b['pm']))
