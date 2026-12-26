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
OUT = BASE / 'notes/ai/GATE_DA_AI_Complete_Notes.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)

pdfmetrics.registerFont(TTFont('ArialU', '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
pdfmetrics.registerFont(TTFont('ArialUB', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
pdfmetrics.registerFontFamily('ArialU', normal='ArialU', bold='ArialUB', italic='ArialU', boldItalic='ArialUB')

# ── PALETTE (Matching upgraded LA & DSA textbooks) ──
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
styles.add(ParagraphStyle('TitleAI', fontName='ArialUB', fontSize=22, leading=26, textColor=NAVY, spaceAfter=4))
styles.add(ParagraphStyle('SubAI', fontName='ArialU', fontSize=9.3, leading=13.0, textColor=GRAY, spaceAfter=6))
styles.add(ParagraphStyle('KickerAI', fontName='ArialUB', fontSize=7.8, leading=10.0, textColor=TEAL, spaceAfter=1.8, keepWithNext=True))
styles.add(ParagraphStyle('H1AI', fontName='ArialUB', fontSize=13.8, leading=17.2, textColor=NAVY, spaceAfter=4.0, keepWithNext=True))
styles.add(ParagraphStyle('H2AI', fontName='ArialUB', fontSize=9.8, leading=13.0, textColor=NAVY, spaceBefore=4.8, spaceAfter=2.0, keepWithNext=True))
styles.add(ParagraphStyle('BodyAI', fontName='ArialU', fontSize=8.6, leading=12.0, textColor=INK, spaceAfter=2.4))
styles.add(ParagraphStyle('BulletAI', fontName='ArialU', fontSize=8.45, leading=11.8, textColor=INK, leftIndent=10, firstLineIndent=-7, spaceAfter=2.0))
styles.add(ParagraphStyle('FormulaAI', fontName='ArialU', fontSize=8.8, leading=12.5, textColor=NAVY, backColor=PALE, borderPadding=4.5, spaceBefore=2.0, spaceAfter=3.2))
styles.add(ParagraphStyle('CellAI', fontName='ArialU', fontSize=7.8, leading=10.6, textColor=INK))
styles.add(ParagraphStyle('CellHeadAI', fontName='ArialUB', fontSize=7.8, leading=10.6, textColor=colors.white))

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

def P(s, sty='BodyAI'):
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
    story.append(P(k.upper(), 'KickerAI'))
    story.append(P(t, 'H1AI'))

def h2(t):
    story.append(P(t, 'H2AI'))

def formula(s):
    story.append(P(s, 'FormulaAI'))

def bullets(items):
    for it in items:
        story.append(P('• ' + it, 'BulletAI'))

def callout(title, body, kind='info'):
    palette = {
        'info': (BLUE_BG, BLUE_BD),
        'trap': (AMBER_BG, AMBER_BD),
        'ex': (GREEN_BG, GREEN_BD),
        'rule': (RED_BG, RED_BD),
    }
    bg, bd = palette[kind]
    t = Table([[P(f'<b>{title}</b><br/>{body}', 'BodyAI')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, bd),
        ('BOX', (0, 0), (-1, -1), 0.5, bd),
        ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4.0), ('BOTTOMPADDING', (0, 0), (-1, -1), 4.0),
    ]))
    story.append(KeepTogether([t, Spacer(1, 3.8)]))

def qbox(src_tag, qas):
    lines = [f'<b>REFRESH QUESTIONS ({src_tag}) — Padhne ke baad turant try karo!</b>']
    for i, (q, a) in enumerate(qas, 1):
        lines.append(f'<b>Q{i}.</b> {q}<br/><font color="#475569"><i>→ Ans:</i> {a}</font>')
    t = Table([[P('<br/>'.join(lines), 'CellAI')]], colWidths=[W_CONTENT])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PURP_BG),
        ('LINEBEFORE', (0, 0), (0, -1), 3.0, PURP_BD),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#8B5CF6')),
        ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 4.0), ('BOTTOMPADDING', (0, 0), (-1, -1), 4.0),
    ]))
    story.append(KeepTogether([t, Spacer(1, 4.0)]))

def table(headers, rows, widths):
    data = [[P(h, 'CellHeadAI') for h in headers]] + [[P(c, 'CellAI') for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.4, LINE),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4.5), ('RIGHTPADDING', (0, 0), (-1, -1), 4.5),
        ('TOPPADDING', (0, 0), (-1, -1), 2.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
    ]))
    story.append(t)
    story.append(Spacer(1, 3.8))

def footer(c, doc):
    c.saveState()
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(20*mm, 15*mm, A4[0] - 20*mm, 15*mm)
    c.setFont('ArialU', 7.6)
    c.setFillColor(GRAY)
    c.drawString(20*mm, 10.5*mm, 'GATE DA 2027 • Artificial Intelligence — Deep Hinglish Textbook (GO Classes + Toppers’ Notes)')
    c.drawRightString(A4[0] - 20*mm, 10.5*mm, f'Page {doc.page}')
    c.restoreState()

# ── VECTOR DIAGRAMS ──
def _arrow(d, x1, y1, x2, y2, color=NAVY, sw=1.1):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=sw))
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 4.8
    p1 = (x2 - L*math.cos(ang - 0.42), y2 - L*math.sin(ang - 0.42))
    p2 = (x2 - L*math.cos(ang + 0.42), y2 - L*math.sin(ang + 0.42))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=color, strokeColor=color))

def diag_alphabeta():
    d = Drawing(480, 96)
    d.add(String(240, 86, 'Alpha-Beta Pruning Worked Trace  (L25 p.48–51):   MAX A = 7  (prunes leaves 6 & 5 because 4 <= alpha=7!)', fontName='ArialUB', fontSize=7.4, fillColor=NAVY, textAnchor='middle'))
    # Root MAX A
    d.add(Rect(206, 62, 68, 18, rx=4, ry=4, fillColor=BLUE_BG, strokeColor=BLUE_BD, strokeWidth=1.0))
    d.add(String(240, 68, 'MAX A = 7', fontName='ArialUB', fontSize=7.2, fillColor=NAVY, textAnchor='middle'))
    # MIN nodes B, C, D
    mins = [(78, 'MIN B = 1', 'α → 1'), (206, 'MIN C = 7', 'α → 7'), (334, 'MIN D ≤ 4', '4 ≤ α=7! PRUNE')]
    for x, lbl, note in mins:
        d.add(Line(240, 62, x+34, 48, strokeColor=NAVY, strokeWidth=0.9))
        bg, bd = (RED_BG, RED_BD) if 'PRUNE' in note else (AMBER_BG, AMBER_BD)
        d.add(Rect(x, 30, 68, 18, rx=4, ry=4, fillColor=bg, strokeColor=bd, strokeWidth=0.9))
        d.add(String(x+34, 36.5, lbl, fontName='ArialUB', fontSize=6.8, fillColor=NAVY, textAnchor='middle'))
        d.add(String(x+44 if '7' in note else x+34, 52, note, fontName='ArialU', fontSize=6.0, fillColor=RED_BD if 'PRUNE' in note else TEAL, textAnchor='middle'))
    # Leaves
    leaf_groups = [
        (78, [('3', False), ('2', False), ('1', False)]),
        (206, [('7', False), ('8', False), ('9', False)]),
        (334, [('4', False), ('6 (X)', True), ('5 (X)', True)]),
    ]
    for gx, items in leaf_groups:
        for i, (val, pruned) in enumerate(items):
            lx = gx - 10 + i*31
            d.add(Line(gx+34, 30, lx+13, 18, strokeColor=RED_BD if pruned else GRAY, strokeWidth=0.8))
            d.add(Rect(lx, 3, 26, 15, rx=3, ry=3, fillColor=RED_BG if pruned else GREEN_BG, strokeColor=RED_BD if pruned else GREEN_BD, strokeWidth=0.8))
            d.add(String(lx+13, 7.8, val, fontName='ArialUB' if pruned else 'ArialU', fontSize=6.4, fillColor=RED_BD if pruned else NAVY, textAnchor='middle'))
    return d

def diag_dsep():
    d = Drawing(480, 90)
    d.add(String(240, 79, 'd-Separation: The 3 Fundamental Triples (Shaded node = OBSERVED in Evidence E)', fontName='ArialUB', fontSize=7.7, fillColor=NAVY, textAnchor='middle'))
    panels = [
        ('1. Causal Chain (Cascade)', 'X → Y → Z', 'Y hidden: ACTIVE  |  Y obs: BLOCKED', 'chain'),
        ('2. Common Cause (Fork)', 'X ← Y → Z', 'Y hidden: ACTIVE  |  Y obs: BLOCKED', 'fork'),
        ('3. Collider (V-Structure)', 'X → Y ← Z', 'Y (or desc) obs: ACTIVE! (Explain away)', 'v'),
    ]
    for idx, (t, f, rule, kind) in enumerate(panels):
        bx = 6 + idx*158
        bg, bd = (AMBER_BG, AMBER_BD) if kind=='v' else (BLUE_BG, BLUE_BD)
        d.add(Rect(bx, 6, 150, 66, rx=4, ry=4, fillColor=bg, strokeColor=bd, strokeWidth=0.9))
        d.add(String(bx+75, 61, t, fontName='ArialUB', fontSize=7.1, fillColor=NAVY, textAnchor='middle'))
        # Nodes X, Y, Z
        cx = [bx+30, bx+75, bx+120]
        cy = [38, 38, 38] if kind=='chain' else ([30, 46, 30] if kind=='fork' else [46, 30, 46])
        if kind == 'chain':
            _arrow(d, cx[0]+9, cy[0], cx[1]-10, cy[1]); _arrow(d, cx[1]+9, cy[1], cx[2]-10, cy[2])
        elif kind == 'fork':
            _arrow(d, cx[1]-8, cy[1]-5, cx[0]+7, cy[0]+6); _arrow(d, cx[1]+8, cy[1]-5, cx[2]-7, cy[2]+6)
        else:
            _arrow(d, cx[0]+7, cy[0]-6, cx[1]-8, cy[1]+5); _arrow(d, cx[2]-7, cy[2]-6, cx[1]+8, cy[1]+5)
        for i, lbl in enumerate(('X', 'Y', 'Z')):
            fill = colors.HexColor('#CBD5E1') if (i==1 and kind=='v') else colors.white
            d.add(Circle(cx[i], cy[i], 8.5, fillColor=fill, strokeColor=NAVY, strokeWidth=0.9))
            d.add(String(cx[i], cy[i]-2.7, lbl, fontName='ArialUB', fontSize=7.0, fillColor=NAVY, textAnchor='middle'))
        d.add(String(bx+75, 11, rule, fontName='ArialU', fontSize=6.1, fillColor=INK, textAnchor='middle'))
    return d

def diag_astar_tri():
    d = Drawing(480, 62)
    d.add(String(240, 51, 'Consistent (Monotonic) Heuristic = Triangle Inequality:   h(n) <= c(n, n\') + h(n\')   (guarantees f never decreases!)', fontName='ArialUB', fontSize=7.5, fillColor=NAVY, textAnchor='middle'))
    # n -> n' -> G
    d.add(Circle(105, 22, 11, fillColor=BLUE_BG, strokeColor=BLUE_BD, strokeWidth=1.0))
    d.add(String(105, 19.5, 'n', fontName='ArialUB', fontSize=7.6, fillColor=NAVY, textAnchor='middle'))
    d.add(Circle(240, 36, 11, fillColor=AMBER_BG, strokeColor=AMBER_BD, strokeWidth=1.0))
    d.add(String(240, 33.5, "n'", fontName='ArialUB', fontSize=7.6, fillColor=NAVY, textAnchor='middle'))
    d.add(Circle(375, 22, 11, fillColor=GREEN_BG, strokeColor=GREEN_BD, strokeWidth=1.0))
    d.add(String(375, 19.5, 'G', fontName='ArialUB', fontSize=7.6, fillColor=NAVY, textAnchor='middle'))
    _arrow(d, 116, 24, 228, 35, NAVY)
    d.add(String(170, 35, "c(n, n')", fontName='ArialUB', fontSize=6.8, fillColor=NAVY, textAnchor='middle'))
    _arrow(d, 251, 35, 363, 24, NAVY)
    d.add(String(310, 35, "h(n')", fontName='ArialUB', fontSize=6.8, fillColor=AMBER_BD, textAnchor='middle'))
    _arrow(d, 116, 20, 363, 20, GREEN_BD, 1.3)
    d.add(String(240, 8, 'Direct estimate h(n)   <=   step cost c(n, n\') + neighbor estimate h(n\')    (Note: h(G) = 0!)', fontName='ArialU', fontSize=6.8, fillColor=GREEN_BD, textAnchor='middle'))
    return d

# ══════════════════════════════════════════════════════════════
# PAGE 1: COVER & ROADMAP
# ══════════════════════════════════════════════════════════════
story.append(Spacer(1, 4))
story.append(P('GATE DA 2027 • DEEP HINGLISH TEXTBOOK EDITION', 'KickerAI'))
story.append(P('Artificial Intelligence: Complete Textbook', 'TitleAI'))
story.append(P('Ground-zero step-by-step Hinglish explanations: <i>Basic baat → Logic / Why → Trap → Worked Trace → Golden Rule → Annotated-Notes Refresh Questions</i>. Covering Logic, FOL, Search, Adversarial, Bayesian Nets, d-Separation, Exact &amp; Approximate Inference + Toppers’ Notes (AIR 2, 6, 19).', 'SubAI'))

callout(
    'NOTE  |  Full Textbook Upgrade — Kya Naya Hai?',
    'Pehle AI notes sirf 6-page summary the! Ab yeh <b>11 deep chapters + 1-page rapid-revision cheat-sheet + 3 vector diagrams</b> hain: '
    'CNF conversion, Resolution Refutation worked proof, Modus Ponens/Tollens, FOL Free/Bound/Shadowing, Unification (MGU + Occurs-Check), Skolemization, '
    'IDS/Bidirectional/IDA*/Beam/Hill-Climbing, <b>Consistent ⇒ Admissible proof</b>, Alpha-Beta visual trace diagram, BN parameter savings, 3 d-Separation triples diagram, '
    '<b>Variable Elimination worked factoring</b>, Exact vs Approximate sampling comparison — PLUS <b>saare annotated-notes Refresh Questions!</b>',
    'info'
)

table(
    ['Ch', 'Topic &amp; Core Depth', 'Ch', 'Topic &amp; Core Depth'],
    [
        ['01', 'Prop Logic: Semantics &amp; Translations', '07', 'Minimax, Alpha-Beta (Diagram!) &amp; Expectimax'],
        ['02', 'Laws, CNF, Inference &amp; Resolution Proof', '08', 'Bayes Nets, Param Count &amp; Markov Blanket'],
        ['03', 'FOL: Scope, Free/Bound &amp; Quantifier Traps', '09', 'd-Separation (3 Triples!) &amp; Explaining Away'],
        ['04', 'FOL Validity, MGU Unification &amp; Skolemize', '10', 'Exact Inference: Enumeration &amp; Var Elim'],
        ['05', 'Uninformed Search: BFS, DFS, IDS, UCS, Bi', '11', 'Approx: Prior, Rejection, LW &amp; Gibbs MCMC'],
        ['06', 'Informed: Greedy, Beam, HC, A* &amp; IDA*', '12', '1-Page Cheat-Sheet &amp; Top 12 AI Traps'],
    ],
    [10*mm, 75*mm, 10*mm, 75*mm]
)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# CH 01: PROPOSITIONAL LOGIC SEMANTICS & TRANSLATIONS
# ══════════════════════════════════════════════════════════════
head('01 | Propositional Logic  •  [01–16 Logic PDFs]', 'Precedence, Implication (p → q), Equivalence &amp; English Translation Traps')
story.append(P('<b>Basic baat samajh:</b> Proposition ek declarative sentence hai jo ya toh <b>TRUE (T)</b> ya <b>FALSE (F)</b> ho sakta hai (questions/commands nahi!). Complex formulas connectives se bante hain with strict precedence: <b>( ) &gt; ¬ &gt; ∧ &gt; ∨ &gt; → &gt; ↔</b>.'))
bullets([
    '<b>Implication <code>p → q</code> (Sirf T → F par FALSE!):</b> Agar premise <b>p</b> FALSE hai, toh implication <b>vacuously TRUE</b> hota hai (e.g. “If 10 is prime, then pigs fly” = TRUE!). Always rewrite mentally: <b><code>p → q ≡ ¬p ∨ q</code></b>.',
    '<b>Contrapositive vs Converse vs Inverse:</b> Original <code>p → q</code> ≡ <b>Contrapositive <code>¬q → ¬p</code></b>! Converse <code>q → p</code> ≡ Inverse <code>¬p → ¬q</code> (original ke equivalent <b>NAHI!</b>). Negation: <b><code>¬(p → q) ≡ p ∧ ¬q</code></b> (NOT <code>p → ¬q</code>!).',
    '<b>Associativity Trap:</b> ∧, ∨, ⊕ (XOR), ↔ <b>ARE associative</b>! <b>→ (Implication), ↑ (NAND), ↓ (NOR) are NOT associative!</b> (Check: <code>(F→F)→F = T→F = F</code> vs <code>F→(F→F) = F→T = T</code>!).',
    '<b>Valid vs Satisfiable vs Unsat:</b> <b>Valid (Tautology)</b> = always T (all rows!). <b>Satisfiable</b> = ≥ 1 row T. <b>Unsat (Contradiction)</b> = always F. Valid ⇒ Satisfiable. Golden link: <b><code>α is Valid ⇔ ¬α is Unsatisfiable!</code></b>'
])
table(
    ['English Sentence', 'Exact Logic', 'Common Student Trap'],
    [
        ['If P then Q  /  P implies Q', '<b>P → Q</b>', 'Clear forward implication.'],
        ['<b>P only if Q</b>', '<b>P → Q</b>', 'Students ulta Q → P likh dete hain! (“only if” introduces necessary Q!)'],
        ['<b>P is sufficient for Q</b>', '<b>P → Q</b>', 'P hona kaafi hai Q ke liye.'],
        ['<b>Q is necessary for P</b>', '<b>P → Q</b>', 'P hua toh Q zaroori hai (P ⇒ Q!).'],
        ['<b>P unless Q</b>  /  P except if Q', '<b>¬Q → P  ≡  P ∨ Q</b>', 'Symmetric! Q na ho toh P hoga.'],
        ['P if and only if Q (iff)', '<b>P ↔ Q</b>', '(P → Q) ∧ (Q → P) — both sufficient &amp; necessary!'],
    ],
    [54*mm, 42*mm, 74*mm]
)

# ══════════════════════════════════════════════════════════════
# CH 02: LOGICAL LAWS, CNF, INFERENCE & RESOLUTION
# ══════════════════════════════════════════════════════════════
head('02 | Propositional Inference  •  [17–19 Logic PDFs]', 'Logical Laws, CNF Conversion, Inference Rules &amp; Resolution Refutation')
bullets([
    '<b>Key Laws:</b> De Morgan: <code>¬(p∧q) ≡ ¬p∨¬q</code>, <code>¬(p∨q) ≡ ¬p∧¬q</code>. Absorption: <code>p∨(p∧q) ≡ p</code>, <code>p∧(p∨q) ≡ p</code>. Implication distributes over ∧: <code>p→(q∧r) ≡ (p→q)∧(p→r)</code>.',
    '<b>CNF (Conjunctive Normal Form = AND of OR-clauses) — 4 Steps:</b> (1) Eliminate ↔ (<code>(a→b)∧(b→a)</code>). (2) Eliminate → (<code>¬a∨b</code>). (3) Push ¬ inward (De Morgan + double negation). (4) Distribute ∨ over ∧!',
    '<b>Inference Rules (Sound!):</b> <b>Modus Ponens:</b> <code>p→q, p ⊢ q</code>. <b>Modus Tollens:</b> <code>p→q, ¬q ⊢ ¬p</code>. <b>Hypothetical Syllogism:</b> <code>p→q, q→r ⊢ p→r</code>. <b>Disjunctive Syllogism:</b> <code>p∨q, ¬p ⊢ q</code>. <b>Resolution Rule:</b> <code>(A∨L), (B∨¬L) ⊢ (A∨B)</code>!'
])
callout(
    '✓ Worked Resolution Refutation Proof (Goal: Prove KB ⊨ Q)',
    '<b>Recipe:</b> KB ke clauses + <b><code>¬Q</code></b> ko CNF mein daalo, resolve karo jab tak <b>empty clause <code>□</code> (FALSE)</b> na mil jaaye!<br/>'
    'Suppose KB = <b>{P → Q, Q → R, P}</b>; prove <b>R</b>.<br/>'
    '• CNF clauses: (1) <code>¬P ∨ Q</code>, &nbsp; (2) <code>¬Q ∨ R</code>, &nbsp; (3) <code>P</code>, &nbsp; (4) negated goal <b><code>¬R</code></b>.<br/>'
    '• Resolve (1)+(3) → <b><code>Q</code></b>; &nbsp; Resolve (2)+(4) → <b><code>¬Q</code></b>; &nbsp; Resolve <code>Q</code> + <code>¬Q</code> → <b><code>□</code> (Contradiction!)</b> ⇒ <b>KB ⊨ R proved!</b><br/>'
    '<i>Note:</i> Resolution is <b>refutation-complete</b> (sound + finds <code>□</code> iff unsat!).',
    'ex'
)
qbox('Annotated Notes • HW3 Propositional Logic PDF (p.10–15)', [
    ('<b>[HW3 Q1–Q2]</b> (a) If p→¬q is FALSE, find truth values of p and q! (b) Evaluate ¬p ↔ (q ∧ ¬(p → r)) when p=T, q=T, r=F.',
     '(a) Implication F sirf T→F par ⇒ p = T, ¬q = F ⇒ <b>p = T, q = T!</b> (b) p→r=F ⇒ ¬(p→r)=T ⇒ q∧T=T ⇒ ¬p(=F)↔T = <b>FALSE</b>!'),
    ('<b>[HW3 Q9 — English-to-Logic MSQ]</b> P = “liquid is viscous”, Q = “pours slowly”. Which translate to <b>P → Q</b>? (b) P is sufficient for Q; (d) Q is necessary for P; (e) P only if Q; (h) If P then Q.',
     '<b>ALL FOUR (b, d, e, h)!</b> Converse traps: “Q sufficient for P”, “P necessary for Q”, “P if Q” sab <b>Q → P</b> hain!'),
])

# ══════════════════════════════════════════════════════════════
# CH 03: FIRST-ORDER LOGIC (FOL) — SCOPE, FREE/BOUND, QUANTIFIERS
# ══════════════════════════════════════════════════════════════
head('03 | First-Order Logic  •  [20–30 FOL PDFs]', 'Quantifiers, Free/Bound Variables, Scope, Negation &amp; Distribution Traps')
story.append(P('<b>Basic baat samajh:</b> Propositional logic objects aur relations ke andar nahi jhaank sakta. FOL adds <b>predicates</b> (<code>Prime(x)</code>), <b>functions</b> (<code>Mother(x)</code>), aur <b>quantifiers</b> (<code>∀</code> for all, <code>∃</code> there exists) over a non-empty <b>domain of discourse D</b>!'))
callout(
    'TRAP  |  The 2 Most Classic FOL Translation Mistakes!',
    '• <b>“All dogs are mammals”:</b> <b><code>∀x (Dog(x) → Mammal(x))</code></b> ✓ &nbsp;|&nbsp; <code>∀x (Dog(x) ∧ Mammal(x))</code> ✗ (says EVERYTHING in the universe is a dog!).<br/>'
    '• <b>“Some dog is brown”:</b> <b><code>∃x (Dog(x) ∧ Brown(x))</code></b> ✓ &nbsp;|&nbsp; <code>∃x (Dog(x) → Brown(x))</code> ✗ (any non-dog cat makes it vacuously TRUE!).<br/>'
    '<i>Golden Rule:</i> <b><code>∀</code> pairs with <code>→</code></b> &nbsp;&nbsp;|&nbsp;&nbsp; <b><code>∃</code> pairs with <code>∧</code></b>!',
    'trap'
)
bullets([
    '<b>Free vs Bound &amp; Shadowing:</b> Variable is <b>bound</b> if inside scope of a matching quantifier (<code>∀x</code>/<code>∃x</code>), else <b>free</b>. In <code>P(x) ∧ ∀x Q(x)</code>, first <code>x</code> is <b>free</b>, second <code>x</code> is <b>bound</b>! <b>Sentence</b> = closed formula (zero free vars).',
    '<b>Quantifier Order &amp; Negation:</b> <code>∀x ∃y Loves(x,y)</code> (“har kisi ka koi hai”) ≢ <code>∃y ∀x Loves(x,y)</code> (“ek hi superstar jise sab pyaar karte hain” — stronger ⇒ implies first!). Negate by flipping quantifier &amp; negating body: <b><code>¬∀x ∃y (P(x)→Q(y)) ≡ ∃x ∀y (P(x) ∧ ¬Q(y))</code></b>!',
    '<b>Distribution Rules:</b> <b>✓ VALID:</b> <code>∀(P∧Q) ≡ ∀P∧∀Q</code>; <code>∃(P∨Q) ≡ ∃P∨∃Q</code>. <b>✗ NOT EQUIV:</b> <code>∀(P∨Q) ≢ ∀P∨∀Q</code> (every int is even OR odd, yet NOT all even and NOT all odd!); <code>∃(P∧Q) ≢ ∃P∧∃Q</code> (different x, y!).',
    '<b>Standard Translations:</b> Exactly 1 cube: <code>∃x (cube(x) ∧ ∀y (cube(y) → x=y))</code>. At most 2 cubes: <code>∀x∀y∀z ((c(x)∧c(y)∧c(z)) → (x=y∨y=z∨x=z))</code>. Infinitely many primes: <code>∀x ∃y (y &gt; x ∧ prime(y))</code>.'
])

# ══════════════════════════════════════════════════════════════
# CH 04: FOL VALIDITY, UNIFICATION & SKOLEMIZATION
# ══════════════════════════════════════════════════════════════
head('04 | First-Order Logic  •  [31–37 FOL PDFs]', 'Validity/Satisfiability, MGU Unification &amp; Skolemization')
bullets([
    '<b>Validity vs Satisfiability:</b> <b>Valid</b> = TRUE in EVERY interpretation (non-empty domain + assignments). <b>Satisfiable</b> = TRUE in ≥ 1 interpretation. <b>Unsat</b> = FALSE in all! (Notice: validity of FOL is semi-decidable — Church/Turing!)',
    '<b>Unification (MGU — Most General Unifier):</b> Finding substitution θ so two literals become identical: <code>θ = {var/term}</code>. Example: <code>UNIFY(Knows(John, x), Knows(y, Mother(y)))</code> ⇒ <b><code>{y/John, x/Mother(John)}</code></b>! <b>Occurs-Check Trap:</b> <code>UNIFY(P(x), P(f(x)))</code> → <b>FAIL!</b> (infinite term!).',
    '<b>Skolemization (Eliminating <code>∃</code> for FOL Resolution):</b> Replace every <code>∃</code> variable with a fresh symbol:<br/>• No enclosing <code>∀</code> ⇒ <b>Skolem constant</b>: <code>∃x P(x)</code> → <code>P(c)</code>.<br/>• Inside scope of <code>∀y, ∀z</code> ⇒ <b>Skolem function</b> of ALL enclosing <code>∀</code> vars: <code>∀x ∃y Loves(x, y)</code> → <b><code>∀x Loves(x, f(x))</code></b>! (Order matters: <code>f(x)</code> depends on <code>x</code>!)'
])
qbox('Annotated Notes • HW1 FOL PDF (p.19–28, Oscar Levin)', [
    ('<b>[HW1 Domain Trap]</b> Check truth value of ∀x ∃y (y<sup>2</sup> = x): (a) over real numbers ℝ, (b) over complex numbers ℂ.',
     '(a) Over ℝ: <b>FALSE</b> (take x = −1, no real y!). (b) Over ℂ: <b>TRUE</b> (every complex number has a square root!).'),
    ('<b>[HW1 Vacuous &amp; Validity]</b> (a) “If 10 is prime, then 10 is solitary” — True/False? (b) Is ∀x P(x) → ∃x P(x) valid on every non-empty domain?',
     '(a) <b>TRUE</b> (vacuously, since “10 is prime” is FALSE!). (b) <b>TRUE</b> (on non-empty domain, pick any a: P(a) holds ⇒ ∃x P(x)!).'),
])

# ══════════════════════════════════════════════════════════════
# CH 05: UNINFORMED SEARCH (BFS, DFS, DLS, IDS, UCS, BI)
# ══════════════════════════════════════════════════════════════
head('05 | Search Algorithms  •  [48–54 Search PDFs]', 'State Space vs Search Tree &amp; Uninformed Search (BFS, DFS, IDS, UCS, Bi)')
story.append(P('<b>Basic baat samajh:</b> <b>State space</b> real graph hai (nodes = unique states). <b>Search tree</b> exploration ka unfolded tree hai (cycles ke saath infinite ban sakta hai!). <b>Graph Search</b> adds an <b>explored/closed set</b> (never re-expands visited state → DFS becomes complete on finite graphs!).'))
table(
    ['Algorithm', 'Complete?', 'Optimal?', 'Time | Space | Structure'],
    [
        ['<b>BFS</b>', 'Yes (finite b)', 'Yes (unit cost)', 'O(b<sup>d</sup>) | O(b<sup>d</sup>) | FIFO Queue'],
        ['<b>DFS</b> (Tree / Graph)', 'Tree: No; Graph: Yes*', 'No', 'O(b<sup>m</sup>) | O(bm) | LIFO Stack (*finite graph)'],
        ['<b>DLS</b> (limit l)', 'No (if l &lt; d)', 'No', 'O(b<sup>l</sup>) | O(bl) | Stack w/ depth cap'],
        ['<b>IDS (IDDFS)</b>', 'Yes (finite b)', 'Yes (unit cost)', '<b>O(b<sup>d</sup>) | O(bd)</b> | Best uninformed!'],
        ['<b>UCS (Dijkstra)</b>', 'Yes (step ≥ ε &gt; 0)', 'Yes', 'O(b<sup>1+⌊C*/ε⌋</sup>) | PQ sorted by <b>g(n)</b>'],
        ['<b>Bidirectional</b>', 'Yes (finite b)', 'Yes (unit cost)', '<b>O(b<sup>d/2</sup>) | O(b<sup>d/2</sup>)</b> | Two BFS fronts!'],
    ],
    [34*mm, 34*mm, 28*mm, 74*mm]
)
bullets([
    '<b>Why IDS isn’t wasteful:</b> Total nodes ≈ b<sup>d</sup>(1 + 2/b + 3/b<sup>2</sup> + …) = b<sup>d</sup>·(b/(b−1))<sup>2</sup>! For b=10, IDS generates 1.235·b<sup>d</sup> vs BFS 1.111·b<sup>d</sup> — only <b>~11% more nodes than BFS</b> while cutting memory from <b>O(b<sup>d</sup>) → O(bd)</b>!',
    '<b>UCS Positive-Cost Shift Trap:</b> Adding a positive constant <code>c &gt; 0</code> to every edge cost <b>CAN change the optimal path!</b> (3-edge path gains +3c, 1-edge path gains +c!). Multiplying all edge costs by <code>c &gt; 0</code> does NOT change the optimal path!'
])
qbox('Annotated Notes • L17 Uninformed Search PDF (GATE DA 2024)', [
    ('<b>[GATE DA 2024 Sample — L17 p.12]</b> A 5-node undirected <b>star graph</b> (1 center + 4 leaves). How many distinct BFS traversal orderings exist?',
     'Start at center (1): 4 leaves any order = 4! = <b>24</b>. Start at leaf (4): must visit center next (1), then 3 leaves = 4×3! = <b>24</b>. Total = <b>48 (Option C)</b>!'),
    ('<b>[L17 p.7–9]</b> Does a <b>finite state space</b> always produce a finite search tree? Compare Tree Search vs Graph Search.',
     '<b>Tree Search: NO</b> (cycles create infinite search tree!). <b>Graph Search: YES</b> (explored set prevents revisiting states!).'),
])

# ══════════════════════════════════════════════════════════════
# CH 06: INFORMED SEARCH (GREEDY, BEAM, HILL CLIMB, A*, IDA*)
# ══════════════════════════════════════════════════════════════
head('06 | Informed Search  •  [55–59 Search PDFs]', 'Greedy, Beam, Hill Climbing, A* (Admissible vs Consistent) &amp; IDA*')
story.append(diag_astar_tri())
story.append(Spacer(1, 2))
bullets([
    '<b>Evaluation Function:</b> <code>g(n)</code> = path cost so far; <code>h(n)</code> = heuristic est. to goal; <b><code>f(n) = g(n) + h(n)</code></b>. <b>Greedy Best-First</b> expands min <code>h(n)</code> (fast, NOT complete/optimal). <b>Beam Search (width k)</b> keeps only top-k nodes per level (incomplete, space O(km)).',
    '<b>Hill Climbing (Local Search):</b> Moves to best neighbor, O(1) memory. Gets stuck in: (1) <b>Local maxima</b>, (2) <b>Plateaus</b> (flat), (3) <b>Ridges</b>. Fix: random restarts / simulated annealing.',
    '<b>Admissible vs Consistent (THE #1 A* Exam Concept!):</b><br/>• <b>Admissible:</b> <code>0 ≤ h(n) ≤ h*(n)</code> (never overestimates true goal cost!). Guarantees <b>optimal A* Tree Search</b>.<br/>• <b>Consistent (Monotonic):</b> <code>h(n) ≤ c(n, n′) + h(n′)</code> &amp; <code>h(G) = 0</code>. Guarantees <code>f(n′) ≥ f(n)</code> along every path ⇒ <b>optimal A* Graph Search</b> (first time a node is popped, its optimal path is found!).<br/>• <b>Proof <code>Consistent ⇒ Admissible</code>:</b> Sum <code>h(n) ≤ c(n,n₁)+h(n₁) ≤ c(n,n₁)+c(n₁,n₂)+…+h(G) = h*(n)</code>! (Converse FALSE — admissible does NOT imply consistent!)',
    '<b>IDA* (Iterative Deepening A*):</b> Runs DFS with cutoff on <b><code>f(n)</code></b> (not depth!); next cutoff = smallest <code>f(n)</code> that exceeded previous cutoff! Optimal + linear space <b>O(bd)</b>! (Also: if <code>h₁, h₂</code> both admissible, <b><code>h = max(h₁, h₂)</code></b> dominates both and stays admissible!)'
])

# ══════════════════════════════════════════════════════════════
# CH 07: ADVERSARIAL SEARCH (MINIMAX, ALPHA-BETA, EXPECTIMAX)
# ══════════════════════════════════════════════════════════════
head('07 | Adversarial Search  •  [60–62 Minimax &amp; Alpha-Beta PDFs]', 'Minimax, Alpha-Beta Pruning (Visual Trace!) &amp; Expectimax')
bullets([
    '<b>Minimax:</b> MAX picks max child; MIN picks min child. Complete (finite tree), optimal vs optimal opponent. Time O(b<sup>m</sup>), Space O(bm).',
    '<b>Alpha-Beta Pruning Rules:</b> <b>α</b> = best (highest) value MAX can guarantee so far (−∞ init). <b>β</b> = best (lowest) value MIN can guarantee so far (+∞ init). <b>PRUNE remaining children whenever <code>α ≥ β</code>!</b> (<i>Equality α = β ALSO prunes!</i> Never changes final root minimax value!)',
    '<b>Ordering &amp; Complexity:</b> Best move ordering (best moves explored first) drops branching factor b → √b ⇒ <b><code>O(b<sup>m/2</sup>)</code></b> (doubles searchable depth!). Worst ordering: O(b<sup>m</sup>). <b>Expectimax:</b> replaces MIN with CHANCE node (weighted average <code>∑ P(a)·V(child)</code>) for stochastic games (dice!).'
])
story.append(diag_alphabeta())
qbox('Annotated Notes • L25 Adversarial Search PDF (p.46–53)', [
    ('<b>[L25 p.46–47 Bound Init]</b> If you already know the true minimax value lies in [x, y] (x &lt; y), what initial values should you pass to α-β pruning?',
     '<b>α = x, β = y</b>! (Faster pruning than (−∞, +∞) while still guaranteed to return exact minimax value.)'),
    ('<b>[UGC NET July 2016 Q73 — L25 p.52–53]</b> MAX A → MIN B(3, 12, 8), MIN C(2, 15, 6) [leaves labeled D..I]. Value of A &amp; pruned leaves?',
     'B=3 ⇒ α at A becomes <b>3</b>. C inspects leaf G=2 ≤ α=3 ⇒ <b>prunes H, I (Option B)!</b> Root MAX A = <b>3</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 08: BAYESIAN NETWORKS, PARAMETERS & MARKOV BLANKET
# ══════════════════════════════════════════════════════════════
head('08 | Uncertainty  •  [39–45 Bayesian Networks PDFs]', 'Bayesian Networks, DAG Factorization, Parameter Count &amp; Markov Blanket')
formula('P(X<sub>1</sub>, …, X<sub>n</sub>) = ∏<sub>i=1..n</sub> P(X<sub>i</sub> | Parents(X<sub>i</sub>))   |   Binary BN Params = ∑<sub>i</sub> 2<sup>|Parents(X<sub>i</sub>)|</sup>')
bullets([
    '<b>Why Bayes Nets?</b> Full joint on <b>n binary vars</b> needs <b><code>2<sup>n</sup> − 1</code></b> parameters (n=10 → <b>1023!</b>). If each node has at most k parents (say k=2), a BN needs only ≤ n·2<sup>k</sup> params (n=10, 2 roots + 8 nodes w/ 2 parents → 2(1) + 8(4) = <b>34 params vs 1023!</b>).',
    '<b>Local Markov Property:</b> Every node X<sub>i</sub> is conditionally independent of its <b>non-descendants</b> given its <b>Parents(X<sub>i</sub>)</b>!',
    '<b>3 Types of BN Reasoning:</b> (1) <i>Causal (top-down):</i> Cause → Effect. (2) <i>Diagnostic (bottom-up):</i> Effect → Cause (Bayes!). (3) <i>Intercausal (Explaining Away):</i> Observing Effect + one Cause alters belief in the OTHER Cause!',
    '<b>Markov Blanket of X:</b> <b><code>Parents(X) ∪ Children(X) ∪ Co-parents(X)</code></b> (other parents of X’s children!). Given its Markov Blanket, X is conditionally independent of <b>ALL other nodes</b> in the entire network!'
])

# ══════════════════════════════════════════════════════════════
# CH 09: d-SEPARATION & ACTIVE/BLOCKED PATHS
# ══════════════════════════════════════════════════════════════
head('09 | Bayesian Networks  •  [46–47 d-Separation PDFs]', 'd-Separation Algorithm: Testing X ⊥ Z | E via the 3 Triples')
story.append(diag_dsep())
story.append(Spacer(1, 2))
bullets([
    '<b>Step-by-Step d-Separation Algorithm:</b> (1) List <b>ALL undirected paths</b> between X and Z (ignore arrow directions while tracing path!). (2) On each path, check every consecutive triple (A–B–C) against evidence E using the 3 triples above. (3) If <b>≥ 1 triple is BLOCKED</b> ⇒ that path is blocked. (4) <b>X ⊥ Z | E iff EVERY path is blocked!</b> (Even 1 active path = NOT guaranteed independent!)',
    '<b>Collider Descendant Trap:</b> In V-structure <code>X → Y ← Z</code>, if Y is NOT observed, <b>but a descendant D of Y IS observed</b>, the path STILL becomes <b>ACTIVE!</b> (Because observing D gives partial info about Y → explaining away kicks in!)'
])
qbox('Annotated Notes • L10 d-Separation PDF (CMU &amp; Berkeley p.52–61)', [
    ('<b>[CMU 10-701 — Q25/Q26 p.52–57]</b> DAG edges: a→b→c→d→e and g→f→d. With X={c}, Y={b,d}, Z={a,e,f,g}: (a) Is X ⊥ Z | Y? (b) Smallest W ⊂ Z so X ⊥ Z\\W | Y∪W?',
     '(a) <b>NO!</b> Path <b>c → d ← f</b> is ACTIVE because collider d is observed! (b) <b>W = {f}</b> (then Y∪W = {b, d, f} = <b>Markov Blanket of c!</b>).'),
    ('<b>[Berkeley CS188 — Q27/Q28 p.58–61]</b> G→A→S←B with P(+g)=0.1, P(+a|+g)=1, P(+a|−g)=0.1, P(+b)=0.4. Find P(+a | +b).',
     'Collider S is NOT observed ⇒ A ⊥ B unconditionally! P(+a | +b) = P(+a) = 0.1(1) + 0.9(0.1) = <b>0.19</b>!'),
])

# ══════════════════════════════════════════════════════════════
# CH 10: EXACT INFERENCE (ENUMERATION & VARIABLE ELIMINATION)
# ══════════════════════════════════════════════════════════════
head('10 | Inference in BNs  •  [63–64 Exact Inference PDFs]', 'Exact Inference: Enumeration vs Variable Elimination (Worked Factoring!)')
bullets([
    '<b>Inference by Enumeration:</b> <code>P(Q | e) = α ∑<sub>h</sub> P(Q, h, e)</code> (α = 1/Z normalizes so probs sum to 1!). Moves naively through full expression — repeats the exact same inner sums exponentially many times: <b>O(d<sup>r</sup>)</b>!',
    '<b>Variable Elimination (VE) — Push Sums Inward!</b> Example on chain <b>A → B → C → D</b>, query <b>P(D)</b>:<br/>'
    '• Naive Enumeration: <code>∑<sub>a</sub> ∑<sub>b</sub> ∑<sub>c</sub> P(a) P(b|a) P(c|b) P(d|c)</code> (computes everything together!).<br/>'
    '• VE Factored: <code>∑<sub>c</sub> P(d|c) <b>[</b> ∑<sub>b</sub> P(c|b) <b>(</b> ∑<sub>a</sub> P(a) P(b|a) <b>) ]</b></code>! Inner factor <b>f<sub>1</sub>(b) = P(b)</b> is computed ONCE in O(d<sup>2</sup>), then <b>f<sub>2</sub>(c) = P(c)</b>, then <b>P(d)</b> — <b>O(n·d<sup>2</sup>) linear time</b> instead of exponential! (Complexity depends on <b>treewidth</b> / largest intermediate factor!)'
])

# ══════════════════════════════════════════════════════════════
# CH 11: APPROXIMATE INFERENCE (SAMPLING / MCMC)
# ══════════════════════════════════════════════════════════════
head('11 | Inference in BNs  •  [65–66 Approximate Inference PDFs]', 'Prior, Rejection, Likelihood Weighting &amp; Gibbs Sampling (MCMC)')
table(
    ['Sampling Method', 'How It Works', 'Pros / Cons &amp; Bias'],
    [
        ['<b>Prior Sampling</b>', 'Sample every node top-down in topological order', 'Consistent for P(X, e), wastes samples when filtering!'],
        ['<b>Rejection Sampling</b>', 'Prior sample; <b>discard</b> if doesn’t match evidence e', 'Unbiased &amp; consistent, <b>AWFUL when P(e) is tiny!</b>'],
        ['<b>Likelihood Weighting</b>', '<b>FIX</b> evidence vars e<sub>i</sub>; weight w = <b>∏ P(e<sub>i</sub> | Pa(e<sub>i</sub>))</b>', 'Zero discarded samples! Still weak if e is <i>downstream</i>!'],
        ['<b>Gibbs Sampling (MCMC)</b>', 'Fix e; resample <b>ONE</b> hidden X<sub>i</sub> from <b>P(X<sub>i</sub> | MB(X<sub>i</sub>))</b>', 'Handles downstream evidence! Needs burn-in; correlated samples!'],
    ],
    [36*mm, 72*mm, 62*mm]
)
qbox('Annotated Notes • L29 LW &amp; Gibbs PDF (p.33–39)', [
    ('<b>[L29 p.33–34 LW Efficiency]</b> Chain DAG A→B→C→D. Which query is better for Likelihood Weighting: P(D | A) or P(A | D)? Why?',
     '<b>P(D | A)!</b> LW conditions only on <b>upstream evidence</b> (evidence A guides downstream sampling cleanly, zero wasted weight!).'),
    ('<b>[L29 p.35–36 Gibbs Validity]</b> Evidence is A = +a. Sequence 2 flips A from +a to −a; Sequence 4 flips both B and D in one step. Valid Gibbs sequences?',
     '<b>NEITHER!</b> Gibbs sampling <b>never changes evidence</b> AND updates <b>only ONE variable per step</b>!'),
    ('<b>[L29 p.37–39 LW Numeric]</b> Evidence +a, +d on A→C←B, C→D. Three samples have weights w<sub>1</sub>=0.05 (−b), w<sub>2</sub>=0.08 (−b), w<sub>3</sub>=0.08 (+b). Estimate P(−b | +a, +d).',
     '(w<sub>1</sub> + w<sub>2</sub>) / (w<sub>1</sub> + w<sub>2</sub> + w<sub>3</sub>) = (0.05 + 0.08) / (0.05 + 0.08 + 0.08) = <b>13/21 ≈ 0.619</b>!'),
])
callout(
    '✓ Quick Comparison &amp; Self-Check: Inference Method Choice',
    '• Need <b>exact</b> answer on a sparse chain/tree BN? → <b>Variable Elimination</b> (polynomial in treewidth!).<br/>'
    '• Need <b>approximate</b> answer when P(e) is tiny &amp; evidence is <b>root/upstream</b>? → <b>Likelihood Weighting</b> (zero wasted samples!).<br/>'
    '• Evidence is <b>leaf/downstream</b> (diagnostic query P(Cause | Effect))? → <b>Gibbs Sampling (MCMC)</b> using <b>P(X<sub>i</sub> | MarkovBlanket(X<sub>i</sub>))</b>!',
    'ex'
)
callout(
    'TRAP  |  Worked A* Inconsistency Counterexample (100% Verified!)',
    'Graph: <b>S→A(1), S→B(2), A→C(1), B→C(1), C→G(5)</b>. Optimal: <b>S→A→C→G = 7</b> (vs S→B→C→G = 8). True h*: S=7, A=6, B=6, C=5, G=0.<br/>'
    'Pick <b>admissible</b> h: <code>h(S)=0, h(A)=5, h(B)=0, h(C)=0, h(G)=0</code> (all ≤ h*!). Check A→C: <b>h(A)=5 &gt; c(A,C)+h(C)=1+0=1</b> ⇒ INCONSISTENT!<br/>'
    '• Trace (no reopen): Pop <b>S(0)</b> → A(f=6), B(f=2). Pop <b>B(2)</b> → C(f=3). Pop <b>C(3 &lt; 6!)</b> → G(f=8) &amp; <b>closes C at g=3!</b> Pop <b>A(6)</b> → ignores C (already closed!). Pop <b>G(8)</b> → <b>returns 8 instead of 7!</b> (Fix: consistent h or reopen closed nodes!)',
    'trap'
)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# CH 12: 1-PAGE RAPID-REVISION CHEAT SHEET
# ══════════════════════════════════════════════════════════════
head('12 | Rapid Revision  •  30 Min Before Mock', 'Artificial Intelligence — Master Cheat-Sheet &amp; Top 12 GATE Traps')
table(
    ['Topic', 'Must-Remember Rule / Formula', 'Instant Trap Check'],
    [
        ['Prop Logic', 'p→q ≡ ¬p∨q ≡ ¬q→¬p; ¬(p→q) ≡ p∧¬q', '→, ↑, ↓ NOT associative! “P only if Q” = P→Q!'],
        ['Resolution', 'Valid α ⇔ ¬α Unsat (derive □)', 'CNF: elim ↔, →; push ¬; dist ∨ over ∧!'],
        ['FOL Translate', '<b>∀ pairs with →</b>  |  <b>∃ pairs with ∧</b>', '∀(P∨Q) ≢ ∀P∨∀Q! ∃(P∧Q) ≢ ∃P∧∃Q!'],
        ['Unify / Skolem', 'MGU w/ occurs-check; ∃ inside ∀ → f(∀-vars)', 'UNIFY(x, f(x)) FAILS (infinite term)!'],
        ['Uninformed', 'IDS: O(b<sup>d</sup>) time, O(bd) space; Bi: O(b<sup>d/2</sup>)', 'UCS +c per edge CAN change optimal path!'],
        ['A* Search', 'f = g + h; Cons: h(n) ≤ c(n,n′)+h(n′)', 'Consistent ⇒ Admissible! Graph search needs Consistent!'],
        ['Alpha-Beta', 'Prune iff <b>α ≥ β</b>; best order O(b<sup>m/2</sup>)', 'Equality α = β ALSO prunes! Root value unchanged!'],
        ['Bayes Nets', 'P(X<sub>1..n</sub>) = ∏ P(X<sub>i</sub> | Pa(X<sub>i</sub>))', 'MB(X) = Parents ∪ Children ∪ Co-parents!'],
        ['d-Separation', 'Chain/Fork blocked if mid obs; Collider ACTIVE if obs', 'Descendant of collider obs ⇒ STILL active!'],
        ['Inference', 'VE pushes ∑ inward; LW w = ∏ P(e<sub>i</sub>|Pa)', 'Gibbs: never flip evidence; 1 var per step!'],
    ],
    [28*mm, 74*mm, 68*mm]
)

h2('Top 12 Last-Minute GATE AI Traps')
bullets([
    '<b>1.</b> <b>“P only if Q”</b>, <b>“P is sufficient for Q”</b>, <b>“Q is necessary for P”</b> ALL mean <b><code>P → Q</code></b> (NOT <code>Q → P</code>!).',
    '<b>2.</b> <b><code>¬(p → q)</code></b> is <b><code>p ∧ ¬q</code></b> (NOT <code>p → ¬q</code>!). Implication is FALSE <i>only</i> when p=T, q=F!',
    '<b>3.</b> <b><code>∀x (P(x) → Q(x))</code></b> is valid for “All P are Q”; using <code>∧</code> says every object in the universe is P!',
    '<b>4.</b> <b><code>∃x (P(x) ∧ Q(x))</code></b> is valid for “Some P is Q”; using <code>→</code> is vacuously true on any non-P!',
    '<b>5.</b> <b>Domain matters:</b> <code>∀x ∃y (y<sup>2</sup> = x)</code> is <b>FALSE over ℝ</b>, <b>TRUE over ℂ</b>!',
    '<b>6.</b> <b>Skolemization:</b> <code>∃</code> inside <code>∀x</code> becomes a <b>function <code>f(x)</code></b>, NOT a constant <code>c</code>!',
    '<b>7.</b> <b>State space ≠ Search tree:</b> Finite state space with cycles = <b>infinite search tree</b> in Tree Search!',
    '<b>8.</b> <b>Star graph BFS count (GATE DA 2024):</b> Center + 4 leaves = 4! + 4×3! = <b>48</b>!',
    '<b>9.</b> <b>UCS edge shift:</b> Adding +c to every edge favors paths with <i>fewer edges</i> (changes optimal path!); multiplying by +c doesn’t!',
    '<b>10.</b> <b>A* Graph Search</b> needs a <b>Consistent</b> heuristic (triangle inequality); Admissible alone suffices only for Tree Search!',
    '<b>11.</b> <b>d-Separation:</b> Unobserved collider blocks path; observing collider OR ANY of its descendants <b>opens</b> it!',
    '<b>12.</b> <b>Likelihood Weighting</b> struggles with downstream evidence — <b>Gibbs sampling</b> handles it using Markov Blanket!',
])

callout(
    'Source Traceability &amp; Verification',
    'Deep Hinglish textbook built from GO Classes AI annotated PDFs (<b>notes/ai/</b> 66 lectures incl. HW3 Prop Logic, HW1 FOL, L17 GATE DA 2024 Search, L25 Adversarial / UGC NET, L10 d-Separation CMU/Berkeley, L29 LW/Gibbs) + Toppers’ Notes (AIR 2, 6, 19). Parameter count (1023 vs 34), BFS count (48), Berkeley (0.19), LW (13/21 ≈ 0.619), and Alpha-Beta trace verified!',
    'info'
)

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=15*mm, bottomMargin=19*mm,
    title='GATE DA Artificial Intelligence — Deep Hinglish Textbook', author='GATE DA Study Notes'
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print('BUILT OK ->', OUT, '| bytes:', OUT.stat().st_size)
