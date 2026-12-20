#!/usr/bin/env python3
"""يولّد الصور التجريبية البسيطة (أشكال هندسية) — مفيش أي صورة من الإنترنت."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

W, H = 1600, 1067
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images"


def vgrad(top, bottom, w=W, h=H):
    img = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def save(img, cat, name, quality=88):
    p = OUT / cat
    p.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(p / f"{name}.jpg", "JPEG", quality=quality, optimize=True, progressive=True)
    print("wrote", p / f"{name}.jpg")


def sunrise():
    img = vgrad((252, 176, 69), (255, 236, 190))
    d = ImageDraw.Draw(img)
    d.ellipse([W/2-190, H*0.42-190, W/2+190, H*0.42+190], fill=(255, 122, 61))
    d.polygon([(0, H), (0, H*0.72), (W*0.28, H*0.55), (W*0.52, H*0.74), (W, H*0.60), (W, H)], fill=(120, 72, 92))
    d.polygon([(0, H), (0, H*0.84), (W*0.35, H*0.68), (W*0.70, H*0.88), (W, H*0.78), (W, H)], fill=(66, 40, 62))
    return img


def mountains():
    img = vgrad((68, 108, 170), (206, 226, 244))
    d = ImageDraw.Draw(img)
    for cx, h, col in [(W*0.22, 0.52, (72, 96, 132)), (W*0.52, 0.66, (54, 74, 106)), (W*0.80, 0.46, (88, 112, 148))]:
        d.polygon([(cx-W*0.30, H), (cx, H*(1-h)), (cx+W*0.30, H)], fill=col)
        d.polygon([(cx-W*0.07, H*(1-h)+H*0.10), (cx, H*(1-h)), (cx+W*0.07, H*(1-h)+H*0.10)], fill=(238, 244, 252))
    d.rectangle([0, H*0.86, W, H], fill=(38, 52, 74))
    return img


def forest():
    img = vgrad((150, 190, 140), (34, 66, 48))
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    for i in range(16):
        x = rnd.uniform(0, W)
        h = rnd.uniform(H*0.35, H*0.75)
        w = h * 0.34
        col = (rnd.randint(24, 56), rnd.randint(70, 110), rnd.randint(46, 74))
        for k in range(3):
            top = H - h * (0.55 + k * 0.22)
            d.polygon([(x - w/2, top + h*0.30), (x, top - h*0.10), (x + w/2, top + h*0.30)], fill=col)
        d.rectangle([x-6, H-h*0.20, x+6, H], fill=(58, 40, 28))
    return img


def night_street():
    img = vgrad((18, 20, 42), (54, 34, 66))
    d = ImageDraw.Draw(img)
    rnd = random.Random(11)
    for i in range(7):
        bw = W/7
        x = i*bw
        bh = rnd.uniform(H*0.30, H*0.62)
        d.rectangle([x+8, H*0.80-bh, x+bw-8, H*0.80], fill=(30, 34, 56))
        for r in range(int(bh//70)):
            for c in range(3):
                if rnd.random() > 0.35:
                    wx = x + 26 + c*((bw-52)/3)
                    wy = H*0.80-bh+18+r*70
                    d.rectangle([wx, wy, wx+26, wy+34], fill=(255, 214, 120))
    d.rectangle([0, H*0.80, W, H], fill=(16, 17, 26))
    for i in range(9):
        d.rectangle([i*W/9+40, H*0.90, i*W/9+140, H*0.915], fill=(220, 220, 180))
    d.ellipse([W*0.72, H*0.10, W*0.72+120, H*0.10+120], fill=(246, 240, 200))
    return img


def skyline():
    img = vgrad((32, 26, 74), (226, 120, 138))
    d = ImageDraw.Draw(img)
    rnd = random.Random(3)
    x = 0
    while x < W:
        bw = rnd.uniform(90, 190)
        bh = rnd.uniform(H*0.22, H*0.62)
        d.rectangle([x, H-bh, x+bw-14, H], fill=(22, 20, 44))
        x += bw
    d.rectangle([0, H*0.92, W, H], fill=(14, 12, 26))
    return img


def beach():
    img = vgrad((126, 196, 240), (238, 226, 196))
    d = ImageDraw.Draw(img)
    d.ellipse([W*0.10, H*0.10, W*0.10+150, H*0.10+150], fill=(255, 236, 150))
    d.rectangle([0, H*0.52, W, H*0.78], fill=(38, 132, 176))
    for i in range(5):
        y = H*0.56 + i*44
        d.line([(0, y), (W, y+22)], fill=(120, 196, 226), width=10)
    d.rectangle([0, H*0.78, W, H], fill=(226, 200, 150))
    d.ellipse([W*0.70, H*0.84, W*0.70+70, H*0.84+70], fill=(196, 150, 110))
    return img


def waves():
    img = vgrad((8, 42, 74), (24, 116, 150))
    d = ImageDraw.Draw(img)
    for i in range(7):
        base = H*0.30 + i*90
        amp = 40 + i*6
        pts = [(x, base + math.sin(x/160.0 + i) * amp) for x in range(0, W+1, 20)]
        d.line(pts, fill=(120 + i*14, 200, 220), width=14)
    return img


def cat():
    img = vgrad((246, 226, 200), (214, 176, 148))
    d = ImageDraw.Draw(img)
    d.ellipse([W/2-300, H/2-260, W/2+300, H/2+340], fill=(84, 84, 96))
    d.polygon([(W/2-290, H/2-170), (W/2-240, H/2-420), (W/2-60, H/2-260)], fill=(84, 84, 96))
    d.polygon([(W/2+290, H/2-170), (W/2+240, H/2-420), (W/2+60, H/2-260)], fill=(84, 84, 96))
    for dx in (-120, 120):
        d.ellipse([W/2+dx-70, H/2-80, W/2+dx+70, H/2+60], fill=(240, 226, 120))
        d.ellipse([W/2+dx-22, H/2-30, W/2+dx+22, H/2+50], fill=(20, 20, 24))
    d.polygon([(W/2-30, H/2+120), (W/2+30, H/2+120), (W/2, H/2+170)], fill=(232, 150, 170))
    for dx in (-1, 1):
        for k in range(3):
            y = H/2 + 190 + k*16
            d.line([(W/2+dx*60, y), (W/2+dx*430, y - 30 + k*26)], fill=(214, 214, 226), width=6)
    return img


def bird():
    img = vgrad((190, 226, 246), (246, 246, 236))
    d = ImageDraw.Draw(img)
    d.rectangle([0, H*0.78, W, H], fill=(150, 190, 160))
    d.ellipse([W*0.40, H*0.42, W*0.62, H*0.68], fill=(64, 132, 196))
    d.ellipse([W*0.60, H*0.30, W*0.72, H*0.46], fill=(64, 132, 196))
    d.polygon([(W*0.72, H*0.38), (W*0.80, H*0.40), (W*0.72, H*0.43)], fill=(240, 180, 60))
    d.ellipse([W*0.665, H*0.345, W*0.685, H*0.365], fill=(16, 16, 20))
    d.polygon([(W*0.42, H*0.52), (W*0.24, H*0.40), (W*0.40, H*0.60)], fill=(46, 104, 160))
    d.line([(W*0.46, H*0.66), (W*0.48, H*0.80)], fill=(240, 180, 60), width=8)
    d.line([(W*0.54, H*0.66), (W*0.52, H*0.80)], fill=(240, 180, 60), width=8)
    return img


def circles():
    img = vgrad((22, 24, 34), (44, 38, 60))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(21)
    for i in range(26):
        r = rnd.uniform(60, 220)
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        col = (rnd.randint(90, 255), rnd.randint(90, 230), rnd.randint(120, 255), 130)
        d.ellipse([x-r, y-r, x+r, y+r], fill=col)
    img = Image.alpha_composite(img.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(2)))
    return img


def lines():
    img = Image.new("RGB", (W, H), (248, 244, 236))
    d = ImageDraw.Draw(img)
    cols = [(28, 34, 52), (232, 96, 74), (240, 190, 70), (46, 132, 130), (120, 96, 180)]
    for i in range(26):
        x = -H + i * 90
        d.line([(x, H), (x + H*0.9, 0)], fill=cols[i % len(cols)], width=26)
    d.rectangle([W*0.08, H*0.30, W*0.44, H*0.70], fill=(248, 244, 236))
    d.rectangle([W*0.12, H*0.36, W*0.40, H*0.64], fill=(28, 34, 52))
    return img


def main():
    save(sunrise(), "nature", "sunrise")
    save(mountains(), "nature", "mountains")
    save(forest(), "nature", "forest")
    save(night_street(), "city", "night-street")
    save(skyline(), "city", "skyline")
    save(beach(), "sea", "beach")
    save(waves(), "sea", "waves")
    save(cat(), "animals", "cat")
    save(bird(), "animals", "bird")
    save(circles(), "art", "circles")
    save(lines(), "art", "lines")


if __name__ == "__main__":
    main()
