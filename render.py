"""Poster renderer for the 5 December 2026 news-image entry.

Draws a 2048x2048 broadsheet-style front page with Pillow and
bundled DejaVu fonts, then downscales to the required 1024x1024.
Every string and coordinate is fixed in this file: no clock, no
randomness, no network, so repeated runs give identical bytes.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_REG = os.path.join(HERE, "fonts", "DejaVuSans.ttf")
FONT_BOLD = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")

S = 2  # supersample factor: draw at 2048, ship at 1024
W = 1024 * S
MARGIN = 28 * S

BG = (9, 13, 27)
PANEL = (16, 24, 46)
PANEL_EDGE = (44, 62, 102)
INK = (242, 240, 232)
MUTED = (168, 178, 198)
GOLD = (232, 178, 42)
ORANGE = (238, 104, 52)
SKY = (84, 168, 235)
TEAL = (52, 199, 186)
MAP_LAND = (34, 52, 88)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size * S)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured with the real font metrics."""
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


def text_block(draw, x, y, text, fnt, fill, max_w, leading):
    """Draw wrapped text; return the y just below the block."""
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def panel(draw, box, edge=PANEL_EDGE):
    draw.rounded_rectangle(box, radius=10 * S, fill=PANEL, outline=edge,
                           width=max(1, S))


def kicker(draw, x, y, text, fill, size=13):
    draw.text((x, y), text, font=font(size, bold=True), fill=fill)
    return y + int(size * 1.7) * S


# ---------------------------------------------------------------- content

HERO_KICKER = "TOP STORY - STRAIT OF HORMUZ"
HERO_HEAD = "US F-16 down near Hormuz; pilot rescued by drone boat"
HERO_DECK = ("Trump: pilot in great shape. Pentagon suspects a missile "
             "hit; cause unconfirmed.")

CARDS = [
    ("HOSTAGES - PAKISTAN", ORANGE,
     "Militants seize hostages at Reko Diq copper mine",
     "Foreigners among captives; rescue under way."),
    ("MISSILE - RIYADH", ORANGE,
     "Coalition says Houthi missile toward Riyadh downed",
     "Intercepted early Saturday, coalition says."),
    ("ELECTION - THE GAMBIA", SKY,
     "Gambia votes by marble; Barrow seeks third term",
     "1.14m voters, 7 candidates, no runoff."),
    ("COURTS - TEXAS", GOLD,
     "Fort Hood firing squad set today; top court clears way",
     "First military execution since 1961; 1pm CT."),
]

WAR = [
    ("Kyiv mourns drone-wave dead; embassies damaged",
     "German mission hit; Berlin summons Russian envoy."),
    ("Winter rains flood Gaza displacement camps", None),
    ("Grenade wounds soldiers amid Beirut protests", None),
    ("Tehran signals dialogue; Vance outreach", None),
    ("Kim Jong Un ends state visit to China", None),
    ("Cuba protests jet flight over Havana airspace", None),
]

MONEY = [
    ("India RBI hikes repo rate 50bp to 6%",
     "Move aimed at taming inflation."),
    ("Bitcoin slips under $50,000 on security fears", None),
    ("Trump backs Nvidia chief after grilling", None),
    ("TSMC US total disputed: $365bn vs $265bn", None),
    ("Mercosur rift: Lula warns Brazil may deal alone",
     "Milei takes rotating chair in Montevideo."),
]

SCIENCE = [
    ("WMO: El Nino may persist into 2027",
     "More heat, floods and drought risk ahead."),
    ("SE Australia on high fire danger in heatwave", None),
    ("Sarov blast kills 5; radiation normal", None),
    ("Tesla FSD launches in China", None),
    ("Cheetah cubs at Kuno; India count 66", None),
]

WORLD = [
    ("Indonesia Papua unrest toll rises to 62", None),
    ("Ex-adviser Bolton jailed six months", None),
    ("UN seeks $2.8bn for Horn hunger crisis", None),
    ("ADB: $350m for Bangladesh education", None),
    ("World chess: Sindarov holds lead after draw", None),
]

# Stylised continent outlines for the locator map, in a 300x170 box.
CONTINENTS = [
    [(8, 30), (60, 14), (96, 26), (88, 52), (60, 66), (40, 58), (22, 74),
     (14, 52)],                                            # N America
    [(52, 92), (78, 86), (92, 104), (80, 140), (62, 152), (52, 120)],  # S America
    [(128, 34), (152, 24), (168, 36), (158, 52), (140, 54)],            # Europe
    [(132, 66), (164, 60), (182, 82), (172, 122), (150, 128), (138, 96)],  # Africa
    [(172, 26), (236, 16), (282, 30), (276, 58), (244, 66), (232, 92),
     (212, 78), (196, 58), (178, 46)],                                  # Asia
    [(238, 108), (272, 102), (288, 118), (276, 138), (248, 136),
     (236, 124)],                                                       # Australia
]

# (number, x, y) marker spots inside the same 300x170 map box.
MARKERS = [(0, 214, 66), (1, 234, 60), (2, 196, 54), (3, 146, 84),
           (4, 52, 48)]
LEGEND = "0 Hormuz  1 Reko Diq  2 Riyadh  3 Gambia  4 Texas"


# ---------------------------------------------------------------- drawing

def draw_map(draw, x0, y0, w, h):
    """Locator map: land blobs plus numbered gold markers."""
    scale = min(w / 300.0, h / 170.0)
    for poly in CONTINENTS:
        pts = [(x0 + px * scale, y0 + py * scale) for px, py in poly]
        draw.polygon(pts, fill=MAP_LAND, outline=PANEL_EDGE)
    fnt = font(11, bold=True)
    for num, px, py in MARKERS:
        cx, cy = x0 + px * scale, y0 + py * scale
        r = 10 * S
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
        label = str(num)
        tw = draw.textlength(label, font=fnt)
        draw.text((cx - tw / 2, cy - 8 * S), label, font=fnt, fill=BG)


def draw_card(draw, box, kick, accent, head, deck):
    x0, y0, x1, y1 = box
    panel(draw, box)
    draw.rectangle([x0, y0, x1, y0 + 5 * S], fill=accent)
    inner_x = x0 + 12 * S
    inner_w = x1 - x0 - 24 * S
    y = kicker(draw, inner_x, y0 + 12 * S, kick, accent, size=12)
    y = text_block(draw, inner_x, y, head, font(17, bold=True), INK,
                   inner_w, 21 * S)
    if deck:
        text_block(draw, inner_x, y + 2 * S, deck, font(12), MUTED,
                   inner_w, 15 * S)


def draw_section(draw, x, y, w, title, accent, items):
    """One headed bullet column; returns y below the last item."""
    y = kicker(draw, x, y, title, accent, size=16)
    draw.line([x, y - 6 * S, x + w, y - 6 * S], fill=accent, width=2 * S)
    head_f = font(15, bold=True)
    deck_f = font(11)
    for head, deck in items:
        draw.ellipse([x, y + 6 * S, x + 7 * S, y + 13 * S], fill=accent)
        y = text_block(draw, x + 14 * S, y, head, head_f, INK,
                       w - 14 * S, 19 * S)
        if deck:
            y = text_block(draw, x + 14 * S, y, deck, deck_f, MUTED,
                           w - 14 * S, 14 * S)
        y += 5 * S
    return y


def poster():
    img = Image.new("RGB", (W, W), BG)
    draw = ImageDraw.Draw(img)
    right = W - MARGIN
    y = MARGIN

    y = kicker(draw, MARGIN, y, "THE WORLD IN ONE DAY", GOLD, size=14)
    draw.text((MARGIN, y), "Saturday 5 December 2026",
              font=font(52, bold=True), fill=INK)
    y += 66 * S
    draw.line([MARGIN, y, right, y], fill=GOLD, width=3 * S)
    y += 10 * S
    draw.text((MARGIN, y), "26 dated stories - 6 continents - one front page",
              font=font(14), fill=MUTED)
    y += 26 * S

    # Hero panel (left) and locator map (right).
    hero_w = int((right - MARGIN) * 0.63)
    hero_h = 168 * S
    hero_box = [MARGIN, y, MARGIN + hero_w, y + hero_h]
    panel(draw, hero_box)
    hy = kicker(draw, MARGIN + 16 * S, y + 14 * S, HERO_KICKER, ORANGE,
                size=13)
    hy = text_block(draw, MARGIN + 16 * S, hy, HERO_HEAD,
                    font(32, bold=True), INK, hero_w - 32 * S, 38 * S)
    text_block(draw, MARGIN + 16 * S, hy + 4 * S, HERO_DECK, font(15),
               MUTED, hero_w - 32 * S, 19 * S)

    map_x0 = MARGIN + hero_w + 14 * S
    map_box = [map_x0, y, right, y + hero_h]
    panel(draw, map_box)
    my = kicker(draw, map_x0 + 14 * S, y + 12 * S, "WHERE IT HAPPENED",
                SKY, size=12)
    draw_map(draw, map_x0 + 12 * S, my, right - map_x0 - 24 * S,
             hero_h - (my - y) - 22 * S)
    draw.text((map_x0 + 12 * S, y + hero_h - 16 * S), LEGEND, font=font(10),
              fill=MUTED)
    y += hero_h + 14 * S

    # Four story cards in a row.
    gap = 10 * S
    card_w = (right - MARGIN - 3 * gap) // 4
    card_h = 148 * S
    for i, (kick, accent, head, deck) in enumerate(CARDS):
        cx = MARGIN + i * (card_w + gap)
        draw_card(draw, [cx, y, cx + card_w, y + card_h], kick, accent,
                  head, deck)
    y += card_h + 18 * S

    # Two-column news sections, two rows.
    col_w = (right - MARGIN - 20 * S) // 2
    col2_x = MARGIN + col_w + 20 * S
    left_end = draw_section(draw, MARGIN, y, col_w, "WAR & DIPLOMACY",
                            ORANGE, WAR)
    right_end = draw_section(draw, col2_x, y, col_w, "MONEY & MARKETS",
                             GOLD, MONEY)
    y = max(left_end, right_end) + 10 * S
    left_end = draw_section(draw, MARGIN, y, col_w, "SCIENCE & PLANET",
                            TEAL, SCIENCE)
    right_end = draw_section(draw, col2_x, y, col_w, "WORLD & SPORT",
                             SKY, WORLD)
    y = max(left_end, right_end) + 8 * S

    # Footer: date check on the left, sources on the right.
    draw.line([MARGIN, y, right, y], fill=PANEL_EDGE, width=2 * S)
    y += 10 * S
    draw.text((MARGIN, y),
              "Date check: Saturday 5 Dec 2026 = World Soil Day + "
              "Intl Volunteer Day", font=font(12), fill=MUTED)
    src = "Sources: Reuters, CNN, AP, BBC"
    src_f = font(12, bold=True)
    draw.text((right - draw.textlength(src, font=src_f), y), src,
              font=src_f, fill=INK)

    return img.resize((1024, 1024), Image.LANCZOS)


if __name__ == "__main__":
    poster().save(os.path.join(HERE, "entry.png"), format="PNG")
