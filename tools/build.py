#!/usr/bin/env python3
"""Assemble the static BN Environmental Solutions site.

Reads src/base.html, src/pages/*.html and src/partials/*, combines them with
the structured content in tools/content.py, and writes the deployable pages,
assets/js/data.js and the inline Vietnam map to the project root.
"""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

from content import (
    CATEGORIES,
    NEWS,
    NEWS_CATS,
    PROJECTS,
    category_label,
    news_category_label,
)

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
YEAR = date.today().year
# Public origin of the production site (used for canonical + social preview tags).
SITE_URL = "https://thanhpnit.github.io/bn-environmental-web/"

CONTACT = {
    "legal_name": "Công ty Cổ phần BN Environmental Solutions",
    "address": "Số 8 – NO6A, Khu đô thị mới Dịch Vọng, Phường Dịch Vọng, Quận Cầu Giấy, TP Hà Nội",
    "phone": "024 6294 3999",
    "phone_href": "tel:02462943999",
    "email": "moitruongbaongoc.ltd@gmail.com",
    "hours": "Thứ Hai – Thứ Sáu, 08:00 – 17:30",
    "facebook": "https://www.facebook.com/ITGreenvn-167262690099731/",
}

REGIONS = [
    ("tat-ca", "Tất cả"),
    ("bac", "Miền Bắc"),
    ("trung", "Miền Trung"),
    ("nam", "Miền Nam"),
]

PROVINCES = [
    ("Hà Nội", "hanoi", "bac"),
    ("Hải Phòng", "haiphong", "bac"),
    ("Bắc Kạn", "backan", "bac"),
    ("Nam Định", "namdinh", "bac"),
    ("Thái Bình", "thaibinh", "bac"),
    ("Thanh Hoá", "thanhhoa", "trung"),
    ("Thừa Thiên Huế", "tthue", "trung"),
    ("Đà Nẵng", "danang", "trung"),
    ("Quảng Nam", "quangnam", "trung"),
    ("Cần Thơ", "cantho", "nam"),
    ("Sóc Trăng", "soctrang", "nam"),
    ("Bà Rịa – Vũng Tàu", "baria", "nam"),
    ("Trà Vinh", "travinh", "nam"),
    ("Bạc Liêu", "baclieu", "nam"),
    ("Đồng Nai", "dongnai", "nam"),
    ("Bình Thuận", "binhthuan", "nam"),
    ("TP. Hồ Chí Minh", "hcm", "nam"),
    ("Bình Dương", "binhduong", "nam"),
    ("Tây Ninh", "tayninh", "nam"),
]
ACTIVE_PROVINCE_IDS = {p[1] for p in PROVINCES}

NAV = [
    {
        "key": "gioi-thieu",
        "label": "Giới thiệu",
        "href": "gioi-thieu.html",
        "children": [
            {"label": "Giới thiệu chung", "href": "gioi-thieu.html"},
            {"label": "Tầm nhìn & sứ mệnh", "href": "gioi-thieu.html#tam-nhin"},
            {"label": "Quy trình triển khai", "href": "gioi-thieu.html#quy-trinh"},
        ],
    },
    {
        "key": "du-an",
        "label": "Dự án",
        "href": "du-an.html",
        "children": [{"label": "Tất cả dự án", "href": "du-an.html"}]
        + [{"label": c["label"], "href": f"du-an.html?cat={c['slug']}"} for c in CATEGORIES],
    },
    {"key": "tac-dong", "label": "Tác động", "href": "tac-dong.html"},
    {
        "key": "tin-tuc",
        "label": "Tin tức",
        "href": "tin-tuc.html",
        "children": [{"label": "Tất cả tin tức", "href": "tin-tuc.html"}]
        + [{"label": c["label"], "href": f"tin-tuc.html?cat={c['slug']}"} for c in NEWS_CATS],
    },
    {"key": "tuyen-dung", "label": "Tuyển dụng", "href": "tuyen-dung.html"},
    {"key": "doi-tac", "label": "Đối tác", "href": "doi-tac.html"},
    {"key": "lien-he", "label": "Liên hệ", "href": "lien-he.html"},
]


def e(value: object) -> str:
    return html.escape(str(value), quote=True)


def icon(name: str, cls: str = "") -> str:
    klass = f"icon {cls}".strip()
    return f'<svg class="{klass}" aria-hidden="true"><use href="#icon-{name}"></use></svg>'


def iso_date(display: str) -> str:
    d, m, y = display.split("/")
    return f"{y}-{m}-{d}"


# --------------------------------------------------------------------------
# Header / footer
# --------------------------------------------------------------------------
def render_header(active: str) -> str:
    items = []
    for item in NAV:
        children = item.get("children")
        classes = "nav-item"
        if children:
            classes += " has-sub"
        if item["key"] == active:
            classes += " is-active"
        caret = ""
        if children:
            caret = f' <svg class="nav-caret" aria-hidden="true"><use href="#icon-chevron-down"></use></svg>'

        inner = f'<a class="nav-link" href="{item["href"]}">{e(item["label"])}{caret}</a>'
        if children:
            inner += (
                '<button class="sub-toggle" type="button" aria-expanded="false" '
                f'aria-label="Mở danh mục {e(item["label"])}">'
                f'<svg class="icon" aria-hidden="true"><use href="#icon-chevron-down"></use></svg></button>'
            )
            sublinks = "".join(
                f'<li><a href="{c["href"]}">{e(c["label"])}'
                f'<svg class="icon" aria-hidden="true"><use href="#icon-arrow-right"></use></svg></a></li>'
                for c in children
            )
            inner += f'<ul class="submenu">{sublinks}</ul>'
        items.append(f'<li class="{classes}">{inner}</li>')

    return f'''<header class="site-header" data-header>
  <div class="topbar">
    <div class="container topbar__inner">
      <p class="topbar__note">Chuyên sâu xử lý nước thải</p>
      <div class="topbar__links">
        <a href="{CONTACT["phone_href"]}">{icon("phone")}<span>{CONTACT["phone"]}</span></a>
        <a href="mailto:{CONTACT["email"]}">{icon("mail")}<span>{CONTACT["email"]}</span></a>
      </div>
    </div>
  </div>
  <div class="header-bar">
    <div class="container header-inner">
      <a class="brand" href="index.html" aria-label="BN Environmental Solutions — Trang chủ">
        <img src="assets/img/logo-bn.png" alt="BN Environmental Solutions" width="101" height="50">
      </a>
      <nav class="main-nav" id="primary-nav" aria-label="Điều hướng chính" data-nav>
        <ul class="nav-list">{"".join(items)}</ul>
        <a class="btn btn--primary nav-panel-cta" href="lien-he.html">Gửi yêu cầu {icon("arrow-right")}</a>
      </nav>
      <a class="btn btn--primary btn--sm header-cta" href="lien-he.html">Gửi yêu cầu {icon("arrow-right")}</a>
      <button class="nav-toggle" type="button" aria-label="Mở menu" aria-expanded="false" aria-controls="primary-nav" data-nav-toggle>
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</header>'''


def render_footer() -> str:
    text = (SRC / "partials/footer.html").read_text(encoding="utf-8")
    return text.replace("{{year}}", str(YEAR))


# --------------------------------------------------------------------------
# Cards
# --------------------------------------------------------------------------
def project_card(project: dict) -> str:
    slug = project["slug"]
    title = e(project["title"])
    delay = ""
    return f'''<article class="project-card" data-cat="{project["cat"]}" data-reveal style="{delay}">
  <div class="project-card__thumb">
    <img src="assets/img/photos/{project["image"]}.webp" alt="{title}" width="1100" height="800" loading="lazy">
    <span class="project-card__tag">{e(category_label(project["cat"]))}</span>
    <span class="project-card__status" data-status="{project["status_kind"]}">{e(project["status"])}</span>
  </div>
  <div class="project-card__content">
    <div class="project-card__meta">
      <span>{icon("pin")}{e(project["location"])}</span>
      <span>{icon("calendar")}{e(project["year"])}</span>
    </div>
    <h3 class="project-card__title">{title}</h3>
    <p class="project-card__excerpt">{e(project["excerpt"])}</p>
    <div class="project-card__foot">
      <span>Xem chi tiết</span>{icon("arrow-up-right")}
    </div>
  </div>
  <button class="card-hit" type="button" data-project="{slug}" aria-label="Xem chi tiết dự án: {title}"></button>
</article>'''


def project_row(project: dict) -> str:
    title = e(project["title"])
    return f'''<a class="project-row" href="du-an.html?du-an={project["slug"]}" data-reveal>
  <span class="project-row__year">{e(project["year"])}</span>
  <span class="project-row__title">{title}<span class="project-row__loc">{e(project["location"])}</span></span>
  <span class="project-row__cat">{e(category_label(project["cat"]))}</span>
  <span class="project-row__arrow">{icon("arrow-up-right")}</span>
</a>'''


def news_meta(item: dict) -> str:
    return (
        f'<div class="news-meta"><span class="tag">{e(news_category_label(item["cat"]))}</span>'
        f'<time datetime="{iso_date(item["date"])}">{e(item["date"])}</time></div>'
    )


def news_card(item: dict) -> str:
    title = e(item["title"])
    return f'''<article class="news-card" data-cat="{item["cat"]}" data-reveal>
  <div class="news-card__thumb">
    <img src="assets/img/photos/{item["image"]}.webp" alt="{title}" width="1200" height="750" loading="lazy">
  </div>
  <div class="news-card__body">
    {news_meta(item)}
    <h3>{title}</h3>
    <p>{e(item["excerpt"])}</p>
    <div class="news-card__foot"><span>Đọc tiếp</span>{icon("arrow-right")}</div>
  </div>
  <button class="card-hit" type="button" data-news="{item["slug"]}" aria-label="Đọc bài: {title}"></button>
</article>'''


def news_featured(item: dict) -> str:
    title = e(item["title"])
    return f'''<article class="news-featured" data-reveal>
  <div class="news-featured__thumb">
    <img src="assets/img/photos/{item["image"]}.webp" alt="{title}" width="1200" height="675">
  </div>
  <div class="news-featured__body">
    {news_meta(item)}
    <h3>{title}</h3>
    <p>{e(item["excerpt"])}</p>
    <div class="news-featured__foot">
      <a class="link-arrow" href="tin-tuc.html?bai={item["slug"]}">Đọc bài viết {icon("arrow-right")}</a>
    </div>
  </div>
</article>'''


def news_row(item: dict) -> str:
    title = e(item["title"])
    return f'''<a class="news-row" href="tin-tuc.html?bai={item["slug"]}" data-reveal>
  <span class="news-row__thumb">
    <img src="assets/img/photos/{item["image"]}.webp" alt="" width="112" height="84" loading="lazy">
  </span>
  <div class="news-row__body">
    {news_meta(item)}
    <h3>{title}</h3>
  </div>
</a>'''


def sector_cards() -> str:
    cards = []
    for i, cat in enumerate(CATEGORIES, start=1):
        cards.append(f'''<a class="sector-card" href="du-an.html?cat={cat["slug"]}" data-reveal>
  <img src="assets/img/photos/{cat["image"]}.webp" alt="" width="1200" height="900" loading="lazy">
  <span class="sector-card__index">{i:02d}</span>
  <span class="sector-card__icon">{icon(cat["icon"])}</span>
  <span class="sector-card__body">
    <span class="sector-card__kicker">{e(cat["kicker"])}</span>
    <span class="sector-card__title">{e(cat["label"])}</span>
    <span class="sector-card__desc">{e(cat["desc"])}</span>
    <span class="sector-card__more">Khám phá {icon("arrow-right")}</span>
  </span>
</a>''')
    return "\n".join(cards)


def project_filters() -> str:
    buttons = ['<button class="filter-btn is-active" type="button" data-filter="all" aria-pressed="true">Tất cả<small>%d</small></button>' % len(PROJECTS)]
    for cat in CATEGORIES:
        count = sum(1 for p in PROJECTS if p["cat"] == cat["slug"])
        buttons.append(
            f'<button class="filter-btn" type="button" data-filter="{cat["slug"]}" aria-pressed="false">'
            f'{e(cat["label"])}<small>{count}</small></button>'
        )
    return '<div class="filter-bar" role="group" aria-label="Lọc dự án theo lĩnh vực" data-filter-group="projects">' + "".join(buttons) + "</div>"


def news_tabs() -> str:
    buttons = ['<button class="filter-btn is-active" type="button" data-filter="all" aria-pressed="true">Tất cả<small>%d</small></button>' % len(NEWS)]
    for cat in NEWS_CATS:
        count = sum(1 for n in NEWS if n["cat"] == cat["slug"])
        buttons.append(
            f'<button class="filter-btn" type="button" data-filter="{cat["slug"]}" aria-pressed="false">'
            f'{e(cat["label"])}<small>{count}</small></button>'
        )
    return '<div class="filter-bar" role="group" aria-label="Lọc tin tức" data-filter-group="news">' + "".join(buttons) + "</div>"


def province_chips() -> str:
    out = []
    for name, pid, region in PROVINCES:
        out.append(
            f'<button class="loc-chip" type="button" data-prov="{pid}" data-region="{region}">{e(name)}</button>'
        )
    return "\n".join(out)


def region_tabs() -> str:
    out = []
    for slug, label in REGIONS:
        pressed = "true" if slug == "tat-ca" else "false"
        active = " is-active" if slug == "tat-ca" else ""
        out.append(
            f'<button class="loc-tab{active}" type="button" data-region-filter="{slug}" aria-pressed="{pressed}">{label}</button>'
        )
    return "\n".join(out)


def inline_map() -> str:
    raw = (ROOT / "assets/img/vietnam-map.svg").read_text(encoding="utf-8")
    raw = re.sub(r"<\?xml[^>]*\?>", "", raw, count=1).strip()
    raw = raw.replace(
        '<svg\n\txmlns="http://www.w3.org/2000/svg"\n\tviewBox="0 0 812 873"\n\taria-label="Map of Vietnam"',
        '<svg class="vn-map" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 812 873" '
        'role="img" aria-label="Bản đồ Việt Nam với các tỉnh thành có hoạt động của BN" data-vn-map',
        1,
    )
    if 'class="vn-map"' not in raw:
        # Attribute order changed upstream — inject class into the opening tag.
        raw = re.sub(r"<svg\b", '<svg class="vn-map" data-vn-map', raw, count=1)

    def mark_path(match: re.Match) -> str:
        pid = match.group(1)
        cls = "prov is-active" if pid in ACTIVE_PROVINCE_IDS else "prov"
        return f'<path class="{cls}" id="{pid}"'

    raw = re.sub(r'<path\s+id="([^"]+)"', mark_path, raw)
    return raw


# --------------------------------------------------------------------------
# data.js
# --------------------------------------------------------------------------
def data_js() -> str:
    payload = {
        "projects": {
            p["slug"]: {
                "title": p["title"],
                "cat": p["cat"],
                "category": category_label(p["cat"]),
                "location": p["location"],
                "year": p["year"],
                "status": p["status"],
                "statusKind": p["status_kind"],
                "image": f"assets/img/photos/{p['image']}.webp",
                "excerpt": p["excerpt"],
                "body": p["body"],
                "facts": [{"label": a, "value": b} for a, b in p["facts"]],
            }
            for p in PROJECTS
        },
        "news": {
            n["slug"]: {
                "title": n["title"],
                "date": n["date"],
                "dateIso": iso_date(n["date"]),
                "cat": n["cat"],
                "category": news_category_label(n["cat"]),
                "image": f"assets/img/photos/{n['image']}.webp",
                "excerpt": n["excerpt"],
                "body": n["body"],
            }
            for n in NEWS
        },
    }
    return (
        "/* Generated by tools/build.py from tools/content.py — edit there. */\n"
        "window.BN_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n"
    )


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
PAGES = [
    {
        "out": "index.html",
        "src": "index.html",
        "nav": "home",
        "body_class": "page-home",
        "title": "BN Environmental Solutions — Chuyên sâu xử lý nước thải",
        "description": "BN Environmental Solutions tư vấn, thiết kế, thi công và vận hành hệ thống xử lý nước thải công nghiệp, sinh hoạt, y tế đạt QCVN 40:2025/BTNMT và QCVN 14:2025/BTNMT. 45+ công trình, 19 tỉnh thành.",
        "og_image": "assets/img/photos/hero-water.webp",
        "preload": '<link rel="preload" as="image" href="assets/img/photos/hero-water.webp" fetchpriority="high">',
        "structured": True,
    },
    {
        "out": "gioi-thieu.html",
        "src": "gioi-thieu.html",
        "nav": "gioi-thieu",
        "body_class": "page-about",
        "title": "Giới thiệu | BN Environmental Solutions — Xử lý nước thải",
        "description": "Tìm hiểu về BN Environmental Solutions: câu chuyện, tầm nhìn, sứ mệnh và quy trình triển khai hệ thống xử lý nước thải từ khảo sát đến vận hành ổn định.",
        "og_image": "assets/img/photos/about-drafting.webp",
        "preload": "",
    },
    {
        "out": "du-an.html",
        "src": "du-an.html",
        "nav": "du-an",
        "body_class": "page-projects",
        "title": "Dự án xử lý nước thải | BN Environmental Solutions",
        "description": "Các dự án xử lý nước thải tiêu biểu của BN Environmental Solutions: khu công nghiệp, đô thị, bệnh viện, thủy sản, dệt nhuộm, giấy, chăn nuôi và tái sử dụng nước.",
        "og_image": "assets/img/photos/proj-kcn-dong-nai.webp",
        "preload": "",
    },
    {
        "out": "tac-dong.html",
        "src": "tac-dong.html",
        "nav": "tac-dong",
        "body_class": "page-impact",
        "title": "Tác động | BN Environmental Solutions — Xử lý nước thải",
        "description": "Vốn đầu tư, số người được phục vụ, việc làm và chất lượng nguồn nước — bốn thước đo tác động của các hệ thống xử lý nước thải BN Environmental Solutions.",
        "og_image": "assets/img/photos/impact-forest.webp",
        "preload": "",
    },
    {
        "out": "tin-tuc.html",
        "src": "tin-tuc.html",
        "nav": "tin-tuc",
        "body_class": "page-news",
        "title": "Tin tức xử lý nước thải | BN Environmental Solutions",
        "description": "Tin dự án và tin tức chung về xử lý nước thải: QCVN 40:2025/BTNMT, công nghệ AAO, MBBR, UASB, MBR, vận hành trạm và quan trắc tự động.",
        "og_image": "assets/img/photos/proj-kcn-dong-nai.webp",
        "preload": "",
    },
    {
        "out": "tuyen-dung.html",
        "src": "tuyen-dung.html",
        "nav": "tuyen-dung",
        "body_class": "page-careers",
        "title": "Tuyển dụng | BN Environmental Solutions — Xử lý nước thải",
        "description": "Cơ hội nghề nghiệp ngành xử lý nước thải tại BN Environmental Solutions: kỹ sư vận hành, kỹ sư thiết kế công nghệ nước thải, QA/QC quan trắc, kỹ sư cơ điện.",
        "og_image": "assets/img/photos/careers-team.webp",
        "preload": "",
    },
    {
        "out": "doi-tac.html",
        "src": "doi-tac.html",
        "nav": "doi-tac",
        "body_class": "page-partners",
        "title": "Đối tác & công nghệ | BN Environmental Solutions",
        "description": "Nền tảng công nghệ xử lý nước thải và các hình thức hợp tác cùng BN Environmental Solutions: tổng thầu EPC, O&M trọn gói, chuyển giao công nghệ, đồng đầu tư.",
        "og_image": "assets/img/photos/proj-partner.webp",
        "preload": "",
    },
    {
        "out": "lien-he.html",
        "src": "lien-he.html",
        "nav": "lien-he",
        "body_class": "page-contact",
        "title": "Liên hệ | BN Environmental Solutions — Xử lý nước thải",
        "description": "Liên hệ BN Environmental Solutions — Số 8 NO6A, Khu đô thị mới Dịch Vọng, Cầu Giấy, Hà Nội. Hotline 024 6294 3999, email moitruongbaongoc.ltd@gmail.com.",
        "og_image": "assets/img/photos/hero-water.webp",
        "preload": "",
    },
    {
        "out": "nguon-anh.html",
        "src": "nguon-anh.html",
        "nav": "",
        "body_class": "page-credits",
        "title": "Nguồn ảnh & bản quyền | BN Environmental Solutions",
        "description": "Nguồn ảnh, giấy phép và bản quyền của các hình ảnh, bản đồ, font chữ được sử dụng trên website BN Environmental Solutions.",
        "og_image": "assets/img/photos/og-cover.jpg",
        "preload": "",
    },
]

CREDITS_USAGE = {
    "hero-digesters": "hero-water.webp (và ảnh chia sẻ og-cover.jpg)",
    "aerial-tanks-blue-plains": "proj-kcn-dong-nai.webp",
    "aeration-newtown-creek": "proj-thuy-san-soc-trang.webp",
    "clarifier-alcosan": "proj-do-thi-can-tho.webp",
    "aerial-plant-bengaluru": "proj-chan-nuoi-binh-duong.webp",
    "digester-eggs": "proj-giay-binh-thuan.webp",
    "clarifier-cbu": "sector-sinh-hoat.webp",
    "lab-settleometer": "proj-benh-vien-hai-phong.webp",
    "plant-aerial-basins": "proj-kcn-quang-nam.webp",
    "walkway-basin": "proj-cai-tao-ha-noi.webp",
    "aeration-basin-usda": "sector-cong-nghiep.webp",
    "belt-press-a": "proj-det-nhuom-tra-vinh.webp",
    "belt-press-b": "proj-thuc-pham-da-nang.webp",
    "control-room-koblach": "proj-quan-trac-bac-lieu.webp",
}

UNSPLASH_ASSETS = {
    "about-engineer.webp": "photo-1581093588401-fbb62a02f120",
    "sector-van-hanh.webp (từ about-engineer)": "photo-1581093588401-fbb62a02f120",
    "about-drafting.webp": "photo-1581092160562-40aa08e78837",
    "sector-tu-van.webp (từ about-drafting)": "photo-1581092160562-40aa08e78837",
    "careers-team.webp": "photo-1556761175-b413da4baf72",
    "cta-hills.webp": "photo-1470071459604-3b5ec3a7fe05",
    "impact-forest.webp": "photo-1441974231531-c6227db76b6e",
    "proj-media.webp": "photo-1519452575417-564c1401ecc0",
    "proj-partner.webp": "photo-1600880292203-757bb62b4baf",
    "sector-water.webp": "photo-1504893524553-b855bce32c67",
    "sector-y-te.webp (từ ảnh phòng lab)": "photo-1581094271901-8022df4466f9",
    "proj-tai-su-dung-tphcm.webp (từ ảnh ly nước)": "photo-1548839140-29a749e1cf4d",
}


def credits_commons() -> str:
    credits = json.loads((ROOT / "tools/source/water/credits_water.json").read_text(encoding="utf-8"))
    items = []
    for key, usage in CREDITS_USAGE.items():
        c = credits[key]
        license_html = e(c["license"])
        if c.get("license_url"):
            license_html = f'<a href="{e(c["license_url"])}" target="_blank" rel="noopener">{license_html}</a>'
        author = c.get("author") or "Không rõ tác giả"
        items.append(
            '<article class="credit-item">'
            f'<div><h3>{e(usage)}</h3>'
            f'<p><a href="{e(c["source"])}" target="_blank" rel="noopener">{e(c["title"])}</a> — {e(author)}</p></div>'
            f'<div class="credit-meta">{license_html}</div>'
            "</article>"
        )
    return "\n".join(items)


def credits_unsplash() -> str:
    items = []
    for usage, photo_id in UNSPLASH_ASSETS.items():
        url = f"https://unsplash.com/photos/{photo_id}"
        items.append(
            '<article class="credit-item">'
            f'<div><h3>{e(usage)}</h3>'
            f'<p><a href="{e(url)}" target="_blank" rel="noopener">{e(photo_id)}</a></p></div>'
            '<div class="credit-meta"><a href="https://unsplash.com/license" target="_blank" rel="noopener">Unsplash License</a></div>'
            "</article>"
        )
    return "\n".join(items)


STRUCTURED_DATA = (
    '<script type="application/ld+json">'
    + json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": "BN Environmental Solutions",
            "url": SITE_URL,
            "description": "Tư vấn, thiết kế, thi công và vận hành hệ thống xử lý nước thải công nghiệp, sinh hoạt và y tế tại Việt Nam.",
            "email": CONTACT["email"],
            "telephone": "+84 24 6294 3999",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "Số 8 – NO6A, Khu đô thị mới Dịch Vọng, Phường Dịch Vọng",
                "addressLocality": "Quận Cầu Giấy, Hà Nội",
                "addressCountry": "VN",
            },
            "sameAs": [CONTACT["facebook"]],
        },
        ensure_ascii=False,
    )
    + "</script>"
)


def build() -> None:
    base = (SRC / "base.html").read_text(encoding="utf-8")
    icons = (SRC / "partials/icons.svg").read_text(encoding="utf-8").strip()
    footer = render_footer()

    featured_projects = [p for p in PROJECTS if p["featured"]][:3]
    secondary_projects = [p for p in PROJECTS if not p["featured"]][:3]
    home_news = NEWS[:4]
    home_news_featured, home_news_rest = home_news[0], home_news[1:]

    map_meta = json.loads((ROOT / "assets/img/photos/map-hanoi.json").read_text(encoding="utf-8"))

    shared = {
        "icons": icons,
        "footer": footer,
        "map_x": str(map_meta["x"]),
        "map_y": str(map_meta["y"]),
        "vietnam_map": inline_map(),
        "province_chips": province_chips(),
        "region_tabs": region_tabs(),
        "sector_cards": sector_cards(),
        "home_project_cards": "\n".join(project_card(p) for p in featured_projects),
        "home_project_rows": "\n".join(project_row(p) for p in secondary_projects),
        "home_news_featured": news_featured(home_news_featured),
        "home_news_rows": "\n".join(news_row(n) for n in home_news_rest),
        "project_filters": project_filters(),
        "projects_grid": "\n".join(project_card(p) for p in PROJECTS),
        "news_tabs": news_tabs(),
        "news_grid": "\n".join(news_card(n) for n in NEWS),
        "credits_commons": credits_commons(),
        "credits_unsplash": credits_unsplash(),
    }

    token_re = re.compile(r"\{\{\s*([\w]+)\s*\}\}")

    def substitute(text: str, mapping: dict, where: str) -> str:
        def repl(match: re.Match) -> str:
            key = match.group(1)
            if key not in mapping:
                raise KeyError(f"{where}: unknown token {{{{{key}}}}}")
            return mapping[key]

        result = token_re.sub(repl, text)
        leftover = token_re.search(result)
        if leftover:
            raise KeyError(f"{where}: unresolved token {leftover.group(0)}")
        return result

    for page in PAGES:
        body_src = (SRC / "pages" / page["src"]).read_text(encoding="utf-8")
        body = substitute(body_src, shared, page["src"])
        canonical = SITE_URL if page["out"] == "index.html" else SITE_URL + page["out"]
        mapping = {
            "title": e(page["title"]),
            "description": e(page["description"]),
            "og_image": SITE_URL + "assets/img/og-cover.jpg",
            "canonical": canonical,
            "preload": page["preload"],
            "body_class": page["body_class"],
            "header": render_header(page["nav"]),
            "structured_data": STRUCTURED_DATA if page.get("structured") else "",
            "year": str(YEAR),
            "body": body,
            **shared,
        }
        doc = substitute(base, mapping, page["out"])
        (ROOT / page["out"]).write_text(doc, encoding="utf-8")
        print(f"built {page['out']:16s} {len(doc) / 1024:6.1f} KB")

    (ROOT / "assets/js/data.js").write_text(data_js(), encoding="utf-8")
    print("built assets/js/data.js")


if __name__ == "__main__":
    build()
