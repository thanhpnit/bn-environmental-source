#!/usr/bin/env python3
"""Crop + grade the downloaded wastewater photographs into site webp assets."""
from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools/source/water"
OUT = ROOT / "assets/img/photos"

# output name: (source key, width, height, focus_x, focus_y)
NEW_IMAGES = {
    "hero-water":            ("hero-digesters", 2200, 1300, 0.50, 0.38),
    "sector-cong-nghiep":    ("aeration-basin-usda", 1200, 900, 0.50, 0.55),
    "sector-sinh-hoat":      ("clarifier-cbu", 1200, 900, 0.50, 0.50),
    "proj-kcn-dong-nai":     ("aerial-tanks-blue-plains", 1100, 800, 0.50, 0.55),
    "proj-do-thi-can-tho":   ("clarifier-alcosan", 1100, 800, 0.50, 0.55),
    "proj-thuy-san-soc-trang": ("aeration-newtown-creek", 1100, 800, 0.50, 0.55),
    "proj-det-nhuom-tra-vinh": ("belt-press-a", 1100, 800, 0.50, 0.50),
    "proj-benh-vien-hai-phong": ("lab-settleometer", 1100, 800, 0.50, 0.50),
    "proj-cai-tao-ha-noi":   ("walkway-basin", 1100, 800, 0.50, 0.50),
    "proj-chan-nuoi-binh-duong": ("aerial-plant-bengaluru", 1100, 800, 0.50, 0.50),
    "proj-thuc-pham-da-nang": ("belt-press-b", 1100, 800, 0.50, 0.55),
    "proj-giay-binh-thuan":  ("digester-eggs", 1100, 800, 0.55, 0.50),
    "proj-kcn-quang-nam":    ("plant-aerial-basins", 1100, 800, 0.50, 0.50),
    "proj-quan-trac-bac-lieu": ("control-room-koblach", 1100, 800, 0.50, 0.50),
}

# existing images reused under a clearer name
COPIES = {
    "sector-y-te": "proj-khanhhoa",
    "sector-tu-van": "about-drafting",
    "sector-van-hanh": "about-engineer",
    "proj-tai-su-dung-tphcm": "proj-water",
}


def cover_crop(image: Image.Image, width: int, height: int, fx: float, fy: float) -> Image.Image:
    scale = max(width / image.width, height / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
    left = round((resized.width - width) * fx)
    top = round((resized.height - height) * fy)
    return resized.crop((left, top, left + width, top + height))


def grade(image: Image.Image, strength: float = 1.0) -> Image.Image:
    image = ImageEnhance.Color(image).enhance(1 - 0.16 * strength)
    image = ImageEnhance.Contrast(image).enhance(1 + 0.05 * strength)
    image = ImageEnhance.Brightness(image).enhance(1 - 0.04 * strength)
    tint = Image.new("RGB", image.size, (18, 48, 40))
    return Image.blend(image, tint, 0.05 * strength)


def main() -> None:
    for out_name, (src_key, w, h, fx, fy) in NEW_IMAGES.items():
        src = SRC / f"{src_key}.jpg"
        if not src.exists():
            raise SystemExit(f"missing source image: {src} — run tools/fetch_photos_water.py first")
        image = Image.open(src).convert("RGB")
        strength = 1.15 if out_name == "hero-water" else 1.0
        result = grade(cover_crop(image, w, h, fx, fy), strength)
        dest = OUT / f"{out_name}.webp"
        result.save(dest, "WEBP", quality=76, method=6)
        print(f"{out_name:28s} {w}x{h} {dest.stat().st_size / 1024:6.1f} KB <- {src_key}")

    for out_name, base in COPIES.items():
        src = OUT / f"{base}.webp"
        if not src.exists():
            raise SystemExit(f"missing base image: {src}")
        shutil.copy2(src, OUT / f"{out_name}.webp")
        print(f"{out_name:28s} copied from {base}.webp")


if __name__ == "__main__":
    main()
