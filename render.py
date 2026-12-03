#!/usr/bin/env python3
"""Render the make.fun news-image-20261203 entry.

One-page newspaper front page, 1024x1024, for Thursday 3 December 2026.
Every story on the page happened on, or is scheduled for, 3 December 2026
and was verified against a primary or wire source on that date.

Layout (all coordinates in px, canvas 1024x1024, margin 36):
  masthead -> date line -> lead story (largest headline) -> second story
  -> numbers strip -> two-column section grid (7 labelled regions)
  -> sources footer. Procedural graphics only: a small globe, a mini
  chessboard, and a Brent sparkline. No text is drawn over any graphic.
"""

import hashlib
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W, H = 1024, 1024
MARGIN = 36
LEFT = MARGIN
RIGHT = W - MARGIN
CW = RIGHT - LEFT  # 952

INK = (17, 17, 17)
PAPER = (255, 255, 255)
ACCENT = (139, 0, 0)          # dark red, used only for bullets/rules
FAINT = (90, 90, 90)
STRIP_BG = (242, 242, 240)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(fnt, s):
    return fnt.getlength(s)


def wrap(fnt, s, max_w):
    """Greedy word wrap; returns list of lines, each fitting max_w."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(fnt, trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, fnt, s, fill=INK, tracking=0):
    """Draw text centred on the page at baseline y (top of text)."""
    if tracking:
        spaced = "".join(ch + " " * tracking for ch in s).rstrip()
        w = text_w(fnt, spaced)
        draw.text(((W - w) / 2, y), spaced, font=fnt, fill=fill)
        return w
    w = text_w(fnt, s)
    draw.text(((W - w) / 2, y), s, font=fnt, fill=fill)
    return w


# ---------------------------------------------------------------- stories
# (section, headline) -- 33 stories, 7 labelled regions.
# Sources are recorded in SOURCES (footer) and in the build report;
# the page itself carries headlines only, so every line stays legible.
SECTIONS = [
    ("EUROPE", [
        "Kharkiv Mourns Its Dead",
        "Gukesh Plays for Survival in Game 8",
        "EU Regions Plenary Enters Day Two",
        "BBC Player Launches in Switzerland",
        "Aer Lingus Opens JFK Lounge",
    ]),
    ("ASIA-PACIFIC", [
        "Rajya Sabha Votes on Delimitation",
        "Kim Heads Home After Beijing Summit",
        "Two AAP MLAs Quit, Join BJP",
        "Kharge Alleges Pressure on Delimit Bills",
        "Bondi Memorial Begins Under Police Sweep",
        "Victoria Cross Recipient Revealed",
        "Flinders Island Blaze Forces Evacuations",
        "Heatwave to Hit 40C in Every Mainland State",
        "BJP MLA's Son Accused in Wedding Shooting",
        "ASIC Warns of A.I. Cold Calls on Super",
        "UNSW Launches A.I. Centre with Plug and Play",
        "BluebottleWatch Launches 3-Day Forecast",
    ]),
    ("NORTH AMERICA", [
        "Huang Faces Senate on China Spy Claims",
        "US Jobless Claims Due at 8:30 ET",
        "Epstein Files Bill Awaits Trump's Signature",
        "Pantone's Aqua Splash Opens in Miami",
        "November Job-Cuts Report Due Today",
        "ISM Services Gauge Due at 10:00 ET",
    ]),
    ("MIDDLE EAST", [
        "Saudi Arabia Issues 13 Rain Warnings",
    ]),
    ("AFRICA", [
        "Nigeria Senate Passes N66.46trn Budget",
        "South Africa Probes Funeral Scam: 122 Bodies",
        "Nigerians Named in SA Luxury Car Fraud Probe",
        "Ogun Nurses Begin Seven-Day Warning Strike",
    ]),
    ("LATIN AMERICA", [
        "Mercosur Ministers Meet in Montevideo",
        "Mexico Tightens Child-Travel Rules",
        "Brazil's B3 Pushes Stablecoin to 2027",
    ]),
    ("GLOBAL", [
        "Brent Holds Near $96 as Gains Extend",
        "Pixel 11 Gets a Price Cut",
    ]),
]

TOTAL_STORIES = sum(len(items) for _, items in SECTIONS)
assert TOTAL_STORIES == 33, TOTAL_STORIES
assert len(SECTIONS) == 7

LEAD_HEADLINE = "Rajya Sabha Votes on Delimitation"
LEAD_DEK = (
    "India's upper house decides today on the once-in-decades redrawing of "
    "the 543-seat Lok Sabha, two days after the lower house passed the package."
)
SECOND_HEADLINE = "Kim Heads Home After Beijing Summit"
SECOND_DEK = (
    "North Korea's leader is expected back in Pyongyang today after his "
    "first state visit to China in 15 years."
)

SOURCES_LINE = (
    "Sources: Reuters, BBC, Chess.com, The Hindu, The Times of India, Vanguard, "
    "The Punch, New Telegraph, Telesur, PR Newswire, Medianet, Stockbiz, AppiSToS, "
    "FormatBiz, Congress.gov, India Today, thenyeditorial, Challenger."
)


# ---------------------------------------------------------------- graphics
def draw_globe(draw, cx, cy, r):
    """Small procedural globe: circle, meridians, parallels."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2)
    draw.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
                 outline=INK, width=1)
    draw.line([cx - r, cy, cx + r, cy], fill=INK, width=1)
    for frac in (-0.55, 0.55):
        y = cy + frac * r
        half = (r * r - (frac * r) ** 2) ** 0.5
        draw.line([cx - half, y, cx + half, y], fill=INK, width=1)


def draw_chessboard(draw, x, y, size):
    """Mini 8x8 chessboard, procedural, no text over it."""
    sq = size // 8
    for row in range(8):
        for col in range(8):
            if (row + col) % 2 == 1:
                draw.rectangle([x + col * sq, y + row * sq,
                                x + (col + 1) * sq - 1, y + (row + 1) * sq - 1],
                               fill=INK)
    draw.rectangle([x, y, x + size - 1, y + size - 1], outline=INK, width=2)


def draw_sparkline(draw, x, y, w, h, values):
    """Tiny line chart for Brent: 94.94 -> 95.33 -> 95.80."""
    lo, hi = min(values) - 0.2, max(values) + 0.2
    pts = []
    for i, v in enumerate(values):
        px = x + (w * i) // (len(values) - 1)
        py = y + h - int((v - lo) / (hi - lo) * h)
        pts.append((px, py))
    draw.line(pts, fill=ACCENT, width=2)
    for px, py in pts:
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=ACCENT)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = font(SERIF_B, 62)
    f_date = font(SANS_B, 28)
    f_sub = font(SANS, 12)
    f_h1 = font(SERIF_B, 46)
    f_dek1 = font(SANS, 15)
    f_h2 = font(SERIF_B, 29)
    f_dek2 = font(SANS, 13)
    f_strip_l = font(SANS_B, 11)
    f_strip_v = font(SANS_B, 15)
    f_sec = font(SANS_B, 13)
    f_story = font(SANS_B, 13)
    f_foot = font(SANS, 11)

    y = 34
    # ---- masthead ------------------------------------------------------
    draw_centered(d, y, f_mast, "THE DAILY ATLAS")
    y += 74
    d.line([LEFT, y, RIGHT, y], fill=INK, width=3)
    d.line([LEFT, y + 5, RIGHT, y + 5], fill=INK, width=1)
    y += 14

    # ---- date line ------------------------------------------------------
    draw_centered(d, y, f_date, "THURSDAY 3 DECEMBER 2026")
    y += 40
    d.line([LEFT, y, RIGHT, y], fill=INK, width=1)
    y += 10
    draw_centered(d, y, f_sub,
                  "ONE DAY  |  ONE PAGE  |  33 STORIES  |  7 REGIONS",
                  fill=FAINT)
    y += 26

    # ---- lead story ------------------------------------------------------
    # Headline #1, largest font on the page (one line, 46px serif bold).
    w = text_w(f_h1, LEAD_HEADLINE)
    assert w <= CW, f"lead too wide: {w}"
    d.text((LEFT, y), LEAD_HEADLINE, font=f_h1, fill=INK)
    y += 56
    for line in wrap(f_dek1, LEAD_DEK, CW):
        d.text((LEFT, y), line, font=f_dek1, fill=INK)
        y += 20
    y += 6
    d.line([LEFT, y, RIGHT, y], fill=ACCENT, width=2)
    y += 12

    # ---- second story + mini chessboard ----------------------------------
    board = 64
    text_max = CW - board - 16
    w = text_w(f_h2, SECOND_HEADLINE)
    assert w <= text_max, f"second headline too wide: {w}"
    d.text((LEFT, y), SECOND_HEADLINE, font=f_h2, fill=INK)
    draw_chessboard(d, RIGHT - board, y - 2, board)
    y += 38
    for line in wrap(f_dek2, SECOND_DEK, text_max):
        d.text((LEFT, y), line, font=f_dek2, fill=INK)
        y += 18
    y += 8

    # ---- numbers strip ---------------------------------------------------
    strip_top = y
    strip_h = 52
    d.rectangle([LEFT, strip_top, RIGHT, strip_top + strip_h],
                fill=STRIP_BG, outline=INK, width=1)
    thirds = [(LEFT, LEFT + CW // 3), (LEFT + CW // 3, LEFT + 2 * CW // 3),
              (LEFT + 2 * CW // 3, RIGHT)]
    strip_items = [
        ("BRENT CRUDE", "$95.80", True),
        ("US JOBLESS CLAIMS", "~190K EXPECTED", False),
        ("GUKESH TRAILS", "2.5 - 4.5  •  GAME 8 TODAY", False),
    ]
    for (x0, x1), (label, value, chart) in zip(thirds, strip_items):
        cx = (x0 + x1) // 2
        lw = text_w(f_strip_l, label)
        d.text((cx - lw / 2, strip_top + 7), label, font=f_strip_l, fill=FAINT)
        if chart:
            vw = text_w(f_strip_v, value)
            sw = 46
            total = sw + 6 + vw
            sx = cx - total / 2
            draw_sparkline(d, int(sx), strip_top + 26, sw, 18,
                           [94.94, 95.33, 95.80])
            d.text((sx + sw + 6, strip_top + 24), value, font=f_strip_v,
                   fill=INK)
        else:
            vw = text_w(f_strip_v, value)
            d.text((cx - vw / 2, strip_top + 24), value, font=f_strip_v,
                   fill=INK)
        if x0 != LEFT:
            d.line([x0, strip_top + 8, x0, strip_top + strip_h - 8],
                   fill=(200, 200, 200), width=1)
    y = strip_top + strip_h + 14

    # ---- section grid: two columns ---------------------------------------
    col_w = (CW - 24) // 2  # 464
    col_x = [LEFT, LEFT + col_w + 24]
    # Left column: EUROPE + ASIA-PACIFIC (17 lines, 2 headers).
    # Right column: the other five sections (16 lines, 5 headers).
    columns = [SECTIONS[0:2], SECTIONS[2:]]
    pitch = 21
    sec_h = 24
    gap_after_sec = 6
    grid_top = y
    for ci, col_sections in enumerate(columns):
        x = col_x[ci]
        cy = grid_top
        for name, items in col_sections:
            d.rectangle([x, cy, x + col_w, cy + sec_h - 4],
                        fill=(232, 232, 232), outline=INK, width=1)
            d.text((x + 8, cy + 4), name, font=f_sec, fill=INK)
            cy += sec_h
            for headline in items:
                hw = text_w(f_story, headline)
                assert hw <= col_w - 16, f"headline too wide: {headline!r} {hw}"
                by = cy + 9
                d.rectangle([x + 2, by, x + 6, by + 4], fill=ACCENT)
                d.text((x + 12, cy + 2), headline, font=f_story, fill=INK)
                cy += pitch
            cy += gap_after_sec
    y = grid_top + max(
        sum(sec_h + len(items) * pitch + gap_after_sec
            for _, items in col)
        for col in columns
    )

    # ---- footer ------------------------------------------------------------
    y += 6
    d.line([LEFT, y, RIGHT, y], fill=INK, width=1)
    y += 10
    for line in wrap(f_foot, SOURCES_LINE, CW):
        draw_centered(d, y, f_foot, line, fill=INK)
        y += 14
    y += 2
    draw_centered(d, y, f_foot,
                  "Every story in this edition is dated Thursday 3 December 2026.",
                  fill=INK)
    y += 14
    assert y <= H - MARGIN + 14, f"page overflow: bottom y={y}"

    # Small globe in the footer corner (procedural graphic #3 is the
    # sparkline; the globe sits bottom-right, clear of all text).
    draw_globe(d, RIGHT - 14, H - MARGIN - 8, 11)

    img.save(OUT, "PNG", optimize=True)
    data = OUT.read_bytes()
    print(f"wrote {OUT}  {len(data)} bytes  "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    print(f"size check: {len(data)} <= 1048576 -> {len(data) <= 1048576}")
    print(f"stories: {TOTAL_STORIES}, sections: {len(SECTIONS)}")


if __name__ == "__main__":
    main()
