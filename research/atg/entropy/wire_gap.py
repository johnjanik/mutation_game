"""Regenerate the vector figure for page 16. Requires ReportLab."""
from math import log
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ink, teal, amber = "#142D42", "#086D66", "#9B431F"
grid, tint = "#CBDADD", "#DBEEEA"


def figure(path):
    for font in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(font, str(Path(reportlab.__file__).parent /
                                                "fonts" / (font + ".ttf"))))
    pdf = canvas.Canvas(str(path), pagesize=(460, 178), invariant=True)
    pdf.setTitle("Equal cut ranks and a positive entropy gap")

    def label(x, y, s, color=ink, size=9, bold=False, align="left"):
        pdf.setFillColor(HexColor(color))
        pdf.setFont("VeraBd" if bold else "Vera", size)
        {"left": pdf.drawString, "mid": pdf.drawCentredString,
         "right": pdf.drawRightString}[align](x, y, s)

    def line(points, color, width=1, fill=None):
        p = pdf.beginPath()
        p.moveTo(*points[0])
        for xy in points[1:]:
            p.lineTo(*xy)
        pdf.setLineWidth(width)
        pdf.setStrokeColor(HexColor(color))
        if fill:
            p.close()
            pdf.setFillColor(HexColor(fill))
        pdf.drawPath(p, stroke=int(width > 0), fill=int(bool(fill)))

    for i, (x0, title, ticks, top) in enumerate([
        (23, "Spectral value", [0, 5, 10, 15, 20], 20),
        (266, "Extra copy cost in nats", [0, .1, .2], .25)
    ]):
        label(x0, 163, title, bold=True, size=10)
        x = lambda t: x0 + 185 * t
        y = lambda v: 34 + 110 * v / top
        for v in ticks:
            line([(x(0), y(v)), (x(1), y(v))], grid, .55)
            label(x0-7, y(v)-3, str(v), align="right")
        for t in (0, .25, .5, .75, 1):
            label(x(t), 20, f"{t:g}", align="mid")
        label(x(.5), 4, "Weight t", align="mid")
        pdf.setDash(2, 2)
        line([(x(.5), 34), (x(.5), 144)], ink, .6)
        pdf.setDash()
        ts = [j/200 for j in range(201)]
        a = [5*4**t for t in ts]
        b = [4+16**t for t in ts]
        if i == 0:
            for vs, col, tag in [(a, teal, "X"), (b, amber, "Y")]:
                line([(x(t), y(v)) for t, v in zip(ts, vs)], col, 1.8)
                label(x(.75)-8 if col == teal else x(.79)+7,
                      y(14.15)+6 if col == teal else y(12.94)-8,
                      tag, col, size=10, bold=True)
                pdf.setFillColor(HexColor(col))
                pdf.circle(x(.5), y(vs[100]), 2.5, fill=1, stroke=0)
            label(x(.5)-4, y(10)+5, "10", teal, align="right", bold=True)
            label(x(.5)+4, y(8)-10, "8", amber, bold=True)
        else:
            pts = [(x(t), y(log(p/q))) for t, p, q in zip(ts, a, b)]
            line(pts, teal, 0, tint)
            line(pts, teal, 1.8)
            pdf.setFillColor(HexColor(amber))
            pdf.circle(*pts[100], 2.6, fill=1, stroke=0)
            label(x(.5), pts[100][1]+7, "log(5/4)", amber, bold=True, align="mid")
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    figure(Path(__file__).with_name("wire-gap.pdf"))
