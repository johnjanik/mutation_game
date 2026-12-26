"""Vector comparison of the local graded coefficient and the pair table."""

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from leibniz import add, embed_unit, even_shift, index, reflect, sign


def draw():
    c = Canvas("local.pdf", pagesize=(452, 150), invariant=1)
    c.setTitle("Same index at 5, different winding at 15")
    ink, teal, red, muted, border, light, zero = map(
        HexColor,
        ("#142D42", "#086D66", "#9B431F", "#426278", "#C1D1DA", "#F2F7F7", "#E2EBED"),
    )

    def label(x, y, t, size=8.5, bold=False, color=ink, center=True):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(color)
        (c.drawCentredString if center else c.drawString)(x, y, str(t))

    def strip(x, y, key, values):
        label(x + 7, y + 6, key, 8.3, False, muted, False)
        for j, v in enumerate(values):
            a = x + 104 + 27 * j
            fill, fg = (
                (HexColor("#C9E9E6"), teal)
                if v > 0
                else (HexColor("#F6DCCC"), red)
                if v < 0
                else (zero, muted)
            )
            c.setFillColor(fill)
            c.roundRect(a, y, 25, 18, 2, fill=1, stroke=0)
            label(a + 12.5, y + 5.5, f"{v:+d}" if v else "0", 9.2, True, fg)

    for x, title, mode in [
        (0, "Original marked bit", "base"),
        (230, "With the even correction", "five"),
    ]:
        c.setFillColor(light)
        c.roundRect(x, 0, 222, 150, 4, fill=1, stroke=0)
        label(x + 8, 133, title, 10.3, True, ink, False)
        label(x + 7, 114, "Residue at 5", 8.5, True, muted, False)
        for u in range(1, 5):
            label(x + 116.5 + 27 * (u - 1), 114, u, 8.7, True, muted)
        T = sign(5) if mode == "base" else add((1, sign(5)), (1, even_shift(5, 2, 1)))
        I = reflect(5, T)
        strip(x, 90, "Marked coefficient", [T[u] for u in range(1, 5)])
        strip(x, 69, "Index at 5", [I[u] for u in range(1, 5)])
        c.setStrokeColor(border)
        c.line(x + 7, 63, x + 214, 63)
        mu = index(15, mode)
        for r in (1, 2):
            strip(
                x,
                57 - 22 * r,
                f"At 15, row {r} mod 3",
                [
                    mu[embed_unit(15, 3, r) * embed_unit(15, 5, u) % 15]
                    for u in range(1, 5)
                ],
            )
    c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
