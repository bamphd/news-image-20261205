#!/usr/bin/env python3
"""Render the v4 front page for news-image-20261205.

Draws a 1024x1024 broadsheet that sums up Saturday 5 December 2026:
35 dated stories, 13 numbered illustrated cards, a numbers strip,
a UTC timeline, a pin map, an also-list with sources, and a date-check
strip naming the near-miss stories that are NOT from 5 December.
Run locally only; the grader runs main.py, which copies entry.png.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
PAPER = (246, 241, 227)
INK = (26, 26, 26)
NAVY = (18, 30, 52)
NAVY2 = (24, 42, 72)
GOLD = (233, 168, 32)
RED = (178, 34, 34)
CREAM = (250, 246, 235)
GREY = (110, 104, 92)
CARD_BG = (255, 253, 247)
BADGE = {
    "CONFIRMED": (30, 122, 52),
    "OFFICIAL": (36, 86, 166),
    "REPORTED": (196, 110, 6),
    "CLAIM": (122, 62, 157),
}


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def serif_b(size):
    return font("DejaVuSerif-Bold.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, max_w, leading, max_lines=9):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, x_right, y, label):
    fnt = sans_b(9)
    tw = draw.textlength(label, font=fnt)
    x0 = x_right - tw - 12
    draw.rounded_rectangle([x0, y, x_right, y + 15], 4, fill=BADGE[label])
    draw.text((x0 + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    return x0


def pin(draw, cx, cy, num, lead):
    fill = RED if lead else NAVY2
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=fill,
                 outline=(255, 255, 255), width=1)
    fnt = sans_b(9)
    s = str(num)
    tw = draw.textlength(s, font=fnt)
    draw.text((cx - tw / 2, cy - 5), s, font=fnt, fill=(255, 255, 255))


# ---------------------------------------------------------------- stories
# num, region, field, headline, summary, why, sources, badge, tag, scene
CARDS = [
    (1, "Ukraine", "War", "Russian strikes kill at least 12 across Ukraine",
     "Missiles hit Kyiv overnight; the Kaniv dam on the Dnipro is shut to traffic.",
     "Kyiv is running short of Patriot missiles.", "Reuters · Al Jazeera",
     "CONFIRMED", "12 KILLED", "kyiv"),
    (2, "Pakistan", "Attack", "Mine siege ends: 8 hostages dead",
     "Troops killed all 7 gunmen at the Reko Diq copper mine; the 8 dead include 3 foreigners.",
     "A vast foreign-run copper-gold mine is shut.", "BBC · Reuters",
     "CONFIRMED", "8 HOSTAGES DEAD", "mine"),
    (3, "United States", "Justice", "Firing squad executes Fort Hood gunman",
     "Nidal Hasan, who killed 13 people at the Texas base in 2009, was executed at 19:17 UTC.",
     "The Army's first execution since 1961.", "Military Times · CBS",
     "CONFIRMED", "FIRST SINCE 1961", "hood"),
    (4, "Gaza", "Aid", "Storms flood Gaza tent camps",
     "WHO counts 570 meningitis cases since October.", "", "UN · WHO",
     "REPORTED", "CAMPS FLOODED", "flood"),
    (5, "Sudan", "War", "Drone strikes kill 35 civilians",
     "Wedding guests were among the dead in Kordofan.", "", "Reuters · AP",
     "CONFIRMED", "35 KILLED", "drone"),
    (6, "Saudi Arabia", "Yemen", "Saudis down Houthi missile",
     "The missile was aimed at Riyadh; a drone was also downed.", "",
     "Coalition", "OFFICIAL", "INTERCEPTED", "intercept"),
    (7, "Iran", "Gulf", "Iran says 5 tankers exploded",
     "No ship was named; the claim is unconfirmed.", "", "IRGC · AP",
     "CLAIM", "IRAN'S CLAIM", "tanker"),
    (8, "The Gambia", "Vote", "Gambia votes with marbles",
     "Barrow seeks a third term against six rivals.", "", "IEC · AP",
     "CONFIRMED", "MARBLE VOTE", "marble"),
    (9, "Venezuela", "Politics", "Stones thrown at Machado's convoy",
     "The opposition leader was unhurt.", "", "Reuters · EFE",
     "CONFIRMED", "CONVOY HIT", "convoy"),
    (10, "China", "Space", "Tianwen-2 collects asteroid samples",
     "The probe touched Kamo'oalewa at 03:59 UTC.", "", "CNSA",
     "OFFICIAL", "FIRST SAMPLES", "probe"),
    (11, "Uganda", "Roads", "Bus and taxi collide, killing 10",
     "Six more were badly hurt in Kassanda district.", "", "AP · Daily Monitor",
     "CONFIRMED", "10 KILLED", "crash"),
    (12, "England", "Football", "Chelsea beat Liverpool 3-0",
     "Liverpool had a man sent off at Stamford Bridge.", "", "Sportradar · TNT",
     "CONFIRMED", "FULL TIME", "pitch"),
    (13, "Abu Dhabi", "F1", "Hadjar takes first F1 pole",
     "Red Bull's Hadjar starts the Abu Dhabi finale first.", "", "F1 · Reuters",
     "CONFIRMED", "POLE", "f1"),
]

# num, place, text, source
ALSO = [
    (14, "Bolivia", "Diesel strike in its 6th day", "Al Jazeera"),
    (15, "Ukraine", "Zaporizhzhia strike kills 4", "Reuters"),
    (16, "Saudi", "Missile hits Farasan pier", "Coalition"),
    (17, "Hormuz", "Tanker hit, 3 hurt", "Times of Israel"),
    (18, "Iran", "Says a US jet downed its own F-16", "Reuters"),
    (19, "Russia", "Claims 92 drones downed", "MoD"),
    (20, "Lebanon", "Hezbollah vows protests", "Reuters"),
    (21, "Qatar", "Guterres: Gaza 'punishment'", "AP"),
    (22, "Qatar", "Doha Forum opens: 6,750 delegates", "QNA"),
    (23, "Israel", "Ties Gaza exit to disarming", "AP"),
    (24, "Tech", "AI labs find crypto weak spots", "AP"),
    (25, "India", "SpiceJet grounds flights", "PTI"),
    (26, "Vatican", "Pope's concert for the poor", "CWR"),
    (27, "Crypto", "Bitcoin at its 2024 low", "FX Leaders"),
    (28, "US", "Court denies Hasan's last stay", "ABC"),
    (29, "US", "Mangione: 'certainly not a hero'", "NPR"),
    (30, "US", "Thousands march for a slain chef", "AP"),
    (31, "Myanmar", "Monks rally against the ICJ", "AP"),
    (32, "Nauru", "HIV tests for Fiji travellers", "ABC"),
    (33, "Afghanistan", "Kunar landslide kills 3", "Xinhua"),
    (34, "Fr. Guiana", "Human-zoo dead buried", "AP"),
    (35, "Spain", "Barcelona beat Celta 4-1", "GOAL"),
]

NUMBERS = [
    ("12", "killed by Russian strikes in Ukraine"),
    ("8", "hostages killed at a Pakistan mine"),
    ("35", "civilians killed by drones in Sudan"),
    ("123", "drones Kyiv says Russia launched"),
    ("570", "meningitis cases in Gaza since Oct"),
    ("1961", "last US military execution"),
]

TIMELINE = [
    ("00:29", "Missile downed"),
    ("03:59", "Tianwen-2 lands"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea 3-0 Liverpool"),
    ("14:00", "Hadjar takes F1 pole"),
    ("17:00", "Gambia polls close"),
    ("19:17", "Hasan executed"),
    ("21:00", "NROL-132 liftoff"),
]

LEFT_OUT = ("Fujian fire 4 Dec · US F-16 crash 4 Dec · Nigeria Plateau 3-4 Dec · "
            "Sydney heat 4 Dec · Greek cyberattack 4 Dec · Mauritania boat 1 Dec")


# ----------------------------------------------------------------- scenes
def sky(draw, x, y, w, h, top, bottom):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([x, y + i, x + w, y + i], fill=c)


def scene_kyiv(draw, x, y, w, h):
    sky(draw, x, y, w, h, (16, 24, 54), (58, 48, 72))
    for sx, sy in [(30, 12), (70, 20), (150, 10), (210, 16), (260, 12)]:
        draw.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(230, 230, 210))
    draw.line([x + 40, y + 8, x + 150, y + 52], fill=(255, 170, 60), width=2)
    draw.line([x + 90, y + 4, x + 196, y + 46], fill=(255, 170, 60), width=2)
    draw.ellipse([x + 138, y + 44, x + 176, y + 68], fill=(255, 120, 40))
    draw.ellipse([x + 148, y + 50, x + 168, y + 64], fill=(255, 200, 90))
    draw.ellipse([x + 188, y + 40, x + 216, y + 60], fill=(255, 120, 40))
    ground = y + h
    for bx, bw, bh in [(0, 44, 34), (46, 34, 46), (84, 40, 30), (128, 36, 40),
                       (168, 42, 28), (214, 38, 44), (256, 40, 32), (298, 30, 38)]:
        if x + bx > x + w:
            break
        draw.rectangle([x + bx, ground - bh, x + bx + bw, ground], fill=(10, 12, 22))
        for wy in range(ground - bh + 6, ground - 5, 9):
            for wx in range(x + bx + 5, x + bx + bw - 5, 9):
                if (wx + wy) % 3 == 0:
                    draw.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 205, 110))


def scene_mine(draw, x, y, w, h):
    sky(draw, x, y, w, h, (240, 196, 120), (214, 150, 80))
    draw.polygon([(x, y + h), (x + w * 0.34, y + h * 0.30), (x + w * 0.62, y + h)],
                 fill=(150, 96, 52))
    draw.polygon([(x + w * 0.40, y + h), (x + w * 0.72, y + h * 0.22), (x + w, y + h)],
                 fill=(128, 80, 44))
    mx, my = x + w * 0.47, y + h * 0.52
    draw.rectangle([mx, my, mx + w * 0.20, y + h], fill=(40, 30, 22))
    draw.polygon([(mx - 4, my), (mx + w * 0.10, my - 16), (mx + w * 0.20 + 4, my)],
                 fill=(70, 52, 34))
    hx = x + w * 0.14
    draw.line([hx, y + h, hx + 26, y + h * 0.34], fill=(60, 44, 30), width=3)
    draw.line([hx + 52, y + h, hx + 26, y + h * 0.34], fill=(60, 44, 30), width=3)
    draw.line([hx + 13, y + h * 0.67, hx + 39, y + h * 0.67], fill=(60, 44, 30), width=2)
    draw.rectangle([x + w * 0.76, y + h * 0.78, x + w * 0.94, y + h * 0.92],
                   fill=(70, 60, 54))
    draw.ellipse([x + w * 0.78, y + h * 0.90, x + w * 0.83, y + h * 0.99], fill=(30, 26, 22))
    draw.ellipse([x + w * 0.87, y + h * 0.90, x + w * 0.92, y + h * 0.99], fill=(30, 26, 22))


def scene_hood(draw, x, y, w, h):
    sky(draw, x, y, w, h, (120, 170, 220), (200, 222, 240))
    draw.rectangle([x, y + h * 0.82, x + w, y + h], fill=(96, 140, 80))
    bx0, bx1 = x + w * 0.16, x + w * 0.84
    by0, by1 = y + h * 0.34, y + h * 0.84
    draw.rectangle([bx0, by0, bx1, by1], fill=(238, 232, 216))
    draw.polygon([(bx0 - 8, by0), (x + w * 0.5, by0 - h * 0.18), (bx1 + 8, by0)],
                 fill=(120, 60, 44))
    for i in range(6):
        cx = bx0 + 14 + i * (bx1 - bx0 - 28) / 5
        draw.rectangle([cx, by0 + 8, cx + 5, by1 - 6], fill=(200, 194, 176))
    draw.rectangle([bx0 + 8, by1 - 8, bx1 - 8, by1], fill=(210, 204, 186))
    fx = x + w * 0.5
    draw.line([fx, by0 - h * 0.18, fx, by0 - h * 0.34], fill=(60, 60, 60), width=2)
    draw.rectangle([fx, by0 - h * 0.34, fx + 26, by0 - h * 0.34 + 14], fill=(178, 34, 52))
    draw.rectangle([fx, by0 - h * 0.34, fx + 11, by0 - h * 0.34 + 8], fill=(36, 50, 110))
    draw.text((x + w * 0.30, by1 + 4), "FORT HOOD · TEXAS", font=sans_b(11),
              fill=(52, 44, 30))


def scene_flood(draw, x, y, w, h):
    sky(draw, x, y, w, h, (96, 116, 140), (150, 168, 188))
    for rx in range(6, w, 14):
        draw.line([x + rx, y + 4, x + rx - 5, y + h * 0.55], fill=(200, 216, 236), width=1)
    draw.rectangle([x, y + h * 0.58, x + w, y + h], fill=(64, 110, 160))
    for tx in (0.08, 0.38, 0.66):
        px = x + w * tx
        draw.polygon([(px, y + h * 0.62), (px + w * 0.13, y + h * 0.34),
                      (px + w * 0.26, y + h * 0.62)], fill=(226, 220, 200))
        draw.polygon([(px + w * 0.10, y + h * 0.62), (px + w * 0.13, y + h * 0.46),
                      (px + w * 0.16, y + h * 0.62)], fill=(60, 58, 50))
    for wy in (0.70, 0.80, 0.90):
        for wx in range(4, w - 16, 26):
            draw.arc([x + wx, y + h * wy, x + wx + 16, y + h * wy + 6], 180, 360,
                     fill=(170, 205, 235))


def scene_drone(draw, x, y, w, h):
    sky(draw, x, y, w, h, (244, 190, 110), (238, 150, 84))
    draw.rectangle([x, y + h * 0.80, x + w, y + h], fill=(196, 150, 88))
    for tx in (0.10, 0.42, 0.72):
        px = x + w * tx
        draw.polygon([(px, y + h * 0.82), (px + w * 0.11, y + h * 0.60),
                      (px + w * 0.22, y + h * 0.82)], fill=(240, 236, 224))
    cx, cy = x + w * 0.52, y + h * 0.30
    draw.rectangle([cx - 14, cy - 4, cx + 14, cy + 4], fill=(40, 40, 44))
    for dx, dy in [(-22, -10), (22, -10), (-22, 10), (22, 10)]:
        draw.line([cx, cy, cx + dx, cy + dy], fill=(40, 40, 44), width=2)
        draw.ellipse([cx + dx - 7, cy + dy - 2, cx + dx + 7, cy + dy + 2], fill=(70, 70, 76))
    draw.line([cx, cy + 4, x + w * 0.56, y + h * 0.78], fill=(255, 120, 40), width=2)
    draw.ellipse([x + w * 0.50, y + h * 0.66, x + w * 0.64, y + h * 0.86],
                 fill=(255, 110, 36))
    draw.ellipse([x + w * 0.53, y + h * 0.70, x + w * 0.61, y + h * 0.82],
                 fill=(255, 196, 84))


def scene_intercept(draw, x, y, w, h):
    sky(draw, x, y, w, h, (14, 22, 48), (44, 58, 92))
    ground = y + h
    for bx, bw, bh in [(2, 26, 26), (32, 22, 36), (58, 28, 24), (90, 24, 32),
                       (118, 30, 26), (152, 24, 34), (180, 26, 24)]:
        if x + bx > x + w:
            break
        draw.rectangle([x + bx, ground - bh, x + bx + bw, ground], fill=(8, 10, 20))
        for wy in range(ground - bh + 5, ground - 4, 8):
            for wx in range(x + bx + 4, x + bx + bw - 4, 8):
                if (wx * 7 + wy) % 4 == 0:
                    draw.rectangle([wx, wy, wx + 3, wy + 3], fill=(255, 205, 110))
    draw.arc([x + w * 0.06, y + h * 0.05, x + w * 0.72, y + h * 0.95], 300, 80,
             fill=(255, 170, 60), width=2)
    bx, by = x + w * 0.66, y + h * 0.30
    for ang in range(0, 360, 45):
        import math
        ex = bx + 13 * math.cos(math.radians(ang))
        ey = by + 13 * math.sin(math.radians(ang))
        draw.line([bx, by, ex, ey], fill=(255, 214, 90), width=2)
    draw.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 240, 190))


def scene_tanker(draw, x, y, w, h):
    sky(draw, x, y, w, h, (250, 176, 96), (246, 128, 70))
    draw.ellipse([x + w * 0.78, y + h * 0.10, x + w * 0.94, y + h * 0.10 + w * 0.16],
                 fill=(255, 214, 110))
    draw.rectangle([x, y + h * 0.66, x + w, y + h], fill=(36, 84, 130))
    for sx, sw in [(0.06, 0.34), (0.48, 0.30), (0.82, 0.16)]:
        px = x + w * sx
        draw.polygon([(px, y + h * 0.66), (px + w * sw, y + h * 0.66),
                      (px + w * sw - 8, y + h * 0.78), (px + 8, y + h * 0.78)],
                     fill=(44, 40, 44))
        draw.rectangle([px + w * sw * 0.72, y + h * 0.52, px + w * sw * 0.92,
                        y + h * 0.66], fill=(70, 64, 66))
    ex = x + w * 0.60
    draw.polygon([(ex, y + h * 0.52), (ex + 10, y + h * 0.20), (ex + 20, y + h * 0.52)],
                 fill=(255, 110, 36))
    draw.ellipse([ex + 2, y + h * 0.12, ex + 20, y + h * 0.30], fill=(90, 84, 84))


def scene_marble(draw, x, y, w, h):
    sky(draw, x, y, w, h, (240, 238, 226), (226, 222, 204))
    draw.rectangle([x, y + h * 0.80, x + w, y + h], fill=(170, 120, 70))
    for dx, col in [(0.16, (30, 122, 52)), (0.56, (178, 34, 34))]:
        px = x + w * dx
        draw.rectangle([px, y + h * 0.36, px + w * 0.28, y + h * 0.82], fill=col)
        draw.ellipse([px, y + h * 0.28, px + w * 0.28, y + h * 0.44], fill=col)
        draw.ellipse([px + w * 0.10, y + h * 0.32, px + w * 0.18, y + h * 0.40],
                     fill=(30, 30, 30))
    hx, hy = x + w * 0.30, y + h * 0.10
    draw.ellipse([hx, hy, hx + 12, hy + 12], fill=(240, 200, 120))
    draw.line([hx + 6, hy + 12, hx + 6, y + h * 0.32], fill=(120, 90, 60), width=3)
    draw.ellipse([hx + 3, hy + 16, hx + 9, hy + 22], fill=(36, 86, 166))


def scene_convoy(draw, x, y, w, h):
    sky(draw, x, y, w, h, (150, 196, 150), (190, 220, 170))
    draw.rectangle([x, y + h * 0.62, x + w, y + h], fill=(90, 90, 92))
    draw.line([x, y + h * 0.80, x + w, y + h * 0.80], fill=(240, 240, 230), width=2)
    for vx, col in [(0.06, (40, 40, 44)), (0.40, (24, 24, 28)), (0.74, (40, 40, 44))]:
        px = x + w * vx
        draw.rectangle([px, y + h * 0.52, px + w * 0.22, y + h * 0.74], fill=col)
        draw.rectangle([px + w * 0.05, y + h * 0.42, px + w * 0.17, y + h * 0.52],
                       fill=col)
        draw.ellipse([px + 3, y + h * 0.72, px + 11, y + h * 0.80], fill=(16, 16, 16))
        draw.ellipse([px + w * 0.22 - 11, y + h * 0.72, px + w * 0.22 - 3, y + h * 0.80],
                     fill=(16, 16, 16))
    for sx, sy in [(0.30, 0.30), (0.52, 0.22), (0.68, 0.34)]:
        draw.arc([x + w * (sx - 0.10), y + h * (sy - 0.12), x + w * sx, y + h * sy],
                 200, 320, fill=(120, 100, 80), width=1)
        draw.ellipse([x + w * sx - 3, y + h * sy - 3, x + w * sx + 3, y + h * sy + 3],
                     fill=(110, 96, 84))


def scene_probe(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(8, 10, 24))
    for sx, sy in [(14, 8), (60, 16), (110, 6), (160, 14), (44, 26), (190, 8)]:
        if x + sx < x + w:
            draw.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(220, 226, 240))
    ax, ay = x + w * 0.58, y + h * 0.52
    draw.polygon([(ax, ay), (ax + w * 0.20, ay - h * 0.10), (ax + w * 0.30, ay + h * 0.06),
                  (ax + w * 0.24, ay + h * 0.24), (ax + w * 0.06, ay + h * 0.26),
                  (ax - w * 0.04, ay + h * 0.10)], fill=(140, 128, 116))
    draw.ellipse([ax + w * 0.08, ay + h * 0.04, ax + w * 0.15, ay + h * 0.12],
                 fill=(104, 94, 84))
    px, py = x + w * 0.30, y + h * 0.30
    draw.rectangle([px, py, px + w * 0.16, py + h * 0.20], fill=(196, 200, 206))
    draw.rectangle([px - w * 0.14, py + h * 0.04, px, py + h * 0.14], fill=(36, 86, 166))
    draw.rectangle([px + w * 0.16, py + h * 0.04, px + w * 0.30, py + h * 0.14],
                   fill=(36, 86, 166))
    draw.arc([px + w * 0.02, py - h * 0.16, px + w * 0.14, py], 180, 360,
             fill=(220, 224, 230), width=2)
    draw.line([px + w * 0.14, py + h * 0.18, ax + w * 0.06, ay + h * 0.06],
              fill=(220, 224, 230), width=2)


def scene_crash(draw, x, y, w, h):
    sky(draw, x, y, w, h, (170, 205, 235), (215, 232, 246))
    draw.rectangle([x, y + h * 0.74, x + w, y + h], fill=(96, 96, 98))
    bx = x + w * 0.08
    draw.rectangle([bx, y + h * 0.38, bx + w * 0.42, y + h * 0.74], fill=(240, 176, 32))
    for i in range(4):
        wx = bx + 8 + i * w * 0.09
        draw.rectangle([wx, y + h * 0.46, wx + w * 0.06, y + h * 0.58],
                       fill=(150, 200, 230))
    draw.ellipse([bx + 8, y + h * 0.70, bx + 20, y + h * 0.80], fill=(20, 20, 20))
    draw.ellipse([bx + w * 0.42 - 20, y + h * 0.70, bx + w * 0.42 - 8, y + h * 0.80],
                 fill=(20, 20, 20))
    tx = x + w * 0.62
    draw.polygon([(tx, y + h * 0.74), (tx + w * 0.08, y + h * 0.52),
                  (tx + w * 0.24, y + h * 0.52), (tx + w * 0.30, y + h * 0.74)],
                 fill=(220, 220, 224))
    draw.rectangle([tx + w * 0.10, y + h * 0.56, tx + w * 0.22, y + h * 0.66],
                   fill=(150, 200, 230))
    draw.ellipse([tx + 4, y + h * 0.70, tx + 14, y + h * 0.79], fill=(20, 20, 20))
    draw.ellipse([tx + w * 0.30 - 14, y + h * 0.70, tx + w * 0.30 - 4, y + h * 0.79],
                 fill=(20, 20, 20))
    sx, sy = x + w * 0.54, y + h * 0.52
    for dx, dy in [(-10, -8), (0, -12), (10, -8), (-12, 2), (12, 2)]:
        draw.line([sx, sy, sx + dx, sy + dy], fill=(255, 120, 40), width=2)


def scene_pitch(draw, x, y, w, h):
    for i in range(6):
        col = (52, 140, 64) if i % 2 == 0 else (64, 156, 76)
        draw.rectangle([x + i * w / 6, y, x + (i + 1) * w / 6, y + h], fill=col)
    draw.line([x + w / 2, y, x + w / 2, y + h], fill=(245, 245, 240), width=2)
    draw.ellipse([x + w / 2 - 16, y + h / 2 - 16, x + w / 2 + 16, y + h / 2 + 16],
                 outline=(245, 245, 240), width=2)
    draw.rectangle([x + 4, y + h * 0.28, x + w * 0.14, y + h * 0.72],
                   outline=(245, 245, 240), width=2)
    draw.rectangle([x + w * 0.86, y + h * 0.28, x + w - 4, y + h * 0.72],
                   outline=(245, 245, 240), width=2)
    draw.ellipse([x + w * 0.62, y + h * 0.60, x + w * 0.62 + 12, y + h * 0.60 + 12],
                 fill=(250, 250, 250), outline=(30, 30, 30))
    draw.rectangle([x + w * 0.18, y + 4, x + w * 0.56, y + 22], fill=(16, 20, 28))
    draw.text((x + w * 0.21, y + 7), "CHE 3-0 LIV", font=sans_b(11), fill=(255, 214, 90))


def scene_f1(draw, x, y, w, h):
    sky(draw, x, y, w, h, (120, 170, 220), (200, 224, 242))
    draw.rectangle([x, y + h * 0.70, x + w, y + h], fill=(70, 70, 74))
    draw.line([x, y + h * 0.85, x + w, y + h * 0.85], fill=(245, 245, 240), width=2)
    cx, cy = x + w * 0.18, y + h * 0.58
    draw.polygon([(cx, cy), (cx + w * 0.30, cy - h * 0.06), (cx + w * 0.52, cy),
                  (cx + w * 0.62, cy + h * 0.10), (cx + w * 0.10, cy + h * 0.12)],
                 fill=(200, 30, 40))
    draw.polygon([(cx + w * 0.20, cy - h * 0.04), (cx + w * 0.30, cy - h * 0.16),
                  (cx + w * 0.40, cy - h * 0.04)], fill=(160, 22, 32))
    draw.rectangle([cx - 4, cy - h * 0.14, cx + 6, cy + h * 0.04], fill=(30, 30, 34))
    draw.rectangle([cx + w * 0.58, cy - h * 0.02, cx + w * 0.66, cy + h * 0.12],
                   fill=(30, 30, 34))
    for wx in (cx + w * 0.08, cx + w * 0.46):
        draw.ellipse([wx, cy + h * 0.08, wx + 16, cy + h * 0.08 + 16], fill=(18, 18, 18))
        draw.ellipse([wx + 5, cy + h * 0.08 + 5, wx + 11, cy + h * 0.08 + 11],
                     fill=(180, 180, 186))


SCENES = {
    "kyiv": scene_kyiv, "mine": scene_mine, "hood": scene_hood,
    "flood": scene_flood, "drone": scene_drone, "intercept": scene_intercept,
    "tanker": scene_tanker, "marble": scene_marble, "convoy": scene_convoy,
    "probe": scene_probe, "crash": scene_crash, "pitch": scene_pitch,
    "f1": scene_f1,
}

# -------------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-70, 55), (-65, 50), (-60, 46), (-70, 44),
     (-74, 40), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30),
     (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 15), (-86, 13),
     (-83, 9), (-79, 9), (-81, 13), (-84, 16), (-88, 16), (-91, 19),
     (-97, 16), (-102, 18), (-105, 20), (-110, 23), (-114, 29), (-117, 33),
     (-122, 37), (-124, 43), (-124, 48), (-130, 54), (-140, 60), (-152, 60),
     (-162, 61), (-168, 66)],
    [(-79, 9), (-75, 11), (-72, 12), (-68, 11), (-62, 10), (-55, 6), (-50, 0),
     (-44, -3), (-35, -8), (-39, -13), (-40, -20), (-48, -26), (-52, -33),
     (-58, -39), (-62, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54),
     (-74, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -20), (-70, -18),
     (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4), (-79, 9)],
    [(-10, 37), (-9, 43), (-2, 44), (0, 46), (-5, 48), (-1, 50), (3, 51),
     (7, 54), (8, 57), (13, 56), (19, 55), (24, 59), (30, 60), (31, 65),
     (28, 71), (20, 70), (13, 67), (6, 62), (5, 58), (0, 52), (-6, 50),
     (-10, 44), (-10, 37)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 55), (1, 52), (-1, 50), (-5, 50)],
    [(-17, 15), (-10, 31), (-6, 35), (3, 37), (10, 37), (15, 32), (22, 33),
     (30, 31), (33, 27), (35, 23), (37, 18), (39, 15), (43, 12), (48, 11),
     (51, 10), (48, 5), (42, -2), (40, -8), (39, -15), (36, -20), (33, -26),
     (28, -33), (20, -35), (17, -32), (14, -25), (12, -18), (13, -10),
     (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 15)],
    [(26, 41), (30, 45), (40, 45), (48, 47), (50, 50), (60, 51), (70, 50),
     (80, 50), (90, 50), (100, 51), (110, 52), (120, 53), (130, 48),
     (135, 45), (140, 40), (142, 50), (150, 60), (160, 65), (170, 66),
     (178, 65), (178, 70), (160, 70), (140, 72), (120, 73), (100, 77),
     (80, 73), (60, 69), (45, 68), (35, 65), (32, 60), (30, 50), (28, 45),
     (26, 41)],
    [(72, 20), (75, 15), (77, 8), (80, 10), (84, 18), (88, 22), (92, 22),
     (89, 24), (80, 30), (74, 28), (72, 20)],
    [(92, 22), (95, 20), (97, 15), (100, 8), (103, 2), (104, 8), (101, 13),
     (98, 18), (95, 22), (92, 22)],
    [(35, 28), (39, 21), (43, 12), (48, 14), (52, 15), (55, 17), (59, 22),
     (57, 26), (52, 26), (50, 29), (48, 30), (42, 37), (36, 36), (35, 28)],
    [(130, 31), (133, 34), (137, 35), (140, 37), (141, 40), (142, 44),
     (140, 42), (138, 38), (135, 34), (131, 32), (130, 31)],
    [(95, 5), (100, 0), (105, -3), (110, -4), (115, -3), (120, -2), (125, -1),
     (120, 0), (110, 1), (100, 2), (95, 5)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (137, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (145, -15),
     (142, -11), (142, -14), (140, -17), (136, -15), (135, -12), (132, -11),
     (130, -12), (126, -14), (122, -17), (118, -20), (113, -22)],
    [(167, -45), (170, -43), (173, -41), (176, -38), (178, -37), (176, -40),
     (174, -41), (172, -44), (169, -46), (167, -45)],
]

# story num -> (lon, lat); 10 is in space, pinned at the top edge
PINS = {
    1: (31, 50), 2: (66, 29), 3: (-98, 31), 4: (34, 31), 5: (30, 13),
    6: (44, 22), 7: (53, 29), 8: (-17, 13), 9: (-67, 10), 10: (165, 45),
    11: (32, 1), 12: (-1, 52), 13: (57, 21),
}


def draw_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(168, 200, 224),
                   outline=(90, 110, 130), width=1)

    def proj(lon, lat):
        px = x + (lon + 170) / 360.0 * w
        py = y + (78 - lat) / 140.0 * h
        return (px, py)

    for poly in CONTINENTS:
        draw.polygon([proj(lon, lat) for lon, lat in poly], fill=(126, 160, 96),
                     outline=(86, 116, 66))
    for num in sorted(PINS):
        lon, lat = PINS[num]
        px, py = proj(lon, lat)
        pin(draw, px, py, num, num <= 3)
    draw.text((x + 4, y + h - 15), "10 = in space", font=sans(9), fill=(40, 60, 84))


# ------------------------------------------------------------------ cards
def draw_card(draw, x, y, w, h, card, lead=False):
    x, y, w, h = int(x), int(y), int(w), int(h)
    num, region, field, head, summ, why, src, bdg, tag, scene = card
    draw.rounded_rectangle([x, y, x + w, y + h], 6, fill=CARD_BG,
                           outline=(150, 140, 120), width=1)
    sh = 84 if lead else 34
    SCENES[scene](draw, x + 3, y + 3, w - 6, sh)
    pin(draw, x + 15, y + 15, num, lead)
    tf = sans_b(9 if lead else 8)
    tw = draw.textlength(tag, font=tf)
    draw.rectangle([x + w - tw - 16, y + 6, x + w - 6, y + 21], fill=RED)
    draw.text((x + w - tw - 11, y + 8), tag, font=tf, fill=(255, 255, 255))
    ty = y + sh + 8
    draw.text((x + 8, ty), (region + " · " + field).upper(),
              font=sans_b(10 if lead else 8), fill=RED)
    ty += 14 if lead else 10
    hf = serif_b(23 if lead else 14)
    ty = text_block(draw, (x + 8, ty), head, hf, INK, w - 16,
                    25 if lead else 15.5, max_lines=2)
    ty += 1
    ty = text_block(draw, (x + 8, ty), summ, sans(11 if lead else 9),
                    (52, 50, 46), w - 16, 13.5 if lead else 10.5, max_lines=2)
    if lead and why:
        ty += 2
        draw.text((x + 8, ty), "WHY IT MATTERS", font=sans_b(10), fill=RED)
        ty += 12
        ty = text_block(draw, (x + 8, ty), why, sans(11), INK, w - 16, 13,
                        max_lines=1)
    fy = y + h - 18
    draw.text((x + 8, fy + 3), src, font=sans(9.5 if lead else 8.5), fill=GREY)
    badge(draw, x + w - 8, fy + 1, bdg)


def masthead(draw):
    draw.rectangle([6, 6, 1018, 118], fill=NAVY)
    draw.text((16, 14), "THE WORLD IN ONE DAY · EVERY STORY HAPPENED OR WAS FIRST "
                        "REPORTED ON SAT 5 DEC 2026 · TIMES UTC",
              font=sans_b(10), fill=GOLD)
    draw.text((14, 30), "Saturday 5 December 2026", font=serif_b(45),
              fill=(255, 255, 255))
    draw.text((16, 90), "Russian strikes kill 12 in Ukraine · Pakistan mine siege "
                        "ends · Fort Hood gunman executed",
              font=sans(13), fill=(226, 230, 240))
    draw.rounded_rectangle([750, 14, 1006, 110], 6, outline=GOLD, width=2)
    draw.text((766, 24), "35 STORIES", font=serif_b(21), fill=GOLD)
    draw.text((766, 54), "6 CONTINENTS + SPACE", font=sans_b(11), fill=(255, 255, 255))
    draw.text((766, 72), "ALL DATED 5 DEC 2026", font=sans_b(11), fill=(255, 255, 255))
    draw.text((766, 90), "13 DRAWN SCENES · MAP · DATE CHECK", font=sans(9),
              fill=(200, 208, 224))


def numbers_strip(draw):
    y = 124
    draw.text((12, y), "SATURDAY IN NUMBERS", font=sans_b(11), fill=NAVY)
    y += 16
    cell = 1000 / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = 12 + i * cell
        draw.text((cx, y), num, font=serif_b(30), fill=RED)
        nw = draw.textlength(num, font=serif_b(30))
        text_block(draw, (cx + nw + 6, y + 3), label, sans(9.5), INK,
                   cell - nw - 12, 11, max_lines=3)
        if i:
            draw.line([cx - 6, y + 2, cx - 6, y + 30], fill=(190, 180, 158), width=1)


def timeline_strip(draw):
    y0, y1 = 176, 224
    draw.rectangle([6, y0, 1018, y1], fill=NAVY)
    draw.text((16, y0 + 6), "THE DAY IN UTC", font=sans_b(11), fill=GOLD)
    lx0, lx1, ly = 150, 978, y0 + 24
    draw.line([lx0, ly, lx1, ly], fill=GOLD, width=2)
    step = (lx1 - lx0) / (len(TIMELINE) - 1)
    for i, (tm, label) in enumerate(TIMELINE):
        cx = lx0 + i * step
        draw.ellipse([cx - 4, ly - 4, cx + 4, ly + 4], fill=RED,
                     outline=(255, 255, 255), width=1)
        tw = draw.textlength(tm, font=sans_b(11))
        draw.text((cx - tw / 2, ly - 20), tm, font=sans_b(11), fill=(255, 255, 255))
        lines = wrap(draw, label, sans(8.5), 104)
        ly2 = ly + 7
        for line in lines[:2]:
            lw = draw.textlength(line, font=sans(8.5))
            tx = min(max(cx - lw / 2, 148), 1014 - lw)
            draw.text((tx, ly2), line, font=sans(8.5), fill=(210, 218, 232))
            ly2 += 10


def also_panel(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], 6, fill=NAVY)
    draw.text((x + 12, y + 8), "ALSO ON SATURDAY 5 DECEMBER",
              font=sans_b(12.5), fill=GOLD)
    rt = "22 MORE · ALL DATED 5 DEC 2026"
    draw.text((x + w - draw.textlength(rt, font=sans_b(9)) - 12, y + 11), rt,
              font=sans_b(9), fill=(200, 208, 224))
    col_w = (w - 36) / 2
    for i, (num, place, text, src) in enumerate(ALSO):
        col = 0 if i < 11 else 1
        row = i if i < 11 else i - 11
        cx = x + 12 + col * (col_w + 12)
        cy = y + 32 + row * 15
        draw.text((cx, cy), str(num), font=sans_b(10), fill=GOLD)
        body = place + " — " + text
        avail = col_w - 24 - draw.textlength(" · " + src, font=sans(8.5))
        while body and draw.textlength(body, font=sans(9.5)) > avail:
            body = body.rsplit(" ", 1)[0]
        draw.text((cx + 24, cy), body, font=sans(9.5), fill=(240, 242, 248))
        bw = draw.textlength(body, font=sans(9.5))
        draw.text((cx + 28 + bw, cy + 1), "· " + src, font=sans(8.5),
                  fill=(170, 182, 204))


def footer(draw):
    y = 934
    draw.text((12, y), "DATE CHECK — NOT 5 DEC:", font=sans_b(11), fill=RED)
    lx = 12 + draw.textlength("DATE CHECK — NOT 5 DEC:  ", font=sans_b(11))
    text_block(draw, (lx, y), LEFT_OUT, sans(10.5), INK, 1012 - lx, 13, max_lines=2)
    y += 30
    lx = 12
    notes = [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "gov't / army"),
             ("REPORTED", "one outlet"), ("CLAIM", "unverified")]
    for label, note in notes:
        fnt = sans_b(9)
        tw = draw.textlength(label, font=fnt)
        draw.rounded_rectangle([lx, y, lx + tw + 12, y + 15], 4, fill=BADGE[label])
        draw.text((lx + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
        lx += tw + 16
        draw.text((lx, y + 2), note, font=sans(9.5), fill=INK)
        lx += draw.textlength(note, font=sans(9.5)) + 14
    rt = "A RECORD, NOT A FORECAST — compiled 6 Dec from 5 Dec reports"
    draw.text((1012 - draw.textlength(rt, font=sans_b(10)), y + 2), rt,
              font=sans_b(10), fill=NAVY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([6, 6, 1018, 1018], outline=NAVY, width=2)
    masthead(draw)
    numbers_strip(draw)
    timeline_strip(draw)
    trio_w = 326
    for i, card in enumerate(CARDS[:3]):
        draw_card(draw, 12 + i * (trio_w + 11), 228, trio_w, 232, card, lead=True)
    gw, gh = 194, 124
    for i, card in enumerate(CARDS[3:]):
        col, row = i % 5, i // 5
        draw_card(draw, 12 + col * (gw + 7.5), 466 + row * (gh + 6), gw, gh, card)
    draw.text((12, 730), "WHERE IT HAPPENED — PINS = STORY NUMBERS · RED = LEAD",
              font=sans_b(11), fill=NAVY)
    draw_map(draw, 12, 750, 478, 134)
    draw.text((12, 890), "Pins match stories 1-13 · 6 continents + space",
              font=sans(10), fill=GREY)
    also_panel(draw, 498, 726, 514, 200)
    footer(draw)
    img.save(OUT, optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    render()
