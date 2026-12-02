"""Generate the Temoprix icon (PNG + multi-size ICO) with Pillow.

Usage: python scripts/make_icon.py
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "src" / "temoprix" / "resources"
S = 1024
AMBER = (255, 180, 59)
AMBER_DARK = (214, 130, 0)
WHITE = (245, 245, 245)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def make(size: int = S) -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # background rounded square with vertical gradient (old palette #333 -> #111)
    grad = Image.new("RGBA", (S, S))
    gd = ImageDraw.Draw(grad)
    for y in range(S):
        gd.line([(0, y), (S, y)], fill=lerp((58, 58, 58, 255), (17, 17, 17, 255), y / S))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([40, 40, S - 40, S - 40], radius=210, fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([40, 40, S - 40, S - 40], radius=210, outline=(255, 255, 255, 40), width=6)

    cx, cy, r = S // 2, 560, 300
    # crown + side button of the stopwatch
    d.rounded_rectangle([cx - 60, 150, cx + 60, 215], radius=18, fill=AMBER)
    d.rectangle([cx - 26, 205, cx + 26, 262], fill=AMBER_DARK)
    ang = math.radians(-45)
    bx, by = cx + (r + 22) * math.sin(ang * -1), cy - (r + 22) * math.cos(ang)
    d.ellipse([bx - 42, by - 42, bx + 42, by + 42], fill=AMBER_DARK)

    # glow
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20],
                                 outline=AMBER + (150,), width=60)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(img)
    # ring + face
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(34, 34, 34, 255), outline=AMBER, width=46)
    # ticks
    for i in range(12):
        a = math.radians(i * 30)
        r1, r2 = r - 50, r - (95 if i % 3 == 0 else 75)
        w = 18 if i % 3 == 0 else 9
        d.line([(cx + r1 * math.sin(a), cy - r1 * math.cos(a)),
                (cx + r2 * math.sin(a), cy - r2 * math.cos(a))], fill=WHITE, width=w)
    # plus / minus inside the face (calculator heritage)
    pw = 22
    px, py = cx - 105, cy + 40
    d.rounded_rectangle([px - 55, py - pw // 2, px + 55, py + pw // 2], radius=8, fill=WHITE)
    d.rounded_rectangle([px - pw // 2, py - 55, px + pw // 2, py + 55], radius=8, fill=WHITE)
    mx, my = cx + 105, cy + 40
    d.rounded_rectangle([mx - 55, my - pw // 2, mx + 55, my + pw // 2], radius=8, fill=WHITE)
    # hand pointing to ~1 o'clock
    a = math.radians(35)
    d.line([(cx, cy), (cx + 210 * math.sin(a), cy - 210 * math.cos(a))], fill=AMBER, width=30)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=AMBER)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(34, 34, 34, 255))
    return img if size == S else img.resize((size, size), Image.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    big = make()
    big.resize((512, 512), Image.LANCZOS).save(OUT / "temoprix.png")
    big.resize((256, 256), Image.LANCZOS).save(
        OUT / "temoprix.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
                                     (128, 128), (256, 256)])
    print("icon written to", OUT)


if __name__ == "__main__":
    main()
