"""Blog cover pictures, made from Estilo's own shirt photos.
Run: python3 scripts/build-blog-covers.py  (needs pillow)"""
import pathlib
from PIL import Image, ImageChops, ImageDraw, ImageFilter

PUB = pathlib.Path(__file__).resolve().parent.parent / "public"
OUT = PUB / "blog/covers"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1600, 900

def put(bg, src, cx, top, height, angle=0):
    im = src if isinstance(src, Image.Image) else Image.open(PUB / src).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    if angle: im = im.rotate(angle, Image.BICUBIC, expand=True)
    x = round(cx - im.width / 2)
    shade = Image.new("L", (W, H), 0)
    shade.paste(im.getchannel("A").point(lambda v: v * 30 // 100), (x, top + 26))
    bg.paste((5, 10, 40), mask=shade.filter(ImageFilter.GaussianBlur(24)))
    bg.paste(im, (x, top), im)

def save(bg, name):
    bg.save(OUT / f"{name}.webp", quality=86, method=5)

# Uniform guide: a polo next to a round neck
bg = Image.new("RGB", (W, H), "#E9EEF8")
ImageDraw.Draw(bg).rectangle((W // 2, 0, W, H), fill="#FFF3C2")
put(bg, "landing/mars-royal.webp", 400, 90, 720)
put(bg, "hero/front-saleena.webp", 1200, 90, 720)
save(bg, "how-to-choose-company-uniform-t-shirts")

# Printing guide: a full colour print on a white back
shirt = Image.open(PUB / "hero/back-white.webp").convert("RGBA").resize((1280, 1280), Image.LANCZOS)
art = Image.new("RGB", shirt.size)
d = ImageDraw.Draw(art)
stops = [(0, 76, 236), (109, 40, 217), (225, 6, 60), (245, 150, 0), (245, 196, 0)]
for x in range(420, 861):
    t = (x - 420) / 440 * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    d.line((x, 0, x, 1280), fill=tuple(round(a + (b - a) * (t - i)) for a, b in zip(stops[i], stops[i + 1])))
mask = Image.new("L", shirt.size, 0)
d = ImageDraw.Draw(mask)
for n, r in enumerate((200, 150, 100, 50)):  # a rising sun over waves
    d.ellipse((640 - r, 520 - r, 640 + r, 520 + r), fill=255 if n % 2 == 0 else 0)
d.rectangle((400, 545, 880, 1280), fill=0)
for n in range(4): d.rounded_rectangle((440 + n * 38, 572 + n * 38, 840 - n * 38, 592 + n * 38), 10, fill=255)
shirt.paste(ImageChops.multiply(art, shirt.convert("RGB")), (0, 0), mask)
bg = Image.new("RGB", (W, H), "#0A3BB5")
put(bg, shirt, 800, 60, 1040)
save(bg, "dtf-printing-vs-screen-printing-vs-embroidery")

# Bulk order checklist: every colour in one row
bg = Image.new("RGB", (W, H), "#DCE3F4")
put(bg, "landing/colours.webp", 800, 255, 400)
save(bg, "bulk-t-shirt-order-checklist")
