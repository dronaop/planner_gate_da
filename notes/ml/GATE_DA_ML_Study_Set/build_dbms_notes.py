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
OUT = BASE / 'notes/dbms/GATE_DA_DBMS_Complete_Notes.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)

pdfmetrics.registerFont(TTFont('ArialU', '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
pdfmetrics.registerFont(TTFont('ArialUB', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
pdfmetrics.registerFontFamily('ArialU', normal='ArialU', bold='ArialUB', italic='ArialU', boldItalic='ArialUB')

# ── PALETTE (Matching upgraded LA/DSA/AI textbooks) ──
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
styles.add(ParagraphStyle('TitleDB', fontName='ArialUB', fontSize=22, leading=26, textColor=NAVY, spaceAfter=4))
styles.add(ParagraphStyle('SubDB', fontName='ArialU', fontSize=9.2, leading=12.8, textColor=GRAY, spaceAfter=6))
styles.add(ParagraphStyle('KickerDB', fontName='ArialUB', fontSize=7.7, leading=9.8, textColor=TEAL, spaceAfter=1.6, keepWithNext=True))
styles.add(ParagraphStyle('H1DB', fontName='ArialUB', fontSize=13.6, leading=17.0, textColor=NAVY, spaceAfter=3.8, keepWithNext=True))
styles.add(ParagraphStyle('H2DB', fontName='ArialUB', fontSize=9.6, leading=12.6, textColor=NAVY, spaceBefore=4.4, spaceAfter=1.8, keepWithNext=True))
styles.add(ParagraphStyle('BodyDB', fontName='ArialU', fontSize=8.5, leading=11.8, textColor=INK, spaceAfter=2.2))
styles.add(ParagraphStyle('BulletDB', fontName='ArialU', fontSize=8.35, leading=11.6, textColor=INK, leftIndent=10, firstLineIndent=-7, spaceAfter=1.9))
styles.add(ParagraphStyle('FormulaDB', fontName='ArialU', fontSize=8.65, leading=12.2, textColor=NAVY, backColor=PALE, borderPadding=4.2, spaceBefore=1.8, spaceAfter=3.0))
styles.add(ParagraphStyle('CellDB', fontName='ArialU', fontSize=7.7, leading=10.3, textColor=INK))
styles.add(ParagraphStyle('CellHeadDB', fontName='ArialUB', fontSize=7.7, leading=10.3, textColor=colors.white))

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

def P(s, sty='BodyDB'):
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
    story.append(Spacer(1, 4.2))
    story.append(P(k.upper(), 'KickerDB'))
    story.append(P(t, 'H1DB'))

def h2(t):
    story.append(P(t, 'H2DB'))

def formula(s):
    story.append(P(s, 'FormulaDB'))

def bullets(items):
    for it in items:
        story.append(P('• ' + it, 'BulletDB'))

def callout(title, body, kind='info'):
    palette = {
        'info': (BLUE_BG, BLUE_BD),
        'trap': (AMBER_BG, AMBER_BD),
        'ex': (GREEN_BG, GREEN_BD),
        'rule': (RED_BG, RED_BD),
    }
    bg, bd = palette[kind]
    t = Table([[P(f'<b>{title}</b><br/>{body}', 'BodyDB')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, bd),
        ('BOX', (0, 0), (-1, -1), 0.5, bd),
        ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 3.8), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.8),
    ]))
    story.append(KeepTogether([t, Spacer(1, 3.4)]))

def qbox(src_tag, qas):
    lines = [f'<b>REFRESH QUESTIONS ({src_tag}) — Padhne ke baad turant try karo!</b>']
    for i, (q, a) in enumerate(qas, 1):
        lines.append(f'<b>Q{i}.</b> {q}<br/><font color="#475569"><i>→ Ans:</i> {a}</font>')
    t = Table([[P('<br/>'.join(lines), 'CellDB')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PURP_BG),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, PURP_BD),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#8B5CF6')),
        ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 3.8), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.8),
    ]))
    story.append(KeepTogether([t, Spacer(1, 3.6)]))

def table(headers, rows, widths):
    data = [[P(h, 'CellHeadDB') for h in headers]] + [[P(c, 'CellDB') for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.4, LINE),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4.2), ('RIGHTPADDING', (0, 0), (-1, -1), 4.2),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
    ]))
    story.append(t)
    story.append(Spacer(1, 3.4))

def footer(c, doc):
    c.saveState()
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(20*mm, 15*mm, A4[0] - 20*mm, 15*mm)
    c.setFont('ArialU', 7.6)
    c.setFillColor(GRAY)
    c.drawString(20*mm, 10.5*mm, 'GATE DA 2027 • DBMS & Data Warehousing — Deep Hinglish Textbook (GO Classes + Toppers’ Notes)')
    c.drawRightString(A4[0] - 20*mm, 10.5*mm, f'Page {doc.page}')
    c.restoreState()

# ── VECTOR DIAGRAMS ──
def _arrow(d, x1, y1, x2, y2, color=NAVY, sw=1.1):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=sw))
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 4.6
    p1 = (x2 - L*math.cos(ang - 0.42), y2 - L*math.sin(ang - 0.42))
    p2 = (x2 - L*math.cos(ang + 0.42), y2 - L*math.sin(ang + 0.42))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=color, strokeColor=color))

def diag_nf_flow():
    d = Drawing(480, 66)
    d.add(String(240, 56, '30-Second Normal Form Check (For every non-trivial FD X -> Y):  Test Strongest First or Bottom-Up!', fontName='ArialUB', fontSize=7.4, fillColor=NAVY, textAnchor='middle'))
    steps = [
        (8, 'Is X a Superkey?', 'YES → BCNF OK!', GREEN_BG, GREEN_BD),
        (128, 'Is Y Prime?', 'YES → 3NF OK (not BCNF)', BLUE_BG, BLUE_BD),
        (248, 'X proper subset of CK?', 'YES → NOT 2NF!', RED_BG, RED_BD),
        (368, 'Else (transitive)', '2NF OK, NOT 3NF!', AMBER_BG, AMBER_BD),
    ]
    for i, (x, q, r, bg, bd) in enumerate(steps):
        d.add(Rect(x, 12, 104, 36, rx=4, ry=4, fillColor=bg, strokeColor=bd, strokeWidth=0.9))
        d.add(String(x+52, 34, q, fontName='ArialUB', fontSize=6.9, fillColor=NAVY, textAnchor='middle'))
        d.add(String(x+52, 20, r, fontName='ArialU', fontSize=6.3, fillColor=INK, textAnchor='middle'))
        if i < 3:
            _arrow(d, x+104, 30, x+126, 30, GRAY, 1.0)
            d.add(String(x+115, 34, 'NO', fontName='ArialUB', fontSize=6.0, fillColor=GRAY, textAnchor='middle'))
    d.add(String(240, 2, 'Overall highest NF of R = MINIMUM NF satisfied across ALL FDs in F!', fontName='ArialU', fontSize=6.8, fillColor=RED_BD, textAnchor='middle'))
    return d

def diag_sql_pipeline():
    d = Drawing(480, 56)
    d.add(String(240, 46, 'SQL Conceptual Evaluation Order  (Why WHERE cannot use SELECT aliases or Aggregates!)', fontName='ArialUB', fontSize=7.5, fillColor=NAVY, textAnchor='middle'))
    stages = ['FROM / JOIN', 'WHERE', 'GROUP BY', 'HAVING', 'SELECT', 'DISTINCT', 'ORDER BY']
    bgs = [PALE, AMBER_BG, BLUE_BG, AMBER_BG, GREEN_BG, PALE, BLUE_BG]
    for i, (lb, bg) in enumerate(zip(stages, bgs)):
        x = 6 + i*67.5
        d.add(Rect(x, 14, 60, 23, rx=3, ry=3, fillColor=bg, strokeColor=TEAL, strokeWidth=0.8))
        d.add(String(x+30, 23, lb, fontName='ArialUB', fontSize=6.2, fillColor=NAVY, textAnchor='middle'))
        if i < 6:
            _arrow(d, x+60, 25.5, x+67.0, 25.5, NAVY, 0.9)
    d.add(String(240, 3, 'WHERE filters rows BEFORE groups;  HAVING filters groups AFTER GROUP BY;  ORDER BY runs LAST (can use aliases!).', fontName='ArialU', fontSize=6.4, fillColor=GRAY, textAnchor='middle'))
    return d

def diag_btree_vs_bplus():
    d = Drawing(480, 74)
    d.add(String(240, 64, 'B-Tree vs B+ Tree Internal Node Layout  (Why B+ Tree has LARGER order p and SHALLOWER height!)', fontName='ArialUB', fontSize=7.5, fillColor=NAVY, textAnchor='middle'))
    # B-Tree internal
    d.add(String(120, 50, 'B-Tree Internal Node  (carries P_r!)', fontName='ArialUB', fontSize=6.8, fillColor=RED_BD, textAnchor='middle'))
    cells_b = ['P', 'K1 | Pr1', 'P', 'K2 | Pr2', 'P']
    for i, lb in enumerate(cells_b):
        w = 24 if lb=='P' else 58
        x = 30 + (0 if i==0 else 24 if i==1 else 82 if i==2 else 106 if i==3 else 164)
        d.add(Rect(x, 24, w, 20, fillColor=RED_BG if 'Pr' in lb else PALE, strokeColor=NAVY, strokeWidth=0.8))
        d.add(String(x+w/2, 31.5, lb, fontName='ArialU', fontSize=6.1, fillColor=NAVY, textAnchor='middle'))
    d.add(String(120, 12, 'p·P + (p-1)·(K + Pr) <= B   (smaller p!)', fontName='ArialU', fontSize=6.3, fillColor=GRAY, textAnchor='middle'))
    # B+ Tree internal
    d.add(String(360, 50, 'B+ Tree Internal Node  (NO Pr!)', fontName='ArialUB', fontSize=6.8, fillColor=GREEN_BD, textAnchor='middle'))
    cells_bp = ['P', 'K1', 'P', 'K2', 'P', 'K3', 'P']
    bx = 266
    for lb in cells_bp:
        w = 20 if lb=='P' else 36
        d.add(Rect(bx, 24, w, 20, fillColor=GREEN_BG if 'K' in lb else PALE, strokeColor=NAVY, strokeWidth=0.8))
        d.add(String(bx+w/2, 31.5, lb, fontName='ArialU', fontSize=6.1, fillColor=NAVY, textAnchor='middle'))
        bx += w
    d.add(String(360, 12, 'p·P + (p-1)·K <= B   (bigger fan-out!)', fontName='ArialU', fontSize=6.3, fillColor=GREEN_BD, textAnchor='middle'))
    d.add(String(240, 2, 'B+ Leaves hold ALL keys + data ptrs and link horizontally for O(log n + m) fast range scans!', fontName='ArialU', fontSize=6.4, fillColor=GRAY, textAnchor='middle'))
    return d

def diag_star_snowflake():
    d = Drawing(480, 74)
    d.add(String(240, 64, 'Data Warehouse Schemas:  Star Schema (Denormalized, Fast)  vs  Snowflake (Normalized Dimensions)', fontName='ArialUB', fontSize=7.4, fillColor=NAVY, textAnchor='middle'))
    # Star (left)
    d.add(Rect(92, 24, 56, 22, rx=3, ry=3, fillColor=AMBER_BG, strokeColor=AMBER_BD, strokeWidth=0.9))
    d.add(String(120, 32.5, 'FACT TABLE', fontName='ArialUB', fontSize=6.4, fillColor=NAVY, textAnchor='middle'))
    for (x, y, lb) in [(22,40,'Dim Time'),(22,10,'Dim Store'),(164,40,'Dim Item'),(164,10,'Dim Cust')]:
        d.add(Rect(x, y, 50, 16, rx=3, ry=3, fillColor=BLUE_BG, strokeColor=BLUE_BD, strokeWidth=0.8))
        d.add(String(x+25, y+5.5, lb, fontName='ArialU', fontSize=6.0, fillColor=NAVY, textAnchor='middle'))
        d.add(Line(92 if x<100 else 148, 35, x+50 if x<100 else x, y+8, strokeColor=GRAY, strokeWidth=0.8))
    d.add(String(120, 1, 'Star: Fewer JOINs, faster OLAP queries!', fontName='ArialU', fontSize=6.2, fillColor=GREEN_BD, textAnchor='middle'))
    # Snowflake (right)
    d.add(Rect(322, 24, 52, 22, rx=3, ry=3, fillColor=AMBER_BG, strokeColor=AMBER_BD, strokeWidth=0.9))
    d.add(String(348, 32.5, 'FACT', fontName='ArialUB', fontSize=6.4, fillColor=NAVY, textAnchor='middle'))
    d.add(Rect(262, 28, 42, 16, rx=3, ry=3, fillColor=BLUE_BG, strokeColor=BLUE_BD, strokeWidth=0.8))
    d.add(String(283, 33.5, 'Item', fontName='ArialU', fontSize=6.0, fillColor=NAVY, textAnchor='middle'))
    d.add(Rect(218, 42, 34, 14, rx=3, ry=3, fillColor=PALE, strokeColor=GRAY, strokeWidth=0.7))
    d.add(String(235, 46.8, 'Brand', fontName='ArialU', fontSize=5.5, fillColor=NAVY, textAnchor='middle'))
    d.add(Rect(218, 12, 34, 14, rx=3, ry=3, fillColor=PALE, strokeColor=GRAY, strokeWidth=0.7))
    d.add(String(235, 16.8, 'Categ', fontName='ArialU', fontSize=5.5, fillColor=NAVY, textAnchor='middle'))
    d.add(Line(304,36,322,36,strokeColor=GRAY)); d.add(Line(252,49,262,38,strokeColor=GRAY)); d.add(Line(252,19,262,34,strokeColor=GRAY))
    d.add(Rect(392, 28, 40, 16, rx=3, ry=3, fillColor=BLUE_BG, strokeColor=BLUE_BD, strokeWidth=0.8))
    d.add(String(412, 33.5, 'Store', fontName='ArialU', fontSize=6.0, fillColor=NAVY, textAnchor='middle'))
    d.add(Rect(442, 28, 32, 16, rx=3, ry=3, fillColor=PALE, strokeColor=GRAY, strokeWidth=0.7))
    d.add(String(458, 33.5, 'City', fontName='ArialU', fontSize=5.8, fillColor=NAVY, textAnchor='middle'))
    d.add(Line(374,36,392,36,strokeColor=GRAY)); d.add(Line(432,36,442,36,strokeColor=GRAY))
    d.add(String(362, 1, 'Snowflake: Less redundancy, more JOINs!', fontName='ArialU', fontSize=6.2, fillColor=TEAL, textAnchor='middle'))
    return d

# ══════════════════════════════════════════════════════════════
# PAGE 1: COVER & ROADMAP
# ══════════════════════════════════════════════════════════════
story.append(Spacer(1, 4))
story.append(P('GATE DA 2027 • DEEP HINGLISH TEXTBOOK EDITION', 'KickerDB'))
story.append(P('DBMS &amp; Data Warehousing: Complete Textbook', 'TitleDB'))
story.append(P('Focused, deep, ground-zero Hinglish notes: <i>Basic baat → Logic / Why → Trap → Python-verified Worked Numerical → Golden Rule → Annotated-Notes Refresh Questions</i>. Built from GO Classes <b>notes/dbms_compact/</b> (20 PDFs) + Toppers’ Notes (AIR 6, AIR 107).', 'SubDB'))

callout(
    'NOTE  |  Full Textbook Upgrade — Kya Naya Hai?',
    'Pehle DBMS sirf 7-page summary tha! Ab yeh <b>11 deep chapters + 1-page rapid-revision cheat-sheet + 4 custom vector diagrams</b> hain: '
    'ER→Relational min-table rules, FD equivalence &amp; <b>Minimal Cover worked</b>, NF 30-second flowchart, <b>Chase Test (3+ tables!)</b>, '
    'full RA operators + Division worked, <b>SQL pipeline diagram + NOT IN NULL trap + correlated EXISTS/NOT EXISTS</b>, '
    '<b>Primary/Clustering/Secondary/Multilevel Indexing math (verified!)</b>, B-Tree vs B+ Tree node diagram &amp; split rules, '
    '<b>Star vs Snowflake diagram + OLAP ops + Data Preprocessing</b>, plus Transactions/ACID safety net &amp; <b>ALL 7 annotated-notes Refresh Question boxes!</b>',
    'info'
)

table(
    ['Ch', 'Topic &amp; Core Depth', 'Ch', 'Topic &amp; Core Depth'],
    [
        ['01', 'Relational Model, Keys, FKs &amp; NULL Traps', '07', 'SQL Pipeline, 3VL NULL &amp; Correlated Subs'],
        ['02', 'ER Diagram → Relational Mapping Rules', '08', 'File Org, Disk Time &amp; Multilevel Indexing'],
        ['03', 'FDs, L/R/B/N CKs &amp; Minimal Cover', '09', 'B-Trees vs B+ Trees, Splits &amp; Heights'],
        ['04', '1NF/2NF/3NF/BCNF Flowchart &amp; Proof', '10', 'Data Warehousing, OLAP &amp; Preprocessing'],
        ['05', 'Lossless (Chase!) &amp; BCNF vs 3NF Synth', '11', 'Transactions, ACID &amp; Serializability'],
        ['06', 'Relational Algebra: Joins &amp; Division', '12', '1-Page Cheat-Sheet &amp; Top 12 DBMS Traps'],
    ],
    [10*mm, 75*mm, 10*mm, 75*mm]
)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# CH 01: RELATIONAL MODEL, KEYS & INTEGRITY
# ══════════════════════════════════════════════════════════════
head('01 | Relational Model  •  [01 Relational Model PDF]', 'Schema vs Instance, Keys, Superkey Counting &amp; NULL / FK Traps')
bullets([
    '<b>Degree vs Cardinality:</b> Degree = # columns (attributes); Cardinality = # rows (tuples) at current time. Max instance size = ∏ |D<sub>i</sub>|; total possible instances = <b>2<sup>∏ |D<sub>i</sub>|</sup></b>. Pure relation = <b>set</b> (no duplicate tuples!).',
    '<b>Key Hierarchy:</b> <b>Superkey (SK)</b> uniquely identifies tuples (ALL attributes together = always a SK!). <b>Candidate Key (CK)</b> = <i>minimal</i> SK (no proper subset is a SK!). <b>Primary Key (PK)</b> = 1 chosen CK. Max CKs on n attributes = <b>C(n, ⌊n/2⌋)</b> (Sperner’s theorem; n=5 → 10!).',
    '<b>NULL Value Trap:</b> <b>SK and CK CAN contain NULLs</b> (uniquely identify non-null rows). <b>PK CANNOT contain NULLs</b> (Entity Integrity: composite PK ke <i>kisi bhi</i> column mein NULL illegal!).',
    '<b>Foreign Key (FK) &amp; Referential Actions:</b> FK can hold NULLs, can reference <i>any</i> CK (not only PK!), and can self-reference (<code>Emp.mgr_id → Emp.emp_id</code>). On parent DELETE/UPDATE: <b>CASCADE</b> (delete children), <b>SET NULL</b> (child FK → NULL), <b>RESTRICT / NO ACTION</b> (block delete!).'
])
qbox('DBMS Compact • 01 Relational Model (p.180–191)', [
    ('<b>[GATE CSE 2017 S2 Q19]</b> Mutual FK: T1.Q→T2.R (<b>ON DELETE CASCADE</b>), T2.S→T1.P (<b>ON DELETE SET NULL</b>). Deleting (3,8) from T1 deletes how many <i>additional</i> tuples from T1?',
     '<b>0!</b> Deleting (3,8) from T1 triggers SET NULL on T2(8,3) → (8,NULL); no cascade back to T1!'),
    ('<b>[UGC NET June 2019 Q39]</b> Self-ref FK Manager_id→Employee_id with <b>ON DELETE CASCADE</b>. Deleting tuple (20, 40) cascades to?',
     'Row (35, 20) deleted, which transitively deletes (30, 35) ⇒ <b>(35, 20) &amp; (30, 35) (Option B)!</b>'),
])

# ══════════════════════════════════════════════════════════════
# CH 02: ER DIAGRAM TO RELATIONAL MAPPING
# ══════════════════════════════════════════════════════════════
head('02 | Database Design  •  [ER → Relational Mapping]', 'Minimum Number of Tables Rules (Every Classic GATE Trap!)')
table(
    ['ER Construct', 'How to Map to Tables', 'Min Tables Needed'],
    [
        ['Strong Entity E', 'Own table w/ PK = E’s key + simple attrs', '<b>1 table</b>'],
        ['<b>Weak Entity W</b> (owner E)', 'Own table w/ <b>PK = (Owner PK + W’s partial key)</b> + FK to E', '<b>1 table</b> (total participation!)'],
        ['<b>1 : 1 Relationship</b>', 'Merge into <b>total-participation side</b> (or either if both partial) — avoid NULLs!', '<b>2 tables</b> (or <b>1</b> if BOTH total!)'],
        ['<b>1 : N Relationship</b>', 'Add PK of 1-side as <b>FK on N-side</b>! (If N-side total → zero NULLs!)', '<b>2 tables</b> (no junction table!)'],
        ['<b>M : N Relationship</b>', 'Separate junction table w/ <b>PK = (PK<sub>1</sub>, PK<sub>2</sub>)</b> + rel attrs', '<b>3 tables</b> (ALWAYS extra table!)'],
        ['Composite Attribute', 'Flatten into its simple sub-attributes (e.g. street, city, pin)', '<b>0 extra</b>'],
        ['<b>Multivalued Attribute</b>', 'Separate table: <b>(Entity PK, Multivalued Attr)</b> as composite PK!', '<b>+1 extra table</b> per attr!'],
    ],
    [40*mm, 90*mm, 40*mm]
)

# ══════════════════════════════════════════════════════════════
# CH 03: FDs, CLOSURES, CKs & MINIMAL COVER
# ══════════════════════════════════════════════════════════════
head('03 | Functional Dependencies  •  [02 FD PDF]', 'Armstrong Axioms, L/R/B/N CK Finder, Equivalence &amp; Minimal Cover')
bullets([
    '<b>Armstrong Axioms (Sound &amp; Complete):</b> (1) Reflexivity: Y⊆X ⇒ X→Y. (2) Augmentation: X→Y ⇒ XZ→YZ. (3) Transitivity: X→Y, Y→Z ⇒ X→Z. Derived: Union, Decomposition, Pseudo-transitivity (X→Y, YW→Z ⇒ XW→Z).',
    '<b>Finding ALL Candidate Keys (L / R / B / N Method):</b> Classify every attr: <b>L</b> (only LHS), <b>R</b> (only RHS), <b>B</b> (both), <b>N</b> (neither). Rule: <b>L ∪ N MUST be in every CK!</b> Compute (L∪N)<sup>+</sup>; if it covers R, it’s the <b>UNIQUE CK</b>! Else add subsets of B (size 1, 2…) &amp; prune supersets.',
    '<b>FD Equivalence (F ≡ G):</b> F covers G iff for every X→Y ∈ G, <b>Y ⊆ X<sup>+</sup><sub>F</sub></b>. Equivalence: <b>F covers G AND G covers F</b>!',
    '<b>Minimal (Canonical) Cover F<sub>c</sub> — 3 Strict Steps:</b> (1) Split RHS to singletons (<code>X → A</code>). (2) <b>Drop extraneous LHS attrs:</b> in <code>XB → A</code>, if <code>A ∈ X<sup>+</sup></code>, drop <code>B</code>! (3) <b>Drop redundant FDs:</b> compute <code>X<sup>+</sup></code> <i>without</i> <code>X → A</code>; if <code>A ∈ X<sup>+</sup></code>, drop it! <i>(Note: Minimal cover may NOT be unique — depends on FD order!)</i>'
])
callout(
    '✓ Worked Minimal Cover Example',
    'F = {<b>A → BC, B → C, A → B, AB → C</b>}.<br/>'
    '• Step 1 (singleton RHS): <code>A→B, A→C, B→C, AB→C</code>.<br/>'
    '• Step 2 (extraneous LHS): In <code>AB→C</code>, check A<sup>+</sup> (gives B,C ⇒ C ∈ A<sup>+</sup>!) → drop B ⇒ becomes <code>A→C</code> (dup!).<br/>'
    '• Step 3 (redundant FD): Without <code>A→C</code>, A→B &amp; B→C still give C ∈ A<sup>+</sup> ⇒ drop <code>A→C</code>! Final F<sub>c</sub> = <b>{A → B, B → C}</b>!',
    'ex'
)
qbox('DBMS Compact • 02 FD &amp; PYQs (p.280–291)', [
    ('<b>[02 FD p.281–286]</b> Relation R(A,B,C,D,E,F,G,H) has CKs = {AB, BC, CD}. How many total <b>superkeys</b> exist?',
     'Inclusion-Exclusion: (2<sup>6</sup>+2<sup>6</sup>+2<sup>6</sup>) − (2<sup>5</sup>+2<sup>4</sup>+2<sup>5</sup>) + 2<sup>4</sup> = 192 − 80 + 16 = <b>128</b>!'),
    ('<b>[GATE CSE 2005 Q17]</b> Cycle F = {W→X, X→Y, Y→Z, Z→W}. Are {W}, {X}, {Y}, {Z} all Candidate Keys?',
     '<b>YES!</b> Har single attribute ka closure poora {W, X, Y, Z} de deta hai — 4 simple CKs (hence BCNF)!'),
])

# ══════════════════════════════════════════════════════════════
# CH 04: NORMAL FORMS (1NF, 2NF, 3NF, BCNF)
# ══════════════════════════════════════════════════════════════
head('04 | Normalization  •  [03 Normal Forms PDF]', '1NF, 2NF, 3NF, BCNF — Exact Violation Logic &amp; 30-Second Flowchart')
story.append(diag_nf_flow())
story.append(Spacer(1, 2))
bullets([
    '<b>Golden Definitions:</b> <b>Prime attr</b> = belongs to ≥ 1 CK. <b>Non-prime</b> = not in any CK. <b>1NF:</b> atomic values only (no multi-valued/composite cells). <b>2NF:</b> NO partial dep (proper subset of CK → non-prime). <i>(If ALL CKs are single-attr ⇒ auto 2NF!)</i>',
    '<b>3NF vs BCNF Subtlety:</b> <b>3NF</b> allows <code>X → Y</code> if X is SK <b>OR Y is prime</b> (so Non-prime → Non-prime violates 3NF, NOT 2NF!). <b>BCNF</b> requires <b>X MUST be a superkey</b> for every non-trivial FD (even Prime → Prime fails if X not SK!).',
    '<b>3NF-not-BCNF Theorem:</b> If R is in 3NF and has ONLY 1 CK (or all CKs are simple), R is <b>guaranteed BCNF!</b> To be 3NF-not-BCNF, R must have ≥ 2 overlapping composite CKs — <i>converse FALSE!</i> (E.g. R(A,B,C), AB→C, AC→B has overlapping CKs, yet IS BCNF!)'
])
qbox('DBMS Compact • 03 Normal Forms (p.182–193)', [
    ('<b>[GATE CSE 1995 Q26]</b> R(A, B, C) with F = {AB → C, C → A}. Find all Candidate Keys and highest Normal Form!',
     'CKs = <b>{AB, BC}</b> (all attrs prime ⇒ auto 3NF!). Check C→A: C not SK ⇒ <b>3NF, NOT BCNF!</b>'),
    ('<b>[03 NF p.184–186]</b> (a) 3NF + only 1 CK ⇒ BCNF? (b) 2 overlapping composite CKs ⇒ NOT BCNF?',
     '(a) <b>TRUE (Option A)!</b> (b) <b>FALSE!</b> (Counterexample: AB→C, AC→B on R(A,B,C)!)'),
])

# ══════════════════════════════════════════════════════════════
# CH 05: LOSSLESS JOIN, CHASE TEST & DECOMPOSITION
# ══════════════════════════════════════════════════════════════
head('05 | Decomposition  •  [04 Decomposition PDF]', 'Lossless Join (2-Table + Chase Test!), Dependency Preservation, BCNF vs 3NF')
bullets([
    '<b>2-Table Lossless Test (R → R<sub>1</sub>, R<sub>2</sub>):</b> Lossless <b>iff</b> <code>(R<sub>1</sub> ∩ R<sub>2</sub>) → R<sub>1</sub></code> OR <code>(R<sub>1</sub> ∩ R<sub>2</sub>) → R<sub>2</sub></code> (common attrs = superkey of at least 1 sub-relation!).',
    '<b>Chase Test (3+ Tables — Tableau Method!):</b> Make a matrix (rows = R<sub>i</sub>, cols = attrs). Put <b>a<sub>j</sub></b> if attr j ∈ R<sub>i</sub>, else <b>b<sub>ij</sub></b>. Repeatedly apply each FD X→Y: if two rows agree on ALL cols of X, equate their Y values (always prefer <b>a<sub>j</sub></b> over b!). <b>Lossless iff some row becomes ALL a’s (a<sub>1</sub>, a<sub>2</sub>, …, a<sub>n</sub>)!</b>',
    '<b>Dependency Preservation Check:</b> Decomp preserves F iff <code>(F<sub>1</sub> ∪ F<sub>2</sub> ∪ …)<sup>+</sup> = F<sup>+</sup></code>. Shortcut: for each FD <code>X→Y ∈ F</code>, run loop <code>result=X; repeat for each R<sub>i</sub>: result = result ∪ ((result∩R<sub>i</sub>)<sup>+</sup> ∩ R<sub>i</sub>)</code>; preserved iff <code>Y ⊆ result</code>!',
    '<b>BCNF Decomp vs 3NF Synthesis:</b> <b>BCNF:</b> split on violating X→Y into <code>R<sub>1</sub>=X<sup>+</sup></code> (or XY) &amp; <code>R<sub>2</sub>=R−(R<sub>1</sub>−X)</code> → <b>ALWAYS lossless</b>, may LOSE FDs! <b>3NF Synthesis:</b> group minimal cover F<sub>c</sub> by LHS (+ add 1 table w/ CK if missing!) → <b>ALWAYS lossless + dep-preserving + 3NF!</b>'
])
qbox('DBMS Compact • 04 Decomposition (p.180–191)', [
    ('<b>[NIELIT 2018-63 / GATE]</b> R(A,B,C) split into R<sub>1</sub>(A,B) and R<sub>2</sub>(B,C) with F = {A→B, B→C}. Lossless? Dependency-preserving?',
     'R<sub>1</sub>∩R<sub>2</sub> = {B}; B<sup>+</sup>={B,C}=R<sub>2</sub> ⇒ <b>Lossless!</b> A→B ∈ R<sub>1</sub>, B→C ∈ R<sub>2</sub> ⇒ <b>Dep-preserving too!</b>'),
    ('<b>[Guarantee Trap]</b> Kaunsa decomposition algorithm <b>ALWAYS lossless + dependency-preserving</b> hai: BCNF decomp ya 3NF Synthesis?',
     '<b>3NF Synthesis!</b> BCNF decomposition lossless guaranteed hai, par <b>dependency preservation lose</b> kar sakta hai!'),
])

# ══════════════════════════════════════════════════════════════
# CH 06: RELATIONAL ALGEBRA (ALL OPERATORS & DIVISION)
# ══════════════════════════════════════════════════════════════
head('06 | Query Languages  •  [05–06 Relational Algebra PDFs]', 'RA Operators, Joins &amp; Division (∀ / “Every”) Worked Example')
table(
    ['Operator', 'Symbol / Def', 'Key Exam Subtlety'],
    [
        ['Select / Project', 'σ<sub>cond</sub>(R)  /  π<sub>cols</sub>(R)', 'π removes <b>duplicate rows</b> automatically (pure set!).'],
        ['Union / Diff / Inter', 'R ∪ S, R − S, R ∩ S', 'Must be <b>union-compatible</b> (same arity &amp; matching domains!).'],
        ['Cross / Theta / Equi', 'R × S, R ⋈<sub>θ</sub> S', 'Card(R×S) = |R|·|S|; Deg(R×S) = deg(R)+deg(S).'],
        ['Natural Join', 'R ⋈ S', 'Equi-join on ALL common attrs; keeps only <b>1 copy</b> of common attrs!'],
        ['Outer Joins', 'LOJ (L), ROJ (R), FOJ (Full)', 'Preserves unmatched (dangling) rows, padding missing cols w/ <b>NULL</b>!'],
        ['<b>Division</b>', '<b>R(A, B) ÷ S(B)</b>', '<code>π<sub>A</sub>(R) − π<sub>A</sub>((π<sub>A</sub>(R) × S) − R)</code> — finds A linked to <b>ALL B ∈ S!</b>'],
    ],
    [34*mm, 44*mm, 92*mm]
)
callout(
    '✓ Worked Division Intuition (Sailors Enrolled in ALL CS Courses!)',
    'R(sid, cid) = {(s1,c1), (s1,c2), (s2,c1)}, S(cid) = {(c1), (c2)}. Find students taking <b>EVERY</b> course in S!<br/>'
    '1. All pairs needed: <code>π<sub>sid</sub>(R) × S</code> = {(s1,c1), (s1,c2), (s2,c1), <b>(s2,c2)</b>}.<br/>'
    '2. Missing pairs: <code>(π<sub>sid</sub>(R)×S) − R</code> = {<b>(s2,c2)</b>} ⇒ bad students <code>π<sub>sid</sub>(...)</code> = {<b>s2</b>}.<br/>'
    '3. Subtract bad from all: {s1, s2} − {s2} = <b>{s1}!</b> (SQL equivalent: <b>double <code>NOT EXISTS</code>!</b>)',
    'ex'
)

# ══════════════════════════════════════════════════════════════
# CH 07: SQL DEEP DIVE (PIPELINE, 3VL, SUBQUERIES, EXISTS)
# ══════════════════════════════════════════════════════════════
head('07 | SQL Deep Dive  •  [07–09 SQL Summary PDFs]', 'Evaluation Pipeline, Multiset Ops, 3-Valued NULL Logic &amp; Correlated Subqueries')
story.append(diag_sql_pipeline())
story.append(Spacer(1, 2))
bullets([
    '<b>Set vs Bag SQL Ops:</b> <b>UNION, EXCEPT, INTERSECT</b> remove duplicates! <b>UNION ALL, EXCEPT ALL, INTERSECT ALL</b> keep frequencies: <code>m+n</code>, <code>max(0, m−n)</code>, <code>min(m, n)</code>.',
    '<b>NULL 3-Valued Logic (TRUE / FALSE / UNKNOWN):</b> Any comparison (<code>=</code>, <code>≠</code>, <code>&lt;</code>) or arithmetic with NULL gives <b>UNKNOWN</b>! Use <b><code>IS NULL</code></b>! <code>NOT(UNKNOWN) = UNKNOWN</code>; <code>TRUE OR UNKNOWN = TRUE</code>; <code>FALSE AND UNKNOWN = FALSE</code>! <b>WHERE drops UNKNOWN rows!</b>',
    '<b>Aggregate Traps:</b> <b><code>COUNT(*)</code> counts ALL rows (incl. NULLs!)</b>; <code>COUNT(col), SUM, AVG, MIN, MAX</code> <b>skip NULLs!</b> Empty set: <code>COUNT(*) = 0</code>, while <code>SUM/AVG/MIN/MAX = NULL</code>!',
    '<b>Correlated Subquery, <code>EXISTS</code> &amp; <code>NOT IN</code> NULL Trap:</b> Correlated subquery re-runs once <b>per outer row</b>. <code>EXISTS</code> returns TRUE if subquery yields ≥ 1 row (handles NULL safely!). <b>FATAL TRAP:</b> <code>x NOT IN (1, 2, NULL)</code> expands to <code>x≠1 AND x≠2 AND x≠NULL</code> → <b>ALWAYS UNKNOWN → returns 0 rows!</b> (Fix: use <b><code>NOT EXISTS</code></b>!)'
])
qbox('DBMS Compact • 09 SQL Summary (p.152–163)', [
    ('<b>[09 SQL p.160–161 — Clicker Outer Join]</b> R(A,B) = {(1,2), (3,4), (5,6)}, S(B,C,D) = {(2,4,6), (4,6,8), (4,7,9)}. In <i>R FULL OUTER JOIN S ON (R.A &gt; S.B AND R.B = S.C)</i>, find dangling tuples &amp; total rows!',
     'Matched (2): (3,4)–(2,4,6) &amp; (5,6)–(4,6,8). Dangling (2): <b>(1,2) of R (Option A)</b> &amp; <b>(4,7,9) of S</b> ⇒ <b>4 tuples total!</b>'),
    ('<b>[Bag Semantics &amp; NULL Trap]</b> (a) Bag natural join: tuple appears <b>2×</b> in R and <b>1×</b> in S → copies? (b) 5 rows where 2 have NULL in col: COUNT(*) vs COUNT(col)?',
     '(a) 2 × 1 = <b>2 copies</b>! (b) COUNT(*) = <b>5</b>, COUNT(col) = <b>3</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 08: FILE ORG, DISK TIME & INDEXING MATH
# ══════════════════════════════════════════════════════════════
head('08 | Storage &amp; Indexing  •  [10–14 Indexing PDFs]', 'Spanned/Unspanned, Disk Access Time &amp; Primary/Clustering/Secondary/Multilevel')
bullets([
    '<b>Blocking Factor (bfr):</b> Unspanned (fixed R ≤ B): <b>bfr = ⌊B / R⌋</b>, blocks = ⌈r / bfr⌉. Spanned (var len / R &gt; B): blocks = ⌈r · R / B⌉ (or ⌈r / avg_bfr⌉).',
    '<b>Disk Access Time:</b> <b>Avg Seek + Avg Rotational Latency (½ × rot_time) + Transfer Time</b>. (Bitmap free-space = <b>n bits</b> for n disk blocks; free-list 1 KB block w/ 4 B ptrs holds 255 free addrs + 1 next ptr.)'
])
table(
    ['Index Type', 'File Ordered On', 'Dense / Sparse?', '# Entries (r recs, B blks)', 'Key Rule'],
    [
        ['<b>Primary</b>', 'Key field', '<b>Sparse</b>', '<b>B</b> (1 per data block!)', '1st record (anchor) of each block.'],
        ['<b>Clustering</b>', 'Non-key field', '<b>Sparse</b>', '# distinct field values', '1 entry per distinct value!'],
        ['<b>Secondary (Key)</b>', 'Any (unordered)', '<b>Dense</b>', '<b>r</b> (1 per record!)', 'Must be dense (file unordered!).'],
        ['<b>Secondary (Non-key)</b>', 'Any (unordered)', '<b>Dense</b>', 'r (or 1 level indirection)', 'Slowest — random I/O per hit!'],
    ],
    [34*mm, 30*mm, 24*mm, 36*mm, 46*mm]
)
callout(
    '✓ Worked Multilevel Index Numerical (Python Verified!)',
    '<b>r = 30,000</b> records, <b>R = 100 B</b>, <b>B = 1024 B</b> (unspanned), key <b>V = 9 B</b>, block ptr <b>P<sub>b</sub> = 6 B</b>.<br/>'
    '• Data: bfr = ⌊1024/100⌋ = <b>10</b> ⇒ B<sub>data</sub> = ⌈30000/10⌉ = <b>3000 blocks</b> (binary search ≈ ⌈log<sub>2</sub> 3000⌉ = <b>12</b> accesses!).<br/>'
    '• Index bfr: ⌊1024 / (9+6)⌋ = <b>68 entries/block</b>.<br/>'
    '• <b>Primary Sparse Multilevel:</b> L1 = ⌈3000/68⌉ = <b>45</b>; L2 = ⌈45/68⌉ = <b>1</b> (root!) ⇒ <b>2 + 1 = 3 accesses!</b><br/>'
    '• <b>Secondary Dense Multilevel:</b> L1 = ⌈30000/68⌉ = <b>442</b>; L2 = ⌈442/68⌉ = <b>7</b>; L3 = ⌈7/68⌉ = <b>1</b> ⇒ <b>3 + 1 = 4 accesses!</b>',
    'ex'
)
qbox('DBMS Compact • 10 File Organization (p.90–101)', [
    ('<b>[10 File Org p.90–96]</b> File has <b>9999</b> fixed records (<b>R = 240 B</b>), block size <b>B = 1024 B</b>. Blocks for (a) <b>Unspanned</b>, (b) <b>Spanned</b>?',
     '(a) Unspanned: bfr = ⌊1024/240⌋ = 4 ⇒ ⌈9999/4⌉ = <b>2500</b>! (b) Spanned: ⌈9999×240/1024⌉ = <b>2344</b>!'),
    ('<b>[10 File Org p.97–98]</b> Variable-length spanned records: r = <b>2750</b>, avg bfr = <b>4.5</b>. Min blocks required?',
     '⌈2750 / 4.5⌉ = ⌈611.11⌉ = <b>612 (Option C)!</b>'),
])

# ══════════════════════════════════════════════════════════════
# CH 09: B-TREES & B+ TREES
# ══════════════════════════════════════════════════════════════
head('09 | Tree Indexes  •  [15–20 B-Tree &amp; B+ Tree PDFs]', 'B-Tree vs B+ Tree, Order p, Splits, Height Bounds &amp; Search TC')
story.append(diag_btree_vs_bplus())
story.append(Spacer(1, 2))
bullets([
    '<b>Min/Max Occupancy (order p, t = ⌈p/2⌉):</b> Max children = p, max keys = p−1. Non-root internal min children = <b>t</b> (min keys = <b>t−1</b>). Root min children = <b>2</b> (min keys = 1). Leaf-to-Internal identity: <b># Leaves = (# Non-leaf keys) + 1!</b>',
    '<b>Height Bounds (edges h, n keys, Python verified!):</b> Max keys = <b>p<sup>h+1</sup> − 1</b> ⇒ <b>h<sub>min</sub> = ⌈log<sub>p</sub>(n+1) − 1⌉</b>. Min keys = <b>1 + 2(t<sup>h</sup> − 1)</b> ⇒ <b>h<sub>max</sub> = ⌊log<sub>t</sub>((n+1)/2)⌋</b>! <i>Check n=1000, p=5 (t=3):</i> <b>h ∈ [4, 5]</b> (max@h=4 is 3124, min@h=5 is 485!).',
    '<b>Search TC Independence Trap:</b> Height = O(log<sub>p/2</sub> n), binary search inside node = O(log<sub>2</sub>(p/2)) ⇒ product = <b>O(log<sub>2</sub> n)</b> (independent of p!).',
    '<b>Insert &amp; Split Difference (B vs B+!):</b> Overflow (p keys in node): split into two halves. <b>B-Tree:</b> middle key <b>MOVES UP</b> (removed from child). <b>B+ Tree Leaf Split:</b> middle key is <b>COPIED UP</b> into parent (kept in right leaf so ALL keys stay in leaves!); internal split moves up!'
])
qbox('DBMS Compact • 17 B+ Tree Order PYQs (p.62–73)', [
    ('<b>[17 Ex 6 p.62–65]</b> B+ tree: <b>V=9 B, B=512 B, P<sub>r</sub>=7 B, P=6 B</b>. Find max internal order p and leaf order p<sub>leaf</sub>!',
     'Internal: 6p + 9(p−1) ≤ 512 ⇒ 15p ≤ 521 ⇒ <b>p = 34</b>. Leaf: L(7+9) + 6 ≤ 512 ⇒ 16L ≤ 506 ⇒ <b>p<sub>leaf</sub> = 31</b>!'),
    ('<b>[17 HW Q2 p.66–67 &amp; Stanford P4]</b> (a) V=16, P<sub>r</sub>=6, P=8, B=1024 → find M, L! (b) Symbolic leaf max keys n<sub>l</sub>?',
     '(a) Internal: 8M+16(M−1) ≤ 1024 ⇒ <b>M = 43</b>; Leaf: L(22)+8 ≤ 1024 ⇒ <b>L = 46</b>! (b) <b>n<sub>l</sub> = ⌊(B − P<sub>b</sub>)/(V + P<sub>r</sub>)⌋</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 10: DATA WAREHOUSING, OLAP & PREPROCESSING
# ══════════════════════════════════════════════════════════════
head('10 | Data Warehousing  •  [OLTP vs OLAP, Schemas &amp; Preprocessing]', 'Star vs Snowflake, 5 OLAP Operations &amp; Feature Scaling / Outliers')
story.append(diag_star_snowflake())
story.append(Spacer(1, 2))
table(
    ['Dimension', 'OLTP (Operational DB)', 'OLAP (Data Warehouse)'],
    [
        ['Purpose / Queries', 'Short daily read/write txns (insert/update)', 'Complex read-heavy analytics &amp; aggregations'],
        ['Schema / Data', '<b>Normalized (3NF/BCNF)</b>; current data', '<b>Denormalized (Star/Snowflake)</b>; historical data'],
        ['Design Metric', 'High throughput, ACID, no anomalies', 'Fast multi-dim scans (fewer JOINs!)'],
    ],
    [32*mm, 68*mm, 70*mm]
)
bullets([
    '<b>Fact vs Dimension vs Galaxy:</b> <b>Fact table</b> holds numeric <i>measures</i> (sales, qty) + FKs to dimensions. <b>Dimension tables</b> hold descriptive text (time, city, brand). <b>Fact Constellation (Galaxy):</b> multiple fact tables sharing dimension tables!',
    '<b>5 OLAP Operations:</b> <b>Roll-up</b> (aggregate up hierarchy: city → state → country). <b>Drill-down</b> (reverse: year → quarter → month). <b>Slice</b> (fix 1 dim = 1 value). <b>Dice</b> (sub-cube selecting ranges on ≥2 dims). <b>Pivot (Rotate)</b> (reorient axes).',
    '<b>Data Preprocessing (Python verified on [10, 20, 30, 40, 100]):</b> Missing values (mean if symmetric, <b>median if skewed/outliers!</b>, mode for categorical). <b>Min-Max [0,1]:</b> <code>(x−min)/(max−min)</code> (30 → <b>0.222</b>). <b>Z-score:</b> <code>(x−μ)/σ</code> (μ=40, σ=31.62 → z(100)=<b>1.90</b>). <b>IQR Outlier Rule:</b> outside <code>[Q1 − 1.5·IQR, Q3 + 1.5·IQR]</code>! Binning (equal-width vs equal-depth) smooths noise.'
])

# ══════════════════════════════════════════════════════════════
# CH 11: TRANSACTIONS & ACID (SAFETY NET)
# ══════════════════════════════════════════════════════════════
head('11 | Bonus Safety Net  •  [Transactions &amp; Concurrency]', 'ACID, Conflict Serializability &amp; Schedule Recoverability')
bullets([
    '<b>ACID:</b> <b>A</b>tomicity (all or nothing), <b>C</b>onsistency (DB invariants preserved), <b>I</b>solation (concurrent ≈ serial), <b>D</b>urability (committed survives crash).',
    '<b>Conflict Serializability:</b> Conflicting ops = same data item, different txns, ≥1 is <b>WRITE</b> (RW, WR, WW). Draw <b>Precedence Graph</b> (edge T<sub>i</sub>→T<sub>j</sub> if T<sub>i</sub>’s conflicting op comes before T<sub>j</sub>’s). <b>Conflict serializable ⇔ graph is ACYCLIC!</b> (Topo order = equivalent serial order!).',
    '<b>Recoverability Hierarchy:</b> <b>Strict ⊂ Cascadeless ⊂ Recoverable</b> (Strict: no R/W on uncommitted write; Cascadeless: no R on uncommitted write; Recoverable: if T<sub>j</sub> reads uncommitted write of T<sub>i</sub>, T<sub>i</sub> commits before T<sub>j</sub>!).'
])
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# CH 12: 1-PAGE RAPID-REVISION CHEAT SHEET
# ══════════════════════════════════════════════════════════════
head('12 | Rapid Revision  •  30 Min Before Mock', 'DBMS &amp; Data Warehousing — Master Cheat-Sheet &amp; Top 12 Traps')
table(
    ['Topic', 'Must-Remember Formula / Rule', 'Instant Trap Check'],
    [
        ['Keys &amp; NULL', 'Max CKs = C(n, ⌊n/2⌋); PK ≠ NULL', 'SK &amp; CK CAN hold NULL! FK can ref any CK!'],
        ['ER → Tables', '1:1 (1–2), 1:N (2), M:N (3), MV (+1)', 'Weak entity = 1 table (Owner PK + partial key)!'],
        ['CKs / F<sub>c</sub>', 'L ∪ N in EVERY CK; 3-step min cover', 'Min cover NOT always unique! Check B subsets!'],
        ['Normal Forms', '2NF: no partial; 3NF: SK or prime Y; BCNF: SK', '3NF + 1 CK ⇒ BCNF! Overlap CKs ⇏ not BCNF!'],
        ['Lossless / Synth', '2-tbl: (R<sub>1</sub>∩R<sub>2</sub>)→R<sub>1</sub> or R<sub>2</sub>; 3+: Chase!', 'BCNF can lose FDs; 3NF Synth preserves ALL!'],
        ['RA Division', 'π<sub>A</sub>(R) − π<sub>A</sub>((π<sub>A</sub>(R)×S) − R)', 'SQL version = double <code>NOT EXISTS</code>!'],
        ['SQL / 3VL', 'FROM→WHERE→GROUP→HAVING→SELECT', '<code>NOT IN (..., NULL)</code> returns <b>0 rows!</b>'],
        ['File / Index', 'Unspan ⌊B/R⌋; Sparse (ord), Dense (unord)', 'Secondary index = ALWAYS dense!'],
        ['B / B+ Tree', '#Leaves = #Non-leaf keys + 1; TC = O(log<sub>2</sub> n)', 'B+ leaf split COPIES up; B-tree MOVES up!'],
        ['DW / OLAP', 'Star (fast, few joins) vs Snowflake (norm)', 'Roll-up ↑ hierarchy; Drill-down ↓ hierarchy!'],
        ['Preprocess', 'Min-Max [0,1]; Z=(x−μ)/σ; IQR ±1.5·IQR', 'Skewed outliers ⇒ impute with <b>median</b>!'],
        ['Transactions', 'Conflict serial ⇔ acyclic precedence graph', 'Strict ⊂ Cascadeless ⊂ Recoverable!'],
    ],
    [28*mm, 73*mm, 69*mm]
)

h2('Top 12 Last-Minute GATE DBMS &amp; DW Traps')
bullets([
    '<b>1.</b> <b>PK cannot be NULL</b> (even one column of a composite PK!), whereas <b>CK, SK &amp; FK can be NULL</b>!',
    '<b>2.</b> <b>M:N relationship</b> &amp; <b>Multivalued attributes</b> ALWAYS require an extra table; <b>1:N</b> merges FK onto N-side!',
    '<b>3.</b> <b>Non-prime → Non-prime</b> violates <b>3NF</b> (transitive!), NOT 2NF!',
    '<b>4.</b> <b>2 overlapping composite CKs</b> does NOT automatically mean “not BCNF” — always check every FD LHS!',
    '<b>5.</b> <b>3+ table lossless join:</b> NEVER just check pairwise intersections — use the <b>Chase (Tableau) Test!</b>',
    '<b>6.</b> <b><code>WHERE</code></b> runs before <code>GROUP BY</code> (cannot use aggregates/SELECT aliases); <b><code>HAVING</code></b> filters groups!',
    '<b>7.</b> <b><code>COUNT(*)</code> counts NULL rows</b>; <code>COUNT(col), SUM, AVG, MIN, MAX</code> skip NULLs!',
    '<b>8.</b> <b><code>x NOT IN (1, 2, NULL)</code></b> evaluates to UNKNOWN → returns <b>EMPTY SET</b>! Always use <code>NOT EXISTS</code>!',
    '<b>9.</b> <b>Unspanned vs Spanned:</b> 9999 records (R=240, B=1024) → Unspanned <b>2500</b> vs Spanned <b>2344</b>!',
    '<b>10.</b> <b>B-Tree search TC is <code>O(log<sub>2</sub> n)</code></b> — NOT <code>O(log<sub>p</sub> n)</code> (binary search inside node adds <code>log<sub>2</sub> p</code>)!',
    '<b>11.</b> <b>B+ Tree leaf split</b> COPIES middle key to parent &amp; links leaves; <b>B-Tree split</b> MOVES middle key up!',
    '<b>12.</b> <b>Star Schema</b> = denormalized (faster OLAP, fewer JOINs); <b>Snowflake</b> = normalized dimensions (less space, more JOINs)!',
])

callout(
    'Source Traceability &amp; Verification',
    'Deep Hinglish textbook built from GO Classes <b>notes/dbms_compact/</b> (20 PDFs: Relational Model, FD PYQs, NF PYQs, Decomposition, RA, SQL, File Org, Indexing, B-Tree/B+ Tree PYQs) + Toppers’ Notes (AIR 6, AIR 107). Superkeys (128), Multilevel Index (3 vs 4 accesses), B-Tree heights ([4,5]), Unspanned/Spanned (2500/2344/612), B+ orders (34/31 &amp; 43/46), and preprocessing stats verified in Python!',
    'info'
)

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=15*mm, bottomMargin=19*mm,
    title='GATE DA DBMS & Data Warehousing — Deep Hinglish Textbook', author='GATE DA Study Notes'
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print('BUILT OK ->', OUT, '| bytes:', OUT.stat().st_size)
