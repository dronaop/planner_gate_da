from pathlib import Path
import re, math
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, KeepTogether
)
from reportlab.graphics.shapes import (
    Drawing, Rect, Line, Polygon, Circle, Ellipse, PolyLine, String
)

BASE = Path('/Users/deepanshusingh/Desktop/misc/gate_da')
OUT = BASE / 'notes/calculus/GATE_DA_Calculus_Complete_Notes.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)

pdfmetrics.registerFont(TTFont('ArialU', '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
pdfmetrics.registerFont(TTFont('ArialUB', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
pdfmetrics.registerFontFamily('ArialU', normal='ArialU', bold='ArialUB', italic='ArialU', boldItalic='ArialUB')

# ── PALETTE (Unified Deep Hinglish Textbook Aesthetic) ──
NAVY = colors.HexColor('#0F2942')
TEAL = colors.HexColor('#0B7285')
BLUE_BG = colors.HexColor('#F0F9FF')
BLUE_BD = colors.HexColor('#0284C7')
AMBER_BG = colors.HexColor('#FFFBEB')
AMBER_BD = colors.HexColor('#D97706')
GREEN_BG = colors.HexColor('#ECFDF5')
GREEN_BD = colors.HexColor('#059669')
RED_BG = colors.HexColor('#FEF2F2')
RED_BD = colors.HexColor('#DC2626')
PURP_BG = colors.HexColor('#F5F3FF')
PURP_BD = colors.HexColor('#6D28D9')
PALE = colors.HexColor('#F1F5F9')
INK = colors.HexColor('#1E293B')
GRAY = colors.HexColor('#475569')
LINE = colors.HexColor('#CBD5E1')

W_CONTENT = 170 * mm

styles = getSampleStyleSheet()
styles.add(ParagraphStyle('TitleCA', fontName='ArialUB', fontSize=22, leading=26, textColor=NAVY, spaceAfter=4))
styles.add(ParagraphStyle('SubCA', fontName='ArialU', fontSize=9.2, leading=12.8, textColor=GRAY, spaceAfter=6))
styles.add(ParagraphStyle('KickerCA', fontName='ArialUB', fontSize=7.7, leading=9.8, textColor=TEAL, spaceAfter=1.6, keepWithNext=True))
styles.add(ParagraphStyle('H1CA', fontName='ArialUB', fontSize=13.5, leading=16.8, textColor=NAVY, spaceAfter=3.6, keepWithNext=True))
styles.add(ParagraphStyle('H2CA', fontName='ArialUB', fontSize=9.5, leading=12.5, textColor=NAVY, spaceBefore=4.2, spaceAfter=1.8, keepWithNext=True))
styles.add(ParagraphStyle('BodyCA', fontName='ArialU', fontSize=8.45, leading=11.7, textColor=INK, spaceAfter=2.1))
styles.add(ParagraphStyle('BulletCA', fontName='ArialU', fontSize=8.3, leading=11.5, textColor=INK, leftIndent=10, firstLineIndent=-7, spaceAfter=1.85))
styles.add(ParagraphStyle('FormulaCA', fontName='ArialU', fontSize=8.6, leading=12.0, textColor=NAVY, backColor=PALE, borderPadding=4.0, spaceBefore=1.8, spaceAfter=2.8))
styles.add(ParagraphStyle('CellCA', fontName='ArialU', fontSize=7.65, leading=10.2, textColor=INK))
styles.add(ParagraphStyle('CellHeadCA', fontName='ArialUB', fontSize=7.65, leading=10.2, textColor=colors.white))

_GLYPH_CACHE = {}
def _has_glyph(font_name, ch):
    if ord(ch) < 32 or ch in ('\n', '\r', '\t'):
        return True
    if font_name not in _GLYPH_CACHE:
        font = pdfmetrics.getFont(font_name)
        _GLYPH_CACHE[font_name] = set(font.face.charToGlyph.keys())
    return ord(ch) in _GLYPH_CACHE[font_name]

def _unwrap_bold_missing(markup):
    if 'ArialUB' not in _GLYPH_CACHE:
        _GLYPH_CACHE['ArialUB'] = set(pdfmetrics.getFont('ArialUB').face.charToGlyph.keys())
    gb = _GLYPH_CACHE['ArialUB']
    def fix_b(m):
        inner = m.group(1)
        out, buf = [], ''
        for ch in inner:
            if ord(ch) < 128 or ord(ch) in gb:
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

def _verify_glyphs(markup, font_name):
    plain = re.sub(r'<[^>]+>', '', markup).replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&').replace('&nbsp;', ' ')
    for ch in plain:
        if not _has_glyph(font_name, ch):
            raise ValueError(f"Missing glyph {repr(ch)} ({hex(ord(ch))}) in {font_name} for: {markup[:120]}")
    for bseg in re.findall(r'<b>(.*?)</b>', markup):
        pb = re.sub(r'<[^>]+>', '', bseg).replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&').replace('&nbsp;', ' ')
        for ch in pb:
            if not _has_glyph('ArialUB', ch):
                raise ValueError(f"Missing glyph {repr(ch)} ({hex(ord(ch))}) inside <b> for: {bseg[:120]}")

def P(s, sty='BodyCA'):
    fn = styles[sty].fontName
    if fn == 'ArialU':
        s = _unwrap_bold_missing(s)
        _verify_glyphs(s, fn)
    elif fn == 'ArialUB':
        if 'ArialUB' not in _GLYPH_CACHE:
            _GLYPH_CACHE['ArialUB'] = set(pdfmetrics.getFont('ArialUB').face.charToGlyph.keys())
        gb = _GLYPH_CACHE['ArialUB']
        s = ''.join(f'<font name="ArialU">{ch}</font>' if (ord(ch) >= 128 and ord(ch) not in gb) else ch for ch in s)
        cleaned = re.sub(r'<font name="ArialU">.*?</font>', '', s)
        _verify_glyphs(cleaned, 'ArialUB')
    return Paragraph(s, styles[sty])

story = []
def head(k, t):
    story.append(Spacer(1, 4.0))
    story.append(P(k.upper(), 'KickerCA'))
    story.append(P(t, 'H1CA'))

def h2(t):
    story.append(P(t, 'H2CA'))

def formula(s):
    story.append(P(s, 'FormulaCA'))

def bullets(items):
    for it in items:
        story.append(P('• ' + it, 'BulletCA'))

def callout(title, body, kind='info'):
    palette = {
        'info': (BLUE_BG, BLUE_BD),
        'trap': (AMBER_BG, AMBER_BD),
        'ex': (GREEN_BG, GREEN_BD),
        'rule': (RED_BG, RED_BD),
    }
    bg, bd = palette[kind]
    t = Table([[P(f'<b>{title}</b><br/>{body}', 'BodyCA')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, bd),
        ('BOX', (0, 0), (-1, -1), 0.5, bd),
        ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 3.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.6),
    ]))
    story.append(KeepTogether([t, Spacer(1, 3.2)]))

def qbox(src_tag, qas):
    lines = [f'<b>REFRESH QUESTIONS ({src_tag}) — Padhne ke baad turant try karo!</b>']
    for i, (q, a) in enumerate(qas, 1):
        lines.append(f'<b>Q{i}.</b> {q}<br/><font color="#475569"><i>→ Ans:</i> {a}</font>')
    t = Table([[P('<br/>'.join(lines), 'CellCA')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PURP_BG),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, PURP_BD),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#8B5CF6')),
        ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 3.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.6),
    ]))
    story.append(KeepTogether([t, Spacer(1, 3.4)]))

def table(headers, rows, widths):
    data = [[P(h, 'CellHeadCA') for h in headers]] + [[P(c, 'CellCA') for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.4, LINE),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4.2), ('RIGHTPADDING', (0, 0), (-1, -1), 4.2),
        ('TOPPADDING', (0, 0), (-1, -1), 2.4), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.4),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
    ]))
    story.append(t)
    story.append(Spacer(1, 3.2))

def footer(c, doc):
    c.saveState()
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(20*mm, 15*mm, A4[0] - 20*mm, 15*mm)
    c.setFont('ArialU', 7.6)
    c.setFillColor(GRAY)
    c.drawString(20*mm, 10.5*mm, 'GATE DA 2027 • Calculus & Optimization — Deep Hinglish Textbook (GO Classes + Toppers’ Notes)')
    c.drawRightString(A4[0] - 20*mm, 10.5*mm, f'Page {doc.page}')
    c.restoreState()

def _arrow(d, x1, y1, x2, y2, color=NAVY, sw=1.1):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=sw))
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 4.5
    p1 = (x2 - L*math.cos(ang - 0.42), y2 - L*math.sin(ang - 0.42))
    p2 = (x2 - L*math.cos(ang + 0.42), y2 - L*math.sin(ang + 0.42))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=color, strokeColor=color))

def diag_contours():
    d = Drawing(480, 82)
    d.add(String(240, 72, 'Level Curves (Contours):  Gradient is PERPENDICULAR to contour  &  Tighter rings = STEEPER slope!', fontName='ArialUB', fontSize=7.4, fillColor=NAVY, textAnchor='middle'))
    cx, cy = 115, 36
    for rx, ry, col in [(68, 28, BLUE_BD), (48, 20, TEAL), (28, 12, GREEN_BD), (11, 5, AMBER_BD)]:
        d.add(Ellipse(cx, cy, rx, ry, fillColor=None, strokeColor=col, strokeWidth=1.0))
    d.add(Circle(cx, cy, 2.2, fillColor=NAVY, strokeColor=NAVY))
    # Point on outer contour (right) + outward gradient arrow (normal to contour)
    _arrow(d, cx+48, cy, cx+74, cy, RED_BD, 1.4)
    d.add(String(cx+80, cy-2, '∇f (ascent)', fontName='ArialU', fontSize=6.8, fillColor=RED_BD))
    _arrow(d, cx+48, cy, cx+24, cy, GREEN_BD, 1.2)
    d.add(String(cx+4, cy-20, 'f(x,y)=k', fontName='ArialU', fontSize=6.4, fillColor=GRAY))
    d.add(String(cx+23, cy+5, '-∇f', fontName='ArialU', fontSize=6.5, fillColor=GREEN_BD))
    # Right side explanatory boxes
    notes = [
        (265, 50, 'θ = 0° (+∇f):  Max increase = +||∇f||', GREEN_BG, GREEN_BD),
        (265, 29, 'θ = 180° (-∇f):  Steepest DESCENT (GD!)', AMBER_BG, AMBER_BD),
        (265, 8, 'θ = 90° (along contour):  Rate = 0!', BLUE_BG, BLUE_BD),
    ]
    for x, y, txt, bg, bd in notes:
        d.add(Rect(x, y, 202, 16, rx=3, ry=3, fillColor=bg, strokeColor=bd, strokeWidth=0.8))
        d.add(String(x+101, y+5, txt, fontName='ArialU', fontSize=6.7, fillColor=NAVY, textAnchor='middle'))
    return d

def diag_convex():
    d = Drawing(480, 76)
    d.add(String(240, 66, 'Convex Function Geometry:  Chord lies ABOVE curve (0th order)  &  Tangent lies BELOW curve (1st order)!', fontName='ArialUB', fontSize=7.3, fillColor=NAVY, textAnchor='middle'))
    # Panel 1: 0th order chord
    d.add(Rect(10, 8, 222, 52, rx=4, ry=4, fillColor=BLUE_BG, strokeColor=BLUE_BD, strokeWidth=0.8))
    pts1 = [34+i*12 for i in range(15)]
    vals1 = [48 - 30*(1 - ((i-7)/7)**2) for i in range(15)]
    coords1 = []
    for x, y in zip(pts1, vals1): coords1 += [x, y]
    d.add(PolyLine(coords1, strokeColor=NAVY, strokeWidth=1.4))
    d.add(Line(pts1[2], vals1[2], pts1[13], vals1[13], strokeColor=RED_BD, strokeWidth=1.2))
    d.add(Circle(pts1[2], vals1[2], 2.5, fillColor=RED_BD, strokeColor=RED_BD))
    d.add(Circle(pts1[13], vals1[13], 2.5, fillColor=RED_BD, strokeColor=RED_BD))
    d.add(String(121, 13, 'f(λx+(1-λ)y) <= λf(x)+(1-λ)f(y)', fontName='ArialU', fontSize=6.6, fillColor=NAVY, textAnchor='middle'))
    # Panel 2: 1st order tangent
    d.add(Rect(248, 8, 222, 52, rx=4, ry=4, fillColor=GREEN_BG, strokeColor=GREEN_BD, strokeWidth=0.8))
    coords2 = []
    for i in range(15):
        coords2 += [272+i*12, 48 - 30*(1 - ((i-7)/7)**2)]
    d.add(PolyLine(coords2, strokeColor=NAVY, strokeWidth=1.4))
    # tangent at bottom (i=7 -> y=18)
    d.add(Line(290, 18, 424, 18, strokeColor=AMBER_BD, strokeWidth=1.2))
    d.add(Circle(356, 18, 2.5, fillColor=AMBER_BD, strokeColor=AMBER_BD))
    d.add(String(359, 10.5, 'f(y) >= f(x) + ∇f(x)^T(y-x)  [global below!]', fontName='ArialU', fontSize=6.5, fillColor=NAVY, textAnchor='middle'))
    return d

def diag_gd_steps():
    d = Drawing(480, 68)
    d.add(String(240, 58, 'Gradient Descent on f(x) = ½ a x² (a = 4, x0 = 10):  x_{t+1} = (1 - a·α) x_t   →   Stable iff  0 < α < 2/a = 0.5!', fontName='ArialUB', fontSize=7.2, fillColor=NAVY, textAnchor='middle'))
    boxes = [
        ('α = 0.1  (< 1/a)', 'factor = +0.60', '10 → 6.0 → 3.6 → 0', 'Monotonic decay', GREEN_BG, GREEN_BD),
        ('α = 0.25 (= 1/a)', 'factor = 0.00', '10 → 0.0 (1 step!)', 'Optimal exact!', BLUE_BG, BLUE_BD),
        ('α = 0.4  (1/a..2/a)', 'factor = -0.60', '10 → -6 → +3.6 → 0', 'Oscillating conv.', AMBER_BG, AMBER_BD),
        ('α = 0.55 (> 2/a)', 'factor = -1.20', '10 → -12 → +14.4 → ∞', 'DIVERGES!', RED_BG, RED_BD),
    ]
    for i, (t, f, tr, res, bg, bd) in enumerate(boxes):
        x = 6 + i*118
        d.add(Rect(x, 6, 112, 46, rx=4, ry=4, fillColor=bg, strokeColor=bd, strokeWidth=0.9))
        d.add(String(x+56, 42, t, fontName='ArialUB', fontSize=6.8, fillColor=NAVY, textAnchor='middle'))
        d.add(String(x+56, 31, f, fontName='ArialU', fontSize=6.4, fillColor=GRAY, textAnchor='middle'))
        d.add(String(x+56, 20, tr, fontName='ArialU', fontSize=6.2, fillColor=INK, textAnchor='middle'))
        d.add(String(x+56, 9, res, fontName='ArialUB', fontSize=6.4, fillColor=NAVY, textAnchor='middle'))
    return d

# ══════════════════════════════════════════════════════════════
# PAGE 1: COVER & ROADMAP
# ══════════════════════════════════════════════════════════════
story.append(Spacer(1, 4))
story.append(P('GATE DA 2027 • DEEP HINGLISH TEXTBOOK EDITION', 'KickerCA'))
story.append(P('Calculus &amp; Optimization: Complete Textbook', 'TitleCA'))
story.append(P('Step-by-step Hinglish textbook: <i>Basic baat → Logic / Why → Trap → SciPy/NumPy-verified Worked Numerical → Golden Rule → Annotated-Notes Refresh Questions</i>. Covering Mod 1 + Mod 2 (16 GO Classes PDFs) + Toppers’ Notes (AIR 6, 19, 49).', 'SubCA'))

callout(
    'NOTE  |  Full Textbook Upgrade — Kya Naya Hai?',
    'Pehle Calculus sirf 8-page summary tha! Ab yeh <b>11 deep chapters + 1-page rapid-revision cheat-sheet + 3 vector diagrams</b> hain: '
    'Squeeze Theorem, Discontinuity types, Higher-order derivative test, Leibniz integral rule, <b>Complete Maclaurin Table</b>, '
    '2D differentiability counterexample (<code>xy/(x²+y²)</code>!), <b>Contour diagram (`∇f ⊥ curve`)</b>, Numerator vs Denominator Matrix Calculus, '
    '<b>2D Hessian worked example (`x³+y³−3xy`)</b>, Operations preserving convexity + Jensen’s inequality, '
    '<b>GD step-size stability diagram (`α &lt; 2/L`)</b>, Lagrange worked + Rayleigh Quotient, KKT active/inactive + <b>ALL 8 annotated-notes Refresh Question boxes!</b>',
    'info'
)

table(
    ['Ch', 'Topic &amp; Core Depth', 'Ch', 'Topic &amp; Core Depth'],
    [
        ['01', 'Limits, Squeeze, L’Hôpital &amp; 7 Forms', '07', 'Unconstrained 2D/nD Hessian (Worked!)'],
        ['02', 'Continuity, Discont. Types, Diff &amp; MVT', '08', 'Convexity, Preserving Ops &amp; Jensen'],
        ['03', '1D Max/Min, Fermat &amp; Higher-Order Test', '09', 'Gradient Descent: α &lt; 2/L Stability!'],
        ['04', 'Integration, Leibniz &amp; Maclaurin Table', '10', 'Lagrange Multipliers &amp; Rayleigh Quotient'],
        ['05', '2D Diff Trap, Contours &amp; Dir. Deriv', '11', 'KKT Conditions &amp; Strong Duality'],
        ['06', 'Matrix Calculus (Num vs Den) &amp; LS Grad', '12', '1-Page Cheat-Sheet &amp; Top 12 Traps'],
    ],
    [10*mm, 75*mm, 10*mm, 75*mm]
)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# CH 01: LIMITS, SQUEEZE, L'HOPITAL & 7 FORMS
# ══════════════════════════════════════════════════════════════
head('01 | Single-Variable Calculus  •  [01–03 Limits PDFs]', 'Limits, Squeeze Theorem, L’Hôpital &amp; All 7 Indeterminate Forms')
bullets([
    '<b>Existence:</b> <code>lim<sub>x→a</sub> f(x)</code> exists iff <b>LHL = RHL</b> and both are <b>finite</b>! <b>7 Indeterminate forms:</b> <code>0/0, ∞/∞, 0·∞, ∞−∞, 0<sup>0</sup>, ∞<sup>0</sup>, 1<sup>∞</sup></code> (note: <code>∞+∞=∞, 0<sup>∞</sup>=0, ∞<sup>∞</sup>=∞</code> are NOT indeterminate!).',
    '<b>Standard Limits:</b> As x→0: <code>sin(x)/x → 1</code>, <code>(e<sup>x</sup>−1)/x → 1</code>, <code>ln(1+x)/x → 1</code>, <code>(a<sup>x</sup>−1)/x → ln a</code>, <code>x ln x → 0 (x→0<sup>+</sup>)</code>. As x→∞: <code>(ln x)<sup>k</sup>/x<sup>ε</sup> → 0</code>, <code>x<sup>k</sup>/e<sup>x</sup> → 0</code>.',
    '<b>Squeeze (Sandwich) Theorem:</b> If <code>g(x) ≤ f(x) ≤ h(x)</code> near <code>a</code> and both <code>g, h → L</code>, then <b><code>f → L</code></b>! Classic: <code>−x<sup>2</sup> ≤ x<sup>2</sup>sin(1/x) ≤ x<sup>2</sup> ⇒ lim<sub>x→0</sub> x<sup>2</sup>sin(1/x) = 0</code>!',
    '<b>L’Hôpital &amp; Negative-∞ Trap:</b> L’Hôpital works <b>ONLY on 0/0 or ∞/∞</b> (diff top &amp; bottom separately, NOT quotient rule!). As <b><code>x → −∞</code></b>, pulling x<sup>2</sup> out of √ gives <b><code>|x| = −x</code></b>! (E.g. <code>(x−2)/√(2x<sup>2</sup>−x+1) → −1/√2</code>!)'
])
formula('1<sup>∞</sup> Shortcut:  lim (1 + f(x))<sup>g(x)</sup> = e<sup>lim g(x)·f(x)</sup>     |     Power forms (0<sup>0</sup>, ∞<sup>0</sup>):  f<sup>g</sup> = e<sup>g·ln f</sup>')
qbox('Annotated Notes • L3 PDF (p.65–66)', [
    ('<b>[L3 p.65]</b> Evaluate lim<sub>x→∞</sub> [(x<sup>2</sup> + 5x + 3) / (x<sup>2</sup> + x + 3)]<sup>x</sup>.',
     '1<sup>∞</sup> form! Write base = 1 + 4x/(x<sup>2</sup>+x+3) ⇒ e<sup>lim x·4x/(x²+x+3)</sup> = <b>e<sup>4</sup> ≈ 54.60</b>!'),
    ('<b>[L3 p.66]</b> Evaluate lim<sub>x→∞</sub> (1 + 1/x)<sup>3x</sup> aur lim<sub>x→0</sub> (1 + x)<sup>1/x</sup>.',
     'First: e<sup>lim 3x·(1/x)</sup> = <b>e<sup>3</sup> ≈ 20.09</b>. Second: standard Euler limit = <b>e</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 02: CONTINUITY, DISCONTINUITIES, DIFF & MVT
# ══════════════════════════════════════════════════════════════
head('02 | Single-Variable Calculus  •  [04 Cont &amp; Diff PDF]', 'Continuity, Discontinuity Types, Differentiability &amp; MVTs')
bullets([
    '<b>Continuity &amp; 3 Discontinuity Types:</b> Continuous at <code>a</code> iff <code>f(a)</code> defined, limit exists, and <code>lim = f(a)</code>. Types: (1) <b>Removable</b> (limit exists, ≠ f(a) or hole); (2) <b>Jump</b> (LHL ≠ RHL, both finite); (3) <b>Infinite/Essential</b> (limit ±∞ or oscillates like <code>sin(1/x)</code>!).',
    '<b>Differentiability:</b> <code>LHD = RHD</code> and finite. <b>Diff ⇒ Cont</b> (converse FALSE: <code>|x|</code> continuous at 0, NOT differentiable!).'
])
table(
    ['Theorem', 'Exact Statement', 'Exam Application / Trick'],
    [
        ['<b>IVT</b>', 'Cont [a,b], d between f(a),f(b) ⇒ ∃c: f(c)=d', 'f(a)f(b)&lt;0 ⇒ odd # roots (≥1); same sign ⇒ even (could be 0!).'],
        ['<b>Rolle’s</b>', 'Cont [a,b], diff (a,b), f(a)=f(b) ⇒ ∃c: f′(c)=0', 'Between any 2 real roots of f, ≥ 1 root of f′!'],
        ['<b>Lagrange MVT</b>', 'Cont [a,b], diff (a,b) ⇒ (f(b)−f(a))/(b−a)=f′(c)', 'f(−3)=7, f′≤2 ⇒ (f(3)−7)/6 ≤ 2 ⇒ <b>f(3) ≤ 19!</b>'],
    ],
    [30*mm, 68*mm, 72*mm]
)
qbox('Annotated Notes • L4 PDF (p.89–99)', [
    ('<b>[L4 p.89–90 T/F]</b> True or False: d/dx [1 / g(x)] = 1 / g(x)<sup>2</sup>.',
     '<b>FALSE!</b> Chain/quotient rule se sahi derivative hai <b>−g′(x) / g(x)<sup>2</sup></b>!'),
    ('<b>[L4 p.92–96 &amp; HW Ex 1.1]</b> (a) f(x) = −x<sup>2</sup> (x≤0), 0 (0&lt;x&lt;1), x−1 (x≥1): diff at 0, 1? (b) f(x) = 5−2x (x&lt;0), x<sup>2</sup>−2x+5 (x≥0): f′(0)?',
     '(a) At 0: LHD=RHD=0 ⇒ <b>diff!</b> At 1: LHD=0, RHD=1 ⇒ <b>NOT diff!</b> (b) LHD=−2, RHD=−2 ⇒ <b>f′(0) = −2!</b>'),
])

# ══════════════════════════════════════════════════════════════
# CH 03: 1D MAXIMA, MINIMA, FERMAT & HIGHER-ORDER TEST
# ══════════════════════════════════════════════════════════════
head('03 | Single-Variable Opt  •  [Maxima / Minima &amp; Inflection]', '3-Way Fermat Trap, Derivative Tests &amp; Higher-Order Rule')
bullets([
    '<b>3-Way Fermat Theorem Trap:</b> (1) “Local extremum ⇒ f′(c)=0” → <b>FALSE!</b> (<code>1−|x|</code> has max at 0, f′(0) DNE!). (2) “f′(c)=0 ⇒ local extremum” → <b>FALSE!</b> (<code>x<sup>3</sup></code> at 0!). (3) “Local extremum AND f′(c) exists ⇒ f′(c)=0” → <b>TRUE!</b>',
    '<b>Closed Interval [a, b]:</b> Check <b>critical points</b> (f′=0 or DNE) <b>AND endpoints f(a), f(b)</b>! (E.g. 2x<sup>2</sup>−2x+6 on [0,2]: min <b>5.5</b> at ½, max <b>10</b> at endpoint 2!)',
    '<b>Higher-Order Derivative Test (when f″(c)=0!):</b> Take FIRST non-zero derivative <code>f<sup>(k)</sup>(c) ≠ 0</code> (with k ≥ 2):<br/>• <b>Odd k</b> ⇒ <b>Inflection / Saddle</b> (neither min nor max!). &nbsp; • <b>Even k &amp; &gt; 0</b> ⇒ <b>Local Min</b> (e.g. +x<sup>4</sup>). &nbsp; • <b>Even k &amp; &lt; 0</b> ⇒ <b>Local Max</b> (e.g. −x<sup>4</sup>)!'
])
qbox('Annotated Notes • Convex/Opt L8 (p.74–75) &amp; Taylor L1 (p.54)', [
    ('<b>[L8 p.74–75 MCQ]</b> Differentiable f: R→R locally maximized at x*. Which MUST hold? (A) f′&gt;0 (B) f″&lt;0 (C) f′&lt;0 (D) None.',
     '<b>D: None!</b> f′(x*)=0 zaroori hai; f″(x*) sirf ≤ 0 guaranteed hai (e.g. −x<sup>4</sup> at 0 has f″=0!).'),
    ('<b>[Taylor L1 p.54 — Harvard]</b> T<sub>3</sub>(x) = 2 − (3/8)(x+2)<sup>2</sup> − (1/12)(x+2)<sup>3</sup> around x = −2. Min, max, or neither?',
     'f′(−2) = <b>0</b>! f″(−2)/2! = −3/8 ⇒ f″(−2) = −3/4 &lt; 0 ⇒ <b>Local MAX!</b>'),
])

# ══════════════════════════════════════════════════════════════
# CH 04: INTEGRATION, LEIBNIZ RULE & MACLAURIN TABLE
# ══════════════════════════════════════════════════════════════
head('04 | Integration &amp; Series  •  [05–06 Integration &amp; Taylor PDFs]', 'King’s Rule, Leibniz Integral Rule &amp; Complete Maclaurin Table')
formula('King’s Rule: ∫<sub>a</sub><sup>b</sup> f(x)dx = ∫<sub>a</sub><sup>b</sup> f(a+b−x)dx   |   Leibniz: d/dx ∫<sub>u(x)</sub><sup>v(x)</sup> f(t)dt = f(v(x))v′(x) − f(u(x))u′(x)')
table(
    ['Function', 'Maclaurin Series (around x = 0)', 'Limit-by-Series Superpower'],
    [
        ['e<sup>x</sup>', '1 + x + x<sup>2</sup>/2! + x<sup>3</sup>/3! + …', '(e<sup>x</sup> − 1 − x)/x<sup>2</sup> → <b>1/2</b>!'],
        ['sin x', 'x − x<sup>3</sup>/3! + x<sup>5</sup>/5! − … (odd!)', '(sin x − x)/x<sup>3</sup> → <b>−1/6</b>!'],
        ['cos x', '1 − x<sup>2</sup>/2! + x<sup>4</sup>/4! − … (even!)', '(1 − cos x)/x<sup>2</sup> → <b>1/2</b>!'],
        ['ln(1 + x)', 'x − x<sup>2</sup>/2 + x<sup>3</sup>/3 − … (|x|≤1, x≠−1)', '(ln(1+x) − x)/x<sup>2</sup> → <b>−1/2</b>!'],
        ['1/(1 − x) / (1+x)<sup>α</sup>', '1 + x + x<sup>2</sup> + … / 1 + αx + α(α−1)x<sup>2</sup>/2! + …', 'Instant binomial approx!'],
    ],
    [32*mm, 78*mm, 60*mm]
)
qbox('Annotated Notes • L6 Integration PYQs (p.82–93)', [
    ('<b>[GATE CSE 2015 p.88]</b> Evaluate ∫<sub>1/π</sub><sup>2/π</sup> [cos(1/x) / x<sup>2</sup>] dx.',
     'u = 1/x, du = −dx/x<sup>2</sup> ⇒ ∫<sub>π/2</sub><sup>π</sup> cos(u) du = sin(π) − sin(π/2) = <b>−1</b>!'),
    ('<b>[GATE CSE 2014 p.92 &amp; p.93]</b> (a) ∫<sub>0</sub><sup>π</sup> x<sup>2</sup> cos(x) dx. &nbsp; (b) If ∫<sub>0</sub><sup>2π</sup> |x sin x| dx = kπ, find k.',
     '(a) Tabular by-parts ⇒ <b>−2π ≈ −6.283</b>! (b) Split at π: π + 3π = 4π ⇒ <b>k = 4</b>!'),
    ('<b>[GATE CSE 2018 p.89, IT 2005 p.90 &amp; HW p.82]</b> (a) ∫<sub>0</sub><sup>π/4</sup> x cos(x<sup>2</sup>) dx. (b) ∫<sub>0</sub><sup>2π</sup> (x−π)<sup>2</sup> sin x dx. (c) ∫<sub>0</sub><sup>π/2</sup> sin<sup>3</sup>x cos<sup>2</sup>x dx.',
     '(a) ½ sin(π<sup>2</sup>/16) ≈ <b>0.289</b>! (b) King’s rule flips sign ⇒ <b>0</b>! (c) <b>2/15 ≈ 0.133</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 05: MULTIVARIATE, 2D DIFF TRAP, CONTOURS & GRADIENT
# ══════════════════════════════════════════════════════════════
head('05 | Multivariate Calculus  •  [07–09 Mod 2 PDFs]', 'Partial Derivatives, 2D Diff Trap, Contours &amp; Directional Derivative')
story.append(diag_contours())
story.append(Spacer(1, 2))
bullets([
    '<b>Directional Derivative:</b> <code>D<sub>u</sub>f = ∇f · u</code> — <b>MUST normalize u so ‖u‖ = 1!</b> Tangent plane at (a,b): <code>z = f(a,b) + f<sub>x</sub>(x−a) + f<sub>y</sub>(y−b)</code>. <b>Schwarz/Clairaut:</b> if mixed partials continuous, <code>f<sub>xy</sub> = f<sub>yx</sub></code>.',
    '<b>FATAL 2D Trap (Partials Exist ⇏ Diff / Continuous!):</b> <code>f(x,y) = xy/(x<sup>2</sup>+y<sup>2</sup>)</code> (0 at origin): <code>f<sub>x</sub>(0,0) = f<sub>y</sub>(0,0) = 0</code> (both exist!), yet along <code>y = x</code> limit is <b>½ ≠ 0</b> ⇒ <b>NOT even continuous!</b> (Total diff requires <i>continuous</i> partials!) Chain rule: sum products along all dependency-tree paths.'
])
qbox('Annotated Notes • Mod 2 L3 Gradient PDF (p.55, p.66)', [
    ('<b>[L3 p.55]</b> f(x, y) = x<sup>2</sup> − y<sup>2</sup>. Find directional derivative at (3, 2) in direction v = (2, 1).',
     '∇f(3,2) = (6, −4). Normalize: u = (2/√5, 1/√5) ⇒ D<sub>u</sub>f = (12 − 4)/√5 = <b>8/√5 ≈ 3.578</b>!'),
    ('<b>[L3 p.66 — CU Boulder Exam]</b> f(x, y) = x<sup>3</sup> − xy + 3. Find D<sub>v</sub>f at (0, 1) along v = (3/5, 4/5).',
     '‖v‖=1! ∇f=(3x<sup>2</sup>−y, −x) ⇒ ∇f(0,1)=(−1, 0) ⇒ D<sub>v</sub>f = <b>−3/5</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 06: MATRIX CALCULUS (NUMERATOR VS DENOMINATOR)
# ══════════════════════════════════════════════════════════════
head('06 | Matrix Calculus  •  [10 Mod 2 L5 PDF]', 'Numerator vs Denominator Layout &amp; Least-Squares Gradient')
story.append(P('<b>Layout Clarity (Zero Confusion!):</b> For scalar <code>y</code> and column <code>x ∈ R<sup>n</sup></code>: <b>Numerator layout</b> <code>∂y/∂x</code> is a <b>1×n row</b>; <b>Denominator layout (Gradient ∇<sub>x</sub>y)</b> is an <b>n×1 column</b> (just the transpose!). Always check shapes!'))
table(
    ['Expression (y)', 'Numerator ∂y/∂x (1×n or m×n)', 'Gradient ∇<sub>x</sub>y (n×1)'],
    [
        ['b<sup>T</sup>x  or  x<sup>T</sup>b', 'b<sup>T</sup>', 'b'],
        ['x<sup>T</sup>x', '2x<sup>T</sup>', '2x'],
        ['Ax  /  y<sup>T</sup>Ax', 'A  /  ∂<sub>x</sub>=y<sup>T</sup>A, ∂<sub>y</sub>=x<sup>T</sup>A<sup>T</sup>', '—  /  ∇<sub>x</sub>=A<sup>T</sup>y, ∇<sub>y</sub>=Ax'],
        ['x<sup>T</sup>Ax (general / sym)', 'x<sup>T</sup>(A + A<sup>T</sup>)  /  <b>2x<sup>T</sup>A</b>', '(A + A<sup>T</sup>)x  /  <b>2Ax</b>'],
        ['Tr(AX)  /  log det(X)', 'A<sup>T</sup>  /  X<sup>−1</sup> (X PD, denom: X<sup>−T</sup>)', '—'],
        ['<b>‖Ax − b‖<sup>2</sup></b>', '2(Ax − b)<sup>T</sup>A', '<b>2A<sup>T</sup>(Ax − b)</b> (=0 ⇒ A<sup>T</sup>Ax=A<sup>T</sup>b!)'],
    ],
    [42*mm, 68*mm, 60*mm]
)
qbox('Annotated Notes • Mod 2 L5 Matrix Calculus PDF (p.34, 39, 43)', [
    ('<b>[L5 p.34 Jacobian]</b> y<sub>1</sub> = x<sub>1</sub><sup>2</sup> − x<sub>2</sub>, y<sub>2</sub> = x<sub>3</sub><sup>2</sup> + 3x<sub>2</sub>. Write Jacobian ∂y/∂x (2×3).',
     '<b>[[2x<sub>1</sub>, −1, 0], [0, 3, 2x<sub>3</sub>]]</b>!'),
    ('<b>[L5 p.39 MSQ &amp; p.43]</b> (a) For α = y<sup>T</sup>Ax, find ∂α/∂x and ∂α/∂y. (b) For f(w) = (y − w<sup>T</sup>x)<sup>2</sup>, find ∂f/∂w (num layout).',
     '(a) <b>y<sup>T</sup>A</b> and <b>x<sup>T</sup>A<sup>T</sup></b> (A &amp; B!). (b) <b>−2yx<sup>T</sup> + 2(w<sup>T</sup>x)x<sup>T</sup></b> (option D)!'),
])

# ══════════════════════════════════════════════════════════════
# CH 07: UNCONSTRAINED 2D/nD OPTIMIZATION & HESSIAN
# ══════════════════════════════════════════════════════════════
head('07 | Optimization  •  [12 Mod 2 L7 PDF]', 'Stationary Points, 2×2 &amp; n×n Hessian Test (Worked Example!)')
bullets([
    '<b>1st Order Necessary:</b> <code>∇f(x*) = 0</code> (stationary point). <b>2nd Order Sufficient (Hessian H):</b> <b>H PD</b> (all λ&gt;0, all leading minors &gt;0) ⇒ <b>strict local min</b>; <b>H ND</b> (λ&lt;0, alternating minors −,+,−) ⇒ <b>strict local max</b>; <b>H Indefinite</b> (both + and − λ) ⇒ <b>Saddle point</b>! (2×2 shortcut: <code>D = f<sub>xx</sub>f<sub>yy</sub> − f<sub>xy</sub><sup>2</sup></code>: D&gt;0, f<sub>xx</sub>&gt;0 ⇒ min; D&gt;0, f<sub>xx</sub>&lt;0 ⇒ max; <b>D&lt;0 ⇒ Saddle</b>; D=0 ⇒ inconclusive!)'
])
callout(
    '✓ Worked 2D Hessian Classification (NumPy Verified!)',
    'Find &amp; classify ALL stationary points of <b>f(x, y) = x<sup>3</sup> + y<sup>3</sup> − 3xy</b>.<br/>'
    '• ∇f = (3x<sup>2</sup>−3y, 3y<sup>2</sup>−3x) = (0,0) ⇒ y=x<sup>2</sup> ⇒ x<sup>4</sup>−x=0 ⇒ <b>(0, 0)</b> and <b>(1, 1)</b>! Hessian H = [[6x, −3], [−3, 6y]].<br/>'
    '• At <b>(0, 0):</b> H = [[0,−3],[−3,0]], det H = <b>−9 &lt; 0</b> (λ = ±3) ⇒ <b>Saddle Point</b> (f = 0)!<br/>'
    '• At <b>(1, 1):</b> H = [[6,−3],[−3,6]], f<sub>xx</sub>=6&gt;0, det H = <b>+27 &gt; 0</b> (λ = 3, 9) ⇒ <b>Strict Local Min = −1!</b>',
    'ex'
)

# ══════════════════════════════════════════════════════════════
# CH 08: CONVEXITY, PRESERVING OPS & JENSEN
# ══════════════════════════════════════════════════════════════
head('08 | Convexity  •  [13 Mod 2 L8 PDF]', '3 Equivalent Definitions, Preserving Ops &amp; Jensen’s Inequality')
story.append(diag_convex())
story.append(Spacer(1, 2))
bullets([
    '<b>3 Conditions:</b> (0th) Chord above curve. (1st) Tangent globally below curve. (2nd) <b>H(x) ≽ 0 (PSD)</b> everywhere! Golden theorem: for convex f, <b>every local min = global min!</b> (Strictly convex ⇒ <i>unique</i> global min!)',
    '<b>Operations Preserving Convexity:</b> (1) Non-negative weighted sum <code>∑ w<sub>i</sub>f<sub>i</sub></code> (w<sub>i</sub> ≥ 0). (2) Pointwise max <code>max(f<sub>1</sub>, f<sub>2</sub>)</code>. (3) Affine composition <code>f(Ax + b)</code>. (4) Least squares <code>½‖Ax−b‖<sup>2</sup></code> (Hessian <code>A<sup>T</sup>A ≽ 0</code> ALWAYS!). <b>Jensen’s Inequality:</b> for convex f, <b><code>E[f(X)] ≥ f(E[X])</code></b> (e.g. E[X<sup>2</sup>] ≥ (E[X])<sup>2</sup>!).'
])
qbox('Annotated Notes • Mod 2 L8 Convexity PDF (p.68–78)', [
    ('<b>[L8 p.68–69 Hessian Check]</b> Is f(x, y, z) = x<sup>4</sup> + 2x<sup>2</sup> + 3y<sup>2</sup> − 6xz + 6z<sup>2</sup> convex?',
     'Minors: D<sub>1</sub> = 12x<sup>2</sup>+4 &gt; 0, D<sub>2</sub> = 6(12x<sup>2</sup>+4) &gt; 0, D<sub>3</sub> = 6(144x<sup>2</sup>+12) &gt; 0 ∀ x ⇒ <b>Strictly Convex!</b>'),
    ('<b>[L8 p.76–78 T/F]</b> (a) Product f(x)·g(x) of two convex fns is convex. (b) c·f(x) is convex for all c ∈ R.',
     '(a) <b>FALSE!</b> (e.g. f=x(x−1), g=x−2). (b) <b>FALSE!</b> Only guaranteed for <b>c ≥ 0</b> (c &lt; 0 makes it concave!).'),
])

# ══════════════════════════════════════════════════════════════
# CH 09: GRADIENT DESCENT & STEP-SIZE STABILITY
# ══════════════════════════════════════════════════════════════
head('09 | Optimization Algorithms  •  [14 Mod 2 L9 PDF]', 'Gradient Descent: Exact Stability Condition α &lt; 2/L')
story.append(diag_gd_steps())
story.append(Spacer(1, 2))
bullets([
    '<b>Update Rule:</b> <code>x<sup>(t+1)</sup> = x<sup>(t)</sup> − α · ∇f(x<sup>(t)</sup>)</code> (moves opposite to +∇f = steepest descent!). For L-smooth convex f (max Hessian eigenvalue ≤ L), guaranteed convergence requires <b><code>0 &lt; α &lt; 2/L</code></b> (safe practical pick: <b><code>α = 1/L</code></b>!).'
])

# ══════════════════════════════════════════════════════════════
# CH 10 & 11: LAGRANGE MULTIPLIERS, RAYLEIGH & KKT
# ══════════════════════════════════════════════════════════════
head('10 | Constrained Opt (Equality)  •  [15 Mod 2 L10 PDF]', 'Lagrange Multipliers (∇f = λ∇g) &amp; Rayleigh Quotient Proof')
bullets([
    '<b>Equality Constraint (min/max f(x) s.t. g(x) = c):</b> <code>L(x, λ) = f(x) − λ(g(x) − c)</code>. Solve <code>∇<sub>x</sub>L = 0 ⇒ <b>∇f = λ∇g</b></code> (gradients are parallel!) + <code>g(x) = c</code>. <b>Worked:</b> min x<sup>2</sup>+y<sup>2</sup> s.t. x+y=4 ⇒ 2x=λ, 2y=λ ⇒ x=y=<b>2</b>, λ=4, <b>f* = 8!</b>',
    '<b>Rayleigh Quotient (max x<sup>T</sup>Ax s.t. x<sup>T</sup>x = 1, sym A):</b> ∇<sub>x</sub>L = 2Ax−2λx = 0 ⇒ <b>Ax = λx</b> ⇒ objective x<sup>T</sup>Ax = λ ⇒ <b>max = λ<sub>max</sub>, min = λ<sub>min</sub>!</b>'
])

head('11 | Constrained Opt (Inequality)  •  [16 Mod 2 L11 PDF]', 'KKT Conditions, Complementary Slackness &amp; Strong Duality')
formula('min f(x)  s.t.  g<sub>i</sub>(x) ≤ 0,  h<sub>j</sub>(x) = 0     →     L(x, μ, λ) = f(x) + ∑ μ<sub>i</sub>g<sub>i</sub>(x) + ∑ λ<sub>j</sub>h<sub>j</sub>(x)')
bullets([
    '<b>4 KKT Conditions:</b> (1) <b>Stationarity:</b> ∇f + ∑μ<sub>i</sub>∇g<sub>i</sub> + ∑λ<sub>j</sub>∇h<sub>j</sub> = 0. (2) <b>Primal Feasibility:</b> g<sub>i</sub> ≤ 0, h<sub>j</sub> = 0. (3) <b>Dual Feasibility:</b> <b>μ<sub>i</sub> ≥ 0</b> (min problem!). (4) <b>Complementary Slackness:</b> <b>μ<sub>i</sub>·g<sub>i</sub>(x*) = 0</b> ⇒ either constraint <i>active</i> (g<sub>i</sub>=0, μ<sub>i</sub>≥0) OR <i>inactive</i> (g<sub>i</sub>&lt;0, forcing μ<sub>i</sub>=0!).',
    '<b>Sufficiency:</b> Convex f &amp; convex g<sub>i</sub> &amp; affine h<sub>j</sub> (+ Slater’s strict feasibility) ⇒ KKT is <b>necessary &amp; sufficient for global optimum!</b>'
])
qbox('Annotated Notes • Mod 2 L11 KKT / Duality PDF (p.84–85)', [
    ('<b>[L11 p.84–85 — IITM Duality]</b> Minimize f(x) = 0.4(x<sub>1</sub><sup>2</sup> + x<sub>2</sub><sup>2</sup>) s.t. g(x) = 2 − x<sub>1</sub> − x<sub>2</sub> ≤ 0. Find x*, λ*, f*!',
     'L = 0.4(x<sub>1</sub><sup>2</sup>+x<sub>2</sub><sup>2</sup>) + λ(2−x<sub>1</sub>−x<sub>2</sub>) ⇒ x<sub>1</sub>=x<sub>2</sub>=5λ/4. Dual q(λ) = −(5/4)λ<sup>2</sup> + 2λ ⇒ dq/dλ = 0 ⇒ <b>λ* = 0.8</b>, <b>x* = (1, 1)</b>, <b>f* = q(λ*) = 0.8</b>!'),
    ('<b>[L11 p.78–80 Saddle Point]</b> Why is min<sub>x</sub> f(x) s.t. g(x) ≤ 0 equal to min<sub>x</sub> max<sub>λ≥0</sub> L(x, λ)?',
     'Feasible (g≤0): max sets λ=0 ⇒ returns <b>f(x)</b>! Infeasible (g&gt;0): λ→∞ gives <b>+∞</b> — avoided by min<sub>x</sub>!'),
])
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# CH 12: 1-PAGE RAPID-REVISION CHEAT SHEET
# ══════════════════════════════════════════════════════════════
head('12 | Rapid Revision  •  30 Min Before Mock', 'Calculus &amp; Optimization — Master Cheat-Sheet &amp; Top 12 Traps')
table(
    ['Topic', 'Must-Remember Formula', 'Instant Trap Check'],
    [
        ['Limits', '1<sup>∞</sup>: e<sup>lim g·f</sup>; Squeeze g≤f≤h', 'x→−∞ ⇒ √x<sup>2</sup> = <b>−x</b>! L’Hôpital = 0/0, ∞/∞ ONLY!'],
        ['Cont / MVT', 'Diff ⇒ Cont; MVT: (f(b)−f(a))/(b−a)=f′(c)', '|x| cont not diff! Jump vs Removable vs Essential!'],
        ['1D Extrema', 'First non-zero f<sup>(k)</sup>(c): even=ext, odd=infl', '1−|x| max w/ f′ DNE! x<sup>3</sup> f′=0 no extremum!'],
        ['Int / Taylor', 'King: ∫f(a+b−x); Leibniz d/dx ∫f dt', 'Maclaurin beats 3× L’Hôpital!'],
        ['Multivariate', 'D<sub>u</sub>f = ∇f·u (‖u‖=1); ∇f ⊥ contour', 'Partials exist ⇏ continuous (<code>xy/(x²+y²)</code>)!'],
        ['Matrix Calc', '∇<sub>x</sub>‖Ax−b‖<sup>2</sup> = 2A<sup>T</sup>(Ax−b)', 'Numerator (1×n row) vs Gradient (n×1 col)!'],
        ['Hessian / Opt', '2×2 D = f<sub>xx</sub>f<sub>yy</sub>−f<sub>xy</sub><sup>2</sup>; PD=min, ND=max', 'D &lt; 0 ⇒ Saddle; D = 0 ⇒ inconclusive!'],
        ['Convexity', 'H ≽ 0; E[f(X)] ≥ f(E[X]) (Jensen)', 'f·g NOT convex! c·f needs c ≥ 0!'],
        ['Grad Descent', 'x ← x − α∇f; stable iff 0 &lt; α &lt; 2/L', '1/L &lt; α &lt; 2/L oscillates; α &gt; 2/L diverges!'],
        ['Lagrange / KKT', '∇f = λ∇g; μ ≥ 0 &amp; μ·g(x*) = 0', 'Rayleigh max = λ<sub>max</sub>! Inactive g&lt;0 ⇒ μ=0!'],
    ],
    [28*mm, 73*mm, 69*mm]
)

h2('Top 12 Last-Minute GATE Calculus &amp; Opt Traps')
bullets([
    '<b>1.</b> Factoring x<sup>2</sup> from √ as <b>x → −∞</b> yields <b><code>|x| = −x</code></b> (not +x!) — classic sign trap!',
    '<b>2.</b> <b>L’Hôpital</b> differentiates top &amp; bottom separately — NEVER apply quotient rule, NEVER on 0·∞ directly!',
    '<b>3.</b> <b>Fermat T/F:</b> “f has local max ⇒ f′(c)=0” is <b>FALSE</b> unless f′(c) EXISTS (check cusps &amp; endpoints!).',
    '<b>4.</b> <b>“f″(x*) &lt; 0 at local max”</b> is <b>FALSE</b> — only <code>f″(x*) ≤ 0</code> (e.g. −x<sup>4</sup> at 0)!',
    '<b>5.</b> <b>Directional derivative:</b> ALWAYS divide direction vector v by ‖v‖ first!',
    '<b>6.</b> <b>Partials exist at (0,0)</b> does NOT guarantee continuity or differentiability (`xy/(x²+y²)`!).',
    '<b>7.</b> <b>Gradient ∇<sub>x</sub>(x<sup>T</sup>Ax) = (A + A<sup>T</sup>)x</b> — becomes <code>2Ax</code> ONLY when A is symmetric!',
    '<b>8.</b> <b>Product of two convex functions</b> is NOT necessarily convex; negative scaling makes it concave!',
    '<b>9.</b> <b>Gradient Descent on ½ax<sup>2</sup>:</b> exact 1-step at <code>α = 1/a</code>; diverges for <code>α &gt; 2/a</code>!',
    '<b>10.</b> <b>Rayleigh Quotient:</b> max <code>x<sup>T</sup>Ax</code> on unit sphere ‖x‖=1 is <b>λ<sub>max</sub></b> (symmetric A)!',
    '<b>11.</b> <b>KKT dual feasibility:</b> <code>μ ≥ 0</code> for minimization with <code>L = f + μg</code> (g ≤ 0)!',
    '<b>12.</b> <b>Strong Duality (IITM L11):</b> Convex + Slater’s ⇒ KKT gives exact global optimum (`f* = q(λ*) = 0.8`)!',
])

callout(
    'Source Traceability &amp; Verification',
    'Deep Hinglish textbook built from GO Classes <b>notes/calculus/</b> (16 PDFs: Mod 1 L1–L6, Mod 2 L1–L11) + Toppers’ Notes (AIR 6, 19, 49). Limits (e<sup>4</sup>, e<sup>3</sup>), GATE 2014/15/18/IT 2005 integrals, 3×3 Hessian minors, 2D Hessian (`x³+y³−3xy`), GD step-size table, and IITM KKT dual (`λ*=f*=0.8`) all verified in Python/SciPy/NumPy!',
    'info'
)

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=15*mm, bottomMargin=19*mm,
    title='GATE DA Calculus & Optimization — Deep Hinglish Textbook', author='GATE DA Study Notes'
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print('BUILT OK ->', OUT, '| bytes:', OUT.stat().st_size)
