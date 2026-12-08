import sys, json
src, pack, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
R = [
 ("const bisR = () => P.po_rows.find(p => p.kind === 'list');",
  "const bisR = () => P.po_rows.find(p => p.po === '21/2026');\nconst TOPL = P.lines.reduce((a, b) => b.v > a.v ? b : a);\nconst SHORTL = {comp: 'المنافسة بين العروض', list: 'خصم سعر القائمة في عرض المورد', rate: 'الوفر المقدّر', nego: 'التفاوض مع أوجيدا', ar_inc: 'تثبيت أسعار أرامكس', ar_sur: 'خفض رسوم أرامكس', horus: 'عقد حورس', agora: 'إنهاء عقد أجورا'};\nconst LISTN = () => P.po_rows.filter(p => p.kind === 'list').map(p => p.sup.includes('بسكو') ? 'كحك بسكو' : 'حلوى المولد من سدرة').join(' و');"),
 ("'27 أمر'", "`${L.comp.n} أمر`"),
 ("'27 أمر بكشوف مقارنة'", "`${L.comp.n} أمر بكشوف مقارنة`"),
 ("جنيه على 27 أمر، بنسبة", "جنيه على ${L.comp.n} أمر، بنسبة"),
 ("'17 أمر لحين استلام عروضها'", "`${L.rate.n} أمر ليس لها ملف`"),
 ("`كحك بسكو · ${pct(bisR().sav, bisR().alt_v)}`", "(P.sus.list_n > 1 ? `${P.sus.list_n} أمر · ${LISTN()}` : `كحك بسكو · ${pct(bisR().sav, bisR().alt_v)}`)"),
 ("نفس النسبة على 17 أمر بقيمة ${short(rateBase)} جنيه، وخصم ${N(bisR().sav)} جنيه من سعر القائمة الرسمي لكحك بسكو، والتفاوض",
  "ووفر مقدّر بنفس النسبة على ${L.rate.n} أمر ليس لها ملف بقيمة ${short(rateBase)} جنيه، وخصم ${N(L.list.v)} جنيه من سعر القائمة في عرض المورد (${LISTN()})، والتفاوض"),
 ("drawer('خصم من سعر القائمة الرسمي', 'سعر القائمة في عرض بسكو − السعر المعتمد'", "drawer('خصم من سعر القائمة في عرض المورد', 'سعر القائمة في عرض المورد − السعر المعتمد'"),
 ("['list', 'خصم سعر القائمة (بسكو)']", "['list', 'خصم سعر القائمة']"),
 ("{t: `أكبر مصدر المنافسة بين عروض الموردين بـ ${N(L.comp.v)} جنيه (${pct(L.comp.v, T)})، وبعدها خصم سعر القائمة لكحك بسكو ${N(L.list.v)}، ثم ${esc(L.rate.k)} ${N(L.rate.v)}.`",
  "{t: `أكبر مصادر الوفر: ${[...P.lines].sort((a, b) => b.v - a.v).slice(0, 3).map(l => `${SHORTL[l.id] || esc(l.k)} ${N(l.v)} جنيه (${pct(l.v, T)})`).join('، ثم ')}.`"),
 ("خصم كحك بسكو ${N(bisR().sav)}", "خصم سعر القائمة ${N(L.list.v)}"),
 ('<h3>المنافسة بين العروض أكبر مصدر للوفر بـ <b class="n">${f0(L.comp.v)}</b> جنيه</h3>', '<h3>${SHORTL[TOPL.id]} أكبر مصدر للوفر بـ <b class="n">${f0(TOPL.v)}</b> جنيه</h3>'),
 ("من الوفر مدعوم بمستند مباشر، والمنافسة أكبر مصدر له`", "من الوفر مدعوم بمستند مباشر، وأكبر مصدر له ${SHORTL[TOPL.id]}`"),
 ("['تحليل SWOT · مبدئي لحين المطابقة', `المنافسة أكبر مصدر للوفر،", "['تحليل SWOT · بعد المطابقة الكاملة', `${SHORTL[TOPL.id]} أكبر مصدر للوفر،"),
 ("تحليل SWOT (مبدئي لحين المطابقة):", "تحليل SWOT:"),
 ("أمر لحين استلام عروضها، ويحل المبلغ المؤكد محله ولا يُضاف إليه. تحليل مبدئي على البيانات حتى ${P.data_to}.", "أمر ليس لها ملف في فولدر المعاملات. التحليل بعد المطابقة الكاملة مع ملفات المعاملات، على البيانات حتى ${P.data_to}."),
 ("لحين استلام عروض ${P.sus.est_n} أمر، ويحل المبلغ المؤكد محله ولا يُضاف إليه", "على ${P.sus.est_n} أمر ليس لها ملف في فولدر المعاملات"),
 ("الـ 17 أمر اللي مالهاش ملفات اتطبق عليها نفس النسبة لحين استلام عروضها.", "بعد مطابقة كل الأوامر مع فولدر المعاملات، فاضل ${L.rate.n} أمر مالهاش ملف اتطبق عليها نفس النسبة، والأوامر المباشرة (المادة 20) من غير عروض مالهاش وفر."),
 ("لما توصل عروضها، المبلغ المؤكد يحل محل المقدّر ومايتضافش عليه. ", ""),
 ("q.includes('10.38') || q.includes('10,38')", "q.includes((P.rate * 100).toFixed(2)) || q.includes((P.rate * 100).toFixed(2).replace('.', ','))"),
 ("nego: 'تفاوض مباشر'}", "nego: 'تفاوض مباشر', direct: 'أمر مباشر (المادة 20) · بدون وفر'}"),
 ("if (has('بسكو', 'كحك')) {", "if (has('سدره', 'مولد', 'حلوي')) { const b = P.po_rows.find(p => p.po === '52/2026'); if (b && b.kind === 'list') return {t: `حلوى المولد من سدرة (أمر 52/2026): سعر العبوة في عرض المورد ${N(b.alt_v)} مقابل ${N(b.win_v)} معتمد، بخصم ${N(b.sav)} جنيه (${pct(b.sav, b.alt_v)}).`, o: 'list'}; }\n  if (has('بسكو', 'كحك')) {"),
]
for a, b in R:
    c = s.count(a)
    if c == 0: sys.exit('NOT FOUND: ' + a[:80])
    s = s.replace(a, b)
s = s.replace('أمر لحين استلام عروضها', 'أمر ليس لها ملف في فولدر المعاملات')
import re as _re
# singular wording when only one order is left without a file
s = _re.sub(r"\$\{(L\.rate\.n|P\.sus\.est_n)\} أمر ليس لها ملف", lambda m: "${" + m.group(1) + " === 1 ? 'أمر واحد ليس له ملف' : " + m.group(1) + " + ' أمر ليس لها ملف'}", s)
s = s.replace("فاضل ${L.rate.n} أمر مالهاش ملف اتطبق عليها", "فاضل ${L.rate.n === 1 ? 'أمر واحد ملهوش ملف اتطبق عليه' : L.rate.n + ' أمر مالهاش ملف اتطبق عليها'}")
# VP request (06/12/2026): supplier contracts register, supplier compliance and net savings on the contracts page + assistant answers
_A = 'جنيه في 2026.</p></div>\n  </div></div>`,'
assert s.count(_A) == 1, 'contracts anchor'
s = s.replace(_A, 'جنيه في 2026.</p></div>\n  </div>' + """
  <div class="card"><h3>سجل عقود الموردين</h3><div class="sub">عقود الخدمات المتكررة وحالتها (جنيه شامل الضريبة)</div><div class="scroll"><table class="rc"><tr><th>المورد</th><th>الحالة</th><th>المدة والشروط</th><th>المدفوع 2026</th><th>وفر 2026</th><th>الإجراء القادم</th></tr>${P.contracts_reg.map(r => `<tr><td><b>${esc(r.sup)}</b><div class="note" style="margin:0">${esc(r.svc)}</div></td><td>${esc(r.status)}</td><td>${esc(r.term)}</td><td class="num">${N(r.paid)}<div class="note" style="margin:0">${esc(r.paid_lbl)}</div></td><td class="num"><b>${r.sav ? N(r.sav) : '—'}</b></td><td>${esc(r.nxt)}${r.nxt === 'لا يوجد' ? '' : ' <span class="note">(مقترح)</span>'}</td></tr>`).join('')}</table></div></div>
  <div class="grid g2"><div class="card"><h3>التزام الموردين: <b>صفر</b> غرامات تأخير</h3><p class="note">${esc(P.compliance.t)} ${esc(P.compliance.reg)}</p><p class="note">مؤشر 2027 (مقترح): ${esc(P.compliance.kpi)}، والمستهدف يُحدد بعد قياس خط الأساس.</p></div>
  <div class="card"><h3>صافي الوفر بعد تكاليف الخروج: <b class="n">${f0(P.net.net)}</b> جنيه</h3><p class="note">تكاليف الخروج <span class="n">0</span> جنيه. ${esc(P.net.t)}</p></div></div>
  </div>`,""")
s = s.replace("contracts: 'أرامكس وحورس وأجورا'", "contracts: 'أرامكس وحورس وأجورا وسجل عقود الموردين'")
_Q = "  if (has('كاسبر', 'kasper')) {"
assert s.count(_Q) == 1, 'intent anchor'
s = s.replace(_Q, """  if (has('غرام', 'تأخير', 'التزام الموردين', 'التزام المورد')) return {t: `${esc(P.compliance.t)} ${esc(P.compliance.reg)} ومؤشر التوريد في الموعد يبدأ قياسه 2027.`, o: 'ct', pg: 'contracts'};
  if (has('تكاليف الخروج', 'صافي', 'تكلفة الخروج')) return {t: `صافي الوفر بعد خصم تكاليف الخروج ${N(P.net.net)} جنيه. ${esc(P.net.t)}`, o: 'ct', pg: 'contracts'};
  if (has('سجل العقود', 'عقود الموردين', 'تجديد')) return {t: `سجل عقود الموردين: ${P.contracts_reg.map(r => `${esc(r.sup)} (${esc(r.status)})`).join('، ')}.`, o: 'ct', pg: 'contracts'};
""" + _Q)
for bad in ['لحين', 'مبدئي', '17 أمر', '27 أمر', '10.38']:
    if bad in s: print('LEFT:', bad, s.count(bad))
d = json.dumps(json.load(open(pack, encoding='utf-8')), ensure_ascii=False).replace('</', '<\\/')
s = s.replace('<script id="data">;</script>', '<script id="data">window.DATA = ' + d + ';</script>', 1)
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
