"""Draw the separation of two marked energies in each common band."""
from math import log, sqrt
from pathlib import Path
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor


def draw():
    for name in ("Vera", "VeraBd"):
        path = Path(reportlab.__file__).parent / "fonts" / (name + ".ttf")
        pdfmetrics.registerFont(TTFont(name, str(path)))
    ink, teal, rust, grey, tint = (HexColor(code) for code in
                                   ("#142D42", "#086D66", "#9B431F", "#C9DADC", "#EFF6F5"))
    c = Canvas(str(Path(__file__).with_name("bands.pdf")), pagesize=(448, 170),
               invariant=1)
    c.setTitle("Two marked energies per adelic level")

    def label(x, y, text, color=ink, size=9, bold=False):
        c.setFillColor(color)
        c.setFont("VeraBd" if bold else "Vera", size)
        c.drawCentredString(x, y, text)

    def axis(z):
        return 43 + 11.4 * z

    c.setFillColor(tint)
    c.roundRect(360, 22, 88, 147, 4, fill=1, stroke=0)
    label(13, 150, "k", teal, 10, True)
    label(188, 150, "Original marked energy", teal, 10, True)
    label(404, 155, "Least possible", teal, 8.5, True)
    label(404, 144, "worst error", teal, 8.5, True)
    c.setLineWidth(.55)
    c.setStrokeColor(grey)
    for z in range(0, 26, 5):
        c.line(axis(z), 22, axis(z), 138)
        label(axis(z), 7, str(z))
    for k in range(1, 6):
        y = 151 - k * 24
        lo, hi = (sqrt(e * log(2)) for e in (4**(k-1) + 1, 4**k))
        label(13, y - 3, str(k), ink, 9.5, True)
        c.setStrokeColor(teal)
        c.setLineWidth(2.4)
        c.line(axis(lo), y, axis(hi), y)
        for x in (lo, hi):
            c.setFillColor(teal)
            c.circle(axis(x), y, 2.35, stroke=0, fill=1)
        mid = axis((lo + hi)/2)
        c.setStrokeColor(rust)
        c.setLineWidth(1.2)
        c.line(mid, y - 5, mid, y + 5)
        label(404, y - 3, f"{(hi-lo)/2:.3f}", rust, 9.5, True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
