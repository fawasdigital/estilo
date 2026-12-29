"""Makes the landing page pictures from Estilo's own shirt photos. Run: python3 scripts/build-landing-images.py"""
import json, pathlib
import numpy as np
from PIL import Image, ImageFilter

WEB = pathlib.Path(__file__).resolve().parent.parent
HERO, OUT = WEB / "public/hero", WEB / "public/landing"
OUT.mkdir(exist_ok=True)
COLOURS = json.loads((WEB / "scripts/colours.json").read_text())

def polo(hexcode, side="front"):
    """The plain white polo in any colour (same recipe as the design tool)."""
    im = Image.open(HERO / f"polo-{side}.webp").convert("RGBA")
    collar = Image.open(HERO / f"polo-collar-{side}.webp").convert("RGBA").resize(im.size)
    im.alpha_composite(collar)
    if hexcode != "#FFFFFF":
        a = np.asarray(im).astype(float)
        rgb = np.array([int(hexcode[i:i + 2], 16) for i in (1, 3, 5)])
        k = (a[..., :3] @ [0.2126, 0.7152, 0.0722]) / 238
        a[..., :3] = np.clip(rgb * k[..., None] + (k[..., None] - 0.9) * 70, 0, 255)
        im = Image.fromarray(a.astype("uint8"))
    return im

hexes = {c["slug"]: c["hex"] for c in COLOURS}
for slug, side in [("royal-blue", "back"), ("navy-blue", "front"), ("white", "front")]:
    polo(hexes[slug], side).save(OUT / f"{slug}-{side}.webp", quality=90, method=6)

# All twelve colours in one overlapping row
order = ["white", "yellow", "ice-green", "peacock-green", "olive-green", "dark-grey", "black", "navy-blue", "royal-blue", "violet", "maroon", "red"]
W, S, step = 3200, 827, 216
row = Image.new("RGBA", (W, 854))
for i, slug in enumerate(order):
    im = polo(hexes[slug]).resize((S, S), Image.LANCZOS)
    x = (W - S - step * 11) // 2 + i * step
    shade = Image.new("RGBA", row.size)
    shade.paste((8, 14, 40, 105), (x - 11, 19), im.getchannel("A"))
    row.alpha_composite(shade.filter(ImageFilter.GaussianBlur(21)))
    row.alpha_composite(im, (x, 11))
row.crop(row.getbbox()).save(OUT / "colours.webp", quality=85, method=6)

# Fabric and stitching close-ups
def close(name, box, bg, out):
    im = Image.open(HERO / f"front-{name}.webp").convert("RGBA")
    # soften the rough cut-out edge
    im.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: max(0, min(255, (v - 140) * 4))))
    base = Image.new("RGBA", im.size, bg)
    base.alpha_composite(im)
    k = im.width / 960
    base.crop([round(v * k) for v in box]).resize((1000, 750), Image.LANCZOS).convert("RGB").filter(ImageFilter.UnsharpMask(1.6, 60, 2)).save(OUT / f"{out}.webp", quality=86, method=6)

close("mars-contrast", (270, 20, 750, 380), "#E3E7EF", "collar")
close("full-sleeve", (400, 170, 860, 515), "#E3E7EF", "pocket")
close("saleena", (240, 20, 760, 410), "#F3F4F7", "round-neck")

# The Mars polo in royal blue, for the hero (made from the red photo)
im = Image.open(HERO / "front-mars-polo.webp").convert("RGBA")
a = np.asarray(im).astype(float)
shade, shine = a[..., 0] / 240, (a[..., 1] + a[..., 2]) / 2
a[..., :3] = np.clip(np.array([10, 62, 196]) * shade[..., None] + shine[..., None] * 0.8, 0, 255)
Image.fromarray(a.astype("uint8")).save(OUT / "mars-royal.webp", quality=90, method=6)
