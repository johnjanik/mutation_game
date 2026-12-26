"""Generate the real-frequency crossing figure for the research note."""

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas


def draw():
    c = Canvas("crossing.pdf", pagesize=(452, 127), invariant=1)
    c.setTitle("The primitive character moves one band by one cycle")
    ink, teal, rust, pale, grey = map(
        HexColor, ("#142D42", "#086D66", "#9B431F", "#EFF6F5", "#A9C7C8")
    )
    c.setFillColor(pale)
    c.rect(0, 0, 452, 127, stroke=0, fill=1)
    c.setStrokeColor(grey)
    c.setLineWidth(0.8)
    c.line(47, 63, 431, 63)
    c.line(232, 17, 232, 113)
    c.setFillColor(ink)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(12, 109, "Energy")
    c.setFont("Helvetica", 9)
    c.drawRightString(434, 51, "Frequency")
    for x, text in [(111, "-1"), (232, "0"), (353, "1")]:
        c.line(x, 60, x, 66)
        c.drawCentredString(x - (7 if x == 232 else 0), 51, text)
    for x1, x2, y, color, g, title in [
        (111, 232, 94, teal, "+1/2", "Target band"),
        (232, 353, 32, rust, "-1/2", "Source band"),
    ]:
        c.setStrokeColor(color)
        c.setFillColor(color)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString((x1 + x2) / 2, y + (9 if g.startswith("+") else -17), title)
        c.drawRightString(42, y - 3, g)
        c.setLineWidth(0.65)
        c.setDash(2, 3)
        c.line(49, y, x1, y)
        c.setDash()
        c.setLineWidth(3)
        c.line(x1, y, x2, y)
        c.setLineWidth(1.4)
        for x in (x1, x2):
            c.setFillColor(pale)
            c.circle(x, y, 3.1, fill=1, stroke=1)
    c.setLineWidth(1.5)
    c.setStrokeColor(ink)
    c.setFillColor(ink)
    c.line(290, 35, 176, 90)
    path = c.beginPath()
    path.moveTo(172, 92)
    path.lineTo(179, 84)
    path.lineTo(182, 91)
    path.close()
    c.drawPath(path, stroke=0, fill=1)
    c.setFont("Helvetica", 9.5)
    c.drawString(259, 87, "Frequency shift   -1")
    c.drawString(259, 74, "Energy change   +1")
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
