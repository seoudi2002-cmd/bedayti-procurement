"""Shared HTML fragments for the KPI scorecard, measurement basis, SWOT/TOWS and 2027 priorities
(A4 + A3). Reads pack.json via theme. Rebuilt 2026-12-06 after the full transactions folder."""
from theme import E, P, f0

T = P['total']
SU, SW = P['sus'], P['swot']
TAG = '<span class="xtag">مقترح</span>'
QN = {'S': ('نقاط القوة', 'Strengths', 'gn'), 'W': ('نقاط الضعف', 'Weaknesses', 'or'),
      'O': ('الفرص', 'Opportunities', 'gn'), 'T': ('التهديدات', 'Threats', 'or')}

KPI_INTRO = ('تسع مؤشرات بتقيس شغل المشتريات من <span class="n">4</span> زوايا: <b>الوفر</b>، و<b>الالتزام باللائحة</b>، '
             'و<b>المنافسة بين الموردين</b>، و<b>تكلفة الخدمات</b>.')
KPI_FOOT = ('المستهدف مكتوب بس للمؤشرات اللي خطوات <span class="n">2027</span> حددت لها رقم: تغطية <span class="n">85%</span> '
            'من المدفوعات بأوامر شراء، وكشف مقارنة بثلاث عروض لكل أمر حسب لائحة المشتريات والأعمال. السهم الأخضر معناه إن المؤشر اتحرك في الاتجاه الصح.')


def kpi_cards(cls='xk3'):
    o = []
    for k in P['kpi']:
        cmp = ''
        if k['_c']:
            lab, val, chg, good = k['_c']
            cmp = f'<div class="xcmp"><span>{E(lab)}: <span class="n">{val}</span></span><b class="{"up" if good else "dn"}">{k["_ar"]} <span class="n">{chg.split(" ")[0]}</span> {" ".join(chg.split(" ")[1:])}</b></div>'
        elif k.get('sub'):
            cmp = f'<div class="xcmp"><b class="nt">{E(k["sub"])}</b></div>'
        tgt = ''
        if k['_t']:
            p = max(0, min(1, k['_p'] or 0))
            tgt = f'<div class="xtg"><span>مستهدف 2027: <span class="n">{k["_t"]}</span></span><span><span class="n">{p*100:.0f}%</span> من المستهدف</span></div><div class="xbar"><i style="width:{p*100:.0f}%"></i></div>'
        o.append(f'<div class="xkc"><div class="xkl">{E(k["k"])}</div><div class="xkv"><span class="n">{k["_v"]}</span>{(" <small>" + E(k["_u"]) + "</small>") if k["_u"] else ""}</div>{cmp}{tgt}<div class="xkn">{E(k["note"])}</div></div>')
    return f'<div class="{cls}">' + ''.join(o) + '</div>'


def kpi_strip():
    o = []
    for k in P['kpi']:
        sub = ''
        if k['_c']:
            lab, val, chg, good = k['_c']
            sub = f'<b class="{"up" if good else "dn"}">{k["_ar"]} <span class="n">{chg.split(" ")[0]}</span> {" ".join(chg.split(" ")[1:])}</b> مقابل {E(lab)}'
        elif k['_t']:
            sub = f'مستهدف 2027: <span class="n">{k["_t"]}</span>'
        elif k.get('sub'):
            sub = E(k['sub'])
        o.append(f'<div class="xks"><div class="xkl">{E(k["k"])}</div><div class="xkv"><span class="n">{k["_v"]}</span>{(" <small>" + E(k["_u"]) + "</small>") if k["_u"] else ""}</div><div class="xkss">{sub}</div></div>')
    return '<div class="xstrip">' + ''.join(o) + '</div>'


SUS_INTRO = ('يجيب هذا الجزء عن أربعة أسئلة: <b>ما مصادر الوفر، وما درجة موثوقية قياسه، وما الذي يمكن أن يتكرر، وما أولويات المشتريات للمرحلة القادمة</b>. '
             f'جميع الأرقام عن الفترة <span class="n">1/1</span> – <span class="n">30/11/2026</span>، ونسبها من إجمالي الوفر المعلن <span class="n">{f0(T)}</span> جنيه ما لم يُذكر غير ذلك.')
SUS_FOOT = ('الوفر المتكرر وغير المتكرر والمقدّر صفات مختلفة وليست فئات منفصلة؛ فقد يكون الأمر الواحد لمرة واحدة ومقدّرًا في آن واحد. '
            'لذلك قُسّم الجدول أعلاه على أساس القياس فقط، وأُدرج التكرار عمودًا مستقلًا.')


def basis_table():
    rows = ''.join(
        f'<tr><td><b>{E(b["k"])}</b><div class="xbs">{E(b["d"])}</div></td><td class="num">{f0(b["v"])}</td>'
        f'<td class="num">{b["v"] / T * 100:.1f}%</td><td class="{"xev" if b["ev"] == "مستند مباشر" else "xes"}">{E(b["ev"])}</td><td>{E(b["rec"])}</td></tr>'
        for b in P['basis'])
    d = SU['doc_sh'] * 100
    return f'''<div class="card xbasis"><h3>أساس قياس كل جنيه في الإجمالي</h3><div class="sub">لكل بند وفر أساس قياس واحد، فالفئات غير متداخلة ومجموعها = الإجمالي</div>
<table class="tb xbt"><tr><th>أساس القياس</th><th>الوفر</th><th>النسبة</th><th>نوع الإثبات</th><th>التكرار</th></tr>{rows}
<tr class="tr"><td>الإجمالي</td><td class="num">{f0(T)}</td><td class="num">100%</td><td colspan="2"></td></tr></table>
<div class="xdbar"><i style="width:{d:.1f}%"></i><u style="width:{SU["own_sh"] * 100:.1f}%"></u><b style="width:{SU["est_sh"] * 100:.1f}%"></b></div>
<div class="xdlg"><span><i class="d"></i>مدعوم بمستند مباشر <span class="n">{f0(SU["doc"])}</span> (<span class="n">{d:.1f}%</span>)</span><span><i class="o"></i>تكلفة تم تجنبها بعقد حورس (حساب معلن) <span class="n">{f0(SU["own"])}</span> (<span class="n">{SU["own_sh"] * 100:.1f}%</span>)</span><span><i class="e"></i>{E(SU["est_lbl"])} <span class="n">{f0(SU["est"])}</span> (<span class="n">{SU["est_sh"] * 100:.1f}%</span>)</span></div></div>'''


def method_notes():
    return '<div class="xmn">' + ''.join(f'<div class="xmi"><b>{E(m["h"])}</b><p>{E(m["t"])}</p></div>' for m in P['method_notes']) + '</div>'


def swot_quad(q, full=True):
    t, en, c = QN[q]
    items = SW[q]
    if not items:
        body = '<p class="xnone">لا توجد نقطة جوهرية مثبتة في البيانات الحالية.</p>'
    else:
        body = ''.join(
            f'<div class="xsi"><div class="xsh"><b>{E(x["h"])}</b><span><span class="n xfig">{E(x["fig"])}</span> {E(x["figs"])}</span></div>'
            + (f'<p><em>الدليل:</em> {E(x["ev"])}</p>' if full else '')
            + f'<p><em>لماذا يهم:</em> {E(x["why"])}</p>'
            + (f'<div class="xsrc">المصدر: {E(x["src"])}</div>' if full else '') + '</div>' for x in items)
    return f'<div class="xq {c}"><div class="xqh"><span>{t}</span><em>{en}</em></div>{body}</div>'


def swot_grid(full=True):
    return '<div class="xsw">' + ''.join(swot_quad(q, full) for q in 'SWOT') + '</div>'


SWOT_FOOT = ('هذا التصنيف نهائي، مبني على البيانات حتى <span class="n">30/11/2026</span> بعد المطابقة الكاملة مع فولدر المعاملات (<span class="n">06/12/2026</span>). '
             'التقدير المتبقي وتركّز الوفر في أوامر قليلة <b>ملاحظات قياس وليست نقاط ضعف</b>، ومكانها صفحة أساس القياس. نقطة الضعف المسجلة مستندة إلى مذكرات المالية وتأكيد الإدارة، وهي قيد داخلي ذو أثر مباشر.')
PRIO_INTRO = ('تحوّل مصفوفة TOWS تقاطعات التحليل إلى إجراءات، وتُجمع الإجراءات في أولويتين تدمجان الخطوات الأربع السابقة. '
              'ما لم يُعتمد بعد موسوم بـ «<b>مقترح</b>».')


def tows_row():
    return '<div class="xtows">' + ''.join(
        f'<div class="xtw"><div class="xtwh"><b>{t["code"]}</b> {E(t["name"])}<span>أولوية {t["prio"]}</span></div><div class="xtwp">{E(t["pair"])}</div><p>{E(t["act"])}</p></div>'
        for t in P['tows']) + '</div>'


def prio_blocks(compact=False):
    o = []
    for p in P['prio']:
        acts = ''.join(f'<li>{E(a)}</li>' for a in p['acts'])
        kp = ''.join(f'<tr><td><b>{E(k["k"])}</b>' + ('' if compact else f'<div class="xbs">{E(k["den"])}</div>') + f'</td><td class="num">{E(k["now"])}</td><td>{E(k["tgt"])} {TAG}</td></tr>' for k in p['kpis'])
        o.append(f'''<div class="xpr"><div class="xprh"><b class="xid">{p["id"]}</b><div><h4>{E(p["t"])}</h4><div class="xbs">{E(p["merged"])}</div></div></div>
<ul class="xpa">{acts}</ul><div class="xpm"><span><em>المسؤول:</em> {E(p["owner"])} {TAG}</span><span><em>التوقيت:</em> {E(p["timing"])} {TAG}</span></div>
<table class="tb xpk"><tr><th>مؤشر القياس</th><th>الحالي (2026)</th><th>المستهدف</th></tr>{kp}</table></div>''')
    return ''.join(o)


def prio_foot(avoid=False):
    return f'''<div class="xpf{' xpf3' if avoid else ''}"><div><span>الأثر السنوي المتوقع للعقود من 2027</span><b><span class="n">{f0(SU["recur_year"])}</span> جنيه</b><em>حورس + أجورا · أثر سنة كاملة من 2027</em></div>
<div class="tot2"><span>وفر 2026 المعلن</span><b><span class="n">{f0(T)}</span> جنيه</b><em>منه <span class="n">{f0(SU["doc"])}</span> بمستند مباشر و<span class="n">{f0(SU["own"])}</span> وفر حورس المحسوب</em></div>
{"" if not avoid else f'''<div class="xav2"><span>منه تكلفة تم تجنبها بعقد حورس</span><b><span class="n">{f0(P["avoid"]["in_total"])}</span> جنيه</b><em>مقابل شراء وتشغيل نفس الماكينات ذاتيًا · يناير–نوفمبر · سنويًا <span class="n">{m1(P["avoid"]["lo"])} – {m1(P["avoid"]["hi"])}</span> مليون · افتراض سعر الماكينة {P["avoid"]["mp_lo"] // 1000}–{P["avoid"]["mp_hi"] // 1000} ألف</em></div>'''}</div>'''



def vendor_section(compact=False):
    """VP request: supplier contracts register + supplier compliance + net savings after exit costs."""
    R, C, N_ = P['contracts_reg'], P['compliance'], P['net']
    st = {'ساري': 'xev', 'عقد جديد': 'xev', 'منتهي': '', 'بدون عقد': 'xes'}
    rows = ''.join(
        f'<tr><td><b>{E(r["sup"])}</b><div class="xbs">{E(r["svc"])}</div></td><td class="{st.get(r["status"], "")}" style="white-space:nowrap">{E(r["status"])}</td>'
        + ('' if compact else f'<td class="xbs" style="color:var(--ink)">{E(r["term"])}</td>')
        + f'<td class="num">{f0(r["paid"])}' + ('' if compact else f'<div class="xbs">{E(r["paid_lbl"])}</div>') + f'</td><td class="num"><b>{f0(r["sav"]) if r["sav"] else "—"}</b></td>'
        f'<td>{E(r["nxt"])}{" " + TAG if r["nxt"] != "لا يوجد" else ""}</td></tr>' for r in R)
    head = '<tr><th>المورد</th><th>الحالة</th>' + ('' if compact else '<th>المدة والشروط</th>') + '<th>المدفوع 2026</th><th>وفر 2026</th><th>الإجراء القادم</th></tr>'
    return f'''<div class="card"><h3>سجل عقود الموردين{" <small style='font-weight:400;font-size:12px;color:#6b6b6b'>(جنيه شامل الضريبة)</small>" if compact else ""}</h3>{"" if compact else '<div class="sub">عقود الخدمات المتكررة وحالتها (جنيه شامل الضريبة)</div>'}
<table class="tb xbt">{head}{rows}</table></div>
<div class="xvc"><div class="xvb"><span>التزام الموردين</span><b>صفر غرامات تأخير</b><p>{E(C["t"])}{"" if compact else " " + E(C["reg"])}</p>
<p><em>مؤشر 2027:</em> {E(C["kpi"])}، {E(C["kpi_now"])}، والمستهدف يُحدد بعد قياس خط الأساس {TAG}</p></div>
<div class="xvb gn"><span>صافي الوفر بعد خصم تكاليف الخروج</span><b><span class="n">{f0(N_["net"])}</span> جنيه</b><p>تكاليف الخروج: <span class="n">0</span> جنيه. {E(N_["t"])}</p></div>
{avoid_box(compact)}</div>'''


def m1(v):
    return f'{v / 1e6:.1f}'


def avoid_box(compact=False):
    """Cost avoided by the Horus contract vs owning and running the same fleet (user approved 08/12/2026)."""
    A = P['avoid']
    return f'''<div class="xvb xav"><span>تكلفة تم تجنبها بعقد حورس · داخل إجمالي الوفر</span><b><span class="n">{f0(A["in_total"])}</span> جنيه في 2026 <small style="font-size:13px;font-weight:500">(سنويًا <span class="n">{m1(A["lo"])} – {m1(A["hi"])}</span> مليون)</small></b>
<p>{E(A["t"])} الملكية الذاتية <span class="n">{m1(A["own_lo"])} – {m1(A["own_hi"])}</span> مليون في السنة (أحبار ودرامات <span class="n">{m1(A["cons_lo"])} – {m1(A["cons_hi"])}</span> + ماكينات وصيانة <span class="n">{m1(A["fleet_lo"])} – {m1(A["fleet_hi"])}</span>) مقابل عقد حورس <span class="n">{m1(A["horus"])}</span> مليون.</p>
{"" if compact else f"<p>{E(A['method'])}</p>"}<p class="xbs">{E(A["assume"] if not compact else A["assume"].split(". ")[0] + ".")} {E(A["sep"])}</p></div>'''

CSS = '''
.xvc{display:grid;grid-template-columns:1fr 1fr;gap:10px}.xvb{border:1px solid var(--border);border-top:4px solid var(--orange);padding:8px 12px}.xvb.gn{border-top-color:#007a55}.xvb.xav{grid-column:1/-1;border-top-color:var(--gray);background:var(--alt)}.xvb>span{font-size:12px;color:var(--ink-h)}.xvb>b{display:block;font-size:22px;line-height:32px;color:var(--ink)}.xvb.gn>b{color:#007a55}.xvb p{margin:3px 0 0;font-size:11.5px;line-height:18px;color:var(--ink)}.xvb em{font-style:normal;font-weight:700;color:#b5470e}
.xk3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.xkc{border:1px solid var(--border);border-top:4px solid var(--orange);padding:9px 12px;display:flex;flex-direction:column;gap:5px;background:#fff}
.xkl{font-size:12.5px;color:var(--ink-h);font-weight:500;line-height:18px}.xkv{font-size:30px;line-height:40px;font-weight:700;color:var(--ink)}.xkv small{font-size:13px;color:var(--ink-b);font-weight:500}
.xcmp{display:flex;justify-content:space-between;gap:6px;background:#f6f6f6;padding:4px 8px;font-size:11px;color:#6b6b6b;line-height:16px}.xcmp b{font-size:11.5px}.xcmp b.up{color:#007a55}.xcmp b.dn{color:#b5470e}.xcmp b.nt{color:var(--ink);font-weight:500}
.xtg{display:flex;justify-content:space-between;font-size:10.5px;color:var(--ink);line-height:15px}.xbar{height:6px;background:#eee}.xbar i{display:block;height:100%;background:#007a55}
.xkn{margin-top:auto;font-size:10.5px;line-height:15px;color:#6b6b6b;border-top:1px solid #f0f0f0;padding-top:4px}
.xstrip{display:grid;grid-template-columns:repeat(9,minmax(0,1fr));gap:6px}.xks{border:1px solid var(--border);border-top:3px solid var(--orange);padding:6px 8px;background:#fff}
.xks .xkl{font-size:11px;line-height:15px;min-height:30px}.xks .xkv{font-size:20px;line-height:28px}.xkss{font-size:10px;line-height:14px;color:#6b6b6b}.xkss b.up{color:#007a55}.xkss b.dn{color:#b5470e}
.xfoot{background:#f6f6f6;border-right:5px solid var(--gray);padding:9px 12px;font-size:12px;line-height:20px;color:var(--ink)}.xfoot.gn{background:#f3fcf8;border-right-color:var(--green)}
.xintro{margin:0;font-size:13.5px;line-height:23px;color:var(--ink)}.xintro b{color:var(--orange)}
.xbt td{vertical-align:top}.xbs{font-size:10.5px;line-height:15px;color:#6b6b6b;font-weight:400}.xev{color:#007a55;font-weight:700}.xes{color:#b5470e;font-weight:700}
.xdbar{display:flex;height:10px;margin-top:8px}.xdbar i{background:#007a55}.xdbar b{background:#b5470e}.xdbar u{background:#7a7a7a}
.xdlg{display:flex;justify-content:space-between;gap:10px;font-size:11.5px;color:var(--ink);margin-top:4px}.xdlg i{display:inline-block;width:9px;height:9px;margin-left:4px}.xdlg i.d{background:#007a55}.xdlg i.e{background:#b5470e}.xdlg i.o{background:#7a7a7a}
.xmn{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.xmi{border:1px solid var(--border);border-top:3px solid var(--gray);padding:8px 10px}.xmi b{font-size:13px;color:var(--ink)}.xmi p{margin:3px 0 0;font-size:11.5px;line-height:18px;color:var(--ink-b)}
.xsw{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px}
.xq{border:1px solid var(--border);border-top:4px solid #007a55;padding:8px 11px}.xq.or{border-top-color:#b5470e}
.xqh{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:4px}.xqh span{font-size:16px;font-weight:700;color:#007a55}.xq.or .xqh span{color:#b5470e}.xqh em{font:400 11px "Century Gothic",sans-serif;color:#6b6b6b;font-style:normal}
.xsi{padding:5px 0;border-bottom:1px solid #f0f0f0}.xsi:last-child{border:0}
.xsh{display:flex;justify-content:space-between;gap:8px}.xsh b{font-size:13px;line-height:19px;color:var(--ink)}.xsh>span{font-size:10.5px;color:#6b6b6b;text-align:left;flex:none;max-width:42%;line-height:15px}.xfig{font-size:15px;font-weight:700;color:var(--ink)}
.xsi p{margin:2px 0;font-size:11px;line-height:17px;color:var(--ink-b)}.xsi em{font-style:normal;font-weight:700;color:var(--ink)}.xsrc{font-size:10px;color:#6b6b6b}.xnone{font-size:12px;color:var(--ink-b)}
.xtows{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.xtw{border:1px solid var(--border);border-right:4px solid var(--orange);padding:6px 8px}
.xtwh{font-size:12px;font-weight:700;color:var(--ink);line-height:17px}.xtwh b{color:#b5470e}.xtwh span{float:left;font-weight:400;font-size:10px;color:#6b6b6b}.xtwp{font-size:10px;color:#6b6b6b;line-height:14px}.xtw p{margin:3px 0 0;font-size:11px;line-height:16px;color:var(--ink)}
.xpr{border:1px solid var(--border);padding:8px 12px}.xprh{display:flex;gap:10px;align-items:center}.xid{background:var(--orange);color:#fff;width:30px;height:30px;display:flex;align-items:center;justify-content:center;font:700 16px "Century Gothic",sans-serif;flex:none}
.xprh h4{margin:0;font-size:15px;line-height:22px;color:var(--ink)}.xpa{margin:4px 0;padding-right:18px;font-size:11.5px;line-height:17px;color:var(--ink)}
.xpm{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:11px;color:var(--ink);margin-bottom:5px}.xpm em{font-style:normal;font-weight:700;color:#b5470e}
.xtag{display:inline-block;border:1px solid #b5470e;color:#b5470e;font-size:9.5px;line-height:13px;padding:0 4px;margin-right:3px;font-weight:500}
.xpk td{font-size:11.5px}.xpk th{font-size:11px}
.xpf{display:grid;grid-template-columns:1fr 1fr;gap:10px}.xpf.xpf3{grid-template-columns:1fr 1fr 1fr}.xpf>div.xav2{border-top-color:var(--gray);background:var(--alt)}.xpf>div.xav2 b{color:var(--ink)}.xpf>div{border:1px solid var(--border);border-top:4px solid #007a55;padding:8px 12px;display:flex;flex-direction:column}.xpf>div>span{font-size:12px;color:var(--ink-h)}.xpf b{font-size:24px;line-height:34px;color:#007a55}.xpf em{font-style:normal;font-size:11px;color:#6b6b6b}
'''
