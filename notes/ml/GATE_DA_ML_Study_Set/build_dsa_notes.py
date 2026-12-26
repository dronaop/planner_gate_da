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
    Drawing, Rect, Line, Polygon, Circle, String
)

BASE = Path('/Users/deepanshusingh/Desktop/misc/gate_da')
OUT = BASE / 'notes/dsa/GATE_DA_DSA_Complete_Notes.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)

pdfmetrics.registerFont(TTFont('ArialU', '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
pdfmetrics.registerFont(TTFont('ArialUB', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
pdfmetrics.registerFontFamily('ArialU', normal='ArialU', bold='ArialUB', italic='ArialU', boldItalic='ArialUB')

# ── PALETTE (Matching upgraded LA textbook aesthetic) ──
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
styles.add(ParagraphStyle('TitleDS', fontName='ArialUB', fontSize=22, leading=26, textColor=NAVY, spaceAfter=4))
styles.add(ParagraphStyle('SubDS', fontName='ArialU', fontSize=9.4, leading=13.2, textColor=GRAY, spaceAfter=7))
styles.add(ParagraphStyle('KickerDS', fontName='ArialUB', fontSize=7.9, leading=10.2, textColor=TEAL, spaceAfter=2, keepWithNext=True))
styles.add(ParagraphStyle('H1DS', fontName='ArialUB', fontSize=14.0, leading=17.6, textColor=NAVY, spaceAfter=4.5, keepWithNext=True))
styles.add(ParagraphStyle('H2DS', fontName='ArialUB', fontSize=10.0, leading=13.4, textColor=NAVY, spaceBefore=5.5, spaceAfter=2.2, keepWithNext=True))
styles.add(ParagraphStyle('BodyDS', fontName='ArialU', fontSize=8.8, leading=12.2, textColor=INK, spaceAfter=2.4))
styles.add(ParagraphStyle('BulletDS', fontName='ArialU', fontSize=8.6, leading=11.9, textColor=INK, leftIndent=10, firstLineIndent=-7, spaceAfter=2.0))
styles.add(ParagraphStyle('CodeDS', fontName='Courier', fontSize=7.8, leading=10.8, textColor=NAVY, backColor=PALE, borderPadding=4.5, spaceBefore=2, spaceAfter=3.5))
styles.add(ParagraphStyle('FormulaDS', fontName='ArialU', fontSize=8.9, leading=12.8, textColor=NAVY, backColor=PALE, borderPadding=5, spaceBefore=2.5, spaceAfter=3.8))
styles.add(ParagraphStyle('CellDS', fontName='ArialU', fontSize=7.9, leading=10.8, textColor=INK))
styles.add(ParagraphStyle('CellHeadDS', fontName='ArialUB', fontSize=7.9, leading=10.8, textColor=colors.white))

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

def P(s, sty='BodyDS'):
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
    story.append(Spacer(1, 4.5))
    story.append(P(k.upper(), 'KickerDS'))
    story.append(P(t, 'H1DS'))

def h2(t):
    story.append(P(t, 'H2DS'))

def formula(s):
    story.append(P(s, 'FormulaDS'))

def code(s):
    story.append(P(s, 'CodeDS'))

def bullets(items):
    for it in items:
        story.append(P('• ' + it, 'BulletDS'))

def callout(title, body, kind='info'):
    palette = {
        'info': (BLUE_BG, BLUE_BD),
        'trap': (AMBER_BG, AMBER_BD),
        'ex': (GREEN_BG, GREEN_BD),
        'rule': (RED_BG, RED_BD),
    }
    bg, bd = palette[kind]
    t = Table([[P(f'<b>{title}</b><br/>{body}', 'BodyDS')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, bd),
        ('BOX', (0, 0), (-1, -1), 0.5, bd),
        ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
    ]))
    story.append(KeepTogether([t, Spacer(1, 4)]))

def qbox(src_tag, qas):
    lines = [f'<b>REFRESH QUESTIONS ({src_tag}) — Padhne ke baad turant try karo!</b>']
    for i, (q, a) in enumerate(qas, 1):
        lines.append(f'<b>Q{i}.</b> {q}<br/><font color="#475569"><i>→ Ans:</i> {a}</font>')
    t = Table([[P('<br/>'.join(lines), 'CellDS')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PURP_BG),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, PURP_BD),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#8B5CF6')),
        ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
    ]))
    story.append(KeepTogether([t, Spacer(1, 4.5)]))

def table(headers, rows, widths):
    data = [[P(h, 'CellHeadDS') for h in headers]] + [[P(c, 'CellDS') for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.4, LINE),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4.5), ('RIGHTPADDING', (0, 0), (-1, -1), 4.5),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
    ]))
    story.append(t)
    story.append(Spacer(1, 4))

def footer(c, doc):
    c.saveState()
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(20*mm, 15*mm, A4[0] - 20*mm, 15*mm)
    c.setFont('ArialU', 7.6)
    c.setFillColor(GRAY)
    c.drawString(20*mm, 10.5*mm, 'GATE DA 2027 • Python, Data Structures & Algorithms — Deep Hinglish Textbook (GO Classes + Toppers’ Notes)')
    c.drawRightString(A4[0] - 20*mm, 10.5*mm, f'Page {doc.page}')
    c.restoreState()

# ── VECTOR DIAGRAMS ──
def _arrow(d, x1, y1, x2, y2, color=NAVY, sw=1.1):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=sw))
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 5.0
    p1 = (x2 - L*math.cos(ang - 0.42), y2 - L*math.sin(ang - 0.42))
    p2 = (x2 - L*math.cos(ang + 0.42), y2 - L*math.sin(ang + 0.42))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=color, strokeColor=color))

def _node(d, x, y, w, h, title, sub='', bg=BLUE_BG, bd=TEAL, tc=NAVY):
    d.add(Rect(x, y, w, h, rx=4, ry=4, fillColor=bg, strokeColor=bd, strokeWidth=0.9))
    if sub:
        d.add(String(x + w/2, y + h*0.58, title, fontName='ArialUB', fontSize=7.4, fillColor=tc, textAnchor='middle'))
        d.add(String(x + w/2, y + h*0.24, sub, fontName='ArialU', fontSize=6.6, fillColor=GRAY, textAnchor='middle'))
    else:
        d.add(String(x + w/2, y + h*0.38, title, fontName='ArialUB', fontSize=7.4, fillColor=tc, textAnchor='middle'))

def diag_python_copy():
    d = Drawing(480, 92)
    d.add(String(240, 82, 'Python Copy Trap:  Aliasing  vs  Shallow Copy (a[:])  vs  Deep Copy', fontName='ArialUB', fontSize=7.9, fillColor=NAVY, textAnchor='middle'))
    # Shallow
    _node(d, 10, 44, 52, 24, 'a', '', BLUE_BG, BLUE_BD)
    _node(d, 10, 12, 52, 24, 'b = a[:]', '', AMBER_BG, AMBER_BD)
    _node(d, 86, 44, 56, 24, 'outer_a', 'list', PALE, GRAY)
    _node(d, 86, 12, 56, 24, 'outer_b', 'new list', PALE, GRAY)
    _node(d, 168, 28, 62, 28, '[1, 2, 99]', 'SHARED!', RED_BG, RED_BD, RED_BD)
    _arrow(d, 62, 56, 84, 56); _arrow(d, 62, 24, 84, 24)
    _arrow(d, 142, 54, 166, 45, RED_BD); _arrow(d, 142, 26, 166, 39, RED_BD)
    # Deep
    _node(d, 256, 44, 48, 24, 'a', '', BLUE_BG, BLUE_BD)
    _node(d, 256, 12, 48, 24, 'c = deep', '', GREEN_BG, GREEN_BD)
    _node(d, 326, 44, 54, 24, 'outer_a', '', PALE, GRAY)
    _node(d, 326, 12, 54, 24, 'outer_c', '', PALE, GRAY)
    _node(d, 404, 44, 64, 24, '[1, 2, 99]', 'mutated', RED_BG, RED_BD, RED_BD)
    _node(d, 404, 12, 64, 24, '[1, 2]', 'SAFE!', GREEN_BG, GREEN_BD, GREEN_BD)
    _arrow(d, 304, 56, 324, 56); _arrow(d, 304, 24, 324, 24)
    _arrow(d, 380, 56, 402, 56, RED_BD); _arrow(d, 380, 24, 402, 24, GREEN_BD)
    d.add(String(120, 2, 'Shallow: inner list STILL shared!', fontName='ArialU', fontSize=6.8, fillColor=RED_BD, textAnchor='middle'))
    d.add(String(362, 2, 'Deep: inner objects ALSO cloned!', fontName='ArialU', fontSize=6.8, fillColor=GREEN_BD, textAnchor='middle'))
    return d

def diag_rec_tree():
    d = Drawing(480, 96)
    d.add(String(240, 85, 'Recursion Tree Method:  T(n) = 2 T(n/2) + c·n   (Depth = log2 n, Work/Level = c·n  →  O(n log n))', fontName='ArialUB', fontSize=7.8, fillColor=NAVY, textAnchor='middle'))
    _node(d, 155, 58, 70, 20, 'c·n', '', BLUE_BG, BLUE_BD)
    d.add(String(410, 65, 'Level 0:  1 × c·n  =  c·n', fontName='ArialU', fontSize=7.2, fillColor=INK, textAnchor='middle'))
    _node(d, 85, 32, 60, 18, 'c·(n/2)', '', PALE, TEAL)
    _node(d, 235, 32, 60, 18, 'c·(n/2)', '', PALE, TEAL)
    _arrow(d, 175, 58, 120, 50); _arrow(d, 205, 58, 260, 50)
    d.add(String(410, 39, 'Level 1:  2 × c·n/2  =  c·n', fontName='ArialU', fontSize=7.2, fillColor=INK, textAnchor='middle'))
    for x in (48, 114, 198, 264):
        _node(d, x, 6, 44, 16, 'c·(n/4)', '', GREEN_BG, GREEN_BD)
    _arrow(d, 105, 32, 74, 22); _arrow(d, 125, 32, 134, 22)
    _arrow(d, 255, 32, 224, 22); _arrow(d, 275, 32, 284, 22)
    d.add(String(410, 12, 'Level k:  2^k × c·n/2^k = c·n', fontName='ArialU', fontSize=7.2, fillColor=GREEN_BD, textAnchor='middle'))
    return d

def diag_cqueue():
    d = Drawing(480, 74)
    d.add(String(240, 63, 'Circular Queue (N = 6 slots):  Full when (rear + 1) % N == front   (1 slot wasted!)', fontName='ArialUB', fontSize=7.8, fillColor=NAVY, textAnchor='middle'))
    labels = ['A (0)', 'B (1)', 'C (2)', 'D (3)', 'E (4)', 'EMPTY (5)']
    bgs = [GREEN_BG, GREEN_BG, GREEN_BG, GREEN_BG, GREEN_BG, AMBER_BG]
    bds = [GREEN_BD, GREEN_BD, GREEN_BD, GREEN_BD, GREEN_BD, AMBER_BD]
    for i, (lb, bg, bd) in enumerate(zip(labels, bgs, bds)):
        _node(d, 28 + i*71, 22, 66, 26, lb, '', bg, bd)
    _arrow(d, 61, 8, 61, 21, BLUE_BD)
    d.add(String(61, 1, 'front = 0', fontName='ArialUB', fontSize=6.8, fillColor=BLUE_BD, textAnchor='middle'))
    _arrow(d, 345, 8, 345, 21, RED_BD)
    d.add(String(345, 1, 'rear = 4  →  (4+1)%6 = 5', fontName='ArialU', fontSize=6.6, fillColor=RED_BD, textAnchor='middle'))
    d.add(String(420, 4, 'guard slot!', fontName='ArialU', fontSize=6.6, fillColor=AMBER_BD, textAnchor='middle'))
    return d

def diag_avl():
    d = Drawing(480, 96)
    d.add(String(240, 85, 'AVL Tree: ALL 4 Rotations (Balance Factor BF = height(L) - height(R) must stay in {-1, 0, +1})', fontName='ArialUB', fontSize=7.7, fillColor=NAVY, textAnchor='middle'))
    titles = [
        ('LL (Right Rotate z)', 'z -> y -> x (left-left)', 'New root = y'),
        ('RR (Left Rotate z)', 'z -> y -> x (right-right)', 'New root = y'),
        ('LR (L at y, then R at z)', 'left child, right grandchild', 'New root = x'),
        ('RL (R at y, then L at z)', 'right child, left grandchild', 'New root = x'),
    ]
    for idx, (t, s, res) in enumerate(titles):
        bx = 8 + idx*118
        d.add(Rect(bx, 10, 110, 68, rx=4, ry=4, fillColor=BLUE_BG if idx<2 else AMBER_BG, strokeColor=BLUE_BD if idx<2 else AMBER_BD, strokeWidth=0.9))
        d.add(String(bx+55, 67, t, fontName='ArialUB', fontSize=6.8, fillColor=NAVY, textAnchor='middle'))
        # tiny mini-tree dots
        if idx == 0:
            pts = [(bx+72,53,'z'),(bx+50,39,'y'),(bx+28,25,'x')]
            edges = [((bx+72,53),(bx+50,39)), ((bx+50,39),(bx+28,25))]
        elif idx == 1:
            pts = [(bx+38,53,'z'),(bx+60,39,'y'),(bx+82,25,'x')]
            edges = [((bx+38,53),(bx+60,39)), ((bx+60,39),(bx+82,25))]
        elif idx == 2:
            pts = [(bx+68,53,'z'),(bx+38,39,'y'),(bx+60,25,'x')]
            edges = [((bx+68,53),(bx+38,39)), ((bx+38,39),(bx+60,25))]
        else:
            pts = [(bx+42,53,'z'),(bx+72,39,'y'),(bx+50,25,'x')]
            edges = [((bx+42,53),(bx+72,39)), ((bx+72,39),(bx+50,25))]
        for (x1,y1),(x2,y2) in edges:
            d.add(Line(x1,y1,x2,y2, strokeColor=NAVY, strokeWidth=1.0))
        for cx,cy,lbl in pts:
            d.add(Circle(cx, cy, 7.5, fillColor=colors.white, strokeColor=NAVY, strokeWidth=0.9))
            d.add(String(cx, cy-2.4, lbl, fontName='ArialUB', fontSize=6.8, fillColor=NAVY, textAnchor='middle'))
        d.add(String(bx+55, 13, res, fontName='ArialUB', fontSize=6.6, fillColor=GREEN_BD, textAnchor='middle'))
    return d

def diag_dfs_edges():
    d = Drawing(480, 74)
    d.add(String(240, 63, 'DFS 4 Edge Types (using discovery d[u] & finish f[u] timestamps — Directed Graph)', fontName='ArialUB', fontSize=7.8, fillColor=NAVY, textAnchor='middle'))
    data = [
        ('Tree Edge', 'u → v (unvisited)', 'v discovered from u', GREEN_BG, GREEN_BD),
        ('Back Edge', 'u → ancestor v', 'd[v] < d[u] < f[u] < f[v] (CYCLE!)', RED_BG, RED_BD),
        ('Forward Edge', 'u → descendant v', 'd[u] < d[v] < f[v] < f[u]', BLUE_BG, BLUE_BD),
        ('Cross Edge', 'unrelated u → v', 'd[v] < f[v] < d[u] < f[u]', AMBER_BG, AMBER_BD),
    ]
    for i, (t, s1, s2, bg, bd) in enumerate(data):
        x = 6 + i*118
        d.add(Rect(x, 12, 112, 44, rx=4, ry=4, fillColor=bg, strokeColor=bd, strokeWidth=0.9))
        d.add(String(x+56, 44, t, fontName='ArialUB', fontSize=7.4, fillColor=NAVY, textAnchor='middle'))
        d.add(String(x+56, 31, s1, fontName='ArialU', fontSize=6.5, fillColor=INK, textAnchor='middle'))
        d.add(String(x+56, 18, s2, fontName='ArialU', fontSize=6.2, fillColor=GRAY, textAnchor='middle'))
    d.add(String(240, 2, 'Undirected DFS mein SIRF Tree & Back edges hote hain (NO Forward/Cross edges!).', fontName='ArialU', fontSize=6.8, fillColor=GRAY, textAnchor='middle'))
    return d

# ══════════════════════════════════════════════════════════════
# PAGE 1: COVER & ROADMAP
# ══════════════════════════════════════════════════════════════
story.append(Spacer(1, 4))
story.append(P('GATE DA 2027 • DEEP HINGLISH TEXTBOOK EDITION', 'KickerDS'))
story.append(P('Python, Data Structures &amp; Algorithms', 'TitleDS'))
story.append(P('Ground-zero step-by-step Hinglish guide: <i>Basic baat → Logic / Why → Trap → Python-verified Worked Example → Self-Test &amp; Golden Rule → Annotated-Notes Refresh Questions</i>. Covering Python, DS, Algorithms + GO Classes PDFs + Toppers’ Notes (AIR 75, 107, 331).', 'SubDS'))

callout(
    'NOTE  |  Full Textbook Upgrade — Kya Naya Hai?',
    'Pehle DSA notes sirf 6-page summary the aur <b>Python poora missing tha</b>! Ab yeh <b>16 deep chapters + 1-page rapid-revision cheat-sheet</b> hain: '
    'Python references/copying/LEGB/OOP, Master Theorem ALL cases &amp; exceptions, 3D address math, Infix→Postfix, Floyd cycle proof, BT reconstruction, BST delete &amp; <b>ALL 4 AVL rotations (diagram!)</b>, Build-Heap Θ(n) proof, Hashing bounds, Sorting lower bound, DFS 4 edge types, Dijkstra vs Bellman-Ford, Prim vs Kruskal, 0/1 Knapsack &amp; LCS worked DP tables — PLUS <b>saare annotated-notes Refresh Questions!</b>',
    'info'
)

table(
    ['Ch', 'Topic &amp; Core Depth', 'Ch', 'Topic &amp; Core Depth'],
    [
        ['01', 'Python Refs, Mutability, Copy &amp; Traps', '09', 'BST Delete (0/1/2) &amp; AVL 4 Rotations'],
        ['02', 'LEGB Scope, *args, Lambda, Dict/Set, OOP', '10', 'Binary Heaps, BuildHeap Θ(n) &amp; Sort'],
        ['03', 'Asymptotics, Growth &amp; Tricky Loops', '11', 'Hashing, Clustering &amp; Open Addr Bounds'],
        ['04', 'Recurrences, Tree &amp; Master Exceptions', '12', 'Sorting Passes, Stability &amp; Ω(n log n)'],
        ['05', 'Arrays, 2D/3D Row vs Col Major Math', '13', 'BFS, DFS 4 Edge Types &amp; Topo Sort'],
        ['06', 'Stacks, Postfix, Catalan &amp; Circ. Queue', '14', 'Dijkstra, Bellman-Ford, Prim &amp; Kruskal'],
        ['07', 'Linked Lists, Reversal &amp; Floyd Proof', '15', 'Greedy vs DP (Knapsack &amp; LCS Tables!)'],
        ['08', 'Binary Trees, Traversals &amp; Reconstruct', '16', '1-Page Cheat-Sheet &amp; Top 12 Traps'],
    ],
    [10*mm, 75*mm, 10*mm, 75*mm]
)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# CH 01: PYTHON REFS, MUTABILITY, COPY & DEFAULT ARGS TRAP
# ══════════════════════════════════════════════════════════════
head('01 | Python Programming  •  [L1–L6 Python PDFs]', 'Variables = Labels (Not Boxes!), Mutability, Shallow vs Deep Copy')
story.append(P('<b>Basic baat samajh:</b> C/Java mein variable ek “dabba (box)” hota hai. Python mein variable sirf ek <b>naam/label (reference)</b> hai jo heap mein rakhe ek <b>object</b> ki taraf point karta hai!'))
bullets([
    '<b>Immutable objects:</b> int, float, bool, str, tuple, frozenset. Modify karne ki koshish = naya object banta hai (id change!).',
    '<b>Mutable objects:</b> list, dict, set, bytearray. In-place modify (append, sort, update) karne se <b>same object</b> badalta hai — jitne bhi labels usse point kar rahe hon, <b>sabko change dikhega!</b>',
    '<b><code>is</code> vs <code>==</code> Trap:</b> <b><code>==</code></b> value compare karta hai; <b><code>is</code></b> memory identity (<code>id(x) == id(y)</code>) compare karta hai! (E.g. <code>a = [1,2]; b = [1,2]</code> ⇒ <code>a == b</code> True, par <code>a is b</code> <b>False</b>!).',
    '<b>Slicing <code>seq[start:stop:step]</code>:</b> <code>start</code> inclusive, <code>stop</code> <b>exclusive</b>! Negative step <code>s[::-1]</code> reverses. List slicing <code>a[:]</code> <b>shallow copy</b> banata hai, <code>b = a</code> sirf alias!'
])
story.append(diag_python_copy())
story.append(Spacer(1, 2))
callout(
    'TRAP  |  Two Most Infamous Python GATE Traps! (Verified in Python)',
    '<b>1. Default Mutable Argument Trap:</b> Function def ke waqt default list <b>sirf EK BAAR</b> create hoti hai, har call par nahi!<br/>'
    '<code>def f(x, lst=[]): lst.append(x); return lst</code><br/>'
    '<code>f(1)</code> → <b>[1]</b> &nbsp;|&nbsp; <code>f(2)</code> → <b>[1, 2]</b> &nbsp;|&nbsp; <code>f(3)</code> → <b>[1, 2, 3]</b>! (Fix: <code>lst=None</code> aur andar <code>if lst is None: lst=[]</code>!)<br/>'
    '<b>2. Nested List Multiplication Trap:</b> <code>g = [[0]*2]*3</code> teen <b>SAME inner list references</b> banata hai! <code>g[0][0] = 5</code> se <b><code>[[5,0],[5,0],[5,0]]</code></b> ban jaata hai! (Fix: <code>[[0]*2 for _ in range(3)]</code>!)',
    'trap'
)
callout(
    'GOLDEN RULE  |  Copy &amp; Aliasing Quick Self-Test',
    '<code>a = [[1,2],[3,4]]; b = a[:]; c = copy.deepcopy(a); a[0].append(99)</code><br/>'
    '• <code>b</code> = <b>[[1, 2, 99], [3, 4]]</b> (outer alag, inner shared!) &nbsp;&nbsp; • <code>c</code> = <b>[[1, 2], [3, 4]]</b> (poora independent!).<br/>'
    '<i>Rule:</i> Flat list ke liye <code>[:]</code> kaafi; nested mutable list ke liye <b>deepcopy</b> MUST!',
    'rule'
)

# ══════════════════════════════════════════════════════════════
# CH 02: PYTHON FUNCTIONS, LEGB, COMPREHENSIONS, DICT/SET & OOP
# ══════════════════════════════════════════════════════════════
head('02 | Python Programming  •  [L7–L17 Python PDFs]', 'Scope (LEGB), *args/**kwargs, Lambda, Dict/Set Hashing, OOP &amp; Recursion')
bullets([
    '<b>LEGB Scope Lookup Order:</b> <b>L</b>ocal → <b>E</b>nclosing (nested func) → <b>G</b>lobal (module) → <b>B</b>uilt-in (len, max…). Assignment inside function creates a LOCAL variable unless you declare <b><code>global x</code></b> (module var) or <b><code>nonlocal x</code></b> (enclosing func var)!',
    '<b>Arguments &amp; Functional Tools:</b> Positional args pehle, phir keyword args. <code>*args</code> packs extra positional args into a <b>tuple</b>; <code>**kwargs</code> packs extra keyword args into a <b>dict</b>. <code>zip(a, b)</code> stops at the <b>shortest</b> iterable; <code>map(f, xs)</code> / <code>filter(p, xs)</code> return lazy iterators; <code>lambda x: x*2</code> is a single-expression anonymous function.',
    '<b>List / Dict / Set Comprehensions:</b> <code>[x*x for x in range(5) if x%2==0]</code> → <code>[0, 4, 16]</code>. Dict keys &amp; Set elements <b>MUST be hashable (immutable)</b> — tuple <code>(1,2)</code> OK, list <code>[1,2]</code> raises <code>TypeError: unhashable</code>! Lookup in dict/set is avg <b>O(1)</b> (vs list O(n)!).',
    '<b>Python OOPs &amp; Inheritance:</b> <code>self</code> refers to the current instance (passed automatically). <code>__init__</code> initializes attributes. Child overrides method → call parent via <code>super().method()</code>. Class variable (shared across all instances!) vs instance variable (<code>self.x</code> — per object!).',
    '<b>Recursion Stack &amp; Time:</b> Har recursive call call-stack frame banata hai (Python default recursion limit ≈ 1000). Always trace with a <b>recursion tree</b> — pehle base case identify karo, phir child calls expand karo, aur <i>print before vs after recursive call</i> (forward vs reverse order!) alag check karo!'
])
callout(
    'TRAP  |  Tuple Mutability &amp; Short-Circuit Boolean Return',
    '• <b>Tuple with mutable inside:</b> <code>t = (1, [2, 3]); t[1].append(4)</code> → <b>WORKS!</b> (<code>(1, [2, 3, 4])</code> — tuple holds fixed reference, list inside still mutable!). Par yeh tuple <b>hashable nahi</b> hoga!<br/>'
    '• <b>Python <code>and</code> / <code>or</code> return OPERANDS, not always bool!</b> <code>0 or "hi"</code> → <code>"hi"</code>; <code>"" and 5</code> → <code>""</code>; <code>3 and 7</code> → <code>7</code>!',
    'trap'
)

# ══════════════════════════════════════════════════════════════
# CH 03: ASYMPTOTIC NOTATIONS & TRICKY LOOPS
# ══════════════════════════════════════════════════════════════
head('03 | Algorithms Foundations  •  [32–37 Asymptotics PDFs]', 'Asymptotic Notations (O, Ω, Θ, o, ω), Growth Hierarchy &amp; Loop Tricks')
story.append(P('<b>Basic baat samajh:</b> Exact runtime machine-dependent hai, isliye hum dekhte hain ki <b>n → ∞</b> jaane par steps kitni tezi se badhte hain (constants aur lower-order terms drop karo!).'))
formula('1 &lt; log log n &lt; log n &lt; (log n)<sup>k</sup> &lt; √n &lt; n &lt; n log n &lt; n<sup>2</sup> &lt; n<sup>3</sup> &lt; 2<sup>n</sup> &lt; n! &lt; n<sup>n</sup>')
bullets([
    '<b>5 Notations:</b> <b>O(g)</b>: ≤ c·g (upper bound, tight or loose). <b>Ω(g)</b>: ≥ c·g (lower bound). <b>Θ(g)</b>: tight (both O &amp; Ω). <b>o(g)</b>: strictly smaller (lim f/g = 0). <b>ω(g)</b>: strictly bigger (lim f/g = ∞).',
    '<b>Log Identities (Exam Lifesavers!):</b> <b>n<sup>log<sub>a</sub> b</sup> = b<sup>log<sub>a</sub> n</sup></b>; log(n!) = <b>Θ(n log n)</b> (Stirling!); base change log<sub>a</sub> n = log<sub>b</sub> n / log<sub>b</sub> a (so log base is a constant inside O/Θ — <i>except in exponents!</i>).',
    '<b>Exponent Trap:</b> <b>2<sup>2n</sup> = 4<sup>n</sup> ≠ O(2<sup>n</sup>)!</b> Because 4<sup>n</sup>/2<sup>n</sup> = 2<sup>n</sup> → ∞! Similarly <b>2<sup>n+1</sup> = O(2<sup>n</sup>)</b> IS true (constant factor 2!).'
])
table(
    ['Loop Pattern', 'Exact Time', 'Step-by-Step Math'],
    [
        ['i=1; i&lt;n; i*=2', 'Θ(log<sub>2</sub> n)', 'i = 1, 2, 4, …, 2<sup>k</sup> &lt; n ⇒ k = log<sub>2</sub> n'],
        ['i=1; i<sup>2</sup>&lt;n; i++', 'Θ(√n)', 'Runs until i = √n'],
        ['i=2; i&lt;n; i=i<sup>2</sup>', 'Θ(log log n)', 'i = 2, 2<sup>2</sup>, 2<sup>4</sup>, …, 2<sup>2^k</sup> &lt; n ⇒ k = log log n'],
        ['for i=1..n: for j=1; j&lt;n; j+=i', 'Θ(n log n)', 'Harmonic sum: n/1 + n/2 + … + n/n = n·H<sub>n</sub> ≈ n ln n'],
        ['i=1; i&lt;n; i*=2: for j=1..i', 'Θ(n)', 'GP sum: 1 + 2 + 4 + … + n = 2n − 1'],
    ],
    [60*mm, 30*mm, 80*mm]
)
qbox('Annotated Notes • 33 Loop Complexities PDF (p.31–40)', [
    ('<b>[Q15 &amp; Q16 p.31–34]</b> (a) <i>for(i=1; i&lt;n<sup>3</sup>; i*=n) for(j=0; j&lt;n; j+=2) for(k=1; k&lt;n; k*=3)</i>. (b) <i>for(i=0; i&lt;n<sup>3</sup>; i++) { if(i%3==0) break; else print; }</i>.',
     '(a) Outer runs 3× (O(1)), mid n/2, inner log<sub>3</sub>n ⇒ <b>Θ(n log n)</b>! (b) Breaks immediately on <b>i = 0</b> (0%3 == 0) ⇒ <b>Θ(1)!</b>'),
    ('<b>[Q17, Q18 &amp; Q19 p.35–40]</b> (a) <i>for(i=1; i&lt;n; i*=2) for(j=1; j&lt;i; j++) sum++;</i> (b) <i>for(i=1; i&lt;n; i++) for(j=0; j&lt;i*i; j++) if(j%i==0) for(k=0; k&lt;j; k++) sum++;</i> (c) <i>for(i=1; i≤N; i*=2) for(j=1; j≤i<sup>2</sup>; j*=2) sum++;</i>.',
     '(a) 1+2+4+…+n/2 = <b>Θ(n)</b>! (b) j%i==0 hits i times/iter, k runs O(i<sup>2</sup>) ⇒ ∑ i<sup>3</sup> = <b>Θ(n<sup>4</sup>)</b>! (c) ∑<sub>k</sub> 2k = <b>Θ((log n)<sup>2</sup>)</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 04: RECURRENCE RELATIONS & MASTER THEOREM
# ══════════════════════════════════════════════════════════════
head('04 | Algorithms  •  [50 Recurrence Relations PDF]', 'Recurrence Relations: Unrolling, Recursion Tree &amp; Master Theorem')
story.append(diag_rec_tree())
story.append(Spacer(1, 2))
formula('Master Theorem:  T(n) = a·T(n/b) + Θ(n<sup>d</sup> log<sup>p</sup> n)   (a ≥ 1, b &gt; 1)  — Compare  c = log<sub>b</sub>(a)  vs  d')
table(
    ['Case', 'Condition (c = log<sub>b</sub> a)', 'Exact Closed Form', 'Classic Example'],
    [
        ['<b>Case 1</b> (Leaves win)', '<b>c &gt; d</b> (poly bigger)', '<b>Θ(n<sup>c</sup>)</b>', 'T(n) = 4T(n/2) + n ⇒ c=2 &gt; 1 ⇒ <b>Θ(n<sup>2</sup>)</b>'],
        ['<b>Case 2a</b> (Tie, p &gt; −1)', '<b>c = d, p &gt; −1</b>', '<b>Θ(n<sup>c</sup> log<sup>p+1</sup> n)</b>', 'T(n) = 2T(n/2) + n (p=0) ⇒ <b>Θ(n log n)</b>'],
        ['<b>Case 2b</b> (Tie, p = −1)', '<b>c = d, p = −1</b>', '<b>Θ(n<sup>c</sup> log log n)</b>', 'T(n) = 2T(n/2) + n/log n ⇒ <b>Θ(n log log n)</b>'],
        ['<b>Case 2c</b> (Tie, p &lt; −1)', '<b>c = d, p &lt; −1</b>', '<b>Θ(n<sup>c</sup>)</b>', 'T(n) = 2T(n/2) + n/log<sup>2</sup>n ⇒ <b>Θ(n)</b>'],
        ['<b>Case 3</b> (Root wins)', '<b>c &lt; d</b> (+ regularity)', '<b>Θ(n<sup>d</sup> log<sup>p</sup> n)</b>', 'T(n) = 2T(n/2) + n<sup>2</sup> ⇒ <b>Θ(n<sup>2</sup>)</b>'],
    ],
    [34*mm, 34*mm, 36*mm, 66*mm]
)
bullets([
    '<b>When Master Theorem FAILS:</b> Non-polynomial gap! E.g. <code>T(n) = 2T(n/2) + n/log n</code> → Case 2b gives Θ(n log log n)! (Basic 3-case Master fails — Extended Master with p handles it!). Also fails if <code>a</code> is not constant (e.g. <code>2<sup>n</sup>T(n/2)</code>) or <code>f(n)</code> negative.',
    '<b>Decreasing Recurrences (Unroll!):</b> <code>T(n) = T(n−1) + 1</code> ⇒ <b>Θ(n)</b>; <code>T(n) = T(n−1) + n</code> ⇒ <b>Θ(n<sup>2</sup>)</b>; <code>T(n) = 2T(n−1) + 1</code> ⇒ <b>Θ(2<sup>n</sup>)</b> (Hanoi!).',
    '<b>Variable Change Trick:</b> <code>T(n) = 2T(√n) + log n</code>. Put <b>n = 2<sup>m</sup></b> ⇒ S(m) = 2S(m/2) + m = Θ(m log m) = <b>Θ(log n · log log n)</b>!'
])

# ══════════════════════════════════════════════════════════════
# CH 05: ARRAYS, 2D & 3D ADDRESS MATH
# ══════════════════════════════════════════════════════════════
head('05 | Data Structures  •  [Arrays &amp; Memory Layout]', '2D / 3D Array Address Calculation (Row-Major vs Column-Major)')
story.append(P('<b>Basic baat samajh:</b> Memory 1D flat byte array hai! Multi-dimensional array store karne ke sirf 2 tareeke hain: <b>Row-Major</b> (C/Python — rightmost index fastest badalta hai!) aur <b>Column-Major</b> (Fortran/MATLAB — leftmost index fastest badalta hai!).'))
formula('A[LB<sub>1</sub>..UB<sub>1</sub>][LB<sub>2</sub>..UB<sub>2</sub>][LB<sub>3</sub>..UB<sub>3</sub>],  sizes P=UB<sub>1</sub>−LB<sub>1</sub>+1, Q, R, width w;  offsets i=idx<sub>1</sub>−LB<sub>1</sub>, j=idx<sub>2</sub>−LB<sub>2</sub>, k=idx<sub>3</sub>−LB<sub>3</sub><br/><b>Row-Major:</b> Base + (i·Q·R + j·R + k)·w    |    <b>Col-Major:</b> Base + (i + j·P + k·P·Q)·w')
callout(
    '✓ Concrete Worked 3D Example (Verified!)',
    'Given <b>A[1..3][2..5][0..2]</b> (so P=3, Q=4, R=3), <b>w = 4 B</b>, <b>Base = 1000</b>. Find address of <b>A[2][4][2]</b>!<br/>'
    '• Offsets: i = 2−1 = <b>1</b>, j = 4−2 = <b>2</b>, k = 2−0 = <b>2</b>.<br/>'
    '• <b>Row-Major:</b> 1000 + (1·4·3 + 2·3 + 2)·4 = 1000 + (12 + 6 + 2)·4 = 1000 + 80 = <b>1080</b>!<br/>'
    '• <b>Col-Major:</b> 1000 + (1 + 2·3 + 2·3·4)·4 = 1000 + (1 + 6 + 24)·4 = 1000 + 124 = <b>1124</b>!',
    'ex'
)

# ══════════════════════════════════════════════════════════════
# CH 06: STACKS, QUEUES, POSTFIX, CATALAN & CIRCULAR QUEUE
# ══════════════════════════════════════════════════════════════
head('06 | Data Structures  •  [38–42 Stack &amp; Queue PDFs]', 'Stacks, Infix→Postfix, Catalan Numbers &amp; Circular Queue')
bullets([
    '<b>Infix → Postfix Step-by-Step Rule:</b> Precedence: <code>^</code> (right-assoc!) &gt; <code>*, /</code> (left-assoc) &gt; <code>+, -</code> (left-assoc). Operand seedha output mein; <code>(</code> push; <code>)</code> pop until <code>(</code>; operator <code>op</code>: pop stack jab tak top ≥ prec(op) (strictly &gt; if right-assoc!), phir push <code>op</code>.',
    '<b>Example (Python verified):</b> <code>A + B * (C - D) / E</code> → <b><code>ABCD-*E/+</code></b>! Postfix evaluation: operand push; operator pop <b>b</b> then <b>a</b>, push <b>a op b</b> (order matters for − and /!).',
    '<b>Catalan Numbers C<sub>n</sub> = C(2n, n)/(n + 1):</b> # valid stack permutations of 1..n (C<sub>3</sub>=<b>5</b>, C<sub>4</sub>=<b>14</b>, C<sub>5</sub>=<b>42</b>); # unlabeled binary trees on n nodes; # balanced parentheses! <b>Invalid Stack Perm Trap:</b> Permutation is invalid iff it contains a <b>3-1-2 pattern</b> (e.g. for 1,2,3: <code>3, 1, 2</code> impossible!).',
    '<b>2-Stack Queue (Amortized O(1)):</b> Push → <code>S1</code> (O(1)). Pop/Front → agar <code>S2</code> empty hai toh saare <code>S1</code> elements pop karke <code>S2</code> mein push karo, phir <code>S2.pop()</code>. Har element max 2 push + 2 pop ⇒ <b>amortized O(1)</b>!'
])
story.append(diag_cqueue())

# ══════════════════════════════════════════════════════════════
# CH 07: LINKED LISTS & FLOYD CYCLE PROOF
# ══════════════════════════════════════════════════════════════
head('07 | Data Structures  •  [18–31 Linked List PDFs]', 'Linked Lists, Reversal, Floyd Cycle Proof &amp; MergeSort Advantage')
bullets([
    '<b>Reverse Singly LL (Iterative — 3 Pointers):</b> <code>prev=None; curr=head</code>. Loop: <code>nxt=curr.next; curr.next=prev; prev=curr; curr=nxt</code>. Returns <code>prev</code>! O(n) time, O(1) space.',
    '<b>Floyd Cycle Detection &amp; Start-of-Loop Proof (O(n) time, O(1) space):</b> Slow moves 1 step, fast moves 2 steps. Loop hai toh guaranteed milenge! <i>Start proof:</i> distance head→start = L, start→meet = k, cycle len = C ⇒ 2(L+k) ≡ L+k (mod C) ⇒ <b>L ≡ C − k (mod C)</b>! So ek pointer head par, ek meet par rakho, dono 1-1 step chalao — <b>exact cycle start par milenge!</b>',
    '<b>Why MergeSort on LL beats Array:</b> Binary search on sorted LL is <b>Θ(n)</b> (no O(1) random access!). Par MergeSort LL par O(n log n) time aur <b>O(log n)</b> auxiliary space leta hai (recursion stack only — pointer relinking O(1)!), vs Array O(n)!',
    '<b>Delete Node Given Only Pointer p (non-tail):</b> <code>p.data = p.next.data; p.next = p.next.next</code> — <b>O(1)!</b>'
])
qbox('Weekly Quiz 20 • Linked List PDF (Official Key p.10–11)', [
    ('<b>[WQ20 1.1.16 p.9]</b> <i>myFunction(head)</i> prints data, recurses on <i>head→next→next</i> if <i>head→next != NULL</i>, prints data again. Output on <b>1 → 5 → 9 → 4 → 7 → 6</b>?',
     'Calls: 1 → 9 → 7, prints forward then unwinds ⇒ <b>197791 (Option A)!</b> (Verified Python + official key!)'),
    ('<b>[WQ20 1.1.1 &amp; 1.1.8 MSQ]</b> (a) Sorted circular <i>doubly</i> LL (head at min): O(1) ops? (b) Unsorted <i>singly</i> LL with head+tail pointers: which are O(1)? (I) Insert front (II) Insert rear (III) Delete front (IV) Delete rear.',
     '(a) <b>A, B, D</b> (min, max=head→prev, delete given ptr — search is O(n), NOT O(log n)!). (b) <b>I, II, III only (Option C)</b> — delete rear needs tail’s predecessor O(n)!'),
    ('<b>[WQ20 1.1.15 &amp; 1.1.20]</b> (a) Concatenate 2 lists in O(1) given ONLY head pointers (no swap): which list? (b) <i>removeLast</i> using p, q=first→next works for?',
     '(a) <b>Circular Doubly LL (Option D)</b> (head→prev gives tail in O(1)!). (b) <b>All LLs with &gt; 1 node (Option C)</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 08: BINARY TREES, TRAVERSALS & RECONSTRUCTION
# ══════════════════════════════════════════════════════════════
head('08 | Trees  •  [44–48 Binary Tree PDFs]', 'Binary Tree Identities, Traversals &amp; Unique Reconstruction')
bullets([
    '<b>Height Convention Trap:</b> CLRS/GATE aksar single node ka height <b>0</b> (edges count) maanta hai (empty = −1); kuch books 1 maanti hain. Hamesha question ka convention check karo!',
    '<b>Fundamental Identity (Every Non-Empty BT):</b> <b># Leaves (L) = # Degree-2 Nodes (I<sub>2</sub>) + 1</b>! (Full BT: only 0 or 2 children ⇒ N = 2L − 1; Complete BT: filled level-by-level left-to-right; Perfect BT: N = 2<sup>h+1</sup> − 1.)',
    '<b>3 DFS Traversals:</b> Pre (Root-L-R), In (L-Root-R), Post (L-R-Root). <b>Step-by-Step Reconstruction:</b> Preorder ka 1st (ya Postorder ka last) = <b>root</b>! Inorder mein us root ko dhoondho → uske left sab left-subtree, right sab right-subtree — recurse!',
    '<b>Uniqueness Rule:</b> <code>In + Pre</code>, <code>In + Post</code>, <code>In + Level</code> → <b>ALWAYS unique!</b> <code>Pre + Post</code> → unique <b>IFF Full Binary Tree</b> (0 or 2 children)!'
])
qbox('Practice Set 45 • Trees &amp; BST (Berkeley/Princeton p.55–66)', [
    ('<b>[Q27 Berkeley CS61B p.55–58]</b> Tree diameter (edge count; root height = 0): fill <i>int nodeDiam = ____;</i>.',
     '<b>2 + height(T→left) + height(T→right) (Option B)!</b> (Each subtree adds 1 edge connecting to T!)'),
    ('<b>[Q28 p.59–61 &amp; Q30 Princeton COS226 p.65–66]</b> (a) <i>related(anc, desc)</i> checks if <i>anc</i> is ancestor of <i>desc</i> — recursive line? (b) Knowing a tree is a <b>BST</b>, which single traversal uniquely reconstructs it?',
     '(a) <b>related(anc→left, desc) || related(anc→right, desc) (Option D)!</b> (b) Pre: <b>Yes</b>, In: <b>No</b>, Post: <b>Yes</b>, Level: <b>Yes</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 09: BST DELETE (0/1/2) & AVL ALL 4 ROTATIONS
# ══════════════════════════════════════════════════════════════
head('09 | Balanced Trees  •  [BST &amp; AVL Deep Dive]', 'BST Delete (All 3 Cases) &amp; AVL Tree — ALL 4 Rotations')
bullets([
    '<b>BST Core &amp; Postorder-{1..n} Trap:</b> Inorder of BST = sorted! Range search = O(log n + m). Postorder se unique BST build karne mein arbitrary values par O(n log n) lagta hai — par agar values <b>{1, 2, …, n}</b> hon, toh inorder index O(1) mein pata hai ⇒ <b>Θ(n)</b>!',
    '<b>BST Delete — All 3 Cases:</b> (1) <b>0 children (leaf):</b> seedha remove. (2) <b>1 child:</b> parent ko child se link kar do (bypass). (3) <b>2 children:</b> node ka data replace karo <b>Inorder Successor</b> (right subtree ka min) ya <b>Inorder Predecessor</b> (left subtree ka max) se — phir us successor/predecessor (max 1 child!) ko delete karo!'
])
story.append(diag_avl())
story.append(Spacer(1, 2))
bullets([
    '<b>AVL Min Nodes &amp; Max Height (Fibonacci!):</b> <b>N(h) = N(h−1) + N(h−2) + 1</b> (N(0)=1, N(1)=2, N(2)=4, N(3)=7, N(4)=12, N(5)=20…). Gives strict bound <b>h ≤ 1.44 log<sub>2</sub> n</b>!',
    '<b>AVL Insert vs Delete Rotation Trap:</b> <b>Insertion</b> mein max <b>1 single/double rotation</b> se poora tree balance ho jaata hai! <b>Deletion</b> mein ek fix karne ke baad ancestor unbalanced ho sakta hai — isliye root tak jaakar <b>O(log n) rotations</b> lag sakte hain!'
])

# ══════════════════════════════════════════════════════════════
# CH 10: BINARY HEAPS & HEAP SORT
# ══════════════════════════════════════════════════════════════
head('10 | Priority Queues  •  [61 Heap &amp; Heap Sort PDF]', 'Binary Heaps, Bottom-Up BuildHeap Θ(n) Proof &amp; Structural Facts')
formula('1-indexed CBT:  Parent(i) = ⌊i/2⌋  |  Left(i) = 2i  |  Right(i) = 2i+1  |  Leaves start at ⌊n/2⌋ + 1')
bullets([
    '<b>Core Ops:</b> FindMin = <b>O(1)</b>; Insert (append + Sift-Up) = <b>O(log n)</b>; DeleteMin (swap root↔last, pop, Sift-Down/Heapify) = <b>O(log n)</b>.',
    '<b>Top-Down Insert vs Bottom-Up BuildHeap Trap:</b> n inserts one-by-one = <b>O(n log n)</b>! Bottom-up BuildHeap (call Heapify backwards from ⌊n/2⌋ down to 1) = <b>Θ(n)</b> (kyunki aadhe nodes leaves hain jinpar 0 work, aur root par hi sirf log n work!).',
    '<b>Min-Heap Exam Facts (Mahek Garala AIR 75):</b> Max element <b>hamesha leaf</b> par hota hai! k-th smallest (all distinct) hamesha levels <b>0..k−1</b> ke beech hota hai! Merging two heaps: general O(n+m); same height → last leaf ko naya root banao + Heapify in <b>O(log n)</b>! # Min-Heaps on N distinct items (DP): <b>C(N−1, L)·H(L)·H(N−1−L)</b>.'
])
qbox('Annotated Notes • 61 Heap &amp; Heap Sort PDF (p.20–25)', [
    ('<b>[61 p.24]</b> Run bottom-up <b>Build-Max-Heap</b> on array <b>[5, 0, 2, 8, 7, 3, 9]</b> (0-indexed: i = ⌊n/2⌋−1 down to 0). Final max-heap array?',
     'i=2 (2↔9): [5,0,9,8,7,3,2]; i=1 (0↔8): [5,8,9,0,7,3,2]; i=0 (5↔9): <b>[9, 8, 5, 0, 7, 3, 2]</b>! (Python verified!)'),
    ('<b>[61 p.21–25]</b> Why is bottom-up Build-Heap <b>O(n)</b> while Heap-Sort is <b>O(n log n)</b>?',
     'Build-Heap sum = ∑ 2<sup>h−i</sup>·i = 2<sup>h</sup> ∑ (i/2<sup>i</sup>) ≤ <b>2·2<sup>h</sup> = O(n)</b>! Heap-Sort then does n extract-max + heapify calls: ∑ log(k) = <b>O(n log n)</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 11: HASHING & COLLISION RESOLUTION
# ══════════════════════════════════════════════════════════════
head('11 | Hashing  •  [49 Hashing PDF]', 'Load Factor Bounds, Probing, Clustering &amp; Expected Collisions')
story.append(P('Table size <b>m</b>, keys <b>n</b>, Load Factor <b>α = n / m</b> (open addressing: 0 ≤ α ≤ 1; chaining: α can be &gt; 1!).'))
table(
    ['Method / Metric', 'Formula / Bound', 'Key Exam Notes'],
    [
        ['Chaining (Avg Search)', 'Unsuc: <b>O(1 + α)</b> ; Suc: <b>O(1 + α/2)</b>', 'Expected items/slot = α; O(1) if m = Θ(n).'],
        ['Open Addr. (Uniform)', 'Unsuc ≤ <b>1/(1−α)</b> ; Suc ≤ <b>(1/α)ln(1/(1−α))</b>', 'Constant O(1) if α &lt; 1 bounded away from 1!'],
        ['Collisions &amp; Empty Slots', 'Collisions = <b>n(n−1)/(2m)</b> ; Empty = m(1−1/m)<sup>n</sup>', 'Linearity of expectation over pairs (i, j)!'],
        ['Linear Probing', 'h(k,i) = (h′(k) + i) mod m', '<b>Primary Clustering</b> (long blocks grow faster!).'],
        ['Quadratic Probing', 'h(k,i) = (h′(k) + c<sub>1</sub>i + c<sub>2</sub>i<sup>2</sup>) mod m', 'No primary; causes <b>Secondary Clustering</b>!'],
        ['Double Hashing', 'h(k,i) = (h<sub>1</sub>(k) + i·h<sub>2</sub>(k)) mod m', 'Best! Avoids BOTH (pick h<sub>2</sub>(k) coprime to m, h<sub>2</sub>≠0!).'],
        ['Perfect Hashing', 'Worst-case lookup = <b>O(1)</b>', 'Static keys known in advance (2-level table).'],
    ],
    [38*mm, 72*mm, 60*mm]
)
qbox('Annotated Notes • 49 Hashing PDF (p.170–181)', [
    ('<b>[GATE CSE 2004]</b> Table size <b>m = 10</b>, insert keys <b>{43, 165, 62, 123, 142}</b>. Where does <b>142</b> land under (a) Linear Probing (h=k mod 10), (b) Double Hashing (h<sub>1</sub>=k mod 10, h<sub>2</sub>=1+(k mod 7))?',
     '(a) Linear: 43→3, 165→5, 62→2, 123→4, 142 (2→3→4→5 occ) → <b>slot 6</b>! (b) Double: 123→8 (3+5). For 142: h<sub>1</sub>=2 (occ), h<sub>2</sub>=1+(142%7)=3 ⇒ probes 2→5→8→<b>slot 1</b>! (Python verified!)'),
    ('<b>[Hashing Bounds]</b> (a) Expected collisions inserting n=20 keys into m=100 slots? (b) Uniform open addr bounds at α = 0.75 (unsuc vs suc)?',
     '(a) 20×19/200 = <b>1.9</b>. (b) Unsuccessful ≤ 1/0.25 = <b>4.0</b>; Successful ≤ (1/0.75)ln(4) ≈ <b>1.85</b> probes!'),
])

# ══════════════════════════════════════════════════════════════
# CH 12: SORTING ALGORITHMS & LOWER BOUND
# ══════════════════════════════════════════════════════════════
head('12 | Algorithms  •  [51–55, 58–60 Sorting PDFs]', 'Comparison Sorts, Linear Sorts, Inversions &amp; Ω(n log n) Lower Bound')
table(
    ['Algorithm', 'Best / Avg / Worst', 'Space | Stable | In-Place | Key Trick'],
    [
        ['Insertion Sort', 'O(n) / O(n<sup>2</sup>) / O(n<sup>2</sup>)', 'O(1) | <b>Yes</b> | Yes | Swaps = <b># inversions</b>! Best on nearly sorted.'],
        ['Selection Sort', 'O(n<sup>2</sup>) / O(n<sup>2</sup>) / O(n<sup>2</sup>)', 'O(1) | No | Yes | Min swaps: <b>O(n)</b> writes!'],
        ['Bubble Sort*', 'O(n) / O(n<sup>2</sup>) / O(n<sup>2</sup>)', 'O(1) | <b>Yes</b> | Yes | *O(n) only with swapped flag!'],
        ['Merge Sort', 'O(n log n) always', 'O(n) arr / O(log n) LL | <b>Yes</b> | No | Divide+merge!'],
        ['Quick Sort', 'O(n log n) / O(n log n) / O(n<sup>2</sup>)', 'O(log n) stack | No | Yes | Worst when sorted w/ 1st/last pivot!'],
        ['Heap Sort', 'O(n log n) always', 'O(1) | No | Yes | Guaranteed O(n log n) in-place!'],
        ['Counting / Radix', 'O(n+k) / O(d(n+k))', 'O(n+k) | <b>Yes</b> | No | Non-comparison (beats Ω(n log n)!).'],
    ],
    [28*mm, 48*mm, 94*mm]
)
story.append(P('<b>Decision-Tree Lower Bound Proof:</b> Koi bhi comparison sort n! permutations distinguish karta hai. Binary tree of height h has ≤ 2<sup>h</sup> leaves ⇒ 2<sup>h</sup> ≥ n! ⇒ <b>h ≥ log<sub>2</sub>(n!) = Ω(n log n)</b>! (Isliye comparison sorts O(n) nahi ho sakte — Counting/Radix comparison nahi karte!)'))

# ══════════════════════════════════════════════════════════════
# CH 13: GRAPH TRAVERSALS, DFS 4 EDGE TYPES & TOPO SORT
# ══════════════════════════════════════════════════════════════
head('13 | Graph Algorithms  •  [56 DFS/BFS PDF]', 'BFS, DFS Discovery/Finish Times, 4 Edge Types &amp; Topological Sort')
bullets([
    '<b>Adj List vs Adj Matrix:</b> List: Space O(V+E), BFS/DFS <b>O(V+E)</b> (best for sparse!). Matrix: Space O(V<sup>2</sup>), edge check O(1), BFS/DFS <b>O(V<sup>2</sup>)</b> (best for dense!).',
    '<b>BFS (FIFO Queue):</b> Level-by-level explores → finds <b>shortest path (unweighted!)</b> from source s to ALL reachable vertices! Also checks <b>Bipartiteness</b> (2-coloring / no odd cycle!).',
    '<b>DFS (LIFO Stack / Recursion):</b> Tracks discovery <code>d[u]</code> &amp; finish <code>f[u]</code>. <b>Cycle Detection:</b> Directed graph has cycle <b>iff DFS finds a Back Edge!</b>',
    '<b>Topological Sort (DAG ONLY!):</b> (1) <i>DFS:</i> Run DFS, push node on finish → <b>reverse finish-time order!</b> (2) <i>Kahn’s (BFS):</i> Repeatedly pop in-degree 0 nodes &amp; decrement neighbors’ in-degrees (if processed &lt; V ⇒ cycle!).'
])
story.append(diag_dfs_edges())

# ══════════════════════════════════════════════════════════════
# CH 14: SHORTEST PATHS & MINIMUM SPANNING TREES (MST)
# ══════════════════════════════════════════════════════════════
head('14 | Graph Algorithms  •  [57 Dijkstra / Bellman-Ford &amp; MST]', 'Dijkstra, Bellman-Ford, Floyd-Warshall, Prim &amp; Kruskal')
table(
    ['Algorithm', 'Weights Allowed', 'Time (Adj List + Min-Heap)', 'Core Idea / Trap'],
    [
        ['<b>Dijkstra</b>', '<b>w ≥ 0 ONLY!</b>', 'O((V + E) log V)', 'Greedy settle min dist! Breaks on negative edges!'],
        ['<b>Bellman-Ford</b>', 'Negative OK!', 'O(V · E)', 'Relax ALL edges <b>V−1</b> times; V-th pass updates ⇒ <b>neg cycle!</b>'],
        ['<b>DAG Shortest Path</b>', 'Negative OK!', 'O(V + E)', 'Relax edges in <b>Topological Order</b> (1 pass!).'],
        ['<b>Floyd-Warshall</b>', 'Neg OK (no neg cyc)', 'O(V<sup>3</sup>)', 'All-pairs DP: dist[i][j] via intermediates {1..k}.'],
        ['<b>Prim’s MST</b>', 'Undirected (any w)', 'O((V + E) log V)', 'Grow single tree via min crossing edge (Cut Property!).'],
        ['<b>Kruskal’s MST</b>', 'Undirected (any w)', 'O(E log E) = O(E log V)', 'Sort edges + add if no cycle (<b>Union-Find!</b>).'],
    ],
    [32*mm, 34*mm, 40*mm, 64*mm]
)
callout(
    '✓ Worked Dijkstra Trace &amp; Negative-Edge Failure Counterexample (Python Verified!)',
    '• <b>Normal Trace (A→B:4, A→C:1, C→B:2, B→D:1, C→D:5):</b> Init A=0, rest ∞. Pop A(0)→ B=4, C=1. Pop C(1)→ relax B=min(4,1+2)=<b>3</b>, D=6. Pop B(3)→ relax D=min(6,3+1)=<b>4</b>. Pop D(4) → Final: <b>{A:0, C:1, B:3, D:4}</b>!<br/>'
    '• <b>Negative-Weight Trap (A→B:2, A→C:5, C→B:−4):</b> Dijkstra pops A(0) → B=2, C=5. Phir greedy pops &amp; <b>locks B=2</b>! Baad mein C(5) se path A→C→B = 5−4 = <b>1 &lt; 2</b> dikhta hai, par B pehle hi lock ho chuka — <b>WRONG!</b> (Use Bellman-Ford!)',
    'ex'
)
qbox('Annotated Notes • 62 DFS/BFS &amp; Sorting PYQs (p.25–34)', [
    ('<b>[GATE CSE 2014 S2 Q14 p.25]</b> BFS tree T from source W in an unweighted, connected, undirected graph computes? (A) all-pairs shortest path (B) shortest path from W to <b>every</b> vertex (C) W to leaves only (D) longest path.',
     '<b>Option B!</b> (C says “only leaves” → false! Triangle A–B–C proves all-pairs A false!)'),
    ('<b>[GATE CSE 1999 Q1.14 / ISRO 2015]</b> Straight 2-way merge sort on <b>20, 47, 15, 8, 9, 4, 40, 30, 12, 17</b>. Order after <b>2nd pass</b>?',
     'Pass 1 (pairs): [20,47],[8,15],[4,9],[30,40],[12,17]. Pass 2 (size 4): <b>8, 15, 20, 47, 4, 9, 30, 40, 12, 17 (Option B)!</b>'),
    ('<b>[GATE CSE 1996 Q2.15 &amp; 2019 Q20]</b> (a) Quicksort (1st elem pivot) comparisons on [1..n] (C<sub>1</sub>) vs [n..1] (C<sub>2</sub>)? (b) Random pivot on 25 distinct items: prob pivot hits worst location in round 1?',
     '(a) <b>C<sub>1</sub> = C<sub>2</sub></b> (both exact n−1, n−2,… splits!). (b) Min or max: 2/25 = <b>0.08</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 15: GREEDY VS DYNAMIC PROGRAMMING (WORKED TABLES!)
# ══════════════════════════════════════════════════════════════
head('15 | Algorithm Design  •  [Greedy vs Dynamic Programming]', 'Fractional vs 0/1 Knapsack &amp; LCS — Full Python-Verified DP Tables')
story.append(P('<b>Basic baat samajh:</b> Dono optimization problems solve karte hain with <b>optimal substructure</b>. <b>Greedy</b> ek baar local best choose karke aage badh jaata hai (kabhi backtrack nahi karta — e.g. Fractional Knapsack by v/w ratio, Huffman, Prim/Kruskal, Activity Selection!). Jab Greedy fail ho (overlapping subproblems + indivisible choices!), tab <b>DP</b> saare subproblems ek table mein store karke solve karta hai!'))
h2('Worked DP 1 — 0/1 Knapsack (W = 5; items: (wt,val) = {(2,3), (3,4), (4,5)})')
story.append(P('Recurrence: <code>dp[i][w] = max(dp[i−1][w], val<sub>i</sub> + dp[i−1][w − wt<sub>i</sub>])</code> (when wt<sub>i</sub> ≤ w).'))
table(
    ['Item \\ Cap w', '0', '1', '2', '3', '4', '5'],
    [
        ['0 (none)', '0', '0', '0', '0', '0', '0'],
        ['1: (w=2, v=3)', '0', '0', '3', '3', '3', '3'],
        ['2: (w=3, v=4)', '0', '0', '3', '4', '4', '<b>7</b>'],
        ['3: (w=4, v=5)', '0', '0', '3', '4', '5', '<b>7 (OPT!)</b>'],
    ],
    [32*mm, 23*mm, 23*mm, 23*mm, 23*mm, 23*mm, 23*mm]
)
h2('Worked DP 2 — Longest Common Subsequence (LCS of “ABCD” vs “ACBD”)')
story.append(P('Recurrence: match ⇒ <code>1 + dp[i−1][j−1]</code>; mismatch ⇒ <code>max(dp[i−1][j], dp[i][j−1])</code>. Time: O(m·n).'))
table(
    ['s1 \\ s2', '∅', 'A', 'C', 'B', 'D'],
    [
        ['∅', '0', '0', '0', '0', '0'],
        ['<b>A</b>', '0', '<b>1</b>', '1', '1', '1'],
        ['<b>B</b>', '0', '1', '1', '<b>2</b>', '2'],
        ['<b>C</b>', '0', '1', '<b>2</b>', '2', '2'],
        ['<b>D</b>', '0', '1', '2', '2', '<b>3 (ABD / ACD!)</b>'],
    ],
    [28*mm, 24*mm, 24*mm, 24*mm, 24*mm, 46*mm]
)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# CH 16: 1-PAGE RAPID-REVISION CHEAT SHEET
# ══════════════════════════════════════════════════════════════
head('16 | Rapid Revision  •  30 Min Before Mock', 'Python, DS &amp; Algorithms — Master Cheat-Sheet &amp; Top 12 Traps')
table(
    ['Topic', 'Key Formula / Bound', 'Top Trap to Watch'],
    [
        ['Python Copy/Args', '<code>[:]</code> shallow; <code>deepcopy</code> full; <code>def f(x,l=None)</code>', '<code>def f(x,l=[])</code> shares list across ALL calls!'],
        ['Python Hash/Scope', 'LEGB + <code>global</code>/<code>nonlocal</code>; keys immutable', '<code>[[0]*2]*3</code> shares inner row; <code>and/or</code> return operand!'],
        ['Asymptotics', 'log(n!) = Θ(n log n); n<sup>log b</sup> = b<sup>log n</sup>', '2<sup>2n</sup> ≠ O(2<sup>n</sup>)! Check <code>break</code> on i=0!'],
        ['Master Theorem', 'T=aT(n/b)+Θ(n<sup>d</sup> log<sup>p</sup> n), c=log<sub>b</sub>a', 'c=d, p=−1 ⇒ Θ(n<sup>c</sup> log log n)!'],
        ['3D Array', 'RM: iQR+jR+k; CM: i+jP+kPQ', 'Always subtract lower bounds LB<sub>1</sub>, LB<sub>2</sub>, LB<sub>3</sub>!'],
        ['Stack / Queue', 'C<sub>n</sub>=C(2n,n)/(n+1); CircQ: (rear+1)%N==front', '3-1-2 pattern invalid stack perm! 2-stack Q = amort O(1)!'],
        ['Linked List', 'Floyd cycle: L ≡ C−k (mod C); MergeSort O(log n)', 'Binary search on sorted LL is Θ(n)!'],
        ['BT / BST / AVL', 'L = I<sub>2</sub>+1; AVL N(h)=N(h−1)+N(h−2)+1', 'Pre+Post unique iff Full BT! AVL delete = O(log n) rots!'],
        ['Binary Heap', '1-idx: 2i, 2i+1; BuildHeap = Θ(n)', 'Top-down n inserts = O(n log n)! Max of min-heap at leaf!'],
        ['Hashing', 'Unsuc ≤ 1/(1−α); Coll = n(n−1)/(2m)', 'Double hashing avoids BOTH clusterings (h<sub>2</sub>≠0, coprime m)!'],
        ['Sorting', 'Comparison lower bound = Ω(n log n)', 'Insertion swaps = # inversions! QuickSort worst = sorted!'],
        ['Graphs / DP', 'Dijkstra (w≥0); BF (neg OK, V−1); Kahn/Topo', 'Undirected DFS: no forward/cross edges! 0/1 Knap ≠ Greedy!'],
    ],
    [30*mm, 72*mm, 68*mm]
)

h2('Top 12 Last-Minute GATE Python + DSA Traps')
bullets([
    '<b>1.</b> Python <b><code>a is b</code></b> checks identity, <b><code>a == b</code></b> checks value. <code>t = (1, [2])</code> lets you mutate <code>t[1]</code>, yet <code>t</code> is NOT hashable!',
    '<b>2.</b> Harmonic inner loop <code>for i=1..n: for j=1..n step i</code> is <b>Θ(n log n)</b>, NOT Θ(n<sup>2</sup>)!',
    '<b>3.</b> Geometric inner loop <code>for i=1..n *=2: for j=1..i</code> is <b>Θ(n)</b>, NOT Θ(n log n)!',
    '<b>4.</b> Changing variable <b><code>n = 2<sup>m</sup></code></b> crushes <code>T(n) = 2T(√n) + log n → Θ(log n · log log n)</code>!',
    '<b>5.</b> <b>Postfix right-associativity:</b> <code>^</code> pops strictly higher precedence (NOT equal)!',
    '<b>6.</b> <b>Circular Doubly LL</b> gives O(1) concatenation given only head pointers; Singly LL delete-rear is O(n)!',
    '<b>7.</b> Single traversal uniquely reconstructs a <b>BST</b> for Pre, Post, Level — <b>NOT Inorder!</b>',
    '<b>8.</b> Building BST from postorder of <b>{1..n}</b> takes <b>Θ(n)</b> (not O(n log n))!',
    '<b>9.</b> <b>Bottom-up BuildHeap</b> runs in <b>Θ(n)</b> — remember <code>[5,0,2,8,7,3,9] → [9,8,5,0,7,3,2]</code>!',
    '<b>10.</b> <b>QuickSort</b> (1st elem pivot) takes identical comparisons on sorted <code>[1..n]</code> and reverse <code>[n..1]</code>!',
    '<b>11.</b> <b>Directed DFS Back Edge</b> ⇔ cycle! Undirected DFS has NO forward or cross edges!',
    '<b>12.</b> <b>Negative edge breaks Dijkstra</b> even without a negative cycle — use Bellman-Ford (or Topo-relax on DAG)!',
])

callout(
    'Source Traceability &amp; Verification',
    'Deep Hinglish textbook built from GO Classes annotated PDFs (<b>notes/python/</b> 17 lectures + <b>notes/dsa/</b> 62 lectures, practice sets 33/45, WQ20 Official Key, 49 Hashing, 61 Heap, 62 PYQs) + Toppers’ Notes (AIR 75, 107, 331). All Python snippets, 3D address math, Postfix, Catalan, Max-Heap, Hashing slots, Dijkstra, 0/1 Knapsack, and LCS tables verified in Python!',
    'info'
)

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=15*mm, bottomMargin=19*mm,
    title='GATE DA Python, Data Structures & Algorithms — Deep Hinglish Textbook', author='GATE DA Study Notes'
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print('BUILT OK ->', OUT, '| bytes:', OUT.stat().st_size)
