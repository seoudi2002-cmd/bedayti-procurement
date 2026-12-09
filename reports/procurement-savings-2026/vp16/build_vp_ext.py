import json,re,collections,datetime,openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
OUT='/mnt/project-files/تقرير-مجهودات-المشتريات-2026/طلبات نائب الرئيس - كاملة/بيانات طلبات نائب الرئيس - مستخرجة (حتى سبتمبر 2026).xlsx'
wb=openpyxl.load_workbook(OUT)
ref=wb.worksheets[0]
HF=PatternFill('solid',fgColor='1F3A5F'); WF=Font(bold=True,color='FFFFFF')
def sheet(name,title,note,hdr,rows,widths):
  ws=wb.create_sheet(name); ws.sheet_view.rightToLeft=True
  ws['A1']=title; ws['A1'].font=Font(bold=True,size=14,color='1F3A5F')
  ws['A2']=note; ws['A2'].alignment=Alignment(wrap_text=True,vertical='top'); ws.merge_cells(start_row=2,start_column=1,end_row=2,end_column=len(hdr)); ws.row_dimensions[2].height=48
  for j,h in enumerate(hdr,1):
    c=ws.cell(3,j,h); c.fill=HF; c.font=WF; c.alignment=Alignment(horizontal='center',wrap_text=True)
  for i,r in enumerate(rows,4):
    for j,v in enumerate(r,1):
      c=ws.cell(i,j,v)
      if isinstance(v,float): c.number_format='#,##0'
  for j,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(j)].width=w
  ws.freeze_panes='A4'; return ws
SRC='المصدر: '
# 11 utilities from finance GL
ew=openpyxl.load_workbook('/mnt/user-data/uploads/Downloads/Electricity_Utilities_HO_Branches_Sep2026.xlsx',data_only=True)['تفصيل الفروع']
rows=[]
for r in ew.iter_rows(min_row=2,values_only=True):
  if r[0] and isinstance(r[5],(int,float)): rows.append([str(r[0]),r[1],r[2],float(r[3] or 0),float(r[4] or 0),float(r[5])])
rows.sort(key=lambda x:-x[5]); ho=sum(x[5] for x in rows if x[2]=='مركز رئيسي'); bt=sum(x[5] for x in rows if x[2]!='مركز رئيسي'); nb=sum(1 for x in rows if x[2]!='مركز رئيسي')
sheet('11 المرافق من دفاتر المالية','تكلفة الكهرباء والمرافق من دفاتر الإدارة المالية (طلب 3 — الرقم المعتمد)',f"يناير–سبتمبر 2026 · الإجمالي {ho+bt:,.0f} جنيه = المركز الرئيسي {ho:,.0f} + الفروع {bt:,.0f} ({nb} فرع، متوسط الفرع شهريًا ≈ {bt/nb/9:,.0f} جنيه). الإنترنت والتليفون في بند الاتصالات وليست ضمن هذا الرقم. "+SRC+"ميزان المراجعة سبتمبر 2026 (بند Utilities Exp).",['كود','الجهة','النوع','كهرباء مسجلة بالاسم','مرافق عبر العهدة المستديمة','الإجمالي'],rows,[8,26,10,16,18,14])
# 12 maintenance log
ml=json.load(open('maint_log.json')); ST={'Fixed':'تم الإصلاح','Returned / Waiting Spare Parts':'بانتظار قطع غيار','Returned':'مرتجع','Waiting':'قيد الفحص'}
rows=[[datetime.date.fromisoformat(m['date']),m['brand'],m['item'],m['serial'],m['issue'],ST.get(m['state'],m['state'])] for m in ml]; rows.sort(key=lambda x:x[0])
fx=sum(1 for m in ml if m['state']=='Fixed')
sheet('12 سجل صيانة الأجهزة','سجل أعمال صيانة أجهزة الحاسب يناير–يونيو 2026 (طلب 10)',f"{len(ml)} جهاز استُلم للصيانة · {fx} أُعيد للخدمة = {fx/len(ml):.0%} نسبة استعادة · المدفوع خلال النصف الأول 77,463 جنيه (متوسط ≈ {77463/fx:,.0f} جنيه للجهاز المُصلح). التاريخ = تاريخ استلام الجهاز للصيانة؛ زمن الإصلاح يبدأ تسجيله من 2027 كمؤشر (مقترح). "+SRC+"لوحة متابعة صيانة الأصول التقنية H1 2026.",['تاريخ الاستلام','الماركة','الموديل','الرقم التسلسلي','العطل','الحالة'],rows,[13,10,22,18,34,16])
# 13 rent 2025 vs 2026
import importlib.util,sys
r25={}
for r in json.load(open('rents.json')):
  if r.get('y25'): r25[r['branch']]=(r['branch'],r['y25'][0]+sum(r['y25'][2:10]))
rows=[];m25=m26=0
for r in json.load(open('rents.json')):
  if r['gov']=='المركز الرئيسي': continue
  a=r25.get(r['branch'])
  if a and a[1]>0 and r['paid_total']>0 and str(r.get('start') or '9999')<'2024-07-01':
    rows.append([r['gov'],r['branch'].strip(),float(a[1]),float(r['paid_total']),float(r['paid_total']-a[1]),(r['paid_total']-a[1])/a[1]]); m25+=a[1]; m26+=r['paid_total']
rows.sort(key=lambda x:-x[5])
ws=sheet('13 الإيجارات 2025 مقابل 2026','مقارنة الإيجارات المسددة 2025 مقابل 2026 لنفس الفروع (طلبات 1 و6 و12)',f"يناير–سبتمبر لنفس {len(rows)} فرع قائم قبل 2025 (تُستبعد الفروع الجديدة لأن 2025 يتضمن مقدمات التعاقد): 2025 = {m25:,.0f} · 2026 = {m26:,.0f} · الزيادة {m26-m25:,.0f} جنيه ({(m26-m25)/m25:.1%}) وهي زيادات تعاقدية سنوية. "+SRC+"بيان سداد الإيجارات 2026–2027 (أعمدة 2025 و2026، محدث 27/11/2026).",['المحافظة','الفرع','يناير–سبتمبر 2025','يناير–سبتمبر 2026','الفرق','نسبة الزيادة'],rows,[13,22,15,15,12,11])
for row in ws.iter_rows(min_row=4,min_col=6,max_col=6):
  for c in row: c.number_format='0.0%'
# 14 standard new branch kit
kw=openpyxl.load_workbook('/mnt/user-data/uploads/Desktop/الفروع الجديدة/تكلفة الفروع.xlsx',data_only=True).active
hdr=[c.value for c in kw[3]]; nbr=hdr[3:33]
rows=[]
for r in kw.iter_rows(min_row=4,values_only=True):
  if isinstance(r[0],(int,float)) and r[1]:
    vals=[v for v in r[3:3+len(nbr)] if isinstance(v,(int,float))]
    if vals: rows.append([str(r[1]).strip(),str(r[2] or '').strip(),float(sum(vals)/len(vals)),len(vals),float(sum(vals))])
per=sum(x[2] for x in rows)
sheet('14 تكلفة الفرع الجديد النمطية','التكلفة النمطية لتجهيز فرع جديد حسب البند (طلب 8)',f"متوسط تكلفة تجهيز الفرع الواحد ≈ {per:,.0f} جنيه على {len(nbr)} فرع جديد (دفعة 2025). تُستخدم كأساس لميزانية أي فرع جديد في 2027. "+SRC+"بيان تكلفة الفروع الفعلي (الفروع الجديدة).",['البند','الوصف','متوسط التكلفة للفرع','عدد الفروع','الإجمالي'],rows,[18,60,16,10,14])
# 15 HQ custody
hw=openpyxl.load_workbook('/mnt/user-data/uploads/1d0d2ec2-__________________________.xlsx',data_only=True)
MO=['يناير','فبراير','مارس','ابريل','مايو','يونيو','يوليو','اغسطس','سبتمبر','اكتوبر','نوفمبر']
acc=collections.defaultdict(lambda:[0.0]*11)
for i,ws in enumerate([w for w in hw.worksheets if w.title.strip() not in ('مجمع','Total')][:11]):
  hdr=[c.value for c in ws[1]]
  if ws.title.strip().endswith('يناير'):
    for r in ws.iter_rows(min_row=2,values_only=True):
      if r[0] and not re.search('total|اجمالي|إجمالي',str(r[0]),re.I) and isinstance(r[5],(int,float)): acc[str(r[0]).strip()][i]+=r[5]
    continue
  for r in ws.iter_rows(min_row=2,values_only=True):
    if not r[0] or re.search('total|اجمالي|إجمالي',str(r[0]),re.I): continue
    for j,h in enumerate(hdr[1:-1],1):
      if h and isinstance(r[j],(int,float)) and str(h)!='(blank)': acc[str(h).strip().replace('fuel & vehicles','Fuel & Vehicles Exp')][i]+=r[j]
AR={'Project Under Construction':'مشروعات تحت التنفيذ','Advertising Exp':'دعاية وإعلان','Bussiness Entertainment':'ضيافة أعمال','Catring & Cleaning Exp':'بوفيه ونظافة','Commissions':'إكراميات وعمولات','Communication Exp':'اتصالات','Fuel & Vehicles Exp':'وقود وسيارات','Infrastructure':'بنية تحتية','Governmental Fees':'رسوم حكومية','IT Exp':'نظم المعلومات','Meals Exp':'وجبات','Office Exp':'مصروفات مكتب','Printing Exp':'طباعة','Stationary Exp':'أدوات مكتبية','Training & Hosting Exp':'تدريب واستضافة','Hosting & Training Exp':'تدريب واستضافة','Transportation & Carriage Exp':'انتقالات ونقل','Utilities Exp':'مرافق','Machinary & Equipment':'آلات ومعدات','Employee Short Term Rec.':'سلف عاملين قصيرة'}
m2=collections.defaultdict(lambda:[0.0]*11)
for k,v in acc.items():
  a=AR.get(k,k)
  for i in range(11): m2[a][i]+=v[i]
rows=[[k]+[float(x) for x in v]+[float(sum(v))] for k,v in m2.items() if sum(v)]
rows.sort(key=lambda x:-x[-1]); colt=[sum(r[i+1] for r in rows) for i in range(11)]; ht=sum(colt)
rows.append(['الإجمالي']+[float(x) for x in colt]+[float(ht)])
sheet('15 عهد المركز الرئيسي','مصروفات العهدة المستديمة للمركز الرئيسي حسب البند والشهر (داعم لطلبات 2 و7)',f"يناير–نوفمبر 2026 · الإجمالي {ht:,.0f} جنيه · متوسط شهري ≈ {ht/11:,.0f}. الأعلى: "+' · '.join(f"{r[0]} {r[-1]:,.0f}" for r in rows[:3])+". "+SRC+"تحليلي المركز الرئيسي مجمع (من تفاصيل الأشهر).",['البند']+MO+['الإجمالي'],rows,[18]+[11]*11+[13])
print('HQ monthly',[round(x) for x in colt],round(ht))
# 16 temp advances
tw=openpyxl.load_workbook('/mnt/user-data/uploads/564f632c-___________________2026.xlsx',data_only=True).active
cat=collections.defaultdict(lambda:[0,0.0]); det=[]
for r in tw.iter_rows(min_row=2,values_only=True):
  if isinstance(r[5],(int,float)):
    k=str(r[7] or 'أخرى').strip(); k='أخرى' if k in ('0','None') else k
    cat[k][0]+=1; cat[k][1]+=r[5]
rows=sorted([[k,v[0],float(v[1])] for k,v in cat.items()],key=lambda x:-x[2]); tt=sum(x[2] for x in rows)
for x in rows: x.append(x[2]/tt)
ws=sheet('16 العهد المؤقتة','العهد المؤقتة 2026 حسب الغرض (داعم لطلبات 3 و4 و7)',f"يناير–أبريل 2026 · {sum(x[1] for x in rows)} عهدة بإجمالي {tt:,.0f} جنيه. تُسوّى لاحقًا على بنود المصروفات الفعلية في دفاتر المالية (لا تُجمع مع الأرقام الأخرى). "+SRC+"بيان العهد المؤقتة لسنة 2026.",['الغرض','عدد العهد','القيمة','الحصة'],rows,[22,10,14,10])
for row in ws.iter_rows(min_row=4,min_col=4,max_col=4):
  for c in row: c.number_format='0.0%'
wb._sheets.sort(key=lambda w:int(w.title.split()[0])); wb.save(OUT)
print('util GL',round(ho),round(bt),nb,'| maint',len(ml),fx,'| rent',round(m25),round(m26),'| kit',round(per),len(nbr),'| temp',round(tt))
