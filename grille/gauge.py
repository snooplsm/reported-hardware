"""Generate the single-page R20 grille field gauge.

Run python grille/gauge.py with ReportLab installed. Add --check to inspect the
finished PDF with PyMuPDF as well. Geometry is in millimetres, type in points.
"""
import math
from pathlib import Path
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

PDF = Path(__file__).with_name("R20-fit-gauge.pdf")
W, H = (v / mm for v in letter)
L, R = 14, W - 14
FRONT_X, FRONT_Y = L + 61, 92
DEPTH_Y = 177
WINDOW = 35.4
OPENING = math.ceil(WINDOW + 2 * (2 + (20 + 6.84) * math.tan(math.radians(15))))
BOOT, CABLE = 77, 25
DEPTH = BOOT + CABLE
INK, ACCENT = "#152834", "#00665D"
GRAY, FAINT, PALE, WHITE = "#455763", "#A4B1B8", "#E6F1EF", "#FFFFFF"


def label(x, y, text, size=10, bold=False, color=INK, align="left"):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    width = c.stringWidth(text, font, size) / mm
    left = x - {"left": 0, "middle": width / 2, "right": width}[align]
    if left < L - .01 or left + width > R + .01:
        raise ValueError(f"Outside print area: {text} ({left:.2f}, {left+width:.2f})")
    c.drawString(left * mm, (H - y) * mm, text)


def stroke(color, weight, dash=()):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight * mm)
    c.setDash([v * mm for v in dash])


def line(x1, y1, x2, y2, color=INK, weight=.25, dash=()):
    stroke(color, weight, dash)
    c.line(x1 * mm, (H - y1) * mm, x2 * mm, (H - y2) * mm)


def box(x, y, w, h, color=INK, weight=.25, fill=None, dash=(), radius=0):
    stroke(color, weight, dash)
    if fill:
        c.setFillColor(HexColor(fill))
    args = (x * mm, (H - y - h) * mm, w * mm, h * mm)
    if radius:
        c.roundRect(*args, radius * mm, fill=bool(fill))
    else:
        c.rect(*args, fill=bool(fill))


def heading(index, text, y):
    label(L, y, index, 13, True, ACCENT)
    label(L + 10, y, text, 13, True)


def header():
    label(L, 21.3, "R20", 26, True, ACCENT)
    label(L + 22, 21.3, "Grille fit gauge", 24, True)
    label(R - 25, 15.5, "50 mm scale check", 9, True, align="middle")
    for i in range(5):
        box(R - 50 + 10 * i, 19, 10, 3, INK, .2, INK if i % 2 == 0 else WHITE)
    for x in (R - 50, R):
        line(x, 18, x, 23)
    label(L, 30, "Print on US Letter at 100% (Actual size). Turn off page scaling. Verify the 50 mm bar with a ruler before cutting.")
    line(L, 35, R, 35, INK, .4)


def cross(x, y, half=1.6):
    line(x - half, y, x + half, y, INK, .28)
    line(x, y - half, x, y + half, INK, .28)


def front():
    heading("01", "Check the front opening", 44)
    label(L, 51, "Cut out the paper rectangle, outer circle and four slots. Check that the view and all four bolt paths are clear.")
    x, y = FRONT_X, FRONT_Y
    for cx in (x - 48, x + 48):
        # Keeper strip and optional square pads occupy the same column.
        box(cx - 12.7, y - 32, 25.4, 64, ACCENT, .17, PALE)
        for cy in (y - 16, y + 16):
            box(cx - 12.7, cy - 12.7, 25.4, 25.4, INK, .26, dash=(1.3, 1))
            box(cx - 2.4, cy - 8.4, 4.8, 16.8, INK, .32, WHITE, radius=2.4)
            cross(cx, cy)
        label(cx, y + 1.1, "M4", 8, True, align="middle")
    box(x - 61, y - 35, 122, 70, INK, .32)
    label(x, y - 29.8, "R20    /    TOP", 9, True, align="middle")
    label(x, y + 32.2, "122 × 70 mm", 9, True, align="middle")
    for diameter, color, weight, dash in (
        (OPENING, ACCENT, .55, ()), (46, GRAY, .28, (2, 1.5)), (WINDOW, INK, .24, ())
    ):
        stroke(color, weight, dash)
        c.circle(x * mm, (H - y) * mm, diameter / 2 * mm)
    cross(x, y, 3)
    label(x, y - 7, "LENS", 8, True, align="middle")
    label(x, y + 9, "Ø54 cutout", 9, True, ACCENT, "middle")

    # The key stays on the page when the template is removed.
    k = L + 130
    label(k, 60.8, "Concentric circles", 10.5, True)
    for yy, text, color, weight, dash in (
        (68, "Ø54 clear view*", ACCENT, .55, ()),
        (74, "Ø46 cradle opening", GRAY, .28, (2, 1.5)),
        (80, "Ø35.4 lens window", INK, .24, ()),
    ):
        line(k, yy - 1.1, k + 8, yy - 1.1, color, weight, dash)
        label(k + 11, yy, text, 9.5)
    label(k, 90, "Choose one support", 10.5, True)
    box(k, 94, 8, 3.7, ACCENT, .17, PALE)
    label(k + 11, 97, "Slats   25.4 × 64 strip", 9.5)
    box(k, 100.5, 8, 3.7, INK, .26, dash=(1.3, 1))
    label(k + 11, 103.5, "Mesh   25.4 square pad", 9.5)
    label(k, 113.5, "Bolt centers from lens (mm)", 10, True)
    label(k, 120, "Fixed columns at ±48. Slots are", 9.3)
    label(k, 125.5, "4.8 wide. Centers travel 10 to 22", 9.3)
    label(k, 131, "above or below the lens (±16 shown).", 9.3)
    label(L, 137.5, "* The Ø54 example assumes a 20 mm grille path, 6.84 mm window setback, 15° half-angle and 2 mm radial allowance.", 9, color=GRAY)
    label(L, 143, "For a thicker grille or an angled view, recheck the optical path before choosing a location. All dimensions are in mm.", 9, color=GRAY)
    line(L, 149, R, 149, FAINT)


def depth_strip():
    heading("02", "Measure behind the grille", 159)
    label(L, 166.5, "Cut out the strip. Put its zero edge against the back of the grille and measure straight back along the camera axis.")
    x, y = L, DEPTH_Y
    box(x + BOOT, y, CABLE, 23, ACCENT, .2, PALE)
    for i in range(1, DEPTH):
        tick = 4 if i % 10 == 0 else 2.7 if i % 5 == 0 else 1.4
        line(x + i, y, x + i, y + tick, INK, .22 if i % 5 == 0 else .14)
        if i % 10 == 0 and i <= 90:
            label(x + i, y + 7.3, str(i), 7.5, align="middle")
    line(x + BOOT, y, x + BOOT, y + 23, ACCENT, .4)
    label(x + 1.1, y + 7.3, "0", 8, True)
    label(x + DEPTH - .8, y + 7.3, "100", 7.5, align="right")
    label(x + 2, y + 14.2, "GRILLE", 8, True)
    label(x + 2, y + 19.4, "Rear face", 8.5)
    label(x + BOOT - 2, y + 14.2, "77 mm", 10, True, align="right")
    label(x + BOOT - 2, y + 19.4, "End of boot", 8.5, align="right")
    label(x + DEPTH - 2, y + 14.2, "102 mm", 10, True, align="right")
    label(x + DEPTH - 2, y + 19.4, "With cable", 8.5, align="right")
    box(x, y, DEPTH, 23, INK, .32)
    k = L + 111
    label(k, y + 3.3, "Screen for 102 mm of depth", 10.5, True)
    label(k, y + 10, "The 25 mm cable allowance is provisional.", 9.5)
    label(k, y + 15.5, "Check the actual bend, connector and full", 9.5)
    label(k, y + 21, "60 × 60 mm camera footprint.", 9.5)
    line(L, 209, R, 209, FAINT)


def footer():
    heading("03", "Record the location", 219)
    label(L, 226.5, "Use only strong, fixed ribs. Keep clear of driver-assistance sensors (ADAS), cameras, cooling airflow and moving")
    label(L, 232.5, "shutters through their full travel. Do not modify the grille. This paper check cannot confirm fit or safety.")
    for x, end, title in (
        (L, L + 80, "Vehicle, year and trim"),
        (L + 86, L + 144, "Grille location"),
        (L + 150, R, "Rear depth (mm)"),
    ):
        label(x, 246, title, 9, True, GRAY)
        line(x, 258, end, 258, GRAY, .22)


def check():
    import pymupdf
    with pymupdf.open(PDF) as doc:
        assert len(doc) == 1 and tuple(doc[0].rect) == (0, 0, *letter)
        assert doc.xref_get_key(doc.pdf_catalog(), "ViewerPreferences/PrintScaling") == ("name", "/None")
        paths = doc[0].get_drawings()
        boxes = [tuple(v / mm for v in p["rect"]) for p in paths]

        def expect(x, y, w, h):
            target = (x, y, x + w, y + h)
            assert any(max(abs(a - b) for a, b in zip(r, target)) < .005 for r in boxes), target

        x, y = FRONT_X, FRONT_Y
        expect(x - 61, y - 35, 122, 70)
        for d in (54, 46, 35.4):
            expect(x - d/2, y - d/2, d, d)
        for cx in (x - 48, x + 48):
            expect(cx - 12.7, y - 32, 25.4, 64)
            for cy in (y - 16, y + 16):
                expect(cx - 12.7, cy - 12.7, 25.4, 25.4)
                expect(cx - 2.4, cy - 8.4, 4.8, 16.8)
                expect(cx - 1.6, cy, 3.2, 0)
                expect(cx, cy - 1.6, 0, 3.2)
        expect(L, DEPTH_Y, 102, 23)
        expect(L + 77, DEPTH_Y, 0, 23)
        for i in range(5):
            expect(R - 50 + i * 10, 19, 10, 3)
        pix = doc[0].get_pixmap(dpi=300)
        assert (pix.width, pix.height) == (2550, 3300)
        print("Letter, 1 page. Front, slots, keepers, pads, optics, scale and strip verified to 0.005 mm in PDF.")


if __name__ == "__main__":
    c = Canvas(str(PDF), pagesize=letter, invariant=1, pdfVersion=(1, 6))
    c.setTitle("R20 grille fit gauge")
    c.setAuthor("Reported Hardware")
    c.setViewerPreference("PrintScaling", "None")
    header()
    front()
    depth_strip()
    footer()
    c.showPage()
    c.save()
    if "--check" in sys.argv:
        check()
