from pathlib import Path
import re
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
    Drawing, Rect, Line, Polygon, Circle, Ellipse, String
)

BASE = Path('/Users/deepanshusingh/Desktop/misc/gate_da')
OUT = BASE / 'notes/linear_algebra/GATE_DA_Linear_Algebra_Complete_Notes.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)

pdfmetrics.registerFont(TTFont('ArialU', '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
pdfmetrics.registerFont(TTFont('ArialUB', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
pdfmetrics.registerFontFamily('ArialU', normal='ArialU', bold='ArialUB', italic='ArialU', boldItalic='ArialUB')

# ── PALETTE ──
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
PALE = colors.HexColor('#F1F5F9')
INK = colors.HexColor('#1E293B')
GRAY = colors.HexColor('#475569')
LINE = colors.HexColor('#CBD5E1')

W_CONTENT = 170 * mm

styles = getSampleStyleSheet()
styles.add(ParagraphStyle('TitleLA', fontName='ArialUB', fontSize=23, leading=27, textColor=NAVY, spaceAfter=4))
styles.add(ParagraphStyle('SubLA', fontName='ArialU', fontSize=9.6, leading=13.5, textColor=GRAY, spaceAfter=8))
styles.add(ParagraphStyle('KickerLA', fontName='ArialUB', fontSize=8.0, leading=10.5, textColor=TEAL, spaceAfter=2, keepWithNext=True))
styles.add(ParagraphStyle('H1LA', fontName='ArialUB', fontSize=14.2, leading=18, textColor=NAVY, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle('H2LA', fontName='ArialUB', fontSize=10.2, leading=13.6, textColor=NAVY, spaceBefore=6, spaceAfter=2.5, keepWithNext=True))
styles.add(ParagraphStyle('BodyLA', fontName='ArialU', fontSize=8.9, leading=12.8, textColor=INK, spaceAfter=3.2))
styles.add(ParagraphStyle('BulletLA', fontName='ArialU', fontSize=8.7, leading=12.4, textColor=INK, leftIndent=10, firstLineIndent=-7, spaceAfter=2.6))
styles.add(ParagraphStyle('SmallLA', fontName='ArialU', fontSize=7.8, leading=10.6, textColor=GRAY, spaceAfter=2))
styles.add(ParagraphStyle('FormulaLA', fontName='ArialU', fontSize=9.1, leading=13.0, textColor=NAVY, backColor=PALE, borderPadding=5, spaceBefore=2.5, spaceAfter=4))
styles.add(ParagraphStyle('CellLA', fontName='ArialU', fontSize=8.0, leading=10.9, textColor=INK))
styles.add(ParagraphStyle('CellHeadLA', fontName='ArialUB', fontSize=8.0, leading=10.9, textColor=colors.white))

_GLYPH_CACHE = {}
def _has_glyph(font_name, ch):
    if ord(ch) < 32 or ch in ('\n', '\r', '\t'):
        return True
    if font_name not in _GLYPH_CACHE:
        font = pdfmetrics.getFont(font_name)
        _GLYPH_CACHE[font_name] = set(font.face.charToGlyph.keys())
    return ord(ch) in _GLYPH_CACHE[font_name]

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

def _unwrap_missing_bold(markup):
    # Ensure glyphs missing from ArialUB render crisply using ArialU instead of failing or tofu-boxing
    if 'ArialUB' not in _GLYPH_CACHE:
        _GLYPH_CACHE['ArialUB'] = set(pdfmetrics.getFont('ArialUB').face.charToGlyph.keys())
    gb = _GLYPH_CACHE['ArialUB']
    def fix_b(m):
        inner = m.group(1)
        out = []
        buf = ''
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
    return re.sub(r'<b>(.*?)</b>', fix_b, markup, flags=re.DOTALL)

def P(s, sty='BodyLA'):
    if styles[sty].fontName == 'ArialUB':
        if 'ArialUB' not in _GLYPH_CACHE:
            _GLYPH_CACHE['ArialUB'] = set(pdfmetrics.getFont('ArialUB').face.charToGlyph.keys())
        gb = _GLYPH_CACHE['ArialUB']
        s = ''.join(f'<font name="ArialU">{ch}</font>' if (ord(ch) >= 128 and ord(ch) not in gb) else ch for ch in s)
        # verify without bold-font tags that switched to ArialU
        cleaned = re.sub(r'<font name="ArialU">.*?</font>', '', s)
        _verify_glyphs(cleaned, 'ArialUB')
        return Paragraph(s, styles[sty])
    s = _unwrap_missing_bold(s)
    _verify_glyphs(s, styles[sty].fontName)
    return Paragraph(s, styles[sty])

story = []

def head(k, t):
    story.append(Spacer(1, 7))
    story.append(P(k.upper(), 'KickerLA'))
    story.append(P(t, 'H1LA'))

def h2(t):
    story.append(P(t, 'H2LA'))

def formula(s):
    story.append(P(s, 'FormulaLA'))

def callout(title, body, kind='info'):
    palette = {
        'info': (BLUE_BG, BLUE_BD),
        'trap': (AMBER_BG, AMBER_BD),
        'ex': (GREEN_BG, GREEN_BD),
        'fix': (RED_BG, RED_BD),
        'q': (colors.HexColor('#F5F3FF'), colors.HexColor('#6D28D9')),
    }
    bg, bd = palette[kind]
    txt = f'<b>{title}</b><br/>{body}'
    t = Table([[P(txt, 'BodyLA')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, bd),
        ('BOX', (0, 0), (-1, -1), 0.5, bd),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(KeepTogether([t, Spacer(1, 4)]))

def table(headers, rows, widths, col_align=None):
    data = [[P(h, 'CellHeadLA') for h in headers]] + [[P(c, 'CellLA') for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    cmds = [
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.4, LINE),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 3.6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
    ]
    t.setStyle(TableStyle(cmds))
    story.append(t)
    story.append(Spacer(1, 4.5))

def qbox(src_tag, qas):
    lines = [f'<b>REFRESH QUESTIONS ({src_tag}) — Padhne ke baad turant try karo!</b>']
    for i, (q, a) in enumerate(qas, 1):
        lines.append(f'<b>Q{i}.</b> {q}<br/><font color="#475569"><i>→ Ans:</i> {a}</font>')
    body = '<br/>'.join(lines)
    t = Table([[P(body, 'CellLA')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F3FF')),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, colors.HexColor('#6D28D9')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#8B5CF6')),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
    ]))
    story.append(KeepTogether([t, Spacer(1, 5)]))

def bullets(items):
    for it in items:
        story.append(P('• ' + it, 'BulletLA'))

def footer(c, doc):
    c.saveState()
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(20*mm, 15*mm, A4[0] - 20*mm, 15*mm)
    c.setFont('ArialU', 7.6)
    c.setFillColor(GRAY)
    c.drawString(20*mm, 10.5*mm, 'GATE DA 2027 • Linear Algebra Complete Hinglish Notes (68 GO Classes YouTube Transcripts + Toppers’ Notes)')
    c.drawRightString(A4[0] - 20*mm, 10.5*mm, f'Page {doc.page}')
    c.restoreState()

# ── VECTOR DIAGRAMS ──
def _arrow(d, x1, y1, x2, y2, color=NAVY, sw=1.2):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=sw))
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 5.5
    p1 = (x2 - L*math.cos(ang - 0.42), y2 - L*math.sin(ang - 0.42))
    p2 = (x2 - L*math.cos(ang + 0.42), y2 - L*math.sin(ang + 0.42))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=color, strokeColor=color))

def _box_node(d, x, y, w, h, title, sub='', bg=BLUE_BG, bd=TEAL, tc=NAVY):
    d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=bg, strokeColor=bd, strokeWidth=1.0))
    if sub:
        d.add(String(x + w/2, y + h*0.60, title, fontName='ArialUB', fontSize=8.0, fillColor=tc, textAnchor='middle'))
        d.add(String(x + w/2, y + h*0.26, sub, fontName='ArialU', fontSize=7.0, fillColor=GRAY, textAnchor='middle'))
    else:
        d.add(String(x + w/2, y + h*0.40, title, fontName='ArialUB', fontSize=8.0, fillColor=tc, textAnchor='middle'))

def diag_axb_flowchart():
    d = Drawing(480, 118)
    _box_node(d, 8, 42, 128, 40, '1. Is b in Col(A)?', 'b = LC of cols of A?', BLUE_BG, BLUE_BD)
    _arrow(d, 136, 70, 185, 86, colors.HexColor('#DC2626'))
    d.add(String(157, 84, 'NO', fontName='ArialUB', fontSize=7.2, fillColor=RED_BD))
    _box_node(d, 188, 68, 120, 36, 'NO SOLUTION', 'Rank(A) < Rank([A|b])', RED_BG, RED_BD, RED_BD)

    _arrow(d, 136, 54, 185, 36, GREEN_BD)
    d.add(String(156, 36, 'YES', fontName='ArialUB', fontSize=7.2, fillColor=GREEN_BD))
    _box_node(d, 188, 14, 132, 40, '2. Are cols of A LI?', 'Rank(A) = n (no free var)?', BLUE_BG, TEAL)

    _arrow(d, 320, 42, 355, 62, GREEN_BD)
    d.add(String(332, 58, 'YES', fontName='ArialUB', fontSize=7.0, fillColor=GREEN_BD))
    _box_node(d, 358, 46, 114, 34, 'UNIQUE (1)', 'r = n, Nullity = 0', GREEN_BG, GREEN_BD, GREEN_BD)

    _arrow(d, 320, 24, 355, 16, AMBER_BD)
    d.add(String(333, 11, 'NO', fontName='ArialUB', fontSize=7.0, fillColor=AMBER_BD))
    _box_node(d, 358, 2, 114, 34, 'INFINITE', 'r < n, free vars > 0', AMBER_BG, AMBER_BD, colors.HexColor('#B45309'))
    d.add(String(240, 108, 'Sir’s Master Flowchart for Ax = b (Never 2, 3, ... finite solutions: only 0, 1, or infinite!)', fontName='ArialUB', fontSize=8.0, fillColor=NAVY, textAnchor='middle'))
    return d

def diag_four_subspaces():
    d = Drawing(480, 140)
    d.add(String(240, 128, 'Big Picture: A (m × n, rank r) maps R^n → R^m via its Four Fundamental Subspaces', fontName='ArialUB', fontSize=8.2, fillColor=NAVY, textAnchor='middle'))
    # Domain R^n
    d.add(String(85, 113, 'DOMAIN: R^n', fontName='ArialUB', fontSize=7.6, fillColor=TEAL, textAnchor='middle'))
    _box_node(d, 18, 67, 134, 40, 'Row(A) = Col(A^T)', 'dim = r  |  x_r', BLUE_BG, BLUE_BD)
    _box_node(d, 18, 21, 134, 40, 'Null(A)', 'dim = n - r  |  Ax_n = 0', AMBER_BG, AMBER_BD)
    d.add(String(158, 62, '90°', fontName='ArialUB', fontSize=7.0, fillColor=NAVY))
    # Codomain R^m
    d.add(String(395, 113, 'CODOMAIN: R^m', fontName='ArialUB', fontSize=7.6, fillColor=TEAL, textAnchor='middle'))
    _box_node(d, 328, 67, 134, 40, 'Col(A) = Range(A)', 'dim = r  |  b = A x_r', GREEN_BG, GREEN_BD)
    _box_node(d, 328, 21, 134, 40, 'Null(A^T) (Left Null)', 'dim = m - r  |  A^T y = 0', RED_BG, RED_BD)
    d.add(String(310, 62, '90°', fontName='ArialUB', fontSize=7.0, fillColor=NAVY))
    # Arrows
    _arrow(d, 152, 87, 326, 87, GREEN_BD, 1.4)
    d.add(String(240, 92, '1-1 & onto: A x_r = b', fontName='ArialUB', fontSize=7.4, fillColor=GREEN_BD, textAnchor='middle'))
    _arrow(d, 152, 41, 326, 73, AMBER_BD, 1.0)
    d.add(String(240, 47, 'maps to 0', fontName='ArialU', fontSize=7.2, fillColor=colors.HexColor('#B45309'), textAnchor='middle'))
    d.add(String(240, 5, 'Row(A) ⊥ Null(A)  in R^n     |     Col(A) ⊥ Null(A^T)  in R^m', fontName='ArialU', fontSize=7.4, fillColor=GRAY, textAnchor='middle'))
    return d

def diag_lt_2way():
    d = Drawing(480, 128)
    d.add(String(240, 117, 'Commutative Diagram: Finding M such that [T(x)]_B2 = M [x]_B1  (2 Equivalent Ways!)', fontName='ArialUB', fontSize=8.0, fillColor=NAVY, textAnchor='middle'))
    # Top row: arbitrary bases
    _box_node(d, 20, 68, 120, 36, 'V in basis B1', 'input: [x]_B1', AMBER_BG, AMBER_BD)
    _box_node(d, 340, 68, 120, 36, 'W in basis B2', 'output: [T(x)]_B2', AMBER_BG, AMBER_BD)
    _arrow(d, 140, 86, 338, 86, AMBER_BD, 1.5)
    d.add(String(240, 91, 'Method 2: M = [ [T(b1)]_B2 | ... | [T(bn)]_B2 ]', fontName='ArialUB', fontSize=7.5, fillColor=colors.HexColor('#B45309'), textAnchor='middle'))
    # Bottom row: standard bases
    _box_node(d, 20, 10, 120, 36, 'V in Std Basis E_n', 'x = B1 [x]_B1', BLUE_BG, BLUE_BD)
    _box_node(d, 340, 10, 120, 36, 'W in Std Basis E_m', 'T(x) = A x', BLUE_BG, BLUE_BD)
    _arrow(d, 140, 28, 338, 28, BLUE_BD, 1.4)
    d.add(String(240, 33, 'Standard Matrix A = [ T(e1) | ... | T(en) ]', fontName='ArialUB', fontSize=7.5, fillColor=NAVY, textAnchor='middle'))
    # Vertical arrows
    _arrow(d, 80, 68, 80, 48, NAVY, 1.2)
    d.add(String(86, 56, '× B1', fontName='ArialUB', fontSize=7.3, fillColor=NAVY))
    _arrow(d, 400, 46, 400, 66, NAVY, 1.2)
    d.add(String(406, 55, '× B2^-1', fontName='ArialUB', fontSize=7.3, fillColor=NAVY))
    d.add(String(240, 56, 'Method 1 (right-to-left detour):  M = B2^-1 · A · B1', fontName='ArialUB', fontSize=7.6, fillColor=TEAL, textAnchor='middle'))
    return d

def diag_multibasis():
    d = Drawing(480, 76)
    d.add(String(240, 64, 'Multi-Basis Jumping (Right-to-Left Rule): Always draw arrows FIRST before multiplying!', fontName='ArialUB', fontSize=7.8, fillColor=NAVY, textAnchor='middle'))
    _box_node(d, 12, 16, 76, 34, 'Basis B', 'in V', PALE, GRAY)
    _box_node(d, 128, 16, 76, 34, 'Basis C', 'in V', BLUE_BG, BLUE_BD)
    _box_node(d, 276, 16, 76, 34, 'Basis D', 'in W', BLUE_BG, BLUE_BD)
    _box_node(d, 392, 16, 76, 34, 'Basis E', 'in W', GREEN_BG, GREEN_BD)
    _arrow(d, 88, 33, 126, 33, NAVY, 1.2)
    d.add(String(107, 39, 'S', fontName='ArialUB', fontSize=8.0, fillColor=NAVY, textAnchor='middle'))
    _arrow(d, 204, 33, 274, 33, BLUE_BD, 1.4)
    d.add(String(239, 39, 'A  (C → D)', fontName='ArialUB', fontSize=7.4, fillColor=BLUE_BD, textAnchor='middle'))
    _arrow(d, 352, 33, 390, 33, GREEN_BD, 1.2)
    d.add(String(371, 39, 'P or P^-1', fontName='ArialUB', fontSize=6.7, fillColor=GREEN_BD, textAnchor='middle'))
    d.add(String(240, 4, 'If P maps E → D, use P^-1 A S for B → E.   If P maps D → E, use P A S for B → E!', fontName='ArialUB', fontSize=7.1, fillColor=RED_BD, textAnchor='middle'))
    return d

def diag_svd_geom():
    d = Drawing(480, 108)
    d.add(String(240, 97, 'SVD 3-Step Geometry:  A x = U · Sigma · V^T · x   (Rotate → Stretch → Rotate)', fontName='ArialUB', fontSize=8.0, fillColor=NAVY, textAnchor='middle'))
    # Step 0: Unit circle with v1, v2
    cx0, cy = 54, 48
    d.add(Circle(cx0, cy, 26, fillColor=BLUE_BG, strokeColor=BLUE_BD, strokeWidth=1.1))
    _arrow(d, cx0, cy, cx0 + 18, cy + 18, RED_BD, 1.2)
    d.add(String(cx0 + 21, cy + 18, 'v1', fontName='ArialUB', fontSize=7.2, fillColor=RED_BD))
    _arrow(d, cx0, cy, cx0 - 17, cy + 17, GREEN_BD, 1.2)
    d.add(String(cx0 - 29, cy + 19, 'v2', fontName='ArialU', fontSize=7.2, fillColor=GREEN_BD))
    d.add(String(cx0, 10, 'Unit Circle (in R^n)', fontName='ArialU', fontSize=6.8, fillColor=GRAY, textAnchor='middle'))

    _arrow(d, 88, cy, 126, cy, NAVY, 1.2)
    d.add(String(107, cy + 6, 'V^T', fontName='ArialUB', fontSize=7.8, fillColor=NAVY, textAnchor='middle'))

    # Step 1: Rotated unit circle e1, e2
    cx1 = 166
    d.add(Circle(cx1, cy, 26, fillColor=PALE, strokeColor=GRAY, strokeWidth=1.0))
    _arrow(d, cx1, cy, cx1 + 25, cy, RED_BD, 1.2)
    d.add(String(cx1 + 12, cy - 10, 'e1', fontName='ArialU', fontSize=7.0, fillColor=RED_BD))
    _arrow(d, cx1, cy, cx1, cy + 25, GREEN_BD, 1.2)
    d.add(String(cx1 + 4, cy + 18, 'e2', fontName='ArialUB', fontSize=7.0, fillColor=GREEN_BD))
    d.add(String(cx1, 10, 'Aligned Axes', fontName='ArialU', fontSize=6.8, fillColor=GRAY, textAnchor='middle'))

    _arrow(d, 200, cy, 238, cy, NAVY, 1.2)
    d.add(String(219, cy + 6, 'Sigma', fontName='ArialUB', fontSize=7.6, fillColor=TEAL, textAnchor='middle'))

    # Step 2: Axis-aligned ellipse
    cx2 = 290
    d.add(Ellipse(cx2, cy, 40, 16, fillColor=AMBER_BG, strokeColor=AMBER_BD, strokeWidth=1.1))
    _arrow(d, cx2, cy, cx2 + 39, cy, RED_BD, 1.2)
    d.add(String(cx2 + 12, cy - 9, 'σ1 e1', fontName='ArialUB', fontSize=6.8, fillColor=RED_BD))
    _arrow(d, cx2, cy, cx2, cy + 15, GREEN_BD, 1.2)
    d.add(String(cx2 + 3, cy + 18, 'σ2 e2', fontName='ArialUB', fontSize=6.8, fillColor=GREEN_BD))
    d.add(String(cx2, 10, 'Stretched Ellipse', fontName='ArialU', fontSize=6.8, fillColor=GRAY, textAnchor='middle'))

    _arrow(d, 338, cy, 374, cy, NAVY, 1.2)
    d.add(String(356, cy + 6, 'U', fontName='ArialUB', fontSize=7.8, fillColor=NAVY, textAnchor='middle'))

    # Step 3: Final ellipse (visual tilt cue)
    cx3 = 424
    d.add(Ellipse(cx3, cy, 38, 17, fillColor=GREEN_BG, strokeColor=GREEN_BD, strokeWidth=1.1))
    _arrow(d, cx3, cy, cx3 + 31, cy + 12, RED_BD, 1.2)
    d.add(String(cx3 + 22, cy + 17, 'σ1 u1', fontName='ArialUB', fontSize=6.8, fillColor=RED_BD))
    _arrow(d, cx3, cy, cx3 - 7, cy + 15, GREEN_BD, 1.2)
    d.add(String(cx3 - 31, cy + 18, 'σ2 u2', fontName='ArialU', fontSize=6.8, fillColor=GREEN_BD))
    d.add(String(cx3, 10, 'Final Ellipse (in R^m)', fontName='ArialU', fontSize=6.8, fillColor=GRAY, textAnchor='middle'))
    return d

def diag_projection():
    d = Drawing(480, 102)
    d.add(String(240, 91, 'Orthogonal Projection onto Subspace Col(A):  b = p + e,  where  e = (b - A x_hat) ⊥ Col(A)', fontName='ArialU', fontSize=8.0, fillColor=NAVY, textAnchor='middle'))
    # Plane representing Col(A)
    d.add(Polygon([60, 18, 300, 18, 355, 52, 115, 52], fillColor=BLUE_BG, strokeColor=BLUE_BD, strokeWidth=1.0))
    d.add(String(102, 24, 'Subspace W = Col(A)', fontName='ArialUB', fontSize=7.2, fillColor=BLUE_BD))
    # Origin, p, b
    ox, oy = 155, 30
    px, py = 270, 38
    bx, by = 270, 82
    _arrow(d, ox, oy, px, py, GREEN_BD, 1.5)
    d.add(String(216, 23, 'p = A x_hat = P b', fontName='ArialU', fontSize=7.5, fillColor=GREEN_BD))
    _arrow(d, ox, oy, bx, by, NAVY, 1.4)
    d.add(String(196, 62, 'b', fontName='ArialUB', fontSize=8.0, fillColor=NAVY))
    _arrow(d, px, py, bx, by, RED_BD, 1.4)
    d.add(String(276, 59, 'e = b - p = (I - P)b', fontName='ArialUB', fontSize=7.3, fillColor=RED_BD))
    # Right angle square
    d.add(Line(px - 7, py, px - 7, py + 7, strokeColor=NAVY, strokeWidth=0.9))
    d.add(Line(px - 7, py + 7, px, py + 7, strokeColor=NAVY, strokeWidth=0.9))
    # Side box
    _box_node(d, 366, 24, 108, 52, 'A^T (b - A x_hat) = 0', 'e in Null(A^T) = W_perp', AMBER_BG, AMBER_BD)
    return d

# ══════════════════════════════════════════════════════════════
# PAGE 1: COVER & ROADMAP
# ══════════════════════════════════════════════════════════════
story.append(Spacer(1, 4))
story.append(P('GATE DA 2027 • SUPER-DETAILED HINGLISH EDITION (TRANSCRIPT-GROUNDED)', 'KickerLA'))
story.append(P('Linear Algebra: Complete Course Notes', 'TitleLA'))
story.append(P('Sachin Mittal Sir ke 68 GO Classes YouTube Lecture Transcripts (~470,727 words, Mod 1 + Mod 2 + New Series) aur Toppers’ Handwritten Notes (AIR 2, 6, 19) se strictly grounded Hinglish explanations, proofs, 2-way methods, worked examples aur GATE traps.', 'SubLA'))

callout(
    'NOTE  |  Zero-Hallucination Grounding & Scope Note',
    'Yeh PDF sirf actual GO Classes YouTube auto-caption transcripts (68/79 playlist videos) aur verified Linear Algebra theorems par based hai. '
    '<b>Missing-caption playlist items (11):</b> Mod 2 ke indices 45–47, 49–50, 54, 58–59, 68, 73–74 par English auto-captions available nahi the (Gram-Schmidt, L1-L3, L6, L10, L13-14, L23). '
    'Unke core formulas existing toppers’/course notes se cross-verified hain. Jahan kahin live speech mein Sir se chhota slip hua tha (e.g. ND minor signs, PSD all principal minors, Null(C<super>T</super>) ⊆ Null(A<super>T</super>)), wahan Section 27 mein <b>Math-Verified Correction Box</b> diya hai!',
    'info'
)

h2('Why Linear Algebra = “Fuel of Machine Learning” & IIT Interview King [L1a, L1b]')
bullets([
    '<b>Har data ek vector/matrix hai:</b> Text (Word2Vec 512-dim embeddings: <i>King − Man + Woman = Queen</i>; ASCII semantics capture nahi karta!), speech + pitch (support call anger detection), X-ray pixels, Netflix ratings — sab ML mein vectors/matrices ban jaate hain.',
    '<b>GATE Weightage & IIT/IISc Pool C:</b> Pool C (Intelligence) MTech Research interviews (IITM, IISc) mein <b>50–70% sawaal Linear Algebra</b> se hote hain! Strong LA se ~800–1200 rank wale students bhi IITM/IISc crack kar lete hain. (Sir kehte hain: MTech vs MTech Research placements objectively equal hain — <i>2 == 2</i>.)'
])

h2('Complete Roadmap (29 Focused Sections — incl. 19B Deep Change of Basis)')
table(
    ['Part', 'Sections & Lectures Covered', 'Core Technicalities Added from Transcripts'],
    [
        ['<b>Mod 1A</b>', '01–03 | L1c–L4f (LI/LD, Span, Ax=b)', 'Set property trap, AIMT-1 Q, Walmart interview Q, Master Flowchart, Uniqueness proof, GATE 2014/16/17.'],
        ['<b>Mod 1B</b>', '04–08 | L5a–L7c (REF, Rank, RREF, Det, Inv)', 'Stairs check, 1/0 parametric trick, Non-homog shift trap, Row-ops column proof, 3 det axioms, Big Formula, Cramer’s Rule.'],
        ['<b>Mod 1C</b>', '09–14 | L8a–L11b (Eigen, CH, AB/BA, LU, Types)', '3 repeated-λ examples, Rank vs n−GM(0), AB vs BA proof, Trace(AB)=Trace(BA), uv<super>T</super> trick, LU shortcut, 14 matrix types.'],
        ['<b>Mod 2A</b>', '15–17 | VS, Subspaces, 4 Subspaces, Sylvester', 'ab≥0 trap, Redundant k<sub>2</sub>≥0 trap, Union vs Inter, Subspace basis trap, ERO/ECO effects on all 4 subspaces.'],
        ['<b>Mod 2B</b>', '18–21 | Linear Transformations (FULL 2-Way!)', 'Non-linear traps (|x|, x<super>1/3</super>, xy), 1-1/Onto/Bijective, <b>Method 1 (B<sub>2</sub><super>-1</super>AB<sub>1</sub>) vs Method 2 ([T(b<sub>i</sub>)]_B<sub>2</sub>)</b>, Arrow-reversal traps!'],
        ['<b>Mod 2C</b>', '22–24 | Similar, Diag, SVD (Full + Geometry)', 'Diag vs Inv 4 cases, Eigenbasis asymptotics, Economy SVD trap, # of different SVDs (2<super>n</super>, 2<super>n+1</super>, ∞), A<super>2</super> &amp; A+cI traps.'],
        ['<b>Mod 2D</b>', '25–28 | Projections, Block, PD/QF &amp; Audit', 'Scaling invariance, |u<super>T</super>v| trap, Normal eqs, P=A(A<super>T</super>A)<super>-1</super>A<super>T</super>, Block cuts &amp; commuting det, PD/QF cross-term split, Cheat-sheet.'],
    ],
    [18*mm, 58*mm, 94*mm]
)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# SECTION 01: LI / LD & FILLING THE SPACE
# ══════════════════════════════════════════════════════════════
head('01 | Module 1A  •  [L1c, L2a, L2b, L2c]', 'Linearly Independent (LI) vs Dependent (LD) &amp; “Filling the Space”')
story.append(P('Sir sabse pehle ek critical habit fix karte hain: <b>column vectors</b> use karo (aage <i>Ax = b</i> ke column picture mein kaam aayega) aur yaad rakho ki <b>[1, 2, 0]<super>T</super> ∈ R<super>3</super></b> hai, R<super>2</super> nahi — zero coordinate hone se ambient dimension kam nahi hoti!'))

h2('LI / LD — Sir ke Exact Definitions &amp; Traps')
bullets([
    '<b>Set property:</b> Kabhi bhi ek akela vector “LI” ya “LD” mat bolo. LI/LD hamesha ek <b>set of vectors</b> ki property hoti hai.',
    '<b>Intuitive LD definition (“AT LEAST ONE”, NOT “ALL”):</b> Set {v<sub>1</sub>, …, v<sub>n</sub>} LD tabhi hai jab <b>kam se kam ek</b> vector baaki vectors ke linear combination (LC) ke roop mein likha ja sake (coefficients 0 ya non-zero ho sakte hain).',
    '<b>Zero vector rule:</b> Kisi bhi set mein agar <b>0</b> vector hai, toh set hamesha <b>LD</b> hoga (kyunki 0 = 0·u + 0·v).',
    '<b>Formal Equation Test:</b> <i>c<sub>1</sub>v<sub>1</sub> + c<sub>2</sub>v<sub>2</sub> + … + c<sub>n</sub>v<sub>n</sub> = 0</i> ko solve karke pucho: <i>“Kya kam se kam ek c<sub>i</sub> ≠ 0 possible hai?”</i> Haan → <b>LD</b>. Nahi (yaani <b>ONLY</b> trivial solution c<sub>1</sub> = … = c<sub>n</sub> = 0) → <b>LI</b>.'
])
callout(
    'TRAP  |  Two Biggest GATE / Interview Traps in LI-LD [L1c]',
    '<b>1. “ALL” vs “AT LEAST ONE”:</b> Set {u=[1,2,3]<super>T</super>, v=[2,4,7]<super>T</super>, w=[3,6,9]<super>T</super>} LD hai kyunki w = 3u + 0v. Lekin <b>v ko u aur w ke LC mein nahi likh sakte</b>! So “if LD, ALL vectors are LC of others” is <b>FALSE</b>.<br/>'
    '<b>2. Missing “ONLY”:</b> “Set satisfies c<sub>1</sub>v<sub>1</sub> + … + c<sub>n</sub>v<sub>n</sub> = 0 when all c<sub>i</sub> = 0 ⇒ LI” is <b>FALSE</b>! Har LD set bhi sab c<sub>i</sub> = 0 par satisfied hota hai. Sahi statement mein <b>“ONLY when all c<sub>i</sub> = 0”</b> hona zaroori hai.',
    'trap'
)
callout(
    '✓ AIMT-1 Conceptual Check (u<sub>1</sub>, u<sub>2</sub>, u<sub>3</sub>, u<sub>4</sub> ∈ R<super>n</super>) [L1c]',
    '• If {u<sub>1</sub>, u<sub>2</sub>, u<sub>3</sub>} is LD ⇒ {u<sub>1</sub>, u<sub>2</sub>} is LD? <b>FALSE</b> (take u<sub>1</sub>=[1,2,3]<super>T</super>, u<sub>2</sub>=[2,4,7]<super>T</super>, u<sub>3</sub>=0).<br/>'
    '• If u<sub>4</sub> is NOT an LC of u<sub>1</sub>, u<sub>2</sub>, u<sub>3</sub> ⇒ {u<sub>1</sub>, u<sub>2</sub>, u<sub>3</sub>, u<sub>4</sub>} is LI? <b>FALSE</b> (u<sub>1</sub>, u<sub>2</sub> aapas mein LD ho sakte hain, e.g. u<sub>2</sub> = 2u<sub>1</sub>!).<br/>'
    '• If subset {u<sub>1</sub>, u<sub>2</sub>} is LD ⇒ superset {u<sub>1</sub>, u<sub>2</sub>, u<sub>3</sub>, u<sub>4</sub>} is LD? <b>TRUE</b> (0·u<sub>3</sub> + 0·u<sub>4</sub> add kar do).',
    'ex'
)

h2('“Filling the Space” (Span) &amp; Vector Count Limits in R<super>n</super> [L2a–L2c]')
story.append(P('Standard vectors î=[1,0]<super>T</super>, ĵ=[0,1]<super>T</super> mathematically koi special nahi hain — woh bas humans ke liye <b>“convenient vectors”</b> hain kyunki [α, β]<super>T</super> likhne mein algebra nahi lagta! Koi bhi <b>n LI vectors in R<super>n</super></b> poore R<super>n</super> ko fill (span) kar dete hain.'))
table(
    ['Count in R<super>n</super>', 'Can Fill R<super>n</super>?', 'LI / LD Guarantee &amp; Matrix Consequence'],
    [
        ['<b>&lt; n vectors</b> (e.g. 2 in R<super>3</super>)', '<b>NEVER</b>', 'Chahe sab LI hon, R<super>n</super> nahi bhar sakte (ek line/plane hi banega).'],
        ['<b>= n vectors</b> (e.g. 2 in R<super>2</super>)', '<b>IFF all n are LI</b>', 'E.g. {[1,2]<super>T</super>, [2,5]<super>T</super>} fills R<super>2</super>; {[1,2]<super>T</super>, [3,6]<super>T</super>} cannot reach [4,7]<super>T</super>.'],
        ['<b>&gt; n vectors</b> (e.g. 5 in R<super>3</super>)', '<b>ONLY if ≥ n are LI</b>', '<b>ALWAYS LD!</b> (3×5 matrix ke 5 columns R<super>3</super> mein hamesha LD). Trap: “Any 7 vectors in R<super>6</super> fill R<super>6</super>” = <b>FALSE</b> (sab ek hi vector ke multiples ho sakte hain!).'],
    ],
    [40*mm, 34*mm, 96*mm]
)

qbox('HW1 PDF • Q1–Q6', [
    ('<b>[HW1-Q1/Q4]</b> (a) {(−4,0,1,5)<sup>T</sup>, (0,0,0,0)<sup>T</sup>, (0,4,3,6)<sup>T</sup>} LI ya LD? (b) {(1,2,3)<sup>T</sup>, (4.5, λ, 13.5)<sup>T</sup>} LD kab? (c) {(1,2,3)<sup>T</sup>, (4,λ,5)<sup>T</sup>, (5,0,8)<sup>T</sup>, (1,1,1)<sup>T</sup>} LD kab?',
     '(a) <b>LD</b> (contains zero vector!). (b) <b>λ = 9</b> (4.5× multiple). (c) <b>Any λ</b> (4 vectors in R<sup>3</sup> &gt; 3 ⇒ hamesha LD!).'),
    ('<b>[HW1-Q5 MSQ]</b> Set {[0,0,λ,0,0]<sup>T</sup>, [a,b,5,c,d]<sup>T</sup>} kab LD hai? (A) all λ (B) λ=0 (C) a=b=c=d=0 only if λ multiple of 5 (D) a=b=c=d=0 for ALL λ.',
     '<b>B, D</b>! λ=0 se pehla vector 0 ban jaata hai. Aur a=b=c=d=0 ho toh dono vectors [0,0,λ,0,0]<sup>T</sup> aur [0,0,5,0,0]<sup>T</sup> scalar multiples hain <i>har</i> λ ke liye (incl. λ=0)!'),
    ('<b>[HW1-Q6 &amp; WQ4-Q14]</b> R<sup>6</sup> ko kaun fill karega? (E) Any 10 vectors provided 6 are LI. Aur WQ4-Q14: “v<sub>1</sub>, v<sub>2</sub>, v<sub>3</sub> nonzero in R<sup>5</sup>, v<sub>2</sub> not multiple of v<sub>1</sub>, v<sub>3</sub> not LC of v<sub>1</sub>, v<sub>2</sub> ⇒ LI”?',
     'HW1-Q6: <b>E</b> (sirf 6 ya 50 arbitrary vectors kaafi nahi!). WQ4-Q14: <b>TRUE</b> (D only; trap: no pair multiple ⇏ LI, e.g. [1,2],[2,3],[3,5]!).'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 02: MATRIX MULTIPLICATION & Ax = b
# ══════════════════════════════════════════════════════════════
head('02 | Module 1A  •  [L2d, L3a–c, L4a, L4c]', 'Matrix Multiplication (Column Picture) &amp; Walmart / GATE 2014 Shortcuts')
formula('Ax = x<sub>1</sub>·A<sub>:,1</sub> + x<sub>2</sub>·A<sub>:,2</sub> + … + x<sub>n</sub>·A<sub>:,n</sub>     |     Column j of (AB) = A × (Column j of B)')
bullets([
    '<b>Ax = 0 ko column picture se padho [L2d]:</b> “Ax=0 has <i>some</i> solution” → zero info (x=0 hamesha chalta hai!). “Non-trivial solution exists” ⇔ cols of A are <b>LD</b>. “ONLY trivial solution” ⇔ cols of A are <b>LI</b>.',
    '<b>Matrix-Matrix Invariance [L4a]:</b> Agar A ke paas sirf <b>k LI columns</b> hain, toh AB ke columns sirf A ke columns ke LC hain — aap naye independent directions paida nahi kar sakte! So AB mein <b>at most k LI columns</b> honge. (Also: B ka 1st col zero ⇒ AB ka 1st col zero.)',
    '<b>Row Picture vs Column Picture [L3b]:</b> Row picture = lines/planes ka intersection (4D+ mein fail!). Column picture = “kya b, A ke columns ka LC hai?” — har dimension R<super>m</super> mein kaam karta hai!',
    '<b>Dimension Mapping Trap [L3c, L4b]:</b> A<sub>m×n</sub>x = b mein: <b>m = equations = rows</b> (har column of A aur vector b rehta hai <b>R<super>m</super></b> mein!), aur <b>n = unknowns = columns</b>.'
])
callout(
    '✓ Walmart Interview Question (Sachin Sir) &amp; GATE 2014 Rank-1 Shortcut [L4a, L4c]',
    '<b>• Walmart Q:</b> Two matrices A, B diye aur poocha <i>“det(AB) = 0 intuitively kyun hai?”</i> Answer: A mein full dimension se kam LI columns the (say 2 LI cols), toh AB mein at most 2 LI cols ho sakte hain ⇒ columns of AB are LD ⇒ det(AB) = 0!<br/>'
    '<b>• GATE 2014 (Rank-1 Matrix):</b> Rank of [2, −4, 7]<super>T</super> · [1, 9, 5]? Bina multiply kiye dekho: A mein sirf <b>1 column</b> [2, −4, 7]<super>T</super> hai, toh product ke teeno columns uske 1×, 9×, 5× multiples hain ⇒ <b>Rank = 1</b> in 1 second! (Non-zero (m×1)(1×n) = hamesha Rank-1 matrix — PCA mein use hota hai.)',
    'ex'
)
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L2d/L4a/L4c', [
    ('<b>[L4a Column View]</b> Agar A (m×n) aur B (n×p) mein B ka 1st column all zeros hai, kya AB ka 1st column hamesha zero hoga? Agar A<sub>4×3</sub> aur B<sub>3×4</sub>, kya det(AB) non-zero ho sakta hai?',
     '1st col = A·(0) = <b>0 (TRUE)</b>! Aur A<sub>4×3</sub> mein sirf 3 cols (max 3 LI cols) ⇒ AB (4×4) mein max 3 LI cols ⇒ cols LD ⇒ <b>det(AB) = 0 hamesha!</b>'),
    ('<b>[GATE 2014 Rank-1]</b> A = [2, −4, 7]<sup>T</sup> · [1, 9, 5]. Bina poora 3×3 matrix multiply kiye rank aur columns batao.',
     'Columns = 1·u, 9·u, 5·u (ek hi direction u=[2,−4,7]<sup>T</sup>!) ⇒ <b>Rank = 1</b>. Har non-zero (m×1)(1×n) product rank-1 hota hai!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 03: MASTER FLOWCHART, UNIQUENESS PROOF & PYQs
# ══════════════════════════════════════════════════════════════
head('03 | Module 1A  •  [L4b, L4d, L4e, L4f]', 'Master Flowchart for Ax = b, Uniqueness Proof &amp; GATE 2016/2017')
story.append(diag_axb_flowchart())
story.append(Spacer(1, 3))
story.append(P('Sir ka Golden Rule: <i>Check 1 (Existence):</i> Kya b “A ka baccha” hai (Col(A) mein hai)? Agar b “doosre planet se” hai, toh chahe A ke columns LI hon, <b>NO solution</b>! <i>Check 2 (Uniqueness):</i> Agar solution exist karta hai, tab check karo kya columns LI hain (1 way) ya LD (∞ ways).'))

h2('Theorem &amp; Proof: LC Representation of LI Vectors is UNIQUE [L4e]')
bullets([
    '<b>If LD ⇒ Infinitely many ways (2 views):</b> (i) <i>Compensation:</i> Kisi ek v<sub>i</sub> ka coeff 5 se 3 karo toh doosre adjust kar denge. (ii) <i>Adding Zero:</i> ∃ non-trivial ∑ k<sub>i</sub>v<sub>i</sub> = 0; iska t-multiple b = ∑ c<sub>i</sub>v<sub>i</sub> mein add karne par b = ∑ (c<sub>i</sub> + tk<sub>i</sub>)v<sub>i</sub> (∞ representations!).',
    '<b>If LI ⇒ Unique way (Proof by Contradiction):</b> Maano b = ∑ c<sub>i</sub>v<sub>i</sub> aur b = ∑ d<sub>i</sub>v<sub>i</sub>. Subtract karo: <b>0 = ∑ (c<sub>i</sub> − d<sub>i</sub>)v<sub>i</sub></b>. Kyunki set LI hai, only trivial solution exists ⇒ c<sub>i</sub> − d<sub>i</sub> = 0 ⇒ <b>c<sub>i</sub> = d<sub>i</sub> ∀ i</b>.'
])

callout(
    '✓ Worked GATE 2016, GATE 2017 &amp; 4 Conceptual T/F [L4b, L4f]',
    '<b>• GATE 2016 (m eqs, n vars):</b> “m &lt; n ⇒ all systems have soln” = <b>FALSE</b> (cols redundant ho sakte hain). “m &gt; n ⇒ none has soln” = <b>FALSE</b> (b = ek col of A le lo, x=[1,0..0]<super>T</super>!). “m = n ⇒ <i>there exists</i> a system with soln” = <b>TRUE</b> (Note: “ALL systems” hota toh FALSE!).<br/>'
    '<b>• GATE 2017:</b> ∑ c<sub>i</sub>a<sub>i</sub> = 0 (not all c<sub>i</sub>=0) and b = a<sub>1</sub>+…+a<sub>n</sub>. First condition ⇒ cols of A are <b>LD</b>. Second ⇒ x = [1,1,…,1]<super>T</super> is a solution (exists!). Exists + LD ⇒ <b>Infinitely many solutions</b>!<br/>'
    '<b>• 4 T/F Quick Checks:</b> (1) 3 eqs, 8 unknowns always solvable? <b>FALSE</b>. (2) Every 5 vectors in R<super>4</super> are LD? <b>TRUE</b>. (3) Every 4 vectors in R<super>4</super> are LD? <b>FALSE</b> (std basis). (4) B = AC (col ops) ⇒ A always recoverable from B by col ops? <b>FALSE</b> (C singular ho sakta hai!).',
    'ex'
)

qbox('WQ4 PDF • Q13, Q15 &amp; L4f', [
    ('<b>[WQ4-Q13 MSQ]</b> Which is/are TRUE? (A) No free variable ⇒ unique soln. (B) EROs on [A|b]→[C|d] preserve exact soln set. (C) Ax=b consistent ∀ b∈R<sup>m</sup> ⇒ A has m pivots. (D) Pivot in every row of A<sub>m×n</sub> ⇒ unique soln ∀ b.',
     '<b>B, C</b>! A FALSE (0 solns possible if inconsistent!). D FALSE (if n &gt; m, free vars ⇒ infinitely many solns!).'),
    ('<b>[WQ4-Q15]</b> S1: If AB = I, then A is invertible. &nbsp; S2: If A is 3×3 and Ax = [1,0,0]<sup>T</sup> has a unique solution, then A is invertible.',
     '<b>S1 FALSE</b> (A can be rectangular: A<sub>3×5</sub>B<sub>5×3</sub> = I<sub>3</sub>!). <b>S2 TRUE</b> (unique soln ⇒ cols LI ⇒ full rank 3 ⇒ invertible!).'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 04: ROW ECHELON FORM, EROs & RANK-NULLITY
# ══════════════════════════════════════════════════════════════
head('04 | Module 1B  •  [L5a, L5b, L5c, L5d]', 'Row Echelon Form (REF), Elementary Row Ops &amp; Rank-Nullity')
h2('REF 3 Conditions + “Stairs Check” Visual Shortcut [L5a]')
bullets([
    '<b>3 Conditions:</b> (1) Non-zero rows zero rows ke upar. (2) Har leading entry (pivot) ke neeche us column mein sab 0. (3) Har row ka leading entry upar wali row ke leading entry se strictly <b>right</b> mein.',
    '<b>Stairs Check:</b> Har non-zero row ke first non-zero entry ko circle karke left-to-right connect karo — seedhiyan (stairs) down-and-right jaani chahiye! (Pivot ke right mein kuch bhi 0 ya non-zero ho sakta hai.)',
    '<b>Pivot vs Free Variables:</b> Sirf REF ke <b>baad</b> define hote hain! Pivot wala col = Pivot/Basic variable; baaki variable cols = Free variables (har free col pivot cols ka LC hota hai!). <b>Trap:</b> Augmented [A | b] ke rightmost <b>b column</b> ko pivot/free label MAT karo!',
    '<b>Zero-Pivot Swap Heuristic [L5b]:</b> Agar kisi row ka leading 0 swap karna ho (e.g. [0,0,−3]), toh use <b>seedha last row</b> mein swap karo — middle mein daalne se extra swaps pad sakte hain.'
])
callout(
    'TRAP  |  ERO Traps: System Solving vs Determinant [L5b]',
    '3 valid EROs: (1) R<sub>i</sub> ↔ R<sub>j</sub>, (2) R<sub>i</sub> → c·R<sub>i</sub> (c ≠ 0), (3) R<sub>i</sub> → R<sub>i</sub> + c·R<sub>j</sub>. System solving ke liye R<sub>i</sub> → c<sub>1</sub>R<sub>i</sub> + c<sub>2</sub>R<sub>j</sub> (c<sub>1</sub> ≠ 0) chalega <b>sirf kyunki R<sub>i</sub> RHS mein hai</b>! R<sub>1</sub> → R<sub>2</sub> ya R<sub>3</sub> → 3R<sub>1</sub>+5R<sub>2</sub> (missing R<sub>3</sub>) info <b>destroy</b> kar dete hain. Aur <b>Determinant</b> mein c<sub>1</sub> ≠ 1 se det c<sub>1</sub> times scale ho jaata hai — isliye det ke liye hamesha R<sub>i</sub> → R<sub>i</sub> + c·R<sub>j</sub> hi use karo!',
    'trap'
)
formula('Rank(A) = # LI rows = # LI cols = # pivots in REF = # non-zero rows     |     Rank(A) + Nullity(A) = n (cols of A!)')
callout(
    '✓ Worked GATE 1994 &amp; Gaussian Elimination Highlights [L5c, L5d]',
    '<b>• GATE 1994:</b> A = [[0,0,−3],[9,3,5],[3,1,1]]. Swap R<sub>1</sub>↔R<sub>3</sub> → eliminate → [[3,1,1],[0,0,2],[0,0,0]] → 2 pivots ⇒ <b>Rank = 2</b>.<br/>'
    '<b>• 5 Elimination Cases (L5d):</b> (1) Unique 3×3 → x=(1,2,3). (2) 3 eqs, 2 unknowns: swap row with leading <b>1</b> to R<sub>1</sub> (easy math!); 0=0 row is trivial (“useless info”), not inconsistent → x=(−7,−3). (3) Diagonal → direct divide. (4) Homog infinite: 1 free var x<sub>3</sub>=k ⇒ x=k[4/3,0,1]<super>T</super> (∞ solns, but <b>1 LI soln</b>!). (5) Last row [0,0,0 | 2] ⇒ 0=2 contradiction ⇒ <b>No solution</b>.',
    'ex'
)
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L5c/L5d/WQ4-Q11', [
    ('<b>[WQ4-Q11]</b> Rank(A) = 4, Nullity(A) = 2, Nullity(A<sup>T</sup>) = 3. Find dimensions (m×n) of A.',
     'Cols <b>n = r + nullity(A) = 4 + 2 = 6</b>. Rows <b>m = r + nullity(A<sup>T</sup>) = 4 + 3 = 7</b> ⇒ <b>7 × 6</b>!'),
    ('<b>[GATE 1994 / L5c]</b> Find Rank of [[0,0,−3],[9,3,5],[3,1,1]]. Swap R<sub>1</sub>↔R<sub>3</sub> first!',
     'R<sub>1</sub>=[3,1,1], R<sub>2</sub>=[9,3,5]→[0,0,2], R<sub>3</sub>=[0,0,−3]→[0,0,0]. 2 pivots ⇒ <b>Rank = 2</b>!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 05: PARAMETRIC FORM & Rank(A) vs Rank(A|b)
# ══════════════════════════════════════════════════════════════
head('05 | Module 1B  •  [L5e, L6a, L6b, L6c]', 'Parametric Form, Non-Homogeneous Trap &amp; Rank(A) vs Rank(A|b)')
h2('1/0 Decomposition Trick &amp; Why Solution Vectors are Guaranteed LI [L5e, L6a]')
bullets([
    '<b>Homogeneous Example (Ax = 0):</b> Free vars z=s, w=t ⇒ x = [s+t, −s−4t, s, t]<super>T</super>. Ek parameter = 1 aur baaki = 0 rakho: <b>x = s[1, −1, 1, 0]<super>T</super> + t[1, −4, 0, 1]<super>T</super></b>.',
    '<b>Proof these are guaranteed LI:</b> Sirf free-variable coordinates (z, w) dekho — wahan [1,0]<super>T</super> aur [0,1]<super>T</super> (ya general k×k Identity <b>I<sub>k</sub></b>!) ban jaata hai. Koi bhi non-trivial combination 0 nahi de sakta! ⇒ # LI solns of Ax=0 = <b># free vars = Nullity(A)</b>.',
    '<b>Non-Homogeneous Geometry:</b> Ax=b (b≠0) aur Ax=0 <b>parallel hyperplanes</b> hain (y=mx vs y=mx+c). Constant vector x<sub>p</sub> shift hai from Ax=0 to Ax=b.'
])
callout(
    'TRAP  |  Non-Homogeneous Parametric Double-Count Trap! [L6a]',
    'Suppose x = [2+s+t, −4−s−4t, s, t]<super>T</super>.<br/>'
    '<b>Step 1:</b> Pehle SAARE parameters = 0 rakho to extract constant particular vector: <b>x<sub>p</sub> = [2, −4, 0, 0]<super>T</super></b>.<br/>'
    '<b>Step 2:</b> Ab 1/0 trick SIRF parameter part par lagao → x = [2,−4,0,0]<super>T</super> + s[1,−1,1,0]<super>T</super> + t[1,−4,0,1]<super>T</super>.<br/>'
    '<i>Galti:</i> Agar pehle hi s=1, t=0 rakh diya toh [3,−5,1,0]<super>T</super> aa jayega — x<sub>p</sub> har term mein double-count ho jayega!',
    'trap'
)

h2('GATE 2021 &amp; Edge-Case Translation Table for A<sub>m×n</sub>x = b [L6a–L6c]')
bullets([
    '<b>Rank(A|b) Rule:</b> b append karne se rank <b>at most 1</b> badhti hai: Rank(A|b) ∈ {r, r+1}. Equal ⇒ consistent (b ∈ Col(A)); r+1 ⇒ <b>no solution</b>.',
    '<b>GATE 2021:</b> P<sub>4×5</sub>, har solution of Px=0 multiple hai [2,5,4,3,1]<super>T</super> ka ⇒ 1 parameter (1 free var) ⇒ Rank(P) = 5 − 1 = <b>4</b>.',
    '<b>Other Quick Qs:</b> A<sub>20×30</sub> with 3 params in Ax=0 ⇒ 30−3 = <b>27 LI cols</b>. A<sub>20×50</sub> with 10 pivots ⇒ 10 LI cols, 50−10 = <b>40 LI solns</b>. A<sub>8×9</sub> span of 3 LI vecs ⇒ 9−3 = <b>6 LI cols</b>.'
])
table(
    ['Condition on A<sub>m×n</sub>', 'Pivot Meaning (Always look at COLS for free vars!)', 'Possible # Solutions of Ax = b'],
    [
        ['<b>m = n, Rank = n</b>', 'Every row &amp; every col has pivot (no zero row, no free var)', '<b>Unique (1)</b> always'],
        ['<b>Rank = n (m &gt; n)</b>', 'No free vars, par zero rows exist (consistency check req.)', '<b>0 or 1</b> (depends on b)'],
        ['<b>Rank = m (n &gt; m)</b>', 'No zero rows (always consistent!), extra free cols exist', '<b>Infinite</b> always'],
        ['<b>Rank &lt; m &amp; Rank &lt; n</b>', 'Zero rows bhi hain AND free cols bhi hain', '<b>0 or Infinite</b> (depends on b)'],
    ],
    [36*mm, 82*mm, 52*mm]
)

qbox('Annotated Notes • L5e/L6a/L6c', [
    ('<b>[GATE 2021 / L6a]</b> P is 4×5 matrix. Every solution of Px = 0 is a scalar multiple of [2,5,4,3,1]<sup>T</sup>. Find Rank(P).',
     '1 parameter ⇒ Nullity(P) = 1 free var ⇒ <b>Rank(P) = n − 1 = 5 − 1 = 4</b>!'),
    ('<b>[L6a / L5e]</b> A is 20×50 with 10 pivot columns. Find # LI columns of A and # LI solutions of Ax = 0. Aur agar A<sub>m×n</sub> mein Rank = m &lt; n ho, kitne solns of Ax = b?',
     '10 LI cols; <b>50 − 10 = 40</b> LI solutions! Second: Rank = m &lt; n ⇒ no zero rows + free vars ⇒ <b>always Infinitely many!</b>'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 06: ROW OPS PRESERVE COL RELATIONS & RREF
# ══════════════════════════════════════════════════════════════
head('06 | Module 1B  •  [L6d, L6e]', 'Why Row Ops Preserve Column Dependencies &amp; RREF')
story.append(P('Interview ka classic proof: Row ops <b>Row(A)</b> preserve karte hain, <b>Col(A)</b> preserve NAHI karte — <b>LEKIN columns ke beech ki SAARI linear dependency relationships identically preserve karte hain!</b>'))
bullets([
    '<b>Proof Intuition [L6d]:</b> Maano C<sub>4</sub> = c<sub>1</sub>C<sub>1</sub> + c<sub>2</sub>C<sub>2</sub> + c<sub>3</sub>C<sub>3</sub> (jahan C<sub>1</sub>, C<sub>2</sub>, C<sub>3</sub> pivot cols hain). Third pivot row ke neeche C<sub>1</sub>, C<sub>2</sub>, C<sub>3</sub> sab <b>0</b> hain. Agar C<sub>4</sub> ko wahan non-zero pivot milta toh c<sub>1</sub>(0)+c<sub>2</sub>(0)+c<sub>3</sub>(0) = non-zero — <b>contradiction!</b> Isliye Gaussian elimination automatically dependent columns ko <b>free column</b> bana deta hai!',
    '<b>RREF (Gauss-Jordan) ke 2 extra rules [L6e]:</b> (1) Har pivot = <b>1</b>. (2) Har pivot ke <b>upar AUR neeche</b> sab 0. Fayda: Pivot cols standard basis e<sub>1</sub>, e<sub>2</sub>, … ban jaate hain, toh <b>har free column ka LC coefficients directly dikh jaata hai</b> — aur woh EXACT same relation ORIGINAL A mein bhi hold karta hai!'
])
callout(
    '✓ Worked Column-Relation Interview Q &amp; RREF Example [L6d, L6e]',
    '<b>• Interview Q:</b> Initial [[1,4,6],[2,5,9],[3,6,12]] mein dekho: <b>C<sub>3</sub> = 2C<sub>1</sub> + C<sub>2</sub></b>. After row ops → [[2,4,a],[3,6,b],[5,7,c]]. Same relation lagao: a = 2(2)+4 = <b>8</b>, b = 2(3)+6 = <b>12</b>, c = 2(5)+7 = <b>17</b>!<br/>'
    '<b>• RREF Inspection:</b> [[1,3,1,9],[1,1,−1,1],[3,11,5,35]] → RREF [[1,0,−2,−3],[0,1,1,4],[0,0,0,0]]. Seedha padho: <b>C<sub>3</sub> = −2C<sub>1</sub> + C<sub>2</sub></b> aur <b>C<sub>4</sub> = −3C<sub>1</sub> + 4C<sub>2</sub></b> (check original: −3[1,1,3]<super>T</super> + 4[3,1,11]<super>T</super> = [9,1,35]<super>T</super>!).',
    'ex'
)
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L6d/L6e', [
    ('<b>[L6d Interview Q]</b> Initial [[1,4,6],[2,5,9],[3,6,12]] row-reduces to [[2,4,a],[3,6,b],[5,7,c]]. Find a, b, c without reversing row ops!',
     'Original mein dekho <b>C<sub>3</sub> = 2C<sub>1</sub> + C<sub>2</sub></b>. Row ops column relations preserve karte hain ⇒ a = 2(2)+4 = <b>8</b>, b = 2(3)+6 = <b>12</b>, c = 2(5)+7 = <b>17</b>!'),
    ('<b>[L6e Concept Check]</b> A is 3×4 with 3 pivot columns. Which matrix can be its RREF: (A) pivots=1, zeros above &amp; below pivots (B) pivots=2, zeros below only?',
     '<b>(A) only!</b> RREF ke liye har pivot = 1 aur pivot ke <b>upar aur neeche</b> dono jagah 0 zaroori hai.'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 07: DETERMINANTS (AXIOMS & BIG FORMULA)
# ══════════════════════════════════════════════════════════════
head('07 | Module 1B  •  [L7a, L7b]', 'Determinants: 3 Axioms, Proofs, Big Formula &amp; 3 Methods')
story.append(P('Determinants (aur eigenvalues) <b>sirf square (n×n) matrices</b> ke liye define hote hain. Gilbert Strang / Sir ke according poora determinant sirf <b>3 Axioms</b> se derive hota hai:'))
bullets([
    '<b>Axiom 1:</b> det(I<sub>n</sub>) = 1. &nbsp;&nbsp; <b>Axiom 2:</b> Do rows swap karo → sign flip (× −1). (Cols ke liye bhi same, kyunki det(A)=det(A<super>T</super>).)',
    '<b>Axiom 3 (Multilinearity — ONE row at a time!):</b> det([R<sub>1</sub>+R<sub>1</sub>′, R<sub>2</sub>,…]) = det([R<sub>1</sub>,R<sub>2</sub>,…]) + det([R<sub>1</sub>′,R<sub>2</sub>,…]) AND det([tR<sub>1</sub>, R<sub>2</sub>,…]) = t·det([R<sub>1</sub>,R<sub>2</sub>,…]).',
    '<b>Direct Proofs from Axioms 1–3:</b> (i) <i>Two equal rows:</i> swap ⇒ T = −T ⇒ <b>T = 0</b>. (ii) <i>R<sub>i</sub> → R<sub>i</sub> − lR<sub>j</sub>:</i> split ⇒ det(A) − l·0 = <b>det(A)</b>. (iii) <i>Zero row:</i> 0 = 5·0 ⇒ T = 5T ⇒ <b>T = 0</b>. (iv) <i>R<sub>3</sub> → 4R<sub>1</sub>+5R<sub>2</sub> (missing R<sub>3</sub>):</i> repeated rows ⇒ <b>0</b>. (v) <i>Triangular:</i> zero off-diag, factor pivots ⇒ <b>∏ a<sub>i</sub><sub>i</sub></b>.'
])
callout(
    'TRAP  |  Determinant Multilinearity Traps [L7a]',
    '• <b>Simultaneous row split:</b> 2×2 mein dono rows ek saath split karo toh <b>4 determinants</b> bante hain, 2 nahi! So det(A+B) ≠ det(A) + det(B).<br/>'
    '• <b>Scalar multiple:</b> <b>det(tA) = t<super>n</super> det(A)</b> (t har ek row se alag bahar nikalta hai!).<br/>'
    '• <b>R<sub>3</sub> → 7R<sub>3</sub> + 3R<sub>1</sub>:</b> det ko <b>7×</b> scale karta hai (+3R<sub>1</sub> se farak nahi). <b>Two-step trap:</b> R<sub>2</sub>→kR<sub>2</sub> phir R<sub>1</sub>→R<sub>1</sub>−R<sub>2</sub> gives <b>k·det(A)</b> (kyunki R<sub>2</sub> mein k bacha raha!).',
    'trap'
)
h2('3 Ways to Compute det(A) &amp; Big Formula Derivation [L7a, L7b]')
formula('Big Formula: det(A) = ∑<sub>n! perms α</sub> (±1) a<sub>1,α1</sub> a<sub>2,α2</sub> … a<sub>n,αn</sub>   (sign = parity of swaps to sort α to 1..n)')
bullets([
    '<b>1. Big Formula:</b> Har row ko n single-entry rows mein split karo (n<super>n</super> terms). Zero-row/zero-col wale terms mar jaate hain → bachte hain sirf <b>n! permutation terms</b>! (E.g. a<sub>1</sub><sub>3</sub>a<sub>2</sub><sub>2</sub>a<sub>3</sub><sub>4</sub>a<sub>4</sub><sub>1</sub>: (3,2,4,1) needs 2 swaps ⇒ +1.)',
    '<b>2. Pivot Formula (Fastest!):</b> REF/upper-triangular banao: <b>det(A) = (−1)<super>#swaps</super> ∏ pivots</b> (scaling adjust karo). Worked: 4×4 tridiagonal [[2,−1,0,0],[−1,2,−1,0],[0,−1,2,−1],[0,0,−1,2]] ⇒ <b>det = 5</b>; [[0,2,3],[4,5,6],[0,0,1]] ⇒ 1 swap ⇒ <b>−8</b>.',
    '<b>3. Cofactor Expansion:</b> ∑<sub>j</sub> a<sub>i</sub><sub>j</sub> C<sub>i</sub><sub>j</sub> along any row/col. Note: <b>Minor M<sub>i</sub><sub>j</sub></b> (no sign) vs <b>Cofactor C<sub>i</sub><sub>j</sub> = (−1)<super>i+j</super> M<sub>i</sub><sub>j</sub></b> (1-based!).'
])

qbox('Annotated Notes • L7a/L7b', [
    ('<b>[L7b Pivot Det]</b> Find det of (a) 4×4 tridiagonal [[2,−1,0,0],[−1,2,−1,0],[0,−1,2,−1],[0,0,−1,2]] and (b) [[0,2,3],[4,5,6],[0,0,1]].',
     '(a) <b>det = 5</b> (NumPy verified!). (b) Swap R<sub>1</sub>↔R<sub>2</sub> (1 swap = −1) ⇒ upper-tri diag (4,2,1) ⇒ <b>−8</b>!'),
    ('<b>[L7a Axiom Trap]</b> 3×3 matrix A has det(A) = 4. Find det(2A), aur det of matrix formed by R<sub>3</sub> → 7R<sub>3</sub> + 3R<sub>1</sub>.',
     'det(2A) = 2<sup>3</sup>·4 = <b>32</b> (NOT 8!). R<sub>3</sub> → 7R<sub>3</sub>+3R<sub>1</sub> ⇒ 7·det(A) = <b>28</b>!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 08: COFACTOR, ADJOINT, INVERSE & CRAMER'S RULE
# ══════════════════════════════════════════════════════════════
head('08 | Module 1B  •  [L7b, L7c]', 'Cofactor-Replacement Theorem, Inverse Tricks &amp; Cramer’s Rule')
bullets([
    '<b>Cofactor Independence:</b> C<sub>i</sub><sub>j</sub> row i aur col j delete kar deta hai — isliye C<sub>i</sub><sub>j</sub> <b>row i aur col j ke kisi bhi element par depend nahi karta</b>!',
    '<b>Cofactor-Replacement Theorem:</b> Row/col apni cofactors se dot = <b>det(A)</b>; kisi DOOSRI row/col ke cofactors se dot = <b>0</b> (two equal rows!). <b>Reverse-Matrix Trick:</b> ∑<sub>j</sub> v<sub>j</sub> C<sub>1</sub><sub>j</sub> = det(A with Row 1 replaced by v). <i>Trap:</i> diagonal cofactors C<sub>1</sub><sub>1</sub>, C<sub>2</sub><sub>2</sub>, C<sub>3</sub><sub>3</sub> valid single-row replacement nahi hain!',
    '<b>Proof A<super>-1</super> = adj(A)/det(A):</b> adj(A) = C<super>T</super>. A·C<super>T</super> ke diagonal par own-cofactor dot (= det A) aur off-diagonal par false-cofactor dot (= 0) aata hai ⇒ A·C<super>T</super> = det(A)·I!',
    '<b>2×2 Shortcut:</b> Swap diagonal (a↔d), negate off-diagonal (−b, −c), divide by ad−bc. (3×3+ ke liye koi shortcut nahi!)'
])
callout(
    '✓ Single-Column Inverse Trick &amp; Cramer’s Rule (“Math for Millionaires”) [L7c]',
    '<b>• Sirf k-th column of A<super>-1</super> chahiye?</b> Poora inverse mat nikalo! Kyunki A<super>-1</super>e<sub>k</sub> = k-th col of A<super>-1</super>, bas <b>Ax = e<sub>k</sub></b> (e.g. [0,0,1]<super>T</super>) Gaussian elimination se solve kar lo!<br/>'
    '<b>• Cramer’s Rule Proof:</b> x = A<super>-1</super>b = (1/det A) C<super>T</super>b. Row k of C<super>T</super> = col k ke cofactors ⇒ dot with b = ∑ b<sub>i</sub>C<sub>i</sub><sub>k</sub> = <b>det(A<sub>k</sub>)</b> (A with col k replaced by b) ⇒ <b>x<sub>k</sub> = det(A<sub>k</sub>)/det(A)</b>.<br/>'
    '<b>• Limits &amp; Verdict:</b> Sirf det(A) ≠ 0 (unique soln). Big formula se (n+1)·n! = <b>O(n!)</b> complexity — Strang/Sir ke words: <i>“Mathematics for millionaires”</i> (only theory, never for computation!).',
    'ex'
)
# (flow naturally — no orphan page!)

qbox('WQ4 PDF • Q1, Q9, Q10 &amp; L7c', [
    ('<b>[WQ4-Q9]</b> A, B are n×n, B invertible. If (I + BA)<sup>−1</sup> = 2B<sup>2</sup>, find A in terms of B.',
     'Invert both sides: I + BA = (1/2)B<sup>−2</sup> ⇒ BA = (1/2)B<sup>−2</sup> − I ⇒ left-mult by B<sup>−1</sup>: <b>A = (1/2)B<sup>−3</sup> − B<sup>−1</sup></b>!'),
    ('<b>[WQ4-Q10 &amp; Q1 MSQ]</b> 4×4 matrix A has rank 3: can A<sup>−1</sup> exist? Aur square n×n A invertible ⇔ (A) cols LI (B) rows LI (C) Ax=0 has only x=0 (D) rank=n?',
     'WQ4-Q10: <b>NO</b> (singular ⇒ A<sup>−1</sup> does not exist!). WQ4-Q1: <b>A, B, C, D all four TRUE!</b>'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 09: EIGENVALUES & EIGENVECTORS
# ══════════════════════════════════════════════════════════════
head('09 | Module 1C  •  [L8a, L8b, L8c]', 'Eigenvalues &amp; Eigenvectors: Intuition, Scaling &amp; Char Equation')
formula('A x = λ x   (x ≠ 0)   ⇔   (A − λI) x = 0 has non-trivial soln   ⇔   det(A − λI) = 0')
bullets([
    '<b>Square matrices only [L8a]:</b> Rectangular m×n mein Ax (m×1) kabhi x (n×1) ka scalar multiple nahi ho sakta.',
    '<b>Geometry:</b> General vector x ko A rotate + scale dono karta hai. <b>Eigenvectors</b> sirf <b>pure scaling</b> experience karte hain (λ=1 same, λ&gt;1 stretch, λ&lt;1 shrink, λ=0 collapse to 0). Unit circle → ellipse mein <b>major/minor axes</b> hi eigenvectors hote hain! (ML mein PCA &amp; regularization ka base.)',
    '<b>Why x = 0 is EXCLUDED (2 reasons):</b> (1) Zero vector ki koi direction nahi hoti. (2) A(0) = λ(0) <i>har</i> λ ke liye true hai → λ undefined! (Lekin <b>λ = 0 bilkul allowed hai!</b>)',
    '<b>kx Theorem [L8b]:</b> Agar Ax = λx, toh non-zero k ke liye A(kx) = λ(kx) — yaani <b>kx bhi eigenvector hai with EXACT SAME λ</b> (kλ nahi!). So ek bhi eigenvector mila toh ∞ eigenvectors hain (par at most n LI!). Note: A aur A−λI ke beech koi general relation nahi hota (except λ=0).'
])
callout(
    '✓ Distinct Eigenvalues ⇒ LI Eigenvectors (Proof by Contradiction) [L8c]',
    'Maano λ<sub>1</sub> ≠ λ<sub>2</sub> aur e<sub>1</sub> = k·e<sub>2</sub> (k ≠ 0). Ae<sub>1</sub> ko 2 tarah nikalo: (1) Ae<sub>1</sub> = λ<sub>1</sub>e<sub>1</sub> = λ<sub>1</sub>k e<sub>2</sub>. (2) Ae<sub>1</sub> = A(ke<sub>2</sub>) = kλ<sub>2</sub>e<sub>2</sub>. Subtract: <b>(λ<sub>1</sub> − λ<sub>2</sub>)k e<sub>2</sub> = 0</b>. Since k ≠ 0 and e<sub>2</sub> ≠ 0 ⇒ λ<sub>1</sub> = λ<sub>2</sub> — <b>contradiction!</b>',
    'ex'
)

qbox('WQ4 PDF • Q2 &amp; Q3', [
    ('<b>[WQ4-Q2]</b> 2×2 matrix M has every row sum = every col sum = constant c (i.e. [[p,q],[q,p]]). Which vector MUST be an eigenvector? (A) [1,0]<sup>T</sup> (B) [0,1]<sup>T</sup> (C) [1,1]<sup>T</sup> (D) None.',
     '<b>C: W = [1, 1]<sup>T</sup></b>! Check: [[p,q],[q,p]][1,1]<sup>T</sup> = [p+q, p+q]<sup>T</sup> = (p+q)[1,1]<sup>T</sup> (eigenvalue = row sum c!).'),
    ('<b>[WQ4-Q3 MSQ]</b> Av=λv, Bv=μv (same v!). True? (A) −v is eigvec of −A w/ −λ (B) λμ eigval of AB (C) λ+μ eigval of A+B (D) eigval of A<sup>3</sup> is λ<sup>3</sup> and eigvec is v<sup>3</sup>.',
     '<b>A, B, C TRUE; D FALSE!</b> A<sup>3</sup>v = λ<sup>3</sup>v ⇒ eigval λ<sup>3</sup> TRUE, par eigvec <b>v hi rehta hai</b>, v<sup>3</sup> nahi!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 10: REPEATING EIGENVALUES, AM vs GM & SYMMETRIC
# ══════════════════════════════════════════════════════════════
head('10 | Module 1C  •  [L9a, L9b, L9c, L9d]', 'Repeating Eigenvalues (3 Examples), AM vs GM &amp; Symmetric Matrices')
story.append(P('Agar char poly ∏ (λ − λ<sub>i</sub>)<super>m<sub>i</sub></super> = 0 (k distinct λ<sub>i</sub>, ∑ m<sub>i</sub> = n) hai, toh total LI eigenvectors <b>at least k aur at most n</b> honge. <b>AM</b> = exponent m<sub>i</sub>; <b>GM</b> = # LI eigenvectors for λ<sub>i</sub> = nullity(A − λ<sub>i</sub>I). Hamesha <b>1 ≤ GM ≤ AM</b> (if AM=1 ⇒ GM=1).'))
table(
    ['All 3 Examples in [L9b] with (1−λ)<super>3</super> = 0 (λ=1,1,1)', 'A − I (Free Variables)', 'GM (LI Eigenvectors)'],
    [
        ['1. <b>I<sub>3</sub></b> = diag(1, 1, 1)', 'Zero matrix 0<sub>3</sub><sub>x</sub><sub>3</sub> (3 free vars s, t, u)', '<b>GM = 3</b>: e<sub>1</sub>, e<sub>2</sub>, e<sub>3</sub>'],
        ['2. 3×3 matrix with 1 pivot in A−I', '1 pivot row [1,0,1], 2 zero rows (2 free vars s, t)', '<b>GM = 2</b>: (−t, s, t)<super>T</super>'],
        ['3. Jordan block [[1,1,0],[0,1,1],[0,0,1]]', '[[0,1,0],[0,0,1],[0,0,0]] (2 pivots, 1 free var k)', '<b>GM = 1</b>: k(1, 0, 0)<super>T</super>'],
    ],
    [66*mm, 64*mm, 40*mm]
)
bullets([
    '<b>Real Symmetric Matrices (Blessing in Disguise!) [L9c]:</b> (1) Saare λ <b>real</b>. (2) Distinct λ ke eigenvectors <b>orthogonal</b> (hence LI!). (3) Repeated λ par bhi <b>AM = GM ALWAYS</b> ⇒ hamesha n LI eigenvectors ⇒ <b>always diagonalizable!</b>',
    '<b>Det, Trace &amp; Triangular Tricks [L9d]:</b> ∑ λ<sub>i</sub> = Trace(A); ∏ λ<sub>i</sub> = det(A) (counting multiplicity). Diagonal/Upper/Lower triangular ke eigenvalues = main diagonal entries! <b>MIT Trick:</b> 2 identical rows ⇒ singular ⇒ ek λ=0; agar ek λ=3 aur Trace=9 hai, toh teesra seedha 9−3−0 = <b>6</b>!',
    '<b>Trap:</b> Sirf characteristic polynomial dekh kar aap n, trace, det, λ bata sakte ho — <b>yeh NAHI bata sakte ki A symmetric hai ya nahi!</b>'
])

qbox('WQ4 PDF • Q4 &amp; GATE CSE 2017', [
    ('<b>[WQ4-Q4 MSQ]</b> A = [[2,−1,0],[0,2,0],[1,0,2]]. True? (A) λ=2 is an EV (B) λ=1 is an EV (C) A<sup>3</sup>x = λ<sup>3</sup>x (D) x eigvec of A ⇒ x eigvec of A<sup>−1</sup>.',
     '<b>A, C, D TRUE; B FALSE!</b> Char poly (2−λ)<sup>3</sup> = 0 ⇒ λ = 2,2,2 (det=8≠0 so A<sup>−1</sup> exists &amp; shares x!).'),
    ('<b>[GATE CSE 2017 S1 Q31 — Lec 10F PDF]</b> n×n real symmetric A of rank 2 with ∑∑ A<sub>ij</sub><sup>2</sup> = 50. (I) One EV must lie in [−5, 5]. (II) Largest |λ| must be strictly &gt; 5.',
     '<b>I only (Option B)!</b> ∑∑ A<sub>ij</sub><sup>2</sup> = Tr(A<sup>T</sup>A) = Tr(A<sup>2</sup>) = λ<sub>1</sub><sup>2</sup> + λ<sub>2</sub><sup>2</sup> = 50 (symmetric rank 2 ⇒ only 2 nonzero λ). Take λ<sub>1</sub>=5, λ<sub>2</sub>=5 → II fails! At least one λ<sub>i</sub><sup>2</sup> ≤ 25 → I holds!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 11: RANK VS EIGENVALUES
# ══════════════════════════════════════════════════════════════
head('11 | Module 1C  •  [L10a, L10b]', 'Rank vs Eigenvalues: Exact Formula &amp; When It Fails')
formula('Rank(A) = n − GM(0)   (NOT n − AM(0)!)     |     # Non-zero λ = n − AM(0)')
bullets([
    '<b>General rule:</b> Saare n λ non-zero ⇔ det ≠ 0 ⇔ <b>Rank(A) = n</b>. Kam se kam ek λ = 0 ⇔ Rank(A) &lt; n.',
    '<b>Exact link via λ = 0:</b> (A − λI)x = 0 mein λ = 0 daalo → <b>Ax = 0</b>! So λ = 0 ke LI eigenvectors ki ginti = <b>GM(0) = Nullity(A)</b> ⇒ Rank(A) = n − GM(0).',
    '<b>When Rank = # non-zero λ FAILS vs HOLDS:</b> Jab GM(0) &lt; AM(0) (non-diagonalizable), equality <b>FAIL</b> hoti hai! E.g. 5×5 matrix with λ<super>2</super>(…)=0 (AM(0)=2, 3 non-zero λ): GM(0) ∈ {1, 2} ⇒ <b>Rank ∈ {3, 4}</b>! Lekin agar A <b>symmetric</b> ho (AM=GM always) ya AM(0)=1 ho, toh equality <b>100% hold</b> karti hai (5×5 symmetric ⇒ Rank = 3!).',
    '<b>Trap:</b> “15×15 matrix has 10 LI eigenvectors &amp; λ=0” — sirf total LI eigenvectors se Rank nahi nikalta jab tak λ=0 ke GM(0) na pata ho!'
])
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L10a/L10b', [
    ('<b>[L10b]</b> 5×5 matrix A has char poly λ<sup>2</sup>(λ−1)(λ−2)(λ−3) = 0. What are the possible values of Rank(A)? What if A is <b>symmetric</b>?',
     'AM(0) = 2 ⇒ GM(0) ∈ {1, 2} ⇒ <b>Rank(A) ∈ {3, 4}</b>! If A is symmetric ⇒ AM(0)=GM(0)=2 ⇒ <b>Rank = 3 exact!</b>'),
    ('<b>[L10a]</b> 6×6 matrix A has char poly λ<sup>2</sup>(λ−3)<sup>4</sup> = 0. Can Rank(A) be 6? Can Rank(A) be 3?',
     '<b>Neither!</b> 1 ≤ GM(0) ≤ 2 ⇒ Rank = 6 − GM(0) ∈ <b>{4, 5}</b> only!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 12: CAYLEY-HAMILTON, POWERS, AB vs BA
# ══════════════════════════════════════════════════════════════
head('12 | Module 1C  •  [L10c, L10d, L10e, L10G]', 'Cayley-Hamilton, A<super>k</super>, Polynomials &amp; AB vs BA Theorem')
h2('Cayley-Hamilton (CH) &amp; Eigenvalues of Matrix Expressions [L10c, L10e]')
bullets([
    '<b>CH Theorem:</b> Har square matrix apni char eq satisfy karta hai (λ → A, const c → cI). Powers: B<super>2</super>−3B=0 ⇒ B<super>n</super>=3<super>n-1</super>B; t<super>4</super>−1=0 ⇒ A<super>10</super>+A<super>8</super>=A<super>2</super>+I; λ<super>2</super>−2λ+1=0 ⇒ A<super>3</super>=2(2A−I)−A=<b>3A−2I</b>. All λ=0 (3×3) ⇒ λ<super>3</super>=0 ⇒ A<super>3</super>=0!',
    '<b>CH Inverse Trick:</b> A<super>2</super>−4A+3I=0 ⇒ A(A−4I)=−3I ⇒ <b>A<super>-1</super> = (1/3)(4I − A)</b>.',
    '<b>Polynomials &amp; Inverse:</b> Ax=λx ⇒ P(A)x = P(λ)x (same eigvec x!). Invertible A ⇒ A<super>-1</super> has λ = 1/λ. Common eigvec of A(λ<sub>1</sub>), B(λ<sub>2</sub>) ⇒ (A+½B)<super>-1</super> has λ = 2/(2λ<sub>1</sub>+λ<sub>2</sub>).',
    '<b>Complex Conjugate Pairs:</b> 90° rotation [[0,−1],[1,0]] ka koi real eigvec nahi (λ = ±i). Real matrix A ke non-real eigenvalues hamesha <b>conjugate pairs (λ, λ&#773;)</b> mein aate hain!'
])

h2('Complete AB vs BA Theorem + Trace &amp; Rank-1 Corollaries [L10d]')
bullets([
    '<b>Theorem:</b> AB aur BA ke <b>exact same non-zero eigenvalues</b> hote hain (with same multiplicity)!',
    '<b>Proof (Aur λ ≠ 0 kyun zaroori hai!):</b> (AB)x = λx (λ ≠ 0, x ≠ 0). Dono taraf left se B multiply: <b>(BA)(Bx) = λ(Bx)</b>. Check Bx ≠ 0: kyunki A(Bx) = λx ≠ 0 ⇒ Bx ≠ 0! (Agar λ = 0 hota, Bx = 0 ho sakta tha aur proof fail ho jaata!)',
    '<b>Rectangular Shapes (A<sub>m×n</sub>, B<sub>n×m</sub>):</b> AB is m×m, BA is n×n. Chhoti matrix ke saare non-zero λ copy karo, <b>badi matrix ke extra slots = 0!</b> (E.g. A<sub>2×10</sub>, B<sub>10×2</sub>: AB has {1,5} ⇒ BA has {1,5, 0×8}.) Walmart connection: A<sub>4×3</sub>, B<sub>3×4</sub> ⇒ AB (4×4) mein <b>at least ek 0 eigenvalue</b> pakka!',
    '<b>Trace(AB) = Trace(BA) (GATE 2022):</b> Square &amp; rectangular dono ke liye TRUE — Trace = ∑ λ, aur extra zeros sum nahi badalte!',
    '<b>Outer Product uv<super>T</super> (GATE 2018 / IISc):</b> uv<super>T</super> (n×n) vs v<super>T</super>u (1×1 scalar) ⇒ Eigenvalues = <b>{v<super>T</super>u, 0, …, 0}</b> (n−1 zeros!). Largest λ = v<super>T</super>u if &gt; 0, else 0.'
])

qbox('WQ4 PDF • Q12 &amp; L10c/L10d', [
    ('<b>[WQ4-Q12]</b> Consider A<sub>6×3</sub> and B<sub>3×6</sub>; claim: non-zero EVs of AB are {3, 2, 7, 8}. S1: EVs of BA must be all 0. S2: AB cannot have &gt; 3 non-zero EVs.',
     '<b>S2 TRUE, S1 FALSE (Option B)!</b> BA is 3×3 so max 3 non-zero EVs ⇒ AB can have at most 3 non-zero EVs (claim is impossible!).'),
    ('<b>[L10c &amp; GATE 2018]</b> (a) If char eq of A is λ<sup>2</sup>−4λ+3 = 0, express A<sup>−1</sup> in terms of A &amp; I. (b) Find all EVs of u·v<sup>T</sup> where u=[1,2,3]<sup>T</sup>, v=[2,0,1]<sup>T</sup>.',
     '(a) A(A−4I)=−3I ⇒ <b>A<sup>−1</sup> = (1/3)(4I − A)</b>. (b) v<sup>T</sup>u = 1(2)+2(0)+3(1) = 5 ⇒ EVs = <b>{5, 0, 0}</b>!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 13: LU DECOMPOSITION
# ══════════════════════════════════════════════════════════════
head('13 | Module 1C  •  [L11a]', 'LU Decomposition: Shortcut Method &amp; When It Fails')
bullets([
    '<b>Definition:</b> Square A = LU, jahan <b>L</b> unit lower triangular (diagonal=1) aur <b>U</b> upper triangular (REF). <b>Exist condition:</b> Bina kisi <b>row swap</b> ke REF ban sake! (Parametric fail: R<sub>3</sub> ← R<sub>3</sub> − (b/a)R<sub>2</sub> requires a ≠ 0; a=0 ⇒ row swap needed ⇒ LU fails!)',
    '<b>Sir’s Shortcut:</b> Sirf <b>R<sub>i</sub> ← R<sub>i</sub> + c·R<sub>j</sub></b> operations se REF banao (R<sub>i</sub> ka coeff=1, no swap/scale). Entry <b>L<sub>i</sub><sub>j</sub> mein opposite sign (−c)</b> daal do! (Agar bhool jao toh symbolic LU multiply karke equate karne wala long method fallback hai.)'
])
callout(
    '✓ Worked 3×3 LU Example [L11a]',
    'A = [[1,4,−3],[−2,8,5],[3,4,7]]. Ops: R<sub>2</sub> ← R<sub>2</sub>+<b>2</b>R<sub>1</sub>, R<sub>3</sub> ← R<sub>3</sub><b>−3</b>R<sub>1</sub>, R<sub>3</sub> ← R<sub>3</sub>+<b>½</b>R<sub>2</sub> ⇒ '
    '<b>L = [[1,0,0],[−2,1,0],[3,−½,1]]</b>, <b>U = [[1,4,−3],[0,16,−1],[0,0,15.5]]</b>. (Verify: −c signs strictly flipped!)',
    'ex'
)

qbox('Annotated Notes • L11a', [
    ('<b>[L11a Check]</b> Verify LU decomposition A = LU for the example above — kya product LU wapas exact A deta hai? Aur agar A = [[1,0,1],[a,a,b],[b,b,a]], kis value par LU (no row swap) fail hoga?',
     'NumPy check: <b>LU == A (EXACT!)</b>. Parametric matrix: pivot #2 = a ⇒ agar <b>a = 0</b>, row swap chahiye hoga ⇒ LU without row swaps fails!'),
    ('<b>[L11a Shortcut]</b> Agar R<sub>2</sub> ← R<sub>2</sub> − 4R<sub>1</sub> kiya hai REF mein, toh entry L<sub>21</sub> kya hogi: −4 ya +4?',
     '<b>+4</b> (opposite sign −c)! Kyunki A = LU mein reverse step wapas R<sub>2</sub> + 4R<sub>1</sub> karta hai.'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 14: SPECIAL MATRICES & PROOFS
# ══════════════════════════════════════════════════════════════
head('14 | Module 1C  •  [L11b]', 'All 14 Matrix Types &amp; Clean Classic GATE Proofs')
table(
    ['Matrix Type', 'Exact Definition', 'Key Exam Properties &amp; Subtleties'],
    [
        ['Identity / Inverse', 'AB = BA = I (square)', 'Square mein AB=I ⇒ BA=I (non-square mein full inverse NAHI hota!). (AB)<super>-1</super>=B<super>-1</super>A<super>-1</super>; CD=0 ⇏ C=0 ya D=0.'],
        ['Transpose A<super>T</super>', '(A<super>T</super>)<sub>i</sub><sub>j</sub> = A<sub>j</sub><sub>i</sub>', '(AB)<super>T</super>=B<super>T</super>A<super>T</super>; (A<super>T</super>)<super>-1</super>=(A<super>-1</super>)<super>T</super>; a·b = a<super>T</super>b.'],
        ['Triangular / Diagonal', 'L: i&lt;j → 0; U: i&gt;j → 0', 'Diagonal &amp; Zero dono U AND L hain! Product of L×L is L, U×U is U. Diagonal entries zero ho sakte hain.'],
        ['Symmetric (A<super>T</super>=A)', 'Square, real', 'Any A (rect too): AA<super>T</super>, A<super>T</super>A symmetric! Any sq A = ½(A+A<super>T</super>) + ½(A−A<super>T</super>). Sym A,B ⇒ ABA sym! A<super>-1</super> sym ⇔ A sym.'],
        ['Skew-Symmetric', 'A<super>T</super> = −A (square)', 'Main diagonal = 0! Odd n ⇒ det=0. <b>x<super>T</super>Ax = 0 ∀ x</b> (s=s<super>T</super>=−s ⇒ s=0!). λ = 0 or purely imag.'],
        ['Orthogonal (Q)', 'Q<super>T</super>Q = QQ<super>T</super> = I', 'Cols/rows orthonormal! Q<super>-1</super>=Q<super>T</super>; |det|=1; preserves norm &amp; angles.'],
        ['Idempotent', 'A<super>2</super> = A (square)', 'A<super>n</super>=A ∀ n≥1; λ∈{0,1}; Trace=Rank. <b>Only 1</b> matrix is both idempotent &amp; invertible: <b>I</b>! (AB=A, BA=B ⇒ both idemp!).'],
        ['Involutory', 'A<super>2</super> = I ⇔ A = A<super>-1</super>', 'Orthogonal+Sym ⇒ Involutory! Commuting involutory ⇒ AB involutory. A involutory ⇔ (A+I)/2 idemp. Even power=I, odd=A.'],
        ['Nilpotent', 'N<super>k</super> = 0 (some k≥1)', 'All λ=0, Trace=0, det=0. Not invertible (except 0); I−N is invertible.'],
        ['Hermitian / Skew-H', 'A<super>θ</super> = A / −A', '(kA)<super>θ</super>=k&#773;A<super>θ</super>. Herm: real diag, real λ; AB Herm ⇔ AB=BA! Skew-H: diag 0/pure imag; A skew-H ⇔ iA Herm.'],
    ],
    [32*mm, 34*mm, 104*mm]
)
callout(
    '✓ Clean 1-Line Proof (Fixing Old Notes!)',
    '<b>If AB = A and BA = B ⇒ A and B are Idempotent:</b> &nbsp; <b>A = AB = A(BA) = (AB)A = AA = A<super>2</super></b>! Bilkul symmetrically: <b>B = BA = B(AB) = (BA)B = BB = B<super>2</super></b>! Done in 1 line!',
    'ex'
)
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L11b', [
    ('<b>[L11b Check]</b> Kitni 3×3 matrices hain jo <i>idempotent</i> (A<sup>2</sup>=A) AUR <i>invertible</i> dono hain?',
     'Sirf <b>1 matrix: I<sub>3</sub></b>! Proof: A(A−I)=0 aur A<sup>−1</sup> exist kare toh A−I=0 ⇒ A=I.'),
    ('<b>[L11b Complex]</b> (a) Diagonal entries of Skew-Hermitian matrix kaisi hongi? (b) If A, B Hermitian, kab AB Hermitian hoga?',
     '(a) <b>Purely imaginary or 0</b> (a+ib = −(a−ib) ⇒ a=0). (b) Iff <b>AB = BA</b> (they commute)!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 15: VECTOR SPACES & SUBSPACES
# ══════════════════════════════════════════════════════════════
head('15 | Module 2A  •  [New-L1A, New-L1B, L11a]', 'Vector Spaces, Subspaces, Span &amp; Basis (With Sir’s Sneakiest Traps)')
story.append(P('GATE DA mein Sir sirf <b>real vector spaces (over R)</b> par focus karte hain. 8 formal axioms mein se practical check ke liye <b>2 closure conditions</b> kaafi hain: (1) <b>u+v ∈ V</b> (addition), (2) <b>c·u ∈ V ∀ c ∈ R</b> (scalar mult). Consequence: <b>0 ∈ V</b> zaroori hai — par <i>sirf 0 hona sufficient NAHI hai!</i> (Proof vs Disproof rule: 1 counterexample disproves; examples kabhi prove nahi karte!)'))
bullets([
    '<b>All 4 Possible Subspaces of R<super>3</super>:</b> (1) {0} (dim 0), (2) Line through origin (dim 1), (3) Plane through origin (dim 2), (4) R<super>3</super> itself (dim 3).',
    '<b>Non-Examples (GATE DA 2024 MSQ &amp; IIT JAM 2014):</b> Ax=b (b≠0, shifted affine set), y=2x+2, Upper half-plane (y≥0), First quadrant (x≥0, y≥0), α<super>2</super>v<sub>1</sub> + β<super>2</super>v<sub>2</sub> (negative scalar −1 fail!), strict inequality (a<sub>1</sub> &lt; a<sub>2</sub> → 0 fail!).',
    '<b>Union vs Intersection:</b> U<sub>1</sub> ∩ U<sub>2</sub> <b>ALWAYS</b> a subspace. U<sub>1</sub> ∪ U<sub>2</sub> subspace <b>iff</b> U<sub>1</sub> ⊆ U<sub>2</sub> or U<sub>2</sub> ⊆ U<sub>1</sub> (x-axis ∪ y-axis mein (1,0)+(0,1)=(1,1) bahar!).',
    '<b>Dim of Vector vs Dim of VS Trap:</b> span{(2,3)<super>T</super>} is a 1D subspace of R<super>2</super> (NOT R<super>1</super>!); span{(1,0,0),(0,1,0)} is a 2D subspace of R<super>3</super> (NOT R<super>2</super>!).'
])
callout(
    'TRAP  |  Three Sneaky Vector Space Traps Straight from Transcripts [New-L1A, New-L1B, L11a]',
    '<b>1. Scaling OK, Addition FAILS:</b> S = {(a,b) : ab ≥ 0} (Q1 ∪ Q3) contains 0 and passes c·v! <b>Par (2,2) + (−3,−1) = (−1,1)</b> jahan ab = −1 &lt; 0 ⇒ <b>NOT a VS!</b><br/>'
    '<b>2. Redundant Dependent Vector Trap:</b> k<sub>1</sub>(1,2,3)<super>T</super> + k<sub>2</sub>(2,4,6)<super>T</super> with k<sub>1</sub> ∈ R and <b>k<sub>2</sub> ≥ 0</b> — <b>IS IT A VS? YES!!</b> Kyunki (2,4,6) redundant multiple hai (1,2,3) ka — k<sub>2</sub> = 0 rakh do aur k<sub>1</sub> ∈ R poori line bana dega!<br/>'
    '<b>3. Subspace Basis Trap:</b> W subspace of V ⇒ dim(W) ≤ dim(V) (TRUE). <i>“Some subset of basis B of V is a basis of W”</i> = <b>FALSE!</b> Counterexample: V=R<super>2</super>, B={e<sub>1</sub>,e<sub>2</sub>}, W = slanted line y=x!',
    'trap'
)

qbox('Annotated Notes • New-L1A/L1B (GATE DA 2024 MSQ)', [
    ('<b>[GATE DA 2024 MSQ / New-L1B]</b> Kaunse sets Vector Space hain? (a) Solns of Ax = 0. (b) Solns of Ax = b (b≠0). (c) {α<sup>2</sup>v<sub>1</sub> + β<sup>2</sup>v<sub>2</sub>} (LI v<sub>1</sub>,v<sub>2</sub>). (d) {(x,y) : x≥0, y≥0}.',
     '<b>Only (a) Ax = 0!</b> (b) lacks 0; (c) &amp; (d) fail scalar mult by −1!'),
    ('<b>[New-L1A/L1B Traps]</b> (a) Is S = {(x,y) : xy ≥ 0} a VS? (b) Is {k<sub>1</sub>(1,2,3)<sup>T</sup> + k<sub>2</sub>(2,4,6)<sup>T</sup> : k<sub>1</sub>∈R, k<sub>2</sub>≥0} a VS?',
     '(a) <b>NO</b> ((2,2)+(−3,−1)=(−1,1) fails addition!). (b) <b>YES!</b> (2,4,6)=2(1,2,3) redundant hai — k<sub>2</sub>=0 rakh ke k<sub>1</sub>∈R poori line dega!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 16: FOUR FUNDAMENTAL SUBSPACES
# ══════════════════════════════════════════════════════════════
head('16 | Module 2A  •  [L4, L11a]', 'The Four Fundamental Subspaces of A<sub>m×n</sub> (Rank r)')
story.append(diag_four_subspaces())
story.append(Spacer(1, 2))
table(
    ['Subspace', 'Lives In', 'Dim', 'How to Compute Basis (Exact Recipe)'],
    [
        ['<b>Col(A)</b>', 'R<super>m</super>', 'r', 'REF se pivot col indices lo → <b>ORIGINAL A</b> ke woh columns uthao (R ke cols NAHI!).'],
        ['<b>Null(A)</b>', 'R<super>n</super>', 'n − r', 'REF mein Ax = 0 solve karo (free vars 1/0 trick).'],
        ['<b>Row(A) = Col(A<super>T</super>)</b>', 'R<super>n</super>', 'r', 'REF / RREF ki <b>non-zero rows</b> (row ops Row(A) preserve karte hain!).'],
        ['<b>Null(A<super>T</super>) (Left Null)</b>', 'R<super>m</super>', 'm − r', 'y<super>T</super>A = 0 ⇔ <b>A<super>T</super>y = 0</b> solve karo (free vars 1/0 trick).'],
    ],
    [38*mm, 16*mm, 18*mm, 98*mm]
)
bullets([
    '<b>Effect of EROs on A [L4, L11a]:</b> <b>Row(A)</b> &amp; <b>Null(A)</b> = UNCHANGED. <b>Col(A)</b> = CHANGED. <b>Left Null Space Null(A<super>T</super>)</b> = <b>CHANGED!</b> (Kyunki A par EROs = A<super>T</super> par <b>ECOs</b>, aur ECOs Null space badal dete hain! E.g. [[1,1],[0,0]] → C<sub>2</sub>←C<sub>2</sub>−C<sub>1</sub> → [[1,0],[0,0]] changes Null from span{(1,−1)} to span{(0,1)}!)',
    '<b>Unique Solution Subspace Trap [L11a]:</b> “Null(A)={0} ⇒ Ax=b has unique soln” = <b>FALSE!</b> (No soln ho sakta hai!). Sahi: Null(A)={0} <b>AND</b> b ∈ Col(A).',
    '<b>Quick Checks [L4]:</b> (1) m=n ⇒ Row(A)=Col(A)? <b>FALSE</b> ([[1,1],[0,0]]), sirf dims equal! (2) A &amp; cA (c≠0) share all 4 subspaces? <b>TRUE</b>; converse (same 4 ⇒ A=cB)? <b>FALSE</b> (koi bhi 2 alag invertible 2×2!). (3) n×n matrix ka Left Null = R<super>n</super> ⇒ A = 0!'
])
callout(
    '✓ Worked 4-Subspace Numerical',
    'A = [[1, 2, 4], [2, 4, 8]] (2×3) → REF [[1, 2, 4], [0, 0, 0]] (r=1). • Col(A): span{[1,2]<super>T</super>} (dim 1 in R<super>2</super>). • Row(A): span{[1,2,4]<super>T</super>} (dim 1 in R<super>3</super>). • Null(A): span{[−2,1,0]<super>T</super>, [−4,0,1]<super>T</super>} (dim 2 in R<super>3</super>, check dot=0!). • Null(A<super>T</super>): span{[−2,1]<super>T</super>} (dim 1 in R<super>2</super>, check dot=0!).',
    'ex'
)

qbox('Annotated Notes • L4 &amp; L11a', [
    ('<b>[L4 Conceptual]</b> (a) 3×4 matrix ka Null(A) ek 2D plane hai aur Col(A) ek 1D line — possible? (b) n×n matrix ka Left Null Space = R<sup>n</sup> ⇒ Col(A) = ?',
     '(a) <b>FALSE!</b> (1 + 2 = 3 ≠ 4, violates Rank-Nullity!). (b) nullity(A<sup>T</sup>)=n ⇒ rank=0 ⇒ A=0 ⇒ <b>Col(A) = {0}</b>!'),
    ('<b>[L4 &amp; L11a EROs]</b> A par EROs lagane se kaunse 2 subspaces change hote hain? Aur agar C = [A | new col], toh Col(A) vs Col(C)?',
     '<b>Col(A) aur Null(A<sup>T</sup>) change hote hain!</b> (Row(A) aur Null(A) unchanged.) Second: <b>Col(A) ⊆ Col(C)</b> (and Null(C<sup>T</sup>) ⊆ Null(A<sup>T</sup>)!).'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 17: MATRIX PRODUCT SUBSPACES & SYLVESTER
# ══════════════════════════════════════════════════════════════
head('17 | Module 2A  •  [L4 + Core Theorems]', 'Matrix Product Subspaces, A<super>T</super>A Theorem &amp; Sylvester Bound')
bullets([
    '<b>Col(AB) ⊆ Col(A)</b> (kyunki (AB)y = A(By) ∈ Col(A)); equality jab <b>B invertible</b>. &nbsp;&nbsp; <b>Null(B) ⊆ Null(AB)</b>; equality jab <b>A invertible</b>.',
    '<b>A<super>T</super>A Theorem (over R):</b> Null(A<super>T</super>A) = Null(A) (Proof: A<super>T</super>Ax=0 ⇒ x<super>T</super>A<super>T</super>Ax = ‖Ax‖<super>2</super> = 0 ⇒ Ax=0!). So <b>Rank(A<super>T</super>A) = Rank(AA<super>T</super>) = Rank(A) = Rank(A<super>T</super>)</b>! Also Row(A) ∩ Null(A) = {0}.',
    '<b>Sylvester Rank Inequality:</b> For A<sub>m×k</sub>, B<sub>k×n</sub>: <b>Rank(A) + Rank(B) − k ≤ Rank(AB) ≤ min(Rank(A), Rank(B))</b>. (E.g. A<sub>3×5</sub> rank 3, B<sub>5×2</sub> rank 2 ⇒ 0 ≤ Rank(AB) ≤ 2!)'
])
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L4 &amp; Sylvester', [
    ('<b>[L4 Proof Check]</b> Agar B invertible hai, toh Col(AB) = Col(A) kyun hota hai?',
     'Col(AB) ⊆ Col(A) hamesha true. Reverse: A = (AB)B<sup>−1</sup> ⇒ Col(A) ⊆ Col(AB) ⇒ <b>Col(AB) = Col(A)!</b>'),
    ('<b>[Sylvester Check]</b> A is 4×5 (rank 4) and B is 5×3 (rank 3). Find exact range of possible values for Rank(AB).',
     'Lower = 4 + 3 − 5 = <b>2</b>; Upper = min(4, 3) = <b>3</b> ⇒ <b>Rank(AB) ∈ {2, 3}</b>!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 18: LINEAR TRANSFORMATIONS INTRO & TRAPS
# ══════════════════════════════════════════════════════════════
head('18 | Module 2B  •  [L7, L8, New-L3B]', 'Linear Transformations: Definition, Rubber-Sheet Geometry &amp; Non-Linear Traps')
formula('T(c·u) = c·T(u)   AND   T(u + v) = T(u) + T(v)     ⇔     T(c<sub>1</sub>u + c<sub>2</sub>v) = c<sub>1</sub>T(u) + c<sub>2</sub>T(v)')
bullets([
    '<b>Aliases &amp; Geometry:</b> Linear map = linear function = LT. 3B1B rubber-sheet intuition: grid lines <b>straight &amp; parallel</b> rahengi, evenly spaced, aur <b>origin fixed</b>! Allowed: stretch, compress, rotate, reflect.',
    '<b>Origin Trap [L7, L8]:</b> T(0) = 0 ALWAYS true (put c ≠ 1 in T(c·0) = c·T(0)). <b>Trap:</b> “T(x) = 0 ⇒ x = 0” is <b>FALSE</b> in general (x=0 ek soln hai, akela soln hona zaroori nahi — cols LD hon toh non-trivial solns bhi honge!).',
    '<b>Formula Short Trick:</b> R<super>n</super> → R<super>m</super> formula linear hai <b>iff</b> har output entry input vars ka pure linear combo ho with <b>NO non-zero constant term</b> (ek entry 0 hona allowed hai, e.g. (x,y,0)!).'
])
table(
    ['✓ Valid Linear Transformations Tested', '✗ Non-Linear Traps &amp; Sir’s Exact Counterexamples'],
    [
        ['T(x,y,z) = (x, y, 0) — projection (0 entry OK!)', '<b>Shifts / Constants:</b> (x<sub>1</sub>−x<sub>2</sub>, x<sub>1</sub>+x<sub>2</sub>, 1) or (x+1, y) or (1,1,1) — fails T(0)=0 &amp; both axioms!'],
        ['T(x<sub>1</sub>,x<sub>2</sub>,x<sub>3</sub>) = 2x<sub>2</sub> − 5x<sub>3</sub> (R<super>3</super>→R scalar)', '<b>Roots / Powers:</b> (y, x<super>1/3</super>) — u=(8,2), v=(27,3) fails additivity (35<super>1/3</super>≠5) &amp; scaling!'],
        ['T(x,y) = (2x, 2y) scaling; (−y, x) 90° rotation', '<b>Product of vars:</b> Terms with x·y fail linearity!'],
        ['T(x,y) = (x+y, x−y); (−x, y) y-axis reflect', '<b>Absolute value (|x|, |y|):</b> <b>FAILS BOTH!</b> Neg c=−3 fails scaling; (−2,3)+(2,4) fails additivity!'],
        ['T(v) = 0 (“dumb LT” → zero matrix); T(u)=Au', '<b>Trig:</b> sin(x) fails both scaling &amp; additivity.'],
    ],
    [76*mm, 94*mm]
)

qbox('LT HW PDF • Q3, Q5 &amp; L7', [
    ('<b>[LT-HW Q3(A)]</b> If T: R<sup>n</sup>→R<sup>n</sup> is linear and T(e<sub>1</sub>) = T(e<sub>2</sub>), then does T(x) = 0 have infinitely many solutions?',
     '<b>TRUE!</b> T(e<sub>1</sub> − e<sub>2</sub>) = T(e<sub>1</sub>) − T(e<sub>2</sub>) = 0, jahan e<sub>1</sub>−e<sub>2</sub> ≠ 0 ⇒ non-trivial null vector exists ⇒ ∞ solutions!'),
    ('<b>[LT-HW Q5 &amp; L7]</b> Check linear? (a) T(x,y,z) = (y−1, 4x+z, x). (b) T(x,y) = (|x|, |y|).',
     '(a) <b>NOT linear</b> (constant −1 violates T(0)=0!). (b) <b>NOT linear — fails BOTH</b> scaling (c&lt;0) &amp; additivity!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 19: STANDARD MATRIX, COMPOSITION, 1-1 / ONTO
# ══════════════════════════════════════════════════════════════
head('19 | Module 2B  •  [L7, L8, L11b, New-L3C]', 'Standard Matrix, Composition, 1-1 / Onto / Bijective &amp; Rank-Nullity')
bullets([
    '<b>Standard Matrix A (T: R<super>n</super> → R<super>m</super>):</b> Dimension trap — A is <b>m × n</b> (NOT n×m! e.g. R<super>5</super>→R<super>4</super> is 4×5!). Do ways: (A) x<sub>1</sub>(col<sub>1</sub>)+…+x<sub>n</sub>(col<sub>n</sub>) decompose karo; (B) Basis images: <b>A = [T(e<sub>1</sub>) | T(e<sub>2</sub>) | … | T(e<sub>n</sub>)]</b>. Basis par T pata ho toh POORE space ke liye T uniquely fixed!',
    '<b>Composition (T ∘ S)(x) = T(S(x)):</b> S (mat B) pehle lagta hai, T (mat A) baad mein ⇒ matrix = <b>A·B</b> (reverse reading order!). Check compatibility: codomain(S) must match domain(T), warna T∘S undefined! Right inverse TU=I (square) ⇒ AB=I ⇒ A invertible.',
    '<b>Rank-Nullity for LT [L8, L11b]:</b> A<sub>7×5</sub> (R<super>5</super>→R<super>7</super>), null space = line (nullity 1) ⇒ dim(Range) = 5−1 = <b>4</b> (subspace of <b>R<super>7</super></b>, NOT R<super>5</super>!). T: R<super>7</super>→R<super>9</super> (9×7), Range dim=3 ⇒ nullity = 7−3 = <b>4</b>.'
])
table(
    ['Property', 'Equation T(x) = b', 'Matrix A<sub>m×n</sub> &amp; Pivots', 'Shape Condition (m×n)'],
    [
        ['<b>1-1 (Injective)</b>', 'At most 1 soln (0 or 1)', 'Cols LI (Null={0}); pivot in <b>every col</b> (r = n)', 'Requires <b>m ≥ n</b>. Wide (m&lt;n) <b>NEVER 1-1!</b>'],
        ['<b>Onto (Surjective)</b>', 'At least 1 soln ∀ b', 'Cols span R<super>m</super>; pivot in <b>every row</b> (r = m)', 'Requires <b>n ≥ m</b>. Tall (m&gt;n) <b>NEVER onto!</b>'],
        ['<b>Bijective</b>', 'Exactly 1 soln ∀ b', 'Cols = basis of R<super>m</super>; pivot every row &amp; col', 'Requires <b>m = n</b>! Square: <b>1-1 ⇔ Onto!</b>'],
    ],
    [30*mm, 34*mm, 56*mm, 50*mm]
)
# (flow naturally — no orphan page!)

qbox('LT HW PDF • Q1, Q6, Q8, Q13, Q15, Q18', [
    ('<b>[LT-HW Q1]</b> S: R<sup>2</sup>→R<sup>3</sup>, T: R<sup>3</sup>→R<sup>4</sup> are LTs. Which MUST be true of T∘S? (A) 1-1 (B) not defined (C) onto (D) not onto (E) not 1-1.',
     '<b>D: It is not onto!</b> T∘S: R<sup>2</sup>→R<sup>4</sup> has 4×2 matrix (m=4 &gt; n=2) ⇒ tall matrix <b>NEVER onto</b>!'),
    ('<b>[LT-HW Q6 &amp; Q13]</b> Which is NOT a condition for T: R<sup>n</sup>→R<sup>m</sup> to be onto? (A) cols span R<sup>m</sup> (B) pivot in every row (C) Null(A)={0} (D) Ax=b consistent ∀ b.',
     '<b>C!</b> Null(A)={0} is the condition for <b>1-1</b>, NOT onto! (Note Q13: T 1-1 ⇔ T(x)=0 implies x=0 ⇒ <b>Both I &amp; II TRUE</b>.)'),
    ('<b>[LT-HW Q8, Q15, Q18]</b> (a) T<sub>A</sub>: R<sup>3</sup>→R<sup>3</sup>, A=[[1,2,−1],[−3,−4,2],[5,2,3]] onto? (b) T(0,1,0)=(1,2,−1)<sup>T</sup>, range=plane ⇒ Q15 opt? (c) T(1,0)=(1,2), T(1,1)=(−1,1) ⇒ find A.',
     '(a) det(A)=8≠0 ⇒ rank=3 ⇒ <b>YES onto!</b> (b) <b>Option D</b> (only rank 2 AND col<sub>2</sub>=[1,2,−1]<sup>T</sup>!). (c) T(0,1)=T(1,1)−T(1,0)=(−2,−1) ⇒ <b>A=[[1,−2],[2,−1]]</b>!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 19B: CHANGE OF BASIS — STEP-BY-STEP DEEP INTUITION
# ══════════════════════════════════════════════════════════════
head('19B | Module 2B [CORE]  •  [L6 PDF p.12–30]', 'Change of Coordinates Matrix (B → C): Step-by-Step Intuition &amp; Golden Rule')
story.append(P('<i>Kyun alag se yeh section?</i> Lecture 6 (Change of Basis) missing-caption list mein tha, isliye ab ise <b>bilkul ground zero se</b> (step-by-step) samajhte hain — taaki direction wala trap kabhi galat na ho!'))

h2('Step 1 — Basic Baat Samajh: Vector Same, Coordinate System Badla!')
bullets([
    'Maano do bases hain: <b>B = {b<sub>1</sub>, b<sub>2</sub>}</b> aur <b>C = {c<sub>1</sub>, c<sub>2</sub>}</b>. Vector <b>b<sub>1</sub></b> original vector space mein ek hi arrow hai — par use alag-alag bases mein likhne ke numbers alag hote hain!',
    'Apni hi basis <b>B</b> mein: <b>[b<sub>1</sub>]<sub>B</sub> = [1, 0]<sup>T</sup></b> aur <b>[b<sub>2</sub>]<sub>B</sub> = [0, 1]<sup>T</sup></b> (kyunki b<sub>1</sub> = 1·b<sub>1</sub> + 0·b<sub>2</sub>!).',
    'Lekin wahi vector <b>b<sub>1</sub></b> ko basis <b>C</b> mein likho toh: <b>[b<sub>1</sub>]<sub>C</sub> = [x, y]<sup>T</sup></b>, jahan <b>b<sub>1</sub> = x·c<sub>1</sub> + y·c<sub>2</sub></b>!',
    '<b>Standard Basis Link (Sir’s L6 p.23–24):</b> Agar basis vectors ko columns mein stack karke matrix B = [b<sub>1</sub> | b<sub>2</sub>] banao, toh <b>v<sub>std</sub> = B·[v]<sub>B</sub></b> (<i>B → std</i>), aur invert karke <b>[v]<sub>B</sub> = B<sup>−1</sup>·v<sub>std</sub></b> (<i>std → B</i>)!'
])

h2('Step 2 — Matrix ka Logic: P<sub>C←B</sub> ke Columns mein Kya Aayega?')
story.append(P('Humein <b>B se C mein</b> coordinates convert karne hain: <b>[v]<sub>C</sub> = P<sub>C←B</sub> · [v]<sub>B</sub></b>. Do identical derivations (L6 p.27–30):'))
bullets([
    '<b>Algebraic Proof (Via Standard Basis):</b> v<sub>std</sub> = B·[v]<sub>B</sub> = C·[v]<sub>C</sub> ⇒ <b>[v]<sub>C</sub> = (C<sup>−1</sup> B) · [v]<sub>B</sub></b>! Notice right-to-left: pehle <b>B</b> (<i>B → std</i>), phir <b>C<sup>−1</sup></b> (<i>std → C</i>)!',
    '<b>Direct Column Proof (Plug in v = b<sub>j</sub>!):</b> Jab v = b<sub>1</sub> daalo, toh [b<sub>1</sub>]<sub>B</sub> = [1, 0]<sup>T</sup> ⇒ P<sub>C←B</sub> · [1, 0]<sup>T</sup> = <b>1st column of P<sub>C←B</sub></b> = [b<sub>1</sub>]<sub>C</sub>! Isi tarah 2nd column = [b<sub>2</sub>]<sub>C</sub>!'
])
formula('GOLDEN RULE:   P<sub>destination ← source</sub> = C<sup>−1</sup> B = [  [source basis vectors]<sub>destination</sub>  ]')

callout(
    'TRAP  |  Exam ka #1 Opposite-Direction Mistake!',
    'Agar question kahe: <i>“P<sub>C←B</sub> = [ [c<sub>1</sub>]<sub>B</sub>  |  [c<sub>2</sub>]<sub>B</sub> ]”</i> → <b>FALSE!!</b><br/>'
    'Kyunki columns mein <b>C ke basis vectors, B ke coordinates mein</b> hain — woh actually <b>P<sub>B←C</sub> = B<sup>−1</sup> C</b> (ulta conversion: C → B!) hai!<br/>'
    '<b>Chhota Self-Test:</b> P<sub>B←C</sub> ke columns mein kya aayega? [b<sub>1</sub>]<sub>C</sub> ya [c<sub>1</sub>]<sub>B</sub>? → <b>[c<sub>1</sub>]<sub>B</sub>, [c<sub>2</sub>]<sub>B</sub>!</b> (Source C andar, destination B subscript mein!)',
    'trap'
)

callout(
    '✓ Concrete Worked Numerical (NumPy Verified!)',
    'Let <b>B = {b<sub>1</sub>=(1,1), b<sub>2</sub>=(1,−1)}</b>, <b>C = {c<sub>1</sub>=(1,0), c<sub>2</sub>=(1,1)}</b>, and given <b>[v]<sub>B</sub> = [2, 1]<sup>T</sup></b>. Find [v]<sub>C</sub>!<br/>'
    '• <b>Way 1 (Column Rule):</b> b<sub>1</sub> = (1,1) = 0·c<sub>1</sub> + 1·c<sub>2</sub> ⇒ [b<sub>1</sub>]<sub>C</sub> = [0, 1]<sup>T</sup>. b<sub>2</sub> = (1,−1) = 2·c<sub>1</sub> − 1·c<sub>2</sub> ⇒ [b<sub>2</sub>]<sub>C</sub> = [2, −1]<sup>T</sup>.<br/>'
    '  So <b>P<sub>C←B</sub> = [[0, 2], [1, −1]]</b>! Check via formula: C<sup>−1</sup>B = [[1,−1],[0,1]][[1,1],[1,−1]] = <b>[[0, 2], [1, −1]]</b>!<br/>'
    '• <b>Convert [v]<sub>B</sub> = [2, 1]<sup>T</sup>:</b> [v]<sub>C</sub> = [[0, 2], [1, −1]]·[2, 1]<sup>T</sup> = <b>[2, 1]<sup>T</sup></b>! (Verify: v<sub>std</sub> = 2b<sub>1</sub>+b<sub>2</sub> = (3,1); 2c<sub>1</sub>+c<sub>2</sub> = (3,1) ✓!)<br/>'
    '• <b>Reverse Check (P<sub>B←C</sub> = B<sup>−1</sup>C):</b> c<sub>1</sub> = 0.5b<sub>1</sub>+0.5b<sub>2</sub>, c<sub>2</sub> = 1b<sub>1</sub>+0b<sub>2</sub> ⇒ <b>P<sub>B←C</sub> = [[0.5, 1], [0.5, 0]]</b> (= P<sub>C←B</sub><sup>−1</sup>!).',
    'ex'
)

qbox('Annotated Notes • L6 Change of Basis PDF (p.12–30)', [
    ('<b>[Direction Test T/F]</b> True or False: Change-of-coordinates matrix P<sub>C←B</sub> (converting B → C) equals [ [c<sub>1</sub>]<sub>B</sub>  |  [c<sub>2</sub>]<sub>B</sub> ].',
     '<b>FALSE!</b> Golden Rule: P<sub>dest←src</sub> = [[src basis]<sub>dest</sub>]. Isliye P<sub>C←B</sub> = <b>[[b<sub>1</sub>]<sub>C</sub> | [b<sub>2</sub>]<sub>C</sub>] = C<sup>−1</sup>B</b>! Diya hua matrix actually P<sub>B←C</sub> hai!'),
    ('<b>[L6 p.23–29]</b> Given B = [b<sub>1</sub> | b<sub>2</sub>] and W = [w<sub>1</sub> | w<sub>2</sub>] in std coords, if a = B·c = W·d, express d in terms of c!',
     '<b>d = W<sup>−1</sup> B · c</b> (W<sup>−1</sup>B converts coordinates from basis B to basis W!).'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 20: [CORE] LT W.R.T. ARBITRARY BASES — ALL 2-WAY APPROACHES
# ══════════════════════════════════════════════════════════════
head('20 | Module 2B [CORE]  •  [L9, L11b, New-L3C]', 'Linear Transformation w.r.t. Arbitrary Bases (B<sub>1</sub> → B<sub>2</sub>): ALL 2-Way Approaches!')
story.append(P('Yeh section tumne specifically poocha tha — aur yeh GATE DA / IIT interviews ka sabse technical topic hai! Goal: ek aisi single matrix <b>M</b> dhoondhna such that:'))
formula('[T(x)]<sub>B2</sub> = M · [x]<sub>B1</sub>     (Coordinate Trap: T ke andar x STANDARD mein hai; M ko input [x]<sub>B1</sub> chahiye!)')
story.append(diag_lt_2way())
story.append(Spacer(1, 3))

table(
    ['Aspect', 'Method 1: Change-of-Basis Sandwich', 'Method 2: Basis-Image Coordinate Columns'],
    [
        ['<b>Exact Formula</b>', '<b>M = B<sub>2</sub><super>-1</super> · A · B<sub>1</sub></b>', '<b>M = [ [T(b<sub>1</sub>)]<sub>B2</sub> | [T(b<sub>2</sub>)]<sub>B2</sub> | … | [T(b<sub>n</sub>)]<sub>B2</sub> ]</b>'],
        ['<b>Derivation / Why It Works</b>', '1. x<sub>std</sub> = B<sub>1</sub>[x]<sub>B1</sub> (B<sub>1</sub>→std)<br/>2. T(x)<sub>std</sub> = A·B<sub>1</sub>[x]<sub>B1</sub> (apply T)<br/>3. [T(x)]<sub>B2</sub> = B<sub>2</sub><super>-1</super>(A·B<sub>1</sub>[x]<sub>B1</sub>) (std→B<sub>2</sub>)', '<b>2 proofs:</b> (i) AB<sub>1</sub> = [T(b<sub>1</sub>)…T(b<sub>n</sub>)], so left-mult by B<sub>2</sub><super>-1</super> converts each col to B<sub>2</sub> coords! (ii) Plug x = b<sub>j</sub>: [b<sub>j</sub>]<sub>B1</sub> = e<sub>j</sub> ⇒ M·e<sub>j</sub> = col<sub>j</sub>(M) = [T(b<sub>j</sub>)]<sub>B2</sub>!'],
        ['<b>Step-by-Step Recipe</b>', '1. Std matrix A likho.<br/>2. B<sub>1</sub>, B<sub>2</sub> cols mein stack karo.<br/>3. B<sub>2</sub><super>-1</super> compute karke B<sub>2</sub><super>-1</super>·A·B<sub>1</sub> multiply karo.', '1. Har b<sub>j</sub> ∈ B<sub>1</sub> par T lagao → T(b<sub>j</sub>).<br/>2. Har T(b<sub>j</sub>) ko B<sub>2</sub> ke LC mein likho (inspection ya solve).<br/>3. Un coeffs ko columns of M mein stack karo!'],
        ['<b>Kab Fast / Zaroori?</b>', 'Mechanical plug-and-chug jab A, B<sub>1</sub>, B<sub>2</sub> std coords mein given hon aur B<sub>2</sub><super>-1</super> easy ho (2×2!).', '<b>FASTER</b> jab B<sub>2</sub> 3×3 ho (inversion bacha!)<br/><b>ONLY WAY</b> jab Method 1 FAIL ho jaaye (neeche dekho)!'],
    ],
    [28*mm, 68*mm, 74*mm]
)

callout(
    'TRAP  |  When Method 1 FAILS &amp; Method 2 is ESSENTIAL! [L9, L11b]',
    '<b>1. Abstract Bases (no standard coords):</b> E.g. T(u<sub>1</sub>)=u<sub>1</sub>, T(u<sub>2</sub>)=u<sub>3</sub>, T(u<sub>3</sub>)=u<sub>4</sub>, T(u<sub>4</sub>)=u<sub>2</sub> on orthonormal basis {u<sub>1</sub>..u<sub>4</sub>}. A aur u<sub>i</sub> diye hi nahi — Method 1 impossible! Method 2 seedha <b>M = [e<sub>1</sub> | e<sub>3</sub> | e<sub>4</sub> | e<sub>2</sub>]</b> de deta hai in 2 seconds!<br/>'
    '<b>2. Non-Square B<sub>2</sub> (B<sub>2</sub><super>-1</super> does NOT exist — student Bacchu Paul’s doubt in [L11b]!):</b> Agar W ek 2D subspace ho R<super>5</super> ke andar (B<sub>2</sub> is 5×2!), toh B<sub>2</sub><super>-1</super> exist nahi karta! Method 2 se v = c<sub>1</sub>v<sub>1</sub> + c<sub>2</sub>v<sub>2</sub> directly solve karke coords [c<sub>1</sub>, c<sub>2</sub>]<super>T</super> nikaalte hain!',
    'trap'
)

callout(
    '✓ 2-Way Verification for Transforming a Specific Vector x = [2, 3]<super>T</super> [L9]',
    '<b>• Way 1 (Direct, bina M ke):</b> Pehle std mein T(2,3) = (5, −1, 6) nikalo → phir B<sub>2</sub>={(1,1,0),(1,−1,0),(0,0,1)} ke terms mein likho: 2(1,1,0)+3(1,−1,0)+6(0,0,1) ⇒ <b>[2, 3, 6]<super>T</super></b>.<br/>'
    '<b>• Way 2 (Using M):</b> Pehle x=[2,3]<super>T</super> ko [x]<sub>B1</sub> = [5/2, 1/2]<super>T</super> mein badlo → phir M·[x]<sub>B1</sub> = [[1,−1],[1,1],[2,2]]·[5/2, 1/2]<super>T</super> = <b>[2, 3, 6]<super>T</super></b>! Exact match!',
    'ex'
)

callout(
    '✓ Full Side-by-Side 2-Way Matrix-of-LT Numerical (NumPy Verified!)',
    'Given <b>T(x, y) = (x + 2y, 3x − y)</b>, source basis <b>B<sub>1</sub> = {(1, 0), (1, 1)}</b>, dest basis <b>B<sub>2</sub> = {(1, 1), (1, −1)}</b>.<br/>'
    '• <b>Method 1 (M = B<sub>2</sub><super>−1</super> A B<sub>1</sub>):</b> A = [[1,2],[3,−1]], B<sub>1</sub> = [[1,1],[0,1]], B<sub>2</sub><super>−1</super> = ½[[1,1],[1,−1]]. '
    'AB<sub>1</sub> = [[1,3],[3,2]] ⇒ M = ½[[1,1],[1,−1]]·[[1,3],[3,2]] = <b>[[2, 2.5], [−1, 0.5]]</b>!<br/>'
    '• <b>Method 2 (M = [[T(b<sub>1</sub>)]<sub>B2</sub> | [T(b<sub>2</sub>)]<sub>B2</sub>]):</b> T(1,0) = (1,3) = <b>2</b>(1,1) <b>− 1</b>(1,−1) ⇒ col 1 = [2, −1]<super>T</super>; '
    'T(1,1) = (3,2) = <b>2.5</b>(1,1) + <b>0.5</b>(1,−1) ⇒ col 2 = [2.5, 0.5]<super>T</super> ⇒ <b>M = [[2, 2.5], [−1, 0.5]]</b>! Exact match!',
    'ex'
)

qbox('Annotated Notes • L9 &amp; L11b (2-Way Practice!)', [
    ('<b>[L9 Abstract Basis]</b> Orthonormal basis B = {u<sub>1</sub>,u<sub>2</sub>,u<sub>3</sub>,u<sub>4</sub>}. T(u<sub>1</sub>)=u<sub>1</sub>, T(u<sub>2</sub>)=u<sub>3</sub>, T(u<sub>3</sub>)=u<sub>4</sub>, T(u<sub>4</sub>)=u<sub>2</sub>. Find [T]<sub>B</sub> (Method 1 ya Method 2?).',
     '<b>Method 2 only!</b> (u<sub>i</sub> unknown in std coords!) Columns = [T(u<sub>j</sub>)]<sub>B</sub> ⇒ <b>M = [e<sub>1</sub> | e<sub>3</sub> | e<sub>4</sub> | e<sub>2</sub>]</b> in 2 seconds!'),
    ('<b>[L11b Non-Square B<sub>2</sub>]</b> Suppose W is a 2D subspace of R<sup>5</sup> with basis B<sub>2</sub> (5×2). Can you write M = B<sub>2</sub><sup>−1</sup>AB<sub>1</sub>?',
     '<b>NO!</b> B<sub>2</sub> is 5×2 (non-square) ⇒ B<sub>2</sub><sup>−1</sup> doesn’t exist. Use <b>Method 2</b>: solve T(b<sub>j</sub>) = c<sub>1</sub>v<sub>1</sub> + c<sub>2</sub>v<sub>2</sub> directly for coords [c<sub>1</sub>, c<sub>2</sub>]<sup>T</sup>!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 21: SPECIAL LT CASES & MULTI-BASIS ARROWS
# ══════════════════════════════════════════════════════════════
head('21 | Module 2B  •  [L9, L11b, New-L3C]', 'Special Cases (B<sub>1</sub>=B<sub>2</sub>, T=I) &amp; Multi-Basis Arrow-Reversal Traps')
table(
    ['Special Case', 'Formula', 'Meaning / Exam Connection'],
    [
        ['<b>B<sub>1</sub> = B<sub>2</sub> = B</b> (T: V → V)', '<b>M = B<super>-1</super> A B</b> (denoted [T]<sub>B</sub>)', '<b>Similar Matrices!</b> Same LT relative to two bases — Diagonalization ka foundation!'],
        ['<b>B<sub>1</sub> ≠ B<sub>2</sub></b> (T: V → W)', '<b>M = B<sub>2</sub><super>-1</super> A B<sub>1</sub></b>', 'General equivalence form (B<sub>1</sub>, B<sub>2</sub> alag dimensions ke bhi ho sakte hain!).'],
        ['<b>T = I</b> (Identity LT)', '<b>[x]<sub>B2</sub> = B<sub>2</sub><super>-1</super> B<sub>1</sub> [x]<sub>B1</sub> = [[b<sub>1</sub>]<sub>B2</sub>…][x]<sub>B1</sub></b>', 'Pure <b>Change-of-Basis Matrix</b> from B<sub>1</sub> to B<sub>2</sub>!'],
    ],
    [42*mm, 62*mm, 66*mm]
)
story.append(diag_multibasis())
story.append(Spacer(1, 2))
callout(
    'TRAP  |  All 3 Multi-Basis Exam Cases (Arrow Direction Trap!) [L9, New-L3C]',
    '<b>Convention:</b> “Change-of-basis matrix S from X to Y” means <b>[v]<sub>Y</sub> = S·[v]<sub>X</sub></b>. Given A: C → D and S: B → C:<br/>'
    '• <b>Case 1 [New-L3C]:</b> T: V→V, A is B→B, S is C→B ⇒ C→C matrix is <b>S<super>-1</super> A S</b>.<br/>'
    '• <b>Case 2 [New-L3C]:</b> P is <b>E → D</b> (so D→E is P<super>-1</super>) ⇒ B→D: <b>AS</b> (SA FALSE!), C→E: <b>P<super>-1</super>A</b>, B→E: <b>P<super>-1</super>AS</b>.<br/>'
    '• <b>Case 3 [L9 — Reversed P!]:</b> P is <b>D → E</b> ⇒ B→D: <b>AS</b>, C→E: <b>PA</b> (P<super>-1</super>A FALSE!), B→E: <b>PAS</b> (P<super>-1</super>AS FALSE!).<br/>'
    '<i>Rule:</i> Multiplication se pehle hamesha diagram par arrow direction verify karo — ek ulta arrow = −0.67 penalty!',
    'trap'
)
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L9 &amp; New-L3C', [
    ('<b>[New-L3C Q2]</b> A maps C→D, S maps B→C, and P maps <b>E→D</b>. Find matrices for (a) B→D, (b) C→E, (c) B→E.',
     '(a) <b>AS</b> (SA false!). (b) <b>P<sup>−1</sup>A</b> (reverse P!). (c) <b>P<sup>−1</sup>AS</b>.'),
    ('<b>[L9 Reversed-P Trap!]</b> Same A: C→D, S: B→C, ab <b>P maps D→E</b>! Find B→E matrix.',
     '<b>PAS</b>! (P<sup>−1</sup>AS is FALSE here because P already goes D→E!)'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 22: SIMILAR MATRICES & DIAGONALIZATION
# ══════════════════════════════════════════════════════════════
head('22 | Module 2C  •  [L12, New-L4A, New-L4B, New-L4C]', 'Similar Matrices &amp; Diagonalization (Deep Dive)')
h2('Similar Matrices: B = S<super>-1</super> A S  (Equivalence Relation &amp; Geometry) [L12, New-L4A]')
bullets([
    '<b>Camera-Angle Geometry:</b> A x = P B P<super>-1</super> x means: P<super>-1</super>x (change into P-basis) → B(…) (same geometric transform) → P(…) (back to std!). Basis badalne se reality nahi badalti!',
    '<b>Equivalence Relation (3 proofs):</b> Reflexive (P=I). Symmetric (A=PBP<super>-1</super> ⇒ B=P<super>-1</super>AP). Transitive (A=PBP<super>-1</super>, B=QCQ<super>-1</super> ⇒ A=(PQ)C(PQ)<super>-1</super>).',
    '<b>MUST Match (Invariants):</b> Char poly (det(P<super>-1</super>AP−λI) = det(P<super>-1</super>)det(A−λI)det(P) = det(A−λI)), Eigenvalues, Det, Trace, Invertibility, Nullity &amp; Rank (P maps LI null vectors of A to LI null vectors of B!). <i>Exam disproof:</i> mismatch Trace ya Rank check karo!',
    '<b>DO NOT Match (Traps!):</b> (1) <b>Eigenvectors</b> — if A=P<super>-1</super>BP and Ax=λx, then B(<b>Px</b>)=λ(<b>Px</b>)! (2) Matrix entries. (3) <b>Singular values</b> (general similarity DOES NOT preserve σ<sub>i</sub>! Only orthogonal Q<sub>1</sub>AQ<sub>2</sub> does [L21]!). (4) Symmetry / Orthogonality.'
])

h2('Diagonalization: A = P D P<super>-1</super>  (Unconditional AU = UΛ Trick!) [L12, New-L4B/C]')
bullets([
    '<b>Unconditional Identity (for ANY square A, even over C):</b> U=[u<sub>1</sub>…u<sub>n</sub>], Λ=diag(λ<sub>1</sub>…λ<sub>n</sub>) ⇒ <b>AU = UΛ</b> always holds! U<super>-1</super> exists <b>iff</b> U has n LI eigenvectors (eigenbasis) ⇒ <b>A = UΛU<super>-1</super></b>! (Every diagonal matrix, incl. zero matrix, is diagonalizable!)',
    '<b>Distinct λ vs Repeated λ:</b> Distinct λ = sufficient, NOT necessary! Repeated λ fail tabhi hota hai jab <b>GM &lt; AM</b> (e.g. 5×5 with λ=3, AM=5, GM=1). Real Symmetric ⇒ AM=GM always + Spectral Theorem: <b>A = QΛQ<super>T</super></b> (repeated λ ke eigvecs ko Gram-Schmidt + normalize karo!).',
    '<b>Diagonalizability ≠ Invertibility (4 Cases + GATE CSE 2018):</b> Both: I. Diag, Not Inv: diag(0,…) / zero. Inv, Not Diag: [[2,1],[0,2]]. Neither: [[0,1],[0,0]]. <i>GATE 2018:</i> P ke saare eigvecs single vector ke multiples ⇒ 2×2, repeated λ, <b>NOT diag</b>, invertibility undetermined!',
    '<b>Powers, Asymptotics &amp; Non-Uniqueness:</b> A<super>k</super> = PD<super>k</super>P<super>-1</super>. Eigenbasis mein x = ∑ α<sub>i</sub>v<sub>i</sub> ⇒ <b>A<super>k</super>x = ∑ α<sub>i</sub>λ<sub>i</sub><super>k</super>v<sub>i</sub></b> (|λ<sub>i</sub>|&lt;1 shrink, |λ<sub>i</sub>|&gt;1 explode!). Non-unique: <b>n!</b> column permutations × ∞ eigenvector scalings!'
])

qbox('Annotated Notes • L12 &amp; New-L4C (GATE CSE 2018)', [
    ('<b>[GATE CSE 2018 / New-L4C]</b> Matrix P ke saare eigenvectors ek hi vector ke multiples hain. Kya P diagonalizable hai? Kya P invertible hai?',
     'Sirf <b>1 LI eigenvector</b> ⇒ P (2×2) has repeated λ ⇒ <b>NOT diagonalizable!</b> Invertibility <b>undetermined</b> (λ=0 ya λ≠0 dono possible!).'),
    ('<b>[L12 Similarity Trap]</b> If A = P<sup>−1</sup>BP and Ax = λx, is x an eigenvector of B? Aur kya A aur B ke singular values equal honge?',
     '<b>NO!</b> B(<b>Px</b>) = λ(<b>Px</b>) (eigvec is Px, not x!). Aur general similarity singular values preserve <b>NAHI karti</b> (only orthogonal Q<sub>1</sub>AQ<sub>2</sub> does!).'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 23: SVD PART 1
# ══════════════════════════════════════════════════════════════
head('23 | Module 2C  •  [L15, L17, L21]', 'SVD Part 1: Full vs Economy, Recipe, Misprint Warning &amp; 4 Subspaces')
formula('A<sub>m×n</sub> = U<sub>m×m</sub> · Σ<sub>m×n</sub> · V<sub>n×n</sub><super>T</super> = ∑<sub>i=1..r</sub> σ<sub>i</sub> u<sub>i</sub> v<sub>i</sub><super>T</super>     (σ<sub>1</sub> ≥ σ<sub>2</sub> ≥ … ≥ σ<sub>r</sub> &gt; 0)')
bullets([
    '<b>Unconditional Existence:</b> HAR real m×n matrix (rect, full-rank, rank-deficient) ka SVD exist karta hai! (U, V orthogonal; Σ diagonal with r = rank(A) positive σ<sub>i</sub>.)',
    '<b>Economy SVD Tall-Matrix Trap [L21]:</b> Agar U tall orthonormal ho (e.g. 3×2), toh <b>U<super>T</super>U = I<sub>2</sub></b>, par <b>UU<super>T</super> ≠ I<sub>3</sub></b>! (Proof via AB vs BA: UU<super>T</super> 3×3 ke paas U<super>T</super>U=I<sub>2</sub> se sirf 2 non-zero eigenvalues aa sakte hain, 3 nahi!)',
    '<b>Core Equations &amp; Recipe:</b> (1) A<super>T</super>A = V(Σ<super>T</super>Σ)V<super>T</super> ke orthonormal eigvecs = V; AA<super>T</super> = U(ΣΣ<super>T</super>)U<super>T</super>. (2) σ<sub>i</sub> = √λ<sub>i</sub>(A<super>T</super>A) ≥ 0. (3) For i ≤ r: <b>u<sub>i</sub> = (1/σ<sub>i</sub>) A v<sub>i</sub></b> (symmetrically A<super>T</super>u<sub>i</sub> = σ<sub>i</sub>v<sub>i</sub>). (4) For u<sub>r+1</sub>…u<sub>m</sub>: solve A<super>T</super>x = 0.',
    '<b>Rank-1 Outer Product &amp; Low-Rank Compression:</b> Rank-r matrix = sum of <b>r</b> (NOT r−1! [L17]) rank-1 matrices σ<sub>i</sub> u<sub>i</sub> v<sub>i</sub><super>T</super>. Trailing tiny σ<sub>i</sub> drop karke compression (best rank-1 approx = σ<sub>1</sub>u<sub>1</sub>v<sub>1</sub><super>T</super>)!'
])
callout(
    'TRAP  |  University PDF Misprint Warning Caught by Sir! [L15]',
    'Jab λ = 0 repeat hota hai (m − r ≥ 2), toh A<super>T</super>x = 0 ke free-variable solutions LI toh hote hain, par <b>automatically orthogonal NAHI hote!</b> Sir ne ek university PDF ka misprint pakda jahan non-orthogonal vectors seedha U mein daal diye the. Aapko <b>Gram-Schmidt + normalization</b> lagana MUST hai taaki U orthonormal bane!',
    'trap'
)
table(
    ['Fundamental Subspace', 'Dim', 'Orthonormal Basis from SVD (A = UΣV<super>T</super>, rank r)'],
    [
        ['<b>Col(A)</b>', 'r', 'First r left singular vectors: <b>{u<sub>1</sub>, …, u<sub>r</sub>}</b>'],
        ['<b>Null(A<super>T</super>)</b> (Left Null)', 'm − r', 'Last m−r left singular vectors: <b>{u<sub>r+1</sub>, …, u<sub>m</sub>}</b>  (⊥ Col(A))'],
        ['<b>Row(A) = Col(A<super>T</super>)</b>', 'r', 'First r right singular vectors: <b>{v<sub>1</sub>, …, v<sub>r</sub>}</b>'],
        ['<b>Null(A)</b>', 'n − r', 'Last n−r right singular vectors: <b>{v<sub>r+1</sub>, …, v<sub>n</sub>}</b>  (= last n−r rows of V<super>T</super>, ⊥ Row(A))'],
    ],
    [42*mm, 18*mm, 110*mm]
)
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L15 &amp; L21', [
    ('<b>[L21 Economy Trap]</b> U is a 3×2 matrix with orthonormal columns. True/False: U<sup>T</sup>U = I<sub>2</sub> and UU<sup>T</sup> = I<sub>3</sub>.',
     '<b>U<sup>T</sup>U = I<sub>2</sub> TRUE; UU<sup>T</sup> = I<sub>3</sub> FALSE!</b> (UU<sup>T</sup> is 3×3 with same nonzero EVs as I<sub>2</sub> ⇒ only 2 nonzero EVs, cannot be I<sub>3</sub>!)'),
    ('<b>[L15 Rank-1 &amp; Null(A<sup>T</sup>)]</b> Rank-3 matrix A ko kitni rank-1 matrices ke sum mein likh sakte hain? Aur jab m−r ≥ 2 ho, toh N(A<sup>T</sup>) ke free-var vectors seedha U mein daal dein?',
     '<b>3</b> (NOT 2!) rank-1 terms: ∑<sub>i=1..3</sub> σ<sub>i</sub>u<sub>i</sub>v<sub>i</sub><sup>T</sup>. Aur N(A<sup>T</sup>) ke vectors ko pehle <b>Gram-Schmidt + normalize</b> karna MUST hai!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 24: SVD PART 2 — GEOMETRY, UNIQUENESS & TRAPS
# ══════════════════════════════════════════════════════════════
head('24 | Module 2C  •  [L16, L17, L21, Geo-Extra]', 'SVD Part 2: Geometry, Norm Bounds &amp; Number of Different SVDs')
story.append(diag_svd_geom())
story.append(Spacer(1, 2))
bullets([
    '<b>Orthonormal Matrices Preserve Length, Angle &amp; |det|=1:</b> ‖Qx‖<super>2</super> = x<super>T</super>Q<super>T</super>Qx = ‖x‖<super>2</super>; (Qx)·(Qy) = x·y; det(Q) = ±1.',
    '<b>Norm Bounds &amp; Max Stretching [L16, Geo-Extra, L21]:</b> <b>σ<sub>min</sub>‖w‖ ≤ ‖Aw‖ ≤ σ<sub>1</sub>‖w‖</b> (e.g. σ={3,5}, ‖w‖=1 ⇒ ‖Aw‖ ∈ [3,5], never 2!; ‖w‖=2 ⇒ [6,10]!). Over unit vectors, max ‖Ax‖ = σ<sub>1</sub> is achieved at <b>x = v<sub>1</sub></b>!'
])
h2('Exact Count of Different SVDs (n×n Matrix, Quiz L21!)')
table(
    ['Singular Values Condition (σ<sub>1</sub> ≥ σ<sub>2</sub> ≥ … ≥ σ<sub>n</sub> ≥ 0)', 'Sign / Basis Freedom', '# Different SVDs'],
    [
        ['All σ<sub>i</sub> <b>distinct AND &gt; 0</b>', 'Flip u<sub>i</sub> → −u<sub>i</sub> <b>IFF</b> v<sub>i</sub> → −v<sub>i</sub> (2 paired choices each)', '<b>2<super>n</super></b>  (e.g. n=3 → 8)'],
        ['All distinct, <b>EXACTLY ONE σ<sub>n</sub> = 0</b>', 'First n−1 paired (2<super>n-1</super>); for σ<sub>n</sub>=0, u<sub>n</sub> &amp; v<sub>n</sub> flip <b>independently</b> (4)', '<b>2<super>n-1</super> × 4 = 2<super>n+1</super></b>'],
        ['<b>Any σ<sub>i</sub> repeated</b> (incl. ≥ 2 zeros!)', 'Eigenspace dim ≥ 2 ⇒ ∞ unit combinations (+ Gram-Schmidt)!', '<b>Infinitely many (∞)</b>'],
    ],
    [64*mm, 76*mm, 30*mm]
)
callout(
    'TRAP  |  High-Yield SVD Identities &amp; Traps [L16, L17, L21]',
    '<b>✓ True Identities:</b> A<super>T</super> &amp; −A<super>T</super>: same σ<sub>i</sub> (−1 goes into U/V, NEVER Σ!). A<super>-1</super>: <b>1/σ<sub>i</sub></b> (reorder descending). <b>Q<sub>1</sub>AQ<sub>2</sub></b> (orthonormal Q<sub>1</sub>,Q<sub>2</sub>): same σ<sub>i</sub> (since Q<sub>2</sub><super>T</super>A<super>T</super>AQ<sub>2</sub> ~ A<super>T</super>A!). Orthonormal Q: all σ<sub>i</sub> = <b>1</b>. |det(A)| = ∏ σ<sub>i</sub>. Polar-like: <b>A = (UV<super>T</super>)(VΣV<super>T</super>)</b>.<br/>'
    '<b>✗ FATAL TRAPS:</b> (1) <b>σ(A<super>2</super>) ≠ σ<sub>i</sub><super>2</super>!</b> Counterexample: A=[[0,1],[0,0]] has σ={1,0}, par A<super>2</super>=0 has σ={0,0}! (2) <b>σ(A) ≠ |λ(A)|</b> for general square A (same A=[[0,1],[0,0]]: λ={0,0}, σ={1,0}!). (3) <b>Even for symmetric A, SVD ≠ EVD</b> when negative λ exist (diag(−1,−2) has Σ=diag(2,1), −1 absorbed into U/V!). (4) <b>σ(A+cI) ≠ σ<sub>i</sub>+c</b>!',
    'trap'
)

qbox('Annotated Notes • L16, L17, L21 (SVD Quiz!)', [
    ('<b>[L21 Quiz]</b> How many distinct SVDs exist for a 3×3 matrix with singular values: (a) {5, 4, 2}, (b) {5, 4, 0}, (c) {5, 5, 2}?',
     '(a) <b>2<sup>3</sup> = 8</b> (paired sign flips). (b) <b>2<sup>3+1</sup> = 16</b> (u<sub>3</sub>, v<sub>3</sub> independent!). (c) <b>Infinitely many</b> (repeated σ!).'),
    ('<b>[L16 / L17]</b> (a) Singular values of A are {3, 5}. If ‖w‖ = 2, can ‖Aw‖ = 4? (b) Find σ<sub>i</sub> of A = [[0,1],[0,0]] and A<sup>2</sup>.',
     '(a) <b>NO!</b> ‖Aw‖ ∈ [3·2, 5·2] = [6, 10]! (b) A: <b>σ = {1, 0}</b> (while λ={0,0}!); A<sup>2</sup> = 0: <b>σ = {0, 0}</b> (proves σ(A<sup>2</sup>) ≠ σ<sup>2</sup>!).'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 25: ORTHOGONAL PROJECTIONS & GRAM-SCHMIDT
# ══════════════════════════════════════════════════════════════
head('25 | Module 2D  •  [L18, L19, L20]', 'Orthogonal Projections (1D → Subspace), Normal Eqs &amp; Gram-Schmidt')
story.append(diag_projection())
story.append(Spacer(1, 2))
bullets([
    '<b>1D Projection (b onto a) [L18]:</b> p = x·a and a<super>T</super>(b−xa) = 0 ⇒ <b>x = (a<super>T</super>b)/(a<super>T</super>a)</b> ⇒ <b>p = [(a<super>T</super>b)/(a<super>T</super>a)] a</b>. Angle &gt; 90°? Dot product auto-negative → p flips direction automatically! Distance from point b to line = <b>‖b − p‖</b>.',
    '<b>1D Traps [L18]:</b> (1) <b>Scaling Invariance:</b> proj<sub>2a</sub>(b) = <b>p</b> (NOT 2p or p/2! Line stretch karne se closest point nahi badalta!). (2) <b>Dot ≠ Length Trap:</b> For unit vector u, “length of proj = u<super>T</super>v” is <b>FALSE</b> (dot negative ho sakta hai!). Length = <b>|u<super>T</super>v|</b>!',
    '<b>Orthogonal / Orthonormal Basis [L19]:</b> Cross terms vanish (u<sub>i</sub><super>T</super>u<sub>j</sub>=0) ⇒ <b>p = ∑ [(u<sub>i</sub><super>T</super>b)/(u<sub>i</sub><super>T</super>u<sub>i</sub>)] u<sub>i</sub></b> (ONLY valid for orthogonal basis!). If orthonormal U: <b>p = (UU<super>T</super>) y</b> (PCA uses this!). Note: tall U ⇒ U<super>T</super>U = I<sub>p</sub>, par <b>UU<super>T</super> ≠ I<sub>n</sub></b>!',
    '<b>Arbitrary Basis &amp; Normal Equations [L20]:</b> Ax=b infeasible? Write p = A<b>x̂</b> (x̂ notation avoids confusing Ax=b!). Error e ⊥ every col of A ⇒ <b>A<super>T</super>(b − Ax̂) = 0 ⇒ A<super>T</super>Ax̂ = A<super>T</super>b</b> (Normal Eqs — Linear Regression foundation!). <b>A<super>T</super>A invertible ⇔ cols of A are LI!</b> (Since Rank(A<super>T</super>A)=Rank(A).)',
    '<b>Gram-Schmidt (LI → Orthogonal → Orthonormal):</b> u<sub>1</sub>=v<sub>1</sub>; &nbsp; u<sub>2</sub>=v<sub>2</sub>−(v<sub>2</sub><super>T</super>u<sub>1</sub>/u<sub>1</sub><super>T</super>u<sub>1</sub>)u<sub>1</sub>; &nbsp; u<sub>3</sub>=v<sub>3</sub>−(v<sub>3</sub><super>T</super>u<sub>1</sub>/u<sub>1</sub><super>T</super>u<sub>1</sub>)u<sub>1</sub>−(v<sub>3</sub><super>T</super>u<sub>2</sub>/u<sub>2</sub><super>T</super>u<sub>2</sub>)u<sub>2</sub>; &nbsp; q<sub>i</sub>=u<sub>i</sub>/‖u<sub>i</sub>‖.'
])
callout(
    '✓ Worked 3-Vector Gram-Schmidt + 2D Plane Projection (NumPy Verified!)',
    '<b>1. Gram-Schmidt on v<sub>1</sub>=(1,1,0), v<sub>2</sub>=(1,0,1), v<sub>3</sub>=(0,1,1):</b><br/>'
    '• u<sub>1</sub> = <b>(1, 1, 0)</b> (‖u<sub>1</sub>‖ = √2). &nbsp; • u<sub>2</sub> = (1,0,1) − (1/2)(1,1,0) = <b>(0.5, −0.5, 1)</b> (‖u<sub>2</sub>‖ = √1.5).<br/>'
    '• u<sub>3</sub> = (0,1,1) − (1/2)(1,1,0) − (0.5/1.5)(0.5,−0.5,1) = <b>(−2/3, 2/3, 2/3)</b> (‖u<sub>3</sub>‖ = 2/√3). Check: u<sub>i</sub>·u<sub>j</sub> = <b>0</b> ∀ i≠j; Q = [u<sub>i</sub>/‖u<sub>i</sub>‖] satisfies Q<super>T</super>Q = I<sub>3</sub>!<br/>'
    '<b>2. Projection of b = (1, 2, 6) onto Plane W = span{(1,0,1), (0,1,1)}:</b><br/>'
    '• A = [[1,0],[0,1],[1,1]] ⇒ A<super>T</super>A = [[2,1],[1,2]], A<super>T</super>b = [7, 8]<super>T</super> ⇒ <b>x̂ = [2, 3]<super>T</super></b> ⇒ <b>p = Ax̂ = (2, 3, 5)</b>!<br/>'
    '• Error e = b − p = <b>(−1, −1, 1)</b> ⇒ distance = ‖e‖ = <b>√3 ≈ 1.732</b>. Check: A<super>T</super>e = [0, 0]<super>T</super> (e ⊥ plane!).',
    'ex'
)
# (flow naturally — no orphan page!)

qbox('Annotated Notes • L18/L19/L20', [
    ('<b>[L18 Closest Point]</b> Find the closest point on the line y = −x to b = (3, 4), and its distance from the line.',
     'Pick w=[1,−1]<sup>T</sup>. p = [(w<sup>T</sup>b)/(w<sup>T</sup>w)]w = (−1/2)[1,−1]<sup>T</sup> = <b>(−0.5, 0.5)</b>. Dist = ‖b−p‖ = ‖(3.5, 3.5)‖ = <b>3.5√2 ≈ 4.95</b>!'),
    ('<b>[L18 Traps]</b> (a) If p = proj<sub>a</sub>(b), what is proj<sub>2a</sub>(b)? (b) For unit vector u, is “length of proj<sub>u</sub>(v) = u<sup>T</sup>v” true?',
     '(a) Still <b>p</b> (scaling invariance!). (b) <b>FALSE!</b> u<sup>T</sup>v can be negative — length is <b>|u<sup>T</sup>v|</b>!'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 26: PROJECTION MATRIX & BLOCK / PARTITION MATRICES
# ══════════════════════════════════════════════════════════════
head('26 | Module 2D  •  [L20, L22]', 'Projection Matrix P &amp; Partition (Block) Matrices')
formula('P = A (A<super>T</super>A)<super>-1</super> A<super>T</super>    |    Orthonormal Q: P = QQ<super>T</super>    |    1D onto a: P = (a·a<super>T</super>) / (a<super>T</super>a)')
bullets([
    '<b>Properties of P:</b> Symmetric (<b>P<super>T</super> = P</b>); Idempotent (<b>P<super>2</super> = P</b> — do baar project = same point!); Basis-independent &amp; unique for subspace W (P<sub>A</sub> = P<sub>Q</sub>!). <b>I − P</b> projects onto W<super>⊥</super> = Null(A<super>T</super>) (find basis of W<super>⊥</super> by solving A<super>T</super>x = 0!). (Core properties: λ ∈ {0,1}, Rank=Trace, det ∈ {0,1}.)'
])
callout(
    'TRAP  |  Gilbert Strang’s Rectangular Inverse &amp; vv<super>T</super> Traps [L20]',
    '• <b>NEVER expand (A<super>T</super>A)<super>-1</super> = A<super>-1</super>(A<super>T</super>)<super>-1</super>!</b> Rectangular A ke liye A<super>-1</super> exist hi nahi karta — warna P = I ban jaata!<br/>'
    '• <b>“vv<super>T</super> is always a projection matrix” = FALSE!</b> Sahi formula <b>vv<super>T</super>/(v<super>T</super>v)</b> hai (sirf unit vector ke liye vv<super>T</super>!).',
    'trap'
)

h2('Partition / Block Matrices: Rules &amp; Determinant Tricks [L22]')
bullets([
    '<b>Valid Cuts:</b> Lines edge-to-edge honi chahiye — <b>zigzag partitions INVALID!</b> Addition A+B: EXACT same outer dims + exact same block partitioning.',
    '<b>Block Multiplication (AB) Core Rule:</b> Whenever A mein ek <b>column cut</b> lagate ho, B mein matching <b>row cut</b> lagana <b>MUST</b> hai! (A ke row cuts &amp; B ke col cuts se farak nahi padta!)',
    '<b>Block Triangular Det:</b> det([A, 0; C, D]) = det([A, B; 0, D]) = <b>det(A)·det(D)</b> (for square A, D). Eigenvalues = eig(A) ∪ eig(D).'
])
formula('det([A, B; C, D]) = det(A)·det(D − CA<super>-1</super>B) [A inv]  =  det(D)·det(A − BD<super>-1</super>C) [D inv]')
callout(
    'TRAP  |  Block Commuting Trap: When does det = det(AD − CB)? [L22]',
    'Naively det(AD − CB) likhna <b>WRONG</b> hai! Sirf jab <b>AC = CA</b> (and A inv) tab det(AD − CB) sahi hai; aur jab <b>DB = BD</b> (and D inv) tab <b>det(DA − BC)</b> sahi hai! (Special case: det([A,B;B,A]) = det(A−B)·det(A+B).)',
    'trap'
)

qbox('Annotated Notes • L20 &amp; L22', [
    ('<b>[L20 1D Proj Matrix]</b> Find projection matrix P onto the line spanned by a = [3, 4]<sup>T</sup> (check P<sup>T</sup>=P &amp; P<sup>2</sup>=P!).',
     'a<sup>T</sup>a = 25 ⇒ P = (1/25)[[9,12],[12,16]] = <b>[[0.36, 0.48], [0.48, 0.64]]</b>! (Check: Tr(P)=1=Rank(P)!).'),
    ('<b>[L22 Schur Trap]</b> A=diag(1,2), B=[[1,2],[0,1]], C=[[0,1],[1,0]], D=diag(3,4). Compare true det([A,B;C,D]) vs naive det(AD−CB).',
     'True det = det(A)·det(D−CA<sup>−1</sup>B) = <b>11</b> (NumPy verified!). Naive det(AD−CB) = <b>17 ≠ 11</b> (because AC ≠ CA!).'),
])

# ══════════════════════════════════════════════════════════════
# SECTION 27: POSITIVE DEFINITE, QUADRATIC FORMS & MATH AUDIT
# ══════════════════════════════════════════════════════════════
head('27 | Module 2D  •  [L24]', 'Positive Definite Matrices, Quadratic Forms &amp; Math-Verified Audit')
story.append(P('Calculus / optimization (min/max) ka core! Real symmetric A = A<super>T</super> ke saare eigenvalues <b>real</b> hote hain, isliye sign define kar sakte hain. Four equivalent tests (koi 1 check karo!):'))
table(
    ['Test (Symmetric A = A<super>T</super>)', 'PD (Pos. Def.)', 'PSD (Pos. Semi-Def.)', 'Sir’s Critical Note / Trap'],
    [
        ['1. Eigenvalues λ<sub>i</sub>', 'All λ<sub>i</sub> &gt; 0', 'All λ<sub>i</sub> ≥ 0', 'Symmetric ⇒ all λ<sub>i</sub> real.'],
        ['2. Pivots (no neg row scale)', 'All n pivots &gt; 0', 'All pivots ≥ 0', 'Row ops don’t preserve λ — sirf symmetric A ke pivots ke <b>SIGNS</b> = λ ke signs!'],
        ['3. Principal Minors', 'All leading Δ<sub>1</sub>..Δ<sub>n</sub> &gt; 0', '<b>ALL</b> principal minors ≥ 0*', 'Leading minors ≥ 0 akela PSD ke liye kaafi NAHI (see audit box!).'],
        ['4. Energy x<super>T</super>Ax', 'x<super>T</super>Ax &gt; 0 ∀ x ≠ 0', 'x<super>T</super>Ax ≥ 0 ∀ x', 'Ek vector (e.g. x=1) check karna NOT enough! Zero matrix = both PSD &amp; NSD!'],
    ],
    [40*mm, 28*mm, 34*mm, 68*mm]
)
bullets([
    '<b>PD Proofs [L24]:</b> (1) A PD ⇒ <b>A<super>-1</super> PD</b> (sym + λ = 1/λ<sub>i</sub> &gt; 0). (2) A, B PD ⇒ <b>A + B PD</b>! <i>Trap:</i> λ<sub>i</sub> + μ<sub>i</sub> mat use karo (eigvecs alag ho sakte hain!). Sahi proof: <b>x<super>T</super>(A+B)x = x<super>T</super>Ax + x<super>T</super>Bx &gt; 0</b>!',
    '<b>Quadratic Form Q(x) = x<super>T</super>Ax &amp; Cross-Term Split Trap:</b> Off-diagonal sum (a<sub>i</sub><sub>j</sub> + a<sub>j</sub><sub>i</sub>) = coeff c of x<sub>i</sub>x<sub>j</sub>. Non-symmetric A se <b>∞ ways</b> (e.g. 6x<sub>1</sub>x<sub>2</sub> → (5,1) ya (3,3)). Convention: hamesha <b>UNIQUE symmetric A</b> choose karo → diagonal = coeff of x<sub>i</sub><super>2</super>, aur off-diagonal dono jagah <b>c / 2</b> daalo! (Missing cross term → 0.)',
    '<b>Eliminating Cross Terms:</b> A = PDP<super>T</super> (orthonormal P), put <b>x = Py</b> ⇒ Q(x) = y<super>T</super>Dy = <b>λ<sub>1</sub>y<sub>1</sub><super>2</super> + … + λ<sub>n</sub>y<sub>n</sub><super>2</super></b>! (Worked: 2x<sub>1</sub><super>2</super>+4x<sub>1</sub>x<sub>2</sub>+5x<sub>2</sub><super>2</super> → [[2,2],[2,5]] → Δ<sub>1</sub>=2&gt;0, Δ<sub>2</sub>=6&gt;0 ⇒ strictly PD!)'
])
callout(
    'AUDIT  |  Math-Verified Audit: 3 Minor Live-Speech Slips Caught in Transcripts',
    '<b>1. Adding a column to A → C [L11a]:</b> Live speech mein “no containment between Null(A<super>T</super>) and Null(C<super>T</super>)” bola gaya. <i>Exact Math:</i> A mein column add = A<super>T</super> mein ek extra equation/row add ⇒ solution set aur constrained hota hai ⇒ <b>Null(C<super>T</super>) ⊆ Null(A<super>T</super>)</b> always!<br/>'
    '<b>2. ND Leading Principal Minors [L24]:</b> Live speech mein “all principal determinants &lt; 0” bola gaya. <i>Exact Math:</i> Negative Definite (ND) mein signs <b>alternate</b> karte hain: <b>Δ<sub>1</sub> &lt; 0, Δ<sub>2</sub> &gt; 0, Δ<sub>3</sub> &lt; 0, …</b> ((−1)<super>k</super>Δ<sub>k</sub> &gt; 0)! (E.g. −I<sub>2</sub> has Δ<sub>1</sub>=−1, Δ<sub>2</sub>=+1!)<br/>'
    '<b>3. PSD Principal Minors [L24]:</b> Sirf <i>leading</i> principal minors ≥ 0 kaafi NAHI (counterexample: diag(0,−1) has Δ<sub>1</sub>=0, Δ<sub>2</sub>=0 yet is NOT PSD!). PSD ke liye <b>ALL</b> principal minors ≥ 0 (ya λ/pivots ≥ 0) zaroori hai!',
    'fix'
)
qbox('GATE IT 2007 PDF • L24', [
    ('<b>[GATE IT 2007 Q2 — Lec 10F PDF]</b> A = [[3,1],[1,2]]. Max value of quadratic form x<sup>T</sup>Ax over all <b>unit eigenvectors</b> x of A?',
     'For unit eigvec x, x<sup>T</sup>Ax = λ. Char eq λ<sup>2</sup>−5λ+5 = 0 ⇒ max λ = <b>(5 + √5)/2 ≈ 3.618 (Option B)</b>!'),
    ('<b>[L24 Quadratic Form]</b> Convert Q(x) = 2x<sub>1</sub><sup>2</sup> + 4x<sub>1</sub>x<sub>2</sub> + 5x<sub>2</sub><sup>2</sup> to unique symmetric matrix A, aur check PD/PSD/ND/Indefinite!',
     'Cross coeff 4 splits as 2, 2 ⇒ <b>A = [[2,2],[2,5]]</b>. Δ<sub>1</sub>=2&gt;0, Δ<sub>2</sub>=6&gt;0 (λ = 1, 6 &gt; 0) ⇒ <b>Strictly Positive Definite (PD)!</b>'),
])

story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# SECTION 28: 1-PAGE MASTER RAPID-REVISION CHEAT SHEET
# ══════════════════════════════════════════════════════════════
head('28 | Rapid Revision  •  30 Min Before Mock', 'Linear Algebra Master Cheat-Sheet &amp; Top 12 GATE Traps')
table(
    ['Topic', 'Must-Remember Formula / Equivalence', 'Instant Trap Check'],
    [
        ['LI / LD', 'c<sub>1</sub>v<sub>1</sub>+…+c<sub>n</sub>v<sub>n</sub>=0 has ONLY trivial soln ⇒ LI', '“At least one” (NOT all!) is LC; 0 ∈ set ⇒ LD.'],
        ['Ax = b', 'Consistent ⇔ Rank(A)=Rank([A|b]) ⇔ b∈Col(A)', 'r=n alone ≠ unique (0 or 1!). Non-homog ≠ VS.'],
        ['Rank / Nullity', 'Rank(A) + Nullity(A) = n (COLS, not rows!)', 'EROs preserve Row, Null, col-relations — NOT Col or Null(A<super>T</super>)!'],
        ['Det / Inverse', 'det(kA)=k<super>n</super>det(A); A<super>-1</super>=adj(A)/det(A)', 'k-th col of A<super>-1</super>: solve Ax=e<sub>k</sub>! False cofactor dot=0.'],
        ['Eigenvalues', '∑λ=Tr, ∏λ=det; Rank = n − GM(0)', 'Rank ≠ # nonzero λ when GM(0)&lt;AM(0)! x=0 excluded.'],
        ['AB vs BA', 'Same NON-ZERO λ; Tr(AB)=Tr(BA) always!', 'uv<super>T</super> has λ={v<super>T</super>u, 0×(n−1)}. Proof fails if λ=0!'],
        ['VS &amp; Subspace', 'Closed under + and c·u (over R)', 'ab≥0 fails +; k<sub>2</sub>≥0 with redundant col IS a VS!'],
        ['4 Subspaces', 'Col(A)⊥Null(A<super>T</super>) in R<super>m</super>; Row(A)⊥Null(A) in R<super>n</super>', 'm=n ⇏ Row(A)=Col(A)! ECOs change Null space!'],
        ['LT (B<sub>1</sub> → B<sub>2</sub>)', 'M = B<sub>2</sub><super>-1</super>AB<sub>1</sub> = [[T(b<sub>1</sub>)]<sub>B2</sub> | … | [T(b<sub>n</sub>)]<sub>B2</sub>]', 'T(0)=0 ⇏ (T(x)=0 ⇒ x=0). Check arrow P: E→D vs D→E!'],
        ['Similar / Diag', 'B=P<super>-1</super>AP; Diag ⇔ n LI eigvecs (GM=AM)', 'Diag &amp; Inv independent! Similar changes eigvecs &amp; σ<sub>i</sub>!'],
        ['SVD', 'A=UΣV<super>T</super>=∑<sub>1..r</sub> σ<sub>i</sub>u<sub>i</sub>v<sub>i</sub><super>T</super>; # SVDs: 2<super>n</super>, 2<super>n+1</super>, ∞', 'σ(A<super>2</super>)≠σ<sub>i</sub><super>2</super>! Sym neg λ ⇒ SVD≠EVD! GS for N(A<super>T</super>)!'],
        ['Proj / Block / PD', 'P=A(A<super>T</super>A)<super>-1</super>A<super>T</super>; det([A,B;C,D])=det(A)det(D−CA<super>-1</super>B)', '|u<super>T</super>v| length! c/2 split for QF! ND minors alternate!'],
    ],
    [28*mm, 73*mm, 69*mm]
)

h2('Top 12 Last-Minute GATE Traps (Scan &amp; Lock 100% Accuracy!)')
bullets([
    '<b>1.</b> <b>Rank(A) = n</b> gives 0 or 1 solution for Ax=b — NEVER assume “unique” without checking consistency (b ∈ Col(A))!',
    '<b>2.</b> <b>Pivot col basis of Col(A):</b> indices REF se, vectors <b>ORIGINAL A</b> se uthao!',
    '<b>3.</b> <b>Non-homogeneous parametric form:</b> constant vector x<sub>p</sub> pehle nikaalo (all params = 0), phir 1/0 trick!',
    '<b>4.</b> <b>Symmetric matrix?</b> AM = GM always, real λ, orthogonal eigvecs, always orthogonally diagonalizable A = QΛQ<super>T</super>!',
    '<b>5.</b> <b>|x| transformation:</b> fails BOTH scaling (c &lt; 0) AND additivity (opposite signs)!',
    '<b>6.</b> <b>T(x) matrix dim:</b> T: R<super>n</super> → R<super>m</super> has <b>m × n</b> matrix (NOT n × m)! Composition T∘S = AB!',
    '<b>7.</b> <b>Non-square B<sub>2</sub>:</b> B<sub>2</sub><super>-1</super> doesn’t exist → MUST use <b>Method 2</b> (solve v = c<sub>1</sub>v<sub>1</sub> + c<sub>2</sub>v<sub>2</sub>)!',
    '<b>8.</b> <b>Repeated σ<sub>i</sub> in SVD (even 2 zeros!):</b> infinitely many SVDs! Exact 1 zero + distinct positives ⇒ 2<super>n+1</super> SVDs!',
    '<b>9.</b> <b>Tall orthonormal U (m×k, m&gt;k):</b> U<super>T</super>U = I<sub>k</sub>, par <b>UU<super>T</super> ≠ I<sub>m</sub></b> (it’s the projection matrix!).',
    '<b>10.</b> <b>Projection onto 2a = projection onto a!</b> And unit-vector projection length = <b>|u<super>T</super>v|</b> (not u<super>T</super>v)!',
    '<b>11.</b> <b>Block matrix multiplication:</b> column cuts of A MUST match row cuts of B; zigzag cuts illegal!',
    '<b>12.</b> <b>A, B PD ⇒ A+B PD</b> proved by x<super>T</super>(A+B)x &gt; 0 (NOT λ<sub>i</sub> + μ<sub>i</sub>!); Quadratic form cross term c·x<sub>i</sub>x<sub>j</sub> splits as <b>c/2, c/2</b>!',
])

callout(
    'Source Traceability',
    'Compiled strictly from 68 cleaned GO Classes Linear Algebra YouTube transcripts in <b>notes/linear_algebra/transcripts/clean/</b> (470,727 words: Mod 1 L1a–L11b, Mod 2 L4/L7–L9/L11a–L12/L15–L22/L24, New Series L1A–B/L3B–C/L4A–C) + Toppers’ Handwritten Notes (AIR 2, 6, 19). Built via <b>build_linear_algebra_notes.py</b>.',
    'info'
)

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=15*mm, bottomMargin=19*mm,
    title='GATE DA 2027 Linear Algebra Complete Hinglish Notes', author='GATE DA Study Notes'
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print('BUILT OK ->', OUT, '| bytes:', OUT.stat().st_size)
