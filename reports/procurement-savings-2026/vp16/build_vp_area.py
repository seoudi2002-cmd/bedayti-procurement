import docx,json,re,openpyxl,collections
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
OUT='/mnt/project-files/تقرير-مجهودات-المشتريات-2026/طلبات نائب الرئيس - كاملة/بيانات طلبات نائب الرئيس - مستخرجة (حتى سبتمبر 2026).xlsx'
def norm(s):
  s=re.sub(r'\(.*?\)','',str(s))
  for a,b in [('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),('ـ',''),(' ','')]: s=s.replace(a,b)
  s=s.replace('فرع','').replace('ال','').replace('الزقاريق','الزقازيق')
  return s.strip()
def num(x):
  x=str(x).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')); m=re.search(r'[\d.]+',x.replace(',',''))
  return float(m.group()) if m else None
t=docx.Document('/tmp/docx/a.docx').tables[0]
A=[]
for r in t.rows[1:]:
  c=[x.text.strip() for x in r.cells]
  A.append(dict(gov=c[1],br=c[2],addr=c[3],area=num(c[4]),emp=num(c[5])))
wb=openpyxl.load_workbook(OUT)
# branch cost from sheet 5
ws5=wb['5 تكلفة كل فرع']; cost={}
for r in ws5.iter_rows(min_row=4,values_only=True):
  if r[1]: cost[norm(r[1])]=(r[7],r[3])
rents=[x for x in json.load(open('rents.json')) if x['gov']!='المركز الرئيسي']
ak={norm(a['br']) for a in A}
missing=[x['branch'].strip() for x in rents if norm(x['branch'].split('(')[0]) not in ak and x['paid_total']>0]
rows=[]
for a in A:
  k=norm(a['br']); c=cost.get(k)
  if not c:
    cand=[v for kk,v in cost.items() if kk and (kk in k or k in kk)]; c=cand[0] if cand else None
  tot,mo=(c if c else (None,None))
  pm=(tot/mo) if tot and mo else None
  rows.append([a['gov'],a['br'],a['addr'],a['area'],a['emp'],(a['area']/a['emp']) if a['area'] and a['emp'] else None,pm,(pm/a['emp']) if pm and a['emp'] else None,(pm/a['area']) if pm and a['area'] else None])
rows+= [['الأقصر','منشأة العماري','بيانات المساحة والموظفين لم تُدرج بعد (فرع جديد 2026)',None,None,None,None,None,None],['الأقصر','العديسات','بيانات المساحة والموظفين لم تُدرج بعد (فرع جديد 2026)',None,None,None,None,None,None]]
ta=sum(r[3] or 0 for r in rows); te=sum(r[4] or 0 for r in rows); matched=sum(1 for r in rows if r[6])
if '18 المساحات والموظفين' in wb.sheetnames: del wb['18 المساحات والموظفين']
ws=wb.create_sheet('18 المساحات والموظفين'); ws.sheet_view.rightToLeft=True
ws['A1']='مساحات الفروع وعدد الموظفين وتكلفة الموظف والمتر (طلبات 7 و8 و13 و16)'; ws['A1'].font=Font(bold=True,size=14,color='1F3A5F')
ws['A2']=f"{len(rows)} فرع (منها فرعان جديدان في الأقصر 2026 بدون بيانات مساحة بعد) · إجمالي المساحة {ta:,.0f} م² · {te:,.0f} موظف (ديسمبر 2025) · متوسط {ta/te:,.1f} م² للموظف. التكلفة الشهرية = إيجار + مصروفات قابلة للتحكم (يناير–سبتمبر 2026، شيت 5) لـ{matched} فرع مطابق. المصدر: بيان المساحات وعدد الموظفين (المعتمد لتقرير البصمة الكربونية 2025)."
ws['A2'].alignment=Alignment(wrap_text=True,vertical='top'); ws.merge_cells('A2:I2'); ws.row_dimensions[2].height=48
H=['المحافظة','الفرع','العنوان','المساحة م²','عدد الموظفين','م² للموظف','التكلفة الشهرية','تكلفة الموظف شهريًا','تكلفة المتر شهريًا']
for j,h in enumerate(H,1):
  c=ws.cell(3,j,h); c.fill=PatternFill('solid',fgColor='1F3A5F'); c.font=Font(bold=True,color='FFFFFF'); c.alignment=Alignment(horizontal='center',wrap_text=True)
for i,r in enumerate(rows,4):
  for j,v in enumerate(r,1):
    c=ws.cell(i,j,v)
    if isinstance(v,float): c.number_format='#,##0.0' if j==6 else '#,##0'
for j,w in enumerate([12,16,46,11,11,10,14,14,13],1): ws.column_dimensions[get_column_letter(j)].width=w
ws.freeze_panes='A4'
wb._sheets.sort(key=lambda w:int(w.title.split()[0])); wb.save(OUT)
print(len(rows),ta,te,matched); print('unmatched cost:',[r[1] for r in rows if not r[6]]); print('missing from decl:',missing)
pe=[r[7] for r in rows if r[7]]; pa=[r[8] for r in rows if r[8]]
print('avg cost/emp',sum(r[6] for r in rows if r[7])/sum(r[4] for r in rows if r[7]), 'cost/m2',sum(r[6] for r in rows if r[8])/sum(r[3] for r in rows if r[8]))
