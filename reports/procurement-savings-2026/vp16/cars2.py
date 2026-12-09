import openpyxl, json
wd=openpyxl.load_workbook('cars_2026.xlsx',data_only=True)
MON=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
ws=wd['الإجمالي السنوي 2026']
mon=[]
for r in ws.iter_rows(values_only=True):
    if r and any(v in ('يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر') for v in r[:3]):
        x=[v for v in r if v is not None]
        if len(x)>=7 and isinstance(x[1],(int,float)): mon.append(dict(m=x[0],maint=x[1],fuel=x[2],tot=x[3],lit=x[5],km=x[6]))
assert len(mon)==12, len(mon)
ta=wd['تحليل السيارات']; cars=[]
for r in ta.iter_rows(min_row=5,max_row=20,values_only=True):
    x=[v for v in r if v is not None]
    if x and isinstance(x[0],int): cars.append(dict(p=x[1].strip(),m=x[2].strip(),maint=x[3],lic=x[4],fine=x[5],daily=x[6],fuel=x[7],tot=x[8],sh=x[9],pm=x[11],fkm=x[12]))
cm={}
for r in ta.iter_rows(min_row=18,max_row=45,values_only=True):
    x=[v for v in r if v is not None]
    if x and isinstance(x[0],int) and len(x)>=15: cm[x[1].strip()]=x[3:15]
for c in cars: c['mon']=cm.get(c['p'])
us=wd['مستخدمو السيارات']; role={}
for r in us.iter_rows(min_row=4,max_row=20,values_only=True):
    x=list(r)
    vals=[v for v in x if v is not None]
    if vals and isinstance(vals[0],int):
        p=str(vals[1]).strip(); u=str(vals[5])
        role[p]=u.split('/')[0].strip()
for c in cars: c['role']=role.get(c['p'],'—')
grp=[]
for r in us.iter_rows(min_row=18,max_row=30,values_only=True):
    x=[v for v in r if v is not None]
    if len(x)==4 and isinstance(x[1],int): grp.append(dict(k=x[0],n=x[1],v=x[2],sh=x[3]))
bk=wd['البنود الكبرى']; big=[]
for r in bk.iter_rows(min_row=4,max_row=40,values_only=True):
    x=[v for v in r if v is not None]
    if x and isinstance(x[0],int): big.append(dict(mo=x[1],p=x[2],m=x[3],k=x[4],v=x[5]))
d=wd['لوحة القيادة التنفيذية']
T=sum(m['tot'] for m in mon); T11=sum(m['tot'] for m in mon[:11])
q=lambda a,b,k='tot': sum(m[k] for m in mon[a:b])/(b-a)
K=dict(total=T,total11=T11,maint=sum(m['maint'] for m in mon),fuel=sum(m['fuel'] for m in mon),lit=sum(m['lit'] for m in mon),km=sum(m['km'] for m in mon),
  noacc=d['B7'].value,noacc_maint=d['D7'].value,audi_cut=d['H7'].value,ins=d['K36'].value,
  q1=q(0,3),q2=q(3,6),q3=q(6,9),q4=q(9,11),q1m=q(0,3,'maint'),q4m=q(9,11,'maint'),q1f=q(0,3,'fuel'),q4f=q(9,11,'fuel'),
  fines=sum(c['fine'] for c in cars),lic=sum(c['lic'] for c in cars),daily=sum(c['daily'] for c in cars),maintcat=sum(c['maint'] for c in cars),
  big_n=len(big),big_v=sum(b['v'] for b in big))
K['p_jan']=mon[0]['fuel']/mon[0]['lit']; K['p_now']=mon[11]['fuel']/mon[11]['lit']
# insurance/accidents
for r in wd['لوحة القيادة التنفيذية'].iter_rows(min_row=60,max_row=80):
    for c in r:
        pass
K['acc']=d['F72'].value; K['acc_ins']=d['H72'].value
json.dump(dict(mon=mon,cars=cars,grp=grp,big=big,K=K),open('/home/user/rep/reports/procurement-savings-2026/cars.json','w'),ensure_ascii=False,default=str)
print(json.dumps(K,ensure_ascii=False,default=str,indent=0)); print([ (c['p'],c['role']) for c in cars]); print(grp)
D=json.load(open('/home/user/rep/reports/procurement-savings-2026/cars.json'))
FIX={'—':'بيعت (آخر تشغيل يوليو 2026)','الشركة':'خدمة عامة','خدمه عامه واعضاء مجلس الادارة':'خدمة عامة وأعضاء مجلس الإدارة','نائب الرئيس التنفيذى':'نائب الرئيس التنفيذي'}
for c in D['cars']: c['role']=FIX.get(c['role'],c['role'])
json.dump(D,open('/home/user/rep/reports/procurement-savings-2026/cars.json','w'),ensure_ascii=False,default=str)
print([(c['p'],c['role'],bool(c['mon']),round(sum(c['mon'] or [0]))-round(c['tot'])) for c in D['cars']])
