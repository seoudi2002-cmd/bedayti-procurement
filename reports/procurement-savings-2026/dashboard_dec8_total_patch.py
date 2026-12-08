"""Horus avoided cost moved INSIDE the 2026 total (user, 08/12/2026).
usage: python3 dashboard_dec8_total_patch.py <published dashboard.html> pack.json <out.html>
Swaps the embedded data for the new pack and registers the new line id 'horus_own' in the id-keyed maps."""
import sys, json, re
src, pack, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
P = json.load(open(pack, encoding='utf-8'))
a = s.index('window.DATA = ') + len('window.DATA = ')
b = s.index('</script>', a)
s = s[:a] + json.dumps(P, ensure_ascii=False) + ';' + s[b:] if s[b - 1] == ';' else s[:a] + json.dumps(P, ensure_ascii=False) + s[b:]
R = [
 ("horus: 'printer', agora: 'cup'}", "horus: 'printer', agora: 'cup', horus_own: 'printer'}"),
 ("['agora', 'إنهاء عقد أجورا']]", "['agora', 'إنهاء عقد أجورا'], ['horus_own', 'تكلفة تجنبها عقد حورس']]"),
 ("horus: 'عقد حورس', agora: 'إنهاء عقد أجورا'}", "horus: 'عقد حورس', agora: 'إنهاء عقد أجورا', horus_own: 'تكلفة تم تجنبها بعقد حورس'}"),
 ("horus: () => drawer(", "horus_own: () => drawer('تكلفة تم تجنبها بعقد حورس', `${esc(P.avoid.sep)}`, [{t: 'البند', k: 'k'}, {t: 'القيمة', k: 'v', n: 1}], [{k: 'تكلفة الملكية الذاتية في السنة (الحد الأدنى)', v: P.avoid.own_lo}, {k: 'تكلفة عقد حورس في السنة', v: P.avoid.horus}, {k: 'التكلفة التي تم تجنبها في السنة', v: P.avoid.annual}, {k: 'المضاف لإجمالي 2026 (11 شهرًا)', v: P.avoid.in_total}]),\n  horus: () => drawer("),
 ('<div class="card"><h3>تكلفة تم تجنبها بعقد حورس: <b class="n">${(P.avoid.lo / 1e6).toFixed(1)} – ${(P.avoid.hi / 1e6).toFixed(1)}</b> مليون جنيه في السنة</h3>',
  '<div class="card"><h3>تكلفة تم تجنبها بعقد حورس: <b class="n">${N(P.avoid.in_total)}</b> جنيه داخل إجمالي 2026 (سنويًا ${(P.avoid.lo / 1e6).toFixed(1)} – ${(P.avoid.hi / 1e6).toFixed(1)} مليون)</h3>'),
 ("في السنة مقارنة بشراء وتشغيل نفس الماكينات ذاتيًا", "في السنة مقارنة بشراء وتشغيل نفس الماكينات ذاتيًا، والمضاف منه لإجمالي 2026 ${N(P.avoid.in_total)} جنيه"),
 ("· ${(P.sus.doc_sh * 100).toFixed(1)}%</span><span><i class=\"e\"></i>",
  "· ${(P.sus.doc_sh * 100).toFixed(1)}%</span><span><i class=\"d\" style=\"background:#7a7a7a\"></i>تكلفة تم تجنبها بعقد حورس (حساب معلن) <b class=\"n\">${f0(P.sus.own)}</b> · ${(P.sus.own_sh * 100).toFixed(1)}%</span><span><i class=\"e\"></i>"),
 ("const docW = (SU.doc_sh * 100).toFixed(1);", "const docW = (Math.floor(SU.docc_sh * 1000) / 10).toFixed(1);"),
 ("%</span> من الوفر مدعوم بمستند مباشر، وأكبر مصدر له", "%</span> من الوفر مدعوم بمستند أو حساب معلن، وأكبر مصدر له"),
 ("`باقي الإجمالي <b class=\"n\">${f0(SU.est)}</b>", "`منه <b class=\"n\">${f0(SU.doc)}</b> بمستند مباشر و<b class=\"n\">${f0(SU.own)}</b> تكلفة تجنبها عقد حورس محسوبة بافتراض معلن. باقي الإجمالي <b class=\"n\">${f0(SU.est)}</b>"),
 ("وعقود وفواتير. الباقي ${N(SU.est)} جنيه", "وعقود وفواتير. وتكلفة تم تجنبها بعقد حورس محسوبة بافتراض معلن ${N(SU.own)} جنيه. الباقي ${N(SU.est)} جنيه"),
]
for o, n in R:
    c = s.count(o)
    assert c >= 1, o[:60]
    s = s.replace(o, n)
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
