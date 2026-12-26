"""Draw both vector figures in the spectral growth note with ReportLab."""

from math import cos, exp, log, pi
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

INK, TEAL, RUST, FAINT, MUTED, GRID, PAPER = [
    HexColor(x)
    for x in (
        "#142D42",
        "#086D66",
        "#A44320",
        "#F1F7F7",
        "#455D71",
        "#BDCED4",
        "#FFFFFF",
    )
]


class Figure:
    def __init__(self, name, title, height):
        self.c = Canvas(
            str(Path(__file__).with_name(name + ".pdf")),
            pagesize=(450, height),
            invariant=1,
        )
        self.c.setTitle(title)
        self.box(0, 0, 450, height, FAINT)
        self.label(14, height - 20, title, 11, INK, True, "start")

    def box(self, x, y, w, h, col):
        self.c.setFillColor(col)
        self.c.roundRect(x, y, w, h, 6, fill=1, stroke=0)

    def label(self, x, y, s, size=9, color=INK, bold=False, align="middle"):
        c = self.c
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        {
            "start": c.drawString,
            "middle": c.drawCentredString,
            "end": c.drawRightString,
        }[align](x, y, s)

    def line(self, points, color, width=0.6, dash=()):
        c = self.c
        c.saveState()
        c.setLineWidth(width)
        c.setStrokeColor(color)
        c.setDash(list(dash))
        path = c.beginPath()
        path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        c.drawPath(path)
        c.restoreState()

    def finish(self):
        self.c.showPage()
        self.c.save()


def laws():
    f = Figure("growth-laws", "Three energy laws at the same power exponent", 231)

    def x(v):
        return 43 + 385 * v / (4 * pi)

    def y(r):
        return 48 + 136 * r

    for i in range(5):
        level = i / 4
        f.line([(x(0), y(level)), (x(4 * pi), y(level))], GRID)
        f.label(36, y(level) - 3, f"{level:g}", 8.5, MUTED, False, "end")
    for i in range(7):
        f.label(x(2 * i), 33, str(2 * i), 8.5, MUTED)
        f.line([(x(2 * i), 48), (x(2 * i), 45)], GRID)
    f.label(233, 12, "Double logarithmic coordinate   v = ln(1 + ln m)", 9, MUTED)
    f.label(14, 195, "Normalized energy", 8.5, MUTED, False, "start")
    for fx, color, dash in [
        (lambda v: 1, INK, (2, 2)),
        (lambda v: (3 + cos(v)) / 4, TEAL, ()),
        (lambda v: 4 / (3 + exp(v)), RUST, (5, 2)),
    ]:
        f.line(
            [(x(i * pi / 100), y(fx(i * pi / 100))) for i in range(401)],
            color,
            1.6,
            dash,
        )
    f.label(x(3.2), 190, "Reference", 9, INK, True)
    f.label(x(9.4), 100, "Oscillation", 9, TEAL, True)
    f.label(x(5.5), 63, "Logarithmic slowdown", 9, RUST, True)
    f.finish()


def flips():
    f = Figure("prime-flips", "A single flip at the corrected numerator 30", 184)
    for x, text in [
        (63, "Initial residues"),
        (216, "One change"),
        (349, "Conditional weight"),
    ]:
        f.label(x, 141, text, 8.5, MUTED, True)
    f.box(14, 61, 96, 46, PAPER)
    f.label(62, 88, "(0, 1, 0)", 11, INK, True)
    f.label(62, 72, "modulo 2, 3, 5", 8.5, MUTED)
    for i, (p, word) in enumerate(
        [(2, "(1, 1, 0)"), (3, "(0, 2, 0)"), (5, "(0, 1, 2)")]
    ):
        y = 121 - i * 38
        w = log(p) / log(30)
        f.line([(110, 84), (116, 84), (145, y), (162, y)], MUTED, 0.9)
        f.box(162, y - 13, 108, 26, PAPER)
        f.label(175, y - 3, "q = " + str(p), 9, TEAL, True, "start")
        f.label(235, y - 3, word, 9.5, INK, True)
        f.box(285, y - 5, 103, 10, GRID)
        f.box(285, y - 5, 103 * w / 0.5, 10, TEAL)
        f.label(432, y - 3, f"{100 * w:.2f}%", 9, INK, False, "end")
    f.label(
        14,
        12,
        "Each row gives one distinguishable prime direction.",
        8.5,
        MUTED,
        False,
        "start",
    )
    f.label(432, 12, "Bar maximum 50%", 8.5, MUTED, False, "end")
    f.finish()


if __name__ == "__main__":
    laws()
    flips()
