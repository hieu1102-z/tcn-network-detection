"""Fallback layout review of the authored OOXML subset, not a full Word engine.

The packaged renderer was attempted but LibreOffice is absent. This interprets
the final DOCX's paragraphs, tables, margins and manual breaks with Arial metrics;
server-side parsed DOCX pagination independently confirmed seven complete pages.
"""
from pathlib import Path
from xml.sax.saxutils import escape
from docx import Document
from docx.text.paragraph import Paragraph as WordParagraph
from docx.table import Table as WordTable
from docx.oxml.ns import qn
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from pdf2image import convert_from_path
import json

ROOT=Path(r'D:\tcn-network-detection')
source=ROOT/'reports/exports/Bao_cao_TCN_T02_T06_2026-10-22.docx'
out=ROOT/'.cache/docx/review'
out.mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial',r'C:\Windows\Fonts\arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold',r'C:\Windows\Fonts\arialbd.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold')
doc=Document(source)
sec=doc.sections[0]
story=[]

def text(value): return escape(value).replace('\n','<br/>')
def style(name):
    sizes={'Title':21,'Subtitle':12,'Heading 1':15,'Heading 2':12}
    bold=name in ('Title','Heading 1','Heading 2')
    return ParagraphStyle(name,fontName='Arial-Bold' if bold else 'Arial',fontSize=sizes.get(name,11),
                          leading=sizes.get(name,11)*1.1,spaceAfter=6,
                          spaceBefore=9 if name.startswith('Heading') else 0,
                          keepWithNext=name.startswith('Heading'),
                          leftIndent=18 if name=='List Bullet' else 0,
                          bulletIndent=2 if name=='List Bullet' else 0)

for element in doc.element.body:
    if element.tag==qn('w:p'):
        p=WordParagraph(element,doc)
        if p._p.xpath('.//w:br[@w:type="page"]'):
            story.append(PageBreak());continue
        value=p.text
        if not value:
            story.append(Spacer(1,12));continue
        st=style(p.style.name)
        if p.runs and p.runs[0].font.size:
            st.fontSize=p.runs[0].font.size.pt;st.leading=st.fontSize*1.1
        story.append(Paragraph(text(value),st,bulletText='•' if p.style.name=='List Bullet' else None))
    elif element.tag==qn('w:tbl'):
        wt=WordTable(element,doc)
        widths=[column.width.pt for column in wt.columns]
        rows=[]
        for i,row in enumerate(wt.rows):
            cells=[]
            for cell in row.cells:
                align=1 if cell.paragraphs[0].alignment==1 else 0
                st=ParagraphStyle('cell',fontName='Arial-Bold' if i==0 else 'Arial',fontSize=10,leading=10.5,alignment=align)
                cells.append(Paragraph(text(cell.text),st))
            rows.append(cells)
        table=Table(rows,colWidths=widths,repeatRows=1,hAlign='CENTER')
        commands=[('GRID',(0,0),(-1,-1),.5,HexColor('#D9D9D9')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                  ('BACKGROUND',(0,0),(-1,0),HexColor('#DCE6F1')),('TOPPADDING',(0,0),(-1,-1),3.25),
                  ('BOTTOMPADDING',(0,0),(-1,-1),3.25),('LEFTPADDING',(0,0),(-1,-1),4.25),('RIGHTPADDING',(0,0),(-1,-1),4.25)]
        for i in range(2,len(rows),2): commands.append(('BACKGROUND',(0,i),(-1,i),HexColor('#F5F8FB')))
        table.setStyle(TableStyle(commands));story.append(table)

def footer(canvas,document):
    canvas.saveState();canvas.setFont('Arial',9);canvas.drawRightString(558,22,f'Trang {document.page}');canvas.restoreState()
pdf=out/'layout_review.pdf'
SimpleDocTemplate(str(pdf),pagesize=(sec.page_width.pt,sec.page_height.pt),
                  topMargin=sec.top_margin.pt,bottomMargin=sec.bottom_margin.pt,
                  leftMargin=sec.left_margin.pt,rightMargin=sec.right_margin.pt).build(story,onFirstPage=footer,onLaterPages=footer)
images=convert_from_path(str(pdf),dpi=110,poppler_path=r'C:\Users\Admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin')
for i,image in enumerate(images,1): image.save(out/f'page-{i}.png')
(out/'review.json').write_text(json.dumps({'page_count':len(images),'fallback':True,'native_word_render_verified':False,'source':str(source)},indent=2),encoding='utf-8')
print('fallback pages',len(images))
