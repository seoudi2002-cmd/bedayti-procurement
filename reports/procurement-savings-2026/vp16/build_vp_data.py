import json,re,collections,datetime,openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
D=json.load(open('opex.json')); C,K,M,L,U=D['C'],D['K'],D['M'],D['L'],D['U']
rents=json.load(open('rents.json')); br=json.load(open('branches.json'))
ar=json.load(open('aramex_origin.json'))
def norm(s):
  s=re.sub(r'\(.*?\)','',str(s)); s=re.sub(r'[\(\)\n]',' ',s)
  for a,b in [('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),('ـ',''),(' ','')]: s=s.replace(a,b)
  s=s.replace('فرع','').replace('ال','')
  return s.strip()
ALIAS={'الزقاريق':'الزقازيق','ديرب نجم':'ديرب نجم'}
def key(s):
  s=str(s)
  for a,b in ALIAS.items(): s=s.replace(a,b)
  return norm(s)
# ---- GL per cost center
OPS='التشغيل والإدارة'
kidx={k['key']:i for i,k in enumerate(K)}
cc=collections.defaultdict(lambda:collections.defaultdict(float))
for l in L: cc[l[1]][l[2]]+=l[5]
Umap={u['code']:u for u in U}
# rents by key
rk={}
for r in rents:
  if r['gov']=='المركز الرئيسي': continue
  rk[key(r['branch'])]=r
bk={key(b['branch']):b for b in br}
def find(d,name):
  k=key(name)
  if k in d: return d[k]
  for kk,v in d.items():
    if k and (k in kk or kk in k): return v
  return None
# maintenance + setup from finance receipts
wb0=openpyxl.load_workbook('/mnt/project-files/إدارة المشتريات (4).xlsx',data_only=True)
fr=[r for r in wb0['استلامات المالية'].iter_rows(min_row=2,values_only=True) if r[1]]
def brname(txt):
  m=re.search(r'(?:بفرع|لفرع|فرع)\s+([^\s/\(\)\-،,]+(?:\s+(?:السوق|حمادة|القمح|الزيات|البارود|صقر|قرقاس|سليم|العماري|نجم|حماد|حمادي))?)',str(txt))
  return m.group(1) if m else None
maint=[];setup=[]
for r in fr:
  cat=(r[7] or '').strip(); txt=str(r[6]); v=float(str(r[8] or 0).replace(',',''))
  if ('صيانة' in cat or re.search(r'صيانة|اصلاح|أصلاح|إصلاح|كالون|مفتاح',txt)) and not re.search(r'عدد \d+ خزينة|شراء',txt):
    kind='أجهزة حاسب' if 'تكنولوجيا' in cat or re.search(r'لابتوب|حاسب|Dell|Lenovo|ديل|لينوفو',txt) else ('خزائن' if re.search(r'خزين|كالون',txt) else 'مباني ومقرات')
    maint.append([r[2],kind,brname(txt) or ('المركز الرئيسي/الإدارات' if kind!='خزائن' else '—'),txt.replace('\n',' ')[:140],v])
  if re.search(r'جديد|تجهيز فرع|الفروع الجديدة|لعدد \d+ من الفروع',txt) and not re.search(r'صيانة',txt):
    setup.append([r[2],r[4],cat,txt.replace('\n',' ')[:160],v])
# ---- workbook
wb=openpyxl.Workbook(); wb.remove(wb.active)
H=Font(bold=True,color='FFFFFF'); HF=PatternFill('solid',fgColor='5B2C83'); T=Font(bold=True,size=13,color='5B2C83')
def sheet(name,title,note,hdr,rows,widths=None,num_from=None):
  ws=wb.create_sheet(name); ws.sheet_view.rightToLeft=True
  ws.append([title]); ws['A1'].font=T
  ws.append([note]); ws['A2'].font=Font(italic=True,color='6B6B6B')
  ws.append(hdr)
  for c in ws[3]: c.font=H; c.fill=HF; c.alignment=Alignment(horizontal='center',wrap_text=True)
  for r in rows: ws.append(r)
  for i in range(1,len(hdr)+1):
    ws.column_dimensions[get_column_letter(i)].width=(widths[i-1] if widths else 16)
  for row in ws.iter_rows(min_row=4):
    for c in row:
      if isinstance(c.value,float): c.number_format='#,##0'
      if isinstance(c.value,int) and abs(c.value)>999: c.number_format='#,##0'
  ws.freeze_panes='A4'
  return ws
SRC='المصدر: '
# 1 branch list
rows=[]
for b in br: rows.append([b['region'],b['branch'],b['address'],b['lat'],b['lng']])
gl_br=[c for c in C if c['type']=='br']
sheet('1 الفروع وانتشارها','قائمة الفروع وانتشارها الجغرافي (طلب 16)',f"{len(br)} فرع في نظام إدارة الفروع (أبريل 2026) · {len(gl_br)} مركز تكلفة فرع في دفاتر المالية حتى سبتمبر 2026 · {len(set(b['region'] for b in br))} محافظة. "+SRC+'نظام القيادة الذكي لإدارة الفروع + المالية',['المحافظة','الفرع','العنوان','خط العرض','خط الطول'],rows,[14,18,60,11,11])
g=collections.Counter(b['region'] for b in br)
ws=wb['1 الفروع وانتشارها']; ws['G3']='المحافظة'; ws['H3']='عدد الفروع'
for c in (ws['G3'],ws['H3']): c.font=H; c.fill=HF
for i,(k,v) in enumerate(g.most_common()): ws.cell(4+i,7,k); ws.cell(4+i,8,v)
ws.column_dimensions['G'].width=14
# 2 lease register
def lastpaid(p):
  for v in reversed(p):
    if v: return v
  return 0
rows=[]
for r in rents:
  cur=r['rent_current'] if isinstance(r['rent_current'],(int,float)) else lastpaid(r['paid'])
  rows.append([r['gov'],r['branch'].replace('\n',' '),r['start'] if r['start']!='None' else '',r['end'] if r['end']!='None' else '',r['insurance'] if isinstance(r['insurance'],(int,float)) else None,r['advance'] if isinstance(r['advance'],(int,float)) else None,float(cur or 0),float(r['paid_total']),float((cur or 0)*12)])
rows.sort(key=lambda x:(x[0]=='المركز الرئيسي',x[0],x[1]))
tp=sum(x[7] for x in rows)
sheet('2 سجل عقود الإيجار','سجل عقود الإيجار والإيجار لكل فرع (طلبات 1 و6)',f"{len(rows)} عقد ({len([x for x in rows if x[0]!='المركز الرئيسي'])} فرع + {len([x for x in rows if x[0]=='المركز الرئيسي'])} مقرات للمركز الرئيسي) · المسدد يناير–سبتمبر 2026 = {tp:,.0f} جنيه. "+f" · المسدد يناير–نوفمبر = {sum(r.get('paid_11',0) for r in rents):,.0f}. "+SRC+'بيان سداد الإيجارات 2026–2027 (محدث 27/11/2026)',['المحافظة','الفرع / المقر','بداية العقد','نهاية العقد','التأمين','المقدم','الإيجار الشهري الحالي','المسدد يناير–سبتمبر 2026','الإيجار السنوي بالقيمة الحالية'],rows,[13,26,12,12,11,11,14,16,16])
# 3 renewal schedule
rows=[]
for r in rents:
  if r['end']=='None': continue
  e=datetime.date.fromisoformat(r['end'])
  if e.year<=2028:
    cur=r['rent_current'] if isinstance(r['rent_current'],(int,float)) else lastpaid(r['paid'])
    status='منتهي/قيد التجديد' if e<datetime.date(2026,12,1) else ('يتجدد 2027' if e.year==2027 else ('يتجدد 2028' if e.year==2028 else 'ديسمبر 2026'))
    rows.append([r['end'],r['gov'],r['branch'].replace('\n',' '),float(cur or 0),status,str(e-datetime.timedelta(days=90))])
rows.sort()
sheet('3 جدول تجديد الإيجارات','جدول تجديد عقود الإيجار حتى 2028 (طلب 12)',f"{len(rows)} عقد ينتهي حتى نهاية 2028 · موعد الإخطار المقترح قبل الانتهاء بـ90 يومًا. "+SRC+'بيان الإيجارات',['تاريخ النهاية','المحافظة','الفرع / المقر','الإيجار الشهري الحالي','الحالة','موعد الإخطار المقترح'],rows,[12,13,26,14,16,16])
# 4 opex by account
CTRL={'Printing Exp','Catring & Cleaning Exp','Transportation & Carriage Exp','Communication Exp','Utilities Exp','Fuel & Vehicles Exp','Training & Hosting Exp','Office Exp','Meals Exp','IT Exp','Stationary Exp','Bussiness Entertainment','Infrastructure Exp','Public Relation','Safety Exp','Advertising Exp','Software Exp'}
kt=collections.defaultdict(float)
for l in L: kt[l[2]]+=l[5]
tot=sum(kt.values()); ctl=sum(v for k,v in kt.items() if K[k]['key'] in CTRL)
rows=[]
for k,v in sorted(kt.items(),key=lambda x:-x[1]):
  kk=K[k]['key']; cls='قابل للتحكم' if kk in CTRL else ('الأجور والمزايا' if K[k]['g']=='الأجور ومزايا العاملين' else ('تكلفة الإقراض والتحصيل' if K[k]['g']=='تكلفة الإقراض والتحصيل' else 'ثابت / تعاقدي / إلزامي'))
  rows.append([K[k]['ar'],K[k]['g'],cls,float(v),v/tot])
ws=sheet('4 المصروفات التشغيلية','المصروفات التشغيلية والإدارية حسب البند والقابل للتحكم (طلب 7)',f"إجمالي المصروفات يناير–سبتمبر 2026 = {tot:,.0f} جنيه · القابل للتحكم = {ctl:,.0f} ({ctl/tot:.1%}). "+SRC+'دفاتر الإدارة المالية (لوحة المصروفات التشغيلية والإدارية حتى سبتمبر 2026)',['البند','المجموعة','التصنيف','يناير–سبتمبر 2026','النسبة'],rows,[28,24,22,16,9])
for row in ws.iter_rows(min_row=4,min_col=5,max_col=5):
  for c in row: c.number_format='0.0%'
# monthly controllable
# 5 cost per branch
rmap={}
for r in rents:
  if r['gov']!='المركز الرئيسي': rmap[key(r['branch'])]=r['paid_total']
def rentfor(name):
  k=key(name)
  if k in rmap: return rmap[k]
  for kk,v in rmap.items():
    if k and (k in kk or kk in k): return v
  return None
rows=[]
for i,c in enumerate(C):
  if c['type']!='br': continue
  d=cc[i]
  ops=sum(v for k,v in d.items() if K[k]['key'] in CTRL)
  util=Umap.get(c['code'],{}).get('total',0) or d.get(kidx['Utilities Exp'],0)
  rent=rentfor(c['ar'])
  months=len({l[3] for l in L if l[1]==i and abs(l[5])>1})
  total=ops+(rent or 0)
  rows.append([c['gov'],c['ar'],c['code'],months,float(rent or 0),float(util),float(ops),float(total),float(total/max(months,1))])
rows.sort(key=lambda x:-x[8])
avg=sum(x[7] for x in rows)/sum(max(x[3],1) for x in rows)
for x in rows: x.append(x[8]/avg)
ws=sheet('5 تكلفة كل فرع','التكلفة التشغيلية لكل فرع نشط ومقارنة الفروع مرتفعة التكلفة (طلبات 8 و13)',f"تكلفة الفرع = الإيجار المسدد + المصروفات القابلة للتحكم في دفاتر المالية (بدون الأجور والإهلاك وتكلفة الإقراض) · يناير–سبتمبر 2026 · متوسط الفرع شهريًا = {avg:,.0f} جنيه · مرتبة من الأعلى. المرافق جزء من المصروفات القابلة للتحكم.",['المحافظة','الفرع','كود مركز التكلفة','شهور النشاط','الإيجار المسدد','منه/مع: المرافق','المصروفات القابلة للتحكم','إجمالي التكلفة','متوسط شهري','مقابل متوسط الفروع (×)'],rows,[13,18,10,9,13,13,15,14,13,12])
for row in ws.iter_rows(min_row=4,min_col=10,max_col=10):
  for c in row: c.number_format='0.00"×"'
# 6 utilities + 10 custody
cu=[o for o in json.load(open('custody.json')) if not re.search(r'total|اجمالي|إجمالي',o['br'],re.I)]
MON=['يناير','فبراير','مارس','ابرايل','مايو','يونيو','يوليو','اغسطس','سبتمر','اكتوبر','نوفمبر']
def f(x):
  try: return float(x or 0)
  except: return 0.0
ub=collections.defaultdict(lambda:collections.defaultdict(float)); cb=collections.defaultdict(lambda:collections.defaultdict(float)); cmon=collections.defaultdict(float)
for o in cu:
  b=re.sub(r'\s+',' ',o['br']).strip()
  for k in ('كهرباء','مياه','غاز','نت','تليفون'): ub[b][k]+=f(o['vals'].get(k))
  for k,v in o['vals'].items(): cb[b][k]+=f(v)
  cb[b]['_t']+=f(o['total']); cmon[o['m']]+=f(o['total'])
rows=[[b,d['كهرباء'],d['مياه'],d['غاز'],d['كهرباء']+d['مياه']+d['غاز'],d['نت'],d['تليفون'],d['كهرباء']+d['مياه']+d['غاز']+d['نت']+d['تليفون']] for b,d in ub.items()]
rows.sort(key=lambda x:-x[7]); rows=[r for r in rows if r[7]>0]
ut=sum(r[4] for r in rows); ct=sum(r[5]+r[6] for r in rows)
sheet('6 المرافق','المرافق لكل فرع: كهرباء ومياه وغاز واتصالات (طلب 3)',f"يناير–نوفمبر 2026 · {len(rows)} فرع · كهرباء ومياه وغاز = {ut:,.0f} جنيه · إنترنت وتليفون = {ct:,.0f} جنيه · متوسط الفرع شهريًا (كهرباء ومياه) ≈ {ut/len(rows)/11:,.0f} جنيه. فبراير مسجل كمرافق مجمعة تحت الكهرباء. المصدر: تحليلي العهدة المستديمة 2026 (مجمع).",['الفرع','كهرباء','مياه','غاز','إجمالي المرافق','إنترنت','تليفون','الإجمالي مع الاتصالات'],rows,[20,12,12,10,14,12,12,16])
CK=['انتقالات','نظافة','ضيافه وبوفيه','كهرباء','مياه','غاز','نت','تليفون','اكراميات و جراج','رسوم ودمغات','مصروفات مكتب','أدوات مكتبية','وجبات']
rows=[[b]+[d[k] for k in CK]+[d['_t']] for b,d in cb.items() if d['_t']>0]
rows.sort(key=lambda x:-x[-1]); ctot=sum(r[-1] for r in rows)
ws10=sheet('10 العهدة المستديمة','مصروفات العهدة المستديمة للفروع حسب البند (داعم لطلبات 7 و8 و13)',f"يناير–نوفمبر 2026 · {len(rows)} فرع · الإجمالي {ctot:,.0f} جنيه · متوسط الفرع شهريًا ≈ {ctot/len(rows)/11:,.0f} جنيه. المصدر: تحليلي العهدة المستديمة 2026 (مجمع).",['الفرع']+CK+['الإجمالي'],rows,[20]+[11]*len(CK)+[13])
# 7 maintenance
mt=collections.defaultdict(lambda:[0,0.0])
for m in maint: mt[m[1]][0]+=1; mt[m[1]][1]+=m[4]
sheet('7 طلبات الصيانة','طلبات الصيانة المنفذة 2026 (طلبات 4 و10)',"عدد وقيمة طلبات الصيانة المنفذة من مذكرات الإدارة المالية: "+' · '.join(f"{k} {v[0]} طلب = {v[1]:,.0f}" for k,v in mt.items())+". زمن الاستجابة يُستكمل من سجل طلبات الصيانة.",['تاريخ الإرسال للمالية','النوع','الفرع','الوصف','القيمة'],[[m[0].date() if hasattr(m[0],'date') else m[0]]+m[1:] for m in maint],[14,14,16,70,12])
# 8 new branch setup
sheet('8 تجهيز الفروع الجديدة','تكلفة تجهيز الفروع الجديدة 2026 (داعم لطلب 8)',f"إجمالي = {sum(s[4] for s in setup):,.0f} جنيه على {len(setup)} مذكرة (تكييفات، أثاث، ستائر، يفط، خزائن، طفايات، شبكات). "+SRC+'استلامات الإدارة المالية',['التاريخ','المورد','التصنيف','الوصف','القيمة'],[[s[0].date() if hasattr(s[0],'date') else s[0]]+list(s[1:]) for s in setup],[12,30,16,70,12])
# 9 aramex by origin
rows=[[k,v[0],float(v[1])] for k,v in ar.items() if re.search('[A-Za-z]',k)]
rows.sort(key=lambda x:-x[1]); n=sum(x[1] for x in rows); s_=sum(x[2] for x in rows)
for x in rows: x.append(x[1]/n); x.append(x[2]/s_)
ws=sheet('9 الشحن حسب المحافظة','شحنات أرامكس حسب مدينة الإرسال (داعم لطلبات 8 و13)',f"{n:,} شحنة يناير–نوفمبر 2026 حسب محطة أرامكس المرسِلة. النسبة تُستخدم لتوزيع تكلفة الشحن على المحافظات. "+SRC+'تقارير أرامكس الشهرية',['مدينة الإرسال (أرامكس)','عدد الشحنات','قيمة الشحنات (تقرير أرامكس)','حصة الشحنات','حصة القيمة'],rows,[22,12,16,10,10])
for row in ws.iter_rows(min_row=4,min_col=4,max_col=5):
  for c in row: c.number_format='0.0%'
out='/mnt/project-files/تقرير-مجهودات-المشتريات-2026/طلبات نائب الرئيس - كاملة/بيانات طلبات نائب الرئيس - مستخرجة (حتى سبتمبر 2026).xlsx'
wb._sheets.sort(key=lambda w:int(w.title.split()[0])); wb.save(out); print('saved')
print('maint',dict(mt),'setup',len(setup),round(sum(s[4] for s in setup)))
print('rent total',round(tp),'ctrl',round(ctl),round(tot),'util',round(ut),'avg',round(avg))
miss=[r[1] for r in []]
