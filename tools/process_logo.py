#!/usr/bin/env python3
"""Derive site-ready transparent logo assets from the supplied BN logo."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools/source/logo-original.png"
OUT = ROOT / "assets/img"
OUT.mkdir(parents=True, exist_ok=True)

BG = np.array([224.0, 227.0, 231.0], dtype=np.float32)
im = Image.open(SRC).convert("RGB")
rgb = np.asarray(im).astype(np.float32)

# Distance from the pale studio background, smoothed into an alpha ramp.
dist = np.abs(rgb - BG).max(axis=2)
t = np.clip((dist - 5.0) / 38.0, 0.0, 1.0)
alpha = t * t * (3.0 - 2.0 * t)

# Un-premultiply against the known background so edges carry no grey halo.
safe = np.maximum(alpha, 1e-3)[..., None]
fg = np.clip((rgb - BG) * (1.0 - alpha[..., None]) / safe + rgb * alpha[..., None] / safe, 0, 255)

# Artwork only: monogram + tagline; the faint sparkle at the bottom right is outside the crop.
x0, y0, x1, y1 = 60, 250, 1040, 734
rgb_c = rgb[y0:y1, x0:x1]
a_c = alpha[y0:y1, x0:x1]
fg_c = fg[y0:y1, x0:x1].copy()

# Trim to real ink with breathing room.
ys, xs = np.where(a_c > 0.25)
pad = 24
ty0, ty1 = max(0, ys.min() - pad), min(a_c.shape[0], ys.max() + pad + 1)
tx0, tx1 = max(0, xs.min() - pad), min(a_c.shape[1], xs.max() + pad + 1)
rgb_c = rgb_c[ty0:ty1, tx0:tx1]
a_c = a_c[ty0:ty1, tx0:tx1]
fg_c = fg_c[ty0:ty1, tx0:tx1]


def rgba(rgb_arr, alpha_arr):
    return Image.fromarray(
        np.dstack([np.clip(rgb_arr, 0, 255), np.clip(alpha_arr * 255, 0, 255)]).astype(np.uint8)
    )


def save(rgb_arr, alpha_arr, path, max_width=None):
    image = rgba(rgb_arr, alpha_arr)
    if max_width and image.width > max_width:
        height = round(image.height * max_width / image.width)
        image = image.resize((max_width, height), Image.LANCZOS)
    image.save(path, optimize=True)
    print(path.relative_to(ROOT), image.width, "x", image.height)


# Dark-text version for light surfaces.
save(fg_c, a_c, OUT / "logo-bn.png", max_width=660)

# Light-text version for dark surfaces: neutral ink turns white, copper monogram stays.
sat = rgb_c.max(axis=2) - rgb_c.min(axis=2)
lum = rgb_c.mean(axis=2)
neutral_ink = (sat < 28) & (lum < 210)
light = fg_c.copy()
light[neutral_ink] = [255, 255, 255]
save(light, a_c, OUT / "logo-bn-light.png", max_width=660)

# Monogram-only mark: split at the blank gap between monogram and tagline.
row_ink = (a_c > 0.25).any(axis=1)
runs, start = [], None
for i, has_ink in enumerate(row_ink):
    if not has_ink and start is None:
        start = i
    if has_ink and start is not None:
        runs.append((start, i))
        start = None
mid_runs = [r for r in runs if r[0] > a_c.shape[0] * 0.5 and r[1] < a_c.shape[0] * 0.92]
if not mid_runs:
    raise SystemExit("could not locate the gap between the monogram and the tagline")
split = (mid_runs[0][0] + mid_runs[0][1]) // 2

mark_rgb = fg_c[:split]
mark_a = a_c[:split]
ys2, xs2 = np.where(mark_a > 0.25)
mark_rgb = mark_rgb[ys2.min() : ys2.max() + 1, xs2.min() : xs2.max() + 1]
mark_a = mark_a[ys2.min() : ys2.max() + 1, xs2.min() : xs2.max() + 1]
save(mark_rgb, mark_a, OUT / "logo-mark.png", max_width=360)

mark = rgba(mark_rgb, mark_a)


# Favicon: copper monogram on a deep-green rounded tile.
def make_icon(size, name):
    canvas = size * 4
    tile = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tile)
    draw.rounded_rectangle([0, 0, canvas - 1, canvas - 1], radius=int(canvas * 0.22), fill=(14, 42, 34, 255))
    target_h = int(canvas * 0.56)
    target_w = int(mark.width * target_h / mark.height)
    scaled = mark.resize((target_w, target_h), Image.LANCZOS)
    tile.alpha_composite(scaled, ((canvas - target_w) // 2, (canvas - target_h) // 2))
    tile.resize((size, size), Image.LANCZOS).save(OUT / name, optimize=True)
    print((OUT / name).relative_to(ROOT), size, "x", size)


make_icon(64, "favicon.png")
make_icon(192, "icon-192.png")
make_icon(180, "apple-touch-icon.png")
