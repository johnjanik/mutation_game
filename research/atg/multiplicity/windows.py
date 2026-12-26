"""Check the two band compressions by quadrature and draw the rigorous bounds."""

from math import pi, sin
from pathlib import Path

import numpy as np
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas


def eigenvalues(lo, hi, signed, n=128):
    """Midpoint quadrature on the frequency band and the time interval."""
    mesh = (np.arange(n) + 0.5) / n
    x = mesh / 128
    xi = lo + (hi - lo) * mesh
    v = np.exp(2j * pi * x[:, None] * xi) * (np.sqrt((hi - lo) / 128) / n)
    weight = -np.sin(2 * pi * xi / 32) if signed else np.ones_like(xi)
    return np.linalg.eigvalsh((v * weight) @ v.conj().T)


def check():
    for n in (64, 128, 256):
        full = eigenvalues(-16, 16, False, n)[::-1]
        plus = eigenvalues(-16, 0, True, n)[::-1]
        minus = eigenvalues(0, 16, True, n)
        assert np.allclose(plus, -minus, rtol=1e-11, atol=1e-13)
        assert full[0] > 7 / 32 and abs(full[1:]).sum() < 1 / 32
        assert plus[0] > 1 / 16 and abs(plus[1:]).sum() < 1 / 128
        print(
            f"n={n:3}  A {full[0]:.8f} {full[1]:.8f}  |K| {plus[0]:.8f} {plus[1]:.8f}"
        )
    odd = 1 / (16 * pi**2) + 1 / 65535
    assert odd < 1 / 128
    for trace, x, lower, rest in (
        (1 / 4, pi / 8, 7 / 32, 1 / 32),
        (1 / (4 * pi), pi / 16, 1 / 16, 1 / 128),
    ):
        bound = trace * (sin(x) / x) ** 2
        assert bound > lower and trace - bound < rest


def draw():
    pdf = Canvas(
        str(Path(__file__).with_name("windows.pdf")), pagesize=(450, 124), invariant=1
    )
    pdf.setTitle("The two spectral thresholds and their margins")
    ink, teal, amber, gray, pale = map(
        HexColor, ("#142D42", "#086D66", "#9B431F", "#426278", "#EFF6F5")
    )

    def label(x, y, text, color=ink, bold=False, center=True, size=9):
        pdf.setFillColor(color)
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        (pdf.drawCentredString if center else pdf.drawString)(x, y, text)

    pdf.setFillColor(pale)
    pdf.roundRect(0, 0, 450, 124, 5, stroke=0, fill=1)
    for y, name, top, rest, cut, signal, restlabel, cutlabel, signal_label in [
        (88, "A", 1 / 4, 1 / 32, 1 / 8, 7 / 32, "1/32", "1/8", "7/32"),
        (32, "|K|", 1 / (4 * pi), 1 / 128, 1 / 32, 1 / 16, "1/128", "1/32", "1/16"),
    ]:

        def axis(v, maximum=top):
            return 54 + 369 * v / maximum

        label(23, y - 3, name, ink, True, size=12)
        pdf.setStrokeColor(gray)
        pdf.setLineWidth(0.6)
        pdf.line(axis(0), y, axis(top), y)
        for lo, hi, color in [(0, rest, gray), (signal, top, teal)]:
            pdf.setFillColor(color)
            pdf.rect(axis(lo), y - 4, axis(hi) - axis(lo), 8, fill=1, stroke=0)
        pdf.setStrokeColor(amber)
        pdf.setLineWidth(1.5)
        pdf.line(axis(cut), y - 8, axis(cut), y + 8)
        label(axis(0), y + 12, "Other eigenvalues", gray, True, False)
        label(axis(cut), y + 12, "Threshold", amber, True)
        label(axis(top) - 64, y + 12, "One per band", teal, True, False)
        for value, text, color in [
            (0, "0", gray),
            (rest, restlabel, gray),
            (cut, cutlabel, amber),
            (signal, signal_label, teal),
            (top, f"{top:.4f}", teal),
        ]:
            label(axis(value), y - 18, text, color)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    check()
    draw()
