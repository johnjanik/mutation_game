"""Draw the two orbit projections at resolution 9."""
from pathlib import Path
import reportlab
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor


def draw():
    fonts = Path(reportlab.__file__).parent / "fonts"
    for face in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(face, str(fonts / (face + ".ttf"))))
    c = Canvas(str(Path(__file__).with_name("orbits.pdf")),
               pagesize=(456, 223), invariant=1)
    c.setTitle("Same rank, different Haar denominators")
    ink, green, red, gray = "#142D42", "#066860", "#9B431F", "#4E6878"

    def label(x, y, value, size, color=ink, bold=False):
        c.setFillColor(HexColor(color))
        c.setFont("VeraBd" if bold else "Vera", size)
        c.drawCentredString(x, y, str(value))

    c.setLineWidth(0.6)
    c.setStrokeColor(HexColor("#C3D4D6"))
    c.line(228, 6, 228, 216)
    for cx, h, title, color in [(112, (1, 4, 7), "Principal units", green),
                                (344, (1, 8), "Signs", red)]:
        label(cx, 207, title, 11, color, True)
        for j in range(9):
            orbit = {j*u % 9 for u in h}
            x = cx + (j-4)*17
            label(x, 189, j, 8, gray)
            label(cx-86, 174-j*17, j, 8, gray)
            for i in range(9):
                entry = i in orbit
                bg = (ink if len(orbit) == 1 else color) if entry else "#EFF3F4"
                y = 177-i*17
                c.setFillColor(HexColor(bg))
                c.roundRect(x-8, y-8, 16, 16, 1.7, fill=1, stroke=0)
                if entry:
                    text = "1" if len(orbit) == 1 else f"1/{len(orbit)}"
                    label(x, y-2.4, text, 7, "#FFFFFF", True)
        label(cx, 11, f"Rank 5   /   Denominator {len(h)}", 9, color, True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
