import openpyxl,datetime
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
OUT='/mnt/project-files/تقرير-مجهودات-المشتريات-2026/طلبات نائب الرئيس - كاملة/بيانات طلبات نائب الرئيس - مستخرجة (حتى سبتمبر 2026).xlsx'
wb=openpyxl.load_workbook(OUT)
if '17 عقود تقنية المعلومات' in wb.sheetnames: del wb['17 عقود تقنية المعلومات']
D=datetime.date
R=[['مايكرو','Sophos Bedayti – WAF','حماية الشبكة الرئيسية وتطبيقات ومواقع الشركة','نيكست دايمنشن','جاري الإصدار',69950.0,None,D(2026,11,27),'جاري التجديد'],
['مايكرو','Kaspersky Endpoint Security','حماية الأجهزة – 1000 مستخدم','نيكست دايمنشن','4/2026',887000.0,None,D(2027,1,12),'مجدد — يُطرح مبكرًا على أكثر من مورد'],
['مايكرو','Sophos DR – XGS 2300','جدار ناري لموقع الطوارئ','نيكست دايمنشن','10/2026',269570.0,None,D(2027,2,1),'مجدد'],
['مايكرو','Veeam Data Platform','النسخ الاحتياطي للسيرفرات والبيانات','سوفت تريند','59/2026',117876.0,None,D(2027,9,14),'مجدد'],
['مايكرو','استضافة الموقع الإلكتروني','www.bedayti.com','Winter 26','48/2026',69375.0,None,D(2027,7,1),'مجدد'],
['مايكرو','Cloud Software','50 جهاز – 8000 مستخدم','نيكست دايمنشن','8/2026',37750.0,None,None,'مجدد'],
['مايكرو','VMware vSphere / vCenter','بيئة تشغيل السيرفرات – 96 Cores','كمبيو إيرا','24/2026',None,11301.0,None,'مجدد'],
['مايكرو','مراجعة الأمن السيبراني واختبارات الاختراق','متطلبات الهيئة العامة للرقابة المالية','ديجيتال ديفنس جروب','45/2026',None,10944.0,None,'منفذ']]
eg=sum(r[5] or 0 for r in R); usd=sum(r[6] or 0 for r in R)
ws=wb.create_sheet('17 عقود تقنية المعلومات'); ws.sheet_view.rightToLeft=True
ws['A1']='موقف عقود البنية التحتية وتقنية المعلومات والأمن السيبراني (طلبات 5 و11)'; ws['A1'].font=Font(bold=True,size=14,color='1F3A5F')
ws['A2']=f"موقف 17 نوفمبر 2026 · الإجمالي: {eg:,.0f} جنيه + {usd:,.0f} دولار (8 بنود) · أقرب التجديدات: Kaspersky 12/01/2027 (887,000 — أكبر بند ويُطرح مبكرًا على أكثر من مورد)، Sophos DR 01/02/2027. Veeam بقيمة أمر الشراء 117,876. التنبيه قبل الانتهاء بـ60 يومًا."
ws['A2'].alignment=Alignment(wrap_text=True,vertical='top'); ws.merge_cells('A2:I2'); ws.row_dimensions[2].height=50
H=['الشركة','البند','الوصف','المورد','أمر الشراء / تاريخ التوريد','التكلفة (جنيه)','التكلفة (دولار)','التجديد القادم','الموقف']
for j,h in enumerate(H,1):
  c=ws.cell(3,j,h); c.fill=PatternFill('solid',fgColor='1F3A5F'); c.font=Font(bold=True,color='FFFFFF'); c.alignment=Alignment(horizontal='center',wrap_text=True)
for i,r in enumerate(R,4):
  for j,v in enumerate(r,1):
    c=ws.cell(i,j,v)
    if isinstance(v,float): c.number_format='#,##0'
    if isinstance(v,D): c.number_format='dd/mm/yyyy'
for j,w in enumerate([13,30,36,18,16,13,12,13,30],1): ws.column_dimensions[get_column_letter(j)].width=w
ws.freeze_panes='A4'
wb._sheets.sort(key=lambda w:int(w.title.split()[0])); wb.save(OUT); print(eg,usd)
