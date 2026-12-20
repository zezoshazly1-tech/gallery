#!/usr/bin/env python3
"""
بيبني المعرض: يقرا مجلدات images/<التصنيف>/، يعمل نسخة مصغرة (thumb) لكل صورة،
ويكتب index.json اللي الصفحة بتقراه.

الاستخدام:
    pip install Pillow
    python3 build.py
"""
import html
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("لازم تثبت Pillow الأول:  pip install Pillow")

ROOT = Path(__file__).resolve().parent
IMG_DIR = ROOT / "images"
INDEX = ROOT / "index.json"
CAPTIONS = ROOT / "captions.json"

THUMB_DIR = "thumbs"

SITE_URL = "https://zezoshazly1-tech.github.io/gallery/"
CONFIG_JS = ROOT / "js" / "config.js"
INDEX_HTML = ROOT / "index.html"
SITEMAP = ROOT / "sitemap.xml"
ROBOTS = ROOT / "robots.txt"
SEO_START = "<!-- build:seo -->"
SEO_END = "<!-- /build:seo -->"
TAGLINE = "معرض صور"
GOOGLE_VERIFICATION = "HZSklAXqhjJNEo8VsmeXu2qS2qd06XKvVk9d13GHMxM"
DESCRIPTION = "معرض صور: تصنيفات، بحث، وعرض بالحجم الكامل."
THUMB_MAX = 600
THUMB_QUALITY = 78
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

# أسماء التصنيفات بالعربي والإنجليزي.
# عايز تصنيف جديد؟ اعمل مجلد تحت images/ وضيف سطر هنا (أو سيبه وهياخد اسم المجلد).
LABELS = {
    "nature": ("طبيعة", "Nature"),
    "city": ("مدينة", "City"),
    "sea": ("بحر", "Sea"),
    "animals": ("حيوانات", "Animals"),
    "art": ("فن", "Art"),
}


def load_json(path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print(f"تحذير: مش قادر أقرا {path.name}: {exc}")
    return default


def read_site_name():
    """اسم الموقع من js/config.js — نفس السطر اللي بيغيّر الاسم في الصفحة."""
    try:
        text = CONFIG_JS.read_text(encoding="utf-8")
        m = re.search(r"name:\s*'([^']*)'", text) or re.search(r'name:\s*"([^"]*)"', text)
        if m and m.group(1).strip():
            return m.group(1).strip()
    except Exception:  # noqa: BLE001
        pass
    return "Coosy"


def seo_block(site_name, images):
    title = f"{site_name} — {TAGLINE}"
    first = images[0] if images else {"file": "images/nature/sunrise.jpg", "name_ar": site_name}
    og_image = SITE_URL + first["file"]
    og_alt = first.get("name_ar") or site_name
    ld = {
        "@context": "https://schema.org",
        "@type": "ImageGallery",
        "name": site_name,
        "alternateName": title,
        "url": SITE_URL,
        "description": DESCRIPTION,
        "inLanguage": "ar",
        "isFamilyFriendly": True,
        "image": [
            {
                "@type": "ImageObject",
                "contentUrl": SITE_URL + img["file"],
                "name": img["name_ar"],
                "caption": f'{img["name_ar"]} — {img["name_en"]}',
                "width": img["w"],
                "height": img["h"],
            }
            for img in images
        ],
    }
    e = html.escape
    return f"""{SEO_START}
<meta name="google-site-verification" content="{GOOGLE_VERIFICATION}">
<title>{e(title)}</title>
<meta name="description" content="{e(DESCRIPTION)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{SITE_URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(site_name)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(DESCRIPTION)}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:alt" content="{e(og_alt)}">
<meta property="og:locale" content="ar_AR">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(DESCRIPTION)}">
<meta name="twitter:image" content="{og_image}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
{SEO_END}"""


def write_seo(site_name, images):
    """يحط بلوك الـSEO (title / description / OG / Twitter / JSON-LD) في index.html."""
    page = INDEX_HTML.read_text(encoding="utf-8")
    block = seo_block(site_name, images)
    if SEO_START in page and SEO_END in page:
        page = re.sub(re.escape(SEO_START) + r".*?" + re.escape(SEO_END), block, page, flags=re.S)
    else:
        page = page.replace("</head>", block + "\n</head>")
    INDEX_HTML.write_text(page, encoding="utf-8")


def write_sitemap(images):
    today = date.today().isoformat()
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
        "  <url>",
        f"    <loc>{SITE_URL}</loc>",
        f"    <lastmod>{today}</lastmod>",
        "    <changefreq>weekly</changefreq>",
        "    <priority>1.0</priority>",
    ]
    for img in images:
        parts += [
            "    <image:image>",
            f"      <image:loc>{html.escape(SITE_URL + img['file'])}</image:loc>",
            f"      <image:title>{html.escape(img['name_ar'])}</image:title>",
            f"      <image:caption>{html.escape(img['name_en'])}</image:caption>",
            "    </image:image>",
        ]
    parts += ["  </url>", "</urlset>", ""]
    SITEMAP.write_text("\n".join(parts), encoding="utf-8")


def write_robots():
    ROBOTS.write_text(
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {SITE_URL}sitemap.xml\n",
        encoding="utf-8",
    )


def pretty_name(stem):
    return stem.replace("-", " ").replace("_", " ").strip()


def main():
    if not IMG_DIR.is_dir():
        sys.exit("مفيش مجلد images/ جنب build.py")

    captions = load_json(CAPTIONS, {})
    old = load_json(INDEX, {})
    old_images = {e.get("file"): e for e in old.get("images", []) if e.get("file")}
    old_cats = {c.get("id"): c for c in old.get("categories", []) if c.get("id")}

    images = []
    used_cats = []

    for cat_dir in sorted(p for p in IMG_DIR.iterdir() if p.is_dir() and p.name != THUMB_DIR):
        cat = cat_dir.name
        files = sorted(
            f for f in cat_dir.iterdir()
            if f.is_file() and f.suffix.lower() in EXTS
        )
        if not files:
            continue

        thumbs_dir = cat_dir / THUMB_DIR
        thumbs_dir.mkdir(exist_ok=True)
        used_cats.append(cat)

        for src in files:
            rel = f"{cat}/{src.name}"                      # مفتاح captions.json
            file_rel = f"images/{rel}"                      # المسار من جذر الموقع
            thumb_rel = f"images/{cat}/{THUMB_DIR}/{src.stem}.jpg"
            thumb_path = thumbs_dir / f"{src.stem}.jpg"

            try:
                with Image.open(src) as im:
                    width, height = im.size
                    thumb = im.convert("RGB")
                    if thumb.width > THUMB_MAX:
                        new_h = round(thumb.height * THUMB_MAX / thumb.width)
                        thumb = thumb.resize((THUMB_MAX, new_h), Image.LANCZOS)
                    thumb.save(thumb_path, "JPEG", quality=THUMB_QUALITY, optimize=True, progressive=True)
            except Exception as exc:  # noqa: BLE001
                print(f"تحذير: مش قادر أعمل نسخة مصغرة لـ {rel}: {exc}")
                continue

            previous = old_images.get(file_rel) or old_images.get(rel) or {}
            caption = captions.get(rel, {})
            images.append({
                "file": file_rel,
                "thumb": thumb_rel,
                "name_ar": caption.get("ar") or previous.get("name_ar") or pretty_name(src.stem),
                "name_en": caption.get("en") or previous.get("name_en") or pretty_name(src.stem),
                "category": cat,
                "w": width,
                "h": height,
            })

    order = [c for c in LABELS if c in used_cats]
    order += sorted(c for c in used_cats if c not in LABELS)

    categories = []
    for cat in order:
        ar, en = LABELS.get(cat, (None, None))
        known = old_cats.get(cat, {})
        categories.append({
            "id": cat,
            "ar": ar or known.get("ar") or cat,
            "en": en or known.get("en") or cat,
            "count": sum(1 for i in images if i["category"] == cat),
        })

    data = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "categories": categories,
        "images": images,
    }
    INDEX.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    site_name = read_site_name()
    write_seo(site_name, images)
    write_sitemap(images)
    write_robots()

    print(f"تم: {len(images)} صورة في {len(categories)} تصنيف → index.json")
    print(f"SEO: title/OG/Twitter/JSON-LD + sitemap.xml + robots.txt (اسم الموقع: {site_name})")
    for c in categories:
        print(f"  - {c['id']} ({c['ar']} / {c['en']}): {c['count']}")


if __name__ == "__main__":
    main()
