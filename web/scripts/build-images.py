"""Cuts the product photos out of their white background and renders the Mars Polo in every colour.
Run: python3 scripts/build-images.py  (needs pillow, numpy, opencv-python)"""
import json, pathlib
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image

WEB = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = WEB / "public/estilo", WEB / "public/estilo/cut"
OUT.mkdir(exist_ok=True)
COLOURS = json.loads((WEB / "scripts/colours.json").read_text())

def cutout(name):
    rgb = np.array(Image.open(SRC / f"{name}.jpg").convert("RGB")).astype(np.float32)
    if name == "mars-polo":  # stray white fleck on the right cuff of the source photo
        h, w = rgb.shape[:2]
        fleck = np.zeros((h, w), np.uint8)
        fleck[int(h*.36):int(h*.41), int(w*.84):int(w*.862)] = 1
        fleck &= (rgb.min(2) > 60).astype(np.uint8)
        fleck = cv2.dilate(fleck, np.ones((5, 5), np.uint8))
        keep = rgb.min(2) > 235
        fixed = cv2.inpaint(rgb.astype(np.uint8), fleck, 4, cv2.INPAINT_TELEA).astype(np.float32)
        fixed[keep & (np.arange(w)[None] > w*.862)] = rgb[keep & (np.arange(w)[None] > w*.862)]
        rgb = fixed
    mx, mn = rgb.max(2), rgb.min(2)
    light = ((mn > 125) & ((mx - mn) / np.maximum(mx, 1) < 0.16)).astype(np.uint8)
    light = cv2.copyMakeBorder(light, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
    _, lab = cv2.connectedComponents(light, connectivity=4)
    fg = (lab != lab[0, 0])[1:-1, 1:-1].astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg)
    fg = (lab == 1 + stats[1:, cv2.CC_STAT_AREA].argmax()).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    core = cv2.erode(fg, np.ones((3, 3), np.uint8), iterations=4, borderValue=1)
    # Pull clean cloth colour outwards so no white fringe is left at the edge.
    edge = ((core == 0)).astype(np.uint8)
    near = cv2.dilate(fg, np.ones((9, 9), np.uint8))
    clean = cv2.inpaint(rgb.astype(np.uint8), edge * near, 3, cv2.INPAINT_TELEA)
    clean[core == 1] = rgb[core == 1]
    a = cv2.GaussianBlur(cv2.erode(fg, np.ones((3, 3), np.uint8), borderValue=1).astype(np.float32), (0, 0), 1.6)
    a = np.clip((a - 0.25) / 0.6, 0, 1)
    ys, xs = np.where(a > 0.02)
    box = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)
    return clean[box], (a[box] * 255).astype(np.uint8)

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
    if name == "saleena": L = cv2.GaussianBlur(cv2.bilateralFilter(L, 9, 14, 7), (0, 0), 1.2)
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

def save(rgb, a, name, h=None):
    im = Image.fromarray(np.dstack([rgb, a]))
    if h: im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    im.save(OUT / f"{name}.webp", quality=88, method=4)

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
    p = cv2.GaussianBlur(f, (0, 0), 1.5)[y0-1:y1+1, x0-1:x1+1].copy()
    p[1:-1, 1:-1] = np.concatenate([p[0], p[-1], p[:, 0], p[:, -1]]).mean(0)
    for _ in range(9000):
        p[1:-1, 1:-1] = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
    grain = (f - cv2.GaussianBlur(f, (0, 0), 1.5))[y1+4:y1+4+(y1-y0), x0:x1]
    f[y0:y1, x0:x1] = p[1:-1, 1:-1] + np.clip(grain, -6, 6)
    return np.clip(f, 0, 255).astype(np.uint8)

def front(name):
    slug, height, box = FRONTS[name]
    rgb, a = cutout(name)
    rgb = plain(recolour(name, rgb, a, next(c["hex"] for c in COLOURS if c["slug"] == slug)), box)
    im = Image.fromarray(np.dstack([rgb, a]))
    k = 1.5  # saved at 960 px
    im = im.resize((round(im.width * height * k / im.height), round(height * k)), Image.LANCZOS)
    out = Image.new("RGBA", (960, 960))
    out.paste(im, ((960 - im.width) // 2, round(27 * k)))
    out.save(WEB / f"public/hero/front-{name}.webp", quality=88, method=4)

def back():
    im = Image.open(WEB / "public/hero/polo-back.webp").convert("RGBA")
    im.alpha_composite(Image.open(WEB / "public/hero/polo-collar-back.webp").convert("RGBA"))
    im.save(WEB / "public/hero/back-white.webp", quality=88)

# Back views, made from the fronts so the cloth and shape match. On the 960 px canvas:
# where the shoulder meets the collar (left, right), then the areas to fill with plain cloth.
BACKS = {"mars-contrast": ((357, 86), (613, 84), [(335, 0, 632, 178), (430, 120, 525, 345)]),
         "mars-polo": ((352, 98), (606, 95), [(335, 0, 622, 202), (435, 120, 522, 355)]),
         "full-sleeve": ((358, 102), (606, 98), [(335, 0, 630, 202), (450, 120, 530, 360), (540, 285, 712, 475)]),
         "saleena": ((372, 46), (594, 44), [(355, 0, 612, 105)])}

def back_of(name):
    (lx, ly), (rx, ry), holes = BACKS[name]
    im = np.array(Image.open(WEB / f"public/hero/front-{name}.webp").convert("RGBA")).astype(np.float32)
    f, a = im[..., :3], im[..., 3] / 255
    n = 960
    xs = np.arange(n, dtype=np.float32)
    # neckline: a gentle curve between the two shoulder points
    u = np.clip((xs - lx) / (rx - lx), 0, 1)
    collar = name != "saleena"
    line = ly + (ry - ly) * u - (22 if collar else -13) * 4 * u * (1 - u)
    inside = (xs >= lx) & (xs <= rx)
    yy = np.arange(n, dtype=np.float32)[:, None]
    a = np.where(inside[None] & (yy < 250), np.clip(yy - line[None] + .5, 0, 1), a)
    hole = np.zeros((n, n), np.float32)
    for x0, y0, x1, y1 in holes: hole[y0:y1, x0:x1] = 1
    hole = cv2.dilate(hole, np.ones((19, 19), np.uint8))
    known = ((hole == 0) & (im[..., 3] > 250)).astype(np.float32)
    # smooth fill, coarse to fine
    fill = cv2.GaussianBlur(f * known[..., None], (0, 0), 90) / (cv2.GaussianBlur(known, (0, 0), 90)[..., None] + 1e-5)
    small = 4
    kf = cv2.resize(known, None, fx=1/small, fy=1/small, interpolation=cv2.INTER_AREA)
    kf = (kf > .99).astype(np.float32)[..., None]
    sf = cv2.resize(cv2.GaussianBlur(f, (0, 0), 3), (n // small, n // small), interpolation=cv2.INTER_AREA)
    g = cv2.resize(fill, (n // small, n // small), interpolation=cv2.INTER_AREA)
    area = cv2.resize(((hole > 0) & (a > 0)).astype(np.float32), (n // small, n // small)) > 0
    area = area[..., None] & (kf == 0)
    outside = ~(area[..., 0]) & (kf[..., 0] == 0)
    w = np.where(outside, 1e-4, 1).astype(np.float32)[..., None]
    g = np.where(kf > 0, sf, g)
    for _ in range(4000):
        gw = g * w
        num = sum(np.roll(gw, d, ax) for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
        den = sum(np.roll(w, d, ax) for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
        g = np.where(area, num / den, g)
    g = cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC)
    grain = f - cv2.GaussianBlur(f, (0, 0), 1.6)
    grain = np.clip(np.roll(grain, -330, 0), -5, 5) * (np.roll(known, -330, 0)[..., None])
    soft = cv2.GaussianBlur(cv2.dilate(hole, np.ones((25, 25), np.uint8)), (0, 0), 11)[..., None]
    f = f * (1 - soft) + (g + grain) * soft
    f, a = f[:, ::-1].copy(), a[:, ::-1].copy()
    lx, rx, ly, ry = n - rx, n - lx, ry, ly
    if collar:
        piece = np.array(Image.open(WEB / "public/hero/polo-collar-back.webp").convert("RGBA").crop((237, 27, 402, 76)))
        top, bottom = 40, max(ly, ry) + 9
        cw = rx - lx + 14
        piece = cv2.resize(piece, (cw, bottom - top), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        L, ca = piece[..., :3].mean(2), piece[..., 3] / 255
        src = np.array(Image.open(WEB / f"public/hero/front-{name}.webp").convert("RGB"))[110:150, 350:385].reshape(-1, 3)
        tint = np.median(src, 0)
        shade = np.clip(cv2.GaussianBlur(L, (0, 0), 1) / np.median(L[ca > .9]), .5, 1.1) ** 2.2
        v = np.linspace(1.08, .86, len(L))[:, None]
        cloth = np.clip(tint * (shade * v)[..., None], 0, 255)
        layer, la = np.zeros_like(f), np.zeros((n, n), np.float32)
        layer[top:bottom, lx-7:lx-7+cw], la[top:bottom, lx-7:lx-7+cw] = cloth, ca
        shadow = cv2.GaussianBlur(np.roll(la, 7, 0), (0, 0), 5)[..., None]
        f = f * (1 - .5 * shadow)
        f = f * (1 - la[..., None]) + layer * la[..., None]
        a = np.maximum(a, la)
    else:  # ribbed neckband
        line = line[::-1]
        band = np.where(((xs >= lx) & (xs <= rx))[None], np.exp(-((yy - line[None] - 17) / 1.3) ** 2), 0)
        f = f * (1 - .28 * band[..., None])
    out = np.dstack([f, a * 255]).clip(0, 255).astype(np.uint8)
    Image.fromarray(out).save(WEB / f"public/hero/back-{name}.webp", quality=88, method=4)

for name in FRONTS:
    front(name)
    back_of(name)
back()
