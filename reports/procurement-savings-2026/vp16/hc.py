import openpyxl,json
exec(open('budget_map.py').read())
wb=openpyxl.load_workbook('/mnt/user-data/uploads/1ca194b7-Administrative_Expenses_Form_new.xlsx',read_only=True,data_only=True)
H={}
for n in wb.sheetnames[1:-2]:
  ws=wb[n]; v=list(ws.iter_rows(min_row=2,max_row=2,values_only=True))[0][5]; H[M[n]]=v or 0
C=json.load(open('branches_clean.json'))
for b in C['B']:
  k=b['br'].replace('  ',' ')
  b['emp']=H.get(k, H.get(b['br']))
miss=[b['br'] for b in C['B'] if b['emp'] is None]
json.dump(C,open('branches_clean.json','w'),ensure_ascii=False,default=str)
print('miss',miss,'sum',sum(b['emp'] or 0 for b in C['B']))
