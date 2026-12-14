#!/usr/bin/env python3
"""Create the public production build in dist/.

Only the generated public site is copied: minified HTML, CSS and JS plus the
assets the pages actually reference. Source templates, tools and content data
stay out of dist/.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

IMAGE_FILES = [
    "logo-bn.png",
    "logo-bn-light.png",
    "favicon.png",
    "icon-192.png",
    "apple-touch-icon.png",
    "og-cover.jpg",
]
# Build-time only: source map artwork, inline SVG map and marker metadata.
IMAGE_EXCLUDE = {"logo-mark.png", "vietnam-map.svg"}


def find_esbuild() -> str:
    candidates = [
        ROOT / "node_modules/.bin/esbuild",
        ROOT / "node_modules/esbuild/bin/esbuild",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    found = shutil.which("esbuild")
    if found:
        return found
    sys.exit("esbuild not found — run `npm install` in the project root first.")


def run_esbuild(esbuild: str, *args: str) -> None:
    proc = subprocess.run([esbuild, *args], cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.exit(f"esbuild failed:\n{proc.stderr.strip()}")


def minify_html(source: str) -> str:
    protected: list[str] = []

    def stash(match: re.Match) -> str:
        protected.append(match.group(0))
        return f"\x00{len(protected) - 1}\x00"

    text = re.sub(r"<(script|textarea)\b[^>]*>.*?</\1>", stash, source, flags=re.S | re.I)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)

    def compact_json(match: re.Match) -> str:
        try:
            payload = json.loads(match.group(2))
        except ValueError:
            return match.group(0)
        return f"{match.group(1)}{json.dumps(payload, ensure_ascii=False, separators=(',', ':'))}{match.group(3)}"

    text = re.sub(
        r'(<script type="application/ld\+json">)(.*?)(</script>)',
        compact_json,
        text,
        flags=re.S,
    )
    text = re.sub(r"[ \t]*\n[ \t]*", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    text = re.sub(r">\s+<", "><", text)
    text = text.strip()

    def restore(match: re.Match) -> str:
        return protected[int(match.group(1))]

    return re.sub(r"\x00(\d+)\x00", restore, text)


def check_references(pages: list[Path]) -> None:
    missing: list[str] = []
    for page in pages:
        html_text = page.read_text(encoding="utf-8")
        for ref in re.findall(r'(?:href|src)="([^"]+)"', html_text):
            if ref.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                continue
            target = ref.split("#", 1)[0].split("?", 1)[0]
            if target and not (DIST / target).exists():
                missing.append(f"{page.name}: {ref}")
    if missing:
        sys.exit("dist references missing files:\n  " + "\n  ".join(missing))


def main() -> None:
    esbuild = find_esbuild()

    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "assets/css").mkdir(parents=True)
    (DIST / "assets/js").mkdir(parents=True)
    (DIST / "assets/img/photos").mkdir(parents=True)
    (DIST / "assets/fonts").mkdir(parents=True)

    # --- CSS (fonts.css keeps its ../fonts/ URLs, same folder depth in dist/)
    run_esbuild(esbuild, "assets/css/style.css", "--minify", "--charset=utf8",
                "--legal-comments=none", "--outfile=dist/assets/css/style.min.css")
    run_esbuild(esbuild, "assets/css/fonts.css", "--minify", "--charset=utf8",
                "--legal-comments=none", "--outfile=dist/assets/css/fonts.min.css")

    # --- JS: data + behaviour bundled into one minified script, no sourcemaps
    temp_entry = DIST / "assets/js/_entry.tmp.js"
    temp_entry.write_text(
        (ROOT / "assets/js/data.js").read_text(encoding="utf-8")
        + "\n;\n"
        + (ROOT / "assets/js/main.js").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    run_esbuild(esbuild, str(temp_entry.relative_to(ROOT)), "--minify", "--charset=utf8",
                "--legal-comments=none", "--outfile=dist/assets/js/app.min.js")
    temp_entry.unlink()

    # --- fonts referenced by fonts.css
    for font in sorted((ROOT / "assets/fonts").glob("*.woff2")):
        shutil.copy2(font, DIST / "assets/fonts" / font.name)

    # --- images used by the pages
    for name in IMAGE_FILES:
        shutil.copy2(ROOT / "assets/img" / name, DIST / "assets/img" / name)
    for photo in sorted((ROOT / "assets/img/photos").glob("*.webp")):
        shutil.copy2(photo, DIST / "assets/img/photos" / photo.name)

    # --- HTML pages: rewrite to minified assets, then minify markup
    pages: list[Path] = []
    for source_page in sorted(ROOT.glob("*.html")):
        html_text = source_page.read_text(encoding="utf-8")
        html_text = html_text.replace("assets/css/fonts.css", "assets/css/fonts.min.css")
        html_text = html_text.replace("assets/css/style.css", "assets/css/style.min.css")
        html_text = re.sub(
            r'\s*<script src="assets/js/data\.js"></script>\s*<script src="assets/js/main\.js"></script>',
            '<script src="assets/js/app.min.js"></script>',
            html_text,
        )
        minified = minify_html(html_text)
        dest = DIST / source_page.name
        dest.write_text(minified, encoding="utf-8")
        pages.append(dest)

    # --- static extras
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    (DIST / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")

    check_references(pages)

    total = sum(p.stat().st_size for p in DIST.rglob("*") if p.is_file())
    print(f"dist: {len(pages)} pages, {total / 1024 / 1024:.2f} MB")
    for page in pages:
        print(f"  {page.name:16s} {page.stat().st_size / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
