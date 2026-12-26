"""Draw the seven weights with their exponents along the long simple coroot."""
from pathlib import Path
from math import sqrt
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

dst = Path(__file__).parent / 'hexagon.pdf'
c = Canvas(str(dst), pagesize=(445, 178), invariant=True)
c.setTitle('The seven weights of G2')
ink, line, pale = '#142D42', '#B7CBD3', '#F0F6F6'
teal, blue, orange = '#0B7069', '#2F5882', '#A6441E'
def text(x, y, s, fill=ink, font='Helvetica', size=10, center=False):
    c.setFillColor(HexColor(fill))
    c.setFont(font, size)
    (c.drawCentredString if center else c.drawString)(x, y, s)

def point(u, v):
    return (112 + 80*u/2, 89 + 80*sqrt(3)*(v - u/2))
outer = [(2,1),(1,1),(-1,0),(-2,-1),(-1,-1),(1,0)]
hull = c.beginPath()
hull.moveTo(*point(*outer[0]))
for pair in outer[1:]:
    hull.lineTo(*point(*pair))
hull.close()
c.setFillColor(HexColor(pale))
c.setStrokeColor(HexColor(teal))
c.setLineWidth(1.3)
c.drawPath(hull, fill=1, stroke=1)
for a,b in zip(outer[:3],outer[3:]):
    c.setStrokeColor(HexColor(line))
    c.setLineWidth(.6)
    c.line(*point(*a), *point(*b))
for j, col, ex, count in [(2,orange,'2','2 weights'),(1,blue,'1','3 weights'),(0,teal,'0','2 weights')]:
    y = 89 + (j-1)*40*sqrt(3)
    c.setDash(2.2,2.7)
    c.setLineWidth(.85)
    c.setStrokeColor(HexColor(col))
    c.line(192 if j==1 else 152,y,246,y)
    c.setDash()
    text(255,y+4,'EXPONENT   '+ex,col,'Helvetica-Bold',10)
    text(255,y-10,count,ink,'Helvetica',10)
    c.setLineWidth(.75)
    c.setStrokeColor(HexColor(line))
    c.line(351,y-12,351,y+13)
    text(367,y-4, ('1','x','x' + chr(178))[j],col,'Times-Italic',19)
for u,v in outer+[(0,0)]:
    x,y=point(u,v)
    k=1-u+2*v
    c.setFillColor(HexColor([teal,blue,orange][k]))
    c.roundRect(x-23,y-10.8,46,21.6,10.8,fill=1,stroke=0)
    text(x,y-3.45, f'({u}, {v})', '#FFFFFF','Helvetica-Bold',10,True)
c.showPage()
c.save()
