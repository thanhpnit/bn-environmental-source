#!/usr/bin/env python3
"""Download the Unsplash photographs used by the site and convert to webp.

Images credited to Wikimedia Commons are fetched separately by
tools/fetch_photos_water.py.
"""
from pathlib import Path
import io
import urllib.request
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/photos"
OUT.mkdir(parents=True, exist_ok=True)

# name: (unsplash id, width, height)
PHOTOS = {
    "about-engineer": ("photo-1581093588401-fbb62a02f120", 900, 1150),
    "about-drafting": ("photo-1581092160562-40aa08e78837", 1000, 750),
    "cta-hills":      ("photo-1470071459604-3b5ec3a7fe05", 2200, 1000),
    "impact-forest":  ("photo-1441974231531-c6227db76b6e", 1600, 1000),
    "proj-media":     ("photo-1519452575417-564c1401ecc0", 1100, 800),
    "proj-partner":   ("photo-1600880292203-757bb62b4baf", 1100, 800),
    "sector-water":   ("photo-1504893524553-b855bce32c67", 1200, 900),
    "careers-team":   ("photo-1556761175-b413da4baf72", 1200, 800),
}


def fetch(pid: str, w: int, h: int) -> Image.Image:
    url = f"https://images.unsplash.com/{pid}?w={w * 2}&h={h * 2}&fit=crop&crop=entropy&q=80&fm=jpg"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    return im.resize((w, h), Image.LANCZOS)


total = 0
for name, (pid, w, h) in PHOTOS.items():
    dest = OUT / f"{name}.webp"
    if not dest.exists():
        fetch(pid, w, h).save(dest, "WEBP", quality=76, method=6)
    total += dest.stat().st_size
    print(f"{name:16s} {w}x{h}  {dest.stat().st_size/1024:6.1f} KB")
print(f"total {total/1024/1024:.2f} MB")
