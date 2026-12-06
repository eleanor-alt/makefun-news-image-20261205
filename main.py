#!/usr/bin/env python3
"""Draw "The World in One Day - Saturday 5 December 2026" as a 1024x1024 PNG.

Pure Python 3 standard library: a hand-built 5x7 pixel typeface, a plain RGB
pixel buffer, and a small PNG encoder (zlib + struct). No network, no
installed packages, no timestamps - two runs write byte-identical output.

Run:  python3 main.py
Writes entry.png next to this file, or into $MAKEFUN_OUTPUT_DIR when set.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# Palette: newspaper cream, deep navy masthead, signal red, ink, grey.
CREAM = (245, 240, 230)
NAVY = (16, 28, 51)
RED = (200, 16, 46)
INK = (20, 24, 31)
GREY = (90, 90, 82)
RULE = (196, 188, 172)

# ---------------------------------------------------------------------------
# 5x7 pixel typeface. Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
# ---------------------------------------------------------------------------
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

CHAR_W = 5
CHAR_H = 7


def glyph(ch):
    return FONT.get(ch, FONT["?"])


def text_width(text, scale, spacing=None):
    """Pixel width of text at the given scale (one spacing unit between glyphs)."""
    if spacing is None:
        spacing = scale
    if not text:
        return 0
    return len(text) * (CHAR_W * scale + spacing) - spacing


def draw_text(buf, x, y, text, scale, color, spacing=None):
    """Draw text with its top-left corner at (x, y). Returns width drawn."""
    # The built-in typeface covers capitals only; fold anything else up.
    text = text.upper()
    if spacing is None:
        spacing = scale
    cx = x
    for ch in text:
        rows = glyph(ch)
        for r in range(CHAR_H):
            row = rows[r]
            for c in range(CHAR_W):
                if row[c] == "1":
                    fill_rect(buf, cx + c * scale, y + r * scale, scale, scale, color)
        cx += CHAR_W * scale + spacing
    return cx - x - (spacing if text else 0)


def draw_text_centered(buf, cx, y, text, scale, color, spacing=None):
    w = text_width(text, scale, spacing)
    draw_text(buf, cx - w // 2, y, text, scale, color, spacing)


def wrap_text(text, max_width, scale, spacing=None):
    """Greedy word wrap; returns a list of lines that fit max_width pixels."""
    if spacing is None:
        spacing = scale
    unit = CHAR_W * scale + spacing
    max_chars = max(1, (max_width + spacing) // unit)
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # A single over-long word is hard-split.
            while len(word) > max_chars:
                lines.append(word[:max_chars])
                word = word[max_chars:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Pixel buffer helpers
# ---------------------------------------------------------------------------
def new_canvas():
    buf = bytearray(W * H * 3)
    for i in range(0, len(buf), 3):
        buf[i], buf[i + 1], buf[i + 2] = CREAM
    return buf


def fill_rect(buf, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            o = base + (xx - x0) * 3
            buf[o], buf[o + 1], buf[o + 2] = r, g, b


def hline(buf, x, y, w, color, thick=1):
    fill_rect(buf, x, y, w, thick, color)


# ---------------------------------------------------------------------------
# PNG encoder (stdlib only, deterministic)
# ---------------------------------------------------------------------------
def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def encode_png(buf):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += buf[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------------------
# The day's news - Saturday 5 December 2026.
# Every item was cross-checked across at least three independent roundups
# of 5 December (AP, Reuters via wires, BBC, Al Jazeera, Xinhua/SpaceNews).
# ---------------------------------------------------------------------------
TITLE = "THE WORLD IN ONE DAY"
DATE_LINE = "5 DECEMBER 2026"
WEEKDAY = "SATURDAY"

LEAD_TAG = "LEAD  -  FORT HOOD, TEXAS"
LEAD_HEADLINE = "FORT HOOD SHOOTER EXECUTED BY FIRING SQUAD"
LEAD_SUMMARY = (
    "NIDAL HASAN, WHO KILLED 13 AT THE TEXAS BASE IN 2009, IS PUT TO DEATH "
    "- THE FIRST U.S. MILITARY EXECUTION SINCE 1961."
)

# (tag, headline, one-line summary)
STORIES = [
    ("MIDDLE EAST",
     "U.S. F-16 DOWN NEAR STRAIT OF HORMUZ",
     "PILOT RESCUED BY DRONE BOAT; IRAN BLAMES FRIENDLY FIRE."),
    ("UKRAINE",
     "RUSSIAN STRIKES KILL AT LEAST 12 IN UKRAINE",
     "MISSILES HIT A KYIV SHOPPING CENTRE AND A DAM ON THE DNIPRO RIVER."),
    ("SPACE",
     "CHINA'S TIANWEN-2 SAMPLES ASTEROID KAMO'OALEWA",
     "FIRST SAMPLES TAKEN FROM THE TINY QUASI-MOON; DUE BACK ON EARTH IN 2027."),
    ("AFRICA",
     "GAMBIA VOTES FOR PRESIDENT - WITH MARBLES",
     "BARROW SEEKS A THIRD TERM; RESULTS EXPECTED ON SUNDAY."),
    ("PAKISTAN",
     "GUNMEN KILL 8 AT PAKISTAN'S REKO DIQ MINE",
     "HOSTAGES TAKEN, INCLUDING TWO AUSTRALIANS, AT THE COPPER-GOLD CAMP."),
    ("CHINA",
     "TRUCK FIRE IN FUJIAN TUNNEL KILLS 26",
     "BLAZE TRAPS VEHICLES IN AN EXPRESSWAY TUNNEL; FIVE PEOPLE DETAINED."),
    ("MIGRATION",
     "AT LEAST 23 MIGRANTS DIE AS BOAT SINKS OFF TUNISIA",
     "FOUR CHILDREN AMONG THE DEAD; THE BOAT WAS HEADING FOR EUROPE."),
    ("U.S.",
     "TRUMP NAMES MIKE WALTZ PRESS SECRETARY",
     "THE U.N. AMBASSADOR STARTS ON 1 JANUARY, SUCCEEDING KATIE ZACHARIA."),
    ("SECURITY",
     "MI6 CHIEF WARNS OF 'CATASTROPHIC' AI RISKS",
     "BLAISE METREWELI URGES WEST-CHINA COOPERATION AT THE DOHA FORUM."),
    ("TECH",
     "NVIDIA MISSES SEC FILING DEADLINE",
     "SHARES SLIDE AS A PROBE INVOLVING CHIEF JENSEN HUANG DRAGS ON."),
]

FOOTER_LINE1 = "SATURDAY 5 DECEMBER 2026  -  ONE IMAGE, ONE DAY"
FOOTER_LINE2 = "SOURCES: AP / REUTERS / BBC / AL JAZEERA / XINHUA"


def draw_masthead(buf):
    fill_rect(buf, 0, 0, W, 128, NAVY)
    draw_text_centered(buf, W // 2, 24, TITLE, 6, CREAM)
    date_w = text_width(DATE_LINE, 5)
    day_w = text_width(WEEKDAY, 5)
    gap = 36
    total = date_w + gap + day_w
    x = (W - total) // 2
    draw_text(buf, x, 84, DATE_LINE, 5, CREAM)
    draw_text(buf, x + date_w + gap, 84, WEEKDAY, 5, RED)
    hline(buf, 0, 128, W, RED, 6)


def draw_lead(buf):
    x, y = 36, 152
    content_w = W - 2 * x
    # Red square bullet + tag.
    fill_rect(buf, x, y + 2, 12, 12, RED)
    draw_text(buf, x + 22, y, LEAD_TAG, 2, RED)
    head_lines = wrap_text(LEAD_HEADLINE, content_w, 4)
    hy = y + 26
    for line in head_lines:
        draw_text(buf, x, hy, line, 4, INK)
        hy += 34
    sum_lines = wrap_text(LEAD_SUMMARY, content_w, 2)
    sy = hy + 6
    for line in sum_lines:
        draw_text(buf, x, sy, line, 2, GREY)
        sy += 18
    return sy + 14  # bottom edge of the lead block


def draw_grid(buf, top):
    x0, x1 = 36, 532
    col_w = 456
    row_h = 122
    rows = 5
    for i, (tag, headline, summary) in enumerate(STORIES):
        row, col = divmod(i, 2)
        cx = x0 if col == 0 else x1
        cy = top + row * row_h
        fill_rect(buf, cx, cy + 2, 10, 10, RED)
        draw_text(buf, cx + 18, cy, tag, 2, RED)
        head_lines = wrap_text(headline, col_w, 3)[:3]
        hy = cy + 20
        for line in head_lines:
            draw_text(buf, cx, hy, line, 3, INK)
            hy += 25
        sum_lines = wrap_text(summary, col_w, 2)[:2]
        sy = hy + 4
        for line in sum_lines:
            draw_text(buf, cx, sy, line, 2, GREY)
            sy += 15
        if row < rows - 1:
            hline(buf, cx, cy + row_h - 12, col_w, RULE, 1)
    return top + rows * row_h


def draw_footer(buf, y):
    hline(buf, 0, y, W, RED, 4)
    draw_text_centered(buf, W // 2, y + 16, FOOTER_LINE1, 2, INK)
    draw_text_centered(buf, W // 2, y + 38, FOOTER_LINE2, 2, GREY)


def render():
    buf = new_canvas()
    draw_masthead(buf)
    bottom = draw_lead(buf)
    hline(buf, 36, bottom, W - 72, INK, 2)
    grid_bottom = draw_grid(buf, bottom + 16)
    draw_footer(buf, grid_bottom + 14)
    return encode_png(buf)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
    else:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    png = render()
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path} ({len(png)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
