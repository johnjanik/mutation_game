"""Vector figure for the optimal match between multiples of 2 and 3."""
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
    c = Canvas(str(Path(__file__).with_name("overlap.pdf")), pagesize=(450, 151), invariant=1)
    c.setTitle("Matching at successive resolutions")
    ink, teal, rust, gold = map(HexColor, ["#132E42", "#006F66", "#974329",
                                                "#E3BB73"])

    def label(x, y, words, color=ink, size=9, font="Vera", center=False):
        c.setFont(font, size)
        c.setFillColor(color)
        (c.drawCentredString if center else c.drawString)(x, y, words)

    label(0, 138, "Agreement of the two residue laws", ink, 11, "VeraBd")
    label(122, 114, "0", center=True)
    label(173, 114, "1/6", center=True)
    label(224, 114, "1/3", center=True)
    label(275, 114, "1/2", center=True)
    label(428, 114, "1", center=True)
    for i, (name, length) in enumerate([("No digits", 6), ("Modulo 2", 3), ("Modulo 6", 2)]):
        y = 87 - i * 29
        label(0, y+5, name, ink, 9.5, "VeraBd")
        c.setFillColor(teal)
        c.rect(122, y, 51*length-.8, 18, fill=1, stroke=0)
        if length == 2:
            c.setFillColor(gold)
            c.rect(224, y, 50.2, 18, fill=1, stroke=0)
        if length <= 3:
            c.setFillColor(rust)
            c.rect(275, y, 152.2, 18, fill=1, stroke=0)
        label(122+25.5*length, y+5.5, ("1", "1/2", "1/3")[i],
              HexColor("#FFFFFF"), 9.5, "VeraBd", True)
    for x, color, name in [(1, teal, "Still matched"), (123, gold, "First differ at 3"),
                           (289, rust, "First differ at 2")]:
        c.setFillColor(color)
        c.rect(x, 4, 10, 10, fill=1, stroke=0)
        label(x+16, 6, name)
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
