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


def frame(kick, title, note=''):
    """Standard content slide: gray masthead with a conclusion headline, colour strip, footer."""
    s = prs.slides.add_slide(BLANK)
    page[0] += 1
    rect(s, 0, 0, SW, 1.38, GR)
    s.shapes.add_picture(str(H / 'src' / 'logo-ar-vertical-white.png'), Inches(0.45), Inches(0.3), height=Inches(0.78))
    text(s, 2.2, 0.2, 10.7, 0.35, kick, 13, YE, True)
    text(s, 2.2, 0.52, 10.7, 0.75, title, 26, WHITE, True, anchor='m')
    strip(s, 1.38)
    text(s, 0.45, 7.05, 6, 0.3, f'{page[0]}', 10, MUTE, align='l')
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
text(s, 3.0, 5.05, 9.8, 0.4, 'الفترة: ' + P['period'] + '  ·  تاريخ الإعداد: 04/12/2026', 14, RGBColor(0xDD, 0xDD, 0xDD))
strip(s, 7.38, 0.12)
notes(s, f'الرسالة الأساسية: إدارة المشتريات وفّرت {f0(T)} جنيه خلال {P["period"]}، أي {pc(T, P["spend"])} من إجمالي المدفوعات اللي مرت على الإدارة.')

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

# ======================================================== 2. executive summary
s = frame('الخلاصة التنفيذية', rich('وفّرنا ', f0(T), ' جنيه في 2026، تعادل ', pc(T, P['spend']), ' من المدفوعات'),
          'أربعة أرقام تلخص السنة. الوفر جاي من مصدرين: المنافسة والتفاوض على أوامر الشراء، وإعادة ترتيب عقود الخدمات.')
kw, gap, x0 = 2.95, 0.2, 0.45
ks = [('إجمالي الوفر 2026', f0(T), f'{pc(T, P["spend"])} من {short(P["spend"])} جنيه', True),
      ('وفر أوامر الشراء', f0(P['g_po']), f'{P["po_sav_n"]} أمر شراء · {pc(P["g_po"], T, 0)} من الوفر', False),
      ('وفر العقود والخدمات', f0(P['g_ct']), 'أرامكس · حورس · أجورا', False),
      ('نسبة وفر المنافسة', f'{P["rate"] * 100:.2f}%', '28 أمر بكشوف مقارنة معتمدة', False)]
for i, (l, v, sb, hl) in enumerate(ks):
    kpi(s, SW - x0 - (i + 1) * kw - i * gap, 1.75, kw, 1.45, l, v, sb, hl)
text(s, 0.45, 3.55, 12.43, 0.4, 'أبرز النتائج', 18, INK, True)
pts = [
    [('المنافسة بين عروض الموردين ', {}), (f'أكبر مصدر للوفر بـ {f0(L["comp"]["v"])} جنيه', {'bold': True, 'color': OR}), (' على 28 أمر شراء، بمتوسط وفر ' + f'{P["rate"] * 100:.2f}%' + ' من قيمة العروض البديلة.', {})],
    [('أكبر وفر في أمر واحد ', {}), (f'{f0(max(p["sav"] for p in P["po_rows"]))} جنيه', {'bold': True, 'color': OR}), (' على تجديد رخص Kaspersky لـ 1,000 مستخدم.', {})],
    [('أرامكس: ', {}), (f'{f0(L["ar_inc"]["v"] + L["ar_sur"]["v"])} جنيه', {'bold': True, 'color': OR}), (f' من تثبيت الأسعار طوال السنة وخفض الرسوم الإضافية، ومتوسط تكلفة الشحنة نزل من {f0(P["ar_per_q1"])} إلى {f0(P["ar_per_after"])} جنيه.', {})],
    [('عقدا حورس وأجورا: ', {}), (f'{short(P["horus"]["year"] + P["agora"]["year"])} جنيه وفر سنوي متكرر', {'bold': True, 'color': OR}), (f'، وعقد حورس الجديد أثره {short(P["horus"]["five"])} جنيه على 5 سنوات.', {})],
    [('شحن أرامكس أقل ', {}), (f'{(1 - P["cmp25"]["aramex26"] / P["cmp25"]["aramex25"]) * 100:.0f}%', {'bold': True, 'color': OR}), (' من نفس شهور 2025، والمدفوعات المغطاة بأوامر شراء ارتفعت من ' + f'{P["cmp25"]["cov25"] * 100:.0f}% إلى {P["cmp25"]["cov26"] * 100:.0f}%.', {})],
]
for i, para in enumerate(pts):
    y = 4.05 + i * 0.58
    rect(s, SW - 0.45 - 0.09, y + 0.1, 0.09, 0.34, OR if i < 2 else GR)
    text(s, 0.45, y, 12.2, 0.55, [para], 15, INK, anchor='m')

# ======================================================== 3. savings by line
s = frame('مصادر الوفر', rich('المنافسة بين العروض أكبر مصدر للوفر بـ ', f0(L['comp']['v']), ' جنيه'),
          'سبعة بنود: ثلاثة من أوامر الشراء (برتقالي) وأربعة من العقود (رمادي). كل بند له طريقة احتساب موثقة في آخر شريحة.')
lines = sorted(P['lines'], key=lambda l: -l['v'])
bar_chart(s, 0.35, 1.65, 8.9, 5.3, [l['k'] for l in lines], [('الوفر', [hu(l['v']) for l in lines])], [OR],
          horizontal=True, gap=45, label_size=12, point_colors=[OR if l['grp'] == 'po' else GR for l in lines])
x = 9.55
rect(s, x, 1.75, 3.33, 1.45, GNB, LINE)
rect(s, x + 3.33 - 0.07, 1.75, 0.07, 1.45, GN)
text(s, x + 0.15, 1.85, 3.0, 0.3, 'إجمالي الوفر 2026', 13, INK2, True)
text(s, x + 0.15, 2.2, 3.0, 0.6, f0(T), 32, INK, True)
text(s, x + 0.15, 2.8, 3.0, 0.3, 'جنيه', 12, MUTE)
for i, (lab, v, c) in enumerate([('أوامر الشراء', P['g_po'], OR), ('العقود والخدمات', P['g_ct'], GR)]):
    yy = 3.5 + i * 1.35
    rect(s, x + 3.33 - 0.07, yy, 0.07, 1.1, c)
    text(s, x + 0.15, yy, 3.0, 0.3, lab, 13, INK2, True)
    text(s, x + 0.15, yy + 0.32, 3.0, 0.5, f0(v), 24, INK, True)
    text(s, x + 0.15, yy + 0.8, 3.0, 0.3, f'{pc(v, T, 0)} من إجمالي الوفر', 11, MUTE)

# ======================================================== 4. monthly
s = frame('الوفر على مدار السنة', rich('يناير الأعلى وفرًا بـ ', short(P['monthly'][0]['po'] + P['monthly'][0]['ct']), ' جنيه، والوفر مستمر كل شهر'),
          'الأوامر محسوبة بتاريخ أمر الشراء، والعقود بشهر الخدمة. يناير عالي بسبب تجديد رخص Kaspersky. ديسمبر يشمل وفر العقود فقط حتى الآن.')
mo = P['monthly']
card_title(s, 0.45, 1.6, 12.43, ['الوفر الشهري (ألف جنيه)'], 'أوامر الشراء + العقود والخدمات')
bar_chart(s, 0.35, 2.3, 12.6, 3.3, M, [('أوامر الشراء', [round(m['po'] / 1e3, 1) for m in mo]), ('العقود والخدمات', [round(m['ct'] / 1e3, 1) for m in mo])],
          [OR, GR], stacked=True, gap=55, fmt='[<10]"";#,##0', label_size=10, legend=True)
ch = s.shapes[-1].chart
for ser in ch.plots[0].series:
    ser.data_labels.font.color.rgb = WHITE
# cumulative strip
cum = [m['cum'] for m in mo]
cw = 12.43 / 12
text(s, 0.45, 5.72, 12.43, 0.3, 'الوفر التراكمي (ألف جنيه)', 12, INK2, True)
for i, v in enumerate(cum):
    xx = SW - 0.45 - (i + 1) * cw
    rect(s, xx + 0.04, 6.05, cw - 0.08, 0.85, SOFT if i < 11 else GNB)
    text(s, xx + 0.04, 6.08, cw - 0.08, 0.3, M[i], 10, MUTE, align='c')
    text(s, xx + 0.04, 6.38, cw - 0.08, 0.45, f0(v / 1e3), 16, INK if i < 11 else RGBColor(0x00, 0x7A, 0x55), True, align='c')

# ======================================================== 5. purchase orders
rate_rows = [p for p in P['po_rows'] if p['kind'] == 'rate']
nego = next(p for p in P['po_rows'] if p['kind'] == 'nego')
s = frame('وفر أوامر الشراء', rich('أوامر الشراء وفّرت ', f0(P['g_po']), ' جنيه، ', pc(P['g_po'], P['po_value']), ' من قيمتها'),
          f'المنافسة: الفرق بين العرض المعتمد وتاني أقل عرض كامل في كشف المقارنة. نفس نسبة المنافسة ({P["rate"] * 100:.2f}%) طُبقت على 17 أمر بقيمة {f0(sum(p["v"] for p in rate_rows))} جنيه. التفاوض: خصم أوجيدا من أول عرض.')
kw = 4.0
for i, (l, v, sb) in enumerate([('المنافسة بين العروض', f0(L['comp']['v']), '28 أمر بكشوف مقارنة'),
                                ('بنفس نسبة المنافسة', f0(L['rate']['v']), f'17 أمر بقيمة {short(sum(p["v"] for p in rate_rows))}'),
                                ('التفاوض المباشر', f0(L['nego']['v']), f'خزائن أوجيدا · خصم {pc(nego["sav"], nego["alt_v"])}')]):
    kpi(s, SW - 0.45 - (i + 1) * kw - i * 0.215, 1.7, kw, 1.35, l, v, sb)
cat = P['by_cat']
card_title(s, 6.75, 3.3, 6.13, ['السوفتوير أكبر بند في الوفر بـ ', f0(cat[0]['sav'])], 'الوفر حسب البند (جنيه)')
bar_chart(s, 6.65, 4.0, 6.3, 2.95, [c['k'] for c in cat], [('الوفر', [hu(c['sav']) for c in cat])], [OR], horizontal=True, gap=40, label_size=11)
sup = P['by_sup'][:7]
card_title(s, 0.45, 3.3, 6.0, [sup[0]['k'] + ' أكبر مورد في الوفر بـ ', f0(sup[0]['sav'])], 'أعلى 7 موردين (جنيه)')
bar_chart(s, 0.35, 4.0, 6.2, 2.95, [c['k'] for c in sup], [('الوفر', [hu(c['sav']) for c in sup])], [GR], horizontal=True, gap=40, label_size=11)

# ======================================================== 6. top 10 POs
top = sorted(P['po_rows'], key=lambda p: -p['sav'])[:10]
s = frame('أكبر أوامر الشراء وفرًا', rich('أكبر 10 أوامر وفّرت ', f0(sum(p['sav'] for p in top)), ' جنيه، ', pc(sum(p['sav'] for p in top), P['g_po'], 0), ' من وفر الأوامر'),
          'الوفر = العرض البديل − العرض المعتمد، أو بنفس نسبة المنافسة للأوامر اللي مالهاش كشف مقارنة محفوظ.')
KIND = {'comp': 'المنافسة', 'rate': 'نفس النسبة', 'nego': 'تفاوض'}
def clip(t, n):
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'
rows = [['الأمر', 'المورد', 'الطلب', 'الطريقة', 'قيمة الأمر', 'العرض البديل', 'الوفر']]
for p in top:
    rows.append([p['po'], clip(p['sup'], 30), clip(p['desc'], 58), KIND[p['kind']], f0(p['v']), f0(p['alt_v']) if p.get('alt_v') else '—', f0(p['sav'])])
rows.append(['الإجمالي', '', '', '', f0(sum(p['v'] for p in top)), '', f0(sum(p['sav'] for p in top))])
table(s, 0.45, 1.7, 12.43, rows, [0.85, 2.6, 4.68, 1.0, 1.1, 1.1, 1.1], size=11, total=True, num_cols=(0, 4, 5, 6), rh=0.42)

# ======================================================== 7. contracts
HO, AG = P['horus'], P['agora']
ar = L['ar_inc']['v'] + L['ar_sur']['v']
s = frame('وفر العقود والخدمات', rich('عقود الخدمات وفّرت ', f0(P['g_ct']), ' جنيه، منها ', f0(ar), ' من أرامكس'),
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

# ======================================================== 8. aramex
A = P['aramex']
s = frame('أرامكس', rich('', f0(ar), ' جنيه وفر على ', f0(P['ar_ship']), ' شحنة في 2026'),
          'تثبيت الأسعار = 10% من كل فاتورة شهرية (الزيادة اللي كانت هتتطبق). خفض الرسوم = (الأجرة الأساسية × نسبة يناير–مارس − الرسوم الفعلية) × 1.14 من أبريل.')
rows = [['الشهر', 'الشحنات', 'الأجرة الأساسية', 'الرسوم الإضافية', 'النسبة', 'الفاتورة', 'تثبيت الأسعار', 'خفض الرسوم', 'الوفر']]
for a in A:
    rows.append([M[a['m'] - 1], f0(a['ship']), f0(a['base']), f0(a['other']), pc(a['ratio'], 1), f0(a['tot']), f0(a['inc']), f0(a['sur']), f0(a['inc'] + a['sur'])])
rows.append(['الإجمالي', f0(P['ar_ship']), f0(sum(a['base'] for a in A)), f0(sum(a['other'] for a in A)), '', f0(P['ar_total']), f0(L['ar_inc']['v']), f0(L['ar_sur']['v']), f0(ar)])
table(s, 0.45, 1.65, 12.43, rows, [1.25, 1.1, 1.5, 1.5, 1.0, 1.5, 1.5, 1.5, 1.58], size=11, total=True, num_cols=tuple(range(1, 9)), rh=0.4)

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

# ======================================================== 10. lasting impact
s = frame('أثر ممتد بعد 2026', rich('', f0(HO['year'] + AG['year']), ' جنيه وفر سنوي متكرر من عقدي حورس وأجورا'),
          'وفر 2026 من العقدين صغير لأنهما بدآ في أكتوبر، لكن الوفر يتكرر كل سنة. عقد حورس ممتد حتى 30/09/2031.')
for i, (t, v, sb, c) in enumerate([('عقد حورس الجديد', HO['year'], 'وفر في السنة · ماكينات التصوير', GR),
                                   ('إنهاء عقد أجورا', AG['year'], 'وفر في السنة · ماكينة المشروبات', GR),
                                   ('الإجمالي السنوي', HO['year'] + AG['year'], 'جنيه وفر متكرر كل سنة', GN)]):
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

# ======================================================== 11. method
s = frame('طريقة الاحتساب', rich('كل جنيه في الوفر له طريقة احتساب ومصدر موثق'),
          'كل الأرقام في العرض مطابقة لملف Excel المرفق (معادلات حية) وللوحة التفاعلية.')
rows = [['البند', 'الوفر', 'الطريقة', 'المصدر']]
for l in P['lines']:
    rows.append([l['k'], f0(l['v']), l['how'], l['proof']])
rows.append(['الإجمالي', f0(T), '', ''])
table(s, 0.45, 1.7, 12.43, rows, [3.0, 1.2, 4.83, 3.4], size=11, total=True, num_cols=(1,), rh=0.55)

# ======================================================== closing
s = prs.slides.add_slide(BLANK)
page[0] += 1
rect(s, 0, 0, SW, 7.5, GR)
s.shapes.add_picture(str(H / 'src' / 'emblem-white.png'), Inches(8.2), Inches(-0.8), height=Inches(9))
ov = rect(s, 0, 0, SW, 7.5, GR)
etree.SubElement(ov.fill._xPr.find(qn('a:solidFill'))[0], qn('a:alpha')).set('val', '90000')
s.shapes.add_picture(str(H / 'src' / 'logo-ar-vertical-white.png'), Inches(0.6), Inches(0.55), height=Inches(1.2))
text(s, 1.0, 1.0, 11.8, 0.45, 'الخلاصة', 18, YE, True)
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
notes(s, 'الختام: الوفر محقق وموثق، وجزء منه متكرر في السنين الجاية. التفاصيل الكاملة في ملف Excel واللوحة التفاعلية.')

# subtle fade between slides
for sl in prs.slides:
    tr = etree.SubElement(sl._element, qn('p:transition'))
    tr.set('spd', 'med')
    etree.SubElement(tr, qn('p:fade'))

out = H / 'out' / 'عرض مجلس الإدارة - وفر المشتريات 2026.pptx'
prs.save(out)
print('saved', out, len(prs.slides), 'slides')
