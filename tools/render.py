#!/usr/bin/env python3
"""Render the 27 November 2026 world-news front page as a 1024x1024 PNG.

One-page newspaper: masthead, hero story (New Zealand final election
count), two right-column stories (Trump on Putin, EU budget talks), a
three-story middle band (US storm, Gulf, Gaza), and an ALSO TODAY strip.
All drawing is done here from scratch with PIL and the DejaVu fonts.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28

PAPER = (253, 246, 233)
INK = (26, 26, 26)
RED = (176, 42, 32)
NAVY = (31, 58, 95)
GOLD = (201, 162, 39)
GREY = (102, 102, 102)
LIGHT_RULE = (180, 170, 150)
DARK_BAND = (31, 58, 95)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, fill=INK):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, text, color=RED):
    f = SANS_B(13)
    draw.text((x, y), text, font=f, fill=color)
    return y + 20


def rule(draw, x0, y, x1, width=1, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_seat_chart(draw, x, y, cell=15, gap=4):
    """130 parliament seats: 65 navy (government coalition) + 65 crimson."""
    cols = 13
    for i in range(130):
        r, c = divmod(i, cols)
        sx = x + c * (cell + gap)
        sy = y + r * (cell + gap)
        color = NAVY if i < 65 else (176, 42, 32)
        draw.rectangle([sx, sy, sx + cell, sy + cell], fill=color)
    return y + 10 * (cell + gap) - gap


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    title = "THE WORLD IN ONE IMAGE"
    tf = SERIF_B(50)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 26), title, font=tf, fill=INK)
    date = "F R I D A Y   2 7   N O V E M B E R   2 0 2 6"
    df = SANS_B(17)
    dw = d.textlength(date, font=df)
    d.text(((W - dw) / 2, 88), date, font=df, fill=RED)
    rule(d, MARGIN, 116, W - MARGIN, 3)
    rule(d, MARGIN, 122, W - MARGIN, 1)

    # ---- Hero: New Zealand (left, wide) ---------------------------------
    hx, hy = MARGIN, 138
    hw = 620
    y = kicker(d, hx, hy, "NEW ZEALAND  ·  FINAL COUNT")
    hf = SERIF_B(58)
    d.text((hx, y), "ONE SEAT", font=hf, fill=INK)
    d.text((hx, y + 62), "SHORT", font=hf, fill=INK)
    y += 132
    y = para(d, hx, y,
             "Luxon's coalition wins 65 of 130 seats — one short of a "
             "majority. The centrist Opportunity Party now holds the "
             "balance of power.",
             SANS(18), hw, 25)
    y += 12
    chart_bottom = draw_seat_chart(d, hx, y)
    lx = hx + 268
    ly = y + 6
    d.rectangle([lx, ly, lx + 16, ly + 16], fill=NAVY)
    d.text((lx + 24, ly - 1), "65 — GOVT COALITION", font=SANS_B(14), fill=INK)
    d.rectangle([lx, ly + 28, lx + 16, ly + 44], fill=RED)
    d.text((lx + 24, ly + 27), "65 — OPPOSITION", font=SANS_B(14), fill=INK)
    d.text((lx, ly + 56), "66 NEEDED FOR", font=SANS_B(14), fill=INK)
    d.text((lx, ly + 76), "A MAJORITY", font=SANS_B(14), fill=INK)
    d.text((lx, ly + 104), "National 40 · ACT 13 · NZ First 12",
           font=SANS(12), fill=GREY)
    d.text((lx, ly + 124), "Labour 36 · Greens 17 · Māori 5 · Opportunity 7",
           font=SANS(12), fill=GREY)
    hero_bottom = max(chart_bottom, ly + 148)
    rule(d, MARGIN, 556, W - MARGIN, 1, fill=LIGHT_RULE)

    # ---- Right column: Trump + EU ---------------------------------------
    rx = 668
    rw = W - MARGIN - rx
    y = kicker(d, rx, 138, "UKRAINE WAR")
    y = para(d, rx, y, "TRUMP: PUTIN", SERIF_B(27), rw, 32)
    y = para(d, rx, y, "WANTS A DEAL", SERIF_B(27), rw, 32)
    y += 4
    y = para(d, rx, y,
             "Trump says Putin “would like to make a deal” to end the war, "
             "after urging him to pull back aggression across Europe.",
             SANS(15), rw, 21)
    rule(d, rx, 348, W - MARGIN, 1, fill=LIGHT_RULE)
    y = kicker(d, rx, 362, "BRUSSELS")
    y = para(d, rx, y, "EU BUDGET", SERIF_B(27), rw, 32)
    y = para(d, rx, y, "TALKS STALL", SERIF_B(27), rw, 32)
    y += 4
    y = para(d, rx, y,
             "Leaders call off a second day of talks; 24 states back a "
             "€45bn loan for Ukraine. A deal is now aimed for December.",
             SANS(15), rw, 21)

    # ---- Middle band: three stories --------------------------------------
    rule(d, MARGIN, 556, W - MARGIN, 1, fill=LIGHT_RULE)
    col_w = 306
    gap_x = 15
    xs = [MARGIN, MARGIN + col_w + gap_x, MARGIN + 2 * (col_w + gap_x)]
    # vertical dividers
    for vx in (MARGIN + col_w + 7, MARGIN + 2 * col_w + gap_x + 7):
        d.line([(vx, 572), (vx, 800)], fill=LIGHT_RULE, width=1)

    y = kicker(d, xs[0], 572, "U.S. STORM")
    y = para(d, xs[0], y, "1M STILL IN", SERIF_B(30), col_w, 35)
    y = para(d, xs[0], y, "THE DARK", SERIF_B(30), col_w, 35)
    y += 6
    y = para(d, xs[0], y,
             "The Thanksgiving storm's outages linger into Friday, with "
             "more than a million homes without power and flooding along "
             "the coast.",
             SANS(16), col_w, 23)
    y += 8
    d.text((xs[0], y), "1M+ WITHOUT POWER · 1,200+ FLIGHTS AXED",
           font=SANS_B(13), fill=RED)

    y = kicker(d, xs[1], 572, "GULF")
    y = para(d, xs[1], y, "IRAN BLAMES", SERIF_B(30), col_w, 35)
    y = para(d, xs[1], y, "KYIV", SERIF_B(30), col_w, 35)
    y += 6
    y = para(d, xs[1], y,
             "Tehran denies the Kuwait drone strike that killed two "
             "Italian technicians, calling it a Zelenskyy “false flag”.",
             SANS(16), col_w, 23)
    y += 8
    d.text((xs[1], y), "2 DEAD · 2 WOUNDED", font=SANS_B(13), fill=RED)

    y = kicker(d, xs[2], 572, "GAZA")
    y = para(d, xs[2], y, "HAMAS WEIGHS", SERIF_B(30), col_w, 35)
    y = para(d, xs[2], y, "RESPONSE", SERIF_B(30), col_w, 35)
    y += 6
    y = para(d, xs[2], y,
             "Israeli strikes kill 10 in Gaza, including a Hamas deputy "
             "minister; Hamas says it cannot withstand continued attacks.",
             SANS(16), col_w, 23)
    y += 8
    d.text((xs[2], y), "10 DEAD · 3RD NIGHT OF STRIKES",
           font=SANS_B(13), fill=RED)

    # ---- ALSO TODAY strip -------------------------------------------------
    rule(d, MARGIN, 806, W - MARGIN, 1, fill=LIGHT_RULE)
    d.rectangle([MARGIN, 820, W - MARGIN, 934], fill=DARK_BAND)
    d.text((MARGIN + 16, 834), "ALSO TODAY", font=SANS_B(16), fill=GOLD)
    items = [
        "NEPAL MOURNS the worker killed in the Houthi strike on the "
        "Saudi Jazan refinery",
        "OPPORTUNITY TO TALK to National, says leader Qiulae Wong",
        "MACY'S PARADE moves to Saturday — its first delay in 100 years",
    ]
    ix = MARGIN + 16
    iy = 862
    iw = 300
    for i, item in enumerate(items):
        if i:
            vx = MARGIN + 16 + i * 316
            d.line([(vx - 8, 862), (vx - 8, 924)], fill=(120, 140, 170), width=1)
        para(d, MARGIN + 16 + i * 316, iy, item, SANS(14), iw, 19,
             fill=(240, 240, 235))

    # ---- Footer ------------------------------------------------------------
    rule(d, MARGIN, 948, W - MARGIN, 1, fill=LIGHT_RULE)
    foot = "SOURCES: REUTERS · AP · AFP"
    ff = SANS(11)
    fw = d.textlength(foot, font=ff)
    d.text(((W - fw) / 2, 956), foot, font=ff, fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "..", "entry.png")
    img.save(out, "PNG")
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
