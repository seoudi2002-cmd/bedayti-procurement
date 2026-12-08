"""08/12/2026: add the Horus «تكلفة تم تجنبها» card to the contracts page of the built dashboard and refresh its data.
usage: python3 dashboard_dec8_avoid_patch.py <dashboard.html> pack.json <out.html>"""
import sys, json, re
src, pack, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
A = 'esc(P.net.t)}</p></div></div>'
assert s.count(A) == 1, 'net card anchor'
s = s.replace(A, A + """
  <div class="card"><h3>تكلفة تم تجنبها بعقد حورس: <b class="n">${(P.avoid.lo / 1e6).toFixed(1)} – ${(P.avoid.hi / 1e6).toFixed(1)}</b> مليون جنيه في السنة</h3><div class="sub">${esc(P.avoid.t)}</div>
  <div class="scroll"><table class="rc"><tr><th>البند (في السنة)</th><th>أدنى</th><th>أعلى</th></tr>
  <tr><td>الأحبار والدرامات الأصلية حسب الطباعة الفعلية (${P.avoid.n} ماكينة)</td><td class="num">${N(P.avoid.cons_lo)}</td><td class="num">${N(P.avoid.cons_hi)}</td></tr>
  <tr><td>الماكينات موزعة على ${P.avoid.life} سنوات + صيانة ${Math.round(P.avoid.mnt * 100)}%</td><td class="num">${N(P.avoid.fleet_lo)}</td><td class="num">${N(P.avoid.fleet_hi)}</td></tr>
  <tr><td><b>تكلفة الملكية الذاتية</b></td><td class="num"><b>${N(P.avoid.own_lo)}</b></td><td class="num"><b>${N(P.avoid.own_hi)}</b></td></tr>
  <tr><td>تكلفة عقد حورس (شامل الضريبة)</td><td class="num">${N(P.avoid.horus)}</td><td class="num">${N(P.avoid.horus)}</td></tr>
  <tr><td><b>التكلفة التي تم تجنبها</b></td><td class="num"><b>${N(P.avoid.lo)}</b></td><td class="num"><b>${N(P.avoid.hi)}</b></td></tr></table></div>
  <p class="note">${esc(P.avoid.method)} ${esc(P.avoid.assume)} ${esc(P.avoid.sep)}</p></div>""")
Q = "  if (has('تكاليف الخروج'"
assert s.count(Q) == 1, 'intent anchor'
s = s.replace(Q, """  if (has('تجنب', 'أحبار', 'احبار', 'حبر', 'درام', 'ملكية')) return {t: `عقد حورس جنّب الشركة ${N(P.avoid.lo)} – ${N(P.avoid.hi)} جنيه في السنة مقارنة بشراء وتشغيل نفس الماكينات ذاتيًا (ملكية ذاتية ${N(P.avoid.own_lo)} – ${N(P.avoid.own_hi)} مقابل حورس ${N(P.avoid.horus)}). ${esc(P.avoid.assume)} ${esc(P.avoid.sep)}`, o: 'ct', pg: 'contracts'};
""" + Q)
d = json.dumps(json.load(open(pack, encoding='utf-8')), ensure_ascii=False).replace('</', '<\\/')
s, n = re.subn(r'<script id="data">window\.DATA = .*?;</script>', lambda m: '<script id="data">window.DATA = ' + d + ';</script>', s, count=1, flags=re.S)
assert n == 1, 'data block'
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
