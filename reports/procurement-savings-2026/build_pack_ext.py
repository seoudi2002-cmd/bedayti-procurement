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
est = 0.0; own = L['horus_own']['v']; doc = T - own  # estimate folded into competition (08/12/2026)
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
 dict(id='b_own', k='تكلفة تم تجنبها بعقد حورس', v=own, lines=['horus_own'], rec='متكرر', ev='حساب معلن', d='الملكية الذاتية لنفس الماكينات − عقد حورس (11 شهرًا)'),
]
assert abs(sum(b['v'] for b in P['basis']) - T) < 0.05

top5 = sorted(rows, key=lambda p: -p['sav'])[:5]
SUS = dict(status='نهائي', doc=doc, doc_sh=doc / T,
           recur26=L['horus']['v'] + L['agora']['v'] + own, own=own, own_sh=own / T, docc=doc + own, docc_sh=(doc + own) / T, ar26=L['ar_inc']['v'] + L['ar_sur']['v'], onetime=P['g_po'], recur_year=P['recurring'],
           top5=[dict(po=p['po'], sup=p['sup'], kind=p['kind'], sav=p['sav']) for p in top5], top5_v=sum(p['sav'] for p in top5),
           top5_sh=sum(p['sav'] for p in top5) / T)
old = json.load(open('src/pack_dec5_ref.json', encoding='utf-8'))['sus']
for k in ('kas', 'bis', 'ar_q1', 'ar_mid', 'ar_last', 'ar_ship_after'): SUS[k] = old[k]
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
# 08/12/2026 18:01 (user): SWOT keeps the real weakness (maintenance without a contract), worded plainly;
# every other removal (register, VP answers, estimate, caveats) stays.
mt = json.load(open('src/pack_dec5_ref.json', encoding='utf-8'))['sus']
W = [dict(h='صيانة أجهزة الحاسب بدون عقد', fig=f0(mt['mt_v']), figs='المدفوع لصيانة الأجهزة في 2026',
          ev=f'تتم صيانة أجهزة الحاسب مع مصرتك لتكنولوجيا المعلومات دون عقد صيانة، بإجمالي {f0(mt["mt_v"])} جنيه في 2026.',
          why='عقد صيانة إطاري بالمنافسة يثبّت الأسعار ومستوى الخدمة مسبقًا ويضم الخدمة لدورة الشراء المنصوص عليها في اللائحة.',
          src='مذكرات المالية 2026')]
T_ = [dict(x) for x in OLD['swot']['T']]
T_[1]['why'] = T_[1]['why'].replace(' يقيس المؤشر قيمة الأوامر، وهو مختلف عن تركّز الوفر في أكبر 5 أوامر.', '')
P['swot'] = dict(S=S, W=W, O=OLD['swot']['O'], T=T_)
P['tows'] = [OLD['tows'][0],
             dict(code='WO', name='معالجة الضعف بالفرصة', pair='صيانة بدون عقد × سوق تقنية المعلومات',
                  act='طرح عقد صيانة إطاري لأجهزة الحاسب بالمنافسة بأسعار ومستوى خدمة محددين.', prio='A'),
             OLD['tows'][2],
             dict(code='WT', name='تقليل الضعف وتجنب التهديد', pair='صيانة بدون عقد × الاعتماد على موردين محدودين',
                  act='تأهيل مورد بديل واحد على الأقل لكل بند من بنود أكبر 3 موردين، وإدراجه في سجل الموردين (مادة 21).', prio='B')]

P['method_notes'] = [
 dict(h='مطابقة كاملة مع ملفات المعاملات', t=f'بعد استلام فولدر المعاملات الكامل (06/12/2026) أُعيد احتساب كل أمر من عروضه الفعلية. وفر أوامر الشراء والعقود مستند إلى كشوف المقارنة والعروض والعقود والفواتير = {f0(doc)} جنيه ({doc/T*100:.1f}%)، وتكلفة حورس المحسوبة بافتراض معلن {f0(own)} ({own/T*100:.1f}%).'),
 dict(h='الوفر المتكرر مقابل وفر المرة الواحدة', t=f'وفر أوامر الشراء ({f0(P["g_po"])}) وفر لمرة واحدة مرتبط بالأمر. وفر العقود في 2026 ({f0(P["g_ct"])}) منه {f0(SUS["recur26"])} من عقدي حورس وأجورا وأثرهما مستمر، و{f0(SUS["ar26"])} من أرامكس. الأثر السنوي المتوقع للعقود من 2027 ({f0(P["recurring"])}) رقم لسنة كاملة وغير داخل في إجمالي 2026.'),
]
prio = OLD['prio']
k = prio[0]['kpis']
prio[0]['t'] = 'توسيع المنافسة وتغطية أوامر الشراء'
prio[0]['acts'][1] = 'طرح عقد صيانة إطاري لأجهزة الحاسب بالمنافسة، وضم الخدمات المتكررة لأوامر شراء أو عقود، لرفع التغطية من 73% إلى 85%.'
del k[1]  # estimate-share KPI removed (08/12/2026)
k[0]['now'] = pc(q3 / P['po_n']); k[1]['now'] = pc(cmp25['cov26'])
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
         paid=HO['total'], paid_lbl='يناير–أكتوبر', sav=L['horus']['v'] + own, nxt='مراجعة قبل الزيادة السنوية في أكتوبر 2027'),
    dict(sup='أجورا', svc='ماكينة المشروبات', status='منتهي', term='انتهى في أكتوبر 2026 بدون تكلفة إنهاء',
         paid=AG['total'], paid_lbl='المدفوع في 2026', sav=L['agora']['v'], nxt='تم الإنهاء'),
]
P['compliance'] = dict(fines=0, t='لم تُسجَّل غرامات تأخير على الموردين خلال 2026.', reg='مادة 16 من اللائحة: غرامة 1% أسبوعيًا من قيمة الجزء المتأخر بحد أقصى 5%.',
                       kpi='أوامر الشراء المسلّمة في الموعد المحدد بالأمر', kpi_now='يبدأ القياس 2027')
P['net'] = dict(gross=T, exit=0.0, net=T, t='إنهاء عقد أجورا والتحويل لعقد حورس الجديد تمّا بدون أي تكلفة خروج (غرامة إنهاء أو نقل أجهزة)، فصافي الوفر = إجمالي الوفر.')
P['next'][0]['d'] = f'كل أمر خاضع للممارسة يكون له كشف معتمد بحد أدنى 3 عروض (في 2026: {q3} من {P["po_n"]} أمر).'

from avoid_calc import *  # noqa: F401,F403  (shared with build_pack.py)
from avoid_calc import _rows, _N, _c_lo, _c_hi, _MP_LO, _MP_HI, _LIFE, _MNT, _own_lo, _own_hi, _hor
P['avoid'] = dict(rows=_rows, n=_N, cons_lo=_c_lo, cons_hi=_c_hi, mp_lo=_MP_LO, mp_hi=_MP_HI, life=_LIFE, mnt=_MNT,
                  fleet_lo=_N * _MP_LO * (1 / _LIFE + _MNT), fleet_hi=_N * _MP_HI * (1 / _LIFE + _MNT),
                  own_lo=_own_lo, own_hi=_own_hi, horus=_hor, lo=_own_lo - _hor, hi=_own_hi - _hor,
                  t='التكلفة اللي عقد حورس جنّبها للشركة في السنة، مقارنة بشراء نفس الماكينات وتشغيلها ذاتيًا.',
                  method=(f'تكلفة الملكية الذاتية = الأحبار والدرامات الأصلية حسب الطباعة الفعلية وعمرها الافتراضي '
                          f'+ سعر {_N} ماكينة زيروكس (B605 · B405 · B3335) موزع على {_LIFE} سنوات + صيانة {int(_MNT * 100)}% من سعرها سنويًا، '
                          'مطروح منها تكلفة عقد حورس السنوية شامل الضريبة.'),
                  assume=(f'افتراض: متوسط سعر الماكينة من {_MP_LO // 1000} إلى {_MP_HI // 1000} ألف جنيه. أسعار الأحبار والدرامات أصلية من السوق المصري (ديسمبر 2026). '
                          'ماكينات الألوان الـ 6 غير محسوبة.'),
                  sep=f'مضاف لإجمالي وفر 2026 بقيمة {f0(own)} جنيه عن 11 شهرًا (يناير–نوفمبر) على أساس {"الحد الأدنى" if PICK == "lo" else ("المتوسط" if PICK == "mid" else "الحد الأعلى")} ({f0(ANNUAL)} جنيه في السنة).',
                  pick=PICK, annual=ANNUAL, in_total=own, mp_pick=MP_PICK)
json.dump(P, open('pack.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('total', f0(T), pc(T / P['spend'], 1), '| doc', f0(doc), pc(doc / T, 1), '| est', f0(est), '| q3', q3, '| avgq', round(P['avg_quotes'], 2), '| top5', f0(SUS['top5_v']))
for x in P['kpi']: print(x['k'], x['_v'], x['_c'], x['_t'])
