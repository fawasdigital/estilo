"""Renders every product in every colour, plus the fronts and backs for the home page.
Run: python3 scripts/build-images.py, then build-backs.py, build-landing-images.py and build-blog-covers.py
(needs pillow, numpy, opencv-python).
scripts/photos holds the large cut-out photos: the cloth was enlarged from the photos in public/estilo with
Real-ESRGAN, the logos were kept from the originals. The white polo there is the original 1000 px picture."""
import json, pathlib
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image

WEB = pathlib.Path(__file__).resolve().parent.parent
PHOTOS, OUT = WEB / "scripts/photos", WEB / "public/estilo/cut"
SCALE = .8  # size of the saved product pictures against the large photos
OUT.mkdir(exist_ok=True)
COLOURS = json.loads((WEB / "scripts/colours.json").read_text())

def cutout(name):
    im = np.array(Image.open(PHOTOS / f"{name}.webp").convert("RGBA"))
    return im[..., :3], im[..., 3]

def ramp(x, lo, hi):
    return np.clip((x - lo) / (hi - lo), 0, 1)

def keep_mask(name, f, L, med):
    """1 where a pixel is print, trim or a button and must not take the cloth colour."""
    r, b = f[..., 0], f[..., 2]
    sat = (f.max(2) - f.min(2)) / np.maximum(f.max(2), 1)
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w]
    top, bottom = {"mars-contrast": (.2, .42), "full-sleeve": (.28, .56)}.get(name, (.1, .42))
    chest = (xx > w * .55) & (xx < w * .82) & (yy > h * top) & (yy < h * bottom)
    if name == "mars-polo":
        return ramp(L, med * 1.5, med * 1.9) * ramp(.86 - sat, 0, .4) * chest, chest
    if name == "mars-contrast":
        trim = ramp(r - b, 4, 30)
        white = ramp(L, 95, 140) * ramp(.55 - sat, 0, .2)
        return np.maximum(trim, white), chest
    if name == "full-sleeve":
        return ramp(L, med * 1.65, med * 2.1), chest
    return np.maximum(ramp(L, 62, 110), ramp(sat, .45, .7) * (L > 35)) * chest, chest

def recolour(name, rgb, a, hexv):
    f = rgb.astype(np.float32)
    L = f @ np.array([.2126, .7152, .0722], np.float32)
    med = np.median(L[a > 250])
    keep, chest = keep_mask(name, f, L, med)
    if name == "saleena": L = cv2.GaussianBlur(cv2.bilateralFilter(L, 15, 14, 12), (0, 0), 2)
    t = np.array([int(hexv[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    tl = float(t @ np.array([.2126, .7152, .0722], np.float32))
    s = np.clip(L / med, .05, 1.7)
    s = np.clip(s ** {"saleena": .4, "mars-contrast": .6}.get(name, 1), .3, 1.6)
    if tl > 180: s = .93 * np.clip(s, .45, 1.08) ** .55                  # light cloth: gentle shadows, no blow-out
    out = np.clip(t * s[..., None], 0, 255)
    if tl < 40: out = np.clip(out + (s[..., None] - .3) * 26, 0, 255)    # dark cloth: keep the folds visible
    kept = f.copy()
    if name == "mars-polo": kept[:] = 255
    if tl > 150: kept[chest] = (25, 28, 40)                             # dark print on light cloth
    return (out * (1 - keep[..., None]) + kept * keep[..., None]).astype(np.uint8)

def save(rgb, a, name):
    im = Image.fromarray(np.dstack([rgb, a]))
    im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS).save(OUT / f"{name}.webp", quality=84, method=4)

def render(name):
    rgb, a = cutout(name)
    save(rgb, a, name)
    for c in COLOURS:
        save(recolour(name, rgb, a, c["hex"]), a, f"{name}-{c['slug']}")

with ThreadPoolExecutor(4) as pool:
    list(pool.map(render, ["mars-polo", "mars-contrast", "full-sleeve", "saleena"]))

# Home page hero: product fronts with the sample logo taken off, plus the plain white polo back.
# name: (colour, height on the 640 px canvas, box around the sample logo as fractions x0, x1, y0, y1)
FRONTS = {"mars-contrast": ("black", 545, (.60, .775, .205, .375)),
          "saleena": ("yellow", 575, (.575, .76, .115, .245)),
          "mars-polo": ("red", 600, (.575, .775, .225, .375)),
          "full-sleeve": ("dark-grey", 585, (.618, .765, .325, .45))}

def plain(rgb, box):
    """Fill the logo box smoothly from the cloth around it, then add the cloth's own grain back."""
    h, w = rgb.shape[:2]
    x0, x1, y0, y1 = int(box[0]*w), int(box[1]*w), int(box[2]*h), int(box[3]*h)
    f = rgb.astype(np.float32)
    soft = cv2.GaussianBlur(f, (0, 0), 3)
    area = soft[y0-2:y1+2, x0-2:x1+2]
    p = cv2.resize(area, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    p[1:-1, 1:-1] = np.concatenate([p[0], p[-1], p[:, 0], p[:, -1]]).mean(0)
    for _ in range(4000):
        p[1:-1, 1:-1] = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
    fill = cv2.resize(p, area.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    grain = (f - soft)[y1+8:y1+8+(y1-y0), x0:x1]
    patch = f.copy()
    patch[y0-2:y1+2, x0-2:x1+2] = fill
    patch[y0:y1, x0:x1] += np.clip(grain, -6, 6)
    mask = np.zeros((h, w), np.float32)
    mask[y0:y1, x0:x1] = 1
    mask = np.clip(cv2.GaussianBlur(mask, (0, 0), 5) * 2 - 1, 0, 1)[..., None]
    return np.clip(f * (1 - mask) + patch * mask, 0, 255).astype(np.uint8)

def front(name):
    slug, height, box = FRONTS[name]
    rgb, a = cutout(name)
    rgb = plain(recolour(name, rgb, a, next(c["hex"] for c in COLOURS if c["slug"] == slug)), box)
    im = Image.fromarray(np.dstack([rgb, a]))
    k = 2.5  # saved at 1600 px
    im = im.resize((round(im.width * height * k / im.height), round(height * k)), Image.LANCZOS)
    out = Image.new("RGBA", (1600, 1600))
    out.paste(im, ((1600 - im.width) // 2, round(27 * k)))
    out.save(WEB / f"public/hero/front-{name}.webp", quality=84, method=4)

def white():
    """The plain white polo and its collar layer, front and back."""
    for side in ("front", "back"):
        for part in (f"polo-{side}", f"polo-collar-{side}"):
            Image.open(PHOTOS / f"{part}.webp").save(WEB / f"public/hero/{part}.webp", quality=90, method=6)
    im = Image.open(PHOTOS / "polo-back.webp").convert("RGBA")
    im.alpha_composite(Image.open(PHOTOS / "polo-collar-back.webp").convert("RGBA"))
    im.save(WEB / "public/hero/back-white.webp", quality=90, method=6)

def kerala():
    im = Image.open(PHOTOS / "kerala-shirts.webp").convert("RGBA")
    for w in (720, 1200, 2000):
        im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save(WEB / f"public/hero/kerala-shirts-{w}.webp", quality=84, method=6)

for name in FRONTS:
    front(name)
    im = Image.open(PHOTOS / f"back-{name}.webp").convert("RGBA").resize((1600, 1600), Image.LANCZOS)
    im.save(WEB / f"public/hero/back-{name}.webp", quality=84, method=4)
white()
kerala()
