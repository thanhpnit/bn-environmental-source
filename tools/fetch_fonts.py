#!/usr/bin/env python3
"""Download the latin + vietnamese woff2 subsets used by the site and emit fonts.css."""
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets/fonts"
CSS_OUT = ROOT / "assets/css/fonts.css"
FONT_DIR.mkdir(parents=True, exist_ok=True)
CSS_OUT.parent.mkdir(parents=True, exist_ok=True)

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
FAMILIES = [
    ("Be Vietnam Pro", "Be+Vietnam+Pro:ital,wght@0,300;0,400;0,500;0,600;0,700"),
    ("Playfair Display", "Playfair+Display:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500"),
]
KEEP = {"latin", "vietnamese"}


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


blocks = []
for family, query in FAMILIES:
    css = get(f"https://fonts.googleapis.com/css2?family={query}&display=swap").decode("utf-8")
    pattern = re.compile(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*\{[^}]+\})", re.S)
    for subset, block in pattern.findall(css):
        if subset not in KEEP:
            continue
        style = re.search(r"font-style:\s*(\w+)", block).group(1)
        weight = re.search(r"font-weight:\s*(\d+)", block).group(1)
        url = re.search(r"url\((https://[^)]+\.woff2)\)", block).group(1)
        slug = f"{family.lower().replace(' ', '-')}-{weight}{'-italic' if style == 'italic' else ''}-{subset}.woff2"
        dest = FONT_DIR / slug
        if not dest.exists():
            dest.write_bytes(get(url))
        unicode_range = re.search(r"unicode-range:\s*([^;]+);", block).group(1).strip()
        blocks.append(
            "@font-face {\n"
            f"  font-family: '{family}';\n"
            f"  font-style: {style};\n"
            f"  font-weight: {weight};\n"
            "  font-display: swap;\n"
            f"  src: url('../fonts/{slug}') format('woff2');\n"
            f"  unicode-range: {unicode_range};\n"
            "}"
        )
        print("saved", slug, dest.stat().st_size)

CSS_OUT.write_text("/* Self-hosted Google Fonts (SIL Open Font License) */\n" + "\n".join(blocks) + "\n", encoding="utf-8")
print("wrote", CSS_OUT.relative_to(ROOT))
