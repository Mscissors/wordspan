"""Draws WordSpan's icons, in WordFlow's style: gradient letter tiles on
a near-black background with a gold accent.

The mark is the game itself: a W tile and an N tile (the first and last
letters of "WordSpan") with three gold dots between them.

Writes, into the repo root, for the default theme and each season:
  wordspan-app-icon[-season].png      1024 x 1024
  apple-touch-icon[-season].png      180 x 180
  favicon[-season].png               64 x 64
plus wordspan-logo-christmas.png (the mark alone on a transparent
background, shown on the intro screen in December so the page's snow
falls behind it) and wordspan-banner.png (1200 x 630, the link preview).

usage: python3 tools/make_icons.py
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
if not os.path.exists(FONT):
    FONT = "/System/Library/Fonts/Helvetica.ttc"

# name: (background, left tile gradient, right tile gradient, dots, snow?)
THEMES = {
    "":          ((5, 6, 13),   ((91, 140, 255), (124, 91, 255)), ((91, 140, 255), (124, 91, 255)), (254, 207, 52), False),
    "fall":      ((23, 17, 13), ((242, 140, 40), (200, 64, 44)),  ((242, 140, 40), (200, 64, 44)),  (242, 181, 68), False),
    "christmas": ((11, 21, 17), ((240, 67, 78), (190, 28, 54)),   ((48, 176, 98), (24, 124, 66)),   (255, 209, 77), True),
}


def gradient(size, a, b):
    """Diagonal gradient from a (top left) to b (bottom right)."""
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        for x in range(w):
            t = (x / w + y / h) / 2
            px[x, y] = tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return img


def tile(side, colors, letter, snow):
    """One rounded letter tile, RGBA."""
    s = side * 4                                   # supersample
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=s * 0.2, fill=255)
    img.paste(gradient((s, s), *colors), (0, 0), mask)
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, int(s * 0.66))
    box = d.textbbox((0, 0), letter, font=font)
    d.text(((s - (box[2] - box[0])) / 2 - box[0], (s - (box[3] - box[1])) / 2 - box[1]),
           letter, font=font, fill=(255, 255, 255, 255))
    if snow:                                       # a cap of snow along the top edge
        cap = Image.new("L", (s, s), 0)
        cd = ImageDraw.Draw(cap)
        rnd = random.Random(letter)
        x = -s * 0.05
        while x < s:
            r = rnd.uniform(0.07, 0.12) * s
            cd.ellipse([x, -r * 0.9, x + 2 * r, r * 1.1], fill=255)
            x += r * 1.3
        cap = Image.composite(cap, Image.new("L", (s, s), 0), mask)
        img.paste((255, 255, 255, 255), (0, 0), cap)
    return img.resize((side, side), Image.LANCZOS)


def mark(width, theme, transparent=False):
    """The W ••• N mark, `width` px wide, RGBA with no background."""
    _, left, right, gold, snow = THEMES[theme]
    side = round(width * 0.36)
    gap = width - 2 * side
    img = Image.new("RGBA", (width, side), (0, 0, 0, 0))
    img.alpha_composite(tile(side, left, "W", snow), (0, 0))
    img.alpha_composite(tile(side, right, "N", snow), (width - side, 0))
    s = 4
    dots = Image.new("RGBA", (gap * s, side * s), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    r = gap * s * 0.085
    for k in range(3):
        cx = gap * s * (0.25 + 0.25 * k)
        dd.ellipse([cx - r, side * s / 2 - r, cx + r, side * s / 2 + r], fill=gold + (255,))
    img.alpha_composite(dots.resize((gap, side), Image.LANCZOS), (side, 0))
    return img


def flakes(img, n, seed):
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    w, h = img.size
    for _ in range(n):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(0.003, 0.008) * w
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(110, 220)))


def icon(size, theme):
    bg = THEMES[theme][0]
    img = Image.new("RGBA", (size, size), bg + (255,))
    if THEMES[theme][4]:
        flakes(img, 26, size)
    m = mark(round(size * 0.84), theme)
    img.alpha_composite(m, ((size - m.width) // 2, (size - m.height) // 2))
    return img


def banner():
    w, h = 1200, 630
    img = Image.new("RGBA", (w, h), THEMES[""][0] + (255,))
    m = mark(520, "")
    img.alpha_composite(m, ((w - m.width) // 2, 110))
    d = ImageDraw.Draw(img)
    title = ImageFont.truetype(FONT, 110)
    # "WordSpan" in the blue-to-purple gradient
    box = d.textbbox((0, 0), "WordSpan", font=title)
    tw, th = box[2] - box[0], box[3] - box[1]
    text_mask = Image.new("L", (tw, th + 20), 0)
    ImageDraw.Draw(text_mask).text((-box[0], -box[1]), "WordSpan", font=title, fill=255)
    grad = gradient((tw, th + 20), (91, 140, 255), (124, 91, 255))
    img.paste(grad, ((w - tw) // 2, 345), text_mask)
    sub = ImageFont.truetype(FONT, 40)
    line = "Span the letters. Stretch your vocabulary."
    sb = d.textbbox((0, 0), line, font=sub)
    d.text(((w - (sb[2] - sb[0])) / 2, 500), line, font=sub, fill=(238, 240, 246, 255))
    return img


def main():
    for theme in THEMES:
        suffix = f"-{theme}" if theme else ""
        big = icon(1024, theme)
        big.save(os.path.join(ROOT, f"wordspan-app-icon{suffix}.png"), optimize=True)
        big.resize((180, 180), Image.LANCZOS).save(os.path.join(ROOT, f"apple-touch-icon{suffix}.png"), optimize=True)
        big.resize((64, 64), Image.LANCZOS).save(os.path.join(ROOT, f"favicon{suffix}.png"), optimize=True)
    mark(400, "christmas").save(os.path.join(ROOT, "wordspan-logo-christmas.png"), optimize=True)
    banner().save(os.path.join(ROOT, "wordspan-banner.png"), optimize=True)
    print("icons written")


if __name__ == "__main__":
    main()
