"""Draw the 5 December 2026 world-news poster.

Rendered at 2048x2048, downscaled to 1024x1024 for crisp type.
Pure Pillow plus bundled DejaVu fonts. Fixed text, no clock, no
randomness, no network: the same code always draws the same bytes.

Layout: masthead with the date, one hero story beside a world map,
a strip of four top stories, then four sections in two columns.
26 stories, all 6 continents, short headlines that stay legible
when the image is shrunk to about 300 pixels across.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_BOLD = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")
FONT_REG = os.path.join(HERE, "fonts", "DejaVuSans.ttf")

W = 2048
OUT = 1024
MARGIN = 64

BG = (10, 16, 30)
PANEL = (18, 28, 48)
PANEL_EDGE = (44, 62, 92)
PAPER = (244, 241, 232)
MUTED = (182, 194, 214)
AMBER = (245, 184, 65)
RED = (240, 102, 62)
TEAL = (46, 196, 182)
SKY = (90, 169, 230)
MAP_FILL = (30, 48, 78)
MAP_EDGE = (70, 96, 138)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, gap=6):
    lines = wrap(draw, text, fnt, max_w)
    step = fnt.size + gap
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def measure(draw, text, fnt, max_w, gap=6):
    return len(wrap(draw, text, fnt, max_w)) * (fnt.size + gap)


def card(draw, box, fill=PANEL, edge=PANEL_EDGE, radius=18, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill,
                           outline=edge, width=width)


HERO_KICKER = "TOP STORY - STRAIT OF HORMUZ"
HERO_TITLE = "US F-16 down near Hormuz; pilot rescued by drone boat"
HERO_SUB = ("Trump: pilot in great shape. Pentagon suspects a "
            "missile hit; cause unconfirmed.")

TOP_STRIP = [
    ("HOSTAGES - PAKISTAN", RED,
     "Militants seize hostages at Reko Diq copper mine",
     "Foreigners among captives; rescue under way."),
    ("MISSILE - RIYADH", RED,
     "Coalition says Houthi missile toward Riyadh downed",
     "Intercepted early Saturday, coalition says."),
    ("ELECTION - THE GAMBIA", SKY,
     "Gambia votes by marble; Barrow seeks third term",
     "1.14m voters, 7 candidates, no runoff."),
    ("COURTS - TEXAS", AMBER,
     "Fort Hood firing squad set today; top court clears way",
     "First military execution since 1961; 1pm CT."),
]

SECTIONS = [
    ("WAR & DIPLOMACY", RED, [
        ("Kyiv mourns drone-wave dead; embassies damaged",
         "German mission hit; Berlin summons Russian envoy."),
        ("Winter rains flood Gaza displacement camps", None),
        ("Grenade wounds soldiers amid Beirut protests", None),
        ("Tehran signals dialogue; Vance outreach", None),
        ("Kim Jong Un ends state visit to China", None),
        ("Cuba protests jet flight over Havana airspace", None),
    ]),
    ("MONEY & MARKETS", AMBER, [
        ("India RBI hikes repo rate 50bp to 6%",
         "Move aimed at taming inflation."),
        ("Bitcoin slips under $50,000 on security fears", None),
        ("Trump backs Nvidia chief after grilling", None),
        ("TSMC US total disputed: $365bn vs $265bn", None),
        ("Mercosur rift: Lula warns Brazil may deal alone",
         "Milei takes rotating chair in Montevideo."),
    ]),
    ("SCIENCE & PLANET", TEAL, [
        ("WMO: El Nino may persist into 2027",
         "More heat, floods and drought risk ahead."),
        ("SE Australia on high fire danger in heatwave", None),
        ("Sarov blast kills 5; radiation normal", None),
        ("Tesla FSD launches in China", None),
        ("Cheetah cubs at Kuno; India count 66", None),
    ]),
    ("WORLD & SPORT", SKY, [
        ("Indonesia Papua unrest toll rises to 62", None),
        ("Ex-adviser Bolton jailed six months", None),
        ("UN seeks $2.8bn for Horn hunger crisis", None),
        ("ADB: $350m for Bangladesh education", None),
        ("World chess: Sindarov holds lead after draw", None),
    ]),
]

# Rough continent shapes in a 1000x520 map space, drawn as polygons.
CONTINENTS = [
    [(60, 120), (150, 70), (280, 60), (330, 110), (300, 190),
     (240, 210), (210, 280), (160, 300), (120, 230), (70, 190)],
    [(230, 330), (280, 310), (330, 350), (320, 440), (280, 500),
     (250, 450), (235, 380)],
    [(460, 90), (560, 70), (600, 120), (560, 160), (480, 150),
     (450, 120)],
    [(470, 190), (570, 180), (610, 240), (580, 340), (530, 380),
     (490, 320), (460, 250)],
    [(600, 80), (760, 60), (900, 90), (920, 160), (840, 200),
     (760, 190), (700, 260), (650, 300), (610, 220), (600, 140)],
    [(800, 330), (900, 320), (940, 370), (900, 430), (820, 420),
     (790, 380)],
]

# Pins in map space: (x, y, number). Numbers match the strip order
# plus the hero: 0 = hero, 1..4 = top strip.
PINS = [
    (665, 200, "0"),
    (720, 250, "1"),
    (598, 240, "2"),
    (465, 265, "3"),
    (170, 180, "4"),
]

MAP_LEGEND = "0 Hormuz  1 Reko Diq  2 Riyadh  3 Gambia  4 Texas"


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    mw = x1 - x0
    mh = y1 - y0
    sx = mw / 1000.0
    sy = mh / 520.0
    for shape in CONTINENTS:
        pts = [(x0 + px * sx, y0 + py * sy) for px, py in shape]
        draw.polygon(pts, fill=MAP_FILL, outline=MAP_EDGE, width=2)
    pin_font = font(FONT_BOLD, 30)
    for px, py, label in PINS:
        cx = x0 + px * sx
        cy = y0 + py * sy
        r = 24
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=AMBER,
                     outline=BG, width=3)
        tw = draw.textlength(label, font=pin_font)
        draw.text((cx - tw / 2, cy - 19), label, font=pin_font, fill=BG)


def build_poster():
    img = Image.new("RGB", (W, W), BG)
    draw = ImageDraw.Draw(img)

    f_kicker = font(FONT_BOLD, 32)
    f_date = font(FONT_BOLD, 96)
    f_hero = font(FONT_BOLD, 72)
    f_hero_sub = font(FONT_REG, 36)
    f_strip_k = font(FONT_BOLD, 28)
    f_strip_t = font(FONT_BOLD, 39)
    f_strip_s = font(FONT_REG, 30)
    f_sec = font(FONT_BOLD, 39)
    f_title = font(FONT_BOLD, 36)
    f_sub = font(FONT_REG, 28)
    f_foot = font(FONT_REG, 28)
    f_foot_b = font(FONT_BOLD, 28)
    f_legend = font(FONT_REG, 22)

    x = MARGIN
    y = 44
    draw.text((x, y), "THE WORLD IN ONE DAY", font=f_kicker, fill=AMBER)
    y += 48
    draw.text((x, y), "Saturday 5 December 2026", font=f_date, fill=PAPER)
    y += 118
    draw.line([(x, y), (W - MARGIN, y)], fill=AMBER, width=5)
    y += 20
    draw.text((x, y), "26 dated stories  -  6 continents  -  one front page",
              font=f_foot, fill=MUTED)
    y += 52

    hero_top = y
    hero_h = 408
    map_w = 620
    hero_w = W - 2 * MARGIN - map_w - 28
    card(draw, [x, hero_top, x + hero_w, hero_top + hero_h])
    hx = x + 36
    hy = hero_top + 30
    draw.text((hx, hy), HERO_KICKER, font=f_strip_k, fill=RED)
    hy += 48
    hy = text_block(draw, hx, hy, HERO_TITLE, f_hero, PAPER,
                    hero_w - 72, gap=8)
    hy += 10
    text_block(draw, hx, hy, HERO_SUB, f_hero_sub, MUTED,
               hero_w - 72, gap=6)

    map_x0 = x + hero_w + 28
    card(draw, [map_x0, hero_top, W - MARGIN, hero_top + hero_h])
    draw.text((map_x0 + 28, hero_top + 22), "WHERE IT HAPPENED",
              font=f_strip_k, fill=SKY)
    draw_map(draw, [map_x0 + 24, hero_top + 74,
                    W - MARGIN - 24, hero_top + hero_h - 66])
    draw.text((map_x0 + 24, hero_top + hero_h - 46), MAP_LEGEND,
              font=f_legend, fill=MUTED)
    y = hero_top + hero_h + 24

    strip_h = 284
    gap = 20
    card_w = (W - 2 * MARGIN - 3 * gap) // 4
    for i, (kicker, color, title, sub) in enumerate(TOP_STRIP):
        cx0 = x + i * (card_w + gap)
        card(draw, [cx0, y, cx0 + card_w, y + strip_h])
        draw.rectangle([cx0, y, cx0 + card_w, y + 10], fill=color)
        tx = cx0 + 24
        ty = y + 26
        draw.text((tx, ty), kicker, font=f_strip_k, fill=color)
        ty += 42
        ty = text_block(draw, tx, ty, title, f_strip_t, PAPER,
                        card_w - 48, gap=4)
        ty += 4
        text_block(draw, tx, ty, sub, f_strip_s, MUTED,
                   card_w - 48, gap=3)
    y += strip_h + 24

    col_gap = 28
    col_w = (W - 2 * MARGIN - col_gap) // 2

    def section_height(stories):
        total = 52 + 16
        for title, sub in stories:
            total += measure(draw, title, f_title, col_w - 28, gap=3)
            if sub:
                total += measure(draw, sub, f_sub, col_w - 28, gap=3)
            total += 9
        return total

    row_heights = [max(section_height(SECTIONS[0][2]),
                       section_height(SECTIONS[1][2])),
                   max(section_height(SECTIONS[2][2]),
                       section_height(SECTIONS[3][2]))]
    row_top = y
    for idx, (name, color, stories) in enumerate(SECTIONS):
        col = idx % 2
        row = idx // 2
        sx = x + col * (col_w + col_gap)
        sy = row_top + (row_heights[0] + 32 if row else 0)
        draw.text((sx, sy), name, font=f_sec, fill=color)
        sy += 52
        draw.line([(sx, sy), (sx + col_w, sy)], fill=color, width=3)
        sy += 16
        for title, sub in stories:
            draw.ellipse([sx, sy + 12, sx + 13, sy + 25], fill=color)
            tx = sx + 28
            tw = col_w - 28
            sy = text_block(draw, tx, sy, title, f_title, PAPER,
                            tw, gap=3)
            if sub:
                sy = text_block(draw, tx, sy, sub, f_sub, MUTED,
                                tw, gap=3)
            sy += 9

    foot_y = W - 76
    draw.line([(x, foot_y - 18), (W - MARGIN, foot_y - 18)],
              fill=PANEL_EDGE, width=2)
    left = "Date check: Saturday 5 Dec 2026 = World Soil Day + Intl Volunteer Day"
    draw.text((x, foot_y), left, font=f_foot, fill=MUTED)
    right = "Sources: Reuters, CNN, AP, BBC"
    rw = draw.textlength(right, font=f_foot_b)
    draw.text((W - MARGIN - rw, foot_y), right, font=f_foot_b, fill=PAPER)

    return img.resize((OUT, OUT), Image.LANCZOS)
