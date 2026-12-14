#!/usr/bin/env python3
"""Build a local, always-available map image for the contact page from OSM tiles."""
from __future__ import annotations

import io
import json
import math
import urllib.request
from pathlib import Path

from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/photos"
OUT.mkdir(parents=True, exist_ok=True)

LAT, LON = 21.0367, 105.7942  # Khu đô thị mới Dịch Vọng, Cầu Giấy, Hà Nội
ZOOM = 15
TILE = 256
UA = "BN-Environmental-Site-Build/1.0 (contact page static map)"


def lonlat_to_tile(lon: float, lat: float, z: int) -> tuple[float, float]:
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n
    rad = math.radians(lat)
    y = (1.0 - math.log(math.tan(rad) + 1.0 / math.cos(rad)) / math.pi) / 2.0 * n
    return x, y


def fetch_tile(x: int, y: int) -> Image.Image:
    url = f"https://tile.openstreetmap.org/{ZOOM}/{x}/{y}.png"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return Image.open(io.BytesIO(r.read())).convert("RGB")


xf, yf = lonlat_to_tile(LON, LAT, ZOOM)
cx, cy = int(xf), int(yf)

cols, rows = 5, 3
canvas = Image.new("RGB", (cols * TILE, rows * TILE))
for i in range(cols):
    for j in range(rows):
        tx = cx - cols // 2 + i
        ty = cy - rows // 2 + j
        canvas.paste(fetch_tile(tx, ty), (i * TILE, j * TILE))
        print("tile", tx, ty)

marker_x = (xf - (cx - cols // 2)) * TILE
marker_y = (yf - (cy - rows // 2)) * TILE

# Crop a 16:9 frame around the marker, clamped to the stitched canvas.
W, H = 1120, 630
left = int(min(max(marker_x - W * 0.5, 0), canvas.width - W))
top = int(min(max(marker_y - H * 0.48, 0), canvas.height - H))
crop = canvas.crop((left, top, left + W, top + H))

# Mute the tile colours so the map sits inside the site palette.
crop = ImageEnhance.Color(crop).enhance(0.5)
crop = ImageEnhance.Contrast(crop).enhance(0.92)
crop = ImageEnhance.Brightness(crop).enhance(1.05)
wash = Image.new("RGB", crop.size, (232, 237, 226))
crop = Image.blend(crop, wash, 0.18)

dest = OUT / "map-hanoi.webp"
crop.save(dest, "WEBP", quality=82, method=6)

meta = {
    "x": round((marker_x - left) / W * 100, 2),
    "y": round((marker_y - top) / H * 100, 2),
}
(OUT / "map-hanoi.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
print("saved", dest.relative_to(ROOT), dest.stat().st_size, meta)
