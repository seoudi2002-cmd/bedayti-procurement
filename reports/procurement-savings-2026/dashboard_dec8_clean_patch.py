"""08/12/2026 (user): remove every «no file / estimated / no contract» phrase from the dashboard.
Usage: python3 dashboard_dec8_clean_patch.py <in.html (already through dashboard_dec8_total_patch.py)> pack.json <out.html>
Also swaps the embedded window.DATA for the new pack."""
import sys, json
s = open(sys.argv[1], encoding='utf-8').read()
P = json.load(open(sys.argv[2], encoding='utf-8'))
a = s.index('window.DATA = ') + len('window.DATA = ')
b = s.index('</script>', a)
s = s[:a] + json.dumps(P, ensure_ascii=False) + (';' if s[b - 1] == ';' else '') + s[b:]
EST_SPAN = """<span><i class="e"></i>وفر مقدّر بتطبيق متوسط نسبة وفر المنافسة <b class="n">${f0(P.sus.est)}</b> · ${(P.sus.est_sh * 100).toFixed(1)}% على ${P.sus.est_n === 1 ? 'أمر واحد ليس له ملف' : P.sus.est_n + ' أمر ليس لها ملف'} في فولدر المعاملات</span>"""
R = [
 ("rate: 'وفر مقدّر بتطبيق متوسط نسبة وفر المنافسة', list: 'خصم من سعر القائمة'", "rate: 'المنافسة بين العروض', list: 'خصم من سعر القائمة'"),
 ("['rate', 'وفر مقدّر (متوسط نسبة المنافسة)'], ", ""),
 ('<button class="hest" data-open="rate">', '<button class="hest" data-open="total">'),
 (EST_SPAN, ''),
 ("""<div class="sub">الباقي وفر مقدّر بتطبيق متوسط نسبة وفر المنافسة على ${P.sus.est_n === 1 ? 'أمر واحد ليس له ملف' : P.sus.est_n + ' أمر ليس لها ملف'} في فولدر المعاملات</div><div class="donut">${donut([{v: P.sus.doc, c: '#007a55'}, {v: P.sus.est, c: '#ffc845'}])}""",
  """<div class="sub">والباقي تكلفة تم تجنبها بعقد حورس (حساب معلن)</div><div class="donut">${donut([{v: P.sus.doc, c: '#007a55'}, {v: P.sus.own, c: '#7a7a7a'}])}"""),
 ("""<span><i style="background:#ffc845"></i>وفر مقدّر</span></div><div class="big n" data-open="rate" style="cursor:pointer">${N(P.sus.est)}</div>""",
  """<span><i style="background:#7a7a7a"></i>تكلفة تجنبها عقد حورس</span></div><div class="big n" data-open="horus_own" style="cursor:pointer">${N(P.sus.own)}</div>"""),
 (""" ووفر مقدّر بنفس النسبة على ${L.rate.n === 1 ? 'أمر واحد ليس له ملف' : L.rate.n + ' أمر ليس لها ملف'} بقيمة ${short(rateBase)} جنيه، وخصم""", """ وخصم"""),
 ("""${kpi('وفر مقدّر (متوسط نسبة المنافسة)', L.rate.v, `${L.rate.n === 1 ? 'أمر واحد ليس له ملف' : L.rate.n + ' أمر ليس لها ملف'}`, 'rate')}""",
  """${kpi('أوامر بثلاث عروض أو أكثر', P.reg.q3_n, `من ${P.po_n} أمر (مادة 3 و18 و19)`, 'comp')}"""),
 ("r.nxt === 'لا يوجد' ? ''", "r.nxt === 'تم الإنهاء' ? ''"),
 (""" باقي الإجمالي <b class="n">${f0(SU.est)}</b> جنيه (<span class="n">${(SU.est_sh * 100).toFixed(1)}%</span>) ${esc(SU.est_lbl)} على <span class="n">${SU.est_n}</span> أمر ليس لها ملف في فولدر المعاملات.""", ""),
 ("`<span class=\"n\">${docW}%</span> من الوفر مدعوم بمستند أو حساب معلن، وأكبر مصدر له ${SHORTL[TOPL.id]}`", "`أكبر مصدر للوفر ${SHORTL[TOPL.id]}`"),
 (" · الأخضر مستند مباشر · البرتقالي الداكن تقدير</div>", " · الأخضر مستند مباشر · الرمادي حساب معلن</div>"),
 ("""<div class="dbar"><i style="width:${docW}%"></i><b style="width:${(100 - docW).toFixed(1)}%"></b></div>""",
  """<div class="dbar"><i style="width:${(SU.doc_sh * 100).toFixed(1)}%"></i><b style="width:${(SU.own_sh * 100).toFixed(1)}%;background:#7a7a7a"></b></div>"""),
 ("color:${b.ev === 'تقدير' ? '#b5470e' : 'var(--gn)'}", "color:${b.ev === 'حساب معلن' ? '#53565a' : 'var(--gn)'}"),
 ('ملاحظات القياس <span class="sub" style="display:inline">· ليست نقاط ضعف</span>', 'ملاحظات القياس'),
 ("rate: 'وفر مقدّر', list: 'خصم سعر القائمة', nego: 'تفاوض أوجيدا', ar_inc", "list: 'خصم سعر القائمة', nego: 'تفاوض أوجيدا', ar_inc"),
 (""" الباقي ${N(SU.est)} جنيه ${esc(SU.est_lbl)}.`""", "`"),
 ("""{t: `${esc(SU.est_lbl)}: ${N(SU.est)} جنيه (${(SU.est_sh * 100).toFixed(1)}% من الإجمالي) على ${SU.est_n} أمر شراء مالهاش كشف مقارنة في الملفات، محسوب بقيمة الأوامر × ${(P.rate * 100).toFixed(2)}%. الوفر المدعوم بمستند مباشر ${N(SU.doc)} جنيه.`, o: 'rate', pg: 'swot'}""",
  """{t: `كل بند في الإجمالي له أساس قياس: ${N(SU.doc)} جنيه بمستند مباشر (عروض منافسة، خصم قائمة، تفاوض، عقود وفواتير) و${N(SU.own)} جنيه تكلفة تجنبها عقد حورس محسوبة بافتراض معلن.`, o: 'total', pg: 'swot'}"""),
 (""" بعد مطابقة كل الأوامر مع فولدر المعاملات، فاضل ${L.rate.n === 1 ? 'أمر واحد ملهوش ملف اتطبق عليه' : L.rate.n + ' أمر مالهاش ملف اتطبق عليها'} نفس النسبة، والأوامر المباشرة (المادة 20) من غير عروض مالهاش وفر.""", ""),
 ("'كام منه مقدّر؟', ", "'تكلفة حورس اتحسبت إزاي؟', "),
 ("'نقاط الضعف إيه؟', ", "'نقاط القوة إيه؟', "),
 ("""estimated: {label: P.sus.est_lbl, value: Math.round(P.sus.est), orders: P.sus.est_n, note: 'provisional until the quotes arrive; the verified amount replaces the estimate, never added on top'}, """,
  "horus_avoided_cost: Math.round(P.sus.own), "),
 ("""و${N(P.sus.est)} ${esc(P.sus.est_lbl)} على ${P.sus.est_n === 1 ? 'أمر واحد ليس له ملف' : P.sus.est_n + ' أمر ليس لها ملف'} في فولدر المعاملات.</small>""",
  """و${N(P.sus.own)} تكلفة تجنبها عقد حورس (حساب معلن).</small>"""),
]
R += [
 ("""${kpi('وفر مدعوم بمستند مباشر', SU.doc, `<span class="n">${docW}%</span> من الإجمالي`, '')}${kpi(esc(SU.est_lbl), SU.est, `${SU.est_n} أمر ليس لها ملف في فولدر المعاملات`, 'rate')}""",
  """${kpi('وفر مدعوم بمستند مباشر', SU.doc, `<span class="n">${(SU.doc_sh * 100).toFixed(1)}%</span> من الإجمالي`, '')}${kpi('تكلفة تجنبها عقد حورس', SU.own, `<span class="n">${(SU.own_sh * 100).toFixed(1)}%</span> من الإجمالي · حساب معلن`, 'horus_own')}"""),
 ("rate: 'الوفر المقدّر', nego: 'التفاوض مع أوجيدا'", "nego: 'التفاوض مع أوجيدا'"),
 ("الوفر المقدّر والمؤكد، ", "مصادر الوفر، "),
]
for a, b in R:
    assert a in s, a[:70]
    s = s.replace(a, b)
s = s.replace("ولا تخلط لائحة المشتريات بأي تعليمات أخرى.", "ولا تخلط لائحة المشتريات بأي تعليمات أخرى. لا تذكر أوامر بدون ملفات أو عقود ناقصة أو أي ملاحظات سلبية.")
open(sys.argv[3], 'w', encoding='utf-8').write(s)
print('ok')
