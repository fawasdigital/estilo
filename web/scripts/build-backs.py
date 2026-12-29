"""Renders the back view of every product in every colour, from the plain backs in public/hero (made by build-images.py).
Run: python3 scripts/build-backs.py  (needs pillow, numpy, opencv-python)"""
import json, pathlib
import cv2, numpy as np
from PIL import Image

WEB = pathlib.Path(__file__).resolve().parent.parent
OUT = WEB / "public/estilo/back"
OUT.mkdir(exist_ok=True)
COLOURS = json.loads((WEB / "scripts/colours.json").read_text())
LUMA = np.array([.2126, .7152, .0722], np.float32)
FOLDS = {"mars-contrast": .75, "saleena": 1.6}  # how strongly the folds show, matched to the front photos

def load(name):
    im = np.array(Image.open(WEB / f"public/hero/back-{name}.webp").convert("RGBA")).astype(np.float32)
    f, a = im[..., :3], im[..., 3]
    if name == "full-sleeve":  # the pocket left a patch on one side: cover it with the clean side, mirrored
        mask = np.zeros(a.shape, np.float32)
        k = len(a) / 960
        mask[int(150*k):int(640*k), int(255*k):int(470*k)] = 1
        mask = cv2.GaussianBlur(mask, (0, 0), 16 * k)[..., None]
        f = f * (1 - mask) + f[:, ::-1] * mask
    ys, xs = np.where(a > 5)
    box = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)
    return f[box], a[box]

for name in ["mars-polo", "mars-contrast", "full-sleeve", "saleena"]:
    f, a = load(name)
    L = f @ LUMA
    trim = np.clip((f[..., 0] - f[..., 2] - 12) / 30, 0, 1)[..., None] if name == "mars-contrast" else np.zeros((*a.shape, 1), np.float32)
    med = np.median(L[(a > 250) & (trim[..., 0] < .1)])
    base = np.clip(L / med, .05, 1.7) ** FOLDS.get(name, 1)
    for c in COLOURS:
        t = np.array([int(c["hex"][i:i + 2], 16) for i in (1, 3, 5)], np.float32)
        tl = float(t @ LUMA)
        s = np.clip(base, .3, 1.6)
        if tl > 180: s = .93 * np.clip(base, .45, 1.08) ** .55
        out = np.clip(t * s[..., None], 0, 255)
        if tl < 40: out = np.clip(out + (s[..., None] - .3) * 26, 0, 255)
        out = out * (1 - trim) + f * trim
        Image.fromarray(np.dstack([out, a]).astype(np.uint8)).save(OUT / f"{name}-{c['slug']}.webp", quality=84, method=4)
