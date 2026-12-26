"""Regenerate the vector illustration on page 15 using ReportLab."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from reconstruction import routes


def draw():
    c = Canvas(
        str(Path(__file__).with_name("routes.pdf")), pagesize=(450, 164), invariant=1
    )
    c.setTitle("Local sources for the six directions over 11 modulo 15")
    ink, pos, neg, gray, border, tint, cool, warm = map(
        HexColor,
        (
            "#142D42",
            "#086D66",
            "#9B431F",
            "#475F73",
            "#BCD0D4",
            "#F0F6F6",
            "#DBEDE9",
            "#FAEADD",
        ),
    )

    def label(x, y, text, color=ink, size=9, bold=False):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(color)
        c.drawCentredString(x, y, text)

    def tile(x, y, width, height, color):
        c.setFillColor(color)
        c.roundRect(x - width / 2, y - height / 2, width, height, 4, stroke=0, fill=1)

    def arrow(x, end, y):
        c.setStrokeColor(gray)
        c.setLineWidth(0.8)
        c.line(x, y, end, y)
        for sign in (-1, 1):
            c.line(end - 3, y + sign * 2, end, y)

    tile(225, 82, 450, 164, tint)
    for x, name in [
        (56, "Local source"),
        (166, "Ordinary bit"),
        (273, "Dilation"),
        (388, "At residue 11"),
    ]:
        label(x, 145, name, gray, 9, True)
    data = [a for a in routes(15) if a.r == 11 and a.c == 0]
    for j, a in enumerate(data):
        y = 119 - 38 * j
        sign = "+" if a.local_sign > 0 else "-"
        tile(56, y, 91, 27, cool if a.local_sign > 0 else warm)
        label(
            56,
            y + 2,
            f"Prime {a.p}   /   {sign}1",
            pos if a.local_sign > 0 else neg,
            9,
            True,
        )
        label(56, y - 9, f"i = {a.i},  marked bit {a.beta}", ink, 8)
        arrow(105, 119, y)
        q = 15 // a.p
        label(166, y - 3, f"Flip {q}" if a.flips else f"Keep {q} off", ink, 10)
        arrow(211, 226, y)
        label(273, y - 3, f"Multiply by {a.final_dilation}", ink, 9)
        arrow(321, 336, y)
        tile(390, y, 98, 27, cool if a.winding > 0 else warm)
        label(
            390,
            y - 3,
            "+2   positive" if a.winding > 0 else "-2   negative",
            pos if a.winding > 0 else neg,
            10,
            True,
        )
    c.setStrokeColor(border)
    c.line(12, 23, 438, 23)
    label(
        225,
        8,
        "3 routes    /    2 reflection copies each    /    6 directions    /    index -2",
        ink,
        9,
        True,
    )
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
