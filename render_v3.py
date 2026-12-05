#!/usr/bin/env python3
"""Render v3 poster for news-image-20261205 (Saturday 5 December 2026).

Design: warm paper front page, illustrated scenes (~40% of canvas),
30 dated stories, labeled world map, prominent date check.
Output: entry.png (1024x1024) next to this file.
"""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

PAPER = (250, 246, 238)
INK = (20, 24, 31)
SUB = (88, 94, 104)
RED = (192, 57, 43)
BLUE = (31, 95, 168)
TEAL = (14, 124, 107)
AMBER = (217, 142, 0)
PURPLE = (108, 62, 150)
CARD = (255, 255, 255)
LINE = (214, 208, 194)

FONT_DIR = os.path.join(HERE, "fonts")
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)


def text_w(draw, s, fnt):
    box = draw.textbbox((0, 0), s, font=fnt)
    return box[2] - box[0]


def draw_text(draw, xy, s, fnt, fill=INK, anchor="la"):
    draw.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def wrap(draw, s, fnt, max_w):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, fnt, max_w, fill=INK, leading=1.18, max_lines=3):
    lines = wrap(draw, s, fnt, max_w)[:max_lines]
    step = int(fnt.size * leading)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += step
    return y


def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def gradient(img, box, top, bottom):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        ImageDraw.Draw(img).line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def scene_hormuz(img, box):
    """Hero scene: jet over the strait, drone boat, sun, sea."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sea_y = y0 + int(h * 0.62)
    gradient(img, (x0, y0, x1, sea_y), (255, 183, 94), (255, 224, 168))
    gradient(img, (x0, sea_y, x1, y1), (23, 96, 140), (10, 54, 88))
    d = ImageDraw.Draw(img)
    sun = (x0 + int(w * 0.78), y0 + int(h * 0.30))
    d.ellipse([sun[0] - 26, sun[1] - 26, sun[0] + 26, sun[1] + 26], fill=(255, 214, 90))
    for cx, cy, cw in ((0.16, 0.16, 90), (0.55, 0.12, 70), (0.88, 0.20, 60)):
        px, py = x0 + int(w * cx), y0 + int(h * cy)
        d.ellipse([px, py, px + cw, py + 16], fill=(255, 240, 214))
        d.ellipse([px + 14, py - 8, px + cw - 18, py + 10], fill=(255, 240, 214))
    # distant shore
    d.polygon([(x0, sea_y), (x0 + int(w * 0.3), sea_y - 14),
               (x0 + int(w * 0.55), sea_y), (x0, sea_y)], fill=(196, 130, 84))
    # waves
    for i in range(14):
        wx = x0 + 14 + i * (w // 13)
        wy = sea_y + 10 + (i % 3) * 12
        d.arc([wx, wy, wx + 34, wy + 12], 0, 180, fill=(140, 205, 235), width=2)
    # jet silhouette (F-16-ish), descending left
    jx, jy = x0 + int(w * 0.34), y0 + int(h * 0.36)
    jet = (52, 66, 88)
    d.polygon([(jx - 78, jy + 4), (jx - 30, jy - 4), (jx + 30, jy - 6),
               (jx + 72, jy - 2), (jx + 78, jy + 2), (jx + 34, jy + 6),
               (jx - 24, jy + 8), (jx - 64, jy + 10)], fill=jet)
    d.polygon([(jx - 2, jy + 4), (jx - 30, jy + 26), (jx - 6, jy + 28),
               (jx + 14, jy + 8)], fill=jet)  # main wing
    d.polygon([(jx - 66, jy + 2), (jx - 84, jy - 16), (jx - 74, jy - 18),
               (jx - 52, jy - 4)], fill=jet)  # tail fin
    d.polygon([(jx - 60, jy + 8), (jx - 78, jy + 20), (jx - 50, jy + 12)],
              fill=jet)  # tailplane
    d.ellipse([jx + 22, jy - 9, jx + 48, jy + 1], fill=(150, 205, 240))  # canopy
    d.line([(jx - 60, jy + 1), (jx + 60, jy - 1)], fill=(120, 140, 165), width=2)
    for i in range(5):  # smoke puffs trailing the jet
        px = jx - 84 - i * 18
        py = jy + 8 + i * 5
        r = 4 + i * 2
        d.ellipse([px - r, py - r, px + r, py + r], fill=(150, 150, 150))
    # parachute with pilot, drifting toward the boat
    cx, cy = x0 + int(w * 0.50), y0 + int(h * 0.44)
    d.pieslice([cx - 20, cy - 14, cx + 20, cy + 12], 180, 360, fill=(220, 60, 50))
    d.line([(cx - 18, cy), (cx, cy + 16)], fill=(40, 40, 40), width=2)
    d.line([(cx + 18, cy), (cx, cy + 16)], fill=(40, 40, 40), width=2)
    d.ellipse([cx - 3, cy + 14, cx + 3, cy + 20], fill=(40, 40, 40))
    d.line([(cx, cy + 20), (cx, cy + 30)], fill=(40, 40, 40), width=3)
    # drone boat with wake
    bx, by = x0 + int(w * 0.62), sea_y + int(h * 0.16)
    d.polygon([(bx - 44, by), (bx + 44, by), (bx + 30, by + 14), (bx - 30, by + 14)],
              fill=(235, 238, 240), outline=(30, 38, 52))
    d.rectangle([bx - 16, by - 14, bx + 12, by], fill=(30, 38, 52))
    d.line([(bx - 44, by + 10), (bx - 110, by + 22)], fill=(200, 230, 245), width=3)
    d.line([(bx - 44, by + 14), (bx - 100, by + 32)], fill=(200, 230, 245), width=2)
    # rescue ring
    rx, ry = bx - 78, by + 6
    d.ellipse([rx - 10, ry - 10, rx + 10, ry + 10], outline=(230, 70, 50), width=5)
    d.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], fill=(250, 246, 238))


def scene_mine(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (238, 210, 164), (208, 162, 112))
    d = ImageDraw.Draw(img)
    d.polygon([(x0, y1), (x0 + int(w * 0.38), y0 + 4), (x0 + int(w * 0.72), y1)],
              fill=(138, 100, 66))
    d.polygon([(x0 + int(w * 0.55), y1), (x0 + int(w * 0.78), y0 + 14), (x1, y1)],
              fill=(156, 116, 76))
    mx = x0 + int(w * 0.38)
    d.pieslice([mx - 20, y1 - 38, mx + 20, y1 - 2], 180, 360, fill=(36, 26, 18))
    d.rectangle([mx - 20, y1 - 20, mx + 20, y1 - 2], fill=(36, 26, 18))
    d.line([(mx - 8, y1 - 2), (mx - 26, y1 + 2)], fill=(90, 64, 40), width=3)
    d.line([(mx + 8, y1 - 2), (mx + 26, y1 + 2)], fill=(90, 64, 40), width=3)
    # headframe tower
    tx = x0 + int(w * 0.80)
    d.line([(tx - 16, y1 - 2), (tx, y0 + 10)], fill=(70, 48, 30), width=4)
    d.line([(tx + 16, y1 - 2), (tx, y0 + 10)], fill=(70, 48, 30), width=4)
    d.line([(tx - 10, y1 - 22), (tx + 10, y1 - 22)], fill=(70, 48, 30), width=3)
    d.ellipse([tx - 6, y0 + 6, tx + 6, y0 + 18], outline=(70, 48, 30), width=3)
    for dx in (-52, -40, 40, 52):
        d.ellipse([mx + dx - 5, y1 - 14, mx + dx + 5, y1 - 4], fill=(184, 115, 51))


def scene_missile(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (16, 24, 48), (38, 58, 96))
    d = ImageDraw.Draw(img)
    for i in range(18):
        sx = x0 + (i * 37) % max(1, w)
        sy = y0 + (i * 23) % max(1, h - 24)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 230, 250))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(10, 14, 26))
    for i in range(5):
        bx = x0 + 12 + i * (w // 5)
        d.rectangle([bx, y1 - 30 - (i % 3) * 6, bx + 16, y1 - 14], fill=(24, 32, 54))
        d.rectangle([bx + 4, y1 - 24 - (i % 3) * 6, bx + 8, y1 - 20 - (i % 3) * 6],
                    fill=(255, 205, 110))
    pts = []
    for t in range(0, 101, 5):
        px = x0 + int(w * 0.12) + int(w * 0.62 * t / 100)
        py = y1 - 20 - int(h * 0.66 * math.sin(math.pi * t / 130))
        pts.append((px, py))
    d.line(pts, fill=(255, 170, 80), width=3)
    ix, iy = pts[-1]
    for ang in range(0, 360, 45):
        ex = ix + int(16 * math.cos(math.radians(ang)))
        ey = iy + int(16 * math.sin(math.radians(ang)))
        d.line([(ix, iy), (ex, ey)], fill=(255, 220, 120), width=3)
    d.ellipse([ix - 6, iy - 6, ix + 6, iy + 6], fill=(255, 240, 190))


def scene_ballot(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (214, 236, 250), (170, 208, 238))
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y1 - 12, x1, y1], fill=(120, 160, 120))
    bx = x0 + w // 2
    d.rectangle([bx - 34, y1 - 52, bx + 34, y1 - 12], fill=(180, 90, 40), outline=(90, 45, 20))
    d.rectangle([bx - 38, y1 - 58, bx + 38, y1 - 50], fill=(120, 60, 28))
    d.rectangle([bx - 10, y1 - 56, bx + 10, y1 - 52], fill=(40, 26, 18))
    for i, c in enumerate([(220, 60, 50), (60, 120, 220), (60, 180, 90), (240, 190, 60)]):
        mx = bx - 24 + i * 14
        d.ellipse([mx, y1 - 72, mx + 10, y1 - 62], fill=c, outline=(255, 255, 255))
    for i in range(3):
        px = x0 + 18 + i * 22
        d.ellipse([px, y1 - 44, px + 10, y1 - 34], fill=(60, 50, 44))
        d.rectangle([px + 1, y1 - 34, px + 9, y1 - 14], fill=(70, 90, 140))
    d.line([(bx + 16, y1 - 66), (bx + 34, y1 - 84)], fill=(60, 50, 44), width=4)
    d.ellipse([bx + 30, y1 - 92, bx + 42, y1 - 80], fill=(240, 190, 60), outline=(255, 255, 255))


def scene_court(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (240, 233, 218), (216, 200, 170))
    d = ImageDraw.Draw(img)
    d.polygon([(x0 + 4, y0 + 20), (x0 + w // 2, y0 + 3), (x1 - 4, y0 + 20)],
              fill=(146, 124, 92))
    d.rectangle([x0 + 4, y0 + 20, x1 - 4, y0 + 26], fill=(120, 100, 72))
    for i in range(5):
        cx = x0 + 14 + i * ((w - 40) // 4)
        d.rectangle([cx, y0 + 26, cx + 9, y1 - 18], fill=(252, 248, 240),
                    outline=(160, 140, 110))
    d.rectangle([x0 + 4, y1 - 18, x1 - 4, y1 - 10], fill=(146, 124, 92))
    # big gavel, front right
    gx, gy = x0 + int(w * 0.72), y1 - 26
    d.line([(gx - 30, gy + 14), (gx + 6, gy - 14)], fill=(104, 68, 34), width=7)
    d.polygon([(gx - 2, gy - 26), (gx + 22, gy - 18), (gx + 18, gy - 4),
               (gx - 6, gy - 12)], fill=(146, 96, 48), outline=(90, 58, 28))
    d.ellipse([gx - 46, gy + 10, gx - 18, gy + 18], fill=(90, 58, 28))


def scene_flood(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (190, 205, 220), (150, 175, 200))
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y1 - int(h * 0.42), x1, y1], fill=(40, 100, 150))
    for i in range(6):
        wx = x0 + 8 + i * (w // 6)
        wy = y1 - int(h * 0.36) + (i % 2) * 6
        d.arc([wx, wy, wx + 30, wy + 12], 0, 180, fill=(170, 215, 245), width=2)
    for i in range(3):  # tents above waterline
        tx = x0 + 16 + i * (w // 3)
        d.polygon([(tx, y1 - int(h * 0.42)), (tx + 14, y1 - int(h * 0.42) - 16),
                   (tx + 28, y1 - int(h * 0.42))], fill=(225, 225, 218),
                  outline=(120, 120, 115))
    for i in range(10):  # rain
        rx = x0 + (i * 29) % max(1, w)
        ry = y0 + (i * 13) % max(1, h // 2)
        d.line([(rx, ry), (rx - 4, ry + 10)], fill=(110, 150, 190), width=2)


def scene_chess(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (240, 238, 230), (222, 218, 205))
    d = ImageDraw.Draw(img)
    sq = w // 6
    for r in range(3):
        for c in range(6):
            if (r + c) % 2 == 0:
                d.rectangle([x0 + c * sq, y1 - (r + 1) * (h // 3),
                             x0 + (c + 1) * sq, y1 - r * (h // 3)], fill=(90, 90, 90))
    kx, ky = x0 + w // 2, y1 - 8
    d.polygon([(kx - 16, ky), (kx - 16, ky - 26), (kx - 6, ky - 38), (kx + 8, ky - 40),
               (kx + 14, ky - 30), (kx + 6, ky - 24), (kx + 14, ky - 14),
               (kx + 16, ky)], fill=(30, 30, 30))
    d.ellipse([kx + 2, ky - 34, kx + 7, ky - 29], fill=(240, 238, 230))
    d.rectangle([kx - 18, ky - 4, kx + 18, ky], fill=(30, 30, 30))


def scene_volcano(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (250, 224, 190), (240, 196, 150))
    d = ImageDraw.Draw(img)
    d.polygon([(x0 + 6, y1), (x0 + w // 2 - 12, y0 + 16), (x0 + w // 2 + 12, y0 + 16),
               (x1 - 6, y1)], fill=(110, 96, 88))
    d.polygon([(x0 + w // 2 - 12, y0 + 16), (x0 + w // 2 + 12, y0 + 16),
               (x0 + w // 2 + 6, y0 + 30), (x0 + w // 2 - 4, y0 + 26)], fill=(220, 70, 40))
    d.line([(x0 + w // 2 - 4, y0 + 28), (x0 + w // 2 - 18, y1 - 8)], fill=(230, 90, 40), width=4)
    d.line([(x0 + w // 2 + 4, y0 + 28), (x0 + w // 2 + 20, y1 - 12)], fill=(240, 120, 50), width=3)
    for i in range(4):
        sx = x0 + w // 2 - 8 + i * 7
        sy = y0 + 10 - i * 1
        d.ellipse([sx - 5, sy - 4, sx + 5, sy + 4], fill=(170, 160, 150))


def scene_bitcoin(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (26, 30, 44), (40, 46, 64))
    d = ImageDraw.Draw(img)
    pts = []
    vals = [0.25, 0.38, 0.34, 0.52, 0.48, 0.66, 0.60, 0.78]
    for i, v in enumerate(vals):
        pts.append((x0 + 10 + i * (w - 20) // 7, y1 - 10 - int(v * (h - 24))))
    d.line(pts, fill=(240, 160, 40), width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 200, 90))
    cx, cy = x0 + int(w * 0.80), y0 + int(h * 0.30)
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(240, 160, 40))
    draw_text(d, (cx, cy), "B", font(19, bold=True), fill=(255, 255, 255), anchor="mm")
    d.line([(pts[-2][0], pts[-2][1]), (pts[-1][0], pts[-1][1] + 8)], fill=(230, 70, 50), width=3)


STRIP = [
    (scene_flood, "Gaza camps flooded"),
    (scene_chess, "Chess: Sindarov leads"),
    (scene_volcano, "Sarov blast kills 5"),
    (scene_bitcoin, "Bitcoin under $50k"),
]


def scene_strip(img, d):
    top = 636
    sw, gap = 236, 8
    for i, (scene, cap) in enumerate(STRIP):
        x = 28 + i * (sw + gap)
        scene(img, (x, top, x + sw, top + 56))
        d.rectangle([x, top, x + sw, top + 56], outline=INK, width=1)
        d.rectangle([x, top + 56, x + sw, top + 72], fill=INK)
        draw_text(d, (x + sw // 2, top + 64), cap, font(12, bold=True),
                  fill=(255, 255, 255), anchor="mm")


CONTINENTS = [
    ("N. AMERICA", [(0.03, 0.28), (0.06, 0.16), (0.14, 0.10), (0.24, 0.10),
                    (0.30, 0.16), (0.28, 0.26), (0.24, 0.34), (0.19, 0.40),
                    (0.14, 0.36), (0.09, 0.38), (0.05, 0.34)]),
    ("S. AMERICA", [(0.22, 0.48), (0.28, 0.44), (0.33, 0.50), (0.32, 0.62),
                    (0.28, 0.78), (0.25, 0.80), (0.24, 0.62), (0.21, 0.54)]),
    ("EUROPE", [(0.43, 0.20), (0.47, 0.12), (0.53, 0.12), (0.55, 0.20),
                (0.52, 0.27), (0.47, 0.28), (0.44, 0.26)]),
    ("AFRICA", [(0.45, 0.36), (0.51, 0.33), (0.57, 0.36), (0.59, 0.46),
                (0.56, 0.60), (0.52, 0.68), (0.49, 0.56), (0.46, 0.46)]),
    ("ASIA", [(0.55, 0.14), (0.66, 0.08), (0.80, 0.08), (0.90, 0.14),
              (0.88, 0.24), (0.82, 0.30), (0.76, 0.28), (0.72, 0.38),
              (0.66, 0.34), (0.60, 0.30), (0.56, 0.22)]),
    ("OCEANIA", [(0.79, 0.58), (0.86, 0.54), (0.92, 0.56), (0.91, 0.66),
                 (0.84, 0.70), (0.79, 0.65)]),
]

PINS = [  # (fx, fy, label)
    (0.60, 0.36, "1 Hormuz"),
    (0.67, 0.29, "2 Reko Diq"),
    (0.57, 0.42, "3 Riyadh"),
    (0.44, 0.43, "4 Gambia"),
    (0.18, 0.31, "5 Texas"),
    (0.51, 0.20, "6 Kyiv"),
]

CONT_LABELS = [  # (fx, fy, text)
    (0.16, 0.24, "N. AMERICA"),
    (0.27, 0.60, "S. AMERICA"),
    (0.45, 0.15, "EUROPE"),
    (0.52, 0.58, "AFRICA"),
    (0.74, 0.18, "ASIA"),
    (0.85, 0.62, "OCEANIA"),
]


def draw_map(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(img, box, (198, 224, 244), (168, 202, 234))
    d = ImageDraw.Draw(img)
    for i in range(1, 6):  # graticule
        gx = x0 + int(w * i / 6)
        gy = y0 + int(h * i / 6)
        d.line([(gx, y0), (gx, y1)], fill=(176, 208, 236), width=1)
        d.line([(x0, gy), (x1, gy)], fill=(176, 208, 236), width=1)
    land = (110, 156, 110)
    for _name, pts in CONTINENTS:
        poly = [(x0 + int(fx * w), y0 + int(fy * h)) for fx, fy in pts]
        d.polygon(poly, fill=land, outline=(80, 120, 84))
    flab = font(10, bold=True)
    for fx, fy, txt in CONT_LABELS:
        draw_text(d, (x0 + int(fx * w), y0 + int(fy * h)), txt, flab,
                  fill=(40, 80, 44), anchor="mm")
    fpin = font(13, bold=True)
    for fx, fy, _label in PINS:
        px, py = x0 + int(fx * w), y0 + int(fy * h)
        num = _label.split()[0]
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(220, 60, 50),
                  outline=(255, 255, 255), width=2)
        draw_text(d, (px, py), num, fpin, fill=(255, 255, 255), anchor="mm")


CARDS = [
    ("HOSTAGES — PAKISTAN", RED, scene_mine,
     "Militants seize hostages at Reko Diq copper mine",
     "Foreigners among captives."),
    ("MISSILE — RIYADH", RED, scene_missile,
     "Coalition says Houthi missile toward Riyadh downed",
     "Intercepted early Saturday."),
    ("ELECTION — THE GAMBIA", BLUE, scene_ballot,
     "Gambia votes by marble; Barrow seeks third term",
     "1.14m voters, 7 candidates."),
    ("COURTS — TEXAS", AMBER, scene_court,
     "Fort Hood firing squad set today; top court clears way",
     "First such execution since 1961."),
]

SECTIONS = [
    ("WAR & DIPLOMACY", RED, [
        ("Kyiv mourns drone-wave dead; embassies damaged",
         "German mission hit; Berlin summons Russian envoy."),
        ("Winter rains flood Gaza displacement camps", None),
        ("Grenade wounds soldiers amid Beirut protests", None),
        ("Tehran signals dialogue; Vance outreach", None),
        ("Kim Jong Un ends state visit to China", None),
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
    ("WORLD & SPORT", BLUE, [
        ("Indonesia Papua unrest toll rises to 62", None),
        ("Ex-adviser Bolton jailed six months", None),
        ("UN seeks $2.8bn for Horn hunger crisis", None),
        ("ADB: $350m for Bangladesh education", None),
        ("World chess: Sindarov holds lead after draw", None),
    ]),
]

AROUND = [
    "Cuba protests jet flight over Havana airspace",
    "Japan PM pledges defense boost",
    "Pope calls for Gaza ceasefire",
    "Oil steadies near $78 after Hormuz scare",
    "F1: Norris on pole in Abu Dhabi",
]


def masthead(img, d):
    draw_text(d, (28, 26), "THE WORLD IN ONE DAY", font(26, bold=True), fill=RED)
    draw_text(d, (996, 28), "SATURDAY EDITION", font(20, bold=True), fill=SUB, anchor="ra")
    draw_text(d, (28, 58), "Saturday 5 December 2026", font(62, bold=True))
    d.rectangle([28, 134, 996, 140], fill=AMBER)
    draw_text(d, (28, 148), "30 dated stories · 6 continents · one front page",
              font(19), fill=SUB)
    draw_text(d, (996, 148), "Reuters · AP · CNN · BBC", font(19), fill=SUB, anchor="ra")


def hero_band(img, d):
    top = 172
    scene_hormuz(img, (28, top, 648, top + 150))
    d.rectangle([28, top, 648, top + 150], outline=INK, width=2)
    y = top + 158
    draw_text(d, (28, y), "TOP STORY — STRAIT OF HORMUZ", font(17, bold=True), fill=RED)
    y = draw_wrapped(d, 28, y + 22, "US F-16 down near Hormuz; pilot rescued by drone boat",
                     font(31, bold=True), 620, leading=1.1, max_lines=2)
    draw_wrapped(d, 28, y + 2,
                 "Trump: pilot in great shape. Pentagon suspects a missile hit.",
                 font(16), 620, fill=SUB, max_lines=1)
    # map panel
    mx0, my0, mx1 = 664, top, 996
    rounded(d, [mx0, my0, mx1, my0 + 268], 10, fill=CARD, outline=LINE, width=2)
    draw_text(d, (mx0 + 14, my0 + 10), "WHERE IT HAPPENED", font(18, bold=True), fill=BLUE)
    draw_map(img, (mx0 + 12, my0 + 38, mx1 - 12, my0 + 176))
    d.rectangle([mx0 + 12, my0 + 38, mx1 - 12, my0 + 176], outline=LINE, width=1)
    ly = my0 + 184
    for i in range(0, 6, 3):
        row = "   ".join(p[2] for p in PINS[i:i + 3])
        draw_text(d, (mx0 + 14, ly), row, font(15, bold=True))
        ly += 23
    draw_text(d, (mx0 + 14, ly + 2), "6 continents · all dated 5 Dec 2026",
              font(14), fill=SUB)


def cards_row(img, d):
    top = 448
    cw, gap = 236, 8
    for i, (kick, color, scene, head, sub) in enumerate(CARDS):
        x = 28 + i * (cw + gap)
        rounded(d, [x, top, x + cw, top + 180], 10, fill=CARD, outline=LINE, width=2)
        d.rectangle([x, top, x + cw, top + 8], fill=color)
        scene(img, (x + 8, top + 13, x + cw - 8, top + 80))
        d.rectangle([x + 8, top + 13, x + cw - 8, top + 80], outline=LINE, width=1)
        draw_text(d, (x + 12, top + 85), kick, font(13, bold=True), fill=color)
        y = draw_wrapped(d, x + 12, top + 103, head, font(18, bold=True), cw - 24,
                         leading=1.1, max_lines=3)
        draw_wrapped(d, x + 12, y + 1, sub, font(12), cw - 24, fill=SUB, max_lines=1)


def section_icon(d, kind, x, y, color):
    if kind == 0:  # war: star burst
        cx, cy = x + 9, y + 10
        for ang in range(0, 360, 60):
            ex = cx + int(9 * math.cos(math.radians(ang)))
            ey = cy + int(9 * math.sin(math.radians(ang)))
            d.line([(cx, cy), (ex, ey)], fill=color, width=3)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=color)
    elif kind == 1:  # money: coin
        d.ellipse([x, y + 1, x + 18, y + 19], fill=color)
        draw_text(d, (x + 9, y + 10), "$", font(13, bold=True),
                  fill=(255, 255, 255), anchor="mm")
    elif kind == 2:  # science: leaf
        d.pieslice([x - 2, y - 2, x + 20, y + 20], 300, 140, fill=color)
        d.line([(x + 3, y + 17), (x + 16, y + 4)], fill=(255, 255, 255), width=2)
    else:  # sport: trophy
        d.polygon([(x + 3, y + 2), (x + 15, y + 2), (x + 13, y + 11), (x + 5, y + 11)],
                  fill=color)
        d.rectangle([x + 8, y + 11, x + 10, y + 15], fill=color)
        d.rectangle([x + 4, y + 15, x + 14, y + 18], fill=color)


def sections(img, d):
    top = 712
    col_w = 472
    for idx, (name, color, items) in enumerate(SECTIONS):
        cx = 28 if idx % 2 == 0 else 524
        cy = top if idx < 2 else top + 102
        section_icon(d, idx, cx, cy, color)
        draw_text(d, (cx + 24, cy), name, font(17, bold=True), fill=color)
        d.rectangle([cx, cy + 22, cx + col_w, cy + 25], fill=color)
        y = cy + 28
        for head, _sub in items:
            d.ellipse([cx, y + 4, cx + 8, y + 12], fill=color)
            y = draw_wrapped(d, cx + 16, y, head, font(14, bold=True), col_w - 16,
                             leading=1.0, max_lines=1)


def footer(img, d):
    top = 922
    rounded(d, [28, top, 996, top + 44], 8, fill=(255, 252, 244), outline=AMBER, width=2)
    draw_text(d, (42, top + 4), "AROUND THE WORLD", font(14, bold=True), fill=AMBER)
    ticker = "  ·  ".join(AROUND)
    draw_wrapped(d, 42, top + 21, ticker, font(13), 940, max_lines=2)
    by = top + 50
    d.rectangle([28, by, 996, by + 40], fill=INK)
    draw_text(d, (42, by + 9),
              "DATE CHECK: Saturday 5 Dec 2026 = World Soil Day + Intl Volunteer Day",
              font(16, bold=True), fill=(255, 214, 90))
    draw_text(d, (996 - 14, by + 11), "Stories dated 5 Dec 2026",
              font(13), fill=(200, 205, 215), anchor="ra")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    masthead(img, d)
    hero_band(img, d)
    cards_row(img, d)
    scene_strip(img, d)
    sections(img, d)
    footer(img, d)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
