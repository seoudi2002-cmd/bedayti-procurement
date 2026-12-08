import math
"""Board deck (PowerPoint) for the 2026 procurement savings report, built from pack.json."""
import json, pathlib, copy, re
bidi = lambda t: re.sub(r'(\d[\d,.]*%)', '\u200e\\1\u200e\u200f', str(t))  # keep 5.8% left-to-right in RTL text
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.oxml.ns import qn
from lxml import etree

H = pathlib.Path(__file__).parent
P = json.loads((H / 'pack.json').read_text())
L = {l['id']: l for l in P['lines']}
M = P['months']
T = P['total']
OR, GR, YE, GN = RGBColor(0xDF, 0x5C, 0x16), RGBColor(0x53, 0x56, 0x5A), RGBColor(0xFF, 0xC8, 0x45), RGBColor(0x00, 0xC3, 0x89)
GD = RGBColor(0x00, 0x7A, 0x55)  # dark green for marks/text that must reach 3:1 / 4.5:1
INK, INK2, MUTE, LINE, SOFT, WHITE = RGBColor(0x22, 0x22, 0x22), RGBColor(0x55, 0x55, 0x55), RGBColor(0x80, 0x80, 0x80), RGBColor(0xE3, 0xE3, 0xE3), RGBColor(0xF5, 0xF5, 0xF5), RGBColor(0xFF, 0xFF, 0xFF)
GNB, GREY_LT = RGBColor(0xEC, 0xF9, 0xF3), RGBColor(0xC4, 0xC5, 0xC7)
FONT = 'Arial'
hu = lambda v: math.floor(v + 0.5)  # half-up rounding, same as Excel and the dashboard
f0 = lambda v: f'{hu(v):,}'
pc = lambda a, b, d=1: f'{100 * a / b:.{d}f}%'
def short(v):
    return f'{v / 1e6:.2f}'.rstrip('0').rstrip('.') + ' مليون' if v >= 1e6 else f'{hu(v / 1e3):,} ألف'

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
SW = 13.333


# ---------- low-level helpers
def _font(run, size, bold=False, color=INK):
    run.font.size, run.font.bold, run.font.name = Pt(size), bold, FONT
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rPr.set('lang', 'ar-EG')
    for tag in ('a:latin', 'a:cs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set('typeface', FONT)


def _rtl(p, align):
    p.alignment = {'r': PP_ALIGN.RIGHT, 'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER}[align]
    p._p.get_or_add_pPr().set('rtl', '1')


def text(slide, x, y, w, h, paras, size=14, color=INK, bold=False, align='r', anchor='t', spacing=1.0):
    """paras: str | list of paragraphs; a paragraph is str or list of (text, {size,bold,color}) runs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        _rtl(p, align)
        p.line_spacing = spacing
        runs = [(para, {})] if isinstance(para, str) else para
        for t, o in runs:
            r = p.add_run()
            r.text = bidi(t)
            _font(r, o.get('size', size), o.get('bold', bold), o.get('color', color))
    return tb


def rect(slide, x, y, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb = line
        s.line.width = Pt(0.75)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def strip(slide, y, h=0.06, x=0, w=SW):
    for i, c in enumerate([GN, YE, OR]):
        rect(slide, x + i * w / 3, y, w / 3, h, c)


def notes(slide, t):
    slide.notes_slide.notes_text_frame.text = t


page = [0]
KEYS, FOOT = {}, {}


def tag(key):
    KEYS[key] = prs.slides[-1].slide_id


kas = next(p for p in P['po_rows'] if p['po'] == '4/2026')
MEMO = f'كل 100 جنيه عدّت على المشتريات وفّرت {T / P["spend"] * 100:.1f} جنيه'


def frame(kick, title, note=''):
    """Standard content slide: gray masthead with a conclusion headline, colour strip, footer."""
    s = prs.slides.add_slide(BLANK)
    page[0] += 1
    rect(s, 0, 0, SW, 1.38, GR)
    s.shapes.add_picture(str(H / 'src' / 'logo-ar-vertical-white.png'), Inches(0.45), Inches(0.3), height=Inches(0.78))
    text(s, 2.2, 0.2, 10.7, 0.35, kick, 13, YE, True)
    text(s, 2.2, 0.52, 10.7, 0.75, title, 26, WHITE, True, anchor='m')
    strip(s, 1.38)
    FOOT[s.slide_id] = text(s, 0.45, 7.05, 6, 0.3, '', 10, MUTE, align='l')
    text(s, 6.5, 7.05, 6.4, 0.3, 'إدارة المشتريات · تقرير وفر 2026 · ' + P['period'], 10, MUTE)
    if note:
        notes(s, note)
    return s


def rich(*parts, size=26, color=WHITE, hl=YE):
    """Alternate plain / highlighted segments: rich('وفّرنا ', '887,255', ' جنيه')."""
    return [[(t, {'size': size, 'bold': True, 'color': hl if i % 2 else color}) for i, t in enumerate(parts)]]


def kpi(s, x, y, w, h, label, value, sub, hl=False):
    rect(s, x, y, w, h, GNB if hl else WHITE, LINE)
    rect(s, x, y, w, 0.07, GN if hl else OR)
    text(s, x + 0.15, y + 0.17, w - 0.3, 0.3, label, 12, INK2, True)
    text(s, x + 0.15, y + 0.42, w - 0.3, 0.52, value, 28, INK, True, anchor='m')
    text(s, x + 0.15, y + h - 0.36, w - 0.3, 0.3, sub, 11, MUTE)


def card_title(s, x, y, w, parts, sub=None):
    runs = [(t, {'bold': True, 'color': OR if i % 2 else INK}) for i, t in enumerate(parts)]
    text(s, x, y, w, 0.4, [runs], 17, INK, True)
    if sub:
        text(s, x, y + 0.4, w, 0.3, sub, 11, MUTE)


def table(s, x, y, w, rows, widths, size=11, head_fill=SOFT, total=False, num_cols=(), rh=0.3):
    nr, nc = len(rows), len(rows[0])
    gt = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(rh * nr))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    tblPr.set('rtl', '1')
    tblPr.set('bandRow', '0')
    tblPr.set('firstRow', '0')
    st = tblPr.find(qn('a:tableStyleId'))
    if st is not None:
        st.text = '{5940675A-B579-460E-94D1-54222C63F5DA}'  # "No Style, Table Grid"
    for j, wd in enumerate(widths):
        tbl.columns[j].width = Inches(wd)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(rh)
        head, tot = i == 0, total and i == nr - 1
        for j, v in enumerate(row):
            c = tbl.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.06)
            c.margin_top = c.margin_bottom = Inches(0.02)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = head_fill if head else (OR if tot else WHITE)
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            _rtl(p, 'l' if j in num_cols else 'r')
            r = p.add_run()
            r.text = bidi(v)
            _font(r, size, head or tot, WHITE if tot else (INK2 if head else INK))
            # thin bottom border only
            tcPr = c._tc.get_or_add_tcPr()
            for side in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
                ln = etree.SubElement(tcPr, qn(side))
                if side == 'a:lnB':
                    ln.set('w', str(Pt(2 if head else 0.75)))
                    sf = etree.SubElement(ln, qn('a:solidFill'))
                    etree.SubElement(sf, qn('a:srgbClr')).set('val', 'DF5C16' if head else 'E3E3E3')
                else:
                    ln.set('w', '0')
                    etree.SubElement(ln, qn('a:noFill'))
    return tbl


def chart_fonts(chart, size=11):
    chart.font.size, chart.font.name = Pt(size), FONT
    chart.font.color.rgb = INK2
    defRPr = chart._chartSpace.find('.//' + qn('a:defRPr'))
    if defRPr is not None:
        for tag in ('a:latin', 'a:cs'):
            el = defRPr.find(qn(tag))
            if el is None:
                el = etree.SubElement(defRPr, qn(tag))
            el.set('typeface', FONT)


def bar_chart(s, x, y, w, h, cats, series, colors, horizontal=False, fmt='#,##0', label_size=11,
              stacked=False, gap=60, overlap=None, legend=False, point_colors=None):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    kind = (XL_CHART_TYPE.BAR_STACKED if stacked else XL_CHART_TYPE.BAR_CLUSTERED) if horizontal else \
           (XL_CHART_TYPE.COLUMN_STACKED if stacked else XL_CHART_TYPE.COLUMN_CLUSTERED)
    ch = s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    chart_fonts(ch)
    ch.has_title = False
    ch.has_legend = legend
    if legend:
        ch.legend.position, ch.legend.include_in_layout = XL_LEGEND_POSITION.TOP, False
        ch.legend.font.size = Pt(11)
    va, ca = ch.value_axis, ch.category_axis
    va.has_major_gridlines = False
    va.visible = False
    ca.format.line.color.rgb = LINE
    ca.tick_labels.font.size = Pt(11)
    ca.has_major_gridlines = False
    from pptx.enum.chart import XL_TICK_MARK
    ca.major_tick_mark = XL_TICK_MARK.NONE
    if horizontal:
        ca.reverse_order = True   # first category on top
        va.reverse_order = True   # bars grow right-to-left, labels on the right
    else:
        ca.reverse_order = True   # January on the right (RTL)
    plot = ch.plots[0]
    plot.gap_width = gap
    if overlap is not None:
        plot.overlap = overlap
    for i, ser in enumerate(plot.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = colors[i]
        ser.invert_if_negative = False
        dl = ser.data_labels
        dl.show_value = True
        dl.number_format, dl.number_format_is_linked = fmt, False
        dl.font.size, dl.font.bold = Pt(label_size), True
        dl.font.color.rgb = INK
        if not stacked:
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
    if point_colors:
        for j, c in enumerate(point_colors):
            pt = plot.series[0].points[j]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = c
    return ch


# ======================================================== 1. cover
s = prs.slides.add_slide(BLANK)
page[0] += 1
rect(s, 0, 0, SW, 7.5, GR)
s.shapes.add_picture(str(H / 'src' / 'emblem-white.png'), Inches(-1.2), Inches(-0.6), height=Inches(8.6)).element
pic = s.shapes[-1]
# fade the emblem: python-pptx has no alpha, so add a translucent gray overlay above it
ov = rect(s, 0, 0, SW, 7.5, GR)
ov.fill.fore_color.rgb = GR
sp = ov.fill._xPr.find(qn('a:solidFill'))[0]
etree.SubElement(sp, qn('a:alpha')).set('val', '90000')
s.shapes.add_picture(str(H / 'src' / 'logo-ar-vertical-white.png'), Inches(10.6), Inches(0.55), height=Inches(1.5))
text(s, 4.5, 2.35, 8.3, 0.45, 'تقرير مجلس الإدارة · إدارة المشتريات', 18, YE, True)
text(s, 3.0, 2.85, 9.8, 1.0, 'وفر المشتريات 2026', 48, WHITE, True)
text(s, 2.0, 3.95, 10.8, 1.0, rich('وفّرنا ', f0(T), ' جنيه، تعادل ', pc(T, P['spend']), ' من المدفوعات المُدارة', size=28)[0:1], 28)
text(s, 3.0, 5.05, 9.8, 0.4, 'الفترة: ' + P['period'] + '  ·  البيانات حتى 30/11/2026  ·  تاريخ الإعداد: 04/12/2026', 14, RGBColor(0xDD, 0xDD, 0xDD))
strip(s, 7.38, 0.12)
notes(s, f'الرسالة الأساسية: إدارة المشتريات وفّرت {f0(T)} جنيه خلال {P["period"]}، أي {pc(T, P["spend"])} من إجمالي المدفوعات اللي مرت على الإدارة.')

tag('cover')
# ======================================================== agenda
s = frame('محتوى العرض', rich('ستة محاور في 13 شريحة'), 'ترتيب العرض: الخلاصة أولًا، ثم التفاصيل، وفي الآخر طريقة الاحتساب لمن يريد التحقق.')
AG_ITEMS = [('الخلاصة التنفيذية', 'الأرقام الأربعة الأهم وأبرز النتائج', 3),
            ('مصادر الوفر', 'سبعة بنود، الوفر الشهري والتراكمي', 4),
            ('وفر أوامر الشراء', 'المنافسة والتفاوض، البنود والموردين، أكبر 10 أوامر', 6),
            ('وفر العقود والخدمات', 'أرامكس وحورس وأجورا بالتفصيل الشهري', 8),
            ('المقارنة بـ 2025 والأثر الممتد', 'نفس الشهور في السنتين، والوفر السنوي المتكرر', 10),
            ('طريقة الاحتساب', 'مصدر كل بند ومعادلته', 12)]
for i, (t, d, pg) in enumerate(AG_ITEMS):
    col, row = i % 2, i // 2
    x = SW - 0.45 - (col + 1) * 6.1 - col * 0.23
    y = 1.8 + row * 1.68
    rect(s, x, y, 6.1, 1.45, WHITE, LINE)
    rect(s, x + 6.1 - 0.08, y, 0.08, 1.45, OR if i < 4 else GR)
    text(s, x + 4.85, y + 0.2, 1.05, 1.05, f'{i + 1:02d}', 40, OR if i < 4 else GR, True, align='c', anchor='m')
    text(s, x + 0.9, y + 0.28, 3.95, 0.45, t, 19, INK, True)
    text(s, x + 0.9, y + 0.78, 3.95, 0.4, d, 12, MUTE)
    text(s, x + 0.2, y + 0.5, 0.65, 0.45, f'ص {pg}', 11, MUTE, align='l', anchor='m')

tag('agenda')
# ======================================================== 2. executive summary
s = frame('الخلاصة التنفيذية', rich('وفّرنا ', f0(T), ' جنيه في 2026، تعادل ', pc(T, P['spend']), ' من المدفوعات'),
          'أربعة أرقام تلخص السنة. الوفر جاي من مصدرين: المنافسة والتفاوض على أوامر الشراء، وإعادة ترتيب عقود الخدمات.')
kw, gap, x0 = 2.95, 0.2, 0.45
ks = [('إجمالي الوفر 2026', f0(T), f'منها {f0(P["sus"]["est"])} وفر مقدّر', True),
      ('وفر أوامر الشراء', f0(P['g_po']), f'{P["po_sav_n"]} أمر شراء · {pc(P["g_po"], T, 0)} من الوفر', False),
      ('وفر العقود والخدمات', f0(P['g_ct']), 'أرامكس · حورس · أجورا', False),
      ('نسبة وفر المنافسة', f'{P["rate"] * 100:.2f}%', f'{L["comp"]["n"]} أمر بكشوف مقارنة معتمدة', False)]
for i, (l, v, sb, hl) in enumerate(ks):
    kpi(s, SW - x0 - (i + 1) * kw - i * gap, 1.75, kw, 1.45, l, v, sb, hl)
rect(s, 0.45, 3.38, 12.43, 0.62, GR)
rect(s, SW - 0.45 - 0.1, 3.38, 0.1, 0.62, YE)
memo_runs = [(t, {'bold': True, 'color': YE if i % 2 else WHITE}) for i, t in enumerate(re.split(r'(100|\d+\.\d)', MEMO))]
text(s, 0.8, 3.38, 11.7, 0.62, [memo_runs], 20, WHITE, True, anchor='m')
pts = [
    [('تكلفة تم تجنبها بعقد حورس مقابل شراء وتشغيل نفس الماكينات ذاتيًا: ', {}), (f'{f0(L["horus_own"]["v"])} جنيه', {'bold': True, 'color': OR}), (f' أكبر مصدر للوفر ({short(P["avoid"]["annual"])} جنيه في السنة).', {})],
    [('خصم سعر القائمة في عرض المورد (حلوى المولد من سدرة وكحك بسكو): ', {}), (f'{f0(L["list"]["v"])} جنيه', {'bold': True, 'color': OR}), ('.', {})],
    [('المنافسة بين عروض الموردين: ', {}), (f'{f0(L["comp"]["v"])} جنيه', {'bold': True, 'color': OR}), (f' على {L["comp"]["n"]} أمر بمتوسط وفر ' + f'{P["rate"] * 100:.2f}%' + f'، أكبرها {f0(kas["sav"])} جنيه على رخص Kaspersky.', {})],
    [('أرامكس: ', {}), (f'{f0(L["ar_inc"]["v"] + L["ar_sur"]["v"])} جنيه', {'bold': True, 'color': OR}), (f' من تثبيت الأسعار طوال السنة وخفض الرسوم الإضافية، ومتوسط تكلفة الشحنة نزل من {f0(P["ar_per_q1"])} إلى {f0(P["ar_per_after"])} جنيه.', {})],
    [('عقدا حورس وأجورا: ', {}), (f'{short(P["horus"]["year"] + P["agora"]["year"])} جنيه وفر سنوي متكرر', {'bold': True, 'color': OR}), (f'، وعقد حورس الجديد أثره {short(P["horus"]["five"])} جنيه على 5 سنوات.', {})],
]
for i, para in enumerate(pts):
    y = 4.18 + i * 0.55
    rect(s, SW - 0.45 - 0.09, y + 0.1, 0.09, 0.34, OR if i < 2 else GR)
    text(s, 0.45, y, 12.2, 0.55, [para], 15, INK, anchor='m')

tag('summary')
# ======================================================== 3. savings by line
s = frame('مصادر الوفر', rich('تسع مصادر بنت الـ ', f0(T), ' جنيه'),
          'اقرأ من اليمين: كل عمود بيضيف بند لحد ما نوصل للإجمالي. البرتقالي أوامر شراء، والرمادي عقود وخدمات.')
WF = [('comp', 'المنافسة بين العروض'), ('rate', 'وفر مقدّر'), ('list', 'خصم سعر القائمة'), ('nego', 'تفاوض أوجيدا'),
      ('ar_inc', 'تثبيت أسعار أرامكس'), ('ar_sur', 'خفض رسوم أرامكس'), ('horus', 'عقد حورس الجديد'), ('agora', 'إنهاء عقد أجورا'), ('horus_own', 'تكلفة تجنبها عقد حورس')]
X0, X1, YB, YT = 0.55, 12.78, 6.05, 2.45
n = len(WF) + 1
slot = (X1 - X0) / n
bw = slot * 0.62
sc = (YB - YT) / T
cum = 0.0
for i, (k, lab) in enumerate(WF + [('total', 'إجمالي الوفر 2026')]):
    xr = X1 - i * slot                       # RTL: first column on the right
    xl = xr - (slot + bw) / 2
    v = T if k == 'total' else L[k]['v']
    lo = 0 if k == 'total' else cum
    top, bot = YB - (lo + v) * sc, YB - lo * sc
    col = GD if k == 'total' else (OR if L[k]['grp'] == 'po' else GR)
    rect(s, xl, top, bw, max(bot - top, 0.03), col)
    text(s, xl - 0.3, top - 0.36, bw + 0.6, 0.32, f0(v), 12 if k != 'total' else 15, INK, True, align='c')
    text(s, xl - 0.2, YB + 0.08, bw + 0.4, 0.62, lab, 11, INK2 if k != 'total' else INK, k == 'total', align='c')
    if k != 'total':
        cum += v
        nxt = xl - (slot - bw)               # dashed connector to the next column
        ln = s.shapes.add_connector(1, Inches(xl), Inches(YB - cum * sc), Inches(nxt), Inches(YB - cum * sc))
        ln.line.color.rgb = GREY_LT; ln.line.width = Pt(1); ln.line.dash_style = 4
rect(s, X0, YB, X1 - X0, 0.02, LINE)
# group brackets
for (a, b, lab, v, c) in [(0, 4, 'أوامر الشراء', P['g_po'], OR), (4, 8, 'العقود والخدمات', P['g_ct'], GR)]:
    xr, xl = X1 - a * slot - 0.1, X1 - b * slot + 0.1
    rect(s, xl, 1.72, xr - xl, 0.05, c)
    text(s, xl, 1.8, xr - xl, 0.35, [[(lab + '  ', {'color': INK2, 'bold': True}), (f0(v), {'color': c, 'bold': True})]], 13, align='c')

tag('waterfall')
# ======================================================== 4. monthly
s = frame('الوفر على مدار السنة', rich(f'وفر في كل شهور السنة، و{P["months"][max(P["monthly"], key=lambda m: m["po"] + m["ct"])["m"] - 1]} الأعلى بـ ', short(max(m['po'] + m['ct'] for m in P['monthly']))),
          'الأوامر محسوبة بتاريخ أمر الشراء، والعقود بشهر الخدمة. يناير عالي بسبب تجديد رخص Kaspersky. البيانات حتى 30/11/2026.')
mo = P['monthly']
card_title(s, 0.45, 1.6, 12.43, ['الوفر الشهري (ألف جنيه)'], 'أوامر الشراء + العقود والخدمات')
bar_chart(s, 0.35, 2.3, 12.6, 3.3, M, [('أوامر الشراء', [round(m['po'] / 1e3, 1) for m in mo]), ('العقود والخدمات', [round(m['ct'] / 1e3, 1) for m in mo])],
          [OR, GR], stacked=True, gap=55, fmt='[<10]"";#,##0', label_size=10, legend=True)
ch = s.shapes[-1].chart
for ser in ch.plots[0].series:
    ser.data_labels.font.color.rgb = WHITE
kas = next(p for p in P['po_rows'] if p['po'] == '4/2026')
rect(s, 9.05, 2.75, 0.06, 0.62, OR)
text(s, 6.6, 2.72, 2.4, 0.7, [[('يناير: تجديد رخص Kaspersky', {'bold': True, 'color': INK})], [(f'وحده وفّر {f0(kas["sav"])} جنيه', {'color': OR, 'bold': True})]], 11)
# cumulative strip
cum = [m['cum'] for m in mo]
cw = 12.43 / 12
text(s, 0.45, 5.72, 12.43, 0.3, 'الوفر التراكمي (ألف جنيه)', 12, INK2, True)
for i, v in enumerate(cum):
    xx = SW - 0.45 - (i + 1) * cw
    rect(s, xx + 0.04, 6.05, cw - 0.08, 0.85, SOFT if i < 11 else GNB)
    text(s, xx + 0.04, 6.08, cw - 0.08, 0.3, M[i], 10, MUTE, align='c')
    text(s, xx + 0.04, 6.38, cw - 0.08, 0.45, f0(v / 1e3), 16, INK if i < 11 else RGBColor(0x00, 0x7A, 0x55), True, align='c')

tag('monthly')
# ======================================================== 5. purchase orders
rate_rows = [p for p in P['po_rows'] if p['kind'] == 'rate']
nego = next(p for p in P['po_rows'] if p['kind'] == 'nego')
s = frame('ملحق · وفر أوامر الشراء', rich('أوامر الشراء وفّرت ', f0(P['g_po']), ' جنيه، ', pc(P['g_po'], P['po_value']), ' من قيمتها'),
          f'المنافسة: متوسط العروض المنافسة − العرض المعتمد. وفر مقدّر بنفس النسبة ({P["rate"] * 100:.2f}%) على {'أمر واحد بلا ملف' if L['rate']['n'] == 1 else str(L['rate']['n']) + ' أوامر بلا ملف'} بقيمة {f0(sum(p["v"] for p in rate_rows))} جنيه. خصم القائمة: عرض المورد (سدرة وبسكو). الأمر المباشر 50/2026 بدون وفر. التفاوض: خصم أوجيدا من أول عرض.')
kw = 2.95
for i, (l, v, sb) in enumerate([('المنافسة بين العروض', f0(L['comp']['v']), f'{L["comp"]["n"]} أمر بكشوف مقارنة'),
                                ('وفر مقدّر', f0(L['rate']['v']), ('أمر واحد بلا ملف' if L['rate']['n'] == 1 else f'{L["rate"]["n"]} أوامر بلا ملف') + f' بقيمة {short(sum(p["v"] for p in rate_rows))}'),
                                ('خصم سعر القائمة', f0(L['list']['v']), 'حلوى المولد (سدرة) + كحك بسكو'),
                                ('التفاوض المباشر', f0(L['nego']['v']), f'خزائن أوجيدا · خصم {pc(nego["sav"], nego["alt_v"])}')]):
    kpi(s, SW - 0.45 - (i + 1) * kw - i * 0.21, 1.7, kw, 1.35, l, v, sb)
cat = P['by_cat']
card_title(s, 6.75, 3.3, 6.13, [('هدايا المواسم' if cat[0]['k'].startswith('أخرى') else cat[0]['k']) + ' أكبر بند في الوفر بـ ', f0(cat[0]['sav'])], 'الوفر حسب البند (جنيه)')
bar_chart(s, 6.65, 4.0, 6.3, 2.95, [('هدايا المواسم وأخرى' if c['k'].startswith('أخرى') else c['k']) for c in cat], [('الوفر', [hu(c['sav']) for c in cat])], [OR], horizontal=True, gap=40, label_size=11)
sup = P['by_sup'][:7]
card_title(s, 0.45, 3.3, 6.0, [sup[0]['k'] + ' أكبر مورد في الوفر بـ ', f0(sup[0]['sav'])], 'أعلى 7 موردين (جنيه)')
bar_chart(s, 0.35, 4.0, 6.2, 2.95, [c['k'] for c in sup], [('الوفر', [hu(c['sav']) for c in sup])], [GR], horizontal=True, gap=40, label_size=11)

tag('po')
# ======================================================== 6. top 10 POs
top = sorted(P['po_rows'], key=lambda p: -p['sav'])[:10]
s = frame('ملحق · أكبر أوامر الشراء وفرًا', rich('أكبر 10 أوامر وفّرت ', f0(sum(p['sav'] for p in top)), ' جنيه، ', pc(sum(p['sav'] for p in top), P['g_po'], 0), ' من وفر الأوامر'),
          'الوفر = متوسط العروض المنافسة − العرض المعتمد، أو خصم سعر القائمة، أو بنفس نسبة المنافسة للأوامر اللي مالهاش كشف مقارنة محفوظ.')
KIND = {'comp': 'المنافسة', 'rate': 'نفس النسبة', 'list': 'خصم القائمة', 'nego': 'تفاوض'}
def clip(t, n):
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'
rows = [['الأمر', 'المورد', 'الطلب', 'الطريقة', 'قيمة الأمر', 'أساس المقارنة', 'الوفر']]
for p in top:
    rows.append([p['po'], clip(p['sup'], 30), clip(p['desc'], 58), KIND[p['kind']], f0(p['v']), f0(p['alt_v']) if p.get('alt_v') else '—', f0(p['sav'])])
rows.append(['الإجمالي', '', '', '', f0(sum(p['v'] for p in top)), '', f0(sum(p['sav'] for p in top))])
table(s, 0.45, 1.7, 12.43, rows, [0.85, 2.6, 4.68, 1.0, 1.1, 1.1, 1.1], size=11, total=True, num_cols=(0, 4, 5, 6), rh=0.42)

tag('top10')
# ======================================================== 7. contracts
HO, AG = P['horus'], P['agora']
ar = L['ar_inc']['v'] + L['ar_sur']['v']
s = frame('ملحق · وفر العقود والخدمات', rich('العقود وفّرت ', short(P['g_ct']), '، منها ', short(L['horus_own']['v']), ' من حورس'),
          'أرامكس: الزيادة السنوية 10% لم تُطبق طوال 2026، والرسوم الإضافية انخفضت من أبريل. حورس: عقد جديد لخمس سنوات من أكتوبر. أجورا: إنهاء عقد ماكينة المشروبات من أكتوبر.')
kw = 2.95
for i, (l, v, sb) in enumerate([('تثبيت أسعار أرامكس', f0(L['ar_inc']['v']), 'زيادة 10% لم تُطبق'),
                                ('خفض رسوم أرامكس', f0(L['ar_sur']['v']), 'أبريل – نوفمبر'),
                                ('عقد حورس الجديد', f0(HO['oct_dec']), f'و{short(HO["year"])} في السنة'),
                                ('إنهاء عقد أجورا', f0(AG['saved']), f'و{short(AG["year"])} في السنة')]):
    kpi(s, SW - 0.45 - (i + 1) * kw - i * 0.21, 1.7, kw, 1.35, l, v, sb)
cols = [(9.0, 'أرامكس', [f'تثبيت الأسعار الأساسية على ملحق 15/06/2025 طوال 2026.',
                        f'الرسوم الإضافية نزلت من {pc(P["r_q1"], 1)} من الأجرة في يناير–مارس إلى {pc(P["r_mid"], 1)} من أبريل ثم {pc(P["r_last"], 1)} من أكتوبر.',
                        f'متوسط الشحنة {f0(P["ar_per_q1"])} ← {f0(P["ar_per_after"])} جنيه على {f0(P["ar_ship"])} شحنة.']),
        (4.75, 'حورس (ماكينات التصوير)', ['عقد موقّع 27/09/2026 لخمس سنوات (01/10/2026 – 30/09/2031).',
                        'أسعار 2026 ثابتة: 1,045 و1,870 جنيه للماكينة، والنسخة الزيادة لزيروكس A3 من 3.00 إلى 2.20.',
                        f'زيادة سنوية 9% بدل 10%، وحق إنهاء بإخطار 3 شهور. الأثر: {short(HO["five"])} جنيه على 5 سنوات.']),
        (0.45, 'أجورا (ماكينة المشروبات)', ['إنهاء العقد من أكتوبر 2026.',
                        f'متوسط الفاتورة الشهرية في 2026: {f0(AG["avg"])} جنيه.',
                        f'وفر 2026 (أكتوبر ونوفمبر): {f0(AG["saved"])} جنيه، وفي السنة {f0(AG["year"])} جنيه.'])]
for x, t, bl in cols:
    rect(s, x, 3.3, 3.88, 3.6, WHITE, LINE)
    rect(s, x, 3.3, 3.88, 0.07, GR)
    text(s, x + 0.18, 3.48, 3.5, 0.4, t, 16, INK, True)
    text(s, x + 0.18, 3.95, 3.5, 2.9, [[('•  ', {'color': OR, 'bold': True}), (b, {})] for b in bl], 13, INK2, spacing=1.15)

tag('contracts')
# ======================================================== 8. aramex
A = P['aramex']
s = frame('ملحق · أرامكس', rich('', f0(ar), ' جنيه وفر على ', f0(P['ar_ship']), ' شحنة في 2026'),
          'تثبيت الأسعار = 10% من كل فاتورة شهرية (الزيادة اللي كانت هتتطبق). خفض الرسوم = (الأجرة الأساسية × نسبة يناير–مارس − الرسوم الفعلية) × 1.14 من أبريل.')
rows = [['الشهر', 'الشحنات', 'الأجرة الأساسية', 'الرسوم الإضافية', 'النسبة', 'الفاتورة', 'تثبيت الأسعار', 'خفض الرسوم', 'الوفر']]
for a in A:
    rows.append([M[a['m'] - 1], f0(a['ship']), f0(a['base']), f0(a['other']), pc(a['ratio'], 1), f0(a['tot']), f0(a['inc']), f0(a['sur']), f0(a['inc'] + a['sur'])])
rows.append(['الإجمالي', f0(P['ar_ship']), f0(sum(a['base'] for a in A)), f0(sum(a['other'] for a in A)), '', f0(P['ar_total']), f0(L['ar_inc']['v']), f0(L['ar_sur']['v']), f0(ar)])
table(s, 0.45, 1.65, 12.43, rows, [1.25, 1.1, 1.5, 1.5, 1.0, 1.5, 1.5, 1.5, 1.58], size=11, total=True, num_cols=tuple(range(1, 9)), rh=0.4)

tag('aramex')
# ======================================================== 9. vs 2025
X = P['cmp25']
am = [a for a in X['aramex_by_m'] if a['y25']]
s = frame('مقارنة بـ 2025', rich('شحن أرامكس أقل ', f'{(1 - X["aramex26"] / X["aramex25"]) * 100:.0f}%', ' من نفس شهور 2025'),
          'المقارنة على نفس الشهور في السنتين (10 شهور) من بيان أوامر الشراء ومذكرات الشيكات 2025 وشيت إدارة المشتريات 2026.')
kw = 4.0
for i, (l, v, sb, hl) in enumerate([('فواتير أرامكس (10 شهور)', f'{f0(X["aramex25"] - X["aramex26"])}', f'جنيه أقل · {short(X["aramex25"])} ← {short(X["aramex26"])}', True),
                                    ('انخفاض فاتورة المشروبات الشهرية', f'{(1 - X["agora26"] / X["agora25"]) * 100:.0f}%', f'{f0(X["agora25"])} ← {f0(X["agora26"])} جنيه', False),
                                    ('المدفوعات بأوامر شراء', f'{X["cov26"] * 100:.0f}%', f'مقابل {X["cov25"] * 100:.0f}% في 2025', False)]):
    kpi(s, SW - 0.45 - (i + 1) * kw - i * 0.215, 1.7, kw, 1.35, l, v, sb, hl)
card_title(s, 0.45, 3.3, 12.43, ['فواتير أرامكس الشهرية (ألف جنيه)'])
bar_chart(s, 0.35, 3.75, 12.6, 3.2, [M[a['m'] - 1] for a in am], [('2025', [round(a['y25'] / 1e3) for a in am]), ('2026', [round((a['y26'] or 0) / 1e3) for a in am])],
          [GREY_LT, OR], gap=70, overlap=-5, label_size=10, legend=True)

tag('vs2025')
# ======================================================== 10. lasting impact
s = frame('أثر ممتد بعد 2026', rich('', f0(HO['year'] + AG['year']), ' جنيه وفر سنوي متكرر من عقدي حورس وأجورا'),
          'وفر 2026 من العقدين صغير لأنهما بدآ في أكتوبر، لكن الوفر يتكرر كل سنة. عقد حورس ممتد حتى 30/09/2031.')
for i, (t, v, sb, c) in enumerate([('عقد حورس الجديد', HO['year'], 'وفر في السنة · ماكينات التصوير', GR),
                                   ('إنهاء عقد أجورا', AG['year'], 'وفر في السنة · ماكينة المشروبات', GR),
                                   ('الإجمالي السنوي', HO['year'] + AG['year'], 'جنيه وفر متكرر كل سنة', GD)]):
    x = SW - 0.45 - (i + 1) * 4.0 - i * 0.215
    rect(s, x, 1.9, 4.0, 2.1, GNB if i == 2 else WHITE, LINE)
    rect(s, x, 1.9, 4.0, 0.08, c)
    text(s, x + 0.2, 2.1, 3.6, 0.35, t, 15, INK2, True)
    text(s, x + 0.2, 2.55, 3.6, 0.8, f0(v), 40, INK, True, anchor='m')
    text(s, x + 0.2, 3.45, 3.6, 0.35, sb, 12, MUTE)
rect(s, 0.45, 4.4, 12.43, 2.4, GR)
s.shapes.add_picture(str(H / 'src' / 'emblem-white.png'), Inches(0.2), Inches(4.15), height=Inches(2.9))
ov = rect(s, 0.45, 4.4, 12.43, 2.4, GR)
etree.SubElement(ov.fill._xPr.find(qn('a:solidFill'))[0], qn('a:alpha')).set('val', '88000')
text(s, 3.0, 4.65, 9.6, 0.4, 'عقد حورس على 5 سنوات', 16, YE, True)
text(s, 3.0, 5.1, 9.6, 0.9, rich('', f0(HO['five']), ' جنيه أثر العقد الجديد حتى 30/09/2031', size=30, hl=WHITE, color=WHITE), 30)
text(s, 3.0, 6.0, 9.6, 0.6, 'مقارنة بتجديد العقد القديم بشروطه: زيادة سنوية 10% وسعر النسخة الزيادة 3.00 جنيه.', 13, RGBColor(0xE0, 0xE0, 0xE0))

tag('lasting')
# ======================================================== 11. method
s = frame('ملحق · طريقة الاحتساب', rich('كل بند في الوفر له طريقة احتساب ومصدر واضح'),
          'كل الأرقام في العرض مطابقة لملف Excel المرفق (معادلات حية) وللوحة التفاعلية.')
rows = [['البند', 'الوفر', 'الطريقة', 'المصدر']]
for l in P['lines']:
    rows.append([l['k'], f0(l['v']), l['how'], l['proof']])
rows.append(['الإجمالي', f0(T), '', ''])
table(s, 0.45, 1.65, 12.43, rows, [3.0, 1.2, 4.83, 3.4], size=10, total=True, num_cols=(1,), rh=0.47)

tag('method')
# ======================================================== success stories (before / after)
def story(kick, title, before_t, before, after_t, after, big, big_sub, note):
    s = frame(kick, title, note)
    for j, (hd, items, fill, edge) in enumerate([(before_t, before, SOFT, GREY_LT), (after_t, after, GNB, GN)]):
        x = 7.13 if j == 0 else 0.45
        rect(s, x, 1.7, 5.75, 3.6, fill, LINE)
        rect(s, x + 5.75 - 0.08, 1.7, 0.08, 3.6, edge)
        text(s, x + 0.25, 1.85, 5.3, 0.4, hd, 16, INK2 if j == 0 else RGBColor(0x00, 0x7A, 0x55), True)
        paras = []
        for lab, val in items:
            paras.append([(lab, {'size': 12, 'color': MUTE})])
            paras.append([(val, {'size': 20, 'bold': True, 'color': INK})])
        text(s, x + 0.25, 2.35, 5.3, 2.9, paras, 12, spacing=1.05)
    ar = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(6.27), Inches(3.15), Inches(0.8), Inches(0.6))
    ar.fill.solid(); ar.fill.fore_color.rgb = OR; ar.line.fill.background()
    rect(s, 0.45, 5.5, 12.43, 1.35, GR)
    rect(s, SW - 0.45 - 0.1, 5.5, 0.1, 1.35, YE)
    text(s, 0.8, 5.55, 11.7, 0.7, big, 30, WHITE, True, anchor='m')
    text(s, 0.8, 6.25, 11.7, 0.5, big_sub, 14, RGBColor(0xDD, 0xDD, 0xDD))
    return s

kas = next(p for p in P['po_rows'] if p['po'] == '4/2026')
story('قصة نجاح 1 · المنافسة', rich('أمر واحد وفّر ', f0(kas['sav']), ' جنيه: رخص Kaspersky'),
      'قبل: متوسط العروض المنافسة', [('الموردين', kas['alt']), ('متوسط العرضين', f'{f0(kas["alt_v"])} جنيه'), ('كشف المقارنة', f'{kas["n"]} عروض لنفس المواصفات')],
      'بعد: العرض المعتمد', [('المورد', kas['sup']), ('قيمة الأمر', f'{f0(kas["win_v"])} جنيه'), ('سعر الرخصة', f'{f0(P["cmp25"]["kaspersky26"])} جنيه، نفس سعر 2025 تقريبًا ({P["cmp25"]["kaspersky25"]:,.1f})')],
      rich('وفر ', f0(kas['sav']), ' جنيه = ', pc(kas['sav'], kas['alt_v']), ' من متوسط العروض', size=28, color=WHITE),
      'تجديد 1,000 رخصة Kaspersky Endpoint Security Cloud Plus لمدة سنة · أمر ' + kas['po'],
      f'الرسالة: المنافسة بين 3 عروض لنفس المواصفات وفّرت {short(kas["sav"])} في أمر واحد، وسعر الرخصة فضل زي 2025.')
tag('story1')
story('قصة نجاح 2 · إعادة التفاوض على عقد', rich('عقد حورس الجديد: ', short(HO['five']), ' جنيه على 5 سنوات'),
      'قبل: تجديد العقد القديم بشروطه', [('الزيادة السنوية', '10%'), ('النسخة الزيادة (زيروكس A3)', '3.00 جنيه'), ('حق الإنهاء', 'غير متاح')],
      'بعد: العقد الموقّع 27/09/2026', [('أسعار 2026 ثابتة للماكينة', '1,045 و1,870 جنيه'), ('الزيادة السنوية / النسخة الزيادة', '9% · 2.20 جنيه'), ('المدة وحق الإنهاء', 'حتى 30/09/2031 · إخطار 3 شهور')],
      rich('', f0(HO['year']), ' جنيه وفر كل سنة · ', f0(HO['five']), ' على 5 سنوات', size=28, color=WHITE),
      f'وفر 2026 (أكتوبر ونوفمبر): {f0(HO["oct_dec"])} جنيه، محسوب على أسطول ماكينات 2026.',
      'الرسالة: عقد واحد اتفاوض عليه صح بيوفّر قيمة متكررة لخمس سنين، مع مرونة إنهاء بإخطار 3 شهور.')
tag('story2')
story('قصة نجاح 3 · خفض تكلفة الخدمة', rich('أرامكس: الشحنة من ', f0(P['ar_per_q1']), ' إلى ', f0(P['ar_per_after']), ' جنيه'),
      'قبل: يناير – مارس 2026', [('الرسوم الإضافية من الأجرة', pc(P['r_q1'], 1)), ('متوسط تكلفة الشحنة', f'{f0(P["ar_per_q1"])} جنيه'), ('الزيادة السنوية في العقد', '10% مستحقة في يناير')],
      'بعد: من أبريل 2026', [('الرسوم الإضافية من الأجرة', f'{pc(P["r_mid"], 1)} ثم {pc(P["r_last"], 1)} من أكتوبر'), ('متوسط تكلفة الشحنة', f'{f0(P["ar_per_after"])} جنيه'), ('الأسعار الأساسية', 'ثابتة على ملحق 15/06/2025')],
      rich('', f0(L['ar_inc']['v'] + L['ar_sur']['v']), ' جنيه وفر على ', f0(P['ar_ship']), ' شحنة', size=28, color=WHITE),
      f'تثبيت الأسعار {f0(L["ar_inc"]["v"])} + خفض الرسوم الإضافية {f0(L["ar_sur"]["v"])} جنيه.',
      'الرسالة: نفس الخدمة بتكلفة أقل لكل شحنة، والزيادة السنوية ما اتطبقتش طول 2026.')
tag('story3')

# ======================================================== appendix divider
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, 7.5, GR)
s.shapes.add_picture(str(H / 'src' / 'logo-ar-vertical-white.png'), Inches(0.6), Inches(0.55), height=Inches(1.0))
text(s, 1.0, 2.0, 11.8, 0.9, 'الملحق', 44, WHITE, True)
text(s, 1.0, 2.9, 11.8, 0.45, 'التفاصيل الكاملة لمن يريد الرجوع لأي رقم', 18, YE, True)
text(s, 1.0, 3.6, 11.8, 2.6, [[('•  ', {'color': OR, 'bold': True}), (t, {})] for t in
     ['وفر أوامر الشراء حسب البند والمورد', 'أكبر 10 أوامر شراء وفرًا', 'تفاصيل عقود الخدمات', 'أرامكس شهرًا بشهر', 'طريقة احتساب كل بند ومصدره']], 16, RGBColor(0xEE, 0xEE, 0xEE), spacing=1.3)
strip(s, 7.38, 0.12)
tag('appendix')

# ======================================================== likely questions (hidden, presenter only)
s = frame('ملحق · للمتحدث فقط (شريحة مخفية)', rich('أسئلة متوقعة من المجلس وإجاباتها'),
          'الشريحة دي مخفية: مش هتظهر في وضع العرض، لكنها موجودة لو احتجت ترجع لها.')
rate_rows = [p for p in P['po_rows'] if p['kind'] == 'rate']
bis = next(p for p in P['po_rows'] if p['po'] == '21/2026')
QA = [('إزاي اتحسب وفر المنافسة؟', f'من كشف المقارنة المعتمد: متوسط العروض المنافسة − العرض الفائز، في {L['comp']['n']} أمر. العروض الناقصة (أقل من الفائز) والأعلى منه بأكتر من مرة ونص مش داخلة في المتوسط.'),
      (f'الوفر المقدّر ({f0(L["rate"]["v"])}) جاي منين؟', f'بعد المطابقة الكاملة مع فولدر المعاملات فضل {'أمر واحد ملهوش ملف، فاتطبقت عليه' if L['rate']['n'] == 1 else str(L['rate']['n']) + ' أوامر مالهاش ملف، فاتطبقت عليها'} نسبة المنافسة المحققة ({P["rate"] * 100:.2f}%) على {'قيمته' if L['rate']['n'] == 1 else 'قيمتها'} {f0(sum(p["v"] for p in rate_rows))} جنيه. وخصم سدرة 604,000: عرض المورد 747 جنيه للعلبة والمعتمد 445 على 2,000 علبة.'),
      (f'خصم بسكو {f0(bis["sav"])} ليه محسوب؟', 'عرض بسكو الرسمي في ملف المعاملة: سعر القائمة 590 جنيه للعلبة، والمعتمد 454.30 بعد خصم 23%، على 2,200 علبة.'),
      (f'ليه {T / P["spend"] * 100:.1f}% وعلى أي أساس؟', f'إجمالي الوفر ÷ كل المدفوعات اللي عدّت على المشتريات يناير–نوفمبر ({f0(P["spend"])} جنيه).'),
      ('وفر أرامكس 149,075 محسوب إزاي؟', f'تثبيت الأسعار = 10% من كل فاتورة (الزيادة ما اتطبقتش). خفض الرسوم من أبريل = (الأجرة × {pc(P["r_q1"], 1)} − الرسوم الفعلية) × 1.14.'),
      ('تقرير 2025 قال 8.1 مليون، ليه 2026 أقل؟', '2025 كان سيناريو افتراضي: 12% و8% مضروبين في كل الصرف (40.49 مليون). 2026 وفر محقق محسوب أمر بأمر من كشوف اللجنة والعروض والعقود، فالرقمين مش قابلين للمقارنة.'),
      ('هل الشركة معتمدة على موردين قليلين؟', f'أكبر 3 موردين عندهم {P["top3_sh"] * 100:.0f}% من قيمة الأوامر (نيكست دايمنشن {P["top3"][0]["sh"] * 100:.0f}%). متوسط العروض في كشف المقارنة {P["avg_quotes"]:.1f} عرض لكل أمر. الخطة: موردين بدلاء مؤهلين للبنود الكبيرة.'),
      ('أثر حورس 1.68 مليون محسوب إزاي؟', 'مقارنة 5 سنوات بالعقد الجديد مقابل تجديد القديم بشروطه (زيادة 10% سنويًا، النسخة الزيادة 3.00) على أسطول 2026.')]
for i, (q, a) in enumerate(QA):
    col, row = i % 2, i // 2
    x = SW - 0.45 - (col + 1) * 6.1 - col * 0.23
    y = 1.6 + row * 1.33
    rect(s, x, y, 6.1, 1.24, WHITE, LINE)
    rect(s, x + 6.1 - 0.08, y, 0.08, 1.24, OR)
    text(s, x + 0.2, y + 0.06, 5.7, 0.35, q, 13, INK, True)
    text(s, x + 0.2, y + 0.42, 5.7, 0.8, a, 10.5, INK2, spacing=1.0)
tag('qa')
# ======================================================== procurement regulations (Nov 2024)
RG = P['reg']
s = frame('الالتزام بلائحة المشتريات والأعمال', rich('', f'{RG["q3_sav"] / T * 100:.0f}%', ' من الوفر جه من أوامر بثلاث عروض أو أكتر'),
          'الوفر ده اتحقق بالإجراءات المعتمدة في لائحة المشتريات والأعمال (نوفمبر 2024): الممارسة وطلب العروض ومقارنتها ومذكرة اللجنة، وحدود الاعتماد.')
kw3 = (12.43 - 0.4) / 3
for i, (l, v, sb, hl) in enumerate([('أوامر بثلاث عروض أو أكتر', f'{RG["q3_n"]} أمر', 'ممارسة بكشف مقارنة ومذكرة للجنة', True),
                                    ('وفر هذه الأوامر', f0(RG['q3_sav']), f'{RG["q3_sav"] / T * 100:.0f}% من إجمالي الوفر', False),
                                    ('أوامر فوق 100 ألف (مادة 9)', f'{RG["big_n"]} أمر', f'{RG["big_sh"] * 100:.0f}% من قيمة الأوامر · اعتماد الرئيس التنفيذي', False)]):
    kpi(s, SW - 0.45 - (i + 1) * kw3 - i * 0.2, 1.65, kw3, 1.35, l, v, sb, hl)
cw = (12.43 - 0.2) / 2
for i, a in enumerate(RG['arts']):
    x = SW - 0.45 - cw if i % 2 == 0 else 0.45
    y = 3.2 + (i // 2) * 1.12
    rect(s, x, y, cw, 0.98, WHITE, LINE)
    rect(s, x + cw - 0.09, y, 0.09, 0.98, OR)
    text(s, x + 0.2, y + 0.08, cw - 0.45, 0.36, [[(a['t'] + '  ', {'bold': True}), (a['a'], {'color': OR, 'bold': True, 'size': 12})]], 15, INK, True)
    text(s, x + 0.2, y + 0.48, cw - 0.45, 0.45, a['d'], 12, INK2)
tag('reg')
# ======================================================== next steps
s = frame('الخطوات القادمة', rich('المطلوب: اعتماد ', 'أربع خطوات', ' ترفع الوفر في 2027'),
          'الخطوات دي مبنية على نتائج 2026: توسيع المنافسة، ورفع التغطية، وتجديد العقود بالمنافسة، وتقليل الاعتماد على موردين قليلين.')
for i, n in enumerate(P['next']):
    y = 1.65 + i * 1.02
    rect(s, 0.45, y, 12.43, 0.9, WHITE, LINE)
    rect(s, 12.88 - 0.9, y, 0.9, 0.9, OR)
    text(s, 12.88 - 0.9, y, 0.9, 0.9, str(i + 1), 24, WHITE, True, align='c', anchor='m')
    text(s, 0.7, y + 0.08, 11.0, 0.38, n['t'], 16, INK, True)
    text(s, 0.7, y + 0.46, 11.0, 0.4, n['d'], 12.5, INK2)
notes(s, 'خطوات تنظيمية لزيادة الوفر السنة الجاية، مبنية على اللي اشتغل في 2026.')
tag('next')
# ======================================================== KPI scorecard (main deck slide 8)
SU, SW_ = P['sus'], P['swot']
clean = lambda t: str(t).replace('‎', '').replace('‏', '')
def kwords(k):
    if k['_c']:
        lab, val, chg, good = k['_c']; c = clean(chg)
        w = ('زيادة ' if c.startswith('+') else 'انخفاض ') + c.lstrip('+−-')
        return f'{w} عن {lab} ({clean(val)})', GD if good else OR
    if k['_t']:
        return f'مستهدف 2027: {clean(k["_t"])}', INK2
    return (k.get('sub') or '')[:34], INK2
s = frame('مؤشرات الأداء', rich('تسع مؤشرات · التغطية بأوامر الشراء ', '73%', ' · أرامكس أقل ', '18%'),
          'المستهدف مكتوب بس للمؤشرات اللي خطوات 2027 حددت لها رقم: تغطية 85% من المدفوعات بأوامر شراء، وكشف مقارنة بثلاث عروض لكل أمر.')
cw, chh = (12.43 - 0.4) / 3, 1.62
for i, k in enumerate(P['kpi']):
    x = SW - 0.45 - (i % 3 + 1) * cw - (i % 3) * 0.2
    y = 1.62 + (i // 3) * (chh + 0.14)
    rect(s, x, y, cw, chh, WHITE, LINE); rect(s, x, y, cw, 0.06, OR)
    text(s, x + 0.15, y + 0.12, cw - 0.3, 0.3, k['k'], 12, INK2, True)
    text(s, x + 0.15, y + 0.42, cw - 0.3, 0.5, [[(clean(k['_v']), {'size': 26, 'bold': True}), ((' ' + k['_u']) if k['_u'] else '', {'size': 12, 'color': MUTE})]], 26, INK, True, anchor='m')
    w, c = kwords(k)
    text(s, x + 0.15, y + 0.95, cw - 0.3, 0.3, w, 11.5, c, True)
    text(s, x + 0.15, y + 1.24, cw - 0.3, 0.32, k['note'], 9.5, MUTE)
tag('kpi')
# ======================================================== SWOT (main deck slide 11)
s = frame('تحليل SWOT', rich('', f'{int(SU["docc_sh"] * 1000) / 10:.1f}%', ' من الوفر بمستند أو حساب معلن'),
          'التصنيف نهائي بعد المطابقة الكاملة مع فولدر المعاملات (06/12/2026). التقدير المتبقي وتركّز الوفر ملاحظات قياس وليست نقاط ضعف. الدليل لكل بند في تقرير A4 وملف Excel.')
QN = {'S': ('نقاط القوة', GD), 'W': ('نقاط الضعف', OR), 'O': ('الفرص', GD), 'T': ('التهديدات', OR)}
qw, qh = (12.43 - 0.2) / 2, 2.6
for j, q in enumerate('SWOT'):
    x = SW - 0.45 - qw if j % 2 == 0 else 0.45
    y = 1.6 + (j // 2) * (qh + 0.15)
    t, c = QN[q]
    rect(s, x, y, qw, qh, WHITE, LINE); rect(s, x, y, qw, 0.07, c)
    text(s, x + 0.2, y + 0.12, qw - 0.4, 0.36, t, 16, c, True)
    paras = []
    for it in SW_[q]:
        paras.append([(it['h'] + '  ', {'bold': True, 'size': 12.5}), (f"{it['fig']} {it['figs']}", {'size': 10.5, 'color': MUTE})])
        paras.append([(it['why'][:150] + ('…' if len(it['why']) > 150 else ''), {'size': 10, 'color': INK2})])
    text(s, x + 0.2, y + 0.5, qw - 0.4, qh - 0.55, paras or ['لا توجد نقطة جوهرية مثبتة.'], 11, INK, spacing=1.0)
tag('swot')
# ======================================================== priorities 2027 (main deck slide 12)
s = frame('أولويات 2027', rich('المطلوب: اعتماد ', 'أولويتين', ' تدمجان الخطوات الأربع'),
          'مصفوفة TOWS تحوّل التحليل لإجراءات. المسؤول والتوقيت والمستهدف مقترحة لحين الاعتماد.')
tw = (12.43 - 0.3) / 4
for i, t in enumerate(P['tows']):
    x = SW - 0.45 - (i + 1) * tw - i * 0.1
    rect(s, x, 1.58, tw, 1.12, SOFT, LINE); rect(s, x + tw - 0.07, 1.58, 0.07, 1.12, OR)
    text(s, x + 0.12, 1.62, tw - 0.3, 0.3, [[(t['code'] + ' ', {'bold': True, 'color': OR}), (t['name'], {'bold': True}), (f"  · أولوية {t['prio']}", {'size': 9.5, 'color': MUTE})]], 11, INK)
    text(s, x + 0.12, 1.92, tw - 0.3, 0.78, t['act'], 9.5, INK2)
pw = (12.43 - 0.2) / 2
for i, p_ in enumerate(P['prio']):
    x = SW - 0.45 - pw if i == 0 else 0.45
    rect(s, x, 2.85, pw, 4.1, WHITE, LINE)
    rect(s, x + pw - 0.55, 2.85, 0.55, 0.55, OR)
    text(s, x + pw - 0.55, 2.85, 0.55, 0.55, p_['id'], 20, WHITE, True, align='c', anchor='m')
    text(s, x + 0.15, 2.9, pw - 0.8, 0.45, p_['t'], 15, INK, True, anchor='m')
    paras = [[('•  ', {'color': OR, 'bold': True}), (a, {})] for a in p_['acts']]
    paras.append([('المسؤول: ', {'bold': True, 'color': OR}), (p_['owner'] + ' (مقترح)', {'color': INK2})])
    text(s, x + 0.15, 3.42, pw - 0.3, 1.75, paras, 10, INK, spacing=1.0)
    rows = [['مؤشر القياس', 'الحالي', 'المستهدف (مقترح)']] + [[k['k'], k['now'], k['tgt']] for k in p_['kpis']]
    table(s, x + 0.12, 5.2, pw - 0.24, rows, [3.2, 1.1, pw - 0.24 - 4.3], size=9, rh=0.31)
tag('prio')
# ======================================================== closing
s = prs.slides.add_slide(BLANK)
page[0] += 1
rect(s, 0, 0, SW, 7.5, GR)
s.shapes.add_picture(str(H / 'src' / 'emblem-white.png'), Inches(8.2), Inches(-0.8), height=Inches(9))
ov = rect(s, 0, 0, SW, 7.5, GR)
etree.SubElement(ov.fill._xPr.find(qn('a:solidFill'))[0], qn('a:alpha')).set('val', '90000')
s.shapes.add_picture(str(H / 'src' / 'logo-ar-vertical-white.png'), Inches(0.6), Inches(0.55), height=Inches(1.2))
text(s, 1.0, 1.0, 11.8, 0.45, 'الخلاصة', 18, YE, True)
text(s, 1.0, 2.4, 11.8, 0.45, MEMO, 18, RGBColor(0xEE, 0xEE, 0xEE), True)
text(s, 1.0, 1.5, 11.8, 1.0, rich('', f0(T), ' جنيه وفر محقق في 2026', size=40)[0:1], 40)
for i, (lab, v, sb) in enumerate([('من أوامر الشراء', P['g_po'], f'{P["po_sav_n"]} أمر بالمنافسة والتفاوض'),
                                  ('من العقود والخدمات', P['g_ct'], 'أرامكس · حورس · أجورا'),
                                  ('وفر سنوي متكرر', HO['year'] + AG['year'], 'من عقدي حورس وأجورا كل سنة')]):
    x = SW - 1.0 - (i + 1) * 3.75 - i * 0.28
    rect(s, x + 3.75 - 0.07, 3.0, 0.07, 1.6, [OR, YE, GN][i])
    text(s, x, 3.0, 3.55, 0.35, lab, 14, RGBColor(0xDD, 0xDD, 0xDD), True)
    text(s, x, 3.4, 3.55, 0.75, f0(v), 34, WHITE, True, anchor='m')
    text(s, x, 4.2, 3.55, 0.35, sb, 12, RGBColor(0xC8, 0xC8, 0xC8))
text(s, 1.0, 5.4, 11.8, 0.7, 'شكرًا', 36, WHITE, True)
text(s, 1.0, 6.15, 11.8, 0.4, 'إدارة المشتريات · بدايتي للتمويل متناهي الصغر', 14, RGBColor(0xDD, 0xDD, 0xDD))
strip(s, 7.38, 0.12)
notes(s, 'الختام: الوفر محسوب من كشوف اللجنة والعقود والفواتير، وجزء منه متكرر في السنين الجاية. التفاصيل الكاملة في ملف Excel واللوحة التفاعلية.')

tag('closing')

# ======================================================== supplier contracts register (VP request 06/12/2026)
CR, CP, NT = P['contracts_reg'], P['compliance'], P['net']
s = frame('ملحق · سجل عقود الموردين', rich('صفر غرامات تأخير، وصافي الوفر بعد تكاليف الخروج ', f0(NT['net']), ' جنيه'),
          'سجل العقود المتكررة من فواتير 2026. تكاليف الخروج من أجورا والتحويل لحورس صفر، فالصافي = الإجمالي. مؤشر التوريد في الموعد يبدأ قياسه 2027.')
rows = [['المورد', 'الخدمة', 'الحالة', 'المدة والشروط', 'المدفوع 2026', 'وفر 2026', 'الإجراء القادم']]
for r_ in CR:
    rows.append([r_['sup'], r_['svc'], r_['status'], r_['term'], f0(r_['paid']), f0(r_['sav']) if r_['sav'] else '—', r_['nxt'] + ('' if r_['nxt'] == 'لا يوجد' else ' (مقترح)')])
table(s, 0.45, 1.65, 12.43, rows, [2.0, 1.55, 0.95, 3.3, 1.15, 1.0, 2.48], size=11, num_cols=(4, 5), rh=0.55)
AV = P['avoid']
for x, t, big, body_, col in [(8.83, 'التزام الموردين', 'صفر غرامات تأخير', f"{CP['t']} مؤشر 2027 (مقترح): {CP['kpi']}، والمستهدف يُحدد بعد قياس خط الأساس.", OR),
                               (4.64, 'صافي الوفر بعد خصم تكاليف الخروج', f"{f0(NT['net'])} جنيه", f"تكاليف الخروج 0 جنيه. {NT['t']}", GN),
                               (0.45, 'تكلفة تم تجنبها بعقد حورس (داخل الإجمالي)', f"{f0(AV['in_total'])} جنيه",
                                f"شراء وتشغيل نفس الـ{AV['n']} ماكينة ذاتيًا = {AV['own_lo']/1e6:.1f} – {AV['own_hi']/1e6:.1f} مليون في السنة (أحبار ودرامات حسب الطباعة الفعلية + الماكينات على {AV['life']} سنوات + صيانة {int(AV['mnt']*100)}%) مقابل حورس {AV['horus']/1e6:.1f} مليون. سنويًا {AV['lo']/1e6:.1f} – {AV['hi']/1e6:.1f} مليون (افتراض سعر الماكينة {AV['mp_lo']//1000}–{AV['mp_hi']//1000} ألف)، والمضاف لإجمالي 2026 عن 11 شهرًا.", GR)]:
    rect(s, x, 4.6, 4.05, 2.35, WHITE, LINE)
    rect(s, x, 4.6, 4.05, 0.07, col)
    text(s, x + 0.15, 4.72, 3.75, 0.3, t, 12, INK2, True)
    text(s, x + 0.15, 5.0, 3.75, 0.45, big, 20, col if col == GN else INK, True, anchor='m')
    text(s, x + 0.15, 5.48, 3.75, 1.4, body_, 10, INK2, spacing=1.05)
tag('vendors')

# ---------- final order: 9-slide main deck, then appendix; drop agenda and the separate impact slide
ORDER = ['cover', 'summary', 'waterfall', 'story1', 'story2', 'story3', 'reg', 'kpi', 'monthly', 'vs2025', 'swot', 'prio', 'closing',
         'appendix', 'po', 'top10', 'contracts', 'vendors', 'aramex', 'method', 'qa']
lst = prs.slides._sldIdLst
by_id = {int(e.get('id')): e for e in lst}
for k in ('agenda', 'lasting', 'next'):
    e = by_id[KEYS[k]]
    prs.part.drop_rel(e.get(qn('r:id')))
    lst.remove(e)
for k in ORDER:
    e = by_id[KEYS[k]]
    lst.remove(e); lst.append(e)
assert len(lst) == len(ORDER)
for i, sl in enumerate(prs.slides, 1):
    if sl.slide_id in FOOT:
        r = FOOT[sl.slide_id].text_frame.paragraphs[0].add_run()
        r.text = str(i) if i <= 13 else f'ملحق · {i}'
        _font(r, 10, False, MUTE)
qa = prs.slides[len(ORDER) - 1]
qa._element.set('show', '0')

# subtle fade between slides
for sl in prs.slides:
    tr = etree.SubElement(sl._element, qn('p:transition'))
    tr.set('spd', 'med')
    etree.SubElement(tr, qn('p:fade'))

out = H / 'out' / 'عرض مجلس الإدارة - وفر المشتريات 2026.pptx'
prs.save(out)
print('saved', out, len(prs.slides), 'slides')
