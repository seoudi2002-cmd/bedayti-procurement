import openpyxl,json,re,glob,collections
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
exec(open('budget_map.py').read())
OUT='/mnt/project-files/تقرير-مجهودات-المشتريات-2026/طلبات نائب الرئيس - كاملة/بيانات طلبات نائب الرئيس - مستخرجة (حتى سبتمبر 2026).xlsx'
SRC='المصدر: '
def sheet(wb,name,title,note,H,rows,widths,fmt=None):
  if name in wb.sheetnames: del wb[name]
  ws=wb.create_sheet(name); ws.sheet_view.rightToLeft=True
  ws['A1']=title; ws['A1'].font=Font(bold=True,size=14,color='1F3A5F')
  ws['A2']=note; ws['A2'].alignment=Alignment(wrap_text=True,vertical='top'); ws.merge_cells(start_row=2,start_column=1,end_row=2,end_column=len(H)); ws.row_dimensions[2].height=60
  for j,h in enumerate(H,1):
    c=ws.cell(3,j,h); c.fill=PatternFill('solid',fgColor='1F3A5F'); c.font=Font(bold=True,color='FFFFFF'); c.alignment=Alignment(horizontal='center',wrap_text=True)
  for i,r in enumerate(rows,4):
    bold=isinstance(r[0],str) and r[0].startswith('■')
    for j,v in enumerate(r,1):
      c=ws.cell(i,j,v)
      if isinstance(v,float): c.number_format=(fmt or {}).get(j,'#,##0')
      if bold: c.font=Font(bold=True); c.fill=PatternFill('solid',fgColor='E8EEF5')
  for j,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(j)].width=w
  ws.freeze_panes='A4'; return ws
AR_ACC={'Advertising Exp':'الدعاية والإعلان','New Year Advertisement':'إعلانات رأس السنة','Brochures':'مطبوعات وبروشورات','Banners':'بانرات','Printing Logos':'طباعة شعارات','Bussiness Entertainment':'المناسبات والضيافة','Mawled El Nabawy Sweets':'حلوى المولد النبوي','Eid El Fiter Cakes':'كعك عيد الفطر','Ramadan ( Branches Party )':'إفطار رمضان (الفروع)',"Mother's Day Gifts":'هدايا عيد الأم','Eid El Adha':'عيد الأضحى','Catring & Cleaning Exp':'البوفيه والنظافة','Catring Exp':'بوفيه وضيافة','Cleaning Exp':'نظافة','Drinks Machine Exp':'ماكينات المشروبات','Commissions':'إكراميات وخدمات','Office Security fare':'حراسة المقر','elevator Share':'حصة المصعد','Garbage collection exp.':'جمع القمامة','garbage  collection exp':'جمع القمامة','Communication Exp':'الاتصالات','Internet Exp':'إنترنت','Telephone Exp':'تليفون','Fuel & Vehicles Exp':'الوقود والسيارات','Fuel':'وقود','Vehicles License':'تراخيص سيارات','Vehicles Maintenance':'صيانة سيارات','Vehicles Wash':'غسيل سيارات','Parking':'جراج','Lubricant':'زيوت','Training & Hosting Exp':'التدريب والإقامة','Trainer fare':'أتعاب مدربين','Tranrer Fare':'أتعاب مدربين','Hotel Exp':'إقامة فندقية','Training Room rent':'إيجار قاعات تدريب','Infrastructure':'البنية التحتية','Meals Exp':'الوجبات','Office Exp':'مصروفات المكاتب','Office Maintenance':'صيانة المكاتب','Other Office Exp':'مصروفات مكتب أخرى','Public Relations':'العلاقات العامة','New Year Gifts':'هدايا رأس السنة','Bussiness Commissions Needs':'احتياجات العلاقات العامة','Rent':'الإيجارات','Safety Exp':'الأمن والسلامة','Fire Extinguishers':'طفايات حريق','Guidance signs':'لافتات إرشادية','Other Safty Exp':'سلامة أخرى','Stationary Exp':'الأدوات المكتبية','Training Stationary Exp':'أدوات مكتبية للتدريب','Regular Stationary Exp':'أدوات مكتبية دورية','Transportation & Carriage Exp':'الانتقالات والشحن','Transportation':'انتقالات','Carriage(aramex)':'الشحن (أرامكس)','Road Fees':'رسوم طرق','Uniform':'الزي الموحد','Drivers':'سائقون','Cleaning Worker':'عمال نظافة','Buffet Worker':'عمال بوفيه','Office Boyes':'عمال خدمات','Utilities Exp':'المرافق','Water':'مياه','Electrisity':'كهرباء','other Utilities':'مرافق أخرى'}
GROUPS={'Advertising Exp','Bussiness Entertainment','Catring & Cleaning Exp','Commissions','Communication Exp','Fuel & Vehicles Exp','Training & Hosting Exp','Infrastructure','Meals Exp','Office Exp','Public Relations','Rent','Safety Exp','Stationary Exp','Transportation & Carriage Exp','Uniform','Utilities Exp'}
def read(ws):
  out=[];prev=None
  for r in ws.iter_rows(min_row=4,values_only=True):
    d=str(r[0]).strip() if r[0] else None
    if not d or d.startswith('Grand'): 
      if d: out.append(('TOTAL',d,r[4] or 0,r[17] or 0))
      continue
    g=d in GROUPS and d!=prev
    out.append(('G' if g else 'I',d,float(r[4] or 0),float(r[17] or 0))); prev=d
  return out
wb=openpyxl.load_workbook('/mnt/user-data/uploads/1ca194b7-Administrative_Expenses_Form_new.xlsx',data_only=True)
ho=read(wb['Head Office']); tb=read(wb['Total Branches'])
rows=[]
T=[0,0,0,0]
for (k,d,a,b),(k2,d2,c,e) in zip(ho,tb):
  if k=='TOTAL': continue
  if k=='G': T=[T[0]+a,T[1]+b,T[2]+c,T[3]+e]
  if k=='I' and d in GROUPS and not(a or b or c or e): continue
  if k=='I' and not(a or b or c or e): continue
  lab=AR_ACC.get(d.strip(),d)
  rows.append([('■ ' if k=='G' else '   ')+lab,a,b,c,e,b+e])
rows.append(['■ الإجمالي',T[0],T[1],T[2],T[3],T[1]+T[3]])
g={r[0][2:]:r[5] for r in rows if r[0].startswith('■')}
top=sorted([(k,v) for k,v in g.items() if k!='الإجمالي'],key=lambda x:-x[1])[:4]
wbo=openpyxl.load_workbook(OUT)
sheet(wbo,'19 موازنة 2027 حسب البند','موازنة المصروفات الإدارية 2027 والتقديري أكتوبر–ديسمبر 2026 حسب البند (طلبات 6 و7 و12)',f"إجمالي موازنة 2027 = {T[1]+T[3]:,.0f} جنيه (المركز الرئيسي {T[1]:,.0f} + الفروع {T[3]:,.0f}) · التقديري أكتوبر–ديسمبر 2026 = {T[0]+T[2]:,.0f}. أكبر البنود: "+'، '.join(f"{k} {v:,.0f}" for k,v in top)+". "+"الإجمالي محسوب من مجموع البنود (صف الإجمالي في أوراق الفروع يكرر بند الاتصالات). "+SRC+"نموذج المصروفات الإدارية (موازنة 2027) للمركز الرئيسي وإجمالي الفروع.",['البند','المركز الرئيسي أكتوبر–ديسمبر 2026','المركز الرئيسي 2027','الفروع أكتوبر–ديسمبر 2026','الفروع 2027','إجمالي 2027'],rows,[30,16,16,16,16,16])
# per branch
R={x['branch'].replace('  ',' '):x for x in json.load(open('rents.json'))}
br=[]
for n in wb.sheetnames[1:-2]:
  ws=wb[n]; hc=ws.cell(2,6).value or 0
  d=read(ws); tot=[x for x in d if x[0]=='TOTAL']; rent=[x for x in d if x[1]=='Rent' and x[0]=='G']
  util=[x for x in d if x[1]=='Utilities Exp' and x[0]=='G']
  t3=sum(x[2] for x in d if x[0]=='G'); t27=sum(x[3] for x in d if x[0]=='G')
  ar=M[n]; rr=R.get(ar,{})
  br.append([rr.get('gov',''),ar,float(hc),float(t3),float(t27),float(rent[0][3]) if rent else 0.0,float(util[0][3]) if util else 0.0,(t27/12/hc) if hc else None])
br.sort(key=lambda x:-x[4]); s27=sum(x[4] for x in br); shc=sum(x[2] for x in br)
br.append(['■ الإجمالي',f"{len(br)} فرع",float(shc),sum(x[3] for x in br),s27,sum(x[5] for x in br),sum(x[6] for x in br),s27/12/shc])
sheet(wbo,'20 موازنة 2027 لكل فرع','موازنة 2027 لكل فرع (طلبات 6 و8 و13)',f"{len(br)-1} فرع · إجمالي موازنة الفروع 2027 = {s27:,.0f} جنيه · متوسط الفرع {s27/(len(br)-1):,.0f} سنويًا · متوسط {s27/12/shc:,.0f} جنيه للموظف شهريًا على {shc:,.0f} موظف في نموذج الموازنة. "+SRC+"نموذج المصروفات الإدارية (ورقة لكل فرع).",['المحافظة','الفرع','عدد الموظفين (الموازنة)','أكتوبر–ديسمبر 2026','موازنة 2027','منها الإيجار','منها المرافق','للموظف شهريًا'],br,[13,18,12,15,15,14,13,13])
# fixed assets
fa=openpyxl.load_workbook('/mnt/user-data/uploads/41d6ef2c-Bedayti_Fixed_Assets_Register_Sep_2026_Enhanced.xlsx',data_only=True)
S=[[v for v in r] for r in fa['Summary'].iter_rows(values_only=True)]
rows=[];sec=None
for r in S:
  a=r[0]
  if isinstance(a,str) and re.match(r'^(ثالثًا|رابعًا|خامسًا|سادسًا|سابعًا|ثامنًا)',a): sec=a; rows.append(['■ '+a,None,None,None,None,None,None,None]); continue
  if sec and isinstance(a,str) and isinstance(r[1],(int,float)):
    rows.append([a.replace('  ',' ')]+[float(v) if isinstance(v,(int,float)) else v for v in r[1:8]])
sheet(wbo,'21 الأصول الثابتة','سجل الأصول الثابتة حتى سبتمبر 2026 (طلبات 4 و10 و16)',"التكلفة الأصلية 102,522,098 · مجمع الإهلاك 45,759,989 · صافي القيمة الدفترية 56,762,109 · إهلاك العام الحالي 12,188,992 · 10,749 سجلًا = 12,379 وحدة، منها 1,217 وحدة مهلكة بالكامل (919 منها حاسبات وتقنية: أولوية إحلال 2027). المركز الرئيسي 43% من التكلفة والفروع 57%. "+SRC+"سجل الأصول الثابتة سبتمبر 2026 (مطابق لإجماليات الإدارة المالية).",['البيان','عدد السجلات','الوحدات','التكلفة الأصلية','مجمع الإهلاك','صافي القيمة','حصة من التكلفة','وحدات مهلكة بالكامل'],rows,[34,12,10,16,16,16,12,14],{7:'0.0%'})
L=[r for r in fa['By Location'].iter_rows(min_row=4,values_only=True) if r[0] and isinstance(r[4],(int,float))]
rows=[[r[0],r[2],r[3] if r[3]!='Branch' else 'فرع',float(r[4]),float(r[5]),float(r[6]),float(r[7])] for r in L]
sheet(wbo,'22 الأصول حسب الموقع','الأصول الثابتة حسب الموقع (طلب 16)',f"{len(rows)} موقعًا (المركز الرئيسي + الفروع). "+SRC+"سجل الأصول الثابتة سبتمبر 2026.",['الموقع','المحافظة','النوع','عدد السجلات','الوحدات','التكلفة الأصلية','صافي القيمة'],rows,[22,13,10,12,10,16,16])
# paper
pw=openpyxl.load_workbook(glob.glob('/mnt/user-data/uploads/ca268018-*.xlsx')[0],data_only=True).worksheets[0]
P=collections.defaultdict(lambda:[0,0,None,None])
for r in pw.iter_rows(min_row=3,values_only=True):
  if isinstance(r[0],(int,float)) and isinstance(r[1],(int,float)) and r[2]:
    k=str(r[2]).strip(); p=P[k]; p[0]+=r[1]; p[1]+=1
    if hasattr(r[3],'date'):
      d=r[3].date(); p[2]=min(p[2] or d,d); p[3]=max(p[3] or d,d)
rows=sorted([[k,float(v[0]),float(v[1]),v[2],v[3]] for k,v in P.items()],key=lambda x:-x[1]); tc=sum(r[1] for r in rows)
hq=sum(r[1] for r in rows if 'المركز' in r[0])
sheet(wbo,'23 توزيع ورق التصوير','توزيع ورق التصوير والطباعة (أمر شراء 35/2026) حسب الموقع (طلبات 4 و13)',f"{tc:,.0f} كرتونة موزعة على {len(rows)} موقعًا من 20/05/2026 · المركز الرئيسي {hq:,.0f} كرتونة ({hq/tc:.0%}) والفروع {tc-hq:,.0f}. "+SRC+"بيان توزيع ورق التصوير (استلام 900 كرتونة).",['الموقع','عدد الكراتين','مرات الصرف','أول صرف','آخر صرف'],rows,[30,12,11,12,12])

P=[['إنشاء أوامر الشراء',13,'5 و11','تلقي إشعار الاحتياج ← عروض أسعار ← مقارنة ← أمر شراء ← اعتماد رئيس القطاع المالي والإداري ← التنفيذ ← الاستلام بمحضر ← مراجعة الفاتورة ← الصرف','نسبة التوريد في الموعد = أوامر مستلمة بمحضر في التاريخ المتفق ÷ إجمالي الأوامر (مقترح من 2027)'],
['متابعة إشعارات الاحتياج',8,'5 و11','تلقي ← دراسة المواصفات ← تحرير الإشعار ← توقيع الإدارة الطالبة ← اعتماد الإدارة العليا ← التوريد للمخازن ← الفحص والاستلام ← الحفظ','زمن دورة الاحتياج من الإشعار حتى الاستلام (مقترح)'],
['سداد مطالبات الموردين',6,'5','استلام الفاتورة ← مراجعتها على أمر الشراء والعقد ← إرسالها للمالية ← إصدار الشيك ← اعتماد الإدارة العليا ← التسليم للمورد','زمن السداد من استلام الفاتورة (مقترح)'],
['صيانة المركز الرئيسي ومقرات الشركة',4,'4 و10','نموذج طلب صيانة (إبلاغ عن عطل) ← التواصل مع الفني ← اعتماد مدير الشئون الإدارية ← التسوية من السلفة','زمن الإصلاح من تاريخ البلاغ (مقترح من 2027، يُضاف تاريخ الإغلاق للنموذج)'],
['متابعة صيانة السيارات',7,'4','متابعة يومية (Check list) ← طلب صيانة ← اعتماد التكلفة ← اعتماد الإدارة العليا عند تجاوز الصلاحية ← مركز الصيانة ← استلام الفاتورة ← التسوية','تكلفة صيانة السيارة سنويًا (مقترح)'],
['تسليم واستلام احتياجات الفروع',7,'8 و13','تلقي الطلب بالبريد ← نموذج استلام ← التنسيق وموعد التسليم ← الشحن بسيارة الشركة أو مؤجرة ← استلام الفرع وتوقيعه ← اعتماد مدير الشئون الإدارية ← الحفظ','نسبة الطلبات المسلمة خلال المدة المحددة (مقترح)'],
['احتياجات الأدوات المكتبية',6,'13','استلام الطلب ← التقييم والتجهيز ← نموذج استلام ← استلام الفرع وفحصه ← اعتماد مدير الشئون الإدارية ← الحفظ','استهلاك الفرع من الأدوات المكتبية والورق للموظف (مقترح)'],
['إصدار عهد جديدة',7,'7','طلب مدير المحافظة ← نموذج صرف عهدة ← اعتماد مدير الشئون الإدارية والمدير العام ورئيس القطاع ← المالية ← الشيك أو التحويل ← الحفظ','—'],
['توفير سيارة مملوكة',4,'4','الطلب بالبريد ← تحديد السائق والسيارة ← أمر شغل (الكيلومترات والوقود) ← تسجيله في كارت تقرير السيارة الشهري','استهلاك الوقود لكل كيلومتر (مقترح)'],
['توفير سيارة مؤجرة',8,'4','الطلب بالبريد ← الاتصال بالشركة ← بيان السيارات الشهري ← تجميع ومراجعة البيانات ← استلام ومراجعة الفاتورة ← التوجيه بالصرف ← الحفظ','—'],
['العلاقات العامة (الحجوزات)',None,'—','الحجوزات الفندقية والسفر','—'],
['تنسيق دورات التدريب',None,'—','تجهيز القاعات والإقامة والمستلزمات','—']]
sheet(wbo,'24 دليل الإجراءات','دليل إجراءات عمل الشئون الإدارية والمشتريات وربطه بالطلبات ومؤشرات القياس',f"{len(P)} إجراء موثق في دليل الإجراءات المعتمد. الإجراءات تحدد الخطوات والاعتمادات، وتُضاف مؤشرات الزمن المقترحة من 2027 بإضافة تاريخ الاستلام/الإغلاق للنماذج القائمة. "+SRC+"دليل إجراءات عمل الشئون الإدارية والمشتريات.",['الإجراء','عدد الخطوات','رقم الطلب المرتبط','تسلسل الخطوات','مؤشر القياس'],P,[28,10,12,90,50])
wbo._sheets.sort(key=lambda w:int(w.title.split()[0])); wbo.save(OUT)
print('budget',T,'branches',len(br)-1,s27,shc,'paper',tc,len(rows),hq)
