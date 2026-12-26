"""Draw the two unit tables and their signed difference with ReportLab."""

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from correlations import base_index, combine, contrast_index, crt


def draw():
    c = Canvas("tables.pdf", pagesize=(452, 135), invariant=1)
    c.setTitle("Three by five. The indices and the missing joint signal.")
    ink, teal, red, muted = map(HexColor, ("#142D42", "#086D66", "#9B431F", "#386275"))

    def label(x, y, text, size=8.5, color=ink, bold=False):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawCentredString(x, y, str(text))

    original = base_index(15)
    diff = contrast_index(15, ())
    full = combine((1, original), (1, diff))
    for j, (name, mu) in enumerate(
        [
            ("Height minimum", original),
            ("With neutral seed", full),
            ("Difference", diff),
        ]
    ):
        x = 153 * j
        label(x + 68, 120, name, 10, ink, True)
        table = [[mu[crt(15, {3: i, 5: k})] for k in range(1, 5)] for i in [1, 2]]
        for k in range(4):
            xx = x + 26 + 24 * k
            label(xx, 101, k + 1, color=muted)
            label(xx, 29, sum(row[k] for row in table), color=muted, bold=True)
        for i, row in enumerate(table):
            y = 74 - i * 24
            label(x + 6, y + 7, i + 1, color=muted)
            label(x + 125, y + 7, sum(row), color=muted, bold=True)
            for k, v in enumerate(row):
                inkcell = (teal if v > 0 else red) if v else muted
                fill = ("#C5E5DF" if v > 0 else "#F1D5C4") if v else "#EFF4F5"
                c.setFillColor(HexColor(fill))
                c.roundRect(x + 15 + k * 24, y, 22, 22, 2, fill=1, stroke=0)
                label(
                    x + 26 + k * 24, y + 7, f"{v:+}" if v else "0", 9.5, inkcell, True
                )
        c.setStrokeColor(HexColor("#ACC5C8"))
        c.line(x + 14, 45, x + 109, 45)
        c.line(x + 113, 50, x + 113, 96)
    label(
        226,
        6,
        "Rows are residues modulo 3. Columns are residues modulo 5. Totals appear at right and below.",
        8.8,
        muted,
    )
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
