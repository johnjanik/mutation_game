"""Plot heights of separate and combined residue labels."""

from math import log2

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from comparison import height_base


def draw():
    c = Canvas("powers.pdf", pagesize=(452, 146), invariant=1)
    c.setTitle("Separate and combined residue labels modulo 5")
    ink, teal, red, grid, pale = map(
        HexColor, ("#142D42", "#086D66", "#9B431F", "#C8D9DC", "#F3F8F7")
    )
    c.setFillColor(pale)
    c.rect(0, 0, 452, 146, stroke=0, fill=1)
    c.setFillColor(ink)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(12, 131, "Height in bits")
    c.setLineWidth(0.5)
    for i in range(0, 9, 2):
        baseline = 30 + 10.5 * i
        c.setStrokeColor(grid)
        c.line(32, baseline, 325, baseline)
        c.setFont("Helvetica", 8.7)
        c.drawRightString(23, baseline - 3, str(i))

    def x(n):
        return 42 + 39 * n

    def y(v):
        return 30 + 10.5 * v

    c.setFont("Helvetica", 9)
    for n in range(1, 9):
        c.drawCentredString(x(n - 1), 13, str(n))
    c.drawString(331, 13, "Copies")
    combined = [log2(height_base(5, pow(2, n, 5))) for n in range(1, 9)]
    for colour, values in [
        (teal, list(range(1, 9))),
        (red, combined),
    ]:
        c.setStrokeColor(colour)
        c.setLineWidth(1.6)
        for j, v in enumerate(values):
            if j:
                c.line(x(j - 1), y(values[j - 1]), x(j), y(v))
    for j in range(8):
        c.setFillColor(teal)
        c.circle(x(j), y(j + 1), 3.1, stroke=0, fill=1)
        c.setFillColor(red)
        c.rect(x(j) - 2.2, y(combined[j]) - 2.2, 4.4, 4.4, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(teal)
    c.drawString(332, 111, "Separate labels")
    c.setFillColor(red)
    c.drawString(332, 45, "Product residue")
    c.setFillColor(ink)
    c.setFont("Helvetica", 8.6)
    c.drawString(332, 99, "One bit per copy")
    c.drawString(332, 33, "Zero or one bit total")
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
