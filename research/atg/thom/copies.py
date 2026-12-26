"""Regenerate the vector diagram on page 7 with the fonts bundled by ReportLab."""
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def draw():
    for name in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(name, str(Path(reportlab.__file__).parent /
                                                "fonts" / (name + ".ttf"))))
    canvas = Canvas(str(Path(__file__).with_name("copies.pdf")), pagesize=(450, 154),
                    invariant=1)
    canvas.setTitle("The four rational-sign pairs among the eight copies")
    ink, teal, rust, line, tint, grey, white = map(
        HexColor, ("#142D42", "#086D66", "#9B431F", "#BCD0D4",
                   "#EFF6F5", "#F2F5F7", "#FFFFFF"))

    def label(x, y, text, size=9, color=ink, bold=False):
        canvas.setFont("VeraBd" if bold else "Vera", size)
        canvas.setFillColor(color)
        canvas.drawCentredString(x, y, text)

    def pair(x, y, cards):
        canvas.setLineWidth(1.0)
        canvas.setStrokeColor(teal)
        canvas.line(x-16, y, x+16, y)
        for i, (a, value) in enumerate(cards):
            s = 2*i - 1
            for dy in (3, -3):
                canvas.line(x+16*s, y, x+12*s, y+dy)
            cx = x + 53*s
            canvas.setFillColor(white)
            canvas.setStrokeColor(line)
            canvas.roundRect(cx-36, y-20, 72, 40, 4, fill=1, stroke=1)
            canvas.setStrokeColor(teal)
            label(cx, y+5, f"a = {a}", 8.5)
            label(cx, y-11, value, 10, rust if a == 2 else teal if a == 0 else ink, True)

    for x, col, title in ((149, tint, "Position"), (351, grey, "Momentum")):
        canvas.setFillColor(col)
        canvas.roundRect(x-99, 2, 198, 150, 6, stroke=0, fill=1)
        label(x, 134, title, 10, bold=True)
    for c, y in enumerate((102, 50)):
        label(23, y-3, f"c = {c}", 9, teal, True)
        pair(149, y, [(0, "h(F)"), (2, "−h(−F)")])
        pair(351, y, [(1, "0"), (3, "0")])
    label(149, 11, "Each row gives one induced class", 8.5, teal)
    label(351, 11, "Both induced classes vanish", 8.5)
    canvas.showPage()
    canvas.save()


if __name__ == "__main__":
    draw()
