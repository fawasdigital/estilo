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
