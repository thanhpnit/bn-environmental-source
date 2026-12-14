#!/usr/bin/env python3
"""Create the 1200x630 social share cover (JPEG, supported by Zalo/Facebook)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og-cover.jpg"
W, H = 1200, 630

photo = Image.open(ROOT / "assets/img/photos/hero-wind.webp").convert("RGB")
# cover-crop around the horizon and turbines
scale = max(W / photo.width, H / photo.height)
resized = photo.resize((round(photo.width * scale), round(photo.height * scale)), Image.LANCZOS)
left = (resized.width - W) // 2
top = int((resized.height - H) * 0.55)
cover = resized.crop((left, top, left + W, top + H))

# darken for legibility of logo + headline
shade = Image.new("RGB", (W, H), (7, 27, 21))
cover = Image.blend(cover, shade, 0.42)

grad = Image.new("L", (1, H), 0)
for y in range(H):
    # stronger at the bottom and the left edge
    v = int(110 * (y / H))
    grad.putpixel((0, y), v)
grad = grad.resize((W, H))
cover = Image.composite(Image.new("RGB", (W, H), (7, 27, 21)), cover, grad.point(lambda v: v))

# Left-edge vignette
edge = Image.new("L", (W, 1), 0)
for x in range(W):
    edge.putpixel((x, 0), max(0, int(150 * (1 - x / (W * 0.62)))))
edge = edge.resize((W, H))
cover = Image.composite(Image.new("RGB", (W, H), (7, 27, 21)), cover, edge)

logo = Image.open(ROOT / "assets/img/logo-bn-light.png").convert("RGBA")
logo_h = 92
logo_w = round(logo.width * logo_h / logo.height)
logo = logo.resize((logo_w, logo_h), Image.LANCZOS)
cover.paste(logo, (64, 54), logo)

draw = ImageDraw.Draw(cover)


def load_font(candidates, size):
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


serif = load_font(
    [
        "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/Library/Fonts/Georgia.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ],
    58,
)
sans = load_font(
    [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    20,
)

line1 = "Kiến tạo hạ tầng xanh"
line2 = "cho tương lai Việt Nam."
draw.text((64, 300), line1, font=serif, fill=(245, 241, 232))
draw.text((64, 372), line2, font=serif, fill=(214, 164, 127))
draw.text((64, 540), "BN ENVIRONMENTAL SOLUTIONS  ·  GIẢI PHÁP MÔI TRƯỜNG & NĂNG LƯỢNG BỀN VỮNG", font=sans, fill=(245, 241, 232))

cover.save(OUT, "JPEG", quality=86, optimize=True, progressive=True)
print("saved", OUT.relative_to(ROOT), OUT.stat().st_size, "bytes")
