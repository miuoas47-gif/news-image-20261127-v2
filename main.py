#!/usr/bin/env python3
"""Sum up 27 November 2026's world news in one image.

Deterministic, offline program: renders a 1600x1000 PNG news-summary poster
from the researched headlines of Friday 27 November 2026 and writes it to
$MAKEFUN_OUTPUT_DIR/output.png (or ./output/output.png when unset).

No network, no clock, no randomness: two runs produce byte-identical output.
Only the Python standard library and Pillow are used.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 1000
OUT_NAME = "output.png"

# ---------------------------------------------------------------- palette ---
NAVY = (14, 42, 71)
NAVY_DARK = (9, 30, 52)
GOLD = (212, 175, 55)
PAPER = (246, 243, 236)
CARD = (255, 255, 255)
INK = (18, 24, 33)
MUTED = (88, 96, 110)
RULE = (214, 208, 194)
WHITE = (255, 255, 255)

TAG_COLORS = {
    "EUROPE": (31, 93, 168),
    "MIDDLE EAST": (146, 64, 14),
    "UKRAINE WAR": (30, 110, 90),
    "GAZA": (122, 31, 31),
    "HEALTH": (107, 33, 98),
    "USA": (70, 60, 140),
}

LEAD = {
    "tag": "EUROPE",
    "kicker": "LEAD STORY  ·  BRUSSELS",
    "headline": "EU leaders leave Ukraine funding undecided after marathon budget summit",
    "body": (
        "After more than 12 hours of talks, EU leaders failed to agree the bloc's "
        "2028\u20132034 budget or a \u20ac45 billion loan for Ukraine in 2027. "
        "Twenty-four states backed the loan, but the final decision waits until December."
    ),
    "stats": ["\u20ac45bn loan on hold", "24 of 27 states in favour", "Decision: December"],
}

CARDS = [
    {
        "tag": "MIDDLE EAST",
        "headline": "US disables second ship in Iran port blockade",
        "body": (
            "A Palau-flagged ship was stopped in the Gulf of Oman on day 16 "
            "of the blockade. Brent crude hit about $97.71."
        ),
    },
    {
        "tag": "UKRAINE WAR",
        "headline": "Russia fires 155 drones at Ukraine overnight",
        "body": (
            "Air defences downed 110 drones, but strikes hit 27 locations; one man "
            "was killed in Zaporizhzhia."
        ),
    },
    {
        "tag": "GAZA",
        "headline": "Israeli strikes kill 10 in Gaza",
        "body": (
            "Thursday's strikes killed 10 Palestinians, including senior Hamas "
            "official Khaled Abu Nada in Deir al-Balah."
        ),
    },
    {
        "tag": "HEALTH",
        "headline": "Congo Ebola cases pass 12,000",
        "body": (
            "12,021 cases, 5,904 deaths \u2014 the second-largest outbreak on record. "
            "Fighting in Ituri is forcing responders out."
        ),
    },
    {
        "tag": "USA",
        "headline": "Thanksgiving storms cut power to hundreds of thousands",
        "body": (
            "Storms on both US coasts left homes dark into Friday as shoppers "
            "turned to Black Friday sales."
        ),
    },
    {
        "tag": "MARKETS",
        "headline": "Markets climb as oil jumps",
        "body": (
            "Shanghai gained 3.74% and stocks rose worldwide. Tokyo core inflation "
            "hit 2.9%; gold steadied near $3,565."
        ),
    },
]

TICKER_ITEMS = [
    "Spain votes Sunday as conservatives lead the polls",
    "New Zealand's parliament deadlocked, 65\u201365",
    "Kenya cult leader convicted over 123 more deaths",
]

FOOTER = (
    "Summarised from reporting by AP, Reuters, the BBC and others  ·  "
    "Friday 27 November 2026  ·  All figures as reported that day"
)

# ------------------------------------------------------------------- fonts ---
_FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def _font(bold, size):
    """Best available font at a size; deterministic in a given environment."""
    candidates = _FONT_PATHS[0:2] if bold else _FONT_PATHS[1:2]
    candidates = candidates + _FONT_PATHS
    for path in candidates:
        if not os.path.exists(path):
            continue
        is_bold = "Bold" in os.path.basename(path)
        if is_bold == bold:
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default(size=size)


def _wrap(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, current = [], ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _draw_wrapped(draw, xy, text, font, fill, max_width, leading):
    x, y = xy
    for line in _wrap(draw, text, font, max_width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def _chip(draw, xy, text, color):
    """Small coloured tag chip; returns its width."""
    font = _font(True, 21)
    pad_x, pad_y = 14, 7
    w = int(draw.textlength(text, font=font)) + 2 * pad_x
    h = 34
    x, y = xy
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=color)
    draw.text((x + pad_x, y + pad_y - 1), text, font=font, fill=WHITE)
    return w


def _motif(draw, box, tag):
    """Small deterministic geometric motif per story, drawn with primitives."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    color = TAG_COLORS.get(tag, NAVY)
    draw.ellipse([x0, y0, x1, y1], outline=color, width=4)
    if tag == "MIDDLE EAST":  # ship: hull + mast
        draw.polygon([(x0 + 14, cy + 8), (x1 - 14, cy + 8), (x1 - 24, cy + 22),
                      (x0 + 24, cy + 22)], fill=color)
        draw.line([(cx, cy + 8), (cx, cy - 22)], fill=color, width=4)
        draw.polygon([(cx, cy - 22), (cx + 20, cy - 10), (cx, cy - 10)], fill=color)
    elif tag == "UKRAINE WAR":  # burst: radiating lines
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1),
                       (-1, 1), (1, 1)]:
            draw.line([(cx, cy), (cx + dx * 26, cy + dy * 26)], fill=color, width=4)
        draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=color)
    elif tag == "GAZA":  # dove-ish arc / broken line
        draw.arc([x0 + 10, y0 + 12, x1 - 10, y1 - 6], 200, 340, fill=color, width=5)
        draw.line([(x0 + 16, cy + 6), (x1 - 16, cy - 12)], fill=color, width=4)
    elif tag == "HEALTH":  # cross
        draw.rectangle([cx - 7, y0 + 12, cx + 7, y1 - 12], fill=color)
        draw.rectangle([x0 + 12, cy - 7, x1 - 12, cy + 7], fill=color)
    elif tag == "USA":  # lightning bolt
        draw.polygon([(cx + 8, y0 + 10), (cx - 14, cy + 4), (cx - 2, cy + 4),
                      (cx - 8, y1 - 10), (cx + 14, cy - 2), (cx + 2, cy - 2)],
                     fill=color)
    else:  # MARKETS: rising bars
        for i, hgt in enumerate((14, 22, 30)):
            bx = x0 + 9 + i * 13
            draw.rectangle([bx, y1 - 10 - hgt, bx + 8, y1 - 10], fill=color)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ------------------------------------------------------------ header ---
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=GOLD)
    d.text((40, 20), "THE WORLD IN ONE IMAGE", font=_font(True, 26), fill=GOLD)
    d.text((40, 52), "Friday, 27 November 2026", font=_font(True, 52), fill=WHITE)
    right = "6 STORIES  ·  ONE DAY  ·  ONE IMAGE"
    rw = d.textlength(right, font=_font(True, 22))
    d.text((W - 40 - rw, 30), right, font=_font(True, 22), fill=(180, 200, 220))
    d.text((W - 40 - rw, 62), "WORLD NEWS  —  27 NOV 2026",
           font=_font(False, 22), fill=(180, 200, 220))

    # -------------------------------------------------------- lead story ---
    lx, ly, lw, lh = 40, 140, W - 80, 272
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=10, fill=CARD)
    d.rectangle([lx, ly + 10, lx + 8, ly + lh - 10], fill=TAG_COLORS["EUROPE"])
    chip_w = _chip(d, (lx + 28, ly + 20), LEAD["tag"], TAG_COLORS["EUROPE"])
    d.text((lx + 28 + chip_w + 18, ly + 24), LEAD["kicker"], font=_font(True, 21),
           fill=MUTED)
    _draw_wrapped(d, (lx + 28, ly + 64), LEAD["headline"], _font(True, 38),
                  INK, lw - 56, 46)
    _draw_wrapped(d, (lx + 28, ly + 162), LEAD["body"], _font(False, 24),
                  (52, 60, 74), lw - 56, 31)
    # stat strip
    sx = lx + 28
    sy = ly + lh - 38
    d.line([lx + 28, sy - 12, lx + lw - 28, sy - 12], fill=RULE, width=2)
    stat_font = _font(True, 22)
    for i, stat in enumerate(LEAD["stats"]):
        d.text((sx, sy), stat, font=stat_font, fill=TAG_COLORS["EUROPE"])
        sx += d.textlength(stat, font=stat_font) + 48
        if i < len(LEAD["stats"]) - 1:
            d.text((sx - 30, sy), "·", font=stat_font, fill=MUTED)

    # ------------------------------------------------------------ cards ----
    cols, rows = 3, 2
    gap = 16
    cw = (W - 80 - gap * (cols - 1)) // cols
    ch = 196
    gx, gy = 40, 426
    for idx, card in enumerate(CARDS):
        col, row = idx % cols, idx // cols
        x = gx + col * (cw + gap)
        y = gy + row * (ch + gap)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=10, fill=CARD)
        color = TAG_COLORS.get(card["tag"], NAVY)
        d.rectangle([x, y + 10, x + 6, y + ch - 10], fill=color)
        _motif(d, (x + cw - 66, y + 14, x + cw - 14, y + 66), card["tag"])
        _chip(d, (x + 20, y + 14), card["tag"], color)
        y_after_head = _draw_wrapped(d, (x + 20, y + 56), card["headline"],
                                     _font(True, 24), INK, cw - 100, 29)
        _draw_wrapped(d, (x + 20, y_after_head + 4), card["body"],
                      _font(False, 18), (52, 60, 74), cw - 40, 23)

    # ------------------------------------------------------------ ticker ---
    ty = gy + 2 * ch + gap + 14  # 848
    d.rounded_rectangle([40, ty, W - 40, ty + 56], radius=8, fill=NAVY_DARK)
    d.text((60, ty + 16), "ALSO TODAY", font=_font(True, 22), fill=GOLD)
    ticker_font = _font(False, 21)
    ticker_text = "  ·  ".join(TICKER_ITEMS)
    max_tw = W - 80 - 170 - 20
    while (d.textlength(ticker_text, font=ticker_font) > max_tw
           and "  ·  " in ticker_text):
        ticker_text = ticker_text.rsplit("  ·  ", 1)[0]
    d.text((60 + 170, ty + 16), ticker_text, font=ticker_font, fill=WHITE)

    # ------------------------------------------------------------ footer ---
    fy = ty + 56 + 14
    fw = d.textlength(FOOTER, font=_font(False, 21))
    d.text(((W - fw) / 2, fy), FOOTER, font=_font(False, 21), fill=MUTED)
    d.text((40, fy + 34), "make.fun  ·  news-image-20261127",
           font=_font(False, 19), fill=MUTED)
    credit = "Headlines as reported on 27 November 2026"
    cw2 = d.textlength(credit, font=_font(False, 19))
    d.text((W - 40 - cw2, fy + 34), credit, font=_font(False, 19), fill=MUTED)

    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, OUT_NAME)
    img = build()
    img.save(path, format="PNG")
    print("wrote %s (%dx%d)" % (path, W, H))


if __name__ == "__main__":
    main()
