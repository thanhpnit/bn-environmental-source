#!/usr/bin/env python3
"""Download the Wikimedia Commons photographs used by the wastewater website.

Originals/high-resolution thumbs are stored under tools/source/water/ together
with credits_water.json (title, author, licence, source URL). Re-run from the
project root; requests are spaced out to respect the Commons API.
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tools/source/water"
OUT.mkdir(parents=True, exist_ok=True)
CREDITS = OUT / "credits_water.json"
UA = "BN-Water-Site-Build/1.0 (static website asset fetch; one-off)"

# local_key -> Commons file title (without the "File:" prefix)
SOURCES = {
    "hero-digesters": "Newtown Creek Wastewater Treatment Plant - Looking Up.jpg",
    "aerial-tanks-blue-plains": "AERATION TANKS AT THE BLUE PLAINS SEWAGE TREATMENT PLANT ON THE ANACOSTIA RIVER. MORE TANKS ARE BEING ADDED TO MEET... - NARA - 547681.jpg",
    "aeration-newtown-creek": "AERATION TANKS FOR SECONDARY TREATMENT AT THE NEWTOWN CREEK SEWAGE TREATMENT PLANT IN BROOKLYN, NEW YORK, WITH... - NARA - 555792.jpg",
    "clarifier-alcosan": "ALCOSAN Clarifier (6780285644).jpg",
    "aerial-plant-bengaluru": "Doddabommasandra Lake STP Bengaluru sewage treatment plant aerial view India.jpg",
    "digester-eggs": "Newtown Creek Wastewater Treatment Plant - digester eggs - Greenpoint, Brooklyn, New York.jpg",
    "clarifier-cbu": "ČBu, wastewater treatment plant 02.jpg",
    "lab-settleometer": "ALCOSAN Activated Sludge (6926402961).jpg",
    "plant-aerial-basins": "Ara sollenau.jpg",
    "walkway-basin": "RD-Westmoreland -Fayette Municipal Sewage Authority Plant (20210903-RD-LSC-0168).jpg",
    "aeration-basin-usda": "RD-Westmoreland -Fayette Municipal Sewage Authority Plant (20210903-RD-LSC-0260).jpg",
    "belt-press-a": "RD-Westmoreland -Fayette Municipal Sewage Authority Plant (20210903-RD-LSC-0329).jpg",
    "belt-press-b": "RD-Westmoreland -Fayette Municipal Sewage Authority Plant (20210903-RD-LSC-0379).jpg",
    "control-room-koblach": "Koblach-wastewater treatment plant-Abwasserverband Vorderland Koblach-02ASD.jpg",
}


def api(titles: list[str], width: int = 2400) -> dict:
    params = {
        "action": "query",
        "titles": "|".join("File:" + t for t in titles),
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|size",
        "iiurlwidth": str(width),
        "format": "json",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return json.load(urllib.request.urlopen(req, timeout=40))


def strip_html(value: str) -> str:
    return re.sub(r"<[^>]+>", "", value or "").strip()


def main() -> None:
    credits = json.loads(CREDITS.read_text(encoding="utf-8")) if CREDITS.exists() else {}
    titles = [t for t in SOURCES.values() if t not in {v["title"] for v in credits.values()}]
    lookup = {v: k for k, v in SOURCES.items()}

    for title in titles:
        key = lookup[title]
        if (OUT / f"{key}.jpg").exists() and key in credits:
            continue
        try:
            data = api([title])
        except Exception as exc:  # network hiccup: try again once after a pause
            print("retry", key, exc)
            time.sleep(5)
            data = api([title])
        pages = data.get("query", {}).get("pages", {})
        page = next(iter(pages.values()))
        ii = page.get("imageinfo", [{}])[0]
        src = ii.get("thumburl") or ii.get("url")
        if not src:
            print("MISSING", title, page.get("missing"))
            continue
        req = urllib.request.Request(src, headers={"User-Agent": UA})
        raw = urllib.request.urlopen(req, timeout=90).read()
        (OUT / f"{key}.jpg").write_bytes(raw)
        ext = ii.get("extmetadata", {})
        credits[key] = {
            "title": title,
            "author": strip_html(ext.get("Artist", {}).get("value", "")),
            "license": ext.get("LicenseShortName", {}).get("value", ""),
            "license_url": ext.get("LicenseUrl", {}).get("value", ""),
            "source": "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(title.replace(" ", "_")),
            "width": ii.get("thumbwidth") or ii.get("width"),
            "height": ii.get("thumbheight") or ii.get("height"),
        }
        print("saved", key, credits[key]["width"], "x", credits[key]["height"], credits[key]["license"])
        CREDITS.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(2.5)


if __name__ == "__main__":
    main()
