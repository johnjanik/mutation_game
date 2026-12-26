"""Draw the two observed equality tensors at three in note 25."""
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def draw():
    fonts = Path(reportlab.__file__).parent / "fonts"
    for face in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(face, str(fonts / (face + ".ttf"))))
    c = Canvas(str(Path(__file__).with_name("branches.pdf")),
               pagesize=(455, 151), invariant=1)
    c.setTitle("Two equal-rank tensors observed through the sign at three")
    ink, teal, rust, gray = "#142D42", "#086D66", "#9B431F", "#486473"

    def text(x, y, s, size=9, color=ink, bold=False):
        c.setFillColor(HexColor(color))
        c.setFont("VeraBd" if bold else "Vera", size)
        c.drawCentredString(x, y, s)

    def matrix(x, entries):
        for row in range(3):
            for col in range(3):
                i, j = x + 28 * col, 31 + 28 * (2 - row)
                value = entries.get((row, col), "0")
                color = gray if value == "0" else (rust if row == 0 else teal)
                bg = "#F1F5F6" if value == "0" else ("#FBE8DE" if row == 0 else "#D8F0EC")
                c.setFillColor(HexColor(bg))
                c.roundRect(i, j, 26, 26, 2.5, fill=1, stroke=0)
                text(i + 13, j + 9.6, value, 9, color, value != "0")
                if not row:
                    text(i + 13, 117, str(col), 8, gray)
                if not col:
                    text(x - 7, j + 10, str(row), 8, gray)

    for index, caption in enumerate(("Omit zero", "Translate by one")):
        x = 12 + 234 * index
        text(x + 97, 137, caption, 11, ink, True)
        matrix(x, {(r, r): "1" for r in range(3) if r != index})
        entries = {(a, b): ("1/4" if index else "1/2")
                   for a in (1, 2) for b in (1, 2)}
        if index:
            entries[(0, 0)] = "1"
        matrix(x + 123, entries)
        c.setStrokeColor(HexColor(teal))
        c.setLineWidth(1.2)
        c.line(x + 87, 73, x + 107, 73)
        for k in (-1, 1):
            c.line(x + 102, 73 + 4 * k, x + 107, 73)
        text(x + 41, 12, "Input rank 2", 8.6, gray)
        text(x + 164, 12, f"Output rank {1+index}", 8.6, teal, True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
