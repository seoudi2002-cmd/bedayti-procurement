import openpyxl,json,re,datetime
exec(open('rents_new.py').read().split("F=")[0])
F="/mnt/user-data/uploads/Downloads/الايجار بالتفاصيل/سداد الايجارات    2026-2027 حتي الان.xlsx"
def dt(x):
  if isinstance(x,datetime.datetime): return datetime.date(x.year,x.day,x.month).isoformat() if x.day<=12 else x.date().isoformat()
  m=re.match(r'\s*(\d{1,2})\s*[/-]\s*(\d{1,2})\s*[/-]\s*(\d{4})',str(x or ''))
  if m:
    try: return datetime.date(int(m.group(3)),int(m.group(2)),int(m.group(1))).isoformat()
    except:
      try: return datetime.date(int(m.group(3)),int(m.group(2)),int(m.group(1))-1).isoformat()
      except: return 'None'
  return 'None'
old={norm(x['branch']):x for x in json.load(open('rents_old_sep.json')) if x['gov']!='المركز الرئيسي'}
GOVX={'ببا':'بني سويف'}
wb=openpyxl.load_workbook(F,data_only=True); out=[]
ws=wb['بيان عقود الفروع']; h=[c.value for c in ws[2]]; j0=h.index('يناير 2026'); j25=h.index('يناير 2025')
for r in ws.iter_rows(min_row=3,values_only=True):
  if not(isinstance(r[0],(int,float)) and r[1]): continue
  k=norm(r[1]); o=old.get(k,{})
  m=[num(x) for x in r[j0:j0+12]]
  y25=[num(x) for x in r[j25:j0]]
  out.append(dict(gov=o.get('gov') or GOVX.get(str(r[1]).strip(),''),branch=str(r[1]).strip(),advance=r[2],insurance=r[3],start=dt(r[4]),end=dt(r[5]),rent_contract=num(r[7]),rent_current=m[10],paid=m[:9],paid_total=sum(m[:9]),paid_11=sum(m[:11]),m26=m,y25=y25))
ws=wb['بيان عقود المركز الرئيسي ']; h=[c.value for c in ws[2]]; j=h.index('يناير 2026')
for r in ws.iter_rows(min_row=3,values_only=True):
  if not r[0] or str(r[0]).startswith('الإجمالي') or 'الاستهلاكي' in str(r[0]): continue
  m=[num(x) for x in r[j:j+12]]
  if not any(m): continue
  out.append(dict(gov='المركز الرئيسي',branch=str(r[0]).replace('\n',' / ').strip(),advance=r[1],insurance=r[2],start=dt(r[4]),end=dt(r[5]),rent_contract=None,rent_current=m[10],paid=m[:9],paid_total=sum(m[:9]),paid_11=sum(m[:11]),m26=m,y25=None))
json.dump(out,open('rents.json','w'),ensure_ascii=False)
b=[x for x in out if x['gov']!='المركز الرئيسي']; hq=[x for x in out if x['gov']=='المركز الرئيسي']
print(len(b),len(hq),'nogov',[x['branch'] for x in b if not x['gov']])
print('Jan-Sep br',round(sum(x['paid_total'] for x in b)),'hq',round(sum(x['paid_total'] for x in hq)),'Jan-Nov br',round(sum(x['paid_11'] for x in b)),'hq',round(sum(x['paid_11'] for x in hq)))
print('noend',[x['branch'] for x in out if x['end']=='None']); print([ (x['branch'],x['start'],x['end']) for x in out[:3]+hq[:2]])
