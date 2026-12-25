"""Draw the sign cancellation for integral numerators over 1 modulo 3."""

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas


def draw():
    c = Canvas("cancellation.pdf", pagesize=(452, 129), invariant=1)
    c.setTitle("Signed Hardy contributions over the marked cylinder")
    navy, teal, rust, paper = map(
        HexColor, ("#142D42", "#086D66", "#9B431F", "#EFF6F5")
    )
    c.setFillColor(paper)
    c.rect(0, 0, 452, 129, stroke=0, fill=1)
    c.setFillColor(navy)
    c.setFont("Helvetica-Bold", 9)
    for x, title in [
        (13, "Numerator"),
        (89, "Allowed bits at 3"),
        (203, "Hardy contributions"),
        (401, "Total"),
    ]:
        c.drawString(x, 113, title)
    c.setStrokeColor(HexColor("#B9D5D4"))
    c.line(12, 106, 440, 106)
    for i, (a, primes) in enumerate([(1, 0), (2, 1), (3, 0), (4, 1), (10, 2)]):
        b = a % 3
        bit = int(b == 2)
        y = 93 - 20 * i
        c.setFont("Helvetica", 10)
        c.setFillColor(navy)
        c.drawCentredString(34, y - 3, str(a))
        c.drawCentredString(120, y - 3, str(bit) if b else "none")
        total = 0
        if b:
            for j in range(2**primes):
                sign = (-1) ** (bit + j.bit_count())
                total += sign
                c.setFillColor(teal if sign > 0 else rust)
                x = 214 + j * 32
                c.circle(x, y, 7, stroke=0, fill=1)
                c.setStrokeColor(paper)
                c.setLineWidth(1.1)
                c.line(x - 3, y, x + 3, y)
                if sign > 0:
                    c.line(x, y - 3, x, y + 3)
        else:
            c.drawString(207, y - 3, "outside the cylinder")
        c.setFillColor(teal if total else navy)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(410, y - 3, "+1" if total else "0")
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
