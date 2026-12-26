"""Draw the two binary digit assignments for ATG note 28."""
from pathlib import Path
from math import log
import reportlab
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor


def draw():
    fonts = Path(reportlab.__file__).parent / "fonts"
    for face in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(face, str(fonts / (face + ".ttf"))))
    c = Canvas(str(Path(__file__).with_name("choices.pdf")),
               pagesize=(456, 158), invariant=1)
    c.setTitle("One binary seed, two arithmetic dilations")
    ink, teal, rust = "#142D42", "#086D66", "#9B431F"
    def label(x, y, value, size, color=ink, bold=False):
        c.setFillColor(HexColor(color))
        c.setFont("VeraBd" if bold else "Vera", size)
        c.drawCentredString(x, y, str(value))
    c.setLineWidth(.6)
    c.setStrokeColor(HexColor("#BCD0D4"))
    c.line(228, 5, 228, 154)
    for idx, mid in enumerate((112, 344)):
        label(mid, 144, "Optimal at " + ("ten" if idx else "two"), 11, ink, True)
        label(mid-61, 125, "Binary seed", 8)
        label(mid+61, 125, "Sign at", 8)
        for j, col in enumerate((teal, rust)):
            ya, yb = 104-30*j, 104-30*(j ^ idx)
            c.setStrokeColor(HexColor(col))
            c.setLineWidth(1.55)
            c.line(mid-29, ya, mid+29, yb)
            for x, y, t in [(mid-61,ya,("Digit 1","Digit 2")[j]),(mid+61,yb,(5,7)[j ^ idx])]:
                c.setFillColor(HexColor(col))
                c.roundRect(x-32, y-10, 64, 20, 4, fill=1, stroke=0)
                label(x, y-3, t, 9, "#FFFFFF", True)
        for a, x in [(2, mid-52), (10, mid+52)]:
            vals = [(1+(2+j)*log(2))/(1+log(p*(5 if p==5 and a==10 else 1)))
                    for j,p in enumerate([(5,7),(7,5)][idx])]
            label(x, 41, f"K({a})", 8)
            label(x, 22, f"{max(1,*vals):.4f}", 11, teal if (a==10)==bool(idx) else rust, True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
