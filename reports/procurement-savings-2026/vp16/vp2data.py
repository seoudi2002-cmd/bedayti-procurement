import openpyxl,json,collections,datetime
WB='/mnt/project-files/تقرير-مجهودات-المشتريات-2026/طلبات نائب الرئيس - كاملة/بيانات طلبات نائب الرئيس - مستخرجة (حتى سبتمبر 2026).xlsx'
wb=openpyxl.load_workbook(WB,read_only=True,data_only=True)
def rows(n,mn=4): return [r for r in wb[n].iter_rows(min_row=mn,values_only=True) if r[0] is not None]
C=json.load(open('branches_clean.json')); B=C['B']
R=json.load(open('rents.json')); HQ=[x for x in R if x['gov']=='المركز الرئيسي']
D={}
D['branches']=B; D['avg_pm']=C['avg']
D['hq_leases']=[dict(k=x['branch'],start=x['start'],end=x['end'],rent_m=x['rent_current'],p9=x['paid_total'],p11=x['paid_11']) for x in HQ]
D['ren']=[dict(end=str(r[0])[:10],gov=r[1],k=r[2],rent=r[3],st=r[4],notice=str(r[5])[:10]) for r in rows('3 جدول تجديد الإيجارات')]
r13=rows('13 الإيجارات 2025 مقابل 2026'); D['r2526']=dict(n=len(r13),a=sum(r[2] for r in r13),b=sum(r[3] for r in r13),top=[dict(k=r[1],gov=r[0],a=r[2],b=r[3],p=r[5]) for r in r13[:8]])
op=rows('4 المصروفات التشغيلية'); D['opex_total']=sum(r[3] for r in op)
ctl=[dict(k=r[0],v=r[3]) for r in op if r[2]=='قابل للتحكم']
for c in ctl:
  if c['k'].startswith('المرافق'): c['v']=1973798.25
D['ctl']=sorted(ctl,key=lambda x:-x['v']); D['ctl_total']=sum(c['v'] for c in ctl)
m7=rows('7 طلبات الصيانة'); g=collections.defaultdict(lambda:[0,0.0])
for r in m7: g[r[1]][0]+=1; g[r[1]][1]+=r[4] or 0
D['maint_types']=[dict(k=k,n=v[0],v=v[1]) for k,v in g.items()]
mb=collections.Counter((r[0].month if hasattr(r[0],'month') else 0) for r in m7); D['maint_month']=dict(mb)
l12=rows('12 سجل صيانة الأجهزة'); D['dev']=dict(n=len(l12),fixed=sum(1 for r in l12 if r[5]=='تم الإصلاح'),paid=77463,status=dict(collections.Counter(r[5] for r in l12)),faults=collections.Counter(str(r[4]).upper() for r in l12).most_common(6))
u=rows('11 المرافق من دفاتر المالية'); D['util']=dict(total=1973798.25,hq=308621.25,br=1665176.0)
it=rows('17 عقود تقنية المعلومات'); D['it']=[dict(k=r[1],d=r[2],sup=r[3],po=r[4],egp=r[5],usd=r[6],ren=str(r[7])[:10] if r[7] else '',st=r[8]) for r in it]
ar=rows('9 الشحن حسب المحافظة'); D['ship']=[dict(k=r[0],n=r[1],v=r[2]) for r in ar[:10]]
json.dump(D,open('/home/user/rep/reports/procurement-savings-2026/vp2.json','w'),ensure_ascii=False,default=str)
print(D['opex_total'],D['ctl_total'],D['maint_types'],D['dev']['n'],D['dev']['fixed'],len(D['ren']),D['r2526']['n'])
