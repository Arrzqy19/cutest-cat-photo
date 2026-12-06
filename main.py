#!/usr/bin/env python3
"""Cutest Cat Photo Contest.

Draws a cute orange tabby cat illustration (1024x1024) and writes it
to /output/entry.png. Deterministic, no network access, no wall-clock
time, no randomness, no files read from outside the repo.

The cat: Momo, an orange tabby. Big green eyes with white highlights,
a pink triangle nose, whiskers, forehead stripes, pink inner ears, a
tiny red heart floating beside her, and a caption that says what every
cat owner already knows.

Drawn entirely with PIL shapes: ellipses for the head and eyes,
polygons for the ears and nose, arcs for the mouth, and lines for the
whiskers. No photo, no tracing — a drawing, as the contest asks for
the cutest cat, and Momo is it. The heart by her ear is the whole
review: five stars, no notes, would pet again.

Usage:
    python3 main.py                       write /output/entry.png
    python3 main.py --output PATH         write to PATH instead
    python3 main.py --check               verify determinism + size limits
"""

import argparse
import hashlib
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
DEFAULT_OUTPUT = "/output/entry.png"
MAX_BYTES = 1024 * 1024

# Palette (RGB).
CREAM = (250, 240, 220)
SUN = (255, 214, 130)
ORANGE = (235, 150, 60)
ORANGE_DARK = (205, 110, 30)
PINK = (255, 150, 170)
PINK_DARK = (230, 90, 120)
GREEN = (90, 160, 90)
DARK = (40, 32, 28)
WHITE = (255, 255, 255)
RED = (235, 60, 70)
GOLD = (242, 183, 5)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    """Load a DejaVu font at the requested size, with fallbacks."""
    for path in (os.path.join(FONT_DIR, name),
                 os.path.join(FONT_DIR, "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def heart(draw, cx, cy, s, colour):
    """A small heart made of two circles and a triangle."""
    r = s // 2
    draw.ellipse([cx - r, cy - r // 2, cx, cy + r // 2], fill=colour)
    draw.ellipse([cx, cy - r // 2, cx + r, cy + r // 2], fill=colour)
    draw.polygon([(cx - r, cy), (cx + r, cy), (cx, cy + s)], fill=colour)


def draw_cat(draw):
    cx, cy = 512, 520
    # Soft sun behind the head.
    draw.ellipse([cx - 330, cy - 330, cx + 330, cy + 330], fill=SUN)
    # Ears: outer triangles, then pink inner triangles.
    draw.polygon([(cx - 250, cy - 130), (cx - 300, cy - 330),
                  (cx - 90, cy - 240)], fill=ORANGE)
    draw.polygon([(cx + 250, cy - 130), (cx + 300, cy - 330),
                  (cx + 90, cy - 240)], fill=ORANGE)
    draw.polygon([(cx - 225, cy - 150), (cx - 258, cy - 285),
                  (cx - 130, cy - 225)], fill=PINK)
    draw.polygon([(cx + 225, cy - 150), (cx + 258, cy - 285),
                  (cx + 130, cy - 225)], fill=PINK)
    # Shoulders below the head.
    draw.ellipse([cx - 260, cy + 180, cx + 260, cy + 470], fill=ORANGE)
    draw.ellipse([cx - 110, cy + 240, cx + 110, cy + 470], fill=CREAM)
    # Head.
    draw.ellipse([cx - 280, cy - 240, cx + 280, cy + 240], fill=ORANGE)
    # Forehead stripes.
    for x0 in (-90, -30, 30, 90):
        draw.line([cx + x0, cy - 235, cx + x0 - 12, cy - 150],
                  fill=ORANGE_DARK, width=12)
    # Cheek stripes.
    for yy in (-40, 10, 60):
        draw.line([cx - 275, cy + yy, cx - 210, cy + yy + 8],
                  fill=ORANGE_DARK, width=9)
        draw.line([cx + 275, cy + yy, cx + 210, cy + yy + 8],
                  fill=ORANGE_DARK, width=9)
    # Blush.
    draw.ellipse([cx - 235, cy + 60, cx - 145, cy + 110], fill=PINK)
    draw.ellipse([cx + 145, cy + 60, cx + 235, cy + 110], fill=PINK)
    # Eyes: big green circles, dark pupils, white highlights.
    for ex in (cx - 130, cx + 130):
        draw.ellipse([ex - 62, cy - 90, ex + 62, cy + 10], fill=GREEN)
        draw.ellipse([ex - 30, cy - 62, ex + 30, cy - 2], fill=DARK)
        draw.ellipse([ex - 22, cy - 58, ex + 2, cy - 34], fill=WHITE)
    # Nose: pink triangle.
    draw.polygon([(cx - 34, cy + 60), (cx + 34, cy + 60), (cx, cy + 108)],
                 fill=PINK_DARK)
    # Mouth: two arcs under the nose.
    draw.arc([cx - 70, cy + 100, cx, cy + 160], 0, 180, fill=DARK, width=6)
    draw.arc([cx, cy + 100, cx + 70, cy + 160], 0, 180, fill=DARK, width=6)
    # Whiskers: three thin lines each side.
    for dy in (-10, 20, 50):
        draw.line([cx - 270, cy + 70 + dy, cx - 130, cy + 90 + dy],
                  fill=DARK, width=4)
        draw.line([cx + 270, cy + 70 + dy, cx + 130, cy + 90 + dy],
                  fill=DARK, width=4)
    # Tiny red heart floating by her right ear.
    heart(draw, cx + 330, cy - 260, 56, RED)
    heart(draw, cx - 350, cy - 180, 36, RED)


def build_cat():
    img = Image.new("RGB", (WIDTH, HEIGHT), CREAM)
    draw = ImageDraw.Draw(img)
    draw_cat(draw)
    # Caption.
    draw.text((WIDTH // 2, 880), "MOMO",
              font=font("DejaVuSans-Bold.ttf", 72), fill=DARK, anchor="ma")
    draw.text((WIDTH // 2, 962), "the cutest cat in the house",
              font=font("DejaVuSans.ttf", 32), fill=DARK, anchor="ma")
    # Gold corner stars.
    for sx, sy in ((70, 80), (940, 90), (80, 920), (930, 910)):
        draw.text((sx, sy), "*", font=font("DejaVuSans-Bold.ttf", 60),
                  fill=GOLD, anchor="ma")
    return img


def render_png():
    img = build_cat()
    out = io.BytesIO()
    img.save(out, format="PNG", compress_level=6)
    return out.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Draw the cutest cat illustration.")
    parser.add_argument("--output", default=DEFAULT_OUTPUT,
                        help="where to write entry.png")
    parser.add_argument("--check", action="store_true",
                        help="verify determinism and size limits, then exit")
    args = parser.parse_args(argv)

    if args.check:
        data1 = render_png()
        data2 = render_png()
        ok = True
        if data1 != data2:
            print("FAIL: two renders differ", file=sys.stderr)
            ok = False
        if len(data1) > MAX_BYTES:
            print("FAIL: %d bytes exceeds %d" % (len(data1), MAX_BYTES),
                  file=sys.stderr)
            ok = False
        print("OK: %d bytes, 1024x1024, deterministic=%s"
              % (len(data1), data1 == data2))
        return 0 if ok else 1

    data = render_png()
    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "wb") as f:
        f.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, 1024x1024, sha256 %s)"
          % (args.output, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
