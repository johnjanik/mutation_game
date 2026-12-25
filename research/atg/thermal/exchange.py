"""Draw the four-state exchange matrix for A=12 using ReportLab."""
from pathlib import Path
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ink, teal, rust, line, faint, paper = map(HexColor, [
    "#142D42", "#086D66", "#9B431F", "#BCD0D4", "#EFF6F5", "#FFFFFF"
])


def draw():
    fonts = Path(reportlab.__file__).parent / "fonts"
    for name in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(name, str(fonts / (name + ".ttf"))))
    c = Canvas(str(Path(__file__).with_name("exchange.pdf")),
               pagesize=(450, 171), invariant=1)
    c.setTitle("Boson and fermion occupations at A = 12")
    c.setFillColor(faint)
    c.roundRect(0, 0, 450, 171, 6, fill=1, stroke=0)

    def label(x, y, s, size=10, color=ink, bold=False):
        c.setFont("VeraBd" if bold else "Vera", size)
        c.setFillColor(color)
        c.drawCentredString(x, y, s)

    def state(x, y, n, bits):
        c.setFillColor(paper)
        c.setStrokeColor(line)
        c.setLineWidth(0.9)
        c.roundRect(x - 46, y - 17, 92, 34, 5, fill=1, stroke=1)
        label(x, y + 2, "boson n = " + str(n), 10, ink, True)
        label(x, y - 10, "bits " + bits, 9, teal)

    def edge(x, y, x1, y1, tag, color):
        c.setStrokeColor(color)
        c.setLineWidth(1.4)
        c.line(x, y, x1, y1)
        mx, my = (x + x1) / 2, (y + y1) / 2
        c.setFillColor(faint)
        c.rect(mx - 11, my - 7, 22, 14, fill=1, stroke=0)
        label(mx, my - 3.5, tag, 11, color, True)

    for x, title in [(62, "0 FERMIONS"), (225, "1 FERMION"), (388, "2 FERMIONS")]:
        label(x, 151, title, 9, teal, True)
    edge(62, 75, 225, 115, "+a", teal)
    edge(62, 75, 225, 35, "+b", ink)
    edge(225, 115, 388, 75, "-b", rust)
    edge(225, 35, 388, 75, "+a", teal)
    state(62, 75, 12, "empty")
    state(225, 115, 6, "{2}")
    state(225, 35, 4, "{3}")
    state(388, 75, 2, "{2, 3}")
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
