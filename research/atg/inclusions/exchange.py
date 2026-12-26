"""Generate the two-copy example for page 16 with ReportLab."""
from fractions import Fraction as Q
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def panels():
    weights = (Q(3, 4), Q(0), Q(0), Q(1, 4))
    before = [[32*x*y for y in weights] for x in weights]
    after = [[(before[x][y]+before[(x & 1)+(y & 2)][(y & 1)+(x & 2)])/2
              for y in range(4)] for x in range(4)]
    delta = [[after[i][j]-before[i][j] for j in range(4)] for i in range(4)]
    return before, after, delta


def draw():
    for name in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(name, str(Path(reportlab.__file__).parent /
                                                 "fonts" / (name + ".ttf"))))
    pdf = Canvas(str(Path(__file__).with_name("exchange.pdf")),
                 pagesize=(450, 158), invariant=1)
    pdf.setTitle("A shared random flip and the two-copy test")
    ink, dark, teal, rust = "#142D42", "#45606C", "#076D65", "#A6441C"

    def label(x, y, text, color=ink, size=9, bold=False):
        pdf.setFont("VeraBd" if bold else "Vera", size)
        pdf.setFillColor(HexColor(color))
        pdf.drawCentredString(x, y, text)

    for panel, (name, entries) in enumerate(zip(
            ("Average first", "Apply map first", "Second minus first"), panels())):
        x = 29 + panel*153
        label(x+47, 143, name, teal if panel != 2 else rust, 10, True)
        for j in range(4):
            label(x+12+24*j, 125, f"{j:02b}", dark)
            label(x-14, 101-24*j, f"{j:02b}", dark)
        for i, row in enumerate(entries):
            for j, value in enumerate(row):
                xx, yy = x+j*24, 93-i*24
                assert value.denominator == 1
                bg = "#EFF4F4"
                if value:
                    bg = (teal if value > 0 else rust) if panel == 2 else "#C9E7DF"
                pdf.setFillColor(HexColor(bg))
                pdf.roundRect(xx, yy, 22.8, 22.8, 2.0, fill=1, stroke=0)
                if value:
                    s = f"{int(value):+d}" if panel == 2 else str(value)
                    label(xx+11.4, yy+8, s, "#FFFFFF" if panel == 2 else ink, 10, True)
                else:
                    label(xx+11.4, yy+8, "0", "#71888B", 8)
    label(225, 4, "Rows and columns are the two output copies. All entries are in units of 1/32.", dark, 9)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    draw()
