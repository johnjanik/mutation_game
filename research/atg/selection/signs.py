"""Regenerate the two probability tables with ReportLab."""
from pathlib import Path
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def draw():
    for font in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(font, str(Path(reportlab.__file__).parent /
                                                  "fonts" / (font + ".ttf"))))
    doc = Canvas(str(Path(__file__).with_name("signs.pdf")), pagesize=(450, 156), invariant=1)
    doc.setTitle("Sign laws on the residues at 3 and 5")
    ink, teal, orange, gray = "#142D42", "#066960", "#A3421D", "#486473"

    def label(x, y, s, color=ink, size=9.5, bold=False):
        doc.setFont("VeraBd" if bold else "Vera", size)
        doc.setFillColor(HexColor(color))
        doc.drawCentredString(x, y, s)

    for i, (title, values) in enumerate([
            ("Shared sign", [12, 0, 0, 4]), ("Independent signs", [9, 3, 3, 1])]):
        base = 14+i*229
        col = orange if not i else teal
        label(base+96, 141, title, col, 11.5, True)
        label(base+96, 121, "1 mod 5", gray, 9)
        label(base+155, 121, "4 mod 5", gray, 9)
        for y in (0, 1):
            label(base+31, 94-y*35, f"{y+1} mod 3", gray, 9)
            for x in (0, 1):
                v = values[2*y+x]
                doc.setFillColor(HexColor(("#FBE6D9" if not i else "#CBE9E2")
                                          if v else "#F1F4F5"))
                doc.roundRect(base+67+x*59, 82-y*35, 56, 31, 3, fill=1, stroke=0)
                label(base+95+x*59, 93-y*35, f"{v}/16" if v else "0",
                      col if v else gray, 11, True)
        label(base+99, 22, "Joint rank 2" if not i else "Joint rank 1", col, 10.5, True)
    doc.showPage()
    doc.save()


if __name__ == "__main__":
    draw()
