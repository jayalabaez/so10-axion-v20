"""Optional PDF edition of the V163 report. Run after the --write step."""

import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V163_TWO_FIELD_SCREENING_AUDIT"
OUT = ROOT/"output"/"pdf"/"V163_VACUUM_SCREENING.pdf"
INK,ACCENT,ORANGE,MUTED,PALE = "#172f42","#07665f","#ae4c30","#53687b","#eaf3f3"
W,H,L = 612,792,48
SPAN = W-2*L


def paper():
    data = json.loads((ROOT/(STEM+".json")).read_text(encoding="utf-8"))
    document = (ROOT/(STEM+".md")).read_text(encoding="utf-8")
    for name,file in (("Serif","cambria.ttc"),("Head","cambriab.ttf"),
                      ("Sans","calibri.ttf"),("Bold","calibrib.ttf")):
        pdfmetrics.registerFont(TTFont(name,"C:/Windows/Fonts/"+file))
    OUT.parent.mkdir(parents=True,exist_ok=True)
    pdf = canvas.Canvas(str(OUT),pagesize=(W,H),invariant=1)
    pdf.setTitle("Can two scalar fields screen vacuum energy and preserve matter?")
    pdf.setAuthor("SO(10) theory project | V163 computational note")
    pages = re.split(r"\n(?=## \d)",document)
    assert len(pages)==6

    def text(x,y,t,font="Sans",size=10,color=INK):
        pdf.setFillColor(HexColor(color))
        pdf.setFont(font,size)
        pdf.drawString(x,y,t)

    def rect(x,y,w,h,c):
        pdf.setFillColor(HexColor(c))
        pdf.rect(x,y,w,h,stroke=0,fill=1)

    def para(y,line,size,lead,font="Serif",color=INK):
        style = ParagraphStyle("Body",fontName=font,fontSize=size,leading=lead,
                               textColor=HexColor(color),splitLongWords=False)
        obj = Paragraph(line,style)
        height = obj.wrap(SPAN,800)[1]
        obj.drawOn(pdf,L,y-height)
        return y-height

    def link(m):
        title,url = m.groups()
        if url.startswith("https://"):
            return f'<link href="{url}" color="{ACCENT}"><u>{title}</u></link>'
        return title

    def table(y,block):
        cells = [[v.strip() for v in line[1:-1].split("|")]
                 for line in block.splitlines() if "---" not in line]
        widths = {2:[308,208],3:[129,189,198],4:[65,106,136,209]}[len(cells[0])]
        for i,row in enumerate(cells):
            rect(L,y-19,SPAN,19,INK if not i else (PALE if i%2 else "#f6f9fa"))
            x = L
            for cell,width in zip(row,widths):
                font = "Bold" if not i else "Sans"
                size = min(10.6,(width-14)/pdfmetrics.stringWidth(cell,font,1))
                if size<8.7:
                    raise ValueError(cell)
                text(x+8,y-13,cell,font,size,"#ffffff" if not i else INK)
                x += width
            y -= 19
        return y-9

    def figure(y):
        era = data["era"]
        b = era["bounds"]
        labels = ["Upper limit, q ≤ 0","Upper limit, q > 0, small z",
                  "Upper limit, q > 0, large z","Dust comparison","Radiation comparison"]
        vals = [b["nonpositive_N"],b["positive_small_N"],b["positive_large_N"]]
        vals += [a["duration_N"] for a in era["examples"]]
        rect(L,y-114,SPAN,114,"#f4f8f8")
        text(L+10,y-15,"DURATION IN E-FOLDS", "Bold",9,ACCENT)
        for i,(name,v) in enumerate(zip(labels,vals)):
            h = y-31-18*i
            text(L+10,h,name,"Sans",10)
            color = ORANGE if i<3 else ACCENT
            rect(L+151,h-1,v*130,8,color)
            text(L+161+v*130,h,f"{v:.3f}","Bold",10,color)
        return y-124

    for i,page in enumerate(pages):
        pdf.bookmarkPage("sec"+str(i))
        head = page.strip().splitlines()[0].lstrip("# ")
        pdf.addOutlineEntry(head,"sec"+str(i))
        text(L,754,"THEORETICAL PHYSICS     /     VACUUM ENERGY","Bold",10,ACCENT)
        text(445,754,"TECHNICAL NOTE     163","Bold",10,MUTED)
        rect(L,742,SPAN,1,ACCENT)
        y = 723
        size = [12.5,12.6,12.1,12,12.4,11.4][i]
        gap = [14,14,12,11,12,10][i]
        for block in page.strip().split("\n\n"):
            if not block.strip():
                continue
            if block.startswith("###"):
                text(L,y-14,block.lstrip("# "),"Bold",14,ACCENT)
                y -= 22
            elif block.startswith("#"):
                y = para(y,escape(head),25 if i==0 else 20,30 if i==0 else 24,"Head")-14
            elif block.startswith("|"):
                y = table(y,block)
            elif block.startswith("!["):
                y = figure(y)
            elif block.startswith("    "):
                eqs = [q.strip().replace("ζ̇","Dζ").replace("ḋ","Dd").replace("ḟ","Df") for q in block.splitlines()]
                height = 17*len(eqs)+13
                rect(L,y-height,SPAN,height,PALE)
                rect(L,y-height,2,height,ACCENT)
                for j,line in enumerate(eqs):
                    text(L+11,y-17-j*17,line,"Serif",12)
                y -= height+gap
            elif block.startswith("Certificate"):
                text(L,y-9,"Core SHA-256    "+data["core_sha256"],"Sans",8,MUTED)
                y -= 12
            elif block.startswith("Rebuild the"):
                text(L,y-10,"Source and checks    /    SUSY_V163_TWO_FIELD_SCREENING_AUDIT.md and companion JSON","Bold",9.5,MUTED)
                y -= 16
            else:
                line = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",link,escape(block))
                line = line.replace("**Abstract.**",'<font name="Head">Abstract.</font>')
                line = re.sub(r"(\d+\.\d+)e([+-]\d+)",r"\1 × 10<super>\2</super>",line)
                line = re.sub(r"_(rad|m|cosmic)\b",r"<sub>\1</sub>",line)
                y = para(y,line,size,size*1.29)-gap
        if i==5:
            text(L,y-11,"Selected references","Bold",12,ACCENT)
            y -= 17
            for name,slug in [("Deffayet et al.   Imperfect Dark Energy from Kinetic Gravity Braiding","1008.0048"),
                              ("Kobayashi et al.   Multi-field G-inflation","1308.4798"),
                              ("Bernardo   Self-tuning kinetic gravity braiding","2101.00965")]:
                text(L,y-9,name,"Sans",9.8,INK)
                text(481,y-9,slug,"Sans",9.8,ACCENT)
                pdf.linkURL("https://arxiv.org/abs/"+slug,(L,y-11,W-L,y+1),relative=0)
                y -= 12
        print(i+1,round(y,2))
        if y<49:
            raise ArithmeticError("text crossed footer")
        rect(L,48,SPAN,.6,"#c2d0d5")
        text(L,30,"SO(10) theory project    /    V161 to V163    /    Internal research note","Sans",9.5,MUTED)
        text(536,30,f"{i+1}  /  6","Bold",10,ACCENT)
        pdf.showPage()
    pdf.save()


if __name__=="__main__":
    paper()
