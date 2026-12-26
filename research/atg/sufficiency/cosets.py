"""Draw the two laws from the identity input modulo 15 (ReportLab)."""
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def draw():
    fonts = Path(reportlab.__file__).parent / "fonts"
    for name in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(name, str(fonts / (name + ".ttf"))))
    canvas = Canvas(str(Path(__file__).with_name("cosets.pdf")),
                    pagesize=(455, 144), invariant=1)
    canvas.setTitle("What the unit observation at 15 retains")
    ink, teal, rust, gray = "#142D42", "#086D66", "#9B431F", "#486473"

    def text(x, y, label, color=ink, size=9.5, bold=False):
        canvas.setFillColor(HexColor(color))
        canvas.setFont("VeraBd" if bold else "Vera", size)
        canvas.drawCentredString(x, y, label)

    for i, (title, masses) in enumerate([
            ("Shared sign", [2, 0, 0, 2]),
            ("Independent signs", [1, 1, 1, 1])]):
        base = i * 232
        color = teal if i else rust
        text(base+110, 131, title, color, 11.5, True)
        text(base+88, 111, "+ at 5", gray)
        text(base+166, 111, "− at 5", gray)
        for j, residue in enumerate((1, 4, 11, 14)):
            y = 69 - (j//2)*42
            x = base+51 + 78*(j % 2)
            if j % 2 == 0:
                text(base+25, y+15, ("+" if j == 0 else "−")+" at 3", gray)
            bg = "#F2F5F6" if masses[j] == 0 else ("#DBF0EC" if i else "#FCE9DE")
            canvas.setFillColor(HexColor(bg))
            canvas.roundRect(x, y, 74, 38, 3, fill=1, stroke=0)
            text(x+37, y+24, f"{residue} mod 15", gray, 8.3)
            text(x+37, y+7, ["0", "1/4", "1/2"][masses[j]],
                 color if masses[j] else gray, 11.5, True)
        text(base+110, 8, "Extra information   "+("0 bits" if i else "1 bit"),
             color, 9, True)
    canvas.showPage()
    canvas.save()


if __name__ == "__main__":
    draw()
