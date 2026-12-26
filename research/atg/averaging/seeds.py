"""Draw the two different congruence tests for the sign at three."""
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def draw():
    fonts = Path(reportlab.__file__).parent / "fonts"
    for face in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(face, str(fonts / (face + ".ttf"))))
    c = Canvas(str(Path(__file__).with_name("seeds.pdf")),
               pagesize=(456, 153), invariant=1)
    c.setTitle("A sign controlled by parity at the prime three")
    ink, teal, rust, grey = "#142D42", "#066860", "#9B431F", "#476270"
    mint, peach = "#E4F3EF", "#FBECE1"

    def label(x, y, s, size=9, color=ink, bold=False, align="left"):
        c.setFillColor(HexColor(color))
        c.setFont("VeraBd" if bold else "Vera", size)
        method = c.drawCentredString if align == "center" else c.drawString
        method(x, y, s)

    def box(x, y, width, height, bg):
        c.setFillColor(HexColor(bg))
        c.roundRect(x, y, width, height, 3, stroke=0, fill=1)

    label(4, 137, "A uniform seed modulo 6", 11, teal, True)
    label(4, 120, "At input 1, the sign at 3 depends only on parity.", 9, grey)
    left, step = 126, 54
    for ix, title in enumerate(("Seed z", "Parity", "Output mod 3")):
        label(4, 96-28*ix, title, 9, ink, True)
    for z in range(6):
        x, odd = left+step*z, z % 2
        color, bg = (rust, peach) if odd else (teal, mint)
        for ix, s in enumerate((str(z), "odd" if odd else "even", str(1+odd))):
            y = 89-28*ix
            box(x, y, 48, 23, "#EEF2F5" if ix == 0 else bg)
            label(x+24, y+8, s, 9, color if ix else ink, ix != 1, "center")
    c.setLineWidth(1)
    c.setStrokeColor(HexColor(ink))
    a, b = left+24, left+24+3*step
    c.lines([(a,31,a,25), (a,25,b,25), (b,25,b,31)])
    label(4, 7, "Seeds 0 and 3 agree modulo 3 but give different outputs.", 9, rust, True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
