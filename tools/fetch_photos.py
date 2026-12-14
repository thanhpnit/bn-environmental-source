#!/usr/bin/env python3
"""Download the Unsplash photographs used by the site and convert to webp."""
from pathlib import Path
import io
import urllib.request
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/photos"
OUT.mkdir(parents=True, exist_ok=True)

# name: (unsplash id, width, height)
PHOTOS = {
    "hero-wind":      ("photo-1466611653911-95081537e5b7", 2200, 1300),
    "news-solar":     ("photo-1509391366360-2e959784a276", 1200, 800),
    "sector-energy":  ("photo-1497435334941-8c899ee9e8e9", 1200, 900),
    "sector-waste":   ("photo-1595278069441-2cf29f8005a4", 1200, 900),
    "sector-media":   ("photo-1521737604893-d14cc237f11d", 1200, 900),
    "sector-water":   ("photo-1504893524553-b855bce32c67", 1200, 900),
    "sector-other":   ("photo-1494412651409-8963ce7935a7", 1200, 900),
    "about-engineer": ("photo-1581093588401-fbb62a02f120", 900, 1150),
    "about-drafting": ("photo-1581092160562-40aa08e78837", 1000, 750),
    "cta-hills":      ("photo-1470071459604-3b5ec3a7fe05", 2200, 1000),
    "impact-forest":  ("photo-1441974231531-c6227db76b6e", 1600, 1000),
    "proj-omon":      ("photo-1516937941344-00b4e0337589", 1100, 800),
    "proj-ngason":    ("photo-1611273426858-450d8e3c9fce", 1100, 800),
    "proj-bentre":    ("photo-1532601224476-15c79f2f7a51", 1100, 800),
    "proj-cantho":    ("photo-1504328345606-18bbc8c9d7d1", 1100, 800),
    "proj-solar":     ("photo-1565793298595-6a879b1d9492", 1100, 800),
    "proj-water":     ("photo-1548839140-29a749e1cf4d", 1100, 800),
    "proj-soctrang":  ("photo-1541888946425-d81bb19240f5", 1100, 800),
    "proj-media":     ("photo-1519452575417-564c1401ecc0", 1100, 800),
    "proj-khanhhoa":  ("photo-1581094271901-8022df4466f9", 1100, 800),
    "proj-haiphong":  ("photo-1487958449943-2429e8be8625", 1100, 800),
    "proj-bankan":    ("photo-1501854140801-50d01698950b", 1100, 800),
    "proj-partner":   ("photo-1600880292203-757bb62b4baf", 1100, 800),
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
