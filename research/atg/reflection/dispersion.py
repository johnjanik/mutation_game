"""Draw the schematic window estimate used in the research note."""

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas


def draw():
    sheet = canvas.Canvas("dispersion.pdf", pagesize=(452, 97), invariant=1)
    sheet.setTitle("Equal copies and a translated frequency window")
    navy, teal, rust, light = map(
        HexColor, ("#142D42", "#086D66", "#9B431F", "#EFF6F5")
    )
    sheet.setFillColor(light)
    sheet.rect(0, 0, 452, 97, fill=1, stroke=0)
    sheet.setFont("Helvetica-Bold", 9.5)
    sheet.setFillColor(navy)
    sheet.drawString(12, 80, "One group coordinate")
    sheet.setFont("Helvetica", 9.5)
    sheet.drawRightString(440, 80, "Six equal copies in separate summands")
    sheet.setFillColor(HexColor("#FCE5D3"))
    sheet.rect(145, 26, 58, 34, fill=1, stroke=0)
    sheet.setStrokeColor(rust)
    sheet.setDash([3, 2])
    sheet.rect(145, 26, 58, 34, fill=0, stroke=1)
    sheet.setDash()
    sheet.setStrokeColor(navy)
    sheet.setLineWidth(0.7)
    sheet.line(13, 31, 440, 31)
    sheet.line(436, 34, 440, 31)
    sheet.line(436, 28, 440, 31)
    for j in range(6):
        x = 34 + 70 * j
        color = rust if j == 2 else teal
        sheet.setFillColor(color)
        sheet.roundRect(x - 12, 32, 24, 22, 2, stroke=0, fill=1)
        sheet.setFillColor(light)
        sheet.setFont("Helvetica-Bold", 9)
        sheet.drawCentredString(x, 40, "1/6")
    sheet.setFillColor(rust)
    sheet.drawCentredString(174, 64, "Window")
    sheet.setFillColor(navy)
    sheet.setFont("Helvetica", 9)
    sheet.drawString(12, 10, "Each block shows squared mass.")
    sheet.drawRightString(440, 10, "Real frequency")
    sheet.showPage()
    sheet.save()


if __name__ == "__main__":
    draw()
