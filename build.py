#!/usr/bin/env python3
"""
بيبني المعرض: يقرا مجلدات images/<التصنيف>/، يعمل نسخة مصغرة (thumb) لكل صورة،
ويكتب index.json اللي الصفحة بتقراه.

الاستخدام:
    pip install Pillow
    python3 build.py
"""
import json
import sys
from datetime import datetime, timezone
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

    print(f"تم: {len(images)} صورة في {len(categories)} تصنيف → index.json")
    for c in categories:
        print(f"  - {c['id']} ({c['ar']} / {c['en']}): {c['count']}")


if __name__ == "__main__":
    main()
