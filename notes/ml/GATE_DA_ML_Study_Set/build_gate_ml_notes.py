import os, re, math, runpy, shutil, html, fitz
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image as RLImage, HRFlowable, KeepTogether
from reportlab.graphics.shapes import Drawing, Line, String, Circle, Rect, Polygon
from pypdf import PdfReader, PdfWriter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
OUTDIR = os.path.join(ROOT, 'notes/ml/GATE_DA_ML_Study_Set')
os.makedirs(OUTDIR, exist_ok=True)
TMP = os.path.join('/tmp', 'gate_ml_figures')
os.makedirs(TMP, exist_ok=True)

FONT = '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
pdfmetrics.registerFont(TTFont('ArialU', FONT))
pdfmetrics.registerFont(TTFont('ArialUB', BOLD))
registerFontFamily('ArialU', normal='ArialU', bold='ArialUB', italic='ArialU', boldItalic='ArialUB')

_FZ_NORM = fitz.Font(fontfile=FONT)
_FZ_BOLD = fitz.Font(fontfile=BOLD)

NAVY = colors.HexColor('#17324D')
TEAL = colors.HexColor('#087E8B')
PALE = colors.HexColor('#EAF3F7')
GOLD = colors.HexColor('#FFF2CC')
INK = colors.HexColor('#263238')
GRAY = colors.HexColor('#596970')
RED = colors.HexColor('#B23A48')
GREEN = colors.HexColor('#2F7D51')

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleML', fontName='ArialUB', fontSize=24, leading=28, textColor=NAVY, alignment=1, spaceAfter=8))
styles.add(ParagraphStyle(name='SubtitleML', fontName='ArialU', fontSize=10, leading=14, textColor=GRAY, alignment=1, spaceAfter=12))
styles.add(ParagraphStyle(name='KickerML', fontName='ArialU', fontSize=8, leading=10, textColor=TEAL, spaceAfter=3))
styles.add(ParagraphStyle(name='H1ML', fontName='ArialUB', fontSize=16, leading=20, textColor=NAVY, spaceBefore=2, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name='H2ML', fontName='ArialUB', fontSize=11, leading=14, textColor=TEAL, spaceBefore=7, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle(name='BodyML', fontName='ArialU', fontSize=9.2, leading=13.2, textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name='SmallML', fontName='ArialU', fontSize=7.7, leading=10, textColor=GRAY, spaceAfter=3))
styles.add(ParagraphStyle(name='FormulaML', fontName='ArialU', fontSize=10, leading=14, textColor=NAVY, alignment=1, spaceBefore=3, spaceAfter=6))
styles.add(ParagraphStyle(name='CellML', fontName='ArialU', fontSize=7.5, leading=10, textColor=INK))
styles.add(ParagraphStyle(name='CellHeadML', fontName='ArialUB', fontSize=7.5, leading=10, textColor=colors.white))
styles.add(ParagraphStyle(name='BoxML', fontName='ArialU', fontSize=8.8, leading=12.2, textColor=INK))

_BOLD_ONLY_MISSING = {'⊙', '∈', '∀', '⇒', 'ℝ'}

def _verify_glyphs(markup, font_name):
    # Check plain text segments; bold-missing symbols must not appear inside ArialUB runs.
    plain = html.unescape(re.sub(r'<[^>]+>', '', markup))
    fz = _FZ_BOLD if font_name == 'ArialUB' else _FZ_NORM
    for ch in plain:
        if ch.isspace():
            continue
        if fz.has_glyph(ord(ch)) == 0:
            raise ValueError(f"Missing glyph {repr(ch)} ({hex(ord(ch))}) in {font_name} for: {markup[:120]}")
    if font_name != 'ArialUB':
        for bseg in re.findall(r'<b>(.*?)</b>', markup, flags=re.S):
            bplain = html.unescape(re.sub(r'<[^>]+>', '', bseg))
            for ch in bplain:
                if ch.isspace():
                    continue
                if _FZ_BOLD.has_glyph(ord(ch)) == 0:
                    raise ValueError(f"Missing glyph {repr(ch)} ({hex(ord(ch))}) inside <b> tag for: {bseg[:120]}")

def P(s, sty='BodyML'):
    _verify_glyphs(s, styles[sty].fontName)
    return Paragraph(s, styles[sty])

def S(x, y, txt, fontName='ArialU', fontSize=8, fillColor=GRAY):
    fz = _FZ_BOLD if fontName == 'ArialUB' else _FZ_NORM
    for ch in txt:
        if not ch.isspace() and fz.has_glyph(ord(ch)) == 0:
            raise ValueError(f"Missing glyph {repr(ch)} ({hex(ord(ch))}) in Drawing String ({fontName}): {txt}")
    return String(x, y, txt, fontName=fontName, fontSize=fontSize, fillColor=fillColor)

def box(txt, bg=PALE):
    t = Table([[P(txt, 'BoxML')]], colWidths=[168*mm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('BOX', (0, 0), (-1, -1), .5, colors.HexColor('#C6D8E0')),
        ('LEFTPADDING', (0, 0), (-1, -1), 9),
        ('RIGHTPADDING', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7)
    ]))
    return t

def bullets(items):
    for item in items:
        story.append(P('• ' + item))

def _unwrap_bold_missing(markup):
    def fix_b(m):
        inner = m.group(1)
        out, buf = [], ''
        for ch in inner:
            if ord(ch) < 128 or _FZ_BOLD.has_glyph(ord(ch)) != 0:
                buf += ch
            else:
                if buf:
                    out.append(f'<b>{buf}</b>')
                    buf = ''
                out.append(ch)
        if buf:
            out.append(f'<b>{buf}</b>')
        return ''.join(out)
    return re.sub(r'<b>(.*?)</b>', fix_b, markup, flags=re.S)

def qbox(src_tag, qas):
    lines = [f'<b>REFRESH QUESTIONS ({src_tag}) — Padhne ke baad turant try karo!</b>']
    for i, (q, a) in enumerate(qas, 1):
        lines.append(f'<b>Q{i}.</b> {q}<br/><font color="#596970"><i>→ Ans:</i> {a}</font>')
    body = _unwrap_bold_missing('<br/>'.join(lines))
    t = Table([[P(body, 'CellML')]], colWidths=[168*mm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F3FF')),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, colors.HexColor('#6D28D9')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#8B5CF6')),
        ('LEFTPADDING', (0, 0), (-1, -1), 7),
        ('RIGHTPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(KeepTogether([t, Spacer(1, 4)]))

def head(kicker, title):
    story.append(P(kicker.upper(), 'KickerML'))
    story.append(P(title, 'H1ML'))
    story.append(HRFlowable(width='100%', thickness=1, color=colors.HexColor('#D7E2E7'), spaceAfter=7))

def table(headers, rows, widths=None):
    data = [[P(str(x), 'CellHeadML') for x in headers]] + [[P(str(x), 'CellML') for x in row] for row in rows]
    if widths is None:
        widths = [168*mm / len(headers)] * len(headers)
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), .4, colors.HexColor('#B9C9D1')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE])
    ]))
    return t

def footer(c, doc):
    c.saveState()
    w, h = A4
    c.setStrokeColor(colors.HexColor('#D8E1E5'))
    c.line(20*mm, 15*mm, w - 20*mm, 15*mm)
    c.setFont('ArialU', 7.5)
    c.setFillColor(GRAY)
    c.drawString(20*mm, 10*mm, 'GATE DA | Machine Learning | Hinglish Concept Notes')
    c.drawRightString(w - 20*mm, 10*mm, str(doc.page))
    c.restoreState()

def newdoc(name, title, subtitle):
    global story, OUT
    story = []
    OUT = os.path.join(OUTDIR, name)
    story.extend([
        Spacer(1, 12*mm),
        P(title, 'TitleML'),
        P(subtitle, 'SubtitleML'),
        box('<b>Kaise padhein:</b> Pehle intuition aur diagram dekho, phir formula derive karo, phir worked example bina dekhe solve karo. Margins mein apne lecture ke shortcuts likho. Yeh ML-only GATE DA pack hai; Statistics ko separate syllabus subject ki tarah yahan cover nahi kiya gaya.', GOLD),
        Spacer(1, 7)
    ])

def savedoc():
    doc = SimpleDocTemplate(
        OUT, pagesize=A4, rightMargin=21*mm, leftMargin=21*mm, topMargin=17*mm, bottomMargin=21*mm,
        title=os.path.basename(OUT).replace('_', ' ').replace('.pdf', ''), author='GATE DA ML Study Notes'
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print('built', OUT)

def add_diagram(d, label):
    story.append(d)
    story.append(P(label, 'SmallML'))

def source_slide(source, page_no, filename, caption):
    doc = fitz.open(os.path.join(ROOT, source))
    page = doc[page_no - 1]
    pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
    img = PILImage.frombytes('RGB', (pix.width, pix.height), pix.samples)
    path = os.path.join(TMP, filename + '.png')
    img.save(path)
    width = 168*mm
    height = width * img.height / img.width
    story.append(RLImage(path, width=width, height=height))
    story.append(P(caption, 'SmallML'))
    story.append(Spacer(1, 5))

def sources(*items):
    story.append(P('References and scope checks', 'H2ML'))
    for item in items:
        story.append(P('• ' + item, 'SmallML'))

YBAR = 'y&#772;'
XBAR = 'x&#772;'

# ==============================================================================
# VOLUME 1: LEARNING FOUNDATIONS AND REGRESSION
# ==============================================================================
newdoc('01_Learning_Foundations_and_Regression.pdf', 'Learning Foundations &amp; Regression', 'GATE DA ML • Concepts, least squares, projection, gradient descent, polynomial, Ridge')
head('Start here', 'What does a model learn?')
story.append(P('Ek dataset mein examples (rows) hote hain. Har row ka input x (features) aur supervised learning mein target y hota hai. Model f(x; θ) input se prediction deta hai; training data par loss kam karne ke liye θ (parameters) choose hote hain.'))
story.append(P('Training loss kam hona final goal nahi. Goal hai naye examples par sahi prediction—isse generalization kehte hain. Isi liye data ko training, validation aur final test roles mein sochte hain. Validation se choices tune hoti hain; test ko baar-baar dekhna test ko bhi training jaisa bana dega.'))
story.append(table(
    ['Question', 'Regression', 'Classification'],
    [
        ['Kya predict karte hain?', 'Continuous number, jaise price', 'Class/label ya class probability'],
        ['Example', 'Agla din ka temperature', 'Email spam hai ya nahi'],
        ['Typical loss', 'Squared error / absolute error', 'Log loss, hinge loss, 0–1 loss']
    ],
    [42*mm, 63*mm, 63*mm]
))
story.append(P('Learning setup ka simple map', 'H2ML'))
story.append(box('<b>Data → model family → loss → optimizer → validation.</b> Model family batata hai kis shape ka function seekh sakte hain; loss batata hai prediction ki galti ko kaise measure karna; optimizer parameters ko kaise badalta hai; validation batata hai ki rule unseen data par bhi kaam kar raha hai ya nahi.'))
story.append(P('Features ko scale karna, train/validation/test split, aur leakage se bachna har model mein important ho sakta hai. Feature ko scale karne ke liye mean/standard deviation use karna ho to ye statistics tools yahan sirf practical prerequisite ke roop mein aayenge; unka alag syllabus yahan nahi padhaya ja raha.', 'SmallML'))
story.append(PageBreak())

head('01 | Regression', 'Simple linear regression: line ko data se kaise seekhte hain?')
story.append(P('One feature x se continuous y predict karna hai. Straight-line model:'))
story.append(P('<b>ŷ = wx + b</b>', 'FormulaML'))
story.append(P('w slope hai: x ek unit badhe to prediction kitna badle (yahan slope positive/negative kuch bhi ho sakta hai). b intercept hai: x=0 par predicted y. Har example ka residual e<sub>i</sub> = y<sub>i</sub> − ŷ<sub>i</sub>. Least squares w, b ko is tarah choose karta hai ki squared residuals ka total chhota ho:'))
story.append(P('<b>RSS = ∑<sub>i</sub> (y<sub>i</sub> − (wx<sub>i</sub> + b))<super>2</super>   ;   MSE = RSS / n</b>', 'FormulaML'))
D = Drawing(440, 125)
D.add(Line(48, 22, 410, 22, strokeColor=GRAY))
D.add(Line(48, 22, 48, 110, strokeColor=GRAY))
for x, y in [(88, 44), (135, 51), (178, 58), (226, 70), (278, 74), (330, 90)]:
    D.add(Circle(x, y, 3.7, fillColor=TEAL, strokeColor=TEAL))
    D.add(Line(x, y, x, 22 + (x - 48) * .19, strokeColor=colors.HexColor('#D99B2B'), strokeWidth=.7))
D.add(Line(52, 32, 390, 98, strokeColor=NAVY, strokeWidth=2))
D.add(S(392, 97, 'fitted line', fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(S(8, 103, 'y', fontName='ArialU', fontSize=8, fillColor=GRAY))
D.add(S(402, 8, 'x', fontName='ArialU', fontSize=8, fillColor=GRAY))
add_diagram(D, 'Dots are observed targets. Vertical segments are residuals; least squares chooses the line that minimizes their squared lengths in total.')
story.append(P('Why square? Positive and negative residuals should not cancel; large misses should count more; and the resulting objective is smooth and easy to optimize. MSE’s square root is not part of least-squares minimization; minimizing MSE and RMSE gives the same best parameters.'))
story.append(P('Closed-form slope and intercept (when x has nonzero variance)', 'H2ML'))
story.append(P(f'<b>w = ∑<sub>i</sub>(x<sub>i</sub> − {XBAR})(y<sub>i</sub> − {YBAR}) / ∑<sub>i</sub>(x<sub>i</sub> − {XBAR})<super>2</super>   ;   b = {YBAR} − w{XBAR}</b>', 'FormulaML'))
story.append(P(f'<b>Always true with an intercept:</b> ∂RSS/∂b = 0 ⇒ ∑<sub>i</sub>(y<sub>i</sub> − ŷ<sub>i</sub>) = 0, so (1) residuals ka sum/mean 0 hota hai, (2) fitted values ka mean ŷ&#772; = {YBAR}, aur (3) fitted line hamesha <b>({XBAR}, {YBAR})</b> se pass hoti hai—chahe {XBAR} ≠ 0 ho!'))
story.append(PageBreak())

head('Worked example', 'Least-squares line: calculate, then check')
story.append(P(f'Data points (1,2), (2,3), (3,5). Means: {XBAR} = 2, {YBAR} = 10/3.'))
story.append(P('<b>w = [(-1)(-4/3) + 0(-1/3) + (1)(5/3)] / [1 + 0 + 1] = 3/2</b>', 'FormulaML'))
story.append(P('b = 10/3 − (3/2)(2) = 1/3. So ŷ = 1.5x + 0.333.'))
story.append(table(['x', 'Actual y', 'Prediction ŷ', 'Residual y − ŷ'], [['1', '2', '11/6', '1/6'], ['2', '3', '10/3', '−1/3'], ['3', '5', '29/6', '1/6']], [25*mm, 42*mm, 50*mm, 51*mm]))
story.append(P('RSS = (1/6)<super>2</super> + (−1/3)<super>2</super> + (1/6)<super>2</super> = 1/6. MSE = RSS/3 = 1/18. Residuals sum to zero (with intercept), a quick sanity check.'))
story.append(box('<b>Exam habit:</b> keep fractions until the final line, check if a question asks RSS, MSE, or RMSE, and remember: uniqueness requires n ≥ d + 1 linearly independent rows (with intercept in R<super>d</super>, minimum n = d + 1 points in general position).'))
qbox('ML Quiz 3 PDF (55_Quiz_3)', [
    ('<b>[Quiz 3 — No Intercept Trap]</b> Linear regression se bias/intercept term hata dein toh kaunsi property FAIL hoti hai? (A) X<sup>T</sup>e = 0 (B) 1<sup>T</sup>e = 0 (i.e. ∑e<sub>i</sub> = 0) (C) e ⊥ ŷ (D) Normal eq X<sup>T</sup>Xθ = X<sup>T</sup>y.',
     '<b>B only!</b> 1-column hatne se <b>∑e<sub>i</sub> = 0 FAIL</b> ho jaata hai; X<sup>T</sup>e = 0 aur e ⊥ ŷ abhi bhi hold karte hain!'),
    ('<b>[Quiz 3 — Valid Residual]</b> Linear regression WITH intercept ke liye residual vector e ke elements ka sum kya hona zaroori hai?',
     '<b>∑e<sub>i</sub> = 0</b>! (Kyunki 1<sup>T</sup>e = 0! Jo residual vector zero sum nahi karta woh valid OLS residual nahi ho sakta.)'),
])
story.append(PageBreak())

head('02 | Multiple regression & Projection', 'Vector form, projection matrix H &amp; orthogonality')
story.append(P('With p features, model: ŷ = β<sub>0</sub> + β<sub>1</sub>x<sub>1</sub> + … + β<sub>p</sub>x<sub>p</sub>. Design matrix X (n×(p+1)) has first column all ones for intercept. Then ŷ = Xβ. Normal equations X<super>T</super>(y − Xβ̂) = 0:'))
story.append(P('<b>β̂ = argmin<sub>β</sub> ‖y − Xβ‖<super>2</super></b>   ⇒   <b>(X<super>T</super>X)β̂ = X<super>T</super>y   ;   if X<super>T</super>X invertible: β̂ = (X<super>T</super>X)<super>-1</super>X<super>T</super>y</b>', 'FormulaML'))
story.append(P('New test prediction (no intercept, X ∈ R<super>n×p</super>, x<sub>new</sub> ∈ R<super>p×1</super>): ŷ<sub>new</sub> = x<sub>new</sub><super>T</super> β̂ = <b>x<sub>new</sub><super>T</super>(X<super>T</super>X)<super>-1</super>X<super>T</super>Y</b>. Hamesha shapes check karo: (1×p)(p×p)(p×n)(n×1) = 1×1!'))
story.append(P('Projection (Hat) Matrix H &amp; Residual Orthogonality (High-yield GATE MSQ)', 'H2ML'))
story.append(P('<b>H = X(X<super>T</super>X)<super>-1</super>X<super>T</super></b>   ⇒   <b>Hy = ŷ , &nbsp; Hŷ = ŷ , &nbsp; (I − H)y = e = y − ŷ</b>', 'FormulaML'))
bullets([
    '<b>Orthogonality:</b> Normal equation X<super>T</super>e = 0 ka matlab residual e = y − ŷ column space col(X) ke perpendicular hai! Isliye <b>e<super>T</super>ŷ = 0</b> aur kisi bhi β ke liye <b>e<super>T</super>X(β̂ − β) = 0</b>.',
    '<b>Idempotent &amp; symmetric:</b> H<super>T</super> = H aur H<super>2</super> = H, isliye Hŷ = H(Hy) = Hy = ŷ (never r!).',
    '<b>Design-matrix X<super>T</super>X shortcut:</b> Jab X ka pehla column all-1s ho, to (X<super>T</super>X)[0,0] = ∑<sub>i=1..n</sub> 1<super>2</super> = <b>n</b> (sample size directly read kar sakte ho!), aur X<super>T</super>y = (X<super>T</super>X)ŵ.',
    '<b>Model capacity inclusion:</b> Model A: y = w<super>2</super>x sirf slopes ≥ 0 bana sakta hai; Model B: y = wx har real slope (w ∈ R) bana sakta hai. B strictly contains A, isliye negative-slope data par B hamesha better ho sakta hai.'
])
story.append(box('<b>Shape &amp; unit traps:</b> Without intercept, line is forced through origin; changing units rescales coefficients; association ≠ causation.'))
qbox('ML Quiz 3 PDF • Multiple Regression', [
    ('<b>[Quiz 3 — Adding Feature x<sub>2</sub>]</b> Model A uses x<sub>1</sub> only; Model B uses x<sub>1</sub>, x<sub>2</sub> (OLS). Which MUST hold? (A) MSE<sub>A</sub> ≥ MSE<sub>B</sub> (B) MSE<sub>A</sub> &gt; MSE<sub>B</sub> strictly (C) θ<sub>1</sub> unchanged.',
     '<b>A only!</b> Extra feature se training MSE badh nahi sakta (worst case θ<sub>2</sub>=0 ⇒ equality!). Strictly less ya θ<sub>1</sub> unchanged guaranteed nahi!'),
    ('<b>[Normal Eq Shape]</b> X is n×d with full column rank d. Hat matrix H = X(X<sup>T</sup>X)<sup>−1</sup>X<sup>T</sup> ki rank, trace aur eigenvalues kya hain?',
     'H ek orthogonal projection matrix onto Col(X) hai: <b>Rank = Trace = d</b>, eigenvalues ∈ <b>{0, 1}</b> (d ones, n−d zeros)!'),
])
story.append(PageBreak())

head('03 | Optimization', 'Gradient descent: move downhill without solving an inverse')
story.append(P('Closed-form least squares is useful, but not always practical. Gradient descent starts with parameters, measures the slope of the loss, then steps opposite that slope. For J(w,b) = 1/(2n)∑<sub>i</sub>(ŷ<sub>i</sub> − y<sub>i</sub>)<super>2</super>:'))
story.append(P('<b>∂J/∂w = (1/n)∑<sub>i</sub>(ŷ<sub>i</sub> − y<sub>i</sub>)x<sub>i</sub>   ;   ∂J/∂b = (1/n)∑<sub>i</sub>(ŷ<sub>i</sub> − y<sub>i</sub>)</b>', 'FormulaML'))
story.append(P('<b>w ← w − η ∂J/∂w   ;   b ← b − η ∂J/∂b</b>', 'FormulaML'))
story.append(P('η is learning rate. Too small = progress slow; too large = jump past the valley or diverge. Features with wildly different scales make the loss contour stretched, so scaling often helps.'))
D = Drawing(440, 110)
D.add(Line(35, 15, 410, 15, strokeColor=GRAY))
D.add(Line(45, 18, 115, 39, strokeColor=TEAL, strokeWidth=2))
D.add(Line(115, 39, 186, 60, strokeColor=TEAL, strokeWidth=2))
D.add(Line(186, 60, 254, 73, strokeColor=TEAL, strokeWidth=2))
D.add(Line(254, 73, 310, 79, strokeColor=TEAL, strokeWidth=2))
D.add(Line(310, 79, 342, 81, strokeColor=TEAL, strokeWidth=2))
for x, y in [(45, 18), (115, 39), (186, 60), (254, 73), (310, 79), (342, 81)]:
    D.add(Circle(x, y, 4, fillColor=RED, strokeColor=RED))
D.add(S(50, 94, 'start', fontName='ArialU', fontSize=8, fillColor=GRAY))
D.add(S(330, 91, 'minimum', fontName='ArialU', fontSize=8, fillColor=GRAY))
add_diagram(D, 'Each update follows the local downhill direction. In two parameters, think of a bowl-shaped surface and a point walking toward its bottom.')
story.append(table(['Method', 'What gets updated per step?', 'Time Complexity &amp; Feel'], [['Closed Form (Normal Eq)', '(X<super>T</super>X)<super>-1</super>X<super>T</super>y in one shot', 'O(d<super>2</super>n + d<super>3</super>) — slow when d is large'], ['Batch GD', 'All n training examples per step', 'O(ndT) for T steps; smooth, stable'], ['Stochastic GD (SGD)', '1 example per step', 'O(dT); fast per step, noisy zig-zag'], ['Mini-batch GD', 'B examples per step (e.g. 32)', 'Vectorized compromise; lower noise']], [36*mm, 62*mm, 70*mm]))
story.append(P('One-point update: J=½(wx−y)<super>2</super>, x=1, y=2, w=0. Gradient (wx−y)x = −2. With η=0.1, w<sub>new</sub> = 0 − 0.1(−2) = 0.2. Error shrinks from 2 to 1.8. Do not change the sign: subtract the gradient.'))
story.append(box('<b>Feature Scaling &amp; Log-Linearization (Sir’s Exam Notes):</b><br/>• <b>Scaling x by c (y unchanged):</b> In OLS, if w* is optimal for X, then <b>w*/c</b> is optimal for c·X (predictions stay identical: OLS is scale-invariant!).<br/>• <b>Regularized models (Ridge &amp; LASSO) are NOT scale-invariant:</b> Always standardize features x′ = (x−μ)/σ before Ridge/LASSO so large-scale features don’t dominate.<br/>• <b>Power-law linearization:</b> y = c·x<super>β</super> ⇒ log y = log c + β log x (linear in θ<sub>0</sub> = log c, θ<sub>1</sub> = β!).'))
qbox('Annotated Notes • L9 GD/SGD &amp; Quiz 3', [
    ('<b>[GD Update Count]</b> N = 1000 points, batch size = 200, 5 epochs. Total weight updates kitne honge for (a) Batch GD, (b) Mini-batch GD, (c) SGD?',
     '(a) Batch: 1×5 = <b>5</b>. (b) Mini-batch: ⌈1000/200⌉×5 = <b>25</b>. (c) SGD: 1000×5 = <b>5000</b>!'),
    ('<b>[Quiz 3 — Learning Rate]</b> Convex quadratic par learning rate α bahut bada rakhne se Gradient Descent kya karega?',
     'Minimum ko overshoot karke <b>oscillate ya diverge</b> karega! (Tiny α = slow convergence; too large α = divergence.)'),
])
story.append(PageBreak())

head('04 | Model capacity & Regularization', 'Polynomial features, Ridge invertibility &amp; LASSO comparison')
story.append(P('Polynomial regression y = θ<sub>1</sub>x<super>3</super> + θ<sub>2</sub>x<super>2</super> + θ<sub>3</sub>x + θ<sub>4</sub> <b>still linear regression hai</b> kyunki model parameters θ mein linear hai! Training loss degree d+1 par kabhi degree d se zyada nahi ho sakti, par test loss zaroor badh sakta hai (overfitting).'))
story.append(P('Ridge Regression Closed-Form &amp; Invertibility (Critical Exam Result)', 'H2ML'))
story.append(P('<b>min<sub>w</sub> ½‖Xw − y‖<super>2</super> + (λ/2)‖w‖<super>2</super></b>   ⇒   <b>ŵ<sub>ridge</sub> = (X<super>T</super>X + λI)<super>-1</super> X<super>T</super>y</b>', 'FormulaML'))
bullets([
    '<b>Always invertible for λ &gt; 0:</b> X<super>T</super>X sirf PSD hai (agar X mein null space ya collinear columns hon ya n &lt; d, to X<super>T</super>X invertible NAHI hota). Par λI (λ &gt; 0) add karne par har eigenvalue μ<sub>i</sub> ban jata hai μ<sub>i</sub> + λ &gt; 0 ⇒ <b>(X<super>T</super>X + λI) strictly positive definite aur hamesha invertible!</b>',
    '<b>Limits:</b> λ = 0 → ordinary linear regression; λ → ∞ → ŵ<sub>ridge</sub> → 0.',
    f'<b>Intercept penalized vs not (Quiz Trap!):</b> Agar intercept θ<sub>0</sub> bhi penalize ho, to λ → ∞ par saare θ<sub>k</sub> → 0 ⇒ <b>ŷ → 0</b>. Agar intercept θ<sub>0</sub> penalize NA ho, to slopes θ<sub>1..p</sub> → 0 aur θ<sub>0</sub> minimize karta hai ∑(y<sub>i</sub> − θ<sub>0</sub>)<super>2</super> ⇒ θ<sub>0</sub> = {YBAR} ⇒ <b>ŷ → {YBAR}</b>!',
    '<b>Ridge (L2) vs LASSO (L1) on collinear/large λ:</b> LASSO loss ||Xw−y||<super>2</super> + λ||w||<sub>1</sub> <b>kabhi</b> Ridge loss ||w||<sub>2</sub><super>2</super> jaisa nahi banta, chahe λ kitna bhi bada ho! Identical/collinear features par L2 dono weights ko barabar shrink karta hai (0 nahi karta), jabki L1 uninformative ya collinear feature ko exact 0 kar sakta hai.',
    '<b>Why LASSO hits exact 0 while Ridge doesn’t (GD Update Proof):</b> Ridge GD step is <b>w ← w(1 − 2αλ) − α grad L<sub>OLS</sub></b> (multiplicative shrink → approaches 0, never hits 0). LASSO GD step is <b>w ← w − αλ·sign(w) − α grad L<sub>OLS</sub></b> (constant step toward 0 → crosses/hits exact 0!). Note: for |w| &lt; 1, L1 penalty |w| &gt; L2 penalty w<super>2</super>!',
    '<b>Orthonormal LASSO Closed Form (X<super>T</super>X = I):</b> Soft-thresholding: ŵ<sub>j</sub> = OLS<sub>j</sub> − λ (if OLS<sub>j</sub> &gt; λ), OLS<sub>j</sub> + λ (if OLS<sub>j</sub> &lt; −λ), and <b>0</b> if |OLS<sub>j</sub>| ≤ λ. (Bias w<sub>0</sub> is <b>never</b> regularized!)'
])
story.append(table(['Fit', 'Training error', 'Validation error', 'Interpretation'], [['Underfit', 'High', 'High', 'Model too simple; misses real pattern'], ['Good fit', 'Low', 'Low', 'Captures signal and generalizes'], ['Overfit', 'Very low', 'Higher', 'Memorizes noise/details']], [32*mm, 34*mm, 38*mm, 64*mm]))
qbox('ML Quiz 3 PDF • Regularization', [
    ('<b>[Quiz 3 — Exp Regularizer]</b> Loss = ‖y − Xθ‖<sup>2</sup> + λ∑10<sup>θ<sub>i</sub></sup>. Kya closed-form soln hai? Kya X<sup>−1</sup> defined hai rectangular X ke liye?',
     '<b>NO closed-form</b> (non-linear derivative 10<sup>θ</sup>ln 10!). Aur rectangular X ke liye X<sup>−1</sup> undefined!'),
    ('<b>[Ridge vs LASSO]</b> Which regularizer produces exact <b>sparse (zero) weights</b>, aur Ridge ke liye (X<sup>T</sup>X + λI) kab invertible hai (λ &gt; 0)?',
     '<b>LASSO (L1)</b> sparse weights deta hai (diamond corners!). Ridge mein X<sup>T</sup>X PSD hai, λI add karne se all λ<sub>i</sub> ≥ λ &gt; 0 ⇒ <b>ALWAYS invertible!</b>'),
])
story.append(PageBreak())

head('Lecture visual appendix | Regression', 'Annotated class diagrams to connect the algebra with the picture')
source_slide('notes/ml/09_Lecture_8_Gradient_Descent_and_Linear_Regression.pdf', 33, 'v1_gd_contours', '<b>Course lecture 8, slide 33:</b> Gradient descent ki contour picture. Ellipses equal-loss levels dikhate hain; arrows/steps valley ke minimum ki taraf le jaate hain.')
source_slide('notes/ml/04_Lecture_4_Machine_Learning_Introduction_and_Simple_Linear_Regression.pdf', 57, 'v1_linear_fit', '<b>Course lecture 4, slide 57:</b> Fitted line aur residual intuition. Apne aap se pucho: residual vertical distance hai; kya fit vertical squared residuals ko minimize karta hai?')
sources(
    '<link href="https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf" color="#087E8B">GATE 2027 DA official syllabus, Section 6.</link>',
    '<link href="https://www.statlearning.com/s/ISLRSeventhPrinting.pdf" color="#087E8B">James, Witten, Hastie &amp; Tibshirani, An Introduction to Statistical Learning, 2nd ed.</link> Regression and regularization chapters.',
    'Course PDFs: ML lectures 1–15, especially lectures 4, 5, 6, 8–10, 12–14; use them for the instructor’s notation and question style.'
)
savedoc()

# ==============================================================================
# VOLUME 2: CLASSIFICATION
# ==============================================================================
newdoc('02_Classification_Algorithms.pdf', 'Classification Algorithms', 'GATE DA ML • Logistic, softmax, KNN, Naive Bayes, LDA')
head('01 | Logistic regression', 'From a score to a probability')
story.append(P('Linear score z = w<super>T</super>x + b can be any real number. A probability must stay between 0 and 1, so pass the score through sigmoid:'))
story.append(P('<b>p(y=1|x) = σ(z) = 1 / (1 + e<super>−z</super>)</b>', 'FormulaML'))
story.append(P('z &gt; 0 means p &gt; 0.5, z = 0 means p = 0.5, z &lt; 0 means p &lt; 0.5. With threshold 0.5, decision boundary is w<super>T</super>x + b = 0. Threshold can change based on the cost of false positives/negatives; probability and final label are related but not identical.'))
D = Drawing(440, 125)
D.add(Line(42, 20, 408, 20, strokeColor=GRAY))
D.add(Line(42, 20, 42, 108, strokeColor=GRAY))
pts = []
for j in range(61):
    x = -6 + j * .2
    y = 1 / (1 + math.exp(-x))
    pts.append((50 + j * 5.7, 25 + y * 72))
for a, b in zip(pts, pts[1:]):
    D.add(Line(a[0], a[1], b[0], b[1], strokeColor=TEAL, strokeWidth=2))
D.add(Line(50, 61, 392, 61, strokeColor=colors.HexColor('#D5A43A'), strokeWidth=1, dashArray=[3, 3]))
D.add(S(395, 57, 'p=0.5', fontName='ArialU', fontSize=8, fillColor=GRAY))
D.add(S(405, 8, 'z', fontName='ArialU', fontSize=8, fillColor=GRAY))
D.add(S(5, 103, 'p', fontName='ArialU', fontSize=8, fillColor=GRAY))
add_diagram(D, 'The sigmoid squashes a linear score. A threshold turns that probability into a class; changing the threshold moves the classification rule.')
story.append(P('Why log loss? y ∈ {0,1} is treated as a Bernoulli outcome with probability p. Likelihood per example is p<super>y</super>(1−p)<super>1−y</super>. Taking negative log converts product likelihood to a sum and yields binary cross-entropy:'))
story.append(P('<b>L = −∑<sub>i</sub> [ y<sub>i</sub> log p<sub>i</sub> + (1−y<sub>i</sub>) log(1−p<sub>i</sub>) ]</b>', 'FormulaML'))
story.append(P('Correct confident prediction → small loss. Confident wrong prediction → large loss. This gives probability quality a smoother penalty than just counting wrong labels.'))
story.append(PageBreak())

head('Logistic worked example', 'Compute probability, loss, and the separable-data trap')
story.append(P('Suppose a model gives z = ln(3) for a positive example. Then p = 1/(1 + 1/3) = 0.75. Since y = 1, loss is −ln(0.75) ≈ 0.288. If same p were assigned to y = 0, loss would be −ln(0.25) ≈ 1.386: the prediction is confident in the wrong class, so it is penalized more.'))
story.append(P('For a batch, the parameter gradient has a clean form: ∂L/∂w = ∑<sub>i</sub>(p<sub>i</sub> − y<sub>i</sub>)x<sub>i</sub> and ∂L/∂b = ∑<sub>i</sub>(p<sub>i</sub> − y<sub>i</sub>) (for summed loss). Error is “predicted probability minus true label,” weighted by input. Average-loss convention divides these sums by n.'))
story.append(box('<b>Separable Data Trap (Unregularized Logistic vs SVM):</b> Agar data <i>linearly separable</i> ho aur Logistic Regression mein regularization na ho, to MLE log-loss ko 0 bhejne ke liye <b>‖w‖ → ∞</b> push karta hai! Jaise x=−1 (−1) aur x=1, 3 (+1) par SVM w=1, b=0 deta hai, jabki unregularized Logistic Regression <b>w → ∞, b=0</b> deta hai. L2 penalty lagane par weights finite rehte hain.'))
story.append(Spacer(1, 4))
story.append(box('<b>Do not confuse:</b> sigmoid gives a probability; threshold converts it to a label; cross-entropy evaluates probability quality; accuracy only checks final labels.', GOLD))
qbox('ML Quiz 4 PDF (56_Quiz_4, p.1–36)', [
    ('<b>[Quiz 4 — SGD Logistic Update]</b> With y ∈ {0, 1} and p = σ(w<sup>T</sup>x), exact SGD update rule (minimizing CE loss) kya hai?',
     '<b>w ← w + η (y − σ(w<sup>T</sup>x)) x</b> (Option A)! Notice grad of CE wrt w is (σ(w<sup>T</sup>x) − y)x, so subtracting −η·grad gives +η(y − p)x!'),
    ('<b>[Quiz 4 p.26 &amp; p.34 — CE Loss]</b> (a) For y=1, ŷ=0.5, find ∂L/∂ŷ where L = −[y log ŷ + (1−y) log(1−ŷ)]. (b) Titanic point with z=1.2, y=1: find −log(σ(1.2)).',
     '(a) −1/ŷ = −1/0.5 = <b>−2</b>! (b) NumPy check: <b>0.2633</b>! (c) MLE closed-form for logistic regression? <b>FALSE!</b> (Use GD/Newton!)'),
])
story.append(PageBreak())

head('02 | Multiclass', 'Softmax regression')
story.append(P('For K classes, compute one score z<sub>k</sub> = w<sub>k</sub><super>T</super>x + b<sub>k</sub> per class. Softmax normalizes scores into probabilities that sum to one:'))
story.append(P('<b>p<sub>k</sub> = exp(z<sub>k</sub>) / ∑<sub>j</sub> exp(z<sub>j</sub>)   ;   predict argmax<sub>k</sub> p<sub>k</sub></b>', 'FormulaML'))
story.append(P('Example scores (0, ln 2, ln 3) produce probabilities (1/6, 2/6, 3/6). Largest score means largest probability because exponent is monotone. For numerical stability, subtract the largest score from every z before exponentiating; probabilities do not change.'))
story.append(P('If class is one-hot encoded y<sub>k</sub>, cross-entropy is −∑<sub>k</sub> y<sub>k</sub> log p<sub>k</sub>, which reduces to −log probability assigned to the true class. Binary logistic is the two-class special case.'))
story.append(P('Softmax caveats', 'H2ML'))
bullets([
    'Classes are mutually exclusive for the standard softmax model. For multiple independent labels, use one sigmoid per label instead.',
    'Adding the same constant to all class scores leaves softmax probabilities unchanged.',
    'Use class probabilities or logits as the question states; do not apply softmax twice.'
])
story.append(PageBreak())

head('03 | K-nearest neighbors', 'Predict from nearby examples')
story.append(P('KNN stores the training points. For a new x, find the k closest points and use majority label for classification or average target for regression. It is instance-based: training is mostly storage; prediction does the distance work.'))
story.append(P('Euclidean distance d(x, x<sub>i</sub>) = √∑<sub>j</sub>(x<sub>j</sub> − x<sub>ij</sub>)<super>2</super>. If features use different units (income in thousands, age in years), the large-scale feature can dominate distances—scale features using training data only.'))
D = Drawing(440, 130)
D.add(Line(30, 20, 410, 20, strokeColor=GRAY))
D.add(Line(30, 20, 30, 115, strokeColor=GRAY))
for x, y, c in [(100, 85, RED), (125, 96, RED), (160, 72, RED), (230, 80, TEAL), (260, 102, TEAL), (285, 65, TEAL), (190, 35, GRAY), (215, 47, GRAY)]:
    D.add(Circle(x, y, 5, fillColor=c, strokeColor=c))
D.add(Circle(205, 73, 7, fillColor=colors.white, strokeColor=NAVY, strokeWidth=2))
D.add(Circle(205, 73, 2, fillColor=NAVY, strokeColor=NAVY))
D.add(Circle(205, 73, 48, fillColor=colors.Color(0, 0, 0, alpha=0), strokeColor=colors.HexColor('#D5A43A'), strokeWidth=1, dashArray=[3, 3]))
D.add(S(330, 95, 'new point', fontName='ArialU', fontSize=8, fillColor=NAVY))
add_diagram(D, 'For a query point, only its k nearest neighbors vote. The dashed circle illustrates a neighborhood; k controls how wide the vote reaches.')
story.append(table(['Small k', 'Large k', 'Practical checks'], [['Highly local; flexible; sensitive to noise', 'Smoother; may miss small local patterns', 'Choose k on validation/CV; settle ties explicitly; scale features; consider distance weighting']], [47*mm, 50*mm, 71*mm]))
story.append(P('Classification labels vote. Regression targets average. Weighted KNN gives closer points stronger votes, for example weight 1/(d+ε). A point’s own training label should not vote when evaluating training accuracy (k=1 gives 0% training error, high variance!)—use held-out data or CV.'))
qbox('Annotated Notes • L26 CV/KNN (CMU 10-701)', [
    ('<b>[CMU 10-701 / L26 p.60–63]</b> 1D points: (−0.1,−), (0.7,+), (1.0,+), (1.6,−), (2.0,+), (2.5,+), (3.2,−), (3.5,−), (4.1,+), (4.9,+). Find <b>1-NN</b> vs <b>3-NN</b> LOOCV error counts!',
     'Python verified: <b>1-NN LOOCV errors = 4</b>; <b>3-NN LOOCV errors = 8</b>! (Local label clustering makes odd small-k differ sharply!)'),
    ('<b>[KNN Scaling Trap]</b> Feature 1 is age [20..60], Feature 2 is salary [20000..200000]. Bina scaling Euclidean KNN kaisa perform karega?',
     'Salary distance dominate karega (age ignored!). Isliye KNN mein <b>feature standardization/normalization</b> critical hai!'),
])
story.append(PageBreak())

head('04 | Naive Bayes', 'Bayes rule with a simplifying independence assumption')
story.append(P('Bayes rule compares classes using prior × likelihood: P(C|x) ∝ P(C)P(x|C). Naive Bayes approximates the feature likelihood as a product conditional on class:'))
story.append(P('<b>P(x|C) = ∏<sub>j</sub> P(x<sub>j</sub>|C)   (features are assumed conditionally independent given C)</b>', 'FormulaML'))
story.append(P('That assumption is “naive”; it is often false, yet the classifier can work well because it compares class scores rather than reconstructing the full real-world joint distribution.'))
story.append(P('Tiny worked example', 'H2ML'))
story.append(P('Two classes: spam prior 0.4, not-spam prior 0.6. A word appears with likelihood 0.5 in spam and 0.1 in not-spam. Unnormalized scores: spam 0.4×0.5 = 0.20; not-spam 0.6×0.1 = 0.06. Normalize: P(spam|word) = 0.20 / 0.26 = 10/13 ≈ 0.769. Predict spam.'))
story.append(P('For several features multiply likelihood terms (or add log-likelihoods to avoid underflow). Training counts estimate priors and conditionals. A zero count would zero the whole class score; Laplace smoothing adds pseudo-counts:'))
story.append(P('<b>P(word|class) = (count(word, class) + α) / (total class count + α·V)</b>', 'FormulaML'))
story.append(box('<b>Parameter-Count Trap (K classes, d features with V values each — Toppers’ Notes):</b><br/>• <b>Bayes Optimal (Full Joint):</b> <b>K(V<super>d</super> − 1) + (K − 1)</b> parameters (exponential in d!).<br/>• <b>Naive Bayes:</b> <b>K·d·(V − 1) + (K − 1)</b> parameters (linear in d!).<br/>• Binary example (K=2, V=2): for d=3, Bayes Optimal = 1 + 2·7 = <b>15</b> vs Naive Bayes = 1 + 6 = <b>7</b>; for d=4, <b>31</b> vs <b>9</b>.'))
story.append(P('Choose likelihood model for feature type: Bernoulli for present/absent, Multinomial for counts, Gaussian for continuous measurements. Keep vocabulary/features and smoothing convention explicit.'))
qbox('Annotated Notes • L21 Naive Bayes', [
    ('<b>[Zero-Frequency Trap]</b> Ek word test document mein dikha par class C ke training data mein 0 baar tha. Bina smoothing Naive Bayes posterior kya hoga?',
     'Likelihood = 0 ⇒ poora product <b>0 ho jaata hai!</b> Fix: <b>Laplace (+1) smoothing</b>!'),
    ('<b>[NB Assumption Check]</b> Kya Naive Bayes ko accurate classification ke liye features strictly unconditionally independent chahiye?',
     '<b>NO!</b> NB <i>class-conditionally</i> independent assume karta hai (x<sub>i</sub> ⊥ x<sub>j</sub> | Y), aur mis-calibrated probs ke bawajood ranking/argmax aksar accurate hota hai!'),
])
story.append(PageBreak())

head('05 | LDA', 'Linear Discriminant Analysis (Classifier &amp; Projection Views)')
story.append(P('LDA is a generative classifier: model each class’s feature distribution, then use Bayes rule to classify. Standard LDA assumes each class is Gaussian with its own mean μ<sub>k</sub> but a shared covariance Σ. With shared covariance, quadratic terms cancel in the log posterior comparison, leaving a linear decision boundary.'))
story.append(P('<b>δ<sub>k</sub>(x) = x<super>T</super>Σ<super>-1</super>μ<sub>k</sub> − ½μ<sub>k</sub><super>T</super>Σ<super>-1</super>μ<sub>k</sub> + log π<sub>k</sub>   ;   choose class with largest δ<sub>k</sub></b>', 'FormulaML'))
story.append(P('π<sub>k</sub> is class prior. Covariance captures feature scale and correlation. In two classes, boundary is linear because comparing δ<sub>1</sub> and δ<sub>2</sub> yields a linear equation in x. If classes need separate covariance matrices, QDA yields a quadratic boundary (context extension).'))
story.append(table(['LDA', 'Logistic regression'], [['Models P(x|class) and priors, then applies Bayes', 'Models P(class|x) directly'], ['Shared-covariance Gaussian assumption in standard LDA', 'No Gaussian class-conditional assumption'], ['Often strong when assumptions fit', 'Flexible discriminative baseline']], [84*mm, 84*mm]))
story.append(P('Fisher’s Projection LDA (Dimensionality Reduction View, L43–L44)', 'H2ML'))
story.append(P('<b>max<sub>w</sub> (w<super>T</super> S<sub>B</sub> w) / (w<super>T</super> S<sub>W</sub> w)</b>', 'FormulaML'))
story.append(P('Projection LDA finds orthogonal/discriminant axes maximizing between-class scatter S<sub>B</sub> relative to within-class scatter S<sub>W</sub>. Unlike PCA (unsupervised, up to d axes), supervised LDA yields at most <b>min(d, K − 1)</b> components (so for K=2 classes, at most 1 projection direction!).'))
story.append(bullets([
    '<b>Isotropic vs Anisotropic Covariance (Sir’s Notes):</b> Isotropic Σ = σ<super>2</super>I gives spherical contours (with equal priors, boundary is perpendicular bisector of μ<sub>1</sub>, μ<sub>2</sub>: w ∝ μ<sub>1</sub> − μ<sub>2</sub>). Anisotropic Σ = diag(σ<sub>1</sub><super>2</super>, …, σ<sub>d</sub><super>2</super>) gives axis-aligned ellipsoids.',
    '<b>Multiclass Fisher LDA &amp; Failure Mode:</b> Maximize determinant ratio J(W) = |W<super>T</super>S<sub>B</sub>W| / |W<super>T</super>S<sub>W</sub>W| → generalized eigenproblem S<sub>W</sub><super>-1</super>S<sub>B</sub>w = λw. LDA is parametric (unimodal Gaussian) and <b>fails when class separation lies in variance rather than mean</b> (where PCA can beat LDA!).'
]))
story.append(PageBreak())

head('Classifier decision guide', 'Which model fits which kind of question?')
story.append(table(['Model', 'Core idea', 'Common question cue'], [['Logistic', 'Sigmoid probability from linear score', 'Find probability, boundary, log loss, ‖w‖→∞'], ['Softmax', 'Normalize K class scores', 'Class probabilities, argmax, CE'], ['KNN', 'Neighbor vote/average', 'Distance, k, tie, scaling'], ['Naive Bayes', 'Prior × feature likelihoods', 'Conditional independence, smoothing, param count'], ['LDA', 'Gaussian shared Σ / Fisher S_B, S_W', 'Linear discriminant, min(d, K−1) projections'], ['SVM', 'Maximum-margin boundary', 'Margin, support vectors, C, slack (see Vol 3)']], [33*mm, 72*mm, 63*mm]))
story.append(P('Fast solve checklist', 'H2ML'))
bullets([
    'Read whether the output is a numeric target, binary label, multiclass label, or probability.',
    'Write the exact model score/probability before plugging numbers.',
    'For KNN, scale/distance/vote. For Naive Bayes, write prior × likelihood and normalize only if needed.',
    'Check whether the question asks for a class or its probability.',
    'State assumptions; similar predictions do not mean the models make the same assumptions.'
])
story.append(PageBreak())

head('Lecture visual appendix | Classifiers', 'Instructor diagrams: logistic boundary and Naive Bayes factorization')
source_slide('notes/ml/16_Lecture_15_Logistic_Regression.pdf', 33, 'v2_logistic_boundary', '<b>Course lecture 15, slide 33:</b> Logistic score sign se decision boundary kaise banti hai. Probability threshold 0.5 par line/hyperplane score zero hota hai.')
source_slide('notes/ml/22_Lecture_21_Naive_Bayes.pdf', 33, 'v2_nb_factorization', '<b>Course lecture 21, slide 33:</b> Conditional independence assumption ke baad feature likelihoods ka product aur parameter count reduction (2<super>4</super>−1 = 15 vs 7+7+1).')
sources(
    '<link href="https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf" color="#087E8B">GATE 2027 DA official syllabus, Section 6.</link>',
    '<link href="https://www.statlearning.com/s/ISLRSeventhPrinting.pdf" color="#087E8B">An Introduction to Statistical Learning, 2nd ed.</link> Classification chapter; course-aligned Hinglish explanations.',
    'Course PDFs: lectures 15, 21, 43–44; figures cited by slide.'
)
savedoc()

# ==============================================================================
# VOLUME 4: MODEL ASSESSMENT AND TREES
# ==============================================================================
newdoc('04_Model_Evaluation_and_Decision_Trees.pdf', 'Validation, Metrics &amp; Decision Trees', 'GATE DA ML • Generalization, CV, classification metrics, ROC, trees')
head('01 | Generalization', 'Why a model that memorizes can still fail')
story.append(P('Training performance tells how well the model fits seen data. Test/generalization performance tells how it behaves on new examples. A model can memorize training rows and fail on new ones; this is overfitting. A model too rigid to capture the pattern underfits.'))
story.append(P('Think of expected test error as signal from three sources: bias (systematic miss), variance (sensitivity to the sampled data), and irreducible noise. This is a conceptual decomposition, not a promise that every practical error can be measured exactly from one dataset.'))
story.append(table(['Model complexity', 'Bias tendency', 'Variance tendency', 'Typical symptom'], [['Very low', 'Higher', 'Lower', 'Misses even training structure'], ['In a useful range', 'Balanced', 'Balanced', 'Validation performance strongest'], ['Very high', 'Lower', 'Higher', 'Training excellent; validation weaker']], [39*mm, 32*mm, 38*mm, 59*mm]))
story.append(P('Remedies are trade-offs: simplify model or features, regularize, collect more representative data, or tune complexity on validation/CV. Never select the final model by repeatedly checking the test set.'))
story.append(PageBreak())

head('02 | Validation', 'Train / validation / test and cross-validation')
story.append(P('Train set fits parameters. Validation set compares models/hyperparameters. Test set is a final, one-time estimate of the chosen pipeline. Scaling, imputation, feature selection and PCA must be fit using training folds only; otherwise information leaks from validation/test into training.'))
D = Drawing(440, 85)
for x, w, label, fill in [(25, 220, 'TRAIN', colors.HexColor('#B8D9E8')), (250, 78, 'VALIDATE', colors.HexColor('#FFE5A3')), (338, 78, 'TEST', colors.HexColor('#D0E8D0'))]:
    D.add(Rect(x, 38, w, 22, fillColor=fill, strokeColor=GRAY))
    D.add(S(x + 8, 45, label, fontName='ArialUB', fontSize=8, fillColor=NAVY))
D.add(S(45, 15, 'fit parameters', fontName='ArialU', fontSize=8, fillColor=GRAY))
D.add(S(252, 15, 'choose settings', fontName='ArialU', fontSize=8, fillColor=GRAY))
D.add(S(340, 15, 'final estimate', fontName='ArialU', fontSize=8, fillColor=GRAY))
add_diagram(D, 'The test set stays untouched while you decide. CV repeats the train/validation idea across folds when data is limited.')
story.append(P('k-fold CV: shuffle/split data into k folds; each round validates on one fold and trains on the other k−1; average k scores. Each row validates once. LOOCV is k=n: one row held out each time, n fits.'))
story.append(table(['Method', 'Advantages', 'Limitations'], [['Single holdout', 'Fast and simple', 'Score depends on one split'], ['k-fold CV', 'Uses data repeatedly; more stable comparison', 'More fits; folds must respect data structure'], ['LOOCV', 'Nearly all data in each training fold', 'Many fits; estimate can have high variance']], [36*mm, 63*mm, 69*mm]))
story.append(box('<b>LOOCV Classic GATE Trap:</b> Exact 50–50 balanced dataset (n/2 positive, n/2 negative) par ek simple majority-vote classifier lo. Har point ko hold out karne par baaki n−1 points mein <i>opposite</i> class majority mein hoti hai → LOOCV gives <b>100% error (0% accuracy)</b>! Also, duplicated rows or pre-split normalization leak across folds.'))
story.append(P('For imbalanced classes, stratified folds preserve approximate class proportions. For time series, random shuffling can leak future into past; split by time. If you tune many settings, use a final test set (or nested CV) to reduce selection optimism.'))
qbox('Annotated Notes • L26 CV (DS100 p.55–66)', [
    ('<b>[DS100 p.64–66 MSQ]</b> Increasing k in k-fold CV: (A) decreases bias (B) uses entire training set for val (C) lowers compute cost (D) beats held-out test set.',
     '<b>A, B TRUE; C, D FALSE!</b> Larger k ⇒ larger train fold (less bias!), par k models fit karne se compute <b>badhta</b> hai, aur test set final eval ke liye alag rehta hai!'),
    ('<b>[DS100 p.55–59 Overfitting T/F]</b> Kya overfitting risk hai if: (a) test set used inside CV? (b) only half of val fold used? (c) model trained on entire train set incl. val fold?',
     '(a) <b>TRUE</b> (leakage!). (b) <b>FALSE</b> (sirf data waste / noisy estimate!). (c) <b>TRUE</b> (val error artificially low!).'),
])
story.append(PageBreak())

head('03 | Classification metrics', 'Confusion matrix first, formulas second')
story.append(P('Binary classification table: true positive TP, false positive FP, false negative FN, true negative TN. Row/column convention varies—write the axes before counting.'))
story.append(table(['', 'Predicted +', 'Predicted −'], [['Actual +', 'TP', 'FN'], ['Actual −', 'FP', 'TN']], [56*mm, 56*mm, 56*mm]))
story.append(P('Accuracy = (TP+TN)/N. Precision = TP/(TP+FP): of predicted positives, how many correct? Recall / sensitivity = TP/(TP+FN): of actual positives, how many found? Specificity = TN/(TN+FP) = 1 − FPR: of actual negatives, how many rejected? F1 = 2·Precision·Recall/(Precision+Recall).'))
story.append(P('Example: TP=30, FP=10, FN=20, TN=140. Accuracy = 170/200 = 0.85. Precision = 30/40 = 0.75. Recall = 30/50 = 0.60. Specificity = 140/150 ≈ 0.933. F1 = 2(0.75)(0.60)/(1.35) = 2/3 ≈ 0.667.'))
story.append(box('<b>Imbalance trap:</b> if only 1% are positive, predicting every case negative gives 99% accuracy but zero recall. Match the metric to the cost of each error.'))
story.append(PageBreak())

head('Thresholds, ROC, AUC', 'Probability ranking &amp; hand calculation of AUC')
story.append(P('A probability classifier gives scores; threshold t converts them to labels. Lower t usually increases both TP and FP. ROC plots TPR = TP/(TP+FN) against FPR = FP/(FP+TN) as t moves from ∞ to −∞. Diagonal line y = x corresponds to random guessing (AUC = 0.5).'))
story.append(P('AUC is the area under ROC. Exact probabilistic meaning: <b>AUC = P(score(random +) &gt; score(random −)) + ½ P(tie)</b>. AUC is threshold-free and invariant to strictly monotone score transforms.'))
story.append(P('Worked Hand-Calculation of ROC &amp; AUC', 'H2ML'))
story.append(P('4 samples sorted by score descending: A (+, 0.9), B (−, 0.6), C (+, 0.4), D (−, 0.2). Total P=2, N=2.'))
bullets([
    '<b>Pairwise shortcut:</b> Total (+, −) pairs = 2×2 = 4: (A,B) ✓ (0.9&gt;0.6), (A,D) ✓ (0.9&gt;0.2), (C,B) ✗ (0.4&lt;0.6), (C,D) ✓ (0.4&gt;0.2). Concordant = 3/4 ⇒ <b>AUC = 0.75</b>!',
    '<b>Threshold curve check (FPR, TPR):</b> t&gt;0.9 → (0, 0); t=0.7 → (0, 0.5); t=0.5 → (0.5, 0.5); t=0.3 → (0.5, 1.0); t=0.1 → (1, 1). Area = (0.5×0.5) + (0.5×1.0) = <b>0.75</b>.'
])
story.append(P('When class prevalence changes, precision changes even if TPR/FPR stay identical. For rare positives, inspect Precision-Recall curve too.'))
qbox('Annotated Notes • L28 ROC PDF (p.66–72)', [
    ('<b>[DS100 sp24 — L28 p.66]</b> ROC curve thresholds {0, 0.25, 0.5, 0.75} give (FPR, TPR) = (1,1), (2/3,1), (1/3,1/2), (0,1/2). Higher threshold moves point toward?',
     '<b>Bottom-left (0, 0)!</b> High threshold ⇒ fewer positive predictions ⇒ both FPR and TPR drop (strict classifier)!'),
    ('<b>[Spam Filter HW — L28 p.72]</b> (a) Salesperson (cannot lose real client emails!) wants low FPR or high TPR? (b) User who rarely checks spam wants?',
     '(a) Salesperson: <b>LOW FPR</b> (high precision / strict threshold!). (b) Rarely checks inbox: <b>HIGH TPR</b> (high recall — catch spam!).'),
])
story.append(PageBreak())

head('04 | Decision trees', 'A sequence of yes/no questions partitions the feature space')
story.append(P('A decision tree starts at a root. Each internal node asks a feature test (e.g. age ≤ 30), each branch is an answer, each leaf outputs class or numeric prediction. Prediction follows one root-to-leaf path. Trees can represent nonlinear, piecewise axis-aligned rules and need little feature scaling.'))
D = Drawing(440, 170)
D.add(Circle(220, 145, 19, fillColor=PALE, strokeColor=NAVY))
D.add(S(204, 143, 'x1 ≤ t?', fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(Line(211, 127, 125, 93, strokeColor=GRAY))
D.add(Line(229, 127, 315, 93, strokeColor=GRAY))
D.add(S(155, 108, 'yes', fontName='ArialU', fontSize=8, fillColor=TEAL))
D.add(S(272, 108, 'no', fontName='ArialU', fontSize=8, fillColor=RED))
for x, label in [(125, 'x2 ≤ s?'), (315, 'class 0')]:
    D.add(Rect(x - 40, 72, 80, 28, fillColor=GOLD, strokeColor=NAVY))
    D.add(S(x - 24, 82, label, fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(Line(105, 72, 77, 42, strokeColor=GRAY))
D.add(Line(145, 72, 175, 42, strokeColor=GRAY))
for x, label in [(77, 'class 1'), (175, 'class 0')]:
    D.add(Rect(x - 34, 20, 68, 24, fillColor=PALE, strokeColor=TEAL))
    D.add(S(x - 27, 28, label, fontName='ArialU', fontSize=8, fillColor=NAVY))
add_diagram(D, 'A tree is a flowchart and an axis-aligned partition of feature space. A path is a conjunction of tests; the leaf is the prediction.')
story.append(P('Split criterion for classification: child nodes should be purer than parent. For K classes:'))
story.append(P('<b>Entropy H = −∑<sub>k</sub> p<sub>k</sub> log<sub>2</sub> p<sub>k</sub>   (max = log<sub>2</sub> K)   ;   Gini = 1 − ∑<sub>k</sub> p<sub>k</sub><super>2</super>   (max = 1 − 1/K)</b>', 'FormulaML'))
story.append(P('Both are 0 for a pure node. Binary balanced node (50-50) has Entropy = 1 bit and Gini = 0.5.'))
story.append(P('Weighted child impurity = ∑<sub>m</sub> (n<sub>m</sub>/n) I(node<sub>m</sub>). Information gain = parent entropy − weighted child entropy. Gini decrease = parent Gini − weighted child Gini. Always weight by child size n<sub>m</sub>/n!'))
story.append(box('<b>Tree attribute-selection trap:</b> Standard Information Gain favors high-cardinality features (e.g. a unique UserID produces pure leaves of size 1 with 0 child entropy!). <b>Gain Ratio = InfoGain / SplitInfo</b> fixes this bias.'))
story.append(PageBreak())

head('Tree calculations', 'One Gini split from counts &amp; regression-tree MSE')
story.append(P('Parent has 10 examples: 6 positive, 4 negative. Gini(parent) = 1 − (6/10)<super>2</super> − (4/10)<super>2</super> = 0.48. Split into left node (4+, 1−) and right node (2+, 3−).'))
story.append(P('Gini(left) = 1 − (4/5)<super>2</super> − (1/5)<super>2</super> = 0.32. Gini(right) = 1 − (2/5)<super>2</super> − (3/5)<super>2</super> = 0.48. Weighted child Gini = (5/10)(0.32) + (5/10)(0.48) = 0.40. Decrease = 0.48 − 0.40 = 0.08. Positive decrease means this split improves purity.'))
story.append(P('Regression trees predict mean target per leaf and split to minimize weighted within-leaf SSE: ∑<sub>m</sub> ∑<sub>i∈m</sub> (y<sub>i</sub> − y&#772;<sub>m</sub>)<super>2</super> (do NOT use Gini/Entropy for regression!). Continuous features check midpoints between adjacent sorted values.'))
story.append(P('Trees can overfit when deep. Limit depth/minimum leaf size, or prune using validation data. A single tree is interpretable but high-variance: small data changes can change splits completely.'))
story.append(box('<b>Tree exam checklist &amp; Sir’s Traps:</b><br/>• <b>Continuous features</b> can be split on <b>multiple times</b> at deeper nodes (unlike discrete features once exhausted).<br/>• <b>Cost-complexity pruning:</b> minimize Loss(T) + α|T|, where |T| = number of leaf/terminal nodes.<br/>• <b>Misclassification error (1 − max p<sub>k</sub>):</b> less sensitive than Gini/Entropy (e.g. 20/50/30 vs 40/30/30 both give error 0.5!).<br/>• <b>Perceptron Novikoff Bound:</b> On linearly separable data with margin γ and max‖x<sub>i</sub>‖ ≤ R, mistakes t ≤ <b>R<super>2</super>/γ<super>2</super></b>; point order changes the final hyperplane!'))
qbox('Annotated Notes • L36 Gini PDF (p.75–76)', [
    ('<b>[L36 p.75 Gini Split]</b> Parent node has 9 points: 3 cyan, 3 yellow, 3 magenta. Split at x=2 puts (3 cyan, 3 yellow) left and (3 magenta) right. Compute Parent Gini, Weighted Child Gini, and Gini Gain!',
     'Parent = 1 − 3(1/3)<sup>2</sup> = <b>2/3 ≈ 0.667</b>. Left = 1 − 2(1/2)<sup>2</sup> = 0.5, Right = 0 ⇒ Weighted = (6/9)(0.5) + (3/9)(0) = <b>1/3</b>. Gain = <b>0.333</b> (NumPy verified!)'),
    ('<b>[Pruning &amp; Regression Tree]</b> Cost-complexity pruning L(T) + α|T| mein α badhane se tree bada hoga ya chhota? Regression tree leaf prediction kya hoti hai?',
     'Large α ⇒ heavy penalty on leaves |T| ⇒ <b>smaller (simpler) tree!</b> Regression leaf predicts <b>mean</b> of target y values in that leaf!'),
])
story.append(PageBreak())

head('Lecture visual appendix | Validation and trees', 'Instructor’s annotated fold diagram and decision tree')
source_slide('notes/ml/27_Lecture_25_Cross_Validation.pdf', 41, 'v4_loocv', '<b>Course lecture 25, slide 41:</b> LOOCV keeps one sample out in each round. The marked rows show how held-out observations rotate; n observations mean n validation rounds.')
source_slide('notes/ml/37_Lecture_35_Decision_Tree.pdf', 22, 'v4_tree_annotated', '<b>Course lecture 35, slide 22:</b> Instructor’s annotated classification tree. Read from root to leaf; each test narrows the region and each leaf gives a class.')
sources(
    '<link href="https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf" color="#087E8B">GATE 2027 DA official syllabus, Section 6.</link>',
    '<link href="https://www.statlearning.com/s/ISLRSeventhPrinting.pdf" color="#087E8B">An Introduction to Statistical Learning, 2nd ed.</link> Resampling and tree chapters.',
    'Course PDFs: lectures 25–30 and 35–36; fold, confusion-matrix and tree diagrams are from the annotated class materials.'
)
savedoc()

# ==============================================================================
# VOLUME 5: UNSUPERVISED LEARNING AND PCA
# ==============================================================================
newdoc('05_Unsupervised_Learning_and_PCA.pdf', 'Unsupervised Learning &amp; PCA', 'GATE DA ML • K-means, K-medoids, hierarchical clustering, PCA')
head('01 | Unsupervised learning', 'Find structure when labels are absent')
story.append(P('In supervised learning, examples include target labels. In unsupervised learning, targets are absent; the task is to summarize structure, find groups, or compress dimensions. A cluster is a useful grouping under a chosen distance/representation—not automatically a real-world category.'))
story.append(P('Before applying a distance-based method, ask: are units comparable? should features be standardized? are outliers meaningful? Which distance makes sense? Choice of representation and distance changes the answer.'))
story.append(PageBreak())

head('02 | K-means', 'Alternate assignment and centroid updates')
story.append(P('Choose K starting centers. Repeat: (1) assign each point to nearest center, (2) replace each center by the mean of its assigned points. Stop when assignments/centers stop changing or improvement is tiny. Objective (WCSS):'))
story.append(P('<b>J = ∑<sub>i</sub> ‖x<sub>i</sub> − μ<sub>c(i)</sub>‖<super>2</super></b>', 'FormulaML'))
story.append(P('Each step never increases J: nearest-center assignment minimizes squared distances for fixed centers; arithmetic mean minimizes squared distances for fixed assignments. Since finite partitions ≤ K<super>n</super> exist and J strictly decreases on any assignment change, <b>K-means always converges in finite steps</b> (to a local minimum, since J is nonconvex).'))
story.append(P('Worked mini-iteration', 'H2ML'))
story.append(P('Points on a line: 1, 2, 8, 10; K=2. Start centers 1 and 10. Assignment gives {1,2} and {8,10}. Update centers to 1.5 and 9. Assignments remain the same, so converged. WCSS = (1−1.5)<super>2</super> + (2−1.5)<super>2</super> + (8−9)<super>2</super> + (10−9)<super>2</super> = 2.5.'))
story.append(table(['Strength', 'Limit / check'], [['Simple objective and fast iterations', 'Need K; scaling and Euclidean distance matter'], ['Centroids minimize squared error', 'Means are sensitive to outliers; assumes roughly spherical equal-variance clusters'], ['Guaranteed finite convergence', 'Nonconvex: different initialization can change result']], [84*mm, 84*mm]))
story.append(P('Use multiple starts or k-means++ initialization in practice. Empty clusters need a defined reinitialization rule. Elbow/silhouette can help compare K but are heuristics, not proof of true cluster count.'))
story.append(PageBreak())

head('03 | K-medoids', 'Representative point instead of arithmetic mean')
story.append(P('K-medoids also assigns points to K representatives, but each representative (medoid) is an actual observed point that minimizes total within-cluster distance. Unlike K-means, it can use a general dissimilarity (Manhattan, cosine, etc.) and is less pulled by extreme points. It is often more computationally expensive (O(K(n−K)<super>2</super>) / PAM swaps).'))
story.append(P('Exam comparison: K-means center may be a non-data point and minimizes squared Euclidean distances; K-medoids chooses an actual member and typically minimizes sum of distances. Both require choosing K and depend on initialization.'))
story.append(PageBreak())

head('04 | Hierarchical clustering', 'Build a tree of groups, then choose where to cut')
story.append(P('Agglomerative (bottom-up): start with each point alone (n clusters); repeatedly merge the closest pair until 1 cluster remains. Divisive (top-down): start with one cluster and split recursively. The output is a dendrogram: leaves are data points; merge height shows the dissimilarity at which groups joined. A horizontal cut gives clusters.'))
story.append(P('For clusters A and B: <b>Single linkage</b> = min<sub>a∈A, b∈B</sub> d(a,b); <b>Complete linkage</b> = max<sub>a∈A, b∈B</sub> d(a,b); <b>Average linkage</b> = (1/|A||B|) ∑<sub>a∈A</sub> ∑<sub>b∈B</sub> d(a,b).'))
D = Drawing(440, 130)
for x, lab in [(75, 'A'), (165, 'B'), (275, 'C'), (365, 'D')]:
    D.add(Line(x, 15, x, 38, strokeColor=NAVY))
    D.add(S(x - 3, 2, lab, fontName='ArialUB', fontSize=9, fillColor=NAVY))
D.add(Line(75, 38, 75, 72, strokeColor=TEAL))
D.add(Line(165, 38, 165, 72, strokeColor=TEAL))
D.add(Line(75, 72, 165, 72, strokeColor=TEAL))
D.add(Line(120, 72, 120, 108, strokeColor=TEAL))
D.add(Line(275, 38, 275, 58, strokeColor=TEAL))
D.add(Line(365, 38, 365, 58, strokeColor=TEAL))
D.add(Line(275, 58, 365, 58, strokeColor=TEAL))
D.add(Line(320, 58, 320, 108, strokeColor=TEAL))
D.add(Line(120, 108, 320, 108, strokeColor=TEAL))
D.add(Line(220, 108, 220, 124, strokeColor=TEAL))
D.add(Line(58, 87, 382, 87, strokeColor=RED, strokeWidth=1, dashArray=[4, 3]))
D.add(S(385, 84, 'cut', fontName='ArialU', fontSize=8, fillColor=RED))
add_diagram(D, 'Cut below the top merge: two clusters {A,B} and {C,D}. Single, complete, and average linkages have NO dendrogram inversions (merge heights increase monotonically).')
story.append(box('<b>Worked Linkage Numerical + Chaining Trap:</b> Cluster A = {1, 2} aur B = {5, 9} (1D distance d(x,y)=|x−y|). Pairwise distances across A,B: |1−5|=4, |1−9|=8, |2−5|=3, |2−9|=7.<br/>• <b>Single linkage:</b> min(4, 8, 3, 7) = <b>3</b> (chaining hoti hai: e.g. X={1..1024} mein tie-break smallest point par single linkage {1..1023}, {1024} = <b>(1023, 1)</b> deta hai!).<br/>• <b>Complete linkage:</b> max(4, 8, 3, 7) = <b>8</b> (tight compact clusters; {1..1024} mein balanced <b>(512, 512)</b> deta hai).<br/>• <b>Average linkage:</b> (4+8+3+7)/4 = <b>5.5</b> (balanced compromise; {1..1024} mein <b>(512, 512)</b>).'))
qbox('Annotated Notes • L37–L38 Clustering', [
    ('<b>[K-Means Complexity &amp; Convergence]</b> Does K-means ALWAYS converge to the <b>global</b> optimum? K-means outliers ke sensitive kyun hai?',
     '<b>NO — only local optimum!</b> (Init-dependent → k-means++/restarts.) Mean centroid outlier ki taraf khinch jaata hai — fix: <b>K-medoids</b>!'),
    ('<b>[Linkage Comparison]</b> Single-linkage vs Complete-linkage dendrogram mein kaunsa “chaining effect” (elongated clusters) banata hai?',
     '<b>Single-linkage</b> (min pairwise distance)! Complete-linkage (max dist) compact spherical clusters prefer karta hai.'),
])
story.append(PageBreak())

head('05 | PCA', 'Find directions that preserve the most variance')
story.append(P('PCA is an unsupervised linear dimensionality-reduction method. Center each feature (subtract its mean); if units differ greatly, standardize before PCA when that matches the task. PCA finds orthogonal unit directions of maximum projected variance. It does not use class labels.'))
story.append(P('For centered data X (n×d), sample covariance S = X<super>T</super>X / (n−1). Eigenvectors of S are principal directions (always mutually orthogonal since S is symmetric!); eigenvalues λ<sub>j</sub> give variance along them. Sort eigenvalues largest first: PC1 captures maximum variance, PC2 captures greatest variance perpendicular to PC1.'))
story.append(P('<b>Projection: Z = X<sub>centered</sub> V<sub>k</sub>   ;   Reconstruction: X̂ = Z V<sub>k</sub><super>T</super></b>', 'FormulaML'))
story.append(P('<b>Explained variance ratio (j) = λ<sub>j</sub> / ∑<sub>l</sub> λ<sub>l</sub>   ;   Cumulative (top k) = ∑<sub>j=1..k</sub> λ<sub>j</sub> / ∑<sub>l</sub> λ<sub>l</sub></b>', 'FormulaML'))
story.append(P('For n centered samples, mean squared reconstruction error equals the discarded-eigenvalue sum when covariance uses 1/n. With sample covariance X<super>T</super>X/(n−1), multiply that sum by (n−1)/n. Flipping an eigenvector sign does not change its subspace or reconstruction.'))
story.append(box('<b>Worked Projection + Reconstruction Example &amp; Subspace Trap (L32–L34a):</b><br/>Centered point x = (3, 1)<super>T</super> aur top eigenvector u<sub>1</sub> = (1/√2)(1, 1)<super>T</super>.<br/>• <b>1D compressed score:</b> z = u<sub>1</sub><super>T</super>x = (3+1)/√2 = <b>2√2</b>. &nbsp; <b>Reconstruction:</b> x̂ = z u<sub>1</sub> = <b>(2, 2)<super>T</super></b>.<br/>• <b>Reconstruction squared error:</b> ‖x − x̂‖<super>2</super> = ‖(3,1) − (2,2)‖<super>2</super> = 1<super>2</super> + (−1)<super>2</super> = <b>2</b> (equals orthogonal component along u<sub>2</sub>!).<br/>• <b>Subspace dimension trap:</b> x̂ = b<sub>1</sub>u<sub>1</sub> + … + b<sub>K</sub>u<sub>K</sub> (u<sub>k</sub> ∈ R<super>N</super>) ek <b>N-dimensional vector</b> hai jo R<super>N</super> ke ek <b>K-dimensional subspace</b> mein lie karta hai!'))
story.append(box('<b>Do not confuse PCA with feature selection:</b> PCA makes new features (linear combinations of original features), not a subset of original columns.', GOLD))
story.append(PageBreak())

head('PCA by hand', 'A short recipe for GATE problems')
for s in [
    'Center/standardize as the question instructs. Check whether covariance (S = X<super>T</super>X/(n−1) or X<super>T</super>X/n) or correlation matrix is requested.',
    'Find eigenvalues/eigenvectors; sort by decreasing eigenvalue. Check eigenvectors are unit norm (‖u‖=1) and mutually orthogonal (for symmetric covariance).',
    'Choose top k. Projection coordinate is dot product z = u<super>T</super>x<sub>centered</sub> with each selected unit eigenvector.',
    'Explained variance is eigenvalue share; total variance = trace(S) = sum of all eigenvalues.',
    'If a question asks reconstruction, project then map back (x̂ = ∑ z<sub>j</sub> u<sub>j</sub> + mean if uncentered); if it asks average reconstruction error, sum discarded eigenvalues.'
]:
    story.append(P('• ' + s))
story.append(P('PCA and SVD connection', 'H2ML'))
story.append(P('If X<sub>centered</sub> = UΣV<super>T</super>, right singular vectors V (columns) are the principal directions! Covariance eigenvalues of X<sub>centered</sub><super>T</super>X/(n−1) are <b>σ<sub>j</sub><super>2</super> / (n − 1)</b>. SVD is often numerically preferable to forming X<super>T</super>X, and GATE questions test both routes.'))
story.append(box('<b>PCA Matrix Tricks (Toppers’ Notes):</b><br/>• <b>Projected Covariance is Diagonal:</b> If Z = U<super>T</super>X (U = top k eigenvectors), then Cov(Z) = U<super>T</super>SU = diag(λ<sub>1</sub>, …, λ<sub>k</sub>) — PCs are <b>uncorrelated</b>!<br/>• <b>Fast High-Dim Trick (d &gt;&gt; n):</b> Eigenvectors of X<super>T</super>X (n×n) and XX<super>T</super> (d×d) share the same non-zero eigenvalues; if X<super>T</super>Xv = λv, then <b>Xv / ‖Xv‖</b> is the unit eigenvector of XX<super>T</super>!<br/>• <b>PCA vs Linear Regression:</b> LR minimizes <b>vertical</b> error ∑(y<sub>i</sub>−ŷ<sub>i</sub>)<super>2</super>; PCA minimizes <b>orthogonal</b> distance ‖X − UU<super>T</super>X‖<super>2</super>.'))
qbox('Annotated Notes • L33 PCA PDF (p.78–89)', [
    ('<b>[L33 PCA Derivation]</b> Maximizing projected variance u<sub>1</sub><sup>T</sup>Su<sub>1</sub> s.t. ‖u<sub>1</sub>‖ = 1 gives which eigenvalue equation? Aur next PC u<sub>2</sub> ko u<sub>1</sub> se orthogonal kyun rakhte hain?',
     'Lagrangian ⇒ <b>Su<sub>1</sub> = λ<sub>1</sub>u<sub>1</sub></b> (top eigenvector of covariance matrix S = (1/n)X<sup>T</sup>X!). Orthogonality (u<sub>2</sub><sup>T</sup>u<sub>1</sub>=0) ensures <b>uncorrelated</b> new features!'),
    ('<b>[L33 Trap]</b> Does PCA discard original features, ya naye linear combinations banata hai? Centering X before PCA kyun zaroori hai?',
     '<b>Naye linear combinations (Z = U<sup>T</sup>X)</b> banata hai — original features drop nahi karta! Bina centering, 1st PC origin → mean point ko capture kar lega instead of max variance direction!'),
])
story.append(PageBreak())

head('Lecture visual appendix | Unsupervised and PCA', 'Instructor’s dendrogram and PCA projection drawings')
source_slide('notes/ml/40_Lecture_38_Hierarchical_Clustering.pdf', 29, 'v5_dendrogram', '<b>Course lecture 38, slide 29:</b> Single, Complete aur Average linkage ke inter-cluster distance formulas aur visual intuition.')
source_slide('notes/ml/34_Lecture_32_PCA.pdf', 29, 'v5_pca_projection', '<b>Course lecture 32, slide 29:</b> Subspace dimension trap: N-dimensional vectors u<sub>1</sub>..u<sub>K</sub> ka linear combination N-dimensional vector hota hai jo K-dimensional subspace of R<super>N</super> mein lie karta hai.')
sources(
    '<link href="https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf" color="#087E8B">GATE 2027 DA official syllabus, Section 6.</link>',
    '<link href="https://www.statlearning.com/s/ISLRSeventhPrinting.pdf" color="#087E8B">An Introduction to Statistical Learning, 2nd ed.</link> Unsupervised-learning chapter.',
    'Course PDFs: lectures 32–34 and 37–38, plus the annotated LDA/PCA comparison in lectures 43–44.'
)
savedoc()

# ==============================================================================
# VOLUME 6: NEURAL NETWORKS
# ==============================================================================
newdoc('06_Neural_Networks_and_Backpropagation.pdf', 'Neural Networks &amp; Backpropagation', 'GATE DA ML • Neuron, MLP, parameter count, feed-forward, backprop')
head('01 | The neuron', 'A small function that can be composed into a network')
story.append(P('A neuron computes a weighted sum plus bias, then applies an activation: z = w<super>T</super>x + b, a = g(z). Weights set influence, bias shifts the threshold, and activation introduces nonlinearity. Without nonlinear activations, stacking linear layers still collapses into one single linear map!'))
D = Drawing(440, 105)
for y, label in [(80, 'x1'), (55, 'x2'), (30, 'x3')]:
    D.add(Circle(45, y, 9, fillColor=PALE, strokeColor=TEAL))
    D.add(S(41, y - 3, label, fontName='ArialU', fontSize=7, fillColor=NAVY))
    D.add(Line(54, y, 185, 55, strokeColor=GRAY))
D.add(Circle(205, 55, 16, fillColor=GOLD, strokeColor=NAVY))
D.add(S(198, 52, '∑', fontName='ArialU', fontSize=12, fillColor=NAVY))
D.add(Line(221, 55, 277, 55, strokeColor=NAVY, strokeWidth=2))
D.add(Circle(294, 55, 16, fillColor=PALE, strokeColor=TEAL))
D.add(S(282, 52, 'g(z)', fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(Line(310, 55, 375, 55, strokeColor=NAVY, strokeWidth=2))
D.add(Circle(395, 55, 9, fillColor=GOLD, strokeColor=NAVY))
D.add(S(392, 52, 'a', fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(S(135, 70, 'weights + bias', fontName='ArialU', fontSize=7, fillColor=GRAY))
add_diagram(D, 'Each circle is a computation. A feed-forward network sends values left to right from input through hidden layers to output.')
story.append(P('Common activations: sigmoid σ(z) = 1/(1 + e<super>−z</super>), tanh(z), ReLU max(0, z). Sigmoid maps to (0,1) and is useful for binary output probability; ReLU is a common hidden-layer activation; tanh maps to (−1,1).'))
story.append(PageBreak())

head('02 | Feed-forward MLP', 'Forward pass &amp; parameter counting')
story.append(P('A multilayer perceptron (MLP) has input, one or more hidden layers, and output. Feed-forward means each layer uses earlier layer values; there are no feedback loops. For layer l:'))
story.append(P('<b>z<super>(l)</super> = W<super>(l)</super> a<super>(l−1)</super> + b<super>(l)</super>   ;   a<super>(l)</super> = g<super>(l)</super>(z<super>(l)</super>)</b>', 'FormulaML'))
story.append(P('Work forward in order: inputs → weighted sums → activations → next layer. Use the output activation/loss that matches the task: linear output + squared error for regression; sigmoid + binary cross entropy for binary classification; softmax + cross entropy for mutually exclusive classes.'))
story.append(P('Numerical forward pass: one hidden ReLU unit, z<sub>1</sub> = 1·x<sub>1</sub> + 0.5·x<sub>2</sub> − 1, input (1,2) gives z<sub>1</sub> = 1 and a<sub>1</sub> = ReLU(1) = 1. Output logit z<sub>2</sub> = 2a<sub>1</sub> − 1 = 1, so sigmoid probability ≈ 0.731. For y = 1, binary CE is −ln(0.731) ≈ 0.313.'))
story.append(box('<b>Parameter Counting Formula (Common 1-mark GATE question):</b> Fully connected MLP d → h<sub>1</sub> → h<sub>2</sub> → K with biases:<br/>• Weights = d·h<sub>1</sub> + h<sub>1</sub>·h<sub>2</sub> + h<sub>2</sub>·K &nbsp;&nbsp; • Biases = h<sub>1</sub> + h<sub>2</sub> + K (input layer has NO biases!).<br/>Example: 4 → 5 → 3 → 2 has (4×5 + 5) + (5×3 + 3) + (3×2 + 2) = 25 + 18 + 8 = <b>51 parameters</b>. (Agar question bole “no bias”, to biases add mat karo!)'))
qbox('Annotated Notes • L40–42 BP PDF (p.113–114)', [
    ('<b>[L42 p.113 MSQ]</b> 2-layer FC neural network with 5 input features and 5 neurons in each of the 2 layers. Total parameters (weights + biases)?',
     'Layer 1: 5×5 + 5 = 30; Layer 2: 5×5 + 5 = 30 ⇒ Total = <b>60 parameters!</b> (Option B TRUE!)'),
    ('<b>[L42 p.113 Trap]</b> “Vanishing gradient causes <i>deeper</i> layers (near output) to learn more slowly than earlier layers.” True or False?',
     '<b>FALSE!</b> Vanishing gradient multiplies many factors &lt; 1 backward from loss — so <b>EARLIER layers (near input)</b> learn far more slowly!'),
])
story.append(PageBreak())

head('03 | Backpropagation', 'Reuse the chain rule instead of differentiating the whole net at once')
story.append(P('Forward pass computes the prediction and loss. Backprop computes loss gradients in reverse order, multiplying local derivatives and adding contributions where paths merge. Gradient descent then updates weights; backprop is gradient calculation, not the update rule itself.'))
story.append(P('For output sigmoid + binary cross entropy (OR Softmax + multiclass cross-entropy with one-hot y), the output logit error simplifies cleanly to: <b>δ<super>(L)</super> = a<super>(L)</super> − y</b>. For hidden layer l:'))
story.append(P('<b>δ<super>(l)</super> = (W<super>(l+1)T</super> δ<super>(l+1)</super>)</b> ⊙ <b>g′(z<super>(l)</super>)   ;   ∂L/∂W<super>(l)</super> = δ<super>(l)</super> (a<super>(l−1)</super>)<super>T</super></b>', 'FormulaML'))
story.append(P('Bias gradient is δ<super>(l)</super>. Then W ← W − η ∂L/∂W, b ← b − η ∂L/∂b. In a batch, average or sum gradients according to the objective convention. A missed transpose or wrong layer index is a common algebra error.'))
story.append(P('Tiny chain example', 'H2ML'))
story.append(P('One parameter w feeds a = wx into sigmoid output, with x = 2, w = 0.5, target y = 1. Logit a = 1, p = σ(1) ≈ 0.731. BCE logit derivative is p − y ≈ −0.269. Chain rule: ∂L/∂w = (p − y)x ≈ −0.538. With η = 0.1, w<sub>new</sub> = 0.5 − 0.1(−0.538) = 0.5538. The update raises w, making positive probability higher.'))
story.append(box('<b>Backprop tree rule:</b> move backward from loss. For a chain, multiply local derivatives. If a value affects loss through two branches, add the two gradient contributions at that value.'))
story.append(PageBreak())

head('Activation and gradient intuition', 'Why the choice of nonlinearity matters')
story.append(table(
    ['Activation', 'Formula / range', 'Derivative &amp; Useful mental note'],
    [
        ['Sigmoid', '1/(1+e<super>−z</super>), (0, 1)', 'σ(z)(1−σ(z)) ≤ 0.25; saturates at extremes'],
        ['tanh', '(−1, 1)', '1 − tanh<super>2</super>(z) ≤ 1; zero-centered, can saturate'],
        ['ReLU', 'max(0, z)', '1 for z&gt;0, 0 for z&lt;0; sparse, no positive saturation']
    ],
    [32*mm, 52*mm, 84*mm]
))
story.append(P('Vanishing-gradient intuition: repeated multiplication by derivatives smaller than 1 (like sigmoid’s max 0.25!) shrinks early-layer gradients exponentially with depth, slowing learning.'))
story.append(P('XOR capability trap: a single perceptron (0 hidden layers) can only learn linear boundaries and <b>cannot solve XOR</b> (1 hidden layer with <b>2 nonlinear units</b> is sufficient: e.g. g<sub>1</sub>(x) = x<sub>1</sub>+x<sub>2</sub>−0.5, g<sub>2</sub>(x) = x<sub>1</sub>+x<sub>2</sub>−1.5, output f = g<sub>1</sub>−g<sub>2</sub>−0.5!).'))
qbox('Annotated Notes • L40–42 BP PDF (p.110–116)', [
    ('<b>[L42 p.110–112 Backprop Numeric]</b> Single sigmoid neuron: w=[0.1,−0.5,0.8,0.6], x=[0.3,−0.7,0.5,0.9], target T=0.8, η=0.05, L=½(T−y<sub>1</sub>)<sup>2</sup>. Find s, y<sub>1</sub>, ∂L/∂w<sub>1</sub>!',
     's = w<sup>T</sup>x = <b>1.32</b>; y<sub>1</sub> = σ(1.32) = <b>0.7892</b>. ∂L/∂w<sub>1</sub> = (y<sub>1</sub>−T)·y<sub>1</sub>(1−y<sub>1</sub>)·x<sub>1</sub> = <b>−0.00054</b> ⇒ w<sub>1,new</sub> = 0.1 − 0.05(−0.00054) = <b>0.10003</b>!'),
    ('<b>[L42 p.115–116 MSQ/MCQ]</b> (a) Local grad max: Sigmoid vs tanh? Min of ReLU? (b) “Xavier init keeps layer variances unchanged <i>throughout training</i>” — True/False?',
     '(a) Sigmoid max = <b>0.25</b> (NOT 0.5!); tanh max = <b>1</b>; ReLU min = <b>0</b> (Options C, D!). (b) <b>FALSE!</b> Xavier equalizes variances <i>at initialization</i>, not guaranteed forever!'),
])
story.append(PageBreak())

head('GATE checklist', 'Forward and backward without losing the story')
bullets([
    'Label the task and target shape first; pick output activation and loss accordingly.',
    'Write each layer’s z and a. Compute forward before gradients.',
    'For binary sigmoid + BCE or Softmax + one-hot CE, output delta is a<super>(L)</super> − y. For squared error loss ½(a−y)<super>2</super>, multiply by g′(z<super>(L)</super>) too!',
    'Backprop through layers in reverse; multiply local derivatives and sum at branch points.',
    'Check gradient sign with intuition: if target is 1 but probability is too low, gradient descent should raise the logit.',
    'Keep weights, activations, gradients, and labels’ dimensions compatible.'
])
story.append(P('Basic optimization terms', 'H2ML'))
story.append(P('Epoch = one full pass through training data. Batch = examples used for one gradient update (n<sub>batches</sub> = ⌈N / batch_size⌉ per epoch). Learning rate controls step size. Validation helps select architecture/training settings; final test set is kept separate.'))
story.append(PageBreak())

head('Lecture visual appendix | Neural networks', 'Instructor diagrams: network architecture and annotated backprop graph')
source_slide('notes/ml/41_Lecture_39_Neural_Networks.pdf', 22, 'v6_mlp_architecture', '<b>Course lecture 39, slide 22:</b> Feed-forward layers: input → hidden units → output. Count weights by connections; annotate which layer each bias belongs to.')
source_slide('notes/ml/43_Lecture_40_41_42_BackPropagation.pdf', 50, 'v6_backprop_graph', '<b>Course lecture 40–42, slide 50:</b> Annotated computational graph for backward gradients. Follow arrows from loss toward earlier values; when paths meet, add gradient contributions.')
sources(
    '<link href="https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf" color="#087E8B">GATE 2027 DA official syllabus, Section 6.</link>',
    '<link href="https://www.deeplearningbook.org/contents/mlp.html" color="#087E8B">Goodfellow, Bengio &amp; Courville, Deep Learning, Chapter 6: Deep Feedforward Networks.</link>',
    'Course PDFs: ML lectures 39–42; selected annotated network/backprop diagrams are credited by lecture and slide.'
)
savedoc()

# ==============================================================================
# VOLUME 7: DEEP HINGLISH UPGRADE — MISSING CONCEPTS & MASTER CHEAT-SHEET
# ==============================================================================
def _PM(s, sty='BodyML'):
    if styles[sty].fontName != 'ArialUB':
        s = _unwrap_bold_missing(s)
    return P(s, sty)

def _bul_m(xs):
    for x in xs:
        story.append(_PM('• ' + x))

def _tbl_m(headers, rows, widths=None):
    data = [[_PM(x, 'CellHeadML') for x in headers]] + [[_PM(str(x), 'CellML') for x in row] for row in rows]
    if not widths:
        widths = [168*mm / len(headers)] * len(headers)
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), .4, colors.HexColor('#B9C9D1')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4.5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4.5),
        ('TOPPADDING', (0, 0), (-1, -1), 3.8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE])
    ]))
    return t

def _diag_bv_curve():
    D = Drawing(468, 108)
    D.add(Rect(4, 3, 460, 102, fillColor=colors.HexColor('#F8FBFD'), strokeColor=colors.HexColor('#C7D6DC'), strokeWidth=0.6))
    D.add(S(16, 91, 'Bias-Variance Tradeoff: E[(y - f_hat)^2] = Bias^2 + Var + σ^2', 'ArialUB', 8.2, NAVY))
    ox, oy, pw, ph = 38, 22, 390, 62
    D.add(Line(ox, oy, ox + pw + 8, oy, strokeColor=GRAY, strokeWidth=0.8))
    D.add(Line(ox, oy, ox, oy + ph + 4, strokeColor=GRAY, strokeWidth=0.8))
    D.add(S(ox + 8, 11, 'Underfitting (High Bias)', 'ArialU', 6.9, GRAY))
    D.add(S(ox + pw - 96, 11, 'Overfitting (High Var)', 'ArialU', 6.9, GRAY))
    # Curves across x in [0, 1]
    for i in range(25):
        u0, u1 = i / 25.0, (i + 1) / 25.0
        sig2 = 0.14
        b0, b1 = 0.68 * ((1 - u0) ** 2.3), 0.68 * ((1 - u1) ** 2.3)
        v0, v1 = 0.68 * (u0 ** 2.3), 0.68 * (u1 ** 2.3)
        t0, t1 = sig2 + b0 + v0, sig2 + b1 + v1
        D.add(Line(ox + u0*pw, oy + sig2*ph, ox + u1*pw, oy + sig2*ph, strokeColor=GRAY, strokeWidth=0.9, strokeDashArray=[3, 2]))
        D.add(Line(ox + u0*pw, oy + b0*ph, ox + u1*pw, oy + b1*ph, strokeColor=TEAL, strokeWidth=1.4))
        D.add(Line(ox + u0*pw, oy + v0*ph, ox + u1*pw, oy + v1*ph, strokeColor=colors.HexColor('#D97706'), strokeWidth=1.4))
        D.add(Line(ox + u0*pw, oy + t0*ph, ox + u1*pw, oy + t1*ph, strokeColor=RED, strokeWidth=1.7))
    # Sweet spot vertical line at u = 0.5
    mx = ox + 0.5 * pw
    D.add(Line(mx, oy, mx, oy + ph + 2, strokeColor=GREEN, strokeWidth=1.0, strokeDashArray=[3, 2]))
    D.add(Circle(mx, oy + (0.14 + 2*0.68*(0.5**2.3))*ph, 2.8, fillColor=GREEN, strokeColor=GREEN))
    D.add(S(mx - 22, oy + 52, 'Sweet Spot', 'ArialUB', 7.0, GREEN))
    D.add(S(ox + 16, oy + 49, 'Bias^2', 'ArialUB', 7.2, TEAL))
    D.add(S(ox + pw - 42, oy + 49, 'Variance', 'ArialUB', 7.2, colors.HexColor('#D97706')))
    D.add(S(ox + pw - 96, oy + 62, 'Total Test Error', 'ArialUB', 7.2, RED))
    D.add(S(ox + pw - 52, oy + 12, 'σ^2 (floor)', 'ArialU', 6.7, GRAY))
    return D

def _diag_ridge_lasso():
    D = Drawing(468, 118)
    # Left panel: Ridge L2 circle
    D.add(Rect(4, 3, 224, 112, fillColor=colors.HexColor('#F8FBFD'), strokeColor=colors.HexColor('#C7D6DC'), strokeWidth=0.6))
    D.add(S(16, 102, 'Ridge (L2): w1^2 + w2^2 <= t  (Smooth)', 'ArialUB', 7.8, NAVY))
    cx, cy = 96, 48
    D.add(Line(cx - 56, cy, cx + 82, cy, strokeColor=GRAY, strokeWidth=0.6))
    D.add(Line(cx, cy - 31, cx, cy + 38, strokeColor=GRAY, strokeWidth=0.6))
    D.add(S(cx + 84, cy - 3, 'w1', 'ArialU', 7.0, GRAY))
    D.add(S(cx - 12, cy + 36, 'w2', 'ArialU', 7.0, GRAY))
    D.add(Circle(cx, cy, 23, fillColor=colors.HexColor('#CCFBF1'), strokeColor=TEAL, strokeWidth=1.4))
    # Shifted OLS center + ellipses (approximated with polygons)
    ox, oy = cx + 38, cy + 20
    for rx, ry, sw in [(11, 7, 0.7), (20, 12, 0.9), (28, 17, 1.1)]:
        pts = []
        for k in range(28):
            ang = 2 * math.pi * k / 28.0
            px = ox + rx * math.cos(ang) * 0.85 - ry * math.sin(ang) * 0.52
            py = oy + rx * math.cos(ang) * 0.52 + ry * math.sin(ang) * 0.85
            pts.extend([px, py])
        D.add(Polygon(pts, fillColor=None, strokeColor=colors.HexColor('#D97706'), strokeWidth=sw))
    D.add(Circle(ox, oy, 2.2, fillColor=NAVY, strokeColor=NAVY))
    D.add(S(ox + 4, oy - 3, 'OLS', 'ArialUB', 6.4, NAVY))
    D.add(Circle(cx + 20, cy + 11, 2.8, fillColor=RED, strokeColor=RED))
    D.add(S(14, 9, 'Both w1, w2 small (rarely 0!)', 'ArialU', 6.9, TEAL))

    # Right panel: LASSO L1 diamond
    D.add(Rect(240, 3, 224, 112, fillColor=colors.HexColor('#F8FBFD'), strokeColor=colors.HexColor('#C7D6DC'), strokeWidth=0.6))
    D.add(S(252, 102, 'LASSO (L1): |w1| + |w2| <= t  (Sparse!)', 'ArialUB', 7.8, NAVY))
    cx2, cy2 = 332, 48
    D.add(Line(cx2 - 56, cy2, cx2 + 82, cy2, strokeColor=GRAY, strokeWidth=0.6))
    D.add(Line(cx2, cy2 - 31, cx2, cy2 + 38, strokeColor=GRAY, strokeWidth=0.6))
    D.add(S(cx2 + 84, cy2 - 3, 'w1', 'ArialU', 7.0, GRAY))
    D.add(S(cx2 - 12, cy2 + 36, 'w2', 'ArialU', 7.0, GRAY))
    # Diamond
    D.add(Polygon([cx2, cy2 + 23, cx2 + 23, cy2, cx2, cy2 - 23, cx2 - 23, cy2], fillColor=colors.HexColor('#FEF3C7'), strokeColor=colors.HexColor('#B45309'), strokeWidth=1.4))
    ox2, oy2 = cx2 + 20, cy2 + 31
    for rx, ry, sw in [(8, 5, 0.7), (15, 9, 0.9), (22, 13, 1.1)]:
        pts = []
        for k in range(28):
            ang = 2 * math.pi * k / 28.0
            px = ox2 + rx * math.cos(ang) * 0.85 - ry * math.sin(ang) * 0.52
            py = oy2 + rx * math.cos(ang) * 0.52 + ry * math.sin(ang) * 0.85
            pts.extend([px, py])
        D.add(Polygon(pts, fillColor=None, strokeColor=colors.HexColor('#D97706'), strokeWidth=sw))
    D.add(Circle(ox2, oy2, 2.2, fillColor=NAVY, strokeColor=NAVY))
    D.add(S(ox2 + 4, oy2 - 3, 'OLS', 'ArialUB', 6.4, NAVY))
    D.add(Circle(cx2, cy2 + 23, 3.0, fillColor=RED, strokeColor=RED))
    D.add(S(cx2 - 42, cy2 + 21, 'w1 = 0!', 'ArialUB', 7.0, RED))
    D.add(S(250, 9, 'Hits sharp corner -> exact sparsity!', 'ArialU', 6.9, colors.HexColor('#92400E')))
    return D

def _diag_backprop_graph():
    D = Drawing(468, 96)
    D.add(Rect(4, 3, 460, 90, fillColor=colors.HexColor('#F8FBFD'), strokeColor=colors.HexColor('#C7D6DC'), strokeWidth=0.6))
    D.add(S(14, 79, 'Backprop Trace (NumPy + FD verified): Top = Forward, Bottom = Backward dL/d(.)', 'ArialUB', 7.7, NAVY))
    nodes = [
        (36,  'x=2',      PALE,   NAVY),
        (114, 'z1=1.0',   PALE,   TEAL),
        (202, 'a1=0.731', GOLD,   colors.HexColor('#B45309')),
        (294, 'yh=0.731', PALE,   TEAL),
        (394, 'L=0.036',  colors.HexColor('#FEE2E2'), RED),
    ]
    for i in range(len(nodes) - 1):
        x1, x2 = nodes[i][0] + 22, nodes[i+1][0] - 22
        D.add(Line(x1, 47, x2, 47, strokeColor=NAVY, strokeWidth=1.2))
        D.add(Polygon([x2, 47, x2-5, 50, x2-5, 44], fillColor=NAVY, strokeColor=NAVY))
        D.add(Line(x2, 34, x1, 34, strokeColor=RED, strokeWidth=1.0, strokeDashArray=[3, 2]))
        D.add(Polygon([x1, 34, x1+5, 37, x1+5, 31], fillColor=RED, strokeColor=RED))
    for cx, lbl, fill, stc in nodes:
        D.add(Rect(cx - 22, 30, 44, 24, rx=3, ry=3, fillColor=fill, strokeColor=stc, strokeWidth=1.0))
        D.add(S(cx - 18, 39, lbl, 'ArialUB', 6.8, NAVY))
    # Op labels above arrows
    D.add(S(58, 56, 'w1=0.5', 'ArialU', 6.5, NAVY))
    D.add(S(142, 56, 'sigmoid', 'ArialU', 6.5, NAVY))
    D.add(S(232, 56, 'w2=1.0', 'ArialU', 6.5, NAVY))
    D.add(S(320, 56, '0.5(yh-1)^2', 'ArialU', 6.3, NAVY))
    # Gradient labels below arrows
    D.add(S(52, 16, 'dw1=-0.106', 'ArialU', 6.4, RED))
    D.add(S(136, 16, 'dz1=-0.053', 'ArialU', 6.4, RED))
    D.add(S(224, 16, 'dw2=-0.197', 'ArialU', 6.4, RED))
    D.add(S(320, 16, 'dyh=-0.269', 'ArialU', 6.4, RED))
    return D

newdoc('07_Deep_Upgrade_Missing_Concepts_and_Cheat_Sheet.pdf', 'ML Deep Upgrade &amp; Master Cheat-Sheet', 'GATE DA ML • Perceptron, Bias-Variance Proof, R², Ridge/LASSO, Softmax, LDA, Trees, K-means++, Backprop')

# PAGE 1: PERCEPTRON + BIAS-VARIANCE EXACT PROOF
head('01 | Perceptron &amp; Bias-Variance Proof', 'Convergence bound, XOR failure &amp; exact E[(y − f̂)²] derivation')
story.append(_PM('<b>Perceptron Algorithm:</b> Binary y ∈ {−1, +1}. Predict ŷ = sign(w<sup>T</sup>x + b). Mistake hone par sirf update karo: <b><code>w ← w + y<sub>i</sub>x<sub>i</sub></code></b> (correct point pe zero update!). <b>Convergence Theorem:</b> If data linearly separable with unit w* margin <code>γ = min y<sub>i</sub>(w*<sup>T</sup>x<sub>i</sub>) &gt; 0</code> and <code>‖x<sub>i</sub>‖ ≤ R</code>, then starting from w=0, max mistakes <b><code>≤ (R / γ)<sup>2</sup></code></b>! (Worked: R=√5=2.236, γ=3/√2=2.121 ⇒ bound = <b>1.11 ⇒ ≤ 1 mistake!</b>) <b>TRAP:</b> Data non-separable (e.g. <b>XOR</b>) ho toh Perceptron <b>NEVER converges</b> (loops forever)!'))
story.append(Spacer(1, 2))
story.append(_diag_bv_curve())
story.append(Spacer(1, 2))
story.append(box(_unwrap_bold_missing(
    '<b>Exact Bias-Variance Decomposition Proof (y = f(x) + ε, E[ε] = 0, Var(ε) = σ<sup>2</sup>):</b><br/>'
    'Write <code>f̂ − f = (f̂ − E[f̂]) + (E[f̂] − f)</code> and take expectation over training sets D &amp; noise ε:<br/>'
    '• <code>E[(y − f̂)<sup>2</sup>] = E[(f + ε − f̂)<sup>2</sup>] = E[(f − f̂)<sup>2</sup>] + E[ε<sup>2</sup>]</code> (cross term <code>2E[ε(f−f̂)] = 0</code> since ε indep of D!)<br/>'
    '• Expand <code>E[(f − E[f̂] + E[f̂] − f̂)<sup>2</sup>] = <b>(E[f̂] − f)<sup>2</sup></b> + <b>E[(f̂ − E[f̂])<sup>2</sup>]</b></code> (cross term = 0 since <code>E[f̂ − E[f̂]] = 0</code>!)<br/>'
    '<b>Result:</b> <b><code>E[(y − f̂)<sup>2</sup>] = Bias<sup>2</sup>(f̂) + Var(f̂) + σ<sup>2</sup></code></b> — <b>σ<sup>2</sup> irreducible noise</b> hai, koi model usse kam nahi kar sakta!'
), GOLD))
story.append(Spacer(1, 4))
qbox('Self-Check • Perceptron &amp; Bias-Variance', [
    ('<b>[Perceptron Trap]</b> Kisi dataset ko 1.5× scale kar diya (x ← 1.5x). Mistake bound (R/γ)<sup>2</sup> badhega ya same rahega?',
     '<b>SAME!</b> R bhi 1.5× hoga aur margin γ bhi 1.5× ⇒ ratio <b>R/γ unchanged</b>!'),
    ('<b>[BV Effect]</b> Bagging (Random Forest) vs Boosting — kaun primarily <b>Variance</b> kam karta hai aur kaun <b>Bias</b>?',
     '<b>Bagging / RF</b> averages deep independent trees ⇒ <b>Variance ↓↓</b>! <b>Boosting</b> adds weak learners sequentially ⇒ <b>Bias ↓↓</b>!'),
])
story.append(PageBreak())

# PAGE 2: R^2, ADJUSTED R^2, RIDGE vs LASSO GEOMETRY
head('02 | R², Adjusted R² &amp; Ridge vs LASSO', 'Junk-feature penalty, soft-thresholding &amp; L1 diamond sparsity')
story.append(_PM('<b>R<sup>2</sup> vs Adjusted R<sup>2</sup> (Regression Evaluation Trap):</b> <code>R<sup>2</sup> = 1 − SS<sub>res</sub> / SS<sub>tot</sub></code>. Ordinary Least Squares mein training set par koi bhi <b>useless/random feature</b> add karne se <code>SS<sub>res</sub></code> kabhi nahi badhta ⇒ <b>training R<sup>2</sup> NEVER decreases!</b> Solution: <b><code>Adj R<sup>2</sup> = 1 − (1 − R<sup>2</sup>)(n − 1)/(n − p − 1)</code></b> (penalizes number of features p!).'))
_bul_m([
    '<b>Worked Check (n = 20):</b> p = 2 features pe R<sup>2</sup> = 0.80 ⇒ <b>Adj R<sup>2</sup> = 0.7765</b>. Ab 3 junk features add kiye (p = 5) aur R<sup>2</sup> thoda badha 0.81 → <b>Adj R<sup>2</sup> GIR KE 0.7421 ho gaya!</b>',
    '<b>Negative R<sup>2</sup> Trap:</b> Training R<sup>2</sup> ∈ [0, 1] (with intercept), par <b>TEST R<sup>2</sup> negative ho sakta hai!</b> (e.g. y<sub>true</sub>=[1,2,3], y<sub>pred</sub>=[4,2,0] ⇒ SS<sub>res</sub>=18, SS<sub>tot</sub>=2 ⇒ <b>R<sup>2</sup> = −8.00</b> — mean predict karne se bhi bura!).',
])
story.append(Spacer(1, 2))
story.append(_diag_ridge_lasso())
story.append(Spacer(1, 2))
story.append(_tbl_m(
    ['Regularizer', 'Penalty &amp; 1D Closed Form (orthonormal X)', 'Worked (λ = 1.0)', 'Key Geometry / Trap'],
    [
        ['<b>Ridge (L2)</b>', '+ λ∑w<sub>j</sub><sup>2</sup>   |   <code>w<sub>j</sub> = z<sub>j</sub> / (1 + λ)</code>', 'z=2.0 → <b>1.00</b>\nz=0.6 → <b>0.30</b>', 'Smooth circle! Shrinks smoothly, <b>NEVER exact 0</b> (closed form: (X<sup>T</sup>X+λI)<sup>−1</sup>X<sup>T</sup>y)!'],
        ['<b>LASSO (L1)</b>', '+ λ∑|w<sub>j</sub>|   |   <code>sign(z)·max(0, |z| − λ)</code>', 'z=2.0 → <b>1.00</b>\nz=0.6 → <b>0.00!</b>', 'Sharp diamond corners on axes ⇒ <b>EXACT zero sparsity</b> (automatic feature selection)!'],
    ],
    [27*mm, 54*mm, 30*mm, 57*mm]
))
story.append(Spacer(1, 3))
qbox('Self-Check • R² &amp; Regularization', [
    ('<b>[R² vs Adj R²]</b> Can Adjusted R<sup>2</sup> ever be greater than R<sup>2</sup>? And can R<sup>2</sup> be negative on training data with intercept?',
     'Adj R<sup>2</sup> ≤ R<sup>2</sup> always (when p ≥ 1 &amp; R<sup>2</sup> &lt; 1). Training R<sup>2</sup> with intercept is always ≥ 0; <b>TEST R<sup>2</sup> CAN be negative!</b>'),
    ('<b>[LASSO Trap]</b> Ridge aur LASSO lagane se pehle <b>feature standardization</b> (mean 0, std 1) kyun mandatory hai?',
     'Penalty <code>‖w‖</code> sab weights pe equal lagti hai! Agar x<sub>1</sub> km mein aur x<sub>2</sub> mm mein ho, toh w<sub>1</sub> unfairly crush ho jaayega!'),
])
story.append(PageBreak())

# PAGE 3: SOFTMAX JACOBIAN + LDA FISHER CRITERION
head('03 | Softmax Derivative &amp; LDA Fisher Criterion', 'Why Softmax + Cross-Entropy collapses to (s − y) &amp; LDA vs PCA')
story.append(_PM('<b>Softmax:</b> Raw logits z = [z<sub>1</sub>..z<sub>K</sub>] ko valid probabilities mein convert karta hai: <b><code>s<sub>i</sub> = e<sup>z<sub>i</sub></sup> / ∑<sub>k</sub> e<sup>z<sub>k</sub></sup></code></b> (shift-invariant: z − max(z) prevents overflow!). <b>Exact Jacobian (∂s<sub>i</sub>/∂z<sub>j</sub>):</b> <code>s<sub>i</sub>(1 − s<sub>i</sub>)</code> if <b>i = j</b>, and <b><code>−s<sub>i</sub>s<sub>j</sub></code></b> if <b>i ≠ j</b>!'))
story.append(box(_unwrap_bold_missing(
    '<b>Magic Collapse — Softmax + Multiclass Cross-Entropy (L = −∑ y<sub>k</sub> ln s<sub>k</sub>):</b><br/>'
    'Chain rule: <code>∂L/∂z<sub>j</sub> = ∑<sub>i</sub> (−y<sub>i</sub>/s<sub>i</sub>)·s<sub>i</sub>(δ<sub>ij</sub> − s<sub>j</sub>) = −y<sub>j</sub> + s<sub>j</sub>(∑y<sub>i</sub>) = <b>s<sub>j</sub> − y<sub>j</sub></b></code> (since ∑y<sub>i</sub> = 1 for one-hot y)!<br/>'
    '<b>Worked (NumPy Verified):</b> z = [2, 1, 0], y = [1, 0, 0] ⇒ s = <b>[0.6652, 0.2447, 0.0900]</b>; J[0,0] = <b>0.2227</b>, J[0,1] = <b>−0.1628</b>; CE Loss = −ln(0.6652) = <b>0.4076</b>; gradient <b><code>∂L/∂z = s − y = [−0.3348, +0.2447, +0.0900]</code></b> (sum = 0 ✓!).'
), PALE))
story.append(Spacer(1, 3))
story.append(_PM('<b>LDA (Linear Discriminant Analysis) — Fisher Criterion:</b> Supervised projection! Goal: <b>maximize between-class separation</b> relative to <b>within-class scatter</b>:'))
story.append(_PM('<b>J(w) = (w<sup>T</sup> S<sub>B</sub> w) / (w<sup>T</sup> S<sub>W</sub> w)     ⇒     S<sub>W</sub><sup>−1</sup> S<sub>B</sub> w = λ w</b>', 'FormulaML'))
_bul_m([
    '<b>2-Class Closed Form:</b> <code>S<sub>B</sub> = (μ<sub>2</sub>−μ<sub>1</sub>)(μ<sub>2</sub>−μ<sub>1</sub>)<sup>T</sup></code> (rank 1!), <code>S<sub>W</sub> = ∑<sub>c</sub> ∑<sub>x∈c</sub> (x−μ<sub>c</sub>)(x−μ<sub>c</sub>)<sup>T</sup></code> ⇒ <b><code>w ∝ S<sub>W</sub><sup>−1</sup>(μ<sub>2</sub> − μ<sub>1</sub>)</code></b>!',
    '<b>Worked (NumPy Verified):</b> C<sub>1</sub>={(1,2),(2,3),(3,3)} → μ<sub>1</sub>=(2, 2.67); C<sub>2</sub>={(4,1),(5,2),(6,1)} → μ<sub>2</sub>=(5, 1.33); S<sub>W</sub>=[[4,1],[1,1.33]] ⇒ <b>w<sub>LDA</sub> = [1.231, −1.923]</b> (unit [0.539, −0.842]).',
    '<b>#1 GATE Trap — Max Components:</b> PCA gives up to <b>d</b> components (unsupervised, ignores labels!). <b>LDA gives AT MOST <code>min(d, C − 1)</code> components</b> (rank(S<sub>B</sub>) ≤ C − 1)! Binary classification (C=2) ⇒ max <b>1</b> LDA axis!',
])
story.append(Spacer(1, 3))
qbox('Self-Check • Softmax &amp; LDA vs PCA', [
    ('<b>[Softmax Shift]</b> z = [1002, 1001, 1000] vs [2, 1, 0] — Softmax output probabilities alag hongi ya exact same?',
     '<b>EXACT SAME [0.6652, 0.2447, 0.0900]!</b> Constant shift c cancels in e<sup>z+c</sup>/∑e<sup>z+c</sup> — use z − max(z) for numerical stability!'),
    ('<b>[LDA Rank Trap]</b> 50-dimensional dataset with 3 classes. Max linear discriminants possible in LDA vs PCA?',
     'LDA: max C − 1 = <b>2 axes</b>! PCA: max min(n−1, 50) (up to <b>50 axes</b>, ignores class labels!).'),
])
story.append(PageBreak())

# PAGE 4: DECISION TREES (ENTROPY / IG / GR / REG TREE MSE) + K-MEANS++ / SILHOUETTE
head('04 | Decision Trees, K-means++ &amp; Silhouette', 'Worked Entropy/IG/Gain-Ratio, Regression Tree MSE &amp; clustering metrics')
story.append(_tbl_m(
    ['Metric / Algorithm', 'Formula &amp; Core Logic', 'Worked Numerical (NumPy Verified)'],
    [
        ['<b>Entropy &amp; Info Gain</b>\n(ID3 / Classification)', 'H(S) = −∑ p<sub>k</sub> log<sub>2</sub> p<sub>k</sub>\nIG = H(parent) − ∑ (|S<sub>v</sub>|/|S|)·H(S<sub>v</sub>)', 'Parent (4+,4−): H = <b>1.000</b>. Split (3+,1−)|(1+,3−): H<sub>child</sub> = <b>0.8113</b> ⇒ <b>IG = 0.1887</b>!'],
        ['<b>Gain Ratio (C4.5)</b>\n[ID Column Trap!]', 'SplitInfo IV = −∑ (|S<sub>v</sub>|/|S|) log<sub>2</sub>(|S<sub>v</sub>|/|S|)\n<b>GR = IG / IV</b>', 'High-card ID split (4 pure leaves of 2): IG=1.0, IV=<b>2.0</b> ⇒ GR=<b>0.50</b> (penalized vs binary split IV=1.0!).'],
        ['<b>Regression Tree</b>\n[MSE Split Criterion]', 'Predict leaf <b>mean (avg y)</b>; minimize weighted MSE = ∑ (n<sub>v</sub>/n)·Var(S<sub>v</sub>)', 'y = [1, 2, 3 | 10, 11]: parent mean 5.4, MSE = <b>17.84</b> → split MSE = <b>0.50</b> (drop = <b>17.34!</b>).'],
        ['<b>K-means++ Init</b>\n(Beats random seed)', 'Pick 1st center randomly; next center chosen with prob <b>∝ D(x)<sup>2</sup></b> (min dist to chosen)', 'Nearest-center distances d = [1, 2, 4] ⇒ d<sup>2</sup> = [1, 4, 16] ⇒ probs <b>1/21, 4/21, 16/21</b>!'],
        ['<b>Silhouette Score</b>\n∈ [−1, +1] (higher=better)', 'a(i) = avg intra-cluster dist; b(i) = min avg dist to other cluster.\n<b>s(i) = (b − a) / max(a, b)</b>', 'a = 1.5, b = 6.0 ⇒ s = (6.0 − 1.5)/6.0 = <b>+0.75</b> (well clustered! s &lt; 0 ⇒ wrong cluster!).'],
    ],
    [34*mm, 64*mm, 70*mm]
))
story.append(Spacer(1, 3))
story.append(box(_unwrap_bold_missing(
    '<b>3 Fast Exam Traps (Trees &amp; Clustering):</b><br/>'
    '• <b>Pure Node:</b> Entropy = 0, Gini = 0. Binary max: Entropy = <b>1.0</b> (at p=0.5), Gini = <b>0.5</b> (at p=0.5)!<br/>'
    '• <b>Feature Scaling:</b> Decision Trees &amp; Random Forests are <b>scale-invariant</b> (monotonic transforms change nothing!). K-means, KNN, SVM, PCA &amp; Ridge/LASSO <b>REQUIRE scaling!</b><br/>'
    '• <b>K-means Trap:</b> Minimizes SSE (within-cluster variance), guaranteed to converge to a <b>local min</b> (not global!), sensitive to outliers &amp; non-spherical clusters!'
), GOLD))
story.append(Spacer(1, 3))
qbox('Self-Check • Trees &amp; Clustering', [
    ('<b>[Gini vs Entropy]</b> Binary node with 60% class + and 40% class −. Find exact Gini impurity.',
     'Gini = 1 − (0.6<sup>2</sup> + 0.4<sup>2</sup>) = 1 − (0.36 + 0.16) = <b>0.48</b>!'),
    ('<b>[Silhouette Boundary]</b> If a point has a(i) = 0 (singleton cluster or identical points), what is standard convention for s(i)?',
     'By convention <b>s(i) = 0</b>! And s(i) ≈ +1 means compact &amp; well-separated; s(i) &lt; 0 means likely misassigned!'),
])
story.append(PageBreak())

# PAGE 5: FULL BACKPROPAGATION COMPUTATION GRAPH TRACE
head('05 | Full Backpropagation Graph Trace', 'Step-by-step forward + backward + weight update (FD verified!)')
story.append(_PM('<b>Setup:</b> Single input <code>x = 2</code>, hidden sigmoid neuron (<code>w<sub>1</sub> = 0.5, b<sub>1</sub> = 0</code>), linear output (<code>w<sub>2</sub> = 1.0, b<sub>2</sub> = 0</code>), target <code>y = 1</code>, MSE loss <code>L = ½(ŷ − y)<sup>2</sup></code>, learning rate <code>η = 0.5</code>.'))
story.append(Spacer(1, 2))
story.append(_diag_backprop_graph())
story.append(Spacer(1, 2))
story.append(_tbl_m(
    ['Step', 'Direction', 'Equation', 'Exact Value (verified)'],
    [
        ['1. z<sub>1</sub> = w<sub>1</sub>x + b<sub>1</sub>', 'Forward', '0.5 × 2 + 0', '<b>1.0000</b>'],
        ['2. a<sub>1</sub> = σ(z<sub>1</sub>)', 'Forward', '1 / (1 + e<sup>−1</sup>)', '<b>0.7311</b>'],
        ['3. ŷ = w<sub>2</sub>a<sub>1</sub> + b<sub>2</sub>', 'Forward', '1.0 × 0.7311 + 0', '<b>0.7311</b>'],
        ['4. L = ½(ŷ − y)<sup>2</sup>', 'Forward', '0.5 × (0.7311 − 1)<sup>2</sup>', '<b>0.0362</b>'],
        ['5. ∂L/∂ŷ', 'Backward', 'ŷ − y', '<b>−0.2689</b>'],
        ['6. ∂L/∂w<sub>2</sub>', 'Backward', '(∂L/∂ŷ) · a<sub>1</sub> = −0.2689 × 0.7311', '<b>−0.1966</b>'],
        ['7. ∂L/∂a<sub>1</sub>', 'Backward', '(∂L/∂ŷ) · w<sub>2</sub> = −0.2689 × 1.0', '<b>−0.2689</b>'],
        ['8. ∂L/∂z<sub>1</sub>', 'Backward', '(∂L/∂a<sub>1</sub>) · a<sub>1</sub>(1 − a<sub>1</sub>) = −0.2689 × 0.1966', '<b>−0.0529</b>'],
        ['9. ∂L/∂w<sub>1</sub>', 'Backward', '(∂L/∂z<sub>1</sub>) · x = −0.0529 × 2', '<b>−0.1058</b>'],
        ['10. Update (η=0.5)', 'GD Step', 'w<sub>2</sub>: 1.0 − 0.5(−0.1966) | w<sub>1</sub>: 0.5 − 0.5(−0.1058)', '<b>w<sub>2</sub>=1.0983, w<sub>1</sub>=0.5529</b>'],
    ],
    [34*mm, 24*mm, 72*mm, 38*mm]
))
story.append(Spacer(1, 3))
story.append(box(_unwrap_bold_missing(
    '<b>Sanity Check (Finite Differences):</b> <code>(L(w+ε) − L(w−ε))/(2ε)</code> gives <b>∂L/∂w<sub>1</sub> = −0.105754</b> and <b>∂L/∂w<sub>2</sub> = −0.196612</b> — EXACT match! Sign check: ŷ = 0.731 &lt; y = 1, so GD <b>raises both w<sub>1</sub> and w<sub>2</sub></b> to pull ŷ up toward 1!'
), PALE))
story.append(Spacer(1, 3))
qbox('Self-Check • Backprop Shortcuts', [
    ('<b>[Branching Rule]</b> Agar node <code>h</code> loss ko 2 paths se feed karta hai (ek residual skip + ek layer), toh <code>∂L/∂h</code> kaise banega?',
     '<b>ADD both upstream gradients!</b> <code>∂L/∂h = (∂L/∂h)<sub>path1</sub> + (∂L/∂h)<sub>path2</sub></code> (multivariate chain rule!).'),
    ('<b>[Dead ReLU]</b> ReLU neuron ka pre-activation <code>z = −2.3</code> aa raha hai. Uske backward gradient <code>∂L/∂w</code> pe kya hoga?',
     'ReLU′(−2.3) = <b>0</b> ⇒ local gradient zero ⇒ <b>∂L/∂w = 0</b> (neuron stops updating — “dying ReLU”!).'),
])
story.append(PageBreak())

# PAGE 6: 1-PAGE MASTER CHEAT-SHEET & TOP 12 GATE DA ML TRAPS
head('06 | Rapid Revision • 30 Min Before Mock', 'Machine Learning — Master Cheat-Sheet &amp; Top 12 GATE DA Traps')
story.append(_tbl_m(
    ['Topic', 'Must-Remember Formula', 'Instant Trap Check'],
    [
        ['Perceptron', 'w ← w + y<sub>i</sub>x<sub>i</sub>; mistakes ≤ (R/γ)<sup>2</sup>', 'Scaling x preserves R/γ! XOR fails!'],
        ['Bias-Variance', 'E[(y−f̂)<sup>2</sup>] = Bias<sup>2</sup> + Var + σ<sup>2</sup>', 'Bagging ↓Var; Boosting ↓Bias; σ<sup>2</sup> irreducible!'],
        ['R<sup>2</sup> / Adj R<sup>2</sup>', '1 − (1−R<sup>2</sup>)(n−1)/(n−p−1)', 'Junk feature ↑R<sup>2</sup>, ↓Adj R<sup>2</sup>! Test R<sup>2</sup> &lt; 0 ok!'],
        ['Ridge / LASSO', 'L2: z/(1+λ) • L1: sign(z)(|z|−λ)<sub>+</sub>', 'L1 diamond = <b>exact 0</b>! Scale features first!'],
        ['Logistic / Softmax', 'BCE: s − y • J<sub>ij</sub> = s<sub>i</sub>(δ<sub>ij</sub> − s<sub>j</sub>)', 'Shift z−max(z) leaves Softmax unchanged!'],
        ['SVM (Soft)', 'min ½‖w‖<sup>2</sup> + C∑ξ<sub>i</sub>; margin = 1/‖w‖', 'C↑ ⇒ ξ↓ ⇒ margin↓ (overfit)! SV: y<sub>i</sub>f(x<sub>i</sub>)≤1!'],
        ['PCA vs LDA', 'PCA: S u = λu • LDA: S<sub>W</sub><sup>−1</sup>S<sub>B</sub> w = λw', 'LDA max <b>C−1</b> axes (supervised)! Center X for PCA!'],
        ['Trees (ID3/C4.5)', 'GR = IG / IV; Gini = 1−∑p<sub>k</sub><sup>2</sup>', 'ID cols inflate IG! Trees are scale-invariant!'],
        ['K-means++ / Silh', 'p(x) ∝ D(x)<sup>2</sup> • s = (b−a)/max(a,b)', 'Local min only! Outliers hurt K-means!'],
        ['MLP / Backprop', 'δ<sup>(l)</sup> = (W<sup>(l+1)T</sup>δ<sup>(l+1)</sup>)⊙g′(z<sup>(l)</sup>)', 'Sigmoid max deriv = <b>0.25</b>! Early layers vanish!'],
    ],
    [29*mm, 73*mm, 66*mm]
))
story.append(Spacer(1, 3))
story.append(_PM('Top 12 Last-Minute GATE DA Machine Learning Traps', 'H2ML'))
_bul_m([
    '<b>1. Linear Regression Closed Form:</b> Normal eq <code>(X<sup>T</sup>X)<sup>−1</sup>X<sup>T</sup>y</code> fails if columns are collinear — Ridge adds <code>+λI</code> to make it invertible!',
    '<b>2. Training R<sup>2</sup> Trap:</b> Adding ANY junk feature never lowers training R<sup>2</sup>; always check <b>Adjusted R<sup>2</sup></b> or CV error!',
    '<b>3. Logistic Regression without Regularization:</b> On linearly separable data, <b>‖w‖ → ∞</b> (sigmoid step sharpens to minimize CE toward 0)!',
    '<b>4. Soft-Margin SVM Slack ξ<sub>i</sub>:</b> Outside margin = <b>0</b>; on margin = <b>0</b>; inside margin (correct side) = <b>(0, 1)</b>; on boundary = <b>1</b>; misclassified = <b>&gt; 1</b>!',
    '<b>5. SVM Class Penalty C<sub>+</sub> ↑:</b> Raising penalty on positive slack pushes boundary <b>toward the negative class</b> (fewer + errors)!',
    '<b>6. Feature Scaling Mandatory:</b> KNN, K-means, SVM, PCA, Ridge/LASSO, Gradient Descent — <b>NOT</b> Decision Trees / Random Forests!',
    '<b>7. LDA Max Dimensions:</b> Binary class (C=2) ⇒ max <b>1</b> discriminant axis (C − 1), even if d = 100!',
    '<b>8. Decision Tree ID Column Trap:</b> High-cardinality attributes win raw Info Gain; <b>Gain Ratio</b> divides by SplitInfo IV!',
    '<b>9. K-means vs Hierarchical:</b> K-means gives local min, needs K, loves spheres; Single-linkage suffers <b>chaining</b>!',
    '<b>10. Precision vs Recall:</b> Medical screening (don’t miss sick) → maximize <b>Recall</b>! Spam filter (don’t block real mail) → <b>Precision</b>!',
    '<b>11. Vanishing Gradient Layer:</b> Hurts <b>EARLY layers (near input)</b> the most, NOT layers near the output!',
    '<b>12. Parameter Counting (Bias Check):</b> FC layer d → h has <b>d·h + h</b> params (d·h if question says “no bias”); input layer has NO biases!',
])
story.append(Spacer(1, 2))
story.append(box(_unwrap_bold_missing(
    '<b>Verification Note:</b> All 7 ML Volumes preserved intact (incl. Vol 3 SVM Quiz 8 fixes + all 14+4 purple Q-boxes + all GO Classes slide figures). New Vol 7 diagrams (BV curve, L1/L2 geometry, Backprop graph) &amp; ALL numericals verified in NumPy + finite differences!'
), PALE))
savedoc()

# Volume 3: regenerate from build_svm_notes.py so fixes in Vol 3 are included, and sync to notes/ml/SVM_L22_to_L24B_Complete_Notes.pdf
svm_builder = os.path.join(OUTDIR, 'build_svm_notes.py')
runpy.run_path(svm_builder, run_name='__main__')
svm_vol3 = os.path.join(OUTDIR, '03_Support_Vector_Machines.pdf')
svm_copy = os.path.join(ROOT, 'notes/ml/SVM_L22_to_L24B_Complete_Notes.pdf')
shutil.copy2(svm_vol3, svm_copy)
print('built', svm_vol3, 'and synced', svm_copy)

# Combined, ordered study book
order = [
    '01_Learning_Foundations_and_Regression.pdf',
    '02_Classification_Algorithms.pdf',
    '03_Support_Vector_Machines.pdf',
    '04_Model_Evaluation_and_Decision_Trees.pdf',
    '05_Unsupervised_Learning_and_PCA.pdf',
    '06_Neural_Networks_and_Backpropagation.pdf',
    '07_Deep_Upgrade_Missing_Concepts_and_Cheat_Sheet.pdf'
]
writer = PdfWriter()
for name in order:
    reader = PdfReader(os.path.join(OUTDIR, name))
    for page in reader.pages:
        writer.add_page(page)
master = os.path.join(OUTDIR, 'GATE_DA_ML_Complete_Study_Notes.pdf')
with open(master, 'wb') as f:
    writer.write(f)
print('built', master)
