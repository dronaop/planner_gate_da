from pathlib import Path
import html
import math
import re
import fitz
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether
from reportlab.graphics.shapes import Drawing, Line, String, Circle, Rect, Polygon
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'notes/probability/GATE_DA_Probability_Complete_Notes.pdf'
TMP = Path('/tmp/gate_probability_figures')
TMP.mkdir(exist_ok=True)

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

st = getSampleStyleSheet()
st.add(ParagraphStyle(name='TitleP', fontName='ArialUB', fontSize=24, leading=29, textColor=NAVY, spaceAfter=8))
st.add(ParagraphStyle(name='SubP', fontName='ArialU', fontSize=10, leading=14, textColor=TEAL, spaceAfter=12))
st.add(ParagraphStyle(name='H1P', fontName='ArialUB', fontSize=16, leading=20, textColor=NAVY, spaceBefore=8, spaceAfter=8, keepWithNext=True))
st.add(ParagraphStyle(name='H2P', fontName='ArialUB', fontSize=11.5, leading=15, textColor=TEAL, spaceBefore=7, spaceAfter=4, keepWithNext=True))
st.add(ParagraphStyle(name='BodyP', fontName='ArialU', fontSize=9.2, leading=13, textColor=INK, spaceAfter=6))
st.add(ParagraphStyle(name='SmallP', fontName='ArialU', fontSize=7.8, leading=10.3, textColor=GRAY, spaceAfter=4))
st.add(ParagraphStyle(name='FormulaP', fontName='ArialU', fontSize=10.5, leading=15, textColor=NAVY, alignment=1, spaceBefore=3, spaceAfter=7))
st.add(ParagraphStyle(name='CellP', fontName='ArialU', fontSize=7.7, leading=9.5, textColor=INK))
st.add(ParagraphStyle(name='CellHP', fontName='ArialUB', fontSize=7.7, leading=9.5, textColor=colors.white))


def _verify_glyphs(markup, font_name):
    plain = html.unescape(re.sub(r'<[^>]+>', '', markup))
    fz = _FZ_BOLD if font_name == 'ArialUB' else _FZ_NORM
    for ch in plain:
        if not ch.isspace() and fz.has_glyph(ord(ch)) == 0:
            raise ValueError(f"Missing glyph {repr(ch)} ({hex(ord(ch))}) in {font_name} for: {markup[:120]}")
    if font_name != 'ArialUB':
        for bseg in re.findall(r'<b>(.*?)</b>', markup, flags=re.S):
            bplain = html.unescape(re.sub(r'<[^>]+>', '', bseg))
            for ch in bplain:
                if not ch.isspace() and _FZ_BOLD.has_glyph(ord(ch)) == 0:
                    raise ValueError(f"Missing glyph {repr(ch)} ({hex(ord(ch))}) inside <b> tag for: {bseg[:120]}")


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

def P(s, style='BodyP'):
    if st[style].fontName != 'ArialUB':
        s = _unwrap_bold_missing(s)
    _verify_glyphs(s, st[style].fontName)
    return Paragraph(s, st[style])

def qbox(src_tag, qas):
    lines = [f'<b>REFRESH QUESTIONS ({src_tag}) — Padhne ke baad turant try karo!</b>']
    for i, (q, a) in enumerate(qas, 1):
        lines.append(f'<b>Q{i}.</b> {q}<br/><font color="#596970"><i>→ Ans:</i> {a}</font>')
    body = '<br/>'.join(lines)
    t = Table([[P(body, 'CellP')]], colWidths=[168*mm])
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


def S(x, y, txt, fontName='ArialU', fontSize=9, fillColor=NAVY):
    fz = _FZ_BOLD if fontName == 'ArialUB' else _FZ_NORM
    for ch in txt:
        if not ch.isspace() and fz.has_glyph(ord(ch)) == 0:
            raise ValueError(f"Missing glyph {repr(ch)} ({hex(ord(ch))}) in String ({fontName}): {txt}")
    return String(x, y, txt, fontName=fontName, fontSize=fontSize, fillColor=fillColor)


def diag_collider():
    D = Drawing(468, 82)
    D.add(Rect(4, 3, 460, 76, fillColor=colors.HexColor('#F8FBFD'), strokeColor=colors.HexColor('#C7D6DC'), strokeWidth=0.6))
    # Nodes
    D.add(Rect(26, 47, 88, 23, rx=4, ry=4, fillColor=PALE, strokeColor=NAVY, strokeWidth=1.0))
    D.add(S(46, 55, 'Rain (R)', 'ArialUB', 8.3, NAVY))
    D.add(Rect(174, 47, 102, 23, rx=4, ry=4, fillColor=PALE, strokeColor=NAVY, strokeWidth=1.0))
    D.add(S(186, 55, 'Sprinkler (S)', 'ArialUB', 8.3, NAVY))
    D.add(Rect(92, 9, 118, 22, rx=4, ry=4, fillColor=GOLD, strokeColor=colors.HexColor('#B45309'), strokeWidth=1.2))
    D.add(S(102, 17, 'Wet Grass (W) [OBS]', 'ArialUB', 7.8, colors.HexColor('#78350F')))
    # Arrows R -> W and S -> W
    D.add(Line(70, 47, 124, 31, strokeColor=TEAL, strokeWidth=1.3))
    D.add(Polygon([128, 30, 119, 29, 122, 36], fillColor=TEAL, strokeColor=TEAL))
    D.add(Line(225, 47, 178, 31, strokeColor=TEAL, strokeWidth=1.3))
    D.add(Polygon([174, 30, 180, 36, 183, 29], fillColor=TEAL, strokeColor=TEAL))
    # Dashed red induced dependence
    D.add(Line(116, 58, 172, 58, strokeColor=colors.HexColor('#B91C1C'), strokeWidth=1.0, strokeDashArray=[3, 2]))
    D.add(S(119, 63, 'dep when W obs!', 'ArialU', 6.6, colors.HexColor('#B91C1C')))
    # Right side numbers
    D.add(S(296, 61, 'Explaining Away (SciPy verified):', 'ArialUB', 8.1, NAVY))
    D.add(S(296, 46, '1. Uncond: P(S) = 0.300  (R ⊥ S)', 'ArialU', 7.6, INK))
    D.add(S(296, 31, '2. See W=1: P(S | W) = 0.666  (jumps!)', 'ArialU', 7.6, TEAL))
    D.add(S(296, 16, '3. Learn R=1: P(S | W,R) = 0.320  (drops!)', 'ArialU', 7.6, colors.HexColor('#B91C1C')))
    return D


def diag_transform_order():
    D = Drawing(468, 122)
    # Left panel: Y = X^2 two-root folding
    D.add(Rect(4, 4, 224, 114, fillColor=colors.HexColor('#F8FBFD'), strokeColor=colors.HexColor('#C7D6DC'), strokeWidth=0.6))
    D.add(S(16, 103, 'Y = X^2: 2 Roots Map to Same y', 'ArialUB', 8.2, NAVY))
    # Axes
    D.add(Line(36, 22, 206, 22, strokeColor=GRAY, strokeWidth=0.8))
    D.add(Line(121, 18, 121, 94, strokeColor=GRAY, strokeWidth=0.8))
    D.add(S(208, 19, 'x', 'ArialU', 7.5, GRAY))
    D.add(S(125, 89, 'y', 'ArialU', 7.5, GRAY))
    # Parabola points
    pts = []
    for i in range(-12, 13):
        xv = i / 3.0
        px = 121 + xv * 17.5
        py = 22 + (xv * xv) * 3.8
        pts.extend([px, py])
    for i in range(0, len(pts) - 2, 2):
        D.add(Line(pts[i], pts[i+1], pts[i+2], pts[i+3], strokeColor=TEAL, strokeWidth=1.5))
    # Horizontal slice at y = 9 -> x = +/-3 (py = 56.2)
    D.add(Line(54, 56.2, 188, 56.2, strokeColor=colors.HexColor('#B91C1C'), strokeWidth=0.9, strokeDashArray=[3, 2]))
    D.add(Circle(121 - 52.5, 56.2, 2.7, fillColor=colors.HexColor('#B91C1C'), strokeColor=colors.HexColor('#B91C1C')))
    D.add(Circle(121 + 52.5, 56.2, 2.7, fillColor=colors.HexColor('#B91C1C'), strokeColor=colors.HexColor('#B91C1C')))
    D.add(Line(121 - 52.5, 56.2, 121 - 52.5, 22, strokeColor=colors.HexColor('#B91C1C'), strokeWidth=0.6, strokeDashArray=[2, 2]))
    D.add(Line(121 + 52.5, 56.2, 121 + 52.5, 22, strokeColor=colors.HexColor('#B91C1C'), strokeWidth=0.6, strokeDashArray=[2, 2]))
    D.add(S(56, 12, '-√y', 'ArialU', 7.5, colors.HexColor('#B91C1C')))
    D.add(S(165, 12, '+√y', 'ArialU', 7.5, colors.HexColor('#B91C1C')))
    D.add(S(14, 76, 'Sum BOTH roots!', 'ArialU', 6.9, colors.HexColor('#B91C1C')))

    # Right panel: Order stats CDFs for U(0,1), n=3
    D.add(Rect(240, 4, 224, 114, fillColor=colors.HexColor('#F8FBFD'), strokeColor=colors.HexColor('#C7D6DC'), strokeWidth=0.6))
    D.add(S(252, 103, 'Order Stats CDF: U(0,1), n = 3', 'ArialUB', 8.2, NAVY))
    ox, oy, pw, ph = 268, 24, 165, 68
    D.add(Line(ox, oy, ox + pw + 8, oy, strokeColor=GRAY, strokeWidth=0.8))
    D.add(Line(ox, oy, ox, oy + ph + 4, strokeColor=GRAY, strokeWidth=0.8))
    D.add(S(ox + pw - 2, 13, '1', 'ArialU', 7.0, GRAY))
    D.add(S(ox - 10, oy + ph - 3, '1', 'ArialU', 7.0, GRAY))
    D.add(S(ox - 8, 13, '0', 'ArialU', 7.0, GRAY))
    # Curves: F(x)=x, F_max(x)=x^3, F_min(x)=1-(1-x)^3
    for k in range(20):
        x0, x1 = k / 20.0, (k + 1) / 20.0
        D.add(Line(ox + x0*pw, oy + x0*ph, ox + x1*pw, oy + x1*ph, strokeColor=GRAY, strokeWidth=1.0, strokeDashArray=[2, 2]))
        D.add(Line(ox + x0*pw, oy + (x0**3)*ph, ox + x1*pw, oy + (x1**3)*ph, strokeColor=NAVY, strokeWidth=1.5))
        D.add(Line(ox + x0*pw, oy + (1-(1-x0)**3)*ph, ox + x1*pw, oy + (1-(1-x1)**3)*ph, strokeColor=TEAL, strokeWidth=1.5))
    D.add(S(276, 83, 'F_min = 1-(1-x)^3', 'ArialU', 6.7, TEAL))
    D.add(S(366, 30, 'F_max = x^3', 'ArialU', 6.7, NAVY))
    D.add(S(318, 63, 'F(x) = x', 'ArialU', 6.5, GRAY))
    return D


def diag_power():
    D = Drawing(468, 128)
    D.add(Rect(4, 4, 460, 120, fillColor=colors.HexColor('#F8FBFD'), strokeColor=colors.HexColor('#C7D6DC'), strokeWidth=0.6))
    D.add(S(16, 109, 'Hypothesis Test Tradeoff: H0 (μ0=50) vs H1 (μ1=55),  σ=10, n=25, SE=2', 'ArialUB', 8.2, NAVY))
    # x range: 43 to 62 mapped to x=24..444
    def mx(val):
        return 24 + (val - 43.0) / 19.0 * 420
    def pdf(val, mu, sd=2.0):
        return (1.0 / (sd * math.sqrt(2 * math.pi))) * math.exp(-0.5 * ((val - mu) / sd) ** 2)
    base_y = 26
    scale_y = 320.0
    xc = 53.2897
    # Shade alpha (H0, x >= xc)
    alpha_pts = [mx(xc), base_y]
    for i in range(41):
        xv = xc + i * (62.0 - xc) / 40.0
        alpha_pts.extend([mx(xv), base_y + pdf(xv, 50.0) * scale_y])
    alpha_pts.extend([mx(62.0), base_y])
    D.add(Polygon(alpha_pts, fillColor=colors.HexColor('#FECACA'), strokeColor=None))
    # Shade beta (H1, x <= xc)
    beta_pts = [mx(43.0), base_y]
    for i in range(41):
        xv = 43.0 + i * (xc - 43.0) / 40.0
        beta_pts.extend([mx(xv), base_y + pdf(xv, 55.0) * scale_y])
    beta_pts.extend([mx(xc), base_y])
    D.add(Polygon(beta_pts, fillColor=colors.HexColor('#FDE68A'), strokeColor=None))
    # Shade Power (H1, x >= xc)
    pow_pts = [mx(xc), base_y]
    for i in range(41):
        xv = xc + i * (62.0 - xc) / 40.0
        pow_pts.extend([mx(xv), base_y + pdf(xv, 55.0) * scale_y])
    pow_pts.extend([mx(62.0), base_y])
    D.add(Polygon(pow_pts, fillColor=colors.HexColor('#CCFBF1'), strokeColor=None))
    # Draw curves on top
    for i in range(95):
        x0 = 43.0 + i * 0.2
        x1 = x0 + 0.2
        D.add(Line(mx(x0), base_y + pdf(x0, 50.0)*scale_y, mx(x1), base_y + pdf(x1, 50.0)*scale_y, strokeColor=NAVY, strokeWidth=1.4))
        D.add(Line(mx(x0), base_y + pdf(x0, 55.0)*scale_y, mx(x1), base_y + pdf(x1, 55.0)*scale_y, strokeColor=TEAL, strokeWidth=1.4))
    # Baseline & critical line
    D.add(Line(20, base_y, 448, base_y, strokeColor=GRAY, strokeWidth=0.9))
    D.add(Line(mx(xc), base_y, mx(xc), 100, strokeColor=colors.HexColor('#B91C1C'), strokeWidth=1.3, strokeDashArray=[4, 2]))
    # Tick labels
    for tick in [45, 50, 55, 60]:
        D.add(Line(mx(tick), base_y - 3, mx(tick), base_y, strokeColor=GRAY, strokeWidth=0.8))
        D.add(S(mx(tick) - 5, base_y - 12, str(tick), 'ArialU', 7.2, GRAY))
    D.add(S(mx(xc) - 18, 12, 'c = 53.29', 'ArialUB', 7.3, colors.HexColor('#B91C1C')))
    # Annotations
    D.add(S(mx(49.1), 94, 'H0', 'ArialUB', 8.0, NAVY))
    D.add(S(mx(54.8), 94, 'H1', 'ArialUB', 8.0, TEAL))
    D.add(S(mx(54.5), 55, 'Power = 1-β', 'ArialUB', 7.6, TEAL))
    D.add(S(mx(54.9), 44, '= 0.804', 'ArialU', 7.4, TEAL))
    D.add(S(mx(51.4), 31, 'β=0.196', 'ArialU', 6.6, colors.HexColor('#92400E')))
    D.add(S(mx(54.3), 29, 'α=0.05', 'ArialU', 6.5, colors.HexColor('#B91C1C')))
    D.add(S(mx(43.2), 70, 'Fail to reject H0', 'ArialU', 7.0, GRAY))
    D.add(S(mx(58.0), 70, 'Reject H0', 'ArialU', 7.0, colors.HexColor('#B91C1C')))
    return D


story = []


def head(a, b):
    story.extend([P(a, 'H1P'), P(b, 'H2P')])


def box(s, color=PALE):
    t = Table([[P(s)]], colWidths=[168*mm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), color),
        ('BOX', (0, 0), (-1, -1), .5, colors.HexColor('#C7D6DC')),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6)
    ]))
    story.append(t)
    story.append(Spacer(1, 5))


def table(headers, rows, widths=None):
    data = [[P(x, 'CellHP') for x in headers]] + [[P(str(x), 'CellP') for x in row] for row in rows]
    if not widths:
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
    story.append(t)
    story.append(Spacer(1, 5))


def bullets(xs):
    for x in xs:
        story.append(P('• ' + x))


def add_source(pdf, page, caption, name, width_mm=168):
    d = fitz.open(ROOT / pdf)
    pg = d[page - 1]
    pix = pg.get_pixmap(matrix=fitz.Matrix(1.3, 1.3), alpha=False)
    im = PILImage.frombytes('RGB', (pix.width, pix.height), pix.samples)
    fn = TMP / (name + '.png')
    im.save(fn)
    w = width_mm*mm
    h = w * im.height / im.width
    img = Image(str(fn), width=w, height=h)
    img.hAlign = 'CENTER'
    story.append(img)
    story.append(P(caption, 'SmallP'))


def footer(c, doc):
    c.saveState()
    w, h = A4
    c.setStrokeColor(colors.HexColor('#D8E1E5'))
    c.line(20*mm, 15*mm, w - 20*mm, 15*mm)
    c.setFont('ArialU', 7.5)
    c.setFillColor(GRAY)
    c.drawString(20*mm, 10*mm, 'GATE DA | Probability | Hinglish Concept Notes')
    c.drawRightString(w - 20*mm, 10*mm, str(doc.page))
    c.restoreState()


def newpage():
    story.append(PageBreak())


story += [
    Spacer(1, 12*mm),
    P('Probability: Concepts, Diagrams &amp; GATE Traps', 'TitleP'),
    P('GATE DA • Roman Hinglish • Probability-focused guide', 'SubP')
]
box('<b>Is book ka promise:</b> Har rule ke saath yeh samjho ki event kya hai, formula kyun lagta hai, aur answer ko kaise check karna hai. Pehle diagram/intuition, phir equation, phir solved example. Notation natural typesetting mein hai; missing-glyph boxes bilkul nahi.')
story.append(P('Roadmap', 'H2P'))
table(
    ['Part', 'Kya seekhoge'],
    [
        ['1', 'Events, axioms, counting, union/complement'],
        ['2', 'Conditional probability, total probability, Bayes, trees'],
        ['3', 'Pairwise vs mutual independence; chain rule; marginalization'],
        ['4', 'Random variables, PMF/PDF/CDF and discrete/continuous distributions'],
        ['5', 'Joint PDFs, expectation, variance, conditional expectation and exam checklist'],
        ['6', 'Deep Upgrade: Hypergeometric, NegBin, Y=g(X) Jacobian, Order Stats, Inequalities & MGF'],
        ['7', 'Deep Upgrade: MLE Derivations (incl. Uniform trap), Pivot CI, Power & Master Cheat-Sheet']
    ],
    [22*mm, 146*mm]
)
story.append(P('Scope: GATE DA 2027 Section 1 ke ALL probability + statistics topics yahan deep Hinglish mein cover kiye hain: counting, axioms, events, conditional/joint/marginal probability, Bayes, collider intuition, expectation/variance, mean/median/mode, covariance/correlation, discrete/continuous RVs, Hypergeometric &amp; Negative Binomial, transformations Y=g(X), order statistics, Markov/Chebyshev/MGF, LLN, CLT, bias/variance/MSE, MLE derivations (incl. Uniform(0,θ) trap), Pivot CIs, z/t-tests, p-value, Type I/II power, χ<super>2</super> tests aur 1-page Master Cheat-Sheet!', 'SmallP'))
story.append(P('Start with the picture: sample space Ω = all possible outcomes. Event A = Ω ke outcomes ka koi subset. Probability event ke subset ko number deti hai: 0 se 1 tak.', 'BodyP'))

# Page 2
newpage()
head('01 | Events and probability axioms', 'Rules jo har question mein safe rehte hain')
story.append(P('Sample space Ω aur events A, B ⊆ Ω. Empty event ∅ impossible hai; Ω certain event. Complement A<super>c</super> ka matlab A nahi hua. Union A ∪ B: A ya B ya dono. Intersection A ∩ B: dono saath.'))
box('<b>Teen axioms:</b> (1) P(A) ≥ 0. (2) P(Ω) = 1. (3) Agar A<sub>i</sub> pairwise disjoint hon, toh P(∪<sub>i</sub> A<sub>i</sub>) = ∑<sub>i</sub> P(A<sub>i</sub>). Inse P(∅) = 0, P(A<super>c</super>) = 1 − P(A), aur 0 ≤ P(A) ≤ 1 nikalte hain.', GOLD)
story.append(P('Union bound aur inclusion–exclusion', 'H2P'))
story.append(P('P(A ∪ B) = P(A) + P(B) − P(A ∩ B)   ;   P(A ∪ B) ≤ 1', 'FormulaP'))
story.append(P('Subtraction intersection ko double-counting se hatati hai. Agar exact overlap maloom nahi, upper bound hamesha 1 hai; saath mein P(A ∪ B) ≤ P(A) + P(B) bhi true (Boole union bound).'))
story.append(P('Solved: P(A) = 0.6, P(B) = 0.5, P(A ∩ B) = 0.3. Then union = 0.6 + 0.5 − 0.3 = 0.8, jo 1 se bada nahi. P(A ∪ B) ko seedha 1 maan lena galat—1 sirf maximum allowed bound hai.'))
story.append(P('Complement ke saath intersection', 'H2P'))
story.append(P('P(E<super>c</super> ∩ F) = P(F) − P(E ∩ F)', 'FormulaP'))
story.append(P('Kyun? F ko do non-overlapping parts mein baanto: F ∩ E aur F ∩ E<super>c</super>. Dono milkar F hain. Isliye P(F) = P(E ∩ F) + P(E<super>c</super> ∩ F). Example: P(F) = 0.7, overlap = 0.25, toh P(E<super>c</super> ∩ F) = 0.45. Yeh “F but not E” hai—not P(E<super>c</super>) − P(F).'))
D = Drawing(440, 98)
D.add(Circle(173, 50, 34, fillColor=colors.HexColor('#D8EDF0'), strokeColor=TEAL))
D.add(Circle(215, 50, 34, fillColor=colors.HexColor('#FFE9AD'), strokeColor=colors.HexColor('#C28A17')))
D.add(S(155, 47, 'E', fontName='ArialUB', fontSize=12, fillColor=NAVY))
D.add(S(224, 47, 'F', fontName='ArialUB', fontSize=12, fillColor=NAVY))
D.add(S(275, 53, 'F = (E ∩ F) ∪ (E^c ∩ F)', fontName='ArialU', fontSize=11, fillColor=NAVY))
D.add(S(275, 32, 'disjoint pieces', fontName='ArialU', fontSize=9, fillColor=GRAY))
story.append(D)

qbox('Annotated Notes • L1 Basics &amp; Axioms', [
    ('<b>[L1 Non-Uniform Trap]</b> Sample space Ω = {s<sub>1</sub>, s<sub>2</sub>, s<sub>3</sub>, s<sub>4</sub>}. Agar P(s<sub>1</sub>)=1/2, P(s<sub>2</sub>)=1/4, P(s<sub>3</sub>)=1/8, P(s<sub>4</sub>)=1/8, toh kya P({s<sub>1</sub>, s<sub>2</sub>}) = 2/4 = 1/2 bol sakte ho?',
     '<b>NAHI!</b> Favourable/total SIRF equally likely outcomes mein chalta hai. Correct: P({s<sub>1</sub>, s<sub>2</sub>}) = 1/2 + 1/4 = <b>3/4</b>!'),
    ('<b>[Prob M1 Axiom Check]</b> P(E) = 0.7, P(F) = 0.6, P(E ∩ F) = 0.4. Find P(E ∪ F) aur P(E<super>c</super> ∩ F).',
     'P(E ∪ F) = 0.7 + 0.6 − 0.4 = <b>0.9</b> (≤ 1!). P(E<super>c</super> ∩ F) = P(F) − P(E ∩ F) = 0.6 − 0.4 = <b>0.2</b>!'),
])

# Page 3
newpage()
head('02 | Counting and equally likely outcomes', 'Count carefully; denominator is the whole sample space')
story.append(P('Agar finite outcomes equally likely hain, P(A) = favourable outcomes / total outcomes. Counting mein pehle decide karo: order matter karta hai? repetition allowed hai?'))
table(
    ['Situation', 'Count', 'Mini example'],
    [
        ['Order matters, no repetition', 'nPr = n! / (n − r)!', '4 runners ke top 2 places: 4 × 3 = 12'],
        ['Order does not matter', 'nCr = n! / [r!(n − r)!]', '5 mein se 2 choose: 10'],
        ['Independent slots, choices repeat', 'm<super>n</super>', '3-letter code, 4 symbols: 4<super>3</super> = 64'],
        ['With replacement, unordered', 'C(n + r − 1, r)', '3 flavors mein 4 scoops: C(6, 4) = 15']
    ],
    [43*mm, 53*mm, 72*mm]
)
story.append(P('Solved: fair die par even number ya number &gt; 4? A = {2, 4, 6}; B = {5, 6}; overlap = {6}. Union has 4 outcomes {2, 4, 5, 6}, probability 4/6 = 2/3. Formula: 3/6 + 2/6 − 1/6 = 4/6.'))
box('<b>Counting checklist:</b> Sample space uniform hai tabhi simple favourable/total. Cards drawn without replacement dependent hote hain (marginal P(2nd is Ace) = 4/52 same as 1st!). “At least one” mein complement trick aksar fast: P(at least one) = 1 − P(none).')

qbox('Annotated Notes • L1 Counting &amp; GATE Trap', [
    ('<b>[Complement Trick]</b> Ek fair coin 4 baar toss kiya. P(at least one Head) aur P(exactly 2 Heads) nikalo.',
     'At least 1 H = 1 − P(all T) = 1 − 1/16 = <b>15/16</b>. Exactly 2 H = C(4,2)/16 = 6/16 = <b>3/8</b>!'),
    ('<b>[Without Replacement]</b> 52-card deck se 2 cards bina replacement nikale. P(2nd card is Ace) kya 1st card se alag hota hai?',
     '<b>NO — same 4/52 = 1/13!</b> (By symmetry, bina 1st card dekhe marginal probability unchanged rehti hai.)'),
])

# Page 4
newpage()
head('03 | Conditional probability', 'Information aane par sample space shrink hota hai')
story.append(P('P(A|B) ka matlab: B ho chuka pata hai, ab B ke andar A kitna likely? Isliye B naya restricted sample space hai.'))
story.append(P('P(A|B) = P(A ∩ B) / P(B), &nbsp; provided P(B) &gt; 0', 'FormulaP'))
story.append(P('Solved: 52-card deck se ek card. A = king, B = face card (J, Q, K). P(A ∩ B) = 4/52; P(B) = 12/52; hence P(A|B) = 4/12 = 1/3. Denominator restricted set B se aata hai.'))
story.append(P('Multiplication form / chain rule', 'H2P'))
story.append(P('P(A ∩ B) = P(B|A) P(A) = P(A|B) P(B)', 'FormulaP'))
story.append(P('Teen events ka chain rule exactly:', 'BodyP'))
story.append(P('P(A ∩ B ∩ C) = P(C|A ∩ B) · P(B|A) · P(A)', 'FormulaP'))
box('<b>Prob M1 trap:</b> P(A, B, C) = P(C|A, B) P(A, B) is valid shorthand (comma = intersection). Agar expand karna ho, P(A, B) = P(B|A)P(A), so full chain above. Independence assume nahi hui.', GOLD)
story.append(P('Conditional probability ko table se bhi samjho', 'H2P'))
table(
    ['', 'B', 'B<super>c</super>', 'Total'],
    [
        ['A', 'P(A ∩ B)', 'P(A ∩ B<super>c</super>)', 'P(A)'],
        ['A<super>c</super>', 'P(A<super>c</super> ∩ B)', 'P(A<super>c</super> ∩ B<super>c</super>)', 'P(A<super>c</super>)'],
        ['Total', 'P(B)', 'P(B<super>c</super>)', '1']
    ],
    [38*mm, 43*mm, 43*mm, 44*mm]
)
story.append(P('Marginalization shortcut: P(A<super>c</super> ∩ B) + P(A<super>c</super> ∩ B<super>c</super>) = P(A<super>c</super>). Kyun? B aur B<super>c</super> event A<super>c</super> ke andar exhaustive, disjoint split hain. Numeric check: 0.18 + 0.32 = 0.50 = P(A<super>c</super>). Isi tarah P(A ∩ B) + P(A ∩ B<super>c</super>) = P(A).', 'BodyP'))

qbox('Annotated Notes • L3C / L3D PDF', [
    ('<b>[L3D Chain Rule]</b> Check if equal (no independence assumed): (a) P(B ∩ C | A) = P(B | C ∩ A)·P(C | A). (b) P(A, B | C, D, E) = P(A, B, C, E | D) / P(C, E | D).',
     '<b>Dono TRUE!</b> (a) Expand RHS: [P(A∩B∩C)/P(A∩C)]·[P(A∩C)/P(A)] = P(B∩C|A). (b) Same conditioning D cancel ho jaata hai!'),
    ('<b>[GATE IT 2006 / L3C p.24]</b> P(rain)=0.6, P(rain | T≤25°C)=0.4, P(T&gt;25°C)=P(T≤25°C)=0.5. Find P(rain | T&gt;25°C). <i>Trap:</i> kya P(B|A)+P(B|A<super>c</super>)=1?',
     '0.6 = 0.5(0.4) + 0.5·p ⇒ p = 0.4/0.5 = <b>0.8</b>! Trap: <b>NO!</b> (0.4 + 0.8 = 1.2 ≠ 1 — same event B alag conditions par sum 1 nahi karta!)'),
])

# Page 5
newpage()
head('04 | Total probability and Bayes', 'Tree ko left se right padho; posterior ko evidence ke baad nikalo')
story.append(P('Partition H<sub>1</sub>, …, H<sub>k</sub>: mutually exclusive aur collectively exhaustive events. Event E in branches par occur ho sakta hai, so total probability:'))
story.append(P('P(E) = ∑<sub>i</sub> P(E|H<sub>i</sub>) P(H<sub>i</sub>)', 'FormulaP'))
story.append(P('Bayes theorem evidence E dekhne ke baad hypothesis H<sub>i</sub> ki probability update karta hai:'))
story.append(P('P(H<sub>i</sub>|E) = P(E|H<sub>i</sub>) P(H<sub>i</sub>) / ∑<sub>j</sub> P(E|H<sub>j</sub>) P(H<sub>j</sub>)', 'FormulaP'))
D = Drawing(460, 145)
D.add(Circle(30, 74, 4, fillColor=NAVY, strokeColor=NAVY))
D.add(Line(34, 74, 115, 120, strokeColor=TEAL))
D.add(Line(34, 74, 115, 30, strokeColor=colors.HexColor('#C28A17')))
D.add(S(55, 111, 'H: 0.01', fontName='ArialU', fontSize=9, fillColor=NAVY))
D.add(S(55, 38, 'H^c: 0.99', fontName='ArialU', fontSize=9, fillColor=NAVY))
D.add(Line(120, 120, 210, 135, strokeColor=TEAL))
D.add(Line(120, 120, 210, 103, strokeColor=GRAY))
D.add(Line(120, 30, 210, 45, strokeColor=TEAL))
D.add(Line(120, 30, 210, 13, strokeColor=GRAY))
D.add(S(214, 130, 'E: 0.95', fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(S(214, 98, 'E^c: 0.05', fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(S(214, 40, 'E: 0.02', fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(S(214, 8, 'E^c: 0.98', fontName='ArialU', fontSize=8, fillColor=NAVY))
D.add(S(300, 80, 'Path probability = branch products', fontName='ArialUB', fontSize=9, fillColor=TEAL))
story.append(D)
story.append(P('Example: disease prevalence 1%; test sensitivity 95%; false positive rate 2%. P(disease|positive) = 0.95×0.01 / [0.95×0.01 + 0.02×0.99] = 0.0095/0.0293 ≈ 0.324. Positive test ke baad bhi chance ~32.4%, kyunki disease rare aur healthy group bahut bada.'))
box('<b>Tree method:</b> har complete path par probabilities multiply; desired leaves add. Bayes mein posterior = desired positive path / all positive paths.')

qbox('Annotated Notes • L3C PDF (Samsung, ISRO, GATE)', [
    ('<b>[Samsung Test / L3C p.2–4 &amp; GATE 2021]</b> Route: B→Hyd (0.1), B→Che (0.9). From Hyd→Mum (0.3)/Pune (0.7); from Che→Mum (0.8)/Pune (0.2). Find P(Mum), P(Pune), aur P(Hyd | Mum).',
     'P(Mum) = 0.1(0.3)+0.9(0.8) = <b>0.75</b>; P(Pune) = <b>0.25</b>. Bayes: P(Hyd | Mum) = 0.03/0.75 = <b>0.04</b>! (Same math = GATE 2021 noisy channel Q!)'),
    ('<b>[GATE CSE 2008 / L3C p.15–16]</b> Aishwarya studies CS or Math daily. If CS today ⇒ next day Math (0.6) / CS (0.4). If Math today ⇒ next day CS (0.4) / Math (0.6). Given CS on Mon, find P(CS on Wed).',
     'Two paths: CS→Math→CS (0.6×0.4 = 0.24) + CS→CS→CS (0.4×0.4 = 0.16) = <b>0.4 (Option C)</b>!'),
])

# Page 6
newpage()
head('05 | Independence, disjointness, complements', 'Do terms ko kabhi interchangeable mat samjho')
story.append(P('Independent: ek event ki information dusre ki probability nahi badalti: P(A ∩ B) = P(A)P(B), equivalently P(A|B) = P(A) (when P(B) &gt; 0). Mutually exclusive/disjoint: dono ek saath nahi ho sakte, P(A ∩ B) = 0.'))
table(
    ['Relation', 'Intersection rule', 'Union rule'],
    [
        ['Independent', 'P(A ∩ B) = P(A)P(B)', 'P(A) + P(B) − P(A)P(B)'],
        ['Mutually exclusive', 'P(A ∩ B) = 0', 'P(A) + P(B)']
    ],
    [44*mm, 62*mm, 62*mm]
)
story.append(P('If A, B have positive probabilities and are disjoint, they CANNOT be independent (since 0 ≠ P(A)P(B) &gt; 0).'))
story.append(P('<b>Pairwise ≠ Mutual Independence (Classic Trap!):</b> 2 fair coins toss karo: A = 1st coin H, B = 2nd coin H, C = dono same face (HH ya TT). Har pair independent hai (P = 1/2×1/2 = 1/4), par P(A ∩ B ∩ C) = P(HH) = 1/4 ≠ (1/2)<super>3</super> = 1/8! So pairwise independent events mutually independent zaroor nahi hote.'))
story.append(P('Complement identities', 'H2P'))
story.append(P('P(A<super>c</super> ∩ B) = P(B) − P(A ∩ B)   ;   P(A<super>c</super> ∪ B<super>c</super>) = P((A ∩ B)<super>c</super>) = 1 − P(A ∩ B)', 'FormulaP'))
box('<b>Prob M1 mistake:</b> Independent events ka union P(A) + P(B) nahi; overlap P(A)P(B) subtract karo. Mutually exclusive events mein hi intersection zero hota hai. Har union P(A ∪ B) ≤ 1.', GOLD)
add_source('notes/probability/07_Lecture_4A_B_Independence_and_Conditional_Independence.pdf', 9, '<b>Course Lecture 4A/4B, page 9:</b> Venn overlap test — independence product rule P(A∩B)=P(A)P(B) overlap par depend karta hai, sirf diagram se guess nahi kar sakte.', 'indep')

qbox('Annotated Notes • L4A/4B PDF', [
    ('<b>[Disjoint vs Independent]</b> P(A) = 0.4, P(B) = 0.5. (a) Agar A, B disjoint hon toh P(A ∪ B)? (b) Agar independent hon toh P(A ∪ B)? Kya disjoint + positive prob events independent ho sakte hain?',
     '(a) 0.4+0.5 = <b>0.9</b>. (b) 0.4+0.5−(0.4)(0.5) = <b>0.7</b>. Disjoint+pos prob: <b>NEVER independent</b> (0 ≠ P(A)P(B) &gt; 0)!'),
    ('<b>[Pairwise ≠ Mutual]</b> 2 fair coins: A=(1st H), B=(2nd H), C=(both same). Check pairwise &amp; mutual independence.',
     'Har pair: P = 1/4 = (1/2)(1/2) (pairwise indep!). Par P(A∩B∩C) = P(HH) = 1/4 ≠ 1/8 ⇒ <b>NOT mutually independent!</b>'),
])

# Page 7
newpage()
head('06 | Conditional independence and marginalization', 'Conditioning can create or remove dependence')
story.append(P('A and B conditionally independent given C if P(A ∩ B|C) = P(A|C)P(B|C). This is a statement inside each fixed C-world; it does NOT automatically mean A and B are unconditionally independent (and unconditional independence does NOT imply conditional independence given C!).'))
story.append(P('Classic intuition: two symptoms may be independent once disease status is known, yet observing one symptom changes belief about the disease, which changes belief about the other. Conditioning on a common effect can create dependence (collider/explaining-away effect).'))
story.append(diag_collider())
story.append(Spacer(1, 3))
story.append(P('<b>Hinglish logic:</b> Rain (R) aur Sprinkler (S) bilkul independent hain — dono ka apna switch hai. Par jaise hi tum <b>Wet Grass (W=1)</b> dekhte ho, P(S|W) 0.30 se seedha <b>0.666</b> jump karta hai! Ab agar phone check karke pata chala <b>Rain hui thi (R=1)</b>, toh grass geela hone ka reason mil gaya → Sprinkler ki zaroorat nahi → P(S|W,R) gir ke <b>0.320</b> ho gaya! Isi ko <b>explaining away</b> kehte hain.'))
story.append(P('Marginalize a hidden variable C by summing over its disjoint exhaustive values: P(A) = ∑<sub>c</sub> P(A|C=c)P(C=c). For events, P(A) = P(A ∩ B) + P(A ∩ B<super>c</super>).'))
box('<b>Prob M1 shortcut:</b> P(A<super>c</super> ∩ B) + P(A<super>c</super> ∩ B<super>c</super>) = P(A<super>c</super>). The two terms partition A<super>c</super> by B vs B<super>c</super>. This is a marginal, not an independence formula.')
add_source('notes/probability/08_Lecture_4C_Independence_Does_not_imply_Conditional_Independence.pdf', 9, '<b>Course Lecture 4C, page 9:</b> MSQ test on conditional independence A ⊥ B | C — option (b) P(A,B,C)=P(A|B,C)P(B|C)P(C) is general chain rule, while (c) &amp; (d) require conditional independence.', 'cond_indep', width_mm=110)
story.append(P('<b>Check direction carefully:</b> • P(A|B, C) = condition on both B &amp; C. • P(A|B) = P(A) = independence (P(B)&gt;0). • P(A|B, C) = P(A|C) = cond. indep given C. • Never drop conditioning symbols without an independence assumption!', 'SmallP'))

qbox('Annotated Notes • L4C PDF (p.7–12)', [
    ('<b>[L4C p.7–8 T/F]</b> If P(A, B, C) = P(C)·P(A|C)·P(B|C), does this imply A ⊥ B | C?',
     '<b>TRUE!</b> General chain rule is P(C)·P(A|C)·P(B|A, C). Comparing gives P(B|A, C) = P(B|C) ⇒ <b>A ⊥ B | C</b>!'),
    ('<b>[L4C p.11–12 MSQ]</b> With NO independence assumptions, kaunse expressions EXACTLY equal hain P(A|B) ke?<br/>(A) P(A,C|B) + P(A,C<super>c</super>|B) &nbsp; (D) [P(A,B,C)+P(A,B,C<super>c</super>)] / [P(B,C)+P(B,C<super>c</super>)].',
     '<b>BOTH (A) and (D) TRUE!</b> C aur C<super>c</super> sample space partition karte hain, so sum collapses to P(A|B) aur P(A,B)/P(B) = P(A|B)!'),
])

# Page 8
newpage()
head('07 | Random variables and distribution functions', 'Random variable maps outcomes to numbers')
story.append(P('Random variable X is a function from outcomes ω ∈ Ω to real numbers. Distribution tells how probability mass behaves over X values. Distinguish event probability P(X ∈ S) from a point value X = x.'))
story.append(P('CDF: F<sub>X</sub>(x) = P(X ≤ x). Always nondecreasing, right-continuous; limits are 0 at −∞ and 1 at +∞. P(a &lt; X ≤ b) = F(b) − F(a). At a jump, jump size P(X = x) = F(x) − F(x<super>−</super>).'))
story.append(P('Discrete RV: PMF p<sub>X</sub>(x) = P(X = x), p<sub>X</sub>(x) ≥ 0, sum over support = 1. Continuous RV: density f<sub>X</sub>(x) ≥ 0, integral over real line = 1; probability over interval is area, not height.'))
story.append(P('P(a &lt; X &lt; b) = ∫<sub>a</sub><super>b</super> f<sub>X</sub>(x) dx. For continuous X, P(X = a) = 0, so endpoints do not change interval probability. For discrete X, endpoint masses matter. Note: PDF f<sub>X</sub>(x) can exceed 1 (e.g. Uniform(0, 0.5) has height 2!); only total integral must be 1.'))
table(
    ['Check', 'Discrete PMF', 'Continuous PDF'],
    [
        ['Total mass', '∑<sub>x</sub> p<sub>X</sub>(x) = 1', '∫ f<sub>X</sub>(x) dx = 1'],
        ['Point probability', 'P(X = x) = p<sub>X</sub>(x)', 'P(X = x) = 0'],
        ['Interval probability', 'Add masses in interval', 'Integrate density in interval']
    ],
    [48*mm, 60*mm, 60*mm]
)

qbox('Annotated Notes • L5A PDF (p.1–12)', [
    ('<b>[L5A RV Transform]</b> X uniformly ∈ {−4,−3,−2,−1,0,1,2,3,4} (9 values, each 1/9). Let Y = |X|. Find P(Y=0), P(Y=2), aur valid PMF check.',
     'P(Y=0) = P(X=0) = <b>1/9</b>; P(Y=2) = P(X=2)+P(X=−2) = <b>2/9</b>! Support {0,1,2,3,4}: 1/9 + 4×(2/9) = 1 ✓.'),
    ('<b>[L5A Noisy Bit Y = X ⊕ Z]</b> X ~ Bern(p), Z ~ Bern(ε) independent (Z=1 flips X). Find P(Y=0) aur P(Y=0 | X=0).',
     'P(Y=0) = P(X=0,Z=0)+P(X=1,Z=1) = <b>(1−p)(1−ε) + pε</b>. Conditional: P(Y=0 | X=0) = P(Z=0) = <b>1 − ε</b>!'),
])

# Page 9
newpage()
head('08 | Standard discrete distributions', 'Recognize the experiment before selecting a formula')
table(
    ['Distribution', 'When', 'PMF / parameters', 'Mean; variance'],
    [
        ['Discrete uniform', 'm values equally likely', 'P(X = x) = 1/m on support', 'Support avg; (m<super>2</super>−1)/12 for 1..m'],
        ['Bernoulli(p)', 'One success/failure trial', 'P(X = 1) = p; P(X = 0) = 1 − p', 'p ; p(1 − p)'],
        ['Binomial(n, p)', 'n independent trials; count successes', 'C(n, k) p<super>k</super> (1 − p)<super>n−k</super>', 'np ; np(1 − p)'],
        ['Geometric(p)', 'Independent trials until 1st success (k ≥ 1)', '(1 − p)<super>k−1</super> p (memoryless!)', '1/p ; (1 − p)/p<super>2</super>'],
        ['Poisson(λ)', 'Count arrivals in fixed interval under rate λ', 'e<super>−λ</super> λ<super>k</super> / k!', 'λ ; λ']
    ],
    [31*mm, 51*mm, 54*mm, 32*mm]
)
story.append(P('Binomial worked: 5 independent shots, hit chance 0.2. Exactly 2 hits: C(5,2)(0.2)<super>2</super>(0.8)<super>3</super> = 10 × 0.04 × 0.512 = 0.2048. “At least one” faster: 1 − P(0) = 1 − 0.8<super>5</super> = 0.67232.'))
story.append(P('Poisson model intuition: events occur singly at average rate λ per interval, independently across disjoint intervals. For X ~ Poisson(3), P(X = 0) = e<super>−3</super> ≈ 0.0498; mean and variance are both 3.'))
box('<b>Closure &amp; Memoryless Properties (High-yield GATE):</b><br/>• <b>Binomial sum:</b> Independent X ~ Bin(n, p), Y ~ Bin(m, p) ⇒ X + Y ~ Bin(n + m, p) (only when p is same!).<br/>• <b>Poisson sum:</b> Independent X ~ Pois(λ<sub>1</sub>), Y ~ Pois(λ<sub>2</sub>) ⇒ X + Y ~ Pois(λ<sub>1</sub> + λ<sub>2</sub>).<br/>• <b>Geometric memoryless:</b> P(X &gt; s + t | X &gt; s) = P(X &gt; t); Poisson approximates Bin(n, p) when n large, p small, np ≈ λ.')

qbox('Annotated Notes • L10 DRVs PDF (p.28–39)', [
    ('<b>[L10 Binomial Indicator Method]</b> X = X<sub>1</sub>+…+X<sub>n</sub> where X<sub>i</sub> ~ Bern(p). Proof mein E[X] = np aur Var(X) = np(1−p) likhte waqt kis step mein <b>independence</b> zaroori hai?',
     '<b>Sirf Var(X) ke liye!</b> E[∑X<sub>i</sub>] = ∑E[X<sub>i</sub>] hamesha true (linearity); Var(∑X<sub>i</sub>) = ∑Var(X<sub>i</sub>) tabhi jab X<sub>i</sub> pairwise uncorrelated / independent!'),
    ('<b>[Binomial &amp; Poisson Check]</b> (a) X ~ Bin(5, 0.2): find P(X ≥ 3). (b) X ~ Pois(3): find P(X ≥ 2).',
     '(a) SciPy check: <b>0.05792</b>. (b) 1 − P(0) − P(1) = 1 − e<super>−3</super>(1 + 3) = 1 − 4e<super>−3</super> ≈ <b>0.8009</b>!'),
])

# Page 10
newpage()
head('09 | Uniform, Exponential and Normal', 'Area under the curve gives probability')
story.append(P('Uniform(a, b): constant density 1/(b − a) for a ≤ x ≤ b. CDF ramps linearly from 0 to 1. P(c ≤ X ≤ d) = (d − c)/(b − a) inside [a, b]. Mean (a + b)/2; variance (b − a)<super>2</super>/12. Example X ~ Uniform(2, 10): P(4 &lt; X &lt; 7) = 3/8.'))
story.append(P('Exponential(λ): waiting time until next event in a Poisson process; f(x) = λe<super>−λx</super> for x ≥ 0, CDF = 1 − e<super>−λx</super>, mean 1/λ, variance 1/λ<super>2</super>. Memoryless: P(X &gt; s + t | X &gt; s) = P(X &gt; t).'))
story.append(P('Normal N(μ, σ<super>2</super>): standardize Z = (X − μ)/σ ~ N(0, 1). Table uses Φ(z) = P(Z ≤ z), symmetry Φ(−z) = 1 − Φ(z). Example X ~ N(100, 15<super>2</super>): P(X ≤ 115) = Φ(1) ≈ 0.8413, P(X &gt; 115) ≈ 0.1587. Always check whether σ or σ<super>2</super> was given!'))
box('<b>Combination Rules (Continuous GATE Favorites):</b><br/>• <b>Min of Exponentials:</b> Independent X ~ Exp(λ<sub>1</sub>), Y ~ Exp(λ<sub>2</sub>) ⇒ <b>min(X, Y) ~ Exp(λ<sub>1</sub> + λ<sub>2</sub>)</b>, aur P(X &lt; Y) = λ<sub>1</sub>/(λ<sub>1</sub> + λ<sub>2</sub>).<br/>• <b>Linear combo of Independent Normals:</b> X ~ N(μ<sub>1</sub>, σ<sub>1</sub><super>2</super>), Y ~ N(μ<sub>2</sub>, σ<sub>2</sub><super>2</super>) ⇒ <b>aX + bY ~ N(aμ<sub>1</sub> + bμ<sub>2</sub>, a<super>2</super>σ<sub>1</sub><super>2</super> + b<super>2</super>σ<sub>2</sub><super>2</super>)</b> (notice +b<super>2</super>σ<sub>2</sub><super>2</super> even for X − Y!).')
add_source('notes/probability/18_Lecture_11_Continuous_Random_Variable.pdf', 45, '<b>Course Lecture 11, page 45:</b> Standard normal curve N(0, 1) — probability interval area se milti hai, Z = (X − μ)/σ se map karte hain.', 'normal_curve')

qbox('Annotated Notes • L11 &amp; Practice Set 25', [
    ('<b>[Practice Set 25 Q1]</b> PDF f<sub>Y</sub>(y) = 1 − y/2 for 0 &lt; y &lt; C (0 elsewhere). Find C, P(Y &lt; 1), aur E[Y | Y &lt; 1].',
     'Area = C − C<super>2</super>/4 = 1 ⇒ (C−2)<super>2</super>=0 ⇒ <b>C = 2</b>. P(Y&lt;1) = 1 − 1/4 = <b>3/4</b>. E[Y·1<sub>Y&lt;1</sub>] = 1/2 − 1/6 = 1/3 ⇒ E[Y|Y&lt;1] = (1/3)/(3/4) = <b>4/9 ≈ 0.444</b>!'),
    ('<b>[Min of Exponentials]</b> Two independent bulbs X ~ Exp(1/2), Y ~ Exp(1/3). Find E[min(X, Y)] aur P(X &lt; Y).',
     'min(X,Y) ~ Exp(1/2 + 1/3 = 5/6) ⇒ mean = <b>6/5 = 1.2</b>! P(X &lt; Y) = (1/2)/(5/6) = <b>3/5 = 0.6</b>!'),
])

# Page 11
newpage()
head('10 | Median, mode, covariance and correlation', 'Location aur relationship ke measures')
story.append(P('Mean balance point/expected value hai. Median 50th percentile (∫<sub>−∞</sub><super>m</super> f(x) dx = 0.5): at least half the probability lies on each side. Mode woh value/region jahan PMF/PDF highest.'))
story.append(P('<b>Minimization Trap (GATE Classic):</b> E[(X − a)<super>2</super>] is minimized at <b>a = Mean (μ)</b>, whereas E[|X − a|] is minimized at <b>a = Median</b>!'))
story.append(P('Covariance: Cov(X, Y) = E[(X − μ<sub>X</sub>)(Y − μ<sub>Y</sub>)] = E[XY] − E[X]E[Y]. Units multiply hote hain, isliye raw magnitude scale-dependent hai.'))
story.append(P('Correlation standardizes covariance: ρ<sub>XY</sub> = Cov(X, Y) / (σ<sub>X</sub> σ<sub>Y</sub>) ∈ [−1, 1] (when σ<sub>X</sub>, σ<sub>Y</sub> &gt; 0). Unchanged by shifting and positive scaling; multiplying one RV by negative constant flips its sign.'))
story.append(P('Example: Y = 2X + 3 with nonconstant X ⇒ Cov(X, Y) = 2Var(X), ρ<sub>XY</sub> = +1. If Y = −2X + 3 ⇒ ρ<sub>XY</sub> = −1.'))
box('<b>Uncorrelated ≠ Independent Counterexample:</b> Let X ∈ {−1, 0, +1} each with prob 1/3, and Y = X<super>2</super>. Then E[X] = 0 aur E[XY] = E[X<super>3</super>] = 0 ⇒ <b>Cov(X, Y) = 0 (ρ = 0)</b>, yet Y = X<super>2</super> is completely dependent on X! Reverse rule IS true: independence (with finite variances) ⇒ Cov = 0.')

qbox('Annotated Notes • L8 Module 2 Covariance PDF', [
    ('<b>[L8 Ex 4.8.2]</b> Compute: (a) Cov(8X+3, 5Y−2), (b) Cov(10X−5, −3X+15), (c) Cov(X+2, 10X−3Y).',
     '(a) <b>40 Cov(X, Y)</b> (shifts drop!). (b) <b>−30 Var(X)</b>. (c) <b>10 Var(X) − 3 Cov(X, Y)</b>!'),
    ('<b>[L8 Cov II]</b> (a) If Var(X + 2Y) = Var(X − 2Y), are X and Y uncorrelated? (b) If Var(X) = Var(Y), must Cov(X, Y) = 0?',
     '(a) <b>YES!</b> Expand ⇒ +4Cov = −4Cov ⇒ <b>Cov(X, Y) = 0</b>. (b) <b>NO!</b> Take Y = X (Var equal, yet ρ = +1)!'),
])

# Page 12
newpage()
head('11 | t and chi-squared distributions', 'Probability models that also appear in inference')
story.append(P('Standard normal Z ~ N(0, 1). Student t with ν degrees of freedom can be defined as T = Z / √(U/ν), where Z and U are independent and U ~ χ<super>2</super>(ν). It is symmetric around 0 and has heavier tails than normal; as ν → ∞, it approaches N(0, 1).'))
story.append(P('Chi-squared: if Z<sub>1</sub>, …, Z<sub>ν</sub> are independent standard normals, then U = ∑<sub>i=1..ν</sub> Z<sub>i</sub><super>2</super> ~ χ<super>2</super>(ν). Support is u ≥ 0; mean ν and variance 2ν.'))
story.append(P('These are probability distributions in the syllabus; see Sections 15–16 below for their exact use in CLT, confidence intervals, t-tests, and chi-squared tests.'))
box('<b>Quick Distribution Identities (Toppers’ Notes):</b><br/>• <b>Symmetric about 0:</b> If PDF/PMF of X is symmetric about 0, then <b>F(x) + F(−x) = 1</b>.<br/>• <b>Binomial decomposition:</b> Bin(n + 1, p) ≡ Bin(n, p) + Bern(p); Normal linear combo aX + b ~ N(aμ + b, a<super>2</super>σ<super>2</super>).')
table(
    ['Distribution', 'Support / shape', 'Remember'],
    [
        ['t(ν)', 'Real line; symmetric, heavier tails', 'Small ν → heavier tails; large ν → N(0, 1)'],
        ['χ<super>2</super>(ν)', 'u ≥ 0; right-skewed for small ν', 'Sum of ν independent squared standard normals; E = ν, Var = 2ν']
    ],
    [30*mm, 64*mm, 74*mm]
)

qbox('Annotated Notes • Stats L6 Chi-Sq &amp; t-table', [
    ('<b>[Chi-Sq Sum Check]</b> Z<sub>1</sub>, …, Z<sub>5</sub> i.i.d. N(0, 1). Define U = Z<sub>1</sub><super>2</super>+…+Z<sub>5</sub><super>2</super>. Find E[U] aur Var(U).',
     'U ~ χ<super>2</super>(5) ⇒ <b>E[U] = 5</b>, <b>Var(U) = 2×5 = 10</b>!'),
    ('<b>[t vs Normal]</b> T ~ t(ν). Which has heavier tails: t(3) ya t(30)? Aur df → ∞ par t(ν) kya ban jaata hai?',
     '<b>t(3) has heavier tails</b> (higher tail prob)! As ν → ∞, t(ν) → <b>N(0, 1)</b>.'),
])

# Page 13
newpage()
head('12 | Joint, marginal and conditional distributions', 'Two RVs together; sum out what you do not need')
story.append(P('Joint PMF p<sub>XY</sub>(x, y) = P(X=x, Y=y) (discrete) or joint density f<sub>XY</sub>(x, y) (continuous). Marginalize by summing/integrating over the other variable:'))
story.append(P('p<sub>X</sub>(x) = ∑<sub>y</sub> p<sub>XY</sub>(x, y)   ;   f<sub>X</sub>(x) = ∫ f<sub>XY</sub>(x, y) dy', 'FormulaP'))
story.append(P('Conditional PMF p<sub>X|Y</sub>(x|y) = p<sub>XY</sub>(x, y)/p<sub>Y</sub>(y). Continuous conditional density f<sub>X|Y</sub>(x|y) = f<sub>XY</sub>(x, y)/f<sub>Y</sub>(y), when denominator &gt; 0.'))
story.append(P('For continuous joint variables, P((X, Y) ∈ R) = ∬<sub>R</sub> f<sub>XY</sub>(x, y) dx dy. Sketch the support region carefully before integrating! Joint density integrates to 1 over its support.'))
box('<b>Worked Triangular-Support Joint PDF Example (High-yield GATE):</b><br/>Let f<sub>XY</sub>(x, y) = c on the triangle <b>0 &lt; x &lt; y &lt; 1</b> (0 elsewhere).<br/>• <b>Find c:</b> Triangle area = ½(1)(1) = ½ ⇒ c·(½) = 1 ⇒ <b>c = 2</b>.<br/>• <b>Marginal f<sub>X</sub>(x):</b> For fixed x ∈ (0, 1), y runs from x to 1 ⇒ f<sub>X</sub>(x) = ∫<sub>x</sub><super>1</super> 2 dy = <b>2(1 − x)</b>.<br/>• <b>Independence check:</b> Support 0 &lt; x &lt; y &lt; 1 is NOT a rectangle (y’s limits depend on x) ⇒ <b>X and Y are NOT independent!</b>')
story.append(P('Marginalization check', 'H2P'))
story.append(P('P(A<super>c</super> ∩ B) + P(A<super>c</super> ∩ B<super>c</super>) = P(A<super>c</super>)', 'FormulaP'))
story.append(P('Probability version of summing a joint table row: fix A<super>c</super>, then sum across the exhaustive B/B<super>c</super> columns.'))

qbox('Annotated Notes • Practice Set 25 (Purdue / UT Austin)', [
    ('<b>[Purdue Q9 — Set 25]</b> Joint PDF f<sub>XY</sub> = c on [0,2]<super>2</super>, and 2c on [−1,0]<super>2</super> (0 elsewhere). Find c, marginal f<sub>X</sub>(x) on [−1,2], aur f<sub>Y|X</sub>(y | X=1).',
     'Area: c(4) + 2c(1) = 6c = 1 ⇒ <b>c = 1/6</b>. For x∈[0,2]: ∫<sub>0</sub><super>2</super>(1/6)dy = 1/3; for x∈[−1,0]: ∫<sub>−1</sub><super>0</super>(2/6)dy = 1/3 ⇒ <b>f<sub>X</sub> = 1/3 uniform on [−1,2]!</b> f<sub>Y|X</sub>(y|1) = (1/6)/(1/3) = <b>1/2 on [0,2]</b>!'),
    ('<b>[Purdue Q20 — Set 25]</b> f<sub>XY</sub>(x,y) = c(x+y) on [0,1]<super>2</super>. Find c aur P(X &gt; Y | X &lt; 1/2).',
     '∬<sub>[0,1]²</sub> (x+y)dxdy = 1 ⇒ <b>c = 1</b>. Numerator = ∫<sub>0</sub><super>0.5</super>∫<sub>0</sub><super>x</super>(x+y)dydx = 1/16; denom P(X&lt;1/2) = 3/8 ⇒ <b>(1/16)/(3/8) = 1/6</b>!'),
])

# Page 14
newpage()
head('13 | Expectation, variance and conditional expectation', 'Weighted average over outcomes; spread around the mean')
story.append(P('E[g(X)] = ∑<sub>x</sub> g(x) p<sub>X</sub>(x) for discrete X; E[g(X)] = ∫ g(x) f<sub>X</sub>(x) dx for continuous X. Linearity: E[aX + bY + c] = aE[X] + bE[Y] + c (NO independence required!).'))
story.append(P('Var(X) = E[(X − μ)<super>2</super>] = E[X<super>2</super>] − (E[X])<super>2</super>. Var(aX + b) = a<super>2</super> Var(X). For sum and difference:'))
story.append(P('Var(X ± Y) = Var(X) + Var(Y) ± 2 Cov(X, Y)', 'FormulaP'))
story.append(P('<b>Sign Trap:</b> Var(X − Y) = Var(X) + Var(Y) − 2Cov(X, Y) (notice Var(Y) has a <b>+</b> sign even inside X − Y, and if independent, Var(X − Y) = Var(X) + Var(Y)!).'))
story.append(P('Conditional expectation E[X|Y] is a random variable (function of Y). Law of total expectation: <b>E[X] = E[E[X|Y]]</b>. Law of total variance: <b>Var(X) = E[Var(X|Y)] + Var(E[X|Y])</b>.'))
box('<b>Worked Total Expectation Example:</b> Roll a fair die N ∈ {1..6} (E[N] = 3.5), then toss N fair coins and let X = number of Heads. Given N, X ~ Bin(N, 0.5) so E[X|N] = N/2. By Law of Total Expectation: <b>E[X] = E[N/2] = 3.5/2 = 1.75</b>!')
story.append(P('Solved variance: fair die X. E[X] = 3.5; E[X<super>2</super>] = (1+4+9+16+25+36)/6 = 91/6. Var(X) = 91/6 − (7/2)<super>2</super> = 35/12 ≈ 2.917.'))
box('<b>Covariance Bilinearity &amp; Overlapping Coin-Flips Trick (Sajan AIR 19):</b><br/>Cov(∑ a<sub>i</sub>X<sub>i</sub>, ∑ b<sub>j</sub>Y<sub>j</sub>) = ∑<sub>i,j</sub> a<sub>i</sub>b<sub>j</sub> Cov(X<sub>i</sub>, Y<sub>j</sub>). Also Cov(X + Y, X − Y) = Var(X) − Var(Y)!<br/><b>Example:</b> Flip a fair coin 12 times; X = heads in first 7 flips, Y = heads in last 7 flips. Flips 6 and 7 overlap, and different flips are independent (Cov = 0 for i ≠ j), so <b>Cov(X, Y) = Var(X<sub>6</sub>) + Var(X<sub>7</sub>) = ¼ + ¼ = ½</b>!')

qbox('Annotated Notes • Mod 1 &amp; Mod 2 Expectation/Variance', [
    ('<b>[Minimization Trap]</b> For RV X, which constant <b>a</b> minimizes E[(X − a)<super>2</super>] vs which minimizes E[|X − a|]?',
     'MSE E[(X−a)<super>2</super>] minimized at <b>a = Mean (μ)</b>; MAE E[|X−a|] minimized at <b>a = Median</b>!'),
    ('<b>[Overlapping Coins / Total Expectation]</b> Fair coin flipped 12 times; X = #H in first 7, Y = #H in last 7. Find Cov(X, Y). Also fair die N, toss N fair coins, X=#H: find E[X].',
     'Overlapping flips 6 &amp; 7: Cov(X, Y) = 1/4 + 1/4 = <b>1/2</b>! Die+coins: E[X] = E[N/2] = 3.5/2 = <b>1.75</b>!'),
])

# Page 15
newpage()
head('14 | Prob M1 exam traps and solve routine', 'Har listed mistakes ko yahan ek saath lock kar')
table(
    ['Trap', 'Correct rule', 'Quick self-check'],
    [
        ['Complement-intersection', 'P(E<super>c</super> ∩ F) = P(F) − P(E ∩ F)', 'Split F into E ∩ F and E<super>c</super> ∩ F'],
        ['Independent union', 'P(A ∪ B) = P(A) + P(B) − P(A)P(B)', 'Subtract overlap'],
        ['Mutually exclusive union', 'P(A ∪ B) = P(A) + P(B)', 'Only because intersection = 0'],
        ['Three-event chain', 'P(A, B, C) = P(C|A, B) P(A, B)', 'Comma means intersection'],
        ['Marginal shortcut', 'P(A<super>c</super> ∩ B) + P(A<super>c</super> ∩ B<super>c</super>) = P(A<super>c</super>)', 'B, B<super>c</super> partition A<super>c</super>'],
        ['Axiom bound', 'P(E ∪ F) ≤ 1', 'Probability never exceeds 1'],
        ['Difference variance', 'Var(X − Y) = Var(X) + Var(Y) − 2Cov(X, Y)', 'Var(−Y) = (+1)Var(Y)!']
    ],
    [42*mm, 75*mm, 51*mm]
)
story.append(P('Repeatable solve sequence', 'H2P'))
bullets([
    'Define sample space/events/RVs in words. Mark what is known and what is asked.',
    'Draw a Venn diagram, table or probability tree; label intersections and conditional denominators.',
    'Check whether events are disjoint, pairwise independent, mutually independent, or neither.',
    'For “given B”, restrict to B. For “after evidence”, Bayes. For “at least one”, try complement.',
    'For joint/marginal questions, sketch support bounds first, then sum or integrate.',
    'Check bounds (0 ≤ P ≤ 1), total mass (= 1), units, and whether the final event matches the question.'
])

qbox('Quick Self-Audit • Before Moving to Statistics', [
    ('<b>[Double Check]</b> P(A)=0.5, P(B)=0.4, P(A∩B)=0.2. Are A, B independent? Disjoint? Find P(A<super>c</super> ∩ B).',
     '0.5×0.4 = 0.2 ⇒ <b>Independent!</b> (Not disjoint since 0.2≠0.) P(A<super>c</super>∩B) = 0.4 − 0.2 = <b>0.2</b>!'),
    ('<b>[Variance Sign Trap]</b> Independent X, Y with Var(X)=4, Var(Y)=9. Find Var(2X − Y).',
     '2<super>2</super>Var(X) + (−1)<super>2</super>Var(Y) = 4(4) + 1(9) = <b>25</b> (NOT 7!).'),
])

# Page 16: Statistics — LLN, CLT, Point Estimators & Sample Variance
newpage()
head('15 | Statistics: LLN, CLT &amp; Point Estimators', 'Sampling distribution, bias-variance MSE, aur n−1 ka raaz')
story.append(P('<b>Law of Large Numbers (LLN):</b> For i.i.d. X<sub>1</sub>, …, X<sub>n</sub> with mean μ, sample mean X̄<sub>n</sub> = (1/n)∑X<sub>i</sub> converges to μ as n → ∞.'))
story.append(P('<b>Central Limit Theorem (CLT):</b> Regardless of population shape (as long as mean μ and finite variance σ<super>2</super> exist), for large n:'))
story.append(P('X̄<sub>n</sub> ≈ N(μ, σ<super>2</super>/n)   ⇒   Z = (X̄<sub>n</sub> − μ) / (σ/√n) ~ N(0, 1)', 'FormulaP'))
story.append(P('<b>Point Estimation, Bias &amp; MSE:</b> For estimator θ̂ of θ: Bias B(θ̂) = E[θ̂] − θ (unbiased if B(θ̂) = 0). Total error decomposes as <b>MSE(θ̂) = Var(θ̂) + [B(θ̂)]<super>2</super></b>. Estimator is <b>consistent</b> if lim<sub>n→∞</sub> MSE(θ̂<sub>n</sub>) = 0 (e.g. MSE(X̄<sub>n</sub>) = σ<super>2</super>/n → 0).'))
box('<b>Sample Variance Bias Trap (Sajan AIR 19 Notes):</b><br/>• <b>With 1/n:</b> S̄<super>2</super> = (1/n)∑(X<sub>i</sub> − X̄)<super>2</super> is <b>BIASED</b>: E[S̄<super>2</super>] = ((n−1)/n)σ<super>2</super>, so Bias = −σ<super>2</super>/n!<br/>• <b>With 1/(n−1):</b> S<super>2</super> = (1/(n−1))∑(X<sub>i</sub> − X̄)<super>2</super> is an <b>UNBIASED</b> estimator of σ<super>2</super> (E[S<super>2</super>] = σ<super>2</super>).<br/>• <b>Std Dev Trap:</b> Even though S<super>2</super> is unbiased for σ<super>2</super>, sample std dev <b>S = √S<super>2</super> is a BIASED estimator of σ</b>!<br/>• <b>Skewness Ordering:</b> Left-skewed: <b>Mean &lt; Median &lt; Mode</b>; Right-skewed: <b>Mode &lt; Median &lt; Mean</b>.')

qbox('Annotated Notes • Stats L1–L2 / Bias-Variance', [
    ('<b>[CLT Numeric]</b> Population μ = 50, σ = 10. Sample size n = 100. Approximate distribution of X̄ aur P(X̄ &gt; 52).',
     'SE = σ/√n = 10/10 = 1 ⇒ X̄ ≈ <b>N(50, 1)</b>! z = (52−50)/1 = 2 ⇒ P(Z &gt; 2) ≈ <b>0.0228</b> (~2.3%)!'),
    ('<b>[Bias Trap]</b> Is S̄<super>2</super> = (1/n)∑(X<sub>i</sub>−X̄)<super>2</super> unbiased for σ<super>2</super>? Is S = √[1/(n−1)∑(X<sub>i</sub>−X̄)<super>2</super>] unbiased for σ?',
     '<b>DONO BIASED!</b> E[S̄<super>2</super>] = ((n−1)/n)σ<super>2</super>. S<super>2</super> (with n−1) unbiased hai σ<super>2</super> ke liye, par √S<super>2</super> = S σ ke liye <b>biased</b> hai (Jensen’s inequality)!'),
])

# Page 17: Confidence Intervals, Hypothesis Testing, p-value & Chi-Square
newpage()
head('16 | Confidence Intervals, Hypothesis Testing &amp; χ<super>2</super>', 'p-value, Type I/II error, z-test, t-test &amp; goodness of fit')
story.append(P('<b>Confidence Interval (CI):</b> Statistic ± critical × Standard Error. For known σ (or large n): <b>X̄ ± z* (σ/√n)</b> (95% normal CI uses z* = 1.96; 68–95–99.7 empirical rule for ±1σ, ±2σ, ±3σ). When σ is unknown / small n (&lt; 30), use t-interval <b>X̄ ± t* (s/√n)</b> with <b>df = n − 1</b> (fatter tails than N(0,1)).'))
table(
    ['Test / Concept', 'Formula / Definition', 'Decision / Key Rule'],
    [
        ['Type I &amp; II Errors', 'α = P(Reject H<sub>0</sub> | H<sub>0</sub> true); β = P(Accept H<sub>0</sub> | H<sub>1</sub> true)', 'Power = 1 − β; larger sample n lowers BOTH α and β'],
        ['p-value', 'Smallest α at which H<sub>0</sub> would be rejected', 'Reject H<sub>0</sub> iff <b>p-value &lt; α</b> (Right: 1−Φ(z); Left: Φ(z); Two-tail: 2Φ(−|z|))'],
        ['z-test vs t-test', 'z = (X̄−μ)/(σ/√n) vs t = (X̄−μ)/(s/√n)', 'Use z when σ known (or large n); t when σ unknown (df = n−1)'],
        ['χ<super>2</super> Test Statistic', 'χ<super>2</super> = ∑ (O<sub>i</sub> − E<sub>i</sub>)<super>2</super> / E<sub>i</sub>', 'Goodness of fit: df = k − 1; Independence: df = (r−1)(c−1), E<sub>ij</sub> = (row·col)/N']
    ],
    [36*mm, 68*mm, 64*mm]
)
box('<b>Quick p-value Example:</b> H<sub>0</sub>: μ = 1570 vs H<sub>1</sub>: μ ≠ 1570, σ = 120, n = 100, X̄ = 1600, α = 0.01. Here z = (1600 − 1570)/(120/10) = <b>2.5</b>. Two-tailed p-value = 2·P(Z ≥ 2.5) = 2·Φ(−2.5) ≈ <b>0.0124</b>. Since 0.0124 &gt; 0.01, we <b>fail to reject H<sub>0</sub></b> at 1% significance (though we would reject at α = 0.05!).')

# Page 16
qbox('Annotated Notes • Stats L4 (p.20, 25, 28, 30) &amp; L6 (p.13, 21)', [
    ('<b>[Stats L4 Q20 p.28]</b> X<sub>1</sub>..X<sub>6</sub> ~ Bern(θ). H<sub>0</sub>: θ=1/2 vs H<sub>1</sub>: θ&gt;1/2. Statistic Y = ∑X<sub>i</sub> = 4 observed. Find p-value.',
     'p = P(Y ≥ 4 | θ=1/2) = [C(6,4)+C(6,5)+C(6,6)]/2<super>6</super> = (15+6+1)/64 = 22/64 = <b>11/32 ≈ 0.344 (Option C)</b>!'),
    ('<b>[Stats L4 Q4 p.30 &amp; L4 p.20/25]</b> (a) Is 95% CI of μ unique when σ is known? (b) Melting point n=10, X̄=154.2, μ=155, σ=1.5, α=0.01 (two-tail): reject H<sub>0</sub>?',
     '(a) <b>NO!</b> (One-tail &amp; two-tail CIs exist ⇒ Q only, <b>Option B</b>!). (b) z = −0.8/(1.5/√10) = <b>−1.687</b>, p = <b>0.0917 &gt; 0.01</b> ⇒ <b>Fail to reject H<sub>0</sub>!</b>'),
    ('<b>[Stats L6 χ<super>2</super> p.13 &amp; p.21]</b> (a) Meryem goodness-of-fit: O=[12,4,20,36,8], E=[8,8,20,36,8]. Find χ<super>2</super>, df. (b) 2×2 table [[1,0],[1,d]], α=0.025 (χ<super>2</super><sub>crit</sub>=5): reject H<sub>0</sub> iff?',
     '(a) χ<super>2</super> = 16/8 + 16/8 = <b>4.0</b>, df = 4, p = 0.406 &gt; 0.25 (<b>Option B</b>!). (b) Shortcut N(ad−bc)<super>2</super>/[(a+c)(b+d)(a+b)(c+d)] = d(d+2)/[2(d+1)] &gt; 5. Check d=9 → 4.95 (&lt;5), d=10 → 5.45 (&gt;5) ⇒ <b>d &gt; 9 (Option D)!</b>'),
])

# ══════════════════════════════════════════════════════════════
# CH 17: DISCRETE EXTRAS — HYPERGEOMETRIC & NEGATIVE BINOMIAL
# ══════════════════════════════════════════════════════════════
newpage()
head('17 | Discrete Extras: Hypergeometric &amp; Negative Binomial', 'Without-replacement sampling aur r-th success waiting time')
story.append(P('<b>Basic baat:</b> Binomial tabhi chalta hai jab har trial independent ho aur success probability <b>p constant</b> rahe. Par real GATE problems mein do twists aate hain: (1) cards bina replacement nikale (p har draw pe badalta hai → <b>Hypergeometric</b>), (2) 1st success nahi balki <b>r-th success</b> ka wait (<b>Negative Binomial</b>).'))
table(
    ['Distribution', 'Experiment &amp; Support', 'PMF', 'Mean &amp; Variance'],
    [
        ['Hypergeometric\n(N, K, n)', 'N items (K good), draw <b>n WITHOUT replacement</b>; X = #good', 'C(K,k)·C(N−K, n−k) / C(N, n)', 'E = n(K/N)\nVar = n·p(1−p)·<b>(N−n)/(N−1)</b>'],
        ['Neg Binomial (r, p)\n[total trials K]', 'Indep Bern(p) until <b>r-th success</b>; K = r, r+1, …', 'C(K−1, r−1) p<super>r</super>(1−p)<super>K−r</super>', 'E[K] = r/p\nVar[K] = r(1−p)/p<super>2</super>'],
        ['Neg Binomial (r, p)\n[failures Y = K−r]', '#failures BEFORE r-th success; Y = 0, 1, 2, …', 'C(y+r−1, y) p<super>r</super>(1−p)<super>y</super>', 'E[Y] = r(1−p)/p\nVar[Y] = r(1−p)/p<super>2</super>'],
        ['Geometric Trap\n[r = 1 special case]', 'Check Q wording: “#trials” (k≥1) vs “#failures” (y≥0)!', '(1−p)<super>k−1</super>p  vs  (1−p)<super>y</super>p', 'E: <b>1/p</b> vs <b>(1−p)/p</b>\nVar: same (1−p)/p<super>2</super>!'],
    ],
    [34*mm, 48*mm, 46*mm, 40*mm]
)
box('<b>Golden intuition (Finite Population Correction):</b> Hypergeometric ka mean bilkul Binomial jaisa hai (<code>np</code>, where <code>p = K/N</code>), par variance <b>chhota</b> hota hai by factor <code>(N−n)/(N−1) &lt; 1</code>! Kyun? Kyunki bina replacement draw karne se har good card nikalne ke baad bacha hua deck thoda “poorer” ho jata hai (negative correlation → variance shrinks!). Jab <code>N ≫ n</code> ho toh <code>(N−n)/(N−1) → 1</code> aur Hypergeometric ≈ Binomial!<br/><b>Worked (SciPy Verified):</b><br/>• <b>Hypergeom(52, 13, 5):</b> 5 cards bina replacement; P(exactly 2 hearts) = C(13,2)C(39,3)/C(52,5) = <b>0.27428</b>; E = <b>1.25</b>; Var = <b>0.8640</b> (vs Bin = 0.9375!).<br/>• <b>NegBin(r=3, p=0.4):</b> 3rd Head exactly 5th toss par ⇒ last toss MUST be H, pehle 4 mein 2H! P(K=5) = C(4,2)(0.4)<super>3</super>(0.6)<super>2</super> = <b>0.13824</b>; E[K] = 3/0.4 = <b>7.50</b>; Var = <b>11.25</b>.')

qbox('Self-Check • Hypergeometric &amp; NegBin Conventions', [
    ('<b>[Trap 1 — Convention]</b> Fair coin toss kar rahe ho. “Expected number of <b>tails before</b> 1st Head” vs “Expected <b>tosses until</b> 1st Head”?',
     'Tails before 1st H (Y ≥ 0): (1−p)/p = 0.5/0.5 = <b>1</b>. Total tosses (K ≥ 1): 1/p = 1/0.5 = <b>2</b>! (Variance dono mein 2!)'),
    ('<b>[Trap 2 — Why C(K−1, r−1)?]</b> NegBin mein “3rd success on 5th trial” ki probability mein C(5, 3) kyun GALAT hai?',
     'Kyunki 5th trial <b>fixed = Success</b> hai! Sirf pehle 4 trials mein 2 successes arrange kar sakte ho ⇒ <b>C(4, 2)</b> = 6 (NOT C(5,3)=10)!'),
])

# ══════════════════════════════════════════════════════════════
# CH 18: TRANSFORMATIONS OF RVs & ORDER STATISTICS
# ══════════════════════════════════════════════════════════════
newpage()
head('18 | Transformations Y = g(X) &amp; Order Statistics', 'CDF method, Jacobian formula, many-to-one root trap &amp; min/max')
story.append(P('<b>Basic baat:</b> Kabhi X ki PDF pata hoti hai aur <b>Y = g(X)</b> ki PDF maangte hain. <b>Galat shortcut:</b> directly <code>f<sub>X</sub>(g<sup>−1</sup>(y))</code> likhna WRONG hai — kyunki stretching/shrinking density ki height change karti hai!'))
story.append(diag_transform_order())
story.append(Spacer(1, 3))
story.append(P('F<sub>Y</sub>(y) = P(g(X) ≤ y)  →  f<sub>Y</sub>(y) = dF<sub>Y</sub>/dy     |     Jacobian: f<sub>Y</sub>(y) = ∑<sub>x: g(x)=y</sub> f<sub>X</sub>(x) / |g′(x)|', 'FormulaP'))
bullets([
    '<b>Safest 2-Step CDF Method (works always!):</b> (1) Set up <code>F<sub>Y</sub>(y) = P(g(X) ≤ y)</code>, solve inequality for X. (2) Differentiate w.r.t. <b>y</b> to get PDF — zero chance of forgetting a root or missing absolute value!',
    '<b>Worked 1 (One-to-One):</b> X ~ U(0, 2), Y = X<super>3</super>. Support: y ∈ (0, 8). x = y<super>1/3</super>, dx/dy = (1/3)y<super>−2/3</super>. So <code>f<sub>Y</sub>(y) = (1/2)·(1/3)y<sup>−2/3</sup> = <b>(1/6)y<sup>−2/3</sup></b></code> (SciPy check: ∫<sub>0</sub><super>8</super> = <b>1.000</b>, P(Y&gt;1) = <b>0.5</b>!).',
    '<b>Worked 2 (Many-to-One TRAP):</b> Z ~ N(0, 1), <b>Y = Z<super>2</super></b> (y &gt; 0). Do roots hain: <code>+√y</code> aur <code>−√y</code>! Dono pe |g′(z)| = 2√y. Summing both: <code>f<sub>Y</sub>(y) = 2·[ϕ(√y)/(2√y)] = <b>ϕ(√y)/√y</b> = χ<sup>2</sup>(1)</code>! (Check: P(Y ≤ 4) = P(|Z| ≤ 2) = <b>0.9545</b>!)',
])
box('<b>Order Statistics (X<sub>1</sub>, …, X<sub>n</sub> i.i.d. with CDF F, PDF f):</b> Sort karo: <code>X<sub>(1)</sub> ≤ X<sub>(2)</sub> ≤ … ≤ X<sub>(n)</sub></code>.<br/>• <b>Maximum X<sub>(n)</sub>:</b> Sabse bada ≤ x ⇔ <b>SAARE ≤ x</b>! So <code>F<sub>max</sub>(x) = [F(x)]<sup>n</sup></code> ⇒ <code>f<sub>max</sub>(x) = n·[F(x)]<sup>n−1</sup>·f(x)</code>.<br/>• <b>Minimum X<sub>(1)</sub>:</b> Sabse chhota &gt; x ⇔ <b>SAARE &gt; x</b>! So <code>F<sub>min</sub>(x) = 1 − [1 − F(x)]<sup>n</sup></code> ⇒ <code>f<sub>min</sub>(x) = n·[1 − F(x)]<sup>n−1</sup>·f(x)</code>.<br/>• <b>U(0, 1) Golden Shortcut:</b> <code>E[X<sub>(k)</sub>] = <b>k / (n + 1)</b></code>! (For n=3: E[X<sub>(3)</sub>] = <b>3/4 = 0.75</b>, Var[X<sub>(3)</sub>] = 3/5 − 9/16 = <b>3/80 = 0.0375</b>.)<br/>• <b>Exp(λ) Golden Shortcut:</b> <code>min(X<sub>1</sub>..X<sub>n</sub>) ~ <b>Exp(nλ)</b></code> (E = 1/(nλ)). For max, memoryless gaps add: <code>E[X<sub>(n)</sub>] = (1/λ)(1 + 1/2 + … + 1/n)</code>! (n=4, λ=2 ⇒ E[min]=<b>0.125</b>, E[max]=<b>25/24 ≈ 1.0417</b>.)', GOLD)

qbox('Self-Check • Transformations &amp; Order Stats', [
    ('<b>[Jacobian Trap]</b> X ~ U(−1, 1), Y = X<super>2</super>. Find f<sub>Y</sub>(y) for 0 &lt; y &lt; 1.',
     '2 roots ±√y, each f<sub>X</sub> = 1/2, |g′| = 2√y ⇒ f<sub>Y</sub>(y) = 2×[(1/2)/(2√y)] = <b>1/(2√y)</b> (check: ∫<sub>0</sub><super>1</super> = [√y]<sub>0</sub><super>1</super> = 1 ✓!).'),
    ('<b>[Min/Max Check]</b> X<sub>1</sub>, X<sub>2</sub>, X<sub>3</sub> i.i.d. Exp(2). Find P(min &gt; 0.5) aur E[min].',
     'min ~ Exp(6) ⇒ P(min &gt; 0.5) = e<super>−6×0.5</super> = <b>e<sup>−3</sup> ≈ 0.0498</b>; E[min] = <b>1/6</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 19: MARKOV & CHEBYSHEV INEQUALITIES + MGF
# ══════════════════════════════════════════════════════════════
newpage()
head('19 | Markov &amp; Chebyshev Inequalities + MGF Quick Ref', 'Distribution-free worst-case bounds — kab loose hote hain &amp; kyun')
story.append(P('<b>Basic baat:</b> Kabhi question poori distribution nahi deta — sirf <b>mean μ</b> (ya mean + variance σ<super>2</super>) deta hai aur tail probability ka <b>upper bound</b> maangta hai. Tab Markov &amp; Chebyshev lagte hain!'))
table(
    ['Inequality', 'Required Condition', 'Formula', 'Worked / Tightness Trap'],
    [
        ['<b>Markov</b>', '<b>X ≥ 0</b> (non-negative!) and a &gt; 0', 'P(X ≥ a) ≤ <b>E[X] / a</b>', 'Exp(1/10): exact P(X≥30)=<b>0.0498</b>; Markov ≤ 10/30 = <b>0.333</b> (loose!)'],
        ['<b>Chebyshev</b>', 'Finite mean μ &amp; var σ<super>2</super>; k &gt; 0', 'P(|X−μ| ≥ kσ) ≤ <b>1/k<sup>2</sup></b>\nP(|X−μ| &lt; kσ) ≥ 1 − 1/k<super>2</super>', 'k=2: ≤ <b>0.25</b> (Normal exact = <b>0.0455</b>)\nk=3: ≤ <b>0.111</b> (Normal exact = <b>0.0027</b>)'],
        ['<b>Cantelli (1-sided)</b>', 'Optional note: 1-sided tail', 'P(X−μ ≥ kσ) ≤ 1/(1+k<super>2</super>)', 'Tighter than Chebyshev for 1-sided tails (e.g. k=2 ⇒ ≤ 0.20)'],
    ],
    [29*mm, 40*mm, 45*mm, 54*mm]
)
box('<b>Classic GATE Traps on Inequalities:</b><br/>• <b>Markov with negative X:</b> Agar X ∈ {−10, +10} equally likely, E[X] = 0, yet P(X ≥ 10) = 0.5 &gt; 0! Markov FAILS if X can be negative!<br/>• <b>Useless bound:</b> If <code>a ≤ E[X]</code>, Markov gives <code>≥ 1</code> (trivially true, useless!). If <code>k ≤ 1</code>, Chebyshev gives <code>≥ 1</code> (useless!).<br/>• <b>Mean/Median gap trick:</b> Chebyshev implies <code>|E[X] − Median| ≤ σ</code>! (Useful MSQ check!)')

story.append(P('Moment Generating Function (MGF) — Proof Shortcut', 'H2P'))
story.append(P('M<sub>X</sub>(t) = E[e<sup>tX</sup>]   |   E[X<sup>k</sup>] = M<sub>X</sub><sup>(k)</sup>(0)   |   Indep: M<sub>X+Y</sub>(t) = M<sub>X</sub>(t) · M<sub>Y</sub>(t)', 'FormulaP'))
bullets([
    '<b>Uniqueness + Closure:</b> MGF determines distribution uniquely! Proof why sum of indep Normals is Normal, or Pois(λ<sub>1</sub>)+Pois(λ<sub>2</sub>)=Pois(λ<sub>1</sub>+λ<sub>2</sub>): <b>multiply their MGFs</b> and recognize the result!',
    '<b>Top 4 MGFs:</b> Bern(p): <code>1−p+pe<sup>t</sup></code> • Pois(λ): <code>exp(λ(e<sup>t</sup>−1))</code> • Exp(λ): <code>λ/(λ−t)</code> (t &lt; λ) • N(μ, σ<super>2</super>): <code>exp(μt + ½σ<sup>2</sup>t<sup>2</sup>)</code>.',
])

qbox('Self-Check • Inequalities &amp; MGF', [
    ('<b>[Chebyshev Two-Sided]</b> Random variable X has mean 20, variance 4. Lower bound on P(14 &lt; X &lt; 26)?',
     'σ = 2, half-width = 6 = <b>3σ</b> ⇒ k = 3 ⇒ P(|X−20| &lt; 3σ) ≥ 1 − 1/3<super>2</super> = <b>8/9 ≈ 0.889</b>!'),
    ('<b>[MGF Recognition]</b> If M<sub>X</sub>(t) = exp(3(e<sup>t</sup> − 1)), find E[X], Var(X) aur P(X = 0).',
     'Matches <b>Poisson(λ = 3)</b> ⇒ E[X] = <b>3</b>, Var(X) = <b>3</b>, P(X=0) = e<super>−3</super> ≈ <b>0.0498</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 20: MLE DERIVATIONS & THE UNIFORM BOUNDARY TRAP
# ══════════════════════════════════════════════════════════════
newpage()
head('20 | Maximum Likelihood Estimation (MLE)', '4 classic derivations + the #1 Uniform(0, θ) boundary trap')
story.append(P('<b>Basic baat:</b> Data <code>x<sub>1</sub>, …, x<sub>n</sub></code> observe ho chuka hai. Question: <b>kaunsa parameter θ</b> iss observed data ko <i>most likely</i> banata hai? Product maximise karna mushkil hai, isliye strictly-increasing <b>log-likelihood ℓ(θ) = ∑ log f(x<sub>i</sub> | θ)</b> maximize karte hain!'))
table(
    ['Distribution', 'Log-Likelihood ℓ(θ)', 'MLE Estimator θ̂', 'Unbiased? &amp; Key Trap'],
    [
        ['<b>Bernoulli(p)</b>', 'k·ln p + (n−k)·ln(1−p)\n(k = ∑x<sub>i</sub>)', '<b>p̂ = k/n = x̄</b>', 'YES (E[p̂]=p). Notice: 0/0 edge if all 0 or all 1 → p̂ = 0 or 1.'],
        ['<b>Exponential(λ)</b>\n[rate λ]', 'n·ln λ − λ·∑x<sub>i</sub>', '<b>λ̂ = n/∑x<sub>i</sub> = 1/x̄</b>', '<b>BIASED!</b> (E[λ̂] = n/(n−1)·λ for n&gt;1). Check rate λ vs mean β=1/λ!'],
        ['<b>Normal(μ, σ<sup>2</sup>)</b>', '−(n/2)ln(2πσ<super>2</super>) − ∑(x<sub>i</sub>−μ)<super>2</super>/(2σ<super>2</super>)', '<b>μ̂ = x̄</b>\n<b>σ̂<sup>2</sup> = (1/n)∑(x<sub>i</sub>−x̄)<sup>2</sup></b>', 'μ̂ YES; <b>σ̂<sup>2</sup> is BIASED</b> (divides by <b>n</b>, NOT n−1!).'],
        ['<b>Uniform(0, θ)</b>\n[BOUNDARY!]', '−n·ln θ, ONLY for\n<b>θ ≥ max(x<sub>i</sub>)</b>', '<b>θ̂ = max(X<sub>1</sub>..X<sub>n</sub>) = X<sub>(n)</sub></b>', '<b>BIASED!</b> E[θ̂] = [n/(n+1)]θ! (Unbiased version = [(n+1)/n]X<sub>(n)</sub>)'],
    ],
    [31*mm, 48*mm, 42*mm, 47*mm]
)
box('<b>Why dℓ/dθ = 0 FAILS on Uniform(0, θ) (THE #1 GATE MLE Trap!):</b><br/>Likelihood: <code>L(θ) = (1/θ)<sup>n</sup></code> if <b>θ ≥ max(x<sub>i</sub>)</b>, else <code>0</code>! Notice derivative <code>dℓ/dθ = −n/θ &lt; 0</code> is <b>strictly negative everywhere</b> (never 0!). Meaning: <i>jitna chhota θ loge, likelihood utni badi hogi!</i> Par hum θ ko <code>max(x<sub>i</sub>)</code> se chhota nahi rakh sakte (warna us point ki density 0 aur poora product 0!). So best valid choice = <b>θ̂ = max(x<sub>1</sub>, …, x<sub>n</sub>)</b>!<br/><b>Invariance Property (Super Handy!):</b> If θ̂ is MLE of θ, then <b>g(θ̂) is automatically MLE of g(θ)</b>! (e.g. for Normal, σ̂<sub>MLE</sub> = √σ̂<sup>2</sup><sub>MLE</sub>; for Exp, mean β̂ = 1/λ̂ = x̄!)<br/><b>Worked Check — X = [2, 5, 3] (n = 3):</b> x̄ = 10/3 ≈ <b>3.333</b> ⇒ Exp λ̂ = <b>0.300</b> • Normal μ̂ = <b>3.333</b>, σ̂<sup>2</sup><sub>MLE</sub> = 14/9 ≈ <b>1.556</b> (vs unbiased s<sup>2</sup> = 7/3 ≈ <b>2.333</b>!) • Uniform(0, θ): θ̂ = <b>5.0</b>.', GOLD)

qbox('Self-Check • MLE Derivations &amp; Invariance', [
    ('<b>[Trap 1 — Boundary MLE]</b> X<sub>1</sub>, …, X<sub>n</sub> ~ Uniform(a, b) (both unknown). Find MLEs (â, b̂).',
     'L = 1/(b−a)<super>n</super> maximized by shrinking width (b−a) as much as allowed ⇒ <b>â = min(X<sub>i</sub>)</b>, <b>b̂ = max(X<sub>i</sub>)</b>!'),
    ('<b>[Trap 2 — Invariance]</b> For X<sub>1</sub>..X<sub>n</sub> ~ Exp(λ), what is the MLE of P(X &gt; 2)?',
     'P(X&gt;2) = e<super>−2λ</super>. By invariance, replace λ with λ̂ = 1/x̄ ⇒ <b>exp(−2/x̄)</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 21: PIVOT CI DERIVATION & TYPE I/II POWER NUMERICAL
# ══════════════════════════════════════════════════════════════
newpage()
head('21 | Pivot CIs, Type I/II Errors &amp; Statistical Power', 'Why Z/t pivot works, sample-size 4× rule &amp; exact power plot')
story.append(P('<b>Pivot Intuition:</b> Confidence Interval banane ke liye aisa quantity dhoondho jisme <b>unknown parameter μ toh ho</b>, par uski <b>distribution μ se completely free ho</b> (Pivot!). Example: <code>Z = (X̄ − μ)/(σ/√n) ~ N(0, 1)</code>. Rearrange <code>P(−z* ≤ Z ≤ z*) = 1 − α</code> → <b><code>X̄ − z*(σ/√n) ≤ μ ≤ X̄ + z*(σ/√n)</code></b>!'))
story.append(diag_power())
story.append(Spacer(1, 3))
bullets([
    '<b>CI Width &amp; 4× Sample-Size Rule:</b> Width <code>W = 2·z*·σ/√n</code>. Kyunki √n niche hai, <b>CI width aadhi (half) karne ke liye sample size 4× chahiye!</b> (95% CI, σ=10: n=25 ⇒ W = <b>7.84</b>; n=100 ⇒ W = <b>3.92</b>!)',
    '<b>Worked Power Calculation (SciPy Verified):</b> Test <code>H<sub>0</sub>: μ = 50</code> vs <code>H<sub>1</sub>: μ = 55</code> (one-sided right), σ = 10, α = 0.05 (<code>z<sub>0.05</sub> = 1.6449</code>):<br/>• <b>At n = 25 (SE = 2.0):</b> Reject iff X̄ &gt; 50 + 1.6449(2) = <b>53.29</b>. Under H<sub>1</sub> (μ=55): β = P(X̄ ≤ 53.29 | μ=55) = Φ((53.29−55)/2) = Φ(−0.855) = <b>0.196</b> ⇒ <b>Power = 1 − β = 0.804 (80.4%)</b>!<br/>• <b>At n = 100 (SE = 1.0):</b> Cutoff = 50 + 1.6449(1) = <b>51.64</b>. Under H<sub>1</sub>: Φ((51.64−55)/1) = Φ(−3.355) = <b>0.0004</b> ⇒ <b>Power = 99.96%</b>!',
    '<b>Power Increases When:</b> (1) Sample size <b>n ↑</b> (curves narrow!), (2) Effect size <b>|μ<sub>1</sub> − μ<sub>0</sub>| ↑</b> (curves separate!), (3) Significance <b>α ↑</b> (line c shifts left — tradeoff: more Type I errors!), (4) Variance <b>σ ↓</b>.',
])

qbox('Self-Check • CI Interpretation &amp; Power Tradeoff', [
    ('<b>[Classic CI Trap — T/F]</b> “95% CI for μ is [48, 52] means there is a 95% probability that true μ lies inside [48, 52].”',
     '<b>FALSE!</b> μ fixed constant hai (random nahi!). Correct: agar baar-baar random samples leke CIs banao, toh <b>~95% of those intervals</b> true μ ko capture karenge!'),
    ('<b>[Power vs α]</b> Agar α ko 0.05 se ghata kar 0.01 kar diya (same n, σ, μ<sub>1</sub>), toh β aur Power pe kya asar hoga?',
     'Cutoff <b>c right shift</b> hoga → H<sub>0</sub> reject karna harder → <b>β badhega</b> (Type II ↑) aur <b>Power = 1−β ghat jaayega</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 22: 1-PAGE RAPID-REVISION CHEAT SHEET & TOP 12 TRAPS
# ══════════════════════════════════════════════════════════════
newpage()
head('22 | Rapid Revision • 30 Min Before Mock', 'Probability &amp; Statistics — Master Cheat-Sheet &amp; Top 12 Traps')
table(
    ['Topic', 'Must-Remember Formula', 'Instant Trap Check'],
    [
        ['Axioms / Cond', 'P(E<super>c</super>∩F) = P(F)−P(E∩F); P(A∪B) ≤ 1', 'Pairwise indep ⇏ Mutual indep!'],
        ['Bayes / Collider', 'P(H|E) = P(E|H)P(H)/P(E)', 'Obs common effect <b>creates</b> dep!'],
        ['Discrete RVs', 'Bin(np, npq) • Pois(λ, λ) • Geom(1/p, q/p<super>2</super>)', 'Hypergeom has <b>(N−n)/(N−1)</b>!'],
        ['Cont RVs', 'Exp: λe<super>−λx</super> • min Exp = Exp(∑λ<sub>i</sub>)', 'Var(X−Y) = Var(X)+Var(Y)−2Cov!'],
        ['Transform / OS', 'f<sub>Y</sub> = ∑ f<sub>X</sub>/|g′|; F<sub>max</sub>=F<sup>n</sup>; F<sub>min</sub>=1−(1−F)<sup>n</sup>', 'Y=X<super>2</super>: sum <b>BOTH ±√y</b> roots!'],
        ['Inequalities', 'Markov: E[X]/a • Cheb: 1/k<super>2</super>', 'Markov needs <b>X ≥ 0</b>! Loose bound!'],
        ['Cov / Loss', 'ρ = Cov/(σ<sub>X</sub>σ<sub>Y</sub>) ∈ [−1, 1]', 'ρ=0 ⇏ indep! MSE→Mean, MAE→Med!'],
        ['CLT / MSE', 'X̄ ≈ N(μ, σ<super>2</super>/n); MSE = Var + Bias<super>2</super>', 'S<super>2</super> (n−1) unb for σ<super>2</super>; S <b>biased</b> for σ!'],
        ['MLE Classics', 'Bern: x̄ • Exp: 1/x̄ • Norm: (x̄, σ<super>2</super><sub>/n</sub>)', '<b>U(0,θ): θ̂ = X<sub>(n)</sub></b> (derivative≠0!)'],
        ['CI / Power / χ<super>2</super>', 'W = 2z*σ/√n • χ<super>2</super> = ∑(O−E)<super>2</super>/E', 'Half width ⇒ <b>4× n</b>! α↓ ⇒ Power↓!'],
    ],
    [29*mm, 73*mm, 66*mm]
)

story.append(P('Top 12 Last-Minute GATE DA Probability &amp; Statistics Traps', 'H2P'))
bullets([
    '<b>1. Disjoint ≠ Independent:</b> Positive-probability disjoint events are <b>NEVER</b> independent (0 ≠ P(A)P(B)).',
    '<b>2. P(B|A) + P(B|A<super>c</super>) ≠ 1:</b> Same event under different conditions does NOT sum to 1 (only P(B|A)+P(B<super>c</super>|A)=1!).',
    '<b>3. Collider (Explaining Away):</b> Independent causes R, S become <b>dependent</b> once common effect W is observed!',
    '<b>4. Uncorrelated ≠ Independent:</b> X ∈ {−1,0,1}, Y = X<super>2</super> gives ρ = 0 even though Y is a function of X!',
    '<b>5. Variance of Difference:</b> <code>Var(X − Y) = Var(X) + Var(Y) − 2Cov(X, Y)</code> — NEVER subtract Var(Y)!',
    '<b>6. PDF Height &gt; 1:</b> Valid! (e.g. U(0, 0.5) has height 2); only the <b>total area</b> must equal 1.',
    '<b>7. Geometric / NegBin Wording:</b> Always check “#trials” (starts at 1/r) vs “#failures” (starts at 0)!',
    '<b>8. Transformation Y = X<super>2</super>:</b> Always divide by <code>|g′(x)|</code> AND sum over <b>ALL</b> pre-images (±√y)!',
    '<b>9. Markov Inequality Sign:</b> Fails immediately if X can take negative values!',
    '<b>10. Normal MLE Variance &amp; Sample Std Dev:</b> MLE σ̂<super>2</super> divides by <b>n</b> (biased); √S<super>2</super> = S is biased for σ!',
    '<b>11. Uniform(0, θ) MLE:</b> Never set dℓ/dθ = 0; boundary solution gives <b>θ̂ = max(X<sub>i</sub>)</b> (biased by n/(n+1))!',
    '<b>12. CI Meaning &amp; Power:</b> Fixed μ doesn’t have “95% prob”; halving CI width needs <b>4× n</b>; lowering α lowers Power!',
])

box('<b>Source Traceability &amp; SciPy Verification:</b> All existing GO Classes slide figures &amp; 16 annotated-notes Q-boxes preserved verbatim. New Chapters 17–22 + Collider diagram + Y=X<super>2</super>/Order-Stats diagram + Power diagram all verified in Python/NumPy/SciPy (Collider 0.300→0.666→0.320; Hypergeom 0.27428; NegBin 0.13824; U(0,1) E[X<sub>(3)</sub>]=3/4, Var=3/80; Exp(2) E[max]=25/24; MLE X=[2,5,3]; Power n=25→0.804, n=100→0.9996)!', PALE)
newpage()
head('Lecture visuals and references', 'Use sir ke sketches as memory anchors')
add_source('notes/probability/04_Lecture_3C_GATE_PYQs_Tree_Method.pdf', 9, '<b>Course Lecture 3C (GATE PYQs · Tree Method), page 9:</b> Tree method + conditional probability reduction P(C | A, B, Starting Point) = P(C | A, B).', 'tree_method')
add_source('notes/probability/05_Lecture_3D_GATE_PYQs_and_Bayes_Theorem.pdf', 17, '<b>Course Lecture 3D (GATE PYQs &amp; Bayes), page 17:</b> Complement-intersection Venn identity P(B̄ ∩ A) = P(A) − P(B ∩ A) via disjoint partition A = (B ∩ A) ∪ (B<super>c</super> ∩ A).', 'complement_venn')
story.append(P('<b>References:</b> Official GATE 2027 DA syllabus, Section 1; instructor Probability lectures 1–12 and Module 2 joint/conditional distribution lectures. All instructor figures above are cited by lecture title and PDF page.', 'SmallP'))
story.append(P('<link href="https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf" color="#087E8B">Official GATE 2027 DA syllabus PDF</link> • <link href="https://www.statlearning.com/" color="#087E8B">ISLR reference site</link>', 'SmallP'))

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=21*mm, leftMargin=21*mm, topMargin=17*mm, bottomMargin=21*mm,
    title='GATE DA Probability Complete Notes', author='GATE DA Probability Study Notes'
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
print('pages', len(PdfReader(str(OUT)).pages))
