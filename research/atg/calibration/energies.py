"""Reproduce the two-scale excitation diagram in the calibration note."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from calibration import DELTA, affine_excess, graded_excess


def draw():
    c = Canvas(
        str(Path(__file__).with_name("energies.pdf")), pagesize=(450, 210), invariant=1
    )
    c.setTitle("Excitation above one half for three admissible calibrations")
    ink, teal, amber, muted, grid, tint = [
        HexColor(x)
        for x in ("#142D42", "#086D66", "#9B431F", "#455D71", "#C0D2D5", "#F1F7F7")
    ]

    def label(x, y, text, size=9, color=ink, bold=False, anchor="middle"):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(color)
        {
            "middle": c.drawCentredString,
            "start": c.drawString,
            "end": c.drawRightString,
        }[anchor](x, y, text)

    def line(x0, y0, x1, y1, color, width=0.65):
        c.setStrokeColor(color)
        c.setLineWidth(width)
        c.line(x0, y0, x1, y1)

    c.setFillColor(tint)
    c.roundRect(0, 0, 450, 210, 6, stroke=0, fill=1)
    label(15, 189, "Excitation above the ground", 11, ink, True, "start")
    label(435, 189, "Different vertical scales", 8.5, muted, False, "end")
    for j, (name, cap, unit) in enumerate(
        [
            ("Affine law", 4, "millionths"),
            ("Additive squared excitation", 24, "trillionths"),
        ]
    ):
        left = 34 + 222 * j
        label(left - 19, 167, name, 9.5, ink, True, "start")
        label(left - 19, 154, unit + " of an energy unit", 8.5, muted, False, "start")

        def x(m, left=left):
            return left + 173 * (m - 1) / 24

        def y(value, cap=cap):
            return 48 + 93 * value / cap

        for k in range(5):
            value = cap * k // 4
            line(left, y(value), left + 173, y(value), grid)
            label(left - 6, y(value) - 3, str(value), 8.2, muted, False, "end")
        for m in (1, 5, 9, 13, 17, 21, 25):
            label(x(m), 35, str(m), 8.2, muted)
            line(x(m), 45, x(m), 48, grid)
        series = (
            [
                (teal, lambda m: 1e6 * affine_excess(m), "Reference"),
                (amber, lambda m: 1e6 * affine_excess(m, DELTA / 2), "Half slope"),
            ]
            if not j
            else [(ink, lambda m: 1e12 * graded_excess(m), "Graded law")]
        )
        for pos, (color, fn, legend) in enumerate(series):
            for m in range(1, 25):
                line(x(m), y(fn(m)), x(m + 1), y(fn(m + 1)), color, 1.15)
            for m in range(1, 26):
                c.setFillColor(color)
                if pos:
                    c.rect(x(m) - 1.55, y(fn(m)) - 1.55, 3.1, 3.1, fill=1, stroke=0)
                else:
                    c.circle(x(m), y(fn(m)), 1.6, fill=1, stroke=0)
            lx = left - 14 + pos * 85
            line(lx, 16, lx + 11, 16, color, 1.8)
            label(lx + 15, 13, legend, 8.3, color, True, "start")
        label(left + 177, 13, "Level m", 8.3, muted, False, "end")
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
