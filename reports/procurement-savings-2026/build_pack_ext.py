"""Adds the management sections to pack.json (run after build_pack.py):
KPI scorecard, measurement basis, sustainability figures, SWOT + TOWS, method notes, 2027 priorities.
Final version after reconciliation with the complete transaction folder (06/12/2026)."""
import json
P = json.load(open('pack.json', encoding='utf-8'))
L = {l['id']: l for l in P['lines']}
T = P['total']
LRM = '‎'
def f0(v): return f'{v:,.0f}'
def pc(v, d=0): return f'{v*100:.{d}f}%'
def lp(s): return f'{LRM}{s}{LRM}'
rows = P['po_rows']
comp = [p for p in rows if p['kind'] == 'comp']
lists = sorted([p for p in rows if p['kind'] == 'list'], key=lambda p: -p['sav'])
rate_rows = [p for p in rows if p['kind'] == 'rate']
est = L['rate']['v']; doc = T - est
q3 = P['reg']['q3_n']; q3_v = P['reg']['q3_v']
KAS = next(p for p in rows if p['po'] == '4/2026')
BIS = next(p for p in rows if p['po'] == '21/2026')
SID = next((p for p in rows if p['po'] == '52/2026' and p['kind'] == 'list'), None)
cmp25 = P['cmp25']
ar_chg = cmp25['aramex26'] / cmp25['aramex25'] - 1
per_chg = P['ar_per_after'] / P['ar_per_q1'] - 1
cov_pts = round(cmp25['cov26'] * 100) - round(cmp25['cov25'] * 100)

def kpi(id, k, v, f, note, good='up', y25=None, tgt=None, sub=None, d=0, base=None, base_lbl=None, unit=''):
    e = dict(id=id, k=k, v=v, f=f, d=d, y25=y25, tgt=tgt, good=good, note=note, sub=sub)
    if base is not None: e.update(base=base, base_lbl=base_lbl)
    if f == 'pct': e['_v'] = lp(pc(v, d)); e['_u'] = ''
    elif f == 'dec': from decimal import Decimal, ROUND_HALF_UP; e['_v'] = str(Decimal(repr(v)).quantize(Decimal('0.1'), ROUND_HALF_UP)); e['_u'] = unit
    else: e['_v'] = f0(v); e['_u'] = unit
    e['_c'] = None; e['_p'] = None; e['_t'] = None; e['_ar'] = ''
    ref, lbl = (y25, '2025') if y25 is not None else ((base, base_lbl) if base is not None else (None, None))
    if ref is not None:
        if f == 'pct':
            dlt = round(v * 100) - round(ref * 100); txt = lp(f'{dlt:+d}') + ' نقطة'; rv = lp(pc(ref))
        else:
            dlt = v / ref - 1; txt = lp(f'{dlt*100:+.0f}%'.replace('-', '−')); rv = f0(ref)
        ok = (dlt > 0) == (good == 'up')
        e['_c'] = [lbl, rv, txt, ok]; e['_ar'] = '▲' if dlt > 0 else '▼'
    if tgt is not None:
        e['_p'] = v / tgt; e['_t'] = lp(pc(tgt))
    return e

P['kpi'] = [
 kpi('sav_spend', 'نسبة الوفر من إجمالي المصروف', T / P['spend'], 'pct', 'إجمالي الوفر ÷ المدفوعات (يناير–نوفمبر)', d=1, sub=f'{f0(T)} جنيه من {P["spend"]/1e6:.1f} مليون'),
 kpi('sav_po', 'نسبة الوفر من قيمة أوامر الشراء', P['g_po'] / P['po_value'], 'pct', 'وفر أوامر الشراء ÷ قيمة الأوامر', d=1, sub=f'{f0(P["g_po"])} جنيه من {P["po_value"]/1e6:.1f} مليون'),
 kpi('cov', 'تغطية أوامر الشراء للمدفوعات', cmp25['cov26'], 'pct', 'مدفوعات بأمر شراء ÷ إجمالي المدفوعات', y25=cmp25['cov25'], tgt=0.85),
 kpi('q3', 'أوامر الشراء بثلاث عروض أو أكتر', q3 / P['po_n'], 'pct', f'{q3} من {P["po_n"]} أمر = {q3_v/P["po_value"]*100:.0f}% من قيمة الأوامر (مادة 3 و18 و19)', tgt=1.0),
 kpi('avgq', 'متوسط عدد العروض لكل أمر', P['avg_quotes'], 'dec', 'في الأوامر اللي ليها كشف مقارنة', sub=f'{q3} أمر اتقدم فيه 3 عروض أو أكتر', unit=' عرض'),
 kpi('top3', 'حصة أكبر 3 موردين من قيمة الأوامر', P['top3_sh'], 'pct', 'كل ما تقل كل ما المخاطرة على المورد تقل', good='down', sub=' · '.join(x['k'] for x in P['top3'])),
 kpi('ar_spend', 'مصروف أرامكس (نفس الـ10 شهور)', cmp25['aramex26'], 'num', 'مقارنة بنفس الشهور في 2025', good='down', y25=cmp25['aramex25'], unit=' جنيه'),
 kpi('ar_per', 'تكلفة الشحنة الواحدة في أرامكس', P['ar_per_after'], 'num', 'أبريل–نوفمبر مقابل يناير–مارس، شامل الضريبة', good='down', base=P['ar_per_q1'], base_lbl='الربع الأول 2026', unit=' جنيه'),
 kpi('recur', 'الأثر السنوي المتوقع للعقود من 2027', P['recurring'], 'num', 'حورس + أجورا، بيتكرر كل سنة', sub=f'حوالي {f0(P["recurring"]/12)} جنيه في الشهر', unit=' جنيه'),
]

list_d = ' · '.join(f'{"بسكو" if p["po"]=="21/2026" else "سدرة"}: سعر القائمة في عرض المورد − السعر المعتمد (أمر {p["po"]})' for p in lists)
P['basis'] = [
 dict(id='b_comp', k='مقابل عروض منافسة معتمدة', v=L['comp']['v'], lines=['comp'], rec='مرة واحدة', ev='مستند مباشر', d=f'متوسط العروض المنافسة في كشف المقارنة − العرض المعتمد ({len(comp)} أمر)'),
 dict(id='b_list', k='خصم من سعر القائمة في عرض المورد', v=L['list']['v'], lines=['list'], rec='مرة واحدة', ev='مستند مباشر', d=list_d),
 dict(id='b_nego', k='تخفيض بالتفاوض', v=L['nego']['v'] + L['ar_sur']['v'], lines=['nego', 'ar_sur'], rec='مختلط', ev='مستند مباشر', d='أوجيدا: أول عرض − المدفوع · أرامكس: خفض الرسوم الإضافية من الأجرة'),
 dict(id='b_avoid', k='زيادة تعاقدية تم تجنبها', v=L['ar_inc']['v'] + L['horus']['v'], lines=['ar_inc', 'horus'], rec='مختلط', ev='مستند مباشر', d='أرامكس: زيادة 10% في الأسعار الأساسية لم تُطبق · حورس: تجديد بأسعار 2026 بدل زيادة 10%'),
 dict(id='b_term', k='إنهاء خدمة متكررة', v=L['agora']['v'], lines=['agora'], rec='متكرر', ev='مستند مباشر', d='متوسط فاتورة أجورا الشهرية × شهري أكتوبر ونوفمبر بعد الإنهاء'),
 dict(id='b_est', k='وفر مقدّر بتطبيق متوسط نسبة وفر المنافسة', v=est, lines=['rate'], rec='مرة واحدة', ev='تقدير', d=('قيمة أمر واحد ليس له ملف' if len(rate_rows) == 1 else f'قيمة {len(rate_rows)} أوامر ليس لها ملف') + f' في فولدر المعاملات × {P["rate"]*100:.2f}%'),
]
assert abs(sum(b['v'] for b in P['basis']) - T) < 0.05

top5 = sorted(rows, key=lambda p: -p['sav'])[:5]
SUS = dict(status='نهائي', est_lbl='وفر مقدّر بتطبيق متوسط نسبة وفر المنافسة', doc=doc, doc_sh=doc / T, est=est, est_sh=est / T, est_n=len(rate_rows),
           recur26=L['horus']['v'] + L['agora']['v'], ar26=L['ar_inc']['v'] + L['ar_sur']['v'], onetime=P['g_po'], recur_year=P['recurring'],
           top5=[dict(po=p['po'], sup=p['sup'], kind=p['kind'], sav=p['sav']) for p in top5], top5_v=sum(p['sav'] for p in top5),
           top5_sh=sum(p['sav'] for p in top5) / T, top5_est=sum(p['sav'] for p in top5 if p['kind'] == 'rate'))
old = json.load(open('src/pack_dec5_ref.json', encoding='utf-8'))['sus']
for k in ('np_v', 'np_sh', 'mt_v', 'mt_n', 'np_sup', 'kas', 'bis', 'ar_q1', 'ar_mid', 'ar_last', 'ar_ship_after'): SUS[k] = old[k]
SUS['list_v'] = L['list']['v']; SUS['list_n'] = len(lists)
P['sus'] = SUS

comp_sh = L['comp']['v'] / T
S = [dict(h='المنافسة بين العروض مصدر الوفر الأوسع انتشارًا', fig=f0(L['comp']['v']), figs=f'{comp_sh*100:.1f}% من الوفر · {len(comp)} أمر',
          ev=f'{len(comp)} أمر شراء بكشوف مقارنة معتمدة. مثال: اعتُمد تجديد Kaspersky (أمر 4/2026) بقيمة {f0(KAS["win_v"])} جنيه مقابل متوسط عروض منافسة {f0(KAS["alt_v"])} جنيه ({KAS["alt"]}) = {f0(KAS["sav"])} جنيه.',
          why='يستند هذا الوفر إلى أسعار سوق فعلية في التوقيت نفسه وبالمواصفات نفسها، لذا فهو أقوى أنواع الإثبات وقابل للتكرار في كل أمر يخضع للممارسة.', src='شيت «وفر أوامر الشراء» · كشوف مقارنة اللجنة')]
if lists:
    det = ' و'.join(f'{"بسكو (كحك العيد، أمر 21/2026)" if p["po"]=="21/2026" else "سدرة (حلوى المولد، أمر 52/2026)"} {f0(p["sav"])} جنيه بخصم {p["sav"]/p["alt_v"]*100:.0f}% من سعر القائمة في عرض المورد' for p in lists)
    S.append(dict(h='خصومات الكميات في المشتريات الموسمية', fig=f0(L['list']['v']), figs=f'{L["list"]["v"]/T*100:.1f}% من الوفر · {len(lists)} أمر',
                  ev=det + '. الخصم مثبت في عرض المورد نفسه ومذكرة لجنة المشتريات.',
                  why='الكميات الموسمية الكبيرة (أعياد ومناسبات) تمنح قوة تفاوض حقيقية؛ وتكرارها سنويًا يسمح بالتخطيط المبكر وطلب العروض قبل الموسم بوقت كافٍ.', src='عروض الموردين في ملفات المعاملات · مذكرات لجنة المشتريات'))
S.append(json.load(open('src/pack_dec5_ref.json', encoding='utf-8'))['swot']['S'][1])
OLD = json.load(open('src/pack_dec5_ref.json', encoding='utf-8'))
P['swot'] = dict(S=S, W=OLD['swot']['W'], O=OLD['swot']['O'], T=OLD['swot']['T'])
P['tows'] = OLD['tows']

P['method_notes'] = [
 dict(h='مطابقة كاملة مع ملفات المعاملات', t=f'بعد استلام فولدر المعاملات الكامل (06/12/2026) أُعيد احتساب كل أمر من عروضه الفعلية، وحل المبلغ المؤكد محل التقدير ولم يُضف إليه. الوفر المدعوم بمستند مباشر = {f0(doc)} جنيه ({doc/T*100:.1f}%). تبقّى {'أمر واحد فقط ليس له ملف' if len(rate_rows) == 1 else str(len(rate_rows)) + ' أوامر فقط ليس لها ملف'} (بقيمة {f0(sum(p["v"] for p in rate_rows))} جنيه) بوفر مقدّر {f0(est)} جنيه ({est/T*100:.1f}%). الأوامر المباشرة بلا عروض منافسة (مادة 20) لم يُحتسب لها وفر.'),
 dict(h='تركّز الوفر في أوامر قليلة', t=f'أكبر 5 أوامر = {f0(SUS["top5_v"])} جنيه ({SUS["top5_sh"]*100:.1f}% من الإجمالي)' + (f'، منها خصما الكميات الموسمية لسدرة وبسكو {f0(L["list"]["v"])} جنيه' if lists else '') + '. إذا تغيرت كميات مشتريات 2027 أو نوعيتها قد يتغير المبلغ الإجمالي حتى مع ثبات كفاءة الشراء؛ لذا فالمؤشر الأدق للمقارنة هو نسبة الوفر من قيمة الأوامر لا المبلغ.'),
 dict(h='الوفر المتكرر مقابل وفر المرة الواحدة', t=f'وفر أوامر الشراء ({f0(P["g_po"])}) وفر لمرة واحدة مرتبط بالأمر. وفر العقود في 2026 ({f0(P["g_ct"])}) منه {f0(SUS["recur26"])} من عقدي حورس وأجورا وأثرهما مستمر، و{f0(SUS["ar26"])} من أرامكس ويرتبط استمراره بشروط تجديد 2027. الأثر السنوي المتوقع للعقود من 2027 ({f0(P["recurring"])}) رقم مستقبلي منفصل وغير داخل في إجمالي 2026.'),
]
prio = OLD['prio']
k = prio[0]['kpis']
k[0]['now'] = pc(q3 / P['po_n']); k[1]['now'] = f'{est/T*100:.1f}%'; k[2]['now'] = pc(cmp25['cov26'])
prio[1]['kpis'][1]['now'] = f'{P["ar_per_after"]:.0f} جنيه'; prio[1]['kpis'][2]['now'] = pc(P['top3_sh'])
# VP request (06/12/2026): supplier compliance KPI under priority B (target set after a baseline, marked «مقترح»)
if not any('في الموعد' in x['k'] for x in prio[1]['kpis']):
    prio[1]['acts'].append('تسجيل تاريخ الاستلام الفعلي لكل أمر شراء مقابل مدة التوريد المحددة فيه، وتطبيق غرامة التأخير عند استحقاقها (مادة 16).')
    prio[1]['kpis'].append(dict(k='أوامر الشراء المسلّمة في الموعد المحدد بالأمر', now='يبدأ القياس 2027', tgt='يُحدد بعد قياس خط الأساس',
                                den='البسط: أوامر سُلّمت في موعدها · المقام: كل أوامر الشراء المستلمة خلال الفترة'))
P['prio'] = prio
# VP request (06/12/2026): supplier contracts register, supplier compliance, net savings after exit costs
HO, AG = P['horus'], P['agora']
P['contracts_reg'] = [
    dict(sup='أرامكس مصر', svc='الشحن والبريد', status='ساري', term='أسعار 15/06/2025 ثابتة طوال 2026 (لم تُطبق زيادة يناير 10%)',
         paid=P['ar_total'], paid_lbl='يناير–نوفمبر', sav=L['ar_inc']['v'] + L['ar_sur']['v'], nxt='مراجعة بالمنافسة قبل التجديد بـ90 يومًا'),
    dict(sup='سنتر حورس', svc='ماكينات التصوير', status='عقد جديد', term='موقّع 27/09/2026 لخمس سنوات من 01/10/2026 · زيادة سنوية 9%',
         paid=HO['total'], paid_lbl='يناير–أكتوبر', sav=L['horus']['v'], nxt='مراجعة قبل الزيادة السنوية في أكتوبر 2027'),
    dict(sup='أجورا', svc='ماكينة المشروبات', status='منتهي', term='انتهى في أكتوبر 2026 بدون تكلفة إنهاء',
         paid=AG['total'], paid_lbl='المدفوع في 2026', sav=L['agora']['v'], nxt='لا يوجد'),
    dict(sup='مصرتك لتكنولوجيا المعلومات', svc='صيانة أجهزة الحاسب', status='بدون عقد', term=f'{P["sus"]["mt_n"]} دفعة متفرقة خارج أوامر الشراء',
         paid=P['sus']['mt_v'], paid_lbl='المدفوع في 2026', sav=0.0, nxt='طرح عقد صيانة إطاري بالمنافسة (الأولوية أ)'),
]
P['compliance'] = dict(fines=0, t='لم تُطبق غرامة تأخير على أي مورد خلال 2026.', reg='مادة 16 من اللائحة: غرامة 1% أسبوعيًا من قيمة الجزء المتأخر بحد أقصى 5%.',
                       kpi='أوامر الشراء المسلّمة في الموعد المحدد بالأمر', kpi_now='يبدأ القياس 2027')
P['net'] = dict(gross=T, exit=0.0, net=T, t='إنهاء عقد أجورا والتحويل لعقد حورس الجديد تمّا بدون أي تكلفة خروج (غرامة إنهاء أو نقل أجهزة)، فصافي الوفر = إجمالي الوفر.')
P['next'][0]['d'] = f'كل أمر خاضع للممارسة يكون له كشف معتمد بحد أدنى 3 عروض (في 2026: {q3} من {P["po_n"]} أمر).'
P['est_lbl'] = SUS['est_lbl']

# Cost avoided by the Horus contract (user approved 08/12/2026): full ownership cost if the company bought and ran the
# same Xerox fleet itself vs the Horus fee. Kept apart from the 2026 savings total.
#   consumables at real yield (pages from the Horus monthly files) + fleet price / 5 years + maintenance 10% of fleet price a year
_PG = dict(b605=59631, b405=320676, b3335=171517)          # avg pages/month, Horus files Jan-Mar, May-Jul, Sep 2026
_FL = [  # model, class, machines, pages/month, toner price, toner yield, drum price low/high, drum yield
    ('VersaLink B605', 'فئة 10,000 نسخة', 12, _PG['b605'], 6000, 25900, 5000, 8000, 60000),
    ('VersaLink B405', 'فئة 5,000 نسخة', 124, _PG['b405'], 6000, 24600, 5000, 8000, 65000),
    ('WorkCentre B3335', 'طابعات 3,000 نسخة', 95, _PG['b3335'], 3500, 8500, 2900, 2900, 30000),
]
_rows = [dict(model=m, cls=cl, n=n, pages=pg, toner=tp, ty=ty, drum_lo=dl, drum_hi=dh, dy=dy,
              c_lo=12 * pg * (tp / ty + dl / dy), c_hi=12 * pg * (tp / ty + dh / dy)) for m, cl, n, pg, tp, ty, dl, dh, dy in _FL]
_N = sum(r['n'] for r in _rows)
_c_lo, _c_hi = sum(r['c_lo'] for r in _rows), sum(r['c_hi'] for r in _rows)
_MP_LO, _MP_HI, _LIFE, _MNT = 50000, 80000, 5, 0.10
_own_lo = _c_lo + _N * _MP_LO * (1 / _LIFE + _MNT)
_own_hi = _c_hi + _N * _MP_HI * (1 / _LIFE + _MNT)
_hor = 275811 / 1.11 * 1.14 * 12   # new contract on Sept 2026 volumes, incl. 14% VAT (before 3% withholding)
P['avoid'] = dict(rows=_rows, n=_N, cons_lo=_c_lo, cons_hi=_c_hi, mp_lo=_MP_LO, mp_hi=_MP_HI, life=_LIFE, mnt=_MNT,
                  fleet_lo=_N * _MP_LO * (1 / _LIFE + _MNT), fleet_hi=_N * _MP_HI * (1 / _LIFE + _MNT),
                  own_lo=_own_lo, own_hi=_own_hi, horus=_hor, lo=_own_lo - _hor, hi=_own_hi - _hor,
                  t='التكلفة اللي عقد حورس جنّبها للشركة في السنة، مقارنة بشراء نفس الماكينات وتشغيلها ذاتيًا.',
                  method=(f'تكلفة الملكية الذاتية = الأحبار والدرامات الأصلية حسب الطباعة الفعلية وعمرها الافتراضي '
                          f'+ سعر {_N} ماكينة زيروكس (B605 · B405 · B3335) موزع على {_LIFE} سنوات + صيانة {int(_MNT * 100)}% من سعرها سنويًا، '
                          'مطروح منها تكلفة عقد حورس السنوية شامل الضريبة.'),
                  assume=(f'افتراض: متوسط سعر الماكينة من {_MP_LO // 1000} إلى {_MP_HI // 1000} ألف جنيه. أسعار الأحبار والدرامات أصلية من السوق المصري (ديسمبر 2026). '
                          'ماكينات الألوان الـ 6 غير محسوبة.'),
                  sep='رقم سنوي منفصل وغير مضاف لإجمالي وفر 2026.')
json.dump(P, open('pack.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('total', f0(T), pc(T / P['spend'], 1), '| doc', f0(doc), pc(doc / T, 1), '| est', f0(est), '| q3', q3, '| avgq', round(P['avg_quotes'], 2), '| top5', f0(SUS['top5_v']))
for x in P['kpi']: print(x['k'], x['_v'], x['_c'], x['_t'])
