from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH
d=Document()
def rtl(p):
    pPr=p._p.get_or_add_pPr(); b=OxmlElement('w:bidi'); b.set(qn('w:val'),'1'); pPr.append(b)
    p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
def run(p,t,size=14,bold=False,color=None):
    r=p.add_run(t); r.font.size=Pt(size); r.bold=bold; r.font.name='Jameel Noori Nastaleeq'
    rp=r._r.get_or_add_rPr(); rf=rp.find(qn('w:rFonts')); rf.set(qn('w:cs'),'Jameel Noori Nastaleeq')
    x=OxmlElement('w:rtl'); x.set(qn('w:val'),'1'); rp.append(x)
    s=OxmlElement('w:szCs'); s.set(qn('w:val'),str(size*2)); rp.append(s)
    if color: r.font.color.rgb=RGBColor(*color)
for line in open('script_full.txt',encoding='utf8'):
    line=line.strip()
    if not line: continue
    p=d.add_paragraph(); rtl(p)
    if line.startswith('عنوان'): run(p,line,18,True)
    elif line.startswith('[سبسکرائب'): run(p,'['+line.strip('[]')+' — یہاں اسکرین پر سبسکرائب بٹن اور گھنٹی کا آئیکن آئے گا]',12,True,(200,0,0))
    elif line.startswith('['): run(p,line.strip('[]'),16,True,(0,70,140))
    else: run(p,line,14)
d.save('Fish-Desert-Script.docx'); print('ok')
