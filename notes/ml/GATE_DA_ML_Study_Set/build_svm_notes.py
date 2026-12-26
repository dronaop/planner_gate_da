from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, KeepTogether, HRFlowable, Image as RLImage
from reportlab.graphics.shapes import Drawing, Line, String, Circle, Polygon, Rect
from reportlab.pdfgen.canvas import Canvas
import os

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
OUT=os.path.join(ROOT,'notes/ml/GATE_DA_ML_Study_Set/03_Support_Vector_Machines.pdf')
font='/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
pdfmetrics.registerFont(TTFont('ArialU',font))
pdfmetrics.registerFont(TTFont('ArialUB','/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
navy=colors.HexColor('#17324D'); teal=colors.HexColor('#087E8B'); pale=colors.HexColor('#EAF3F7'); gold=colors.HexColor('#FFF2CC'); ink=colors.HexColor('#263238'); gray=colors.HexColor('#5B6870'); red=colors.HexColor('#B23A48'); green=colors.HexColor('#29734A')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleX',fontName='ArialUB',fontSize=23,leading=27,textColor=navy,alignment=TA_CENTER,spaceAfter=8))
styles.add(ParagraphStyle(name='SubX',fontName='ArialU',fontSize=10,leading=14,textColor=gray,alignment=TA_CENTER,spaceAfter=12))
styles.add(ParagraphStyle(name='H1X',fontName='ArialUB',fontSize=16,leading=20,textColor=navy,spaceBefore=2,spaceAfter=8,keepWithNext=True))
styles.add(ParagraphStyle(name='H2X',fontName='ArialUB',fontSize=11.5,leading=15,textColor=teal,spaceBefore=7,spaceAfter=4,keepWithNext=True))
styles.add(ParagraphStyle(name='BodyX',fontName='ArialU',fontSize=9.2,leading=13.1,textColor=ink,spaceAfter=5))
styles.add(ParagraphStyle(name='SmallX',fontName='ArialU',fontSize=8,leading=10.5,textColor=gray,spaceAfter=3))
styles.add(ParagraphStyle(name='FormulaX',fontName='ArialUB',fontSize=10,leading=14,textColor=navy,alignment=TA_CENTER,spaceBefore=4,spaceAfter=6))
styles.add(ParagraphStyle(name='BoxX',fontName='ArialU',fontSize=9,leading=12.5,textColor=ink,spaceAfter=0))
styles.add(ParagraphStyle(name='CellX',fontName='ArialU',fontSize=7.6,leading=10,textColor=ink))
styles.add(ParagraphStyle(name='CellHeadX',fontName='ArialUB',fontSize=7.6,leading=10,textColor=colors.white))
P=lambda s,st='BodyX': Paragraph(s,styles[st])
story=[]
def box(text,bg=pale):
 t=Table([[P(text,'BoxX')]],colWidths=[168*mm]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),bg),('BOX',(0,0),(-1,-1),.5,colors.HexColor('#C6D8E0')),('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));return t
def bullets(items):
 for s in items: story.append(P('• '+s))
def pagehead(kicker,title):
 story.append(P(kicker.upper(),'SmallX'));story.append(P(title,'H1X'));story.append(HRFlowable(width='100%',thickness=1,color=colors.HexColor('#D5E0E5'),spaceAfter=8))
def footer(c,doc):
 c.saveState(); w,h=A4;c.setStrokeColor(colors.HexColor('#D8E1E5'));c.line(20*mm,15*mm,w-20*mm,15*mm);c.setFont('ArialU',8);c.setFillColor(gray);c.drawString(20*mm,10*mm,'SVM | L22 - L24 Part B | Machine Learning');c.drawRightString(w-20*mm,10*mm,str(doc.page));c.restoreState()

# Page 1
story += [Spacer(1,12*mm),P('Support Vector Machines','TitleX'),P('SVM ko intuition se samjho, phir equations ko jodo','SubX'),box('<b>Is chapter ka seedha sawaal:</b> do classes ke beech kaunsi decision boundary choose karein? SVM aisi boundary choose karta hai jiske aas-paas ka <b>safe gap (margin) maximum</b> ho. Agar data perfectly separate na ho, to kuch violations allow karta hai aur unki cost C se control hoti hai.',gold),Spacer(1,6)]
story.append(P('Ek chhota mental picture','H2X'))
story.append(P('Socho red aur blue points ko ek ruler se alag karna hai. Kai rulers dono groups ko alag kar sakte hain. SVM un rulers mein se woh leta hai jiske dono taraf ke sabse nazdeek points tak ka gap sabse bada ho. Isse chhote data changes par boundary zyada stable rehti hai.'))
story.append(P('Road analogy','H2X'))
story.append(P('Beech ki line decision boundary hai. Uske dono taraf margin ki rails hain. SVM road ko jitna wide bana sakta hai banata hai, lekin hard-margin mein har point ko apni sahi side ki rail ke bahar rehna padta hai. Rails ko touch karne wale ya andar aane wale important points ko <b>support vectors</b> kehte hain.'))
# diagram
D=Drawing(440,115)
D.add(Line(30,18,410,88,strokeColor=navy,strokeWidth=2));D.add(Line(30,0,410,70,strokeColor=teal,strokeWidth=1.4));D.add(Line(30,36,410,106,strokeColor=teal,strokeWidth=1.4))
for x,y in [(95,48),(170,40),(225,60),(290,50)]: D.add(Circle(x,y,5,fillColor=colors.HexColor('#D95D39'),strokeColor=colors.white));
for x,y in [(95,18),(170,26),(245,10),(320,22)]: D.add(Circle(x,y,5,fillColor=colors.HexColor('#277DA1'),strokeColor=colors.white));
D.add(String(300,99,'decision boundary',fontName='ArialU',fontSize=8,fillColor=navy));D.add(String(300,74,'margin rail',fontName='ArialU',fontSize=8,fillColor=teal));D.add(String(180,90,'support vectors',fontName='ArialU',fontSize=8,fillColor=gray));
story += [D,P('Orange aur blue points do classes hain. Teal rails beech ki boundary se equal distance par hain. Boundary ka angle uske normal vector w se set hota hai.','SmallX'),P('Roadmap','H2X')]
story.append(box('<b>L22:</b> geometry + hard margin + dual/KKT &nbsp;&nbsp; <b>L23:</b> soft margin &nbsp;&nbsp; <b>L24 / Part B:</b> C, hinge loss, optimization. Pehle picture samjho; har formula usi picture ka algebraic version hai.'))
story.append(PageBreak())

# Page 2
pagehead('01 | L22','Boundary, distance aur margin')
story.append(P('1. Boundary ka equation','H2X'))
story.append(P('Binary labels y<sub>i</sub> ∈ {+1, −1} ke liye linear boundary:'))
story.append(P('w<super>T</super> x + b = 0','FormulaX'))
bullets(['w boundary ka perpendicular (normal) vector hai; iski direction boundary ki orientation batati hai.','b intercept hai; yeh boundary ko parallel shift karta hai.','Prediction: ŷ = sign(w<super>T</super> x + b). Score positive ho to +1, negative ho to −1.'])
story.append(P('2. Score aur actual distance alag cheezein hain','H2X'))
story.append(P('f(x)=w<super>T</super> x+b ko signed score samjho. Boundary se perpendicular distance nikalne ke liye w ki length se divide karna padta hai:'))
story.append(P('signed distance = (w<super>T</super> x+b) / ‖w‖ &nbsp;&nbsp; |distance| = |w<super>T</super> x+b| / ‖w‖','FormulaX'))
story.append(P('Isliye raw score ko distance mat samajhna: w ko 10 guna karoge to score 10 guna hoga, par line aur real distance wahi rahenge.'))
story.append(P('3. Scale fix karne se margin ka formula aata hai','H2X'))
story.append(P('w,b ko same positive factor se multiply karne par boundary nahi badalti. SVM is free scaling ko fix karta hai: closest points ka functional score ±1 rakhta hai. Tab teen parallel lines hoti hain:'))
story.append(P('w<super>T</super> x+b=0  (decision boundary) &nbsp;&nbsp; ; &nbsp;&nbsp; w<super>T</super> x+b=±1  (margin rails)','FormulaX'))
story.append(P('Ek rail se center line ka perpendicular gap 1/‖w‖ hota hai. Dono rails ke beech total margin:'))
story.append(P('Margin = 2 / ‖w‖','FormulaX'))
story.append(box('<b>Yaad rakhne ka shortcut:</b> w bada → rails paas → margin chhota. w chhota → rails door → margin bada. Isliye maximum margin paane ke liye ‖w‖ minimize karte hain.',gold))
story.append(P('Hard-margin primal','H2X'))
story.append(P('Har point sahi side par aur rail ke bahar ho: y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b) ≥ 1. Product form dono classes ko ek hi inequality mein likh deta hai.'))
story.append(P('min<sub>w,b</sub>  ½ ‖w‖<super>2</super> &nbsp;&nbsp; subject to &nbsp;&nbsp; y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b) ≥ 1 for every i','FormulaX'))
story.append(P('½ constant derivative ko clean banata hai; square root hata kar convex quadratic objective milta hai. Yeh margin maximize karne ke equivalent hai.','SmallX'))
story.append(PageBreak())

# Page3
pagehead('02 | L22','Optimization se support vectors tak')
story.append(P('Constraints batate hain har point ko kahan rehna hai. Lagrange multipliers α<sub>i</sub> batate hain kaunsa constraint optimum par active / important bana. Har α<sub>i</sub> ≥ 0.'))
story.append(P('Lagrangian','H2X'))
story.append(P('L = ½ ‖w‖<super>2</super> − ∑<sub>i</sub> α<sub>i</sub> [ y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b) − 1 ]','FormulaX'))
story.append(P('Stationarity: L ko w aur b se differentiate karke zero karte hain','H2X'))
story.append(P('∂L/∂w=0  →  w = ∑<sub>i</sub> α<sub>i</sub> y<sub>i</sub> x<sub>i</sub> &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ∂L/∂b=0  →  ∑<sub>i</sub> α<sub>i</sub> y<sub>i</sub>=0','FormulaX'))
story.append(P('Pehla result kehta hai final w training points ka weighted combination hai. Jinke α<sub>i</sub>=0, un points ka w mein koi contribution nahi.'))
story.append(P('KKT complementary slackness: active constraint ka matlab','H2X'))
story.append(P('α<sub>i</sub> [ y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b)−1 ]=0','FormulaX'))
story.append(P('Do factors ka product zero hai: ya α<sub>i</sub>=0 (point margin se bahar, uska constraint loose), ya point margin par hai (constraint tight). Isliye positive α wale points support vectors hote hain. Margin par kuch points ka α zero bhi ho sakta hai; “margin par hai” aur “α zaroor positive hai” har case mein equivalent nahi.'))
story.append(P('Hard-margin dual','H2X'))
story.append(P('max<sub>α</sub>  ∑<sub>i</sub> α<sub>i</sub> − ½ ∑<sub>i</sub>∑<sub>j</sub> α<sub>i</sub>α<sub>j</sub> y<sub>i</sub> y<sub>j</sub> (x<sub>i</sub><super>T</super> x<sub>j</sub>) &nbsp;&nbsp; s.t. α<sub>i</sub>≥0, ∑<sub>i</sub> α<sub>i</sub> y<sub>i</sub>=0','FormulaX'))
story.append(P('Dual mein x<sub>i</sub> sirf dot products x<sub>i</sub><super>T</super> x<sub>j</sub> se aate hain. Isi wajah se baad mein kernel trick possible hoti hai: dot product ko feature-space similarity se replace karte hain.'))
story.append(box('<b>Prediction:</b> w ko expand karo, phir test point x ke saath dot product lo: ŷ = sign(Σ over support vectors α<sub>i</sub> y<sub>i</sub> (x<sub>i</sub><super>T</super>x) + b). Decision ko support vectors hi define karte hain.'))
story.append(P('b kaise milega? Kisi support vector x<sub>s</sub> par y<sub>s</sub>(w<super>T</super> x<sub>s</sub>+b)=1 hota hai. Isliye b = y<sub>s</sub> − w<super>T</super> x<sub>s</sub>. Soft-margin mein reliable choice aam taur par 0&lt;α<sub>s</sub>&lt;C wale points hain.'))
story.append(PageBreak())

# Added derivation page: primal -> dual, all KKT conditions
pagehead('02A | L22, step by step','Dual problem kahan se aata hai?')
story.append(P('Lagrangian ko expand karo. Multipliers α<sub>i</sub> constraints ke saath judte hain; stationarity use karke w,b hata dete hain. Isse problem sirf α variables mein bachti hai.','BodyX'))
story.append(P('L = ½‖w‖<super>2</super> - ∑<sub>i</sub> α<sub>i</sub>[y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b)-1]','FormulaX'))
story.append(P('Expand: L = ½‖w‖<super>2</super> - w<super>T</super> ∑<sub>i</sub>(α<sub>i</sub> y<sub>i</sub> x<sub>i</sub>) - b ∑<sub>i</sub>(α<sub>i</sub> y<sub>i</sub>) + ∑<sub>i</sub> α<sub>i</sub>.','FormulaX'))
story.append(P('Stationarity se w=∑<sub>i</sub> α<sub>i</sub> y<sub>i</sub> x<sub>i</sub>, aur ∑<sub>i</sub> α<sub>i</sub> y<sub>i</sub>=0. Inhe L mein substitute karo:','BodyX'))
story.append(P('L = ∑<sub>i</sub> α<sub>i</sub> - ½ ||∑<sub>i</sub> α<sub>i</sub> y<sub>i</sub> x<sub>i</sub>||<super>2</super>','FormulaX'))
story.append(P('Norm ko dot products mein kholne par dual milta hai: max<sub>α</sub> ∑<sub>i</sub> α<sub>i</sub> - ½ ∑<sub>i</sub> ∑<sub>j</sub> α<sub>i</sub> α<sub>j</sub> y<sub>i</sub> y<sub>j</sub> (x<sub>i</sub><super>T</super> x<sub>j</sub>), subject to α<sub>i</sub>≥0 and ∑<sub>i</sub> α<sub>i</sub> y<sub>i</sub>=0.','FormulaX'))
story.append(P('KKT ko poora yaad rakho','H2X'))
rows=[[P('Condition','CellHeadX'),P('Iska matlab SVM mein','CellHeadX')],
[P('Primal feasibility','CellX'),P('y<sub>i</sub> f(x<sub>i</sub>)≥1 har training point ke liye','CellX')],
[P('Dual feasibility','CellX'),P('α<sub>i</sub>≥0','CellX')],
[P('Stationarity','CellX'),P('w=sum α<sub>i</sub> y<sub>i</sub> x<sub>i</sub>; sum α<sub>i</sub> y<sub>i</sub>=0','CellX')],
[P('Complementary slackness','CellX'),P('α<sub>i</sub> [y<sub>i</sub> f(x<sub>i</sub>)-1]=0','CellX')]]
t=Table(rows,colWidths=[43*mm,125*mm],repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#B9C9D1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale])]))
story.append(t)
story.append(P('α<sub>i</sub> ko “point i ka influence knob” samajh sakte ho. α=0 ho to point optimum line ko push nahi kar raha. α>0 ho to uska constraint active hai aur point margin boundary par hota hai. Isliye prediction sparse hoti hai.','BodyX'))
story.append(box('<b>Lecture reference ka extra point:</b> Dual aur prediction dono data ko x<sub>i</sub><super>T</super> x<sub>j</sub> / x<sub>i</sub><super>T</super> x ke through dekhte hain. Isi dot-product form ko baad mein kernel K(x<sub>i</sub>,x<sub>j</sub>) se replace kiya ja sakta hai; kernel SVM is lecture range ka extension hai, yahan sirf connection note kiya hai.',gold))
story.append(PageBreak())

# Page 4
pagehead('03 | Worked example','Geometry aur dual ek hi jawab dete hain')
story.append(P('Data: x<sub>1</sub>=(0,0), y<sub>1</sub>=−1; x<sub>2</sub>=(2,2), y<sub>2</sub>=+1; x<sub>3</sub>=(4,4), y<sub>3</sub>=+1. Pehla negative point aur nearest positive point x<sub>2</sub> limiting pair hain.'))
story.append(P('Step 1: Geometry se boundary','H2X'))
bullets(['Limiting points ko jodne wali direction (2,2) hai, to normal w isi direction mein hoga.','Dono limiting points ke beech midpoint (1,1) hai; isi se guzarti boundary x<sub>1</sub>+x<sub>2</sub>−2=0.','Canonical rails ±1 par lane ke liye equation ko 2 se divide karo: w=(0.5,0.5), b=−1.'])
story.append(P('Check: x<sub>1</sub> ka score −1 (negative rail), x<sub>2</sub> ka score +1 (positive rail), x<sub>3</sub> ka score 3 (rail ke bahar). To x<sub>1</sub>,x<sub>2</sub> support vectors; x<sub>3</sub> nahi.'))
story.append(P('Margin = 2/‖w‖ = 2/√(0.5) = 2√2.','FormulaX'))
story.append(P('Step 2: Dual se check','H2X'))
story.append(P('x<sub>3</sub> margin ke bahar hai, so α<sub>3</sub>=0. Equality constraint Σ α<sub>i</sub> y<sub>i</sub>=0 se α<sub>1</sub>=α<sub>2</sub>=a. Do points ke beech squared distance ||x<sub>2</sub>−x<sub>1</sub>||<super>2</super>=8. Dual objective reduce hota hai:'))
story.append(P('2a − ½ (8a<super>2</super>) = 2a − 4a<super>2</super>. &nbsp; Derivative 2−8a=0 → a=1/4.','FormulaX'))
story.append(P('Ab w=Σα<sub>i</sub> y<sub>i</sub> x<sub>i</sub> = 1/4(−1)(0,0)+1/4(1)(2,2)=(0.5,0.5). Aur b=1−w<super>T</super>(2,2)=−1. Geometry wala answer hi mila.'))
story.append(box('<b>Exam mein approach:</b> Agar 2D picture simple ho to geometry se candidate line nikalo, phir canonical scaling se ±1 banao. Dual se α aur support-vector status verify karo.'))
story.append(PageBreak())

# Page5
pagehead('04 | L23-L24','Soft margin: har data perfectly separable nahi hota')
story.append(P('Ek outlier hard-margin line ko bahut tilt kar sakta hai, ya hard-margin problem infeasible ho sakti hai. Slack variable ξ<sub>i</sub> har point ki margin violation measure karta hai.'))
story.append(P('Soft-margin primal','H2X'))
story.append(P('min<sub>w,b,ξ</sub>  ½ ‖w‖<super>2</super> + C ∑<sub>i</sub> ξ<sub>i</sub>','FormulaX'))
story.append(P('subject to &nbsp; y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b) ≥ 1−ξ<sub>i</sub>, &nbsp; ξ<sub>i</sub>≥0','FormulaX'))
story.append(P('ξ ko minimum rakhne par ξ<sub>i</sub>=max(0,1−y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b)). Matlab margin se bahar ξ=0; margin ke andar jitna ghuse, utna slack. Wrong side par ξ≥1.'))
rows=[[P(x,'CellHeadX') for x in ['Score m<sub>i</sub>=y<sub>i</sub> f(x<sub>i</sub>)','Slack ξ<sub>i</sub>','Matlab','Dual α<sub>i</sub> (usual KKT case)']],
[P('m<sub>i</sub> > 1','CellX'),P('0','CellX'),P('Safe, margin ke bahar','CellX'),P('α<sub>i</sub>=0','CellX')],
[P('m<sub>i</sub> = 1','CellX'),P('0','CellX'),P('Margin par','CellX'),P('0≤α<sub>i</sub>≤C; positive ho sakta hai','CellX')],
[P('0 &lt; m<sub>i</sub> &lt; 1','CellX'),P('0 &lt; ξ<sub>i</sub> &lt; 1','CellX'),P('Sahi side par, par margin ke andar','CellX'),P('α<sub>i</sub>=C','CellX')],
[P('m<sub>i</sub> ≤ 0','CellX'),P('ξ<sub>i</sub> ≥ 1','CellX'),P('Boundary par ya misclassified','CellX'),P('α<sub>i</sub>=C','CellX')]]
t=Table(rows,colWidths=[36*mm,22*mm,60*mm,50*mm],repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#B9C9D1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale])]))
story += [t,Spacer(1,7),P('C ka role: margin kitna wide banane ki koshish karni hai vs violations kitni sakhti se punish karni hain','H2X')]
story.append(P('<b>C bada:</b> violations mehengi → training points ko fit karne ka pressure zyada; margin relatively chhota / violations kam ho sakti hain. Outliers ke liye sensitive, overfit ka risk badh sakta hai. <b>C chhota:</b> violations sasti → wider margin tolerate hota hai; bias badh sakta hai.'))
story.append(P('Soft-margin dual mein objective hard-margin jaisa hi hai; bas 0≤α<sub>i</sub>≤C. KKT mein α cap C se aata hai.','SmallX'))
story.append(P('<b>Toppers’ Notes Exam Traps:</b> (1) <b>Margin-point trap:</b> agar koi point margin line m<sub>i</sub> = 1 par lie kare, tab bhi uska α<sub>i</sub> = 0 ho sakta hai (zaroori nahi ki har margin point SV ho; par agar α<sub>i</sub> &gt; 0 hai to woh zaroor margin/violation SV hai!). (2) <b>SVM LOOCV Bound:</b> N samples aur k support vectors hone par Leave-One-Out CV error E<sub>CV</sub> ≤ <b>k / N</b>, kyunki kisi non-SV ko hatane se hyperplane bilkul nahi badalta!','BodyX'))
story.append(PageBreak())

# Added soft-margin KKT page
pagehead('04A | L23-L24','Soft-margin KKT: α, C aur slack ka connection')
story.append(P('Soft primal mein ξ<sub>i</sub>≥0 bhi optimization variable hai. Is constraint ka apna multiplier μ<sub>i</sub>≥0 hota hai. Lagrangian:','BodyX'))
story.append(P('L = ½‖w‖<super>2</super> + C ∑<sub>i</sub> ξ<sub>i</sub> - ∑<sub>i</sub> α<sub>i</sub>[y<sub>i</sub> f(x<sub>i</sub>)-1+ξ<sub>i</sub>] - ∑<sub>i</sub> μ<sub>i</sub> ξ<sub>i</sub>','FormulaX'))
story.append(P('ξ<sub>i</sub> se derivative: C-α<sub>i</sub>-μ<sub>i</sub>=0, ya α<sub>i</sub>+μ<sub>i</sub>=C. Since μ<sub>i</sub>≥0, isliye α<sub>i</sub>≤C. Dono sides mila kar 0≤α<sub>i</sub>≤C milta hai.','FormulaX'))
story.append(P('KKT cases ko margin score m<sub>i</sub>=y<sub>i</sub> f(x<sub>i</sub>) se padho','H2X'))
rows=[[P('Margin score m<sub>i</sub>','CellHeadX'),P('Slack ξ<sub>i</sub>','CellHeadX'),P('α<sub>i</sub>','CellHeadX'),P('Point ka status','CellHeadX')],
[P('m<sub>i</sub>&gt;1','CellX'),P('0','CellX'),P('0','CellX'),P('Margin ke bahar, safe','CellX')],
[P('m<sub>i</sub>=1','CellX'),P('0','CellX'),P('0 se C tak','CellX'),P('Exactly margin par; α positive ho bhi sakta hai, zero bhi','CellX')],
[P('m<sub>i</sub>&lt;1','CellX'),P('1-m<sub>i</sub> > 0','CellX'),P('C','CellX'),P('Margin violate karta hai; wrong side ho to misclassified','CellX')]]
t=Table(rows,colWidths=[29*mm,31*mm,27*mm,81*mm],repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#B9C9D1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale])]))
story.append(t)
story.append(Spacer(1,7))
story.append(P('α<sub>i</sub>&gt;0 ko support-vector criterion maano. 0&lt;α<sub>i</sub>&lt;C ho to ξ=0 aur point exactly margin par hota hai; is case mein y<sub>i</sub> f(x<sub>i</sub>)=1 use karke b nikal sakte ho. α<sub>i</sub>=C par point margin ke andar ya wrong side par ho sakta hai, isliye y<sub>i</sub> f(x<sub>i</sub>)=1 assume mat karo. α<sub>i</sub>=C aur m<sub>i</sub>=1 boundary case bhi possible hai.','BodyX'))
story.append(P('Ek candidate line se slack kaise read karein?','H2X'))
story.append(P('Sirf classification map dekhne ke liye f(x)=x lo (yeh example optimal model solve karne ka claim nahi karta). Points ka margin score m=yf(x):','BodyX'))
rows=[[P('x, y','CellHeadX'),P('m=yf(x)','CellHeadX'),P('ξ=max(0,1-m)','CellHeadX'),P('Samajh','CellHeadX')],
[P('−2, −1','CellX'),P('2','CellX'),P('0','CellX'),P('Correct, margin ke bahar','CellX')],
[P('−1, −1','CellX'),P('1','CellX'),P('0','CellX'),P('Correct, margin par','CellX')],
[P('0.5, +1','CellX'),P('0.5','CellX'),P('0.5','CellX'),P('Correct, lekin margin ke andar','CellX')],
[P('−0.5, +1','CellX'),P('−0.5','CellX'),P('1.5','CellX'),P('Wrong side; slack 1 se bada','CellX')]]
t=Table(rows,colWidths=[32*mm,32*mm,49*mm,55*mm],repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#B9C9D1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale])]))
story.append(t)
story.append(box('<b>Professor ke common question types:</b> point kis region mein hai? ξ kya hai? α kis range mein? support vector count kya hai? Aise sawaalon mein pehle m=yf(x) calculate karo; phir table dekho.',gold))
story.append(PageBreak())

# Page6
pagehead('05 | L24 Part B','Hinge loss: slack ko ek line mein likho')
story.append(P('Margin score m=y(w<super>T</super> x+b) dekho. Sahi prediction ke liye m>0 chahiye; SVM ka stricter target m≥1 hai. Hinge loss isi margin target ko penalize karta hai:'))
story.append(P('Hinge loss ℓ(m) = max(0, 1−m)','FormulaX'))
story.append(P('Agar m≥1, loss zero. Agar m<1, jitna margin target se neeche utna loss. Isliye hinge loss ke saath training objective bilkul soft-margin objective ban jaata hai:'))
story.append(P('J(w,b)=½ ‖w‖<super>2</super> + C ∑<sub>i</sub> max(0, 1−y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b))','FormulaX'))
story.append(P('Yahan max term exactly optimal slack ξ<sub>i</sub> hai. Constraints eliminate karne se constrained problem unconstrained form mein likh diya.'))
# loss chart
D=Drawing(440,145);D.add(Line(45,25,410,25,strokeColor=gray));D.add(Line(45,25,45,125,strokeColor=gray));D.add(Line(45,105,200,25,strokeColor=teal,strokeWidth=3));D.add(Line(200,25,400,25,strokeColor=teal,strokeWidth=3));D.add(Line(45,105,136,105,strokeColor=colors.HexColor('#E6A23C'),strokeWidth=1.5,dashArray=[4,3]));D.add(Line(136,105,136,25,strokeColor=colors.HexColor('#E6A23C'),strokeWidth=1.5,dashArray=[4,3]));D.add(Line(136,25,400,25,strokeColor=colors.HexColor('#E6A23C'),strokeWidth=1.5,dashArray=[4,3]));D.add(Line(200,16,200,34,strokeColor=red));D.add(String(194,7,'m=1',fontName='ArialU',fontSize=8,fillColor=red));D.add(String(130,7,'m=0',fontName='ArialU',fontSize=8,fillColor=colors.HexColor('#B07820')));D.add(String(400,9,'m',fontName='ArialU',fontSize=9,fillColor=gray));D.add(String(10,111,'loss',fontName='ArialU',fontSize=9,fillColor=gray));D.add(String(60,83,'hinge: max(0, 1-m)',fontName='ArialU',fontSize=8,fillColor=teal));D.add(String(235,48,'0-1 loss (step)',fontName='ArialU',fontSize=8,fillColor=colors.HexColor('#B07820')));D.add(String(205,115,'hinge kink',fontName='ArialU',fontSize=8,fillColor=red));
story += [D,P('Hinge loss convex hai aur 0-1 classification loss ka upper bound hai. m=1 par kink (not differentiable) hai; wahan subgradient use karte hain.','SmallX')]
story.append(P('Subgradient: kab update hota hai?','H2X'))
story.append(P('Ek point ka margin m<sub>i</sub>=y<sub>i</sub>(w<super>T</super> x<sub>i</sub>+b). Agar m<sub>i</sub>&gt;1, hinge loss zero: us point se hinge ka gradient nahi. Agar m<sub>i</sub>&lt;1, point violation kar raha hai; loss ka gradient active hai.'))
story.append(P('Batch objective J above ke liye, margin violate karne wale points (m<sub>i</sub>&lt;1) par sum lo: &nbsp; ∂J/∂w = w − C Σ y<sub>i</sub>x<sub>i</sub>; &nbsp; ∂J/∂b = −C Σ y<sub>i</sub>.','FormulaX'))
story.append(P('Kink m=1 par zero aur active-side gradient ke beech ka koi valid subgradient liya ja sakta hai. Stochastic implementations objective ko average/scale kar sakti hain, isliye update mein C ka factor convention ke mutabik badal sakta hai.','SmallX'))
story.append(box('<b>Intuition:</b> hinge loss sirf un points ko push karti hai jo margin ke andar hain. Jo points safe gap ke bahar hain unka loss zero; isi se final boundary ko define karne wale support vectors bachte hain.'))
story.append(PageBreak())

# Page7
pagehead('06 | Revision','Ek nazar mein: formulas, traps, solve karne ka flow')
story.append(P('Formula chain','H2X'))
for s in ['Boundary: f(x)=w<super>T</super> x+b; predict sign(f(x)).','Distance: |f(x)|/‖w‖. Canonical rails f(x)=±1.','Margin width: 2/‖w‖. Hard-margin: min ½‖w‖<super>2</super> s.t. y<sub>i</sub> f(x<sub>i</sub>)≥1.','Stationarity: w=Σα<sub>i</sub> y<sub>i</sub> x<sub>i</sub>; Σα<sub>i</sub> y<sub>i</sub>=0. Hard dual: α<sub>i</sub>≥0.','Soft primal: min ½‖w‖<super>2</super>+CΣξ<sub>i</sub>; y<sub>i</sub> f(x<sub>i</sub>)≥1−ξ<sub>i</sub>; ξ<sub>i</sub>≥0.','Soft dual: hard dual + box constraint 0≤α<sub>i</sub>≤C.','Hinge: max(0,1−y<sub>i</sub> f(x<sub>i</sub>)); equals minimum feasible slack.']: story.append(P('• '+s))
story.append(P('Common traps','H2X'))
bullets(['b regularize nahi hota standard SVM objective mein; penalty ‖w‖<super>2</super> par hai.','Support vector ka robust criterion α<sub>i</sub>>0 hai. Margin par hona α<sub>i</sub> positive hone ki guarantee nahi deta (degenerate cases).','Soft margin mein 0&lt;α<sub>i</sub>&lt;C wale points se b nikalna useful hai; α<sub>i</sub>=C points margin violate kar sakte hain, isliye un par y<sub>i</sub> f(x<sub>i</sub>)=1 lagana galat hoga.','Σξ<sub>i</sub> training mistakes ki exact count nahi; yeh upper bound hai. ξ=0.4 wale points bhi correctly classified ho sakte hain.','Asymmetric C<sub>+</sub>, C<sub>−</sub>: agar C<sub>+</sub> badhao (C<sub>−</sub> fixed), positive errors mehengi hoti hain, to boundary negative class ki taraf shift hoti hai.','Naya feature add karne par ‖w<sub>new</sub>‖ ≤ ‖w<sub>old</sub>‖ (hard margin same ya wide hoga, shrink nahi). R<super>d</super> mein SVs d+1 se zyada (up to all n points) ho sakte hain.','C convention objective ke saath padho. Agar loss ka average use hua ho to C/λ ka mapping badal sakta hai.','Feature scales alag hon to large-scale feature dominate kar sakta hai; training features ko scale karna generally zaroori hai.'])
story.append(P('Exam solve flow','H2X'))
story.append(box('<b>1</b> Labels ko ±1 format mein rakho. &nbsp; <b>2</b> f(x)=w<super>T</super>x+b likho. &nbsp; <b>3</b> Hard/soft margin pehchano. &nbsp; <b>4</b> Hard case mein closest points se geometry ya dual solve karo. &nbsp; <b>5</b> α, support vectors, b aur margin check karo. &nbsp; <b>6</b> Soft case mein ξ aur C; hinge question mein m=yf(x) nikaal kar max(0,1−m) lagao.'))
story.append(Spacer(1,5));story.append(P('C aur λ ka relation (sirf objective convention dhyan se):','H2X'))
story.append(P('Agar J = ½‖w‖<super>2</super> + C ∑<sub>i</sub> hinge<sub>i</sub> ko divide karke average-loss form 1/n ∑<sub>i</sub> hinge<sub>i</sub> + λ‖w‖<super>2</super> likho, to λ=1/(2nC). Dusri books factor ½ ya loss-sum convention badalti hain; formula yaad karne se pehle objective compare karo.','BodyX'))
story.append(P('Syllabus boundary','H2X'))
story.append(P('Yeh notes L22-L24 Part B ke binary linear SVM concepts aur un lectures ke question patterns cover karte hain. Kernel SVM, multiclass strategies, solver implementation, aur full coding workflow alag topics hain; kernel ka dot-product connection yahan sirf preview diya hai.','BodyX'))
story.append(P('References used','H2X'))
story.append(P('Course references: L22 SVM, L23 Soft Margin SVM, L24 More on Soft Margin SVM, L24 Part 2 Hinge Loss / Soft Margin SVM lecture PDFs in this ML notes folder. Instructor slide reference: Yi Liang, UW-Madison CS 760, Support Vector Machines Part 1: <link href="https://pages.cs.wisc.edu/~yliang/cs760_spring21/slides/lecture19-SVM-1.pdf" color="#087E8B">lecture slides (PDF)</link>.','SmallX'))


# Visual appendix: actual annotated diagrams from the instructor's lecture PDFs.
import fitz
from PIL import Image as PILImage
FIG_DIR='/tmp/svm_figures_final'
os.makedirs(FIG_DIR,exist_ok=True)
def add_lecture_figure(source_pdf,page_number,filename,caption):
    doc=fitz.open(os.path.join(ROOT,source_pdf))
    page=doc[page_number-1]
    scale=1.7
    pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
    full=PILImage.frombytes('RGB',(pix.width,pix.height),pix.samples)
    # Preserve the complete annotated slide, including its title and source context.
    cropped=full
    image_path=os.path.join(FIG_DIR,filename+'.png')
    cropped.save(image_path)
    width=168*mm
    height=width*cropped.height/cropped.width
    story.append(RLImage(image_path,width=width,height=height))
    story.append(P(caption,'SmallX'))
    story.append(Spacer(1,5))

story.append(PageBreak())
pagehead('Refresh Questions | L22–L24 Part B','SVM Weekly Quiz 8 &amp; Core Margin Traps — Turant Try Karo!')
story.append(box('<b>Q1 [Slack Numeric — Quiz 8 Q9]:</b> Soft-margin SVM with w = (1, 2, 3)<sup>T</sup>, b = 4. For point x = (−1, −1, −1), y = +1, find slack variable ξ.<br/><i>→ Ans:</i> y(w<sup>T</sup>x + b) = +1(−1−2−3+4) = −2. ξ = max(0, 1 − (−2)) = <b>3</b>! (Point is misclassified on the wrong side since ξ &gt; 1.)', colors.HexColor('#F5F3FF'))); story.append(Spacer(1, 6))
story.append(box('<b>Q2 [3 Support Vectors — Quiz 8 Q12]:</b> Positive SVs x<sub>1</sub>=(1,0), x<sub>2</sub>=(2,1); negative SV x<sub>3</sub>=(2,2). Find the optimal decision boundary.<br/><i>→ Ans:</i> Positives lie on line y = x − 1 (normal w = (1, −1)). Plug x<sub>1</sub>: w<sup>T</sup>x<sub>1</sub>+b = +1 ⇒ 1+b=1 ⇒ b=0; plug x<sub>3</sub>: 2−2+b=−1 ⇒ scale! Use x<sub>2</sub>−x<sub>1</sub>=(1,1) ⇒ w=(1,−1), midway between x−y=1 and x−y=0 ⇒ <b>x − y = 1/2 ⇒ y = x − 1/2</b>!', colors.HexColor('#F5F3FF'))); story.append(Spacer(1, 6))
story.append(box('<b>Q3 [Slack &amp; Regularization — Quiz 8 Q11/Q13/Q15]:</b> (a) Increasing C in soft-margin SVM shrinks margin 1/‖w‖? (b) If C<sub>+</sub> increases while C<sub>−</sub> fixed (with +ve slack &gt; 0), which way does boundary shift? (c) Value of ξ on correct side outside margin / on boundary / inside margin / misclassified?<br/><i>→ Ans:</i> (a) <b>YES</b> (penalizes violations harder → smaller margin!). (b) Shifts toward the <b>NEGATIVE class</b> (pushes away from +ve points to reduce their slack!). (c) <b>ξ = 0 / ξ = 1 / 0 &lt; ξ &lt; 1 / ξ &gt; 1</b>!', colors.HexColor('#F5F3FF'))); story.append(Spacer(1, 6))
story.append(box('<b>Q4 [1D Hard-Margin &amp; Scaling — Quiz 8 Q4/Q10]:</b> 1D points: x=3 (+1), x=1 (+1), x=−1 (−1). Find hard-margin SVM w and b! Also: scaling x<sub>i</sub> ← a·x<sub>i</sub> with a = 0 breaks hard-margin SVM — true?<br/><i>→ Ans:</i> Closest opposite points are x=1 (+1) and x=−1 (−1) ⇒ midpoint 0, gap=2 ⇒ margin 1/‖w‖ = 1 ⇒ <b>w = 1, b = 0</b>! Scaling by a = 0 collapses all points to origin ⇒ <b>breaks separability!</b>', colors.HexColor('#F5F3FF'))); story.append(Spacer(1, 6))


story.append(PageBreak())
pagehead('Visual appendix | L22','Sir ke annotated diagrams: hard margin')
add_lecture_figure('notes/ml/23_Lecture_22_SVM.pdf',16,'hard_margin_geometry','<b>L22, slide 16:</b> Beech ki line decision boundary hai; dono parallel rails margin ko dikhati hain. Sir ne closest points ko highlight kiya hai, kyunki wahi margin set karte hain.')
add_lecture_figure('notes/ml/23_Lecture_22_SVM.pdf',26,'distance_projection','<b>L22, slide 26:</b> Projection along w/||w|| se perpendicular distance nikalti hai. Annotated steps batate hain ki dono margin rails ke beech total gap 2/||w|| kyon hai.')

story.append(PageBreak())
pagehead('Visual appendix | L23-L24','Sir ka slack-variable diagram aur KKT tree')
add_lecture_figure('notes/ml/24_Lecture_23_Soft_Margin_SVM.pdf',61,'soft_margin_nonseparable','<b>L23, slide 61:</b> Non-separable data mein margin ke andar ya wrong side par points aa sakte hain. Unki violation ko slack ξ<sub>i</sub> represent karti hai; objective total slack ko penalize karta hai.')
add_lecture_figure('notes/ml/25_Lecture_24_More_on_Soft_Margin_SVM.pdf',71,'soft_margin_kkt_tree','<b>L24, slide 71:</b> Yeh sir ka annotated KKT decision tree hai. Pehle ξ<sub>i</sub>=0 ya ξ<sub>i</sub>&gt;0 branch lo; phir α<sub>i</sub> aur margin position ke conclusions read karo. Isse table ke cases visually yaad rehte hain.')

story.append(PageBreak())
pagehead('Visual appendix | L24 Part B','C ka trade-off aur hinge-loss graph')
add_lecture_figure('notes/ml/25_Lecture_24_More_on_Soft_Margin_SVM.pdf',31,'C_tradeoff','<b>L24, slide 31:</b> Sir ke slide mein small C ke saath wider margin aur zyada violations tolerate karna, aur large C ke saath violations ko sakhti se penalize karna dikhaya hai.')
add_lecture_figure('notes/ml/26_Lecture_24_Part_2_Hing_Loss_Soft_Margin_SVM.pdf',116,'hinge_loss_graph','<b>L24 Part B, slide 116:</b> Cyan graph hinge loss ko margin score ke against dikhata hai. m≥1 par loss zero hota hai; margin ke andar aane par loss badhta hai.')

doc=SimpleDocTemplate(OUT,pagesize=A4,rightMargin=21*mm,leftMargin=21*mm,topMargin=17*mm,bottomMargin=21*mm,title='Support Vector Machines - L22 to L24 Part B',author='Machine Learning Notes')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
