"""Generate favicon / app icons / social image from the vector logo SVGs.
Needs PyMuPDF (pip install pymupdf). Run once after changing the logo: python tools/make_icons.py
"""
import shutil
from pathlib import Path
import pymupdf

IMG = Path(__file__).resolve().parent.parent / "assets" / "img"
ROOT = IMG.parent.parent
INK = (0x15 / 255, 0x14 / 255, 0x12 / 255)
PLASTER = (0xEF / 255, 0xE9 / 255, 0xDF / 255)

# Plain-named mask sources used by the CSS (colour does not matter for masks)
for n in ("mark", "word", "full"):
    shutil.copyfile(IMG / f"logo-{n}-dark.svg", IMG / f"logo-{n}.svg")


def svg_doc(name):
    return pymupdf.open(str(IMG / name))


def canvas(w, h, bg):
    doc = pymupdf.open()
    page = doc.new_page(width=w, height=h)
    page.draw_rect(page.rect, color=None, fill=bg)
    return doc, page


def place(page, svgname, rect):
    src = svg_doc(svgname)
    pdf = pymupdf.open("pdf", src.convert_to_pdf())
    page.show_pdf_page(rect, pdf, 0, keep_proportion=True)


def save_png(doc, path, size):
    page = doc[0]
    zoom = size / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    pix.save(str(path))
    return pix


def icon(size, pad_ratio, path, bg=INK, svg="logo-mark-light.svg"):
    doc, page = canvas(512, 512, bg)
    p = 512 * pad_ratio
    place(page, svg, pymupdf.Rect(p, p, 512 - p, 512 - p))
    return save_png(doc, path, size)


icon(180, 0.16, ROOT / "apple-touch-icon.png")
icon(192, 0.16, IMG / "logo-192.png")
icon(512, 0.16, IMG / "logo-512.png")
icon(512, 0.26, IMG / "logo-512-maskable.png")
pix32 = icon(64, 0.10, IMG / "_fav64.png")

# favicon.ico (PNG-in-ICO, supported by all modern browsers)
from PIL import Image  # noqa: E402  (Pillow)
Image.open(IMG / "_fav64.png").save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
(IMG / "_fav64.png").unlink()

# SVG favicon: light mark on dark rounded square, adapts nicely in tabs
mark = (IMG / "logo-mark-light.svg").read_text()
vb = mark.split('viewBox="')[1].split('"')[0]
x, y, w, h = map(float, vb.split())
path_d = mark.split(' d="')[1].split('"')[0]
side = max(w, h) * 1.3
cx, cy = x + w / 2, y + h / 2
fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx - side/2:.1f} {cy - side/2:.1f} {side:.1f} {side:.1f}">'
       f'<rect x="{cx - side/2:.1f}" y="{cy - side/2:.1f}" width="{side:.1f}" height="{side:.1f}" rx="{side*0.18:.1f}" fill="#151412"/>'
       f'<path fill="#e9d3a6" fill-rule="evenodd" d="{path_d}"/></svg>')
(IMG / "favicon.svg").write_text(fav)

# Open Graph / social share image 1200x630 on plaster, like the wall mockup
doc, page = canvas(1200, 630, PLASTER)
place(page, "logo-full-dark.svg", pymupdf.Rect(420, 95, 780, 535))
pix = page.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=False)
pix.save(str(IMG / "og-image.png"))
Image.open(IMG / "og-image.png").convert("RGB").save(IMG / "og-image.jpg", quality=88, optimize=True)
(IMG / "og-image.png").unlink()
print("icons done")
