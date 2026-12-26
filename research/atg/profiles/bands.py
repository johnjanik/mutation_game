"""Draw the signed populations in the exact modulus-15 example (ReportLab)."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from profiles import table


def draw():
    pdf = Canvas(
        str(Path(__file__).with_name("bands.pdf")), pagesize=(450, 208), invariant=1
    )
    pdf.setTitle("How the ground projection changes at fifteen")
    ink, pos, neg, muted, border, tint = map(
        HexColor, ("#142D42", "#086D66", "#AA4A23", "#475F73", "#BCD0D4", "#EFF6F5")
    )

    def label(x, y, s, color=ink, size=9, bold=False, center=True):
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        pdf.setFillColor(color)
        (pdf.drawCentredString if center else pdf.drawString)(x, y, str(s))

    pdf.setFillColor(tint)
    pdf.roundRect(0, 0, 450, 208, 5, stroke=0, fill=1)
    label(22, 188, "Unit", muted, 9, True)
    label(424, 188, "Index", muted, 9, True)
    data = [table(15, key) for key in ("diagonal", "trimmed")]
    for x, name in [
        (132, "Original  /  32 bands"),
        (315, "After lifting  /  24 bands"),
    ]:
        label(x, 188, name, ink, 10, True)
        label(x - 41, 172, "Negative", neg, 8.5, True)
        label(x + 41, 172, "Positive", pos, 8.5, True)
    pdf.setFillColor(HexColor("#DAEAE8"))
    for i in (2, 5):
        pdf.rect(5, 146 - 19 * i, 440, 18, stroke=0, fill=1)
    for x in (132, 315):
        pdf.setStrokeColor(border)
        pdf.setLineWidth(0.7)
        pdf.line(x, 13, x, 166)
    for i, r in enumerate(data[0]):
        y = 155 - 19 * i
        label(22, y - 3, r, ink, 9, True)
        for x, d in zip((132, 315), data, strict=True):
            a, b, w = d[r]
            for n, color, side in ((a, pos, 1), (b, neg, -1)):
                if not n:
                    continue
                pdf.setFillColor(color)
                for m in range(n):
                    left = x + side * (2 + m * 10) - (8 if side < 0 else 0)
                    pdf.roundRect(left, y - 5.5, 8, 11, 1, stroke=0, fill=1)
                label(x + side * (10 + n * 10), y - 3, n, color, 8.7, True)
        assert data[0][r][2] == data[1][r][2]
        label(424, y - 3, f"{w:+d}", ink, 9.3, True)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    draw()
