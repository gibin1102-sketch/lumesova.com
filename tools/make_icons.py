"""Generate favicon / app icons / social image from the vector logo SVGs.
Needs PyMuPDF (pip install pymupdf). Run once after changing the logo: python tools/make_icons.py
"""
import shutil
from pathlib import Path
import pymupdf

IMG = Path(__file__).resolve().parent.parent / "assets" / "img"
ROOT = IMG.parent.parent
INK = (0x14 / 255, 0x21 / 255, 0x3D / 255)   # Midnight Navy
PLASTER = (0xFA / 255, 0xF6 / 255, 0xEE / 255)   # Warm Ivory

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


# Bold version of the mark for tiny sizes (browser tabs): the fine double strokes of the
# logo vanish at 16-32px, so we thicken them with a matching outline stroke.
GOLD = "#f2a33a"   # Amber Glow
_m = (IMG / "logo-mark-light.svg").read_text()
_vb = _m.split('viewBox="')[1].split('"')[0]
_d = _m.split(' d="')[1].split('"')[0]
(IMG / "_mark-bold.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_vb}">'
    f'<path fill="{GOLD}" stroke="{GOLD}" stroke-width="9" stroke-linejoin="round" fill-rule="nonzero" d="{_d}"/></svg>')

icon(180, 0.12, ROOT / "apple-touch-icon.png", svg="_mark-bold.svg")
icon(192, 0.12, IMG / "logo-192.png", svg="_mark-bold.svg")
icon(512, 0.12, IMG / "logo-512.png", svg="_mark-bold.svg")
icon(512, 0.24, IMG / "logo-512-maskable.png", svg="_mark-bold.svg")
pix32 = icon(64, 0.05, IMG / "_fav64.png", svg="_mark-bold.svg")

# favicon.ico (PNG-in-ICO, supported by all modern browsers)
from PIL import Image  # noqa: E402  (Pillow)
Image.open(IMG / "_fav64.png").save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
(IMG / "_fav64.png").unlink()

# SVG favicon: light mark on dark rounded square, adapts nicely in tabs
mark = (IMG / "logo-mark-light.svg").read_text()
vb = mark.split('viewBox="')[1].split('"')[0]
x, y, w, h = map(float, vb.split())
path_d = mark.split(' d="')[1].split('"')[0]
side = max(w, h) * 1.1   # mark fills the tab icon (was 1.3 = lots of empty border)
cx, cy = x + w / 2, y + h / 2
fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx - side/2:.1f} {cy - side/2:.1f} {side:.1f} {side:.1f}">'
       f'<rect x="{cx - side/2:.1f}" y="{cy - side/2:.1f}" width="{side:.1f}" height="{side:.1f}" rx="{side*0.2:.1f}" fill="#14213d"/>'
       f'<path fill="{GOLD}" stroke="{GOLD}" stroke-width="9" stroke-linejoin="round" d="{path_d}"/></svg>')
(IMG / "favicon.svg").write_text(fav)
(IMG / "_mark-bold.svg").unlink()

# Open Graph / social share image 1200x630 on plaster, like the wall mockup
doc, page = canvas(1200, 630, PLASTER)
place(page, "logo-full-dark.svg", pymupdf.Rect(420, 95, 780, 535))
pix = page.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=False)
pix.save(str(IMG / "og-image.png"))
Image.open(IMG / "og-image.png").convert("RGB").save(IMG / "og-image.jpg", quality=88, optimize=True)
(IMG / "og-image.png").unlink()
print("icons done")
