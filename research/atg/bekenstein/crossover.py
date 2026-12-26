"""Draw the reference-law crossover in the Bekenstein comparison."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from bekenstein import DELTA, GROUND, area_increase


def draw():
    c = Canvas(
        str(Path(__file__).with_name("crossover.pdf")), pagesize=(450, 161), invariant=1
    )
    c.setTitle("Upper bound on the fraction of the Schwarzschild entropy increase")
    ink, teal, amber, muted, grid, tint = map(
        HexColor, ["#142D42", "#086D66", "#9B431F", "#455D71", "#BED1D2", "#F1F7F7"]
    )
    c.setFillColor(tint)
    c.roundRect(0, 0, 450, 161, 5, stroke=0, fill=1)

    def label(x, y, text, size=8.5, col=muted, anchor="middle", bold=False):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(col)
        {
            "left": c.drawString,
            "middle": c.drawCentredString,
            "right": c.drawRightString,
        }[anchor](x, y, text)

    def x(z):
        return 42 + z * 19.4

    def y(v):
        return 36 + 88 * v

    def line(x1, y1, x2, y2, col=grid, width=0.5):
        c.setStrokeColor(col)
        c.setLineWidth(width)
        c.line(x1, y1, x2, y2)

    label(14, 142, "Reference law", 10, ink, "left", True)
    label(
        435,
        142,
        "Upper bound on the fraction of the entropy increase",
        9,
        teal,
        "right",
        True,
    )
    for i in range(5):
        line(x(0), y(i / 4), x(20), y(i / 4))
        label(35, y(i / 4) - 3, f"{25 * i}% ", 8, muted, "right")
    for i in range(0, 21, 4):
        line(x(i), y(0), x(i), y(0) - 3)
        label(x(i), 22, "1" if i == 0 else "10", 8)
        if i:
            label(x(i) + 5, 26, str(i), 6, muted, "left")
    label(235, 7, "Arithmetic level k   (logarithmic scale)", 8.5)
    path = c.beginPath()
    for i in range(401):
        z = i / 20
        k = 10**z
        (path.lineTo if i else path.moveTo)(x(z), y(2 * k / area_increase(k)))
    c.setStrokeColor(teal)
    c.setLineWidth(1.8)
    c.drawPath(path, stroke=1)
    from math import log10

    pivot = (2 * (GROUND / DELTA - 1) - 1) ** 2 - 1
    pos = x(log10(pivot))
    c.setFillColor(amber)
    c.circle(pos, y(0.5), 3, stroke=0, fill=1)
    label(pos - 8, y(0.5) + 6, "50% near 1.10 trillion", 8.5, amber, "right", True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
