"""Renderer for news-image-20261205: 'The World in One Day' front page, 1024x1024.

Design v2 (grinding round, council diagnosis applied):
- full-canvas fill (dead space ~5% instead of ~25%)
- recognizable world-map silhouettes with story pins
- three-tier type hierarchy, larger body text
- 30 dated stories, prominent date-check strip
"""
import os

W = H = 1024
BG = (8, 12, 26)
PANEL = (17, 26, 48)
PANEL2 = (20, 31, 56)
INK = (240, 242, 245)
MUT = (168, 178, 196)
GOLD = (232, 185, 58)
ORANGE = (240, 106, 42)
BLUE = (62, 166, 224)
TEAL = (46, 196, 166)
RED = (224, 74, 58)
LAND = (58, 86, 128)
LAND_HI = (76, 110, 160)

HERO = {
    "kicker": "TOP STORY — STRAIT OF HORMUZ",
    "head": "US F-16 down near Hormuz; pilot rescued by drone boat",
    "sub": "Trump: pilot in great shape. Pentagon suspects a missile hit; cause unconfirmed.",
}

CARDS = [
    ("HOSTAGES — PAKISTAN", ORANGE,
     "Militants seize hostages at Reko Diq copper mine",
     "Foreigners among captives; rescue under way."),
    ("MISSILE — RIYADH", RED,
     "Coalition says Houthi missile toward Riyadh downed",
     "Intercepted early Saturday, coalition says."),
    ("ELECTION — THE GAMBIA", BLUE,
     "Gambia votes by marble; Barrow seeks third term",
     "1.14m voters, 7 candidates, no runoff."),
    ("COURTS — TEXAS", GOLD,
     "Fort Hood firing squad set today; top court clears way",
     "First military execution since 1961; 1pm CT."),
]

SECTIONS = [
    ("WAR & DIPLOMACY", ORANGE, [
        ("Kyiv mourns drone-wave dead; embassies damaged",
         "German mission hit; Berlin summons Russian envoy."),
        ("Winter rains flood Gaza displacement camps", None),
        ("Grenade wounds soldiers amid Beirut protests", None),
        ("Tehran signals dialogue; Vance outreach", None),
        ("Kim Jong Un ends state visit to China", None),
    ]),
    ("MONEY & MARKETS", GOLD, [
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
    ("WORLD & SPORT", BLUE, [
        ("Indonesia Papua unrest toll rises to 62", None),
        ("Ex-adviser Bolton jailed six months", None),
        ("UN seeks $2.8bn for Horn hunger crisis", None),
        ("ADB: $350m for Bangladesh education", None),
        ("World chess: Sindarov holds lead after draw", None),
    ]),
]

TICKER = [
    "Cuba protests jet flight over Havana airspace",
    "Japan PM pledges defense boost",
    "Pope calls for Gaza ceasefire",
    "Oil steadies near $78 after Hormuz scare",
    "F1: Norris on pole in Abu Dhabi",
]

# Simplified continent outlines in (lon, lat), equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-130, 70), (-115, 69), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-72, 55), (-65, 50), (-60, 46), (-68, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 15),
     (-86, 12), (-83, 9), (-79, 9), (-82, 14), (-87, 16), (-92, 15),
     (-97, 16), (-102, 18), (-105, 20), (-108, 23), (-110, 24), (-113, 29),
     (-117, 33), (-122, 37), (-124, 42), (-124, 47), (-128, 51),
     (-133, 56), (-140, 60), (-152, 60), (-162, 61), (-168, 66)],
    # South America
    [(-79, 9), (-75, 11), (-71, 12), (-64, 10), (-59, 8), (-52, 5),
     (-50, 0), (-44, -3), (-38, -5), (-35, -8), (-39, -13), (-40, -21),
     (-48, -26), (-52, -33), (-57, -38), (-62, -41), (-65, -45),
     (-67, -50), (-68, -54), (-71, -54), (-73, -50), (-74, -44),
     (-73, -37), (-71, -30), (-70, -22), (-70, -18), (-75, -15),
     (-77, -12), (-79, -8), (-81, -4), (-80, 1), (-77, 4), (-79, 9)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5),
     (42, -2), (40, -10), (38, -18), (36, -22), (33, -26), (29, -31),
     (25, -34), (19, -35), (17, -32), (14, -22), (13, -17), (12, -10),
     (13, -2), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 15),
     (-17, 21), (-16, 27), (-13, 28), (-9, 31), (-6, 35)],
    # Eurasia (Europe + Asia)
    [(-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 49), (3, 51), (7, 54),
     (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60),
     (28, 62), (23, 64), (21, 65), (18, 69), (25, 71), (35, 67), (45, 68),
     (55, 68), (65, 69), (75, 72), (85, 73), (95, 76), (105, 77),
     (115, 73), (125, 72), (135, 72), (145, 72), (155, 70), (165, 69),
     (175, 66), (180, 65), (178, 62), (170, 60), (162, 58), (158, 52),
     (156, 50), (150, 45), (142, 42), (140, 36), (135, 34), (129, 33),
     (122, 31), (120, 26), (114, 22), (108, 18), (106, 9), (103, 2),
     (100, 6), (98, 10), (97, 16), (93, 20), (90, 22), (88, 21),
     (85, 19), (80, 13), (77, 8), (74, 13), (72, 19), (69, 22), (66, 25),
     (61, 25), (57, 26), (56, 27), (52, 25), (50, 26), (48, 29), (50, 27),
     (52, 25), (55, 24), (58, 23), (59, 22), (55, 17), (52, 15), (48, 14),
     (44, 12), (43, 13), (41, 15), (39, 20), (36, 24), (35, 28), (36, 30),
     (33, 31), (32, 31), (36, 33), (36, 36), (33, 36), (30, 36), (27, 37),
     (23, 36), (22, 38), (19, 40), (15, 38), (16, 40), (12, 42), (10, 44),
     (7, 44), (3, 43), (0, 39), (-2, 37), (-5, 36), (-9, 37), (-9, 43)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (133, -32), (136, -35), (139, -37), (144, -38), (147, -39), (150, -37),
     (153, -30), (153, -26), (150, -22), (146, -19), (143, -15), (142, -11),
     (141, -13), (136, -15), (135, -12), (132, -11), (129, -14), (126, -14),
     (122, -17), (118, -20), (114, -21), (113, -22)],
]

PINS = [  # (lon, lat, label)
    (56, 26, "0 Hormuz"),
    (66, 29, "1 Reko Diq"),
    (47, 24, "2 Riyadh"),
    (-15, 13, "3 Gambia"),
    (-99, 31, "4 Texas"),
    (30, 50, "5 Kyiv"),
]


def _font(name, size):
    from PIL import ImageFont
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "fonts", name)
    return ImageFont.truetype(path, size)


def _wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _text(draw, xy, text, font, fill, max_w=None, leading=1.12, anchor=None):
    x, y = xy
    lines = _wrap(draw, text, font, max_w) if max_w else [text]
    asc, desc = font.getmetrics()
    lh = (asc + desc) * leading
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill, anchor=anchor)
        y += lh
    return y


def _round(draw, box, fill, outline=None, radius=14, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill,
                           outline=outline, width=width)


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    lon0, lon1, lat0, lat1 = -170, 190, 78, -58

    def proj(lon, lat):
        px = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
        py = y0 + (lat0 - lat) / (lat0 - lat1) * (y1 - y0)
        return (px, py)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_HI)
    f_pin = _font("DejaVuSans-Bold.ttf", 13)
    for i, (lon, lat, _lbl) in enumerate(PINS):
        cx, cy = proj(lon, lat)
        r = 11
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD,
                     outline=(10, 15, 30), width=2)
        draw.text((cx, cy - 1), str(i), font=f_pin, fill=(10, 15, 30),
                  anchor="mm")


def render(out_path):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    M = 28  # margin
    CW = W - 2 * M

    fb = "DejaVuSans-Bold.ttf"
    fr = "DejaVuSans.ttf"

    # --- Masthead ---
    y = 24
    d.text((M, y), "THE WORLD IN ONE DAY", font=_font(fb, 21), fill=GOLD)
    d.text((W - M, y + 2), "SATURDAY EDITION", font=_font(fb, 16),
           fill=MUT, anchor="ra")
    y += 30
    d.text((M, y), "Saturday 5 December 2026", font=_font(fb, 50), fill=INK)
    y += 64
    d.rectangle([M, y, W - M, y + 4], fill=GOLD)
    y += 12
    d.text((M, y), "30 dated stories · 6 continents · one front page",
           font=_font(fr, 19), fill=MUT)
    d.text((W - M, y), "Reuters · AP · CNN · BBC", font=_font(fr, 17),
           fill=MUT, anchor="ra")
    y += 36

    # --- Hero + map row ---
    hero_w = 628
    hero_box = [M, y, M + hero_w, y + 180]
    _round(d, hero_box, PANEL2, outline=(38, 52, 84))
    d.text((M + 20, y + 13), HERO["kicker"], font=_font(fb, 17), fill=ORANGE)
    hy = _text(d, (M + 20, y + 39), HERO["head"], _font(fb, 34), INK,
               max_w=hero_w - 40, leading=1.07)
    _text(d, (M + 20, hy + 5), HERO["sub"], _font(fr, 18), MUT,
          max_w=hero_w - 40, leading=1.13)

    map_box = [M + hero_w + 16, y, W - M, y + 180]
    _round(d, map_box, PANEL2, outline=(38, 52, 84))
    d.text((map_box[0] + 16, y + 12), "WHERE IT HAPPENED",
           font=_font(fb, 17), fill=BLUE)
    draw_map(d, [map_box[0] + 10, y + 38, map_box[2] - 10, y + 128])
    leg1 = "  ".join(lbl for _lo, _la, lbl in PINS[:3])
    leg2 = "  ".join(lbl for _lo, _la, lbl in PINS[3:])
    d.text((map_box[0] + 16, y + 134), leg1, font=_font(fr, 12), fill=MUT)
    d.text((map_box[0] + 16, y + 152), leg2, font=_font(fr, 12), fill=MUT)
    y += 180 + 12

    # --- 4 story cards ---
    gap = 12
    card_w = (CW - 3 * gap) // 4
    card_h = 168
    for i, (kick, col, head, sub) in enumerate(CARDS):
        cx = M + i * (card_w + gap)
        _round(d, [cx, y, cx + card_w, y + card_h], PANEL,
               outline=(38, 52, 84))
        d.rectangle([cx, y, cx + card_w, y + 6], fill=col)
        d.text((cx + 12, y + 13), kick, font=_font(fb, 13), fill=col)
        hy = _text(d, (cx + 12, y + 35), head, _font(fb, 19), INK,
                   max_w=card_w - 24, leading=1.08)
        _text(d, (cx + 12, hy + 3), sub, _font(fr, 13), MUT,
              max_w=card_w - 24, leading=1.12)
    y += card_h + 14

    # --- 4 sections, 2 columns ---
    col_w = (CW - 24) // 2
    f_sec = _font(fb, 19)
    f_bul = _font(fb, 16)
    f_sub = _font(fr, 12)
    sec_tops = [y, y]
    positions = [(0, 0), (1, 0), (0, 1), (1, 1)]  # (col, row)
    for (title, col, items), (c, _r) in zip(SECTIONS, positions):
        sx = M + c * (col_w + 24)
        sy = sec_tops[c]
        d.text((sx, sy), title, font=f_sec, fill=col)
        sy += 26
        d.rectangle([sx, sy, sx + col_w, sy + 2], fill=col)
        sy += 9
        for head, sub in items:
            d.ellipse([sx, sy + 6, sx + 9, sy + 15], fill=col)
            sy = _text(d, (sx + 18, sy), head, f_bul, INK,
                       max_w=col_w - 18, leading=1.14)
            if sub:
                sy = _text(d, (sx + 18, sy), sub, f_sub, MUT,
                           max_w=col_w - 18, leading=1.12)
            sy += 3
        sec_tops[c] = sy + 6
    y = max(sec_tops) + 2

    # --- Ticker strip ---
    _round(d, [M, y, W - M, y + 52], PANEL2, outline=(38, 52, 84))
    d.rectangle([M, y, M + 6, y + 52], fill=GOLD)
    d.text((M + 18, y + 6), "AROUND THE WORLD", font=_font(fb, 14), fill=GOLD)
    tick = "  ·  ".join(TICKER)
    _text(d, (M + 18, y + 24), tick, _font(fr, 14), INK, max_w=CW - 36,
          leading=1.1)
    y += 52 + 10

    # --- Date-check strip ---
    _round(d, [M, y, W - M, y + 42], (24, 20, 8), outline=GOLD, width=2)
    d.text((M + 18, y + 11),
           "DATE CHECK: Saturday 5 Dec 2026 = World Soil Day + Intl Volunteer Day",
           font=_font(fb, 15), fill=GOLD)
    d.text((W - M - 18, y + 12), "Stories dated 5 Dec 2026",
           font=_font(fr, 14), fill=MUT, anchor="ra")

    img.save(out_path, "PNG", optimize=True)
    return out_path
