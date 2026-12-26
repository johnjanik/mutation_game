"""Render the modular state's window and the doubling source for note 19."""
from math import log, lcm
from pathlib import Path
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def draw():
    for name in ("Vera", "VeraBd"):
        path = Path(reportlab.__file__).parent / "fonts" / (name + ".ttf")
        pdfmetrics.registerFont(TTFont(name, str(path)))
    w = Canvas(str(Path(__file__).with_name("window.pdf")),
               pagesize=(451, 161), invariant=1)
    w.setTitle("Finite volume at real depth s")
    teal, ink, rust, pale, grey, fill = (HexColor(v) for v in
        ("#086D66", "#142D42", "#9B431F", "#EBF2F2", "#C2D2D4", "#A7DCD1"))

    def label(x, y, string, color=ink, bold=False, size=9, align="center"):
        w.setFont("VeraBd" if bold else "Vera", size)
        w.setFillColor(color)
        method = {"center": w.drawCentredString, "left": w.drawString,
                  "right": w.drawRightString}
        method[align](x, y, string)

    def x(n):
        return 31 + 395*log(n)/log(10)

    base, height = 29, 108
    label(31, 149, "Finite volume", teal, True, align="left")
    label(426, 149, "Real depth s", ink, True, align="right")
    steps, L = [], 1
    for n in range(1, 10):
        L = lcm(L, n)
        y = base + height/L
        steps.append((x(n), x(n+1), y))
        w.setFillColor(fill if n > 1 else pale)
        w.rect(x(n), base, x(n+1)-x(n), y-base, fill=1, stroke=0)
    w.setStrokeColor(grey)
    w.setLineWidth(.6)
    for fraction, value in ((0, "0"), (1/6, "1/6"), (.5, "1/2"), (1, "1")):
        y = base+height*fraction
        w.line(x(1), y, 438, y)
        label(26, y-3, value, align="right", size=8)
    for n in [1, 2, 3, 4, 5, 7, 10]:
        w.line(x(n), base, x(n), base-4)
        label(x(n), 12, f"log {n}" if n > 1 else "0", size=8)
    w.setStrokeColor(teal)
    w.setLineWidth(1.4)
    path = w.beginPath()
    path.moveTo(x(1), base+height)
    for a, b, y in steps:
        path.lineTo(a, y)
        path.lineTo(b, y)
    w.drawPath(path)
    w.setStrokeColor(rust)
    w.setLineWidth(1.2)
    w.setDash([2, 2])
    w.line(x(2), base, x(2), base+height+2)
    label(x(2)+10, 119, "Source of the shift by 2", rust, True, 10, "left")
    label(x(2)+10, 104, "Depth at least log 2", rust, False, 9, "left")
    label(91, 109, "All integral", ink, True)
    label(91, 96, "finite adèles", ink, True)
    label(380, 46, "Tail continues", ink, False, 8.5)
    w.showPage()
    w.save()


if __name__ == "__main__":
    draw()
