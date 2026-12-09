import openpyxl,json,re
exec(open('budget_map.py').read())
WB='/mnt/project-files/تقرير-مجهودات-المشتريات-2026/طلبات نائب الرئيس - كاملة/بيانات طلبات نائب الرئيس - مستخرجة (حتى سبتمبر 2026).xlsx'
def norm(s):
  s=re.sub(r'\(.*?\)|\d','',str(s))
  for a,b in [('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),('ـ',''),(' ','')]: s=s.replace(a,b)
  s=s.replace('فرع','').replace('ال','')
  for a,b in [('زقاريق','زقازيق'),('باورد','بارود'),('بيلينا','بلينا'),('خطارهصغري','خطاره'),('منيهنصر','مينانصر'),('منيانصر','مينانصر')]: s=s.replace(a,b)
  return s.strip()
def nk(s): return re.sub(r'[^a-z]','',str(s).lower())
wb=openpyxl.load_workbook(WB,read_only=True,data_only=True)
R=[x for x in json.load(open('rents.json')) if x['gov']!='المركز الرئيسي']
K={norm(x['branch']):x for x in R}
s5=list(wb['5 تكلفة كل فرع'].iter_rows(min_row=4,values_only=True))
um5=[r[1] for r in s5 if r[1] and norm(r[1]) not in K]
print('s5 rows',len(s5),'unmatched',um5)
MK={nk(k):v for k,v in M.items()}
s11=list(wb['11 المرافق من دفاتر المالية'].iter_rows(min_row=4,values_only=True))
um11=[r[1] for r in s11 if r[1] and r[2]=='فرع' and nk(r[1]) not in MK]
print('s11',len(s11),'unmatched',um11)
import datetime,collections
A={}
for r in wb['18 المساحات والموظفين'].iter_rows(min_row=4,values_only=True):
  if r[1]: A[norm(r[1])]=(r[3],r[4])
agg=collections.defaultdict(lambda:[0.0,0.0,0.0,0.0])
for r in s5:
  if not r[1] or norm(r[1]) not in K: continue
  a=agg[norm(r[1])]; a[0]+=r[4] or 0; a[1]+=r[5] or 0; a[2]+=r[6] or 0; a[3]+=r[7] or 0
B=[]
for k,x in K.items():
  st=datetime.date.fromisoformat(x['start']) if x['start']!='None' else datetime.date(2020,1,1)
  m=9 if st<=datetime.date(2026,1,1) else max(0,(2026-st.year)*12+9-st.month+1)
  a=agg.get(k,[0,0,0,0]); ar,emp=A.get(k,(None,None))
  B.append(dict(gov=x['gov'],br=x['branch'].replace('  ',' ').strip(),start=x['start'],end=x['end'],rent_m=x['rent_current'],rent9=x['paid_total'],rent11=x['paid_11'],util=a[1],ctl=a[2],tot=x['paid_total']+a[2],months=m,area=ar,emp=emp))
for b in B: b['pm']=b['tot']/b['months'] if b['months'] else None
act=[b for b in B if b['months']>=9]
avg=sum(b['tot'] for b in act)/sum(b['months'] for b in act)
print(len(B),'full-year',len(act),'avg/month',round(avg),'util',round(sum(b['util'] for b in B)),'ctl',round(sum(b['ctl'] for b in B)),'tot',round(sum(b['tot'] for b in B)))
for b in sorted(act,key=lambda b:-b['pm'])[:12]: print(b['br'],b['gov'],round(b['pm']),round(b['rent9']/9),round(b['ctl']/9),b['emp'],b['area'])
print('zero ctl',[b['br'] for b in B if b['ctl']==0])
json.dump(dict(B=B,avg=avg),open('branches_clean.json','w'),ensure_ascii=False,default=str)
