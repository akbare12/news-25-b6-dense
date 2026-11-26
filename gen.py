#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261125 (trial b6, dense).
Deterministic: no random, no time, fixed layout. Writes entry.png next
to this file. Run: python3 gen.py
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (245, 240, 230)
INK = (24, 28, 38)
NAVY = (26, 42, 74)
RED = (192, 0, 32)
DARKRED = (140, 10, 26)
GRAY = (110, 108, 100)
LGRAY = (216, 210, 196)
WHITE = (255, 253, 246)
GREEN = (22, 120, 70)
ORANGE = (204, 102, 0)
GOLD = (176, 132, 0)

FD = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FD, "DejaVuSerif.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANS_B = os.path.join(FD, "DejaVuSans-Bold.ttf")
SANS_O = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
SANS_BO = "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


CLIPPED = []


def wrap(draw, text, font, max_w):
    """Greedy wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, font, max_w, max_lines, tag):
    """Wrap to max_lines; record a clip if it does not fit."""
    lines = wrap(draw, text, font, max_w)
    if len(lines) > max_lines:
        CLIPPED.append((tag, text, len(lines), max_lines))
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textlength(last + "\u2026", font=font) > max_w:
            last = last[:-1]
        lines[-1] = last + "\u2026"
    return lines


def text_block(draw, x, y, lines, font, fill, leading):
    for i, ln in enumerate(lines):
        draw.text((x, y + i * leading), ln, font=font, fill=fill)
    return y + len(lines) * leading


def pill(draw, x, y, w, h, fill, outline=None):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2,
                           fill=fill, outline=outline, width=1)


def cert_chip(draw, x, y, cert, size=15):
    """Certainty letter chip: C green, R navy, CL red."""
    col = {"C": GREEN, "R": NAVY, "CL": RED}.get(cert, NAVY)
    w = 16 if cert == "CL" else 15
    draw.rectangle([x, y, x + w, y + size], fill=col)
    f = F(SANS_B, 10)
    tw = draw.textlength(cert, font=f)
    draw.text((x + (w - tw) / 2, y + 2), cert, font=f, fill=WHITE)
    return w


def num_badge(draw, x, y, label, font_size=13, fill=(24, 28, 38)):
    """Big-number badge inside a scene, bottom-left."""
    f = F(SANS_B, font_size)
    tw = draw.textlength(label, font=f)
    w = int(tw) + 12
    h = font_size + 10
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=fill)
    draw.text((x + 6, y + 4), label, font=f, fill=WHITE)
    return w, h

# ---------------- scenes ----------------
# Each scene draws into box (x, y, w, h) and returns nothing.
# Palette is flat vector style, no photos.


def sc_port(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 90, 130))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(32, 64, 96))
    d.ellipse([x + w - 26, y + 8, x + w - 6, y + 28], fill=(245, 210, 90))
    cols = [(200, 60, 50), (40, 140, 90), (230, 170, 40), (70, 110, 180)]
    cw, ch = w // 7, h * 0.30
    for i, c in enumerate(cols * 2):
        cx = x + 6 + i * (cw + 3)
        if cx + cw > x + w - 4:
            break
        d.rectangle([cx, y + h * 0.62 - ch, cx + cw, y + h * 0.62], fill=c)
    d.line([x + 10, y + 12, x + 46, y + 12], fill=(240, 240, 235), width=3)
    d.line([x + 28, y + 12, x + 28, y + h * 0.62], fill=(240, 240, 235), width=3)
    d.line([x + 28, y + 12, x + 52, y + h * 0.62], fill=(240, 240, 235), width=2)


def sc_chart_down(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 246, 236))
    for gy in (0.25, 0.5, 0.75):
        yy = y + h * gy
        d.line([x + 4, yy, x + w - 4, yy], fill=(225, 218, 200), width=1)
    pts = [(x + 6, y + h * 0.30), (x + w * 0.30, y + h * 0.38),
           (x + w * 0.52, y + h * 0.30), (x + w * 0.72, y + h * 0.58),
           (x + w - 8, y + h * 0.82)]
    d.line(pts, fill=RED, width=4)
    d.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4],
              fill=RED)
    d.rectangle([x + 6, y + 6, x + 34, y + 26], fill=(26, 42, 74))
    d.text((x + 10, y + 9), "KOSPI", font=F(SANS_B, 11), fill=WHITE)


def sc_rocket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 28, 58))
    for sx, sy in [(0.15, 0.2), (0.85, 0.15), (0.7, 0.35), (0.3, 0.12),
                   (0.55, 0.22), (0.9, 0.5), (0.1, 0.55)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2],
                  fill=WHITE)
    d.ellipse([x + w * 0.55, y + h * 0.55, x + w * 1.05, y + h * 1.05],
              fill=(150, 120, 70))
    d.ellipse([x + w * 0.62, y + h * 0.62, x + w * 0.98, y + h * 0.98],
              fill=(90, 110, 150))
    bx = x + w * 0.30
    d.polygon([(bx + 8, y + 8), (bx + 2, y + 24), (bx + 14, y + 24)],
              fill=RED)
    d.rectangle([bx + 2, y + 24, bx + 14, y + h * 0.62], fill=(240, 240, 235))
    d.ellipse([bx + 5, y + 34, bx + 11, y + 40], fill=(60, 140, 200))
    d.polygon([(bx + 2, y + h * 0.62), (bx + 14, y + h * 0.62),
               (bx + 8, y + h * 0.80)], fill=(245, 160, 40))
    d.rectangle([bx - 6, y + h * 0.45, bx + 2, y + h * 0.60], fill=RED)
    d.rectangle([bx + 14, y + h * 0.45, bx + 22, y + h * 0.60], fill=RED)


def sc_refinery(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 44, 40))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(30, 26, 24))
    for i, th in enumerate((0.55, 0.75, 0.45)):
        tx = x + 10 + i * w * 0.28
        d.rectangle([tx, y + h * (1 - th), tx + 12, y + h * 0.70],
                    fill=(120, 116, 108))
        d.polygon([(tx + 2, y + h * (1 - th) - 14), (tx + 6, y + h * (1 - th) - 26),
                   (tx + 10, y + h * (1 - th) - 14)], fill=(245, 160, 40))
    d.ellipse([x + w * 0.62, y + 6, x + w * 0.62 + 34, y + 40],
              fill=(245, 210, 90))
    d.rectangle([x + w * 0.55, y + h * 0.55, x + w * 0.95, y + h * 0.70],
                fill=(150, 148, 140))


def sc_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 110, 140))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(28, 60, 90))
    d.rectangle([x + 8, y + h * 0.42, x + w - 8, y + h * 0.62], fill=(120, 30, 26))
    d.rectangle([x + w * 0.62, y + h * 0.24, x + w * 0.78, y + h * 0.42],
                fill=(240, 240, 235))
    for fx in (0.25, 0.45, 0.65):
        d.polygon([(x + w * fx, y + h * 0.42), (x + w * fx + 6, y + h * 0.18),
                   (x + w * fx + 12, y + h * 0.42)], fill=(245, 160, 40))
    d.ellipse([x + w * 0.40, y + h * 0.12, x + w * 0.52, y + h * 0.24],
              fill=(60, 60, 60))


def sc_buildings(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(44, 52, 78))
    d.ellipse([x + w - 24, y + 6, x + w - 8, y + 22], fill=(245, 210, 90))
    hs = [0.55, 0.8, 0.65, 0.9, 0.5]
    bw = w / 5
    for i, hh in enumerate(hs):
        bx = x + i * bw + 2
        d.rectangle([bx, y + h * (1 - hh), bx + bw - 4, y + h], fill=(20, 24, 36))
        for wy in range(3):
            yy = y + h * (1 - hh) + 6 + wy * 12
            if yy < y + h - 6:
                d.rectangle([bx + 4, yy, bx + bw - 8, yy + 5],
                            fill=(245, 200, 80))


def sc_flame(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 32, 30))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(24, 22, 22))
    for i, fx in enumerate((0.15, 0.45, 0.72)):
        d.polygon([(x + w * fx, y + h * 0.72), (x + w * fx + 10, y + h * 0.15),
                   (x + w * fx + 20, y + h * 0.72)], fill=(245, 140, 30))
        d.polygon([(x + w * fx + 5, y + h * 0.72), (x + w * fx + 10, y + h * 0.42),
                   (x + w * fx + 15, y + h * 0.72)], fill=(250, 210, 60))
    d.rectangle([x + 8, y + h * 0.72, x + w - 8, y + h * 0.80], fill=(90, 88, 84))


def sc_store(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 170, 200))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(240, 235, 220))
    for i in range(6):
        c = (200, 60, 50) if i % 2 == 0 else (250, 246, 236)
        d.rectangle([x + i * w / 6, y + h * 0.30, x + (i + 1) * w / 6,
                     y + h * 0.55], fill=c)
    d.rectangle([x + w * 0.40, y + h * 0.55, x + w * 0.60, y + h],
                fill=(40, 60, 90))
    d.ellipse([x + w * 0.75, y + 6, x + w * 0.75 + 18, y + 24], fill=(245, 210, 90))


def sc_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 58, 44))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(46, 38, 30))
    d.polygon([(x + w * 0.30, y + h * 0.70), (x + w * 0.50, y + 8),
               (x + w * 0.70, y + h * 0.70)], outline=(220, 210, 190), width=3)
    d.line([x + w * 0.50, y + 8, x + w * 0.50, y + h * 0.70],
           fill=(220, 210, 190), width=2)
    d.rectangle([x + w * 0.42, y + h * 0.70, x + w * 0.58, y + h * 0.88],
                fill=(20, 18, 16))
    d.ellipse([x + w * 0.76, y + 8, x + w * 0.76 + 16, y + 24],
              fill=(245, 210, 90))
    for rx in (0.08, 0.82):
        d.ellipse([x + w * rx, y + h * 0.55, x + w * rx + 10, y + h * 0.55 + 10],
                  fill=(150, 200, 120))


def sc_islands(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 130, 170))
    for ix, iy, iw, ih in [(0.10, 0.45, 0.30, 0.18), (0.42, 0.30, 0.22, 0.16),
                           (0.68, 0.55, 0.26, 0.16)]:
        d.ellipse([x + w * ix, y + h * iy, x + w * (ix + iw), y + h * (iy + ih)],
                  fill=(60, 150, 90))
    d.polygon([(x + w * 0.42, y + h * 0.30), (x + w * 0.53, y + h * 0.30),
               (x + w * 0.475, y + h * 0.52)], fill=(240, 240, 235))
    d.rectangle([x + w * 0.44, y + h * 0.52, x + w * 0.51, y + h * 0.62],
                fill=(120, 90, 40))


def sc_blast(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 240, 210))
    cx, cy = x + w * 0.5, y + h * 0.55
    for r, c in [(26, (245, 160, 40)), (18, (240, 90, 30)), (10, (250, 220, 80))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    for sx, sy in [(0.15, 0.25), (0.85, 0.2), (0.8, 0.75), (0.2, 0.78)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 16, y + h * sy + 10],
                  fill=(180, 175, 165))
    d.rectangle([x, y + h * 0.85, x + w, y + h], fill=(120, 110, 95))


def sc_plane(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 180, 210))
    d.ellipse([x + 6, y + 6, x + 30, y + 22], fill=(255, 253, 246))
    d.ellipse([x + w * 0.55, y + h * 0.55, x + w * 0.55 + 24, y + h * 0.55 + 12],
              fill=(255, 253, 246))
    fx = x + w * 0.15
    d.ellipse([fx, y + h * 0.42, fx + w * 0.65, y + h * 0.42 + 12],
              fill=(240, 240, 235))
    d.polygon([(fx + w * 0.55, y + h * 0.42 + 4), (fx + w * 0.72, y + h * 0.30),
               (fx + w * 0.78, y + h * 0.42 + 6)], fill=(200, 60, 50))
    d.polygon([(fx + w * 0.30, y + h * 0.42 + 8), (fx + w * 0.38, y + h * 0.72),
               (fx + w * 0.48, y + h * 0.42 + 10)], fill=(200, 60, 50))
    d.rectangle([x, y + h * 0.85, x + w, y + h], fill=(90, 120, 90))


def sc_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 40, 60))
    d.rectangle([x + w * 0.28, y + h * 0.20, x + w * 0.72, y + h * 0.80],
                fill=(20, 120, 70))
    for i in range(4):
        yy = y + h * (0.28 + i * 0.15)
        d.line([x + w * 0.12, yy, x + w * 0.28, yy], fill=(200, 200, 190), width=2)
        d.line([x + w * 0.72, yy, x + w * 0.88, yy], fill=(200, 200, 190), width=2)
    d.text((x + w * 0.36, y + h * 0.42), "AI", font=F(SANS_B, 15), fill=WHITE)


def sc_balloon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 190, 220))
    for sx, sy in [(0.1, 0.15), (0.8, 0.1), (0.65, 0.3)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 22, y + h * sy + 9],
                  fill=(255, 253, 246))
    d.ellipse([x + w * 0.28, y + 4, x + w * 0.72, y + h * 0.62], fill=(200, 60, 50))
    d.ellipse([x + w * 0.40, y + 4, x + w * 0.60, y + h * 0.62], fill=(245, 210, 90))
    d.line([x + w * 0.42, y + h * 0.62, x + w * 0.44, y + h * 0.78],
           fill=(60, 60, 60), width=2)
    d.line([x + w * 0.58, y + h * 0.62, x + w * 0.56, y + h * 0.78],
           fill=(60, 60, 60), width=2)
    d.rectangle([x + w * 0.42, y + h * 0.78, x + w * 0.58, y + h * 0.92],
                fill=(120, 90, 40))


def sc_chart_up(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 246, 236))
    for gy in (0.25, 0.5, 0.75):
        yy = y + h * gy
        d.line([x + 4, yy, x + w - 4, yy], fill=(225, 218, 200), width=1)
    pts = [(x + 6, y + h * 0.78), (x + w * 0.30, y + h * 0.62),
           (x + w * 0.52, y + h * 0.68), (x + w * 0.72, y + h * 0.38),
           (x + w - 8, y + h * 0.22)]
    d.line(pts, fill=GREEN, width=4)
    d.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4],
              fill=GREEN)
    d.text((x + 8, y + 6), "Q3", font=F(SANS_B, 13), fill=NAVY)


SCENES = {"port": sc_port, "chart_down": sc_chart_down, "rocket": sc_rocket,
          "refinery": sc_refinery, "tanker": sc_tanker, "buildings": sc_buildings,
          "flame": sc_flame, "store": sc_store, "mine": sc_mine,
          "islands": sc_islands, "blast": sc_blast, "plane": sc_plane,
          "chip": sc_chip, "balloon": sc_balloon, "chart_up": sc_chart_up}

# ---------------- data: 50 stories, all 25 Nov 2026 ----------------
# cert: C confirmed/on the record, R reported by wires, CL one side's claim.
# Regions: EUROPE 3, MIDDLE EAST 10, EAST ASIA 4, SE ASIA 1, S ASIA 1,
# AFRICA 4, N AMERICA 14, LATIN AMERICA 4, OCEANIA 3, GLOBAL 6 = 50.

HEROES = [
    {"n": 1, "region": "GLOBAL", "cert": "C", "scene": "port",
     "badge": "20%", "kicker": "WASHINGTON \u00b7 TRADE",
     "headline": "Trump hits 14 partners with new tariffs",
     "deck": "China faces 20%, EU 15%; duties may start in January after a hearing on 25 Jan.",
     "why": "WHY IT MATTERS: Duties reset world trade before Thanksgiving.",
     "src": "Reuters \u00b7 USTR"},
    {"n": 2, "region": "EAST ASIA", "cert": "C", "scene": "chart_down",
     "badge": "\u22126.2%", "kicker": "SEOUL \u00b7 MARKETS",
     "headline": "Kospi crashes 6.2% as chip stocks rout",
     "deck": "Kospi ends at 4,697.51; SK Hynix \u221211.05%, Samsung \u22129.87% as AI doubts spread.",
     "why": "WHY IT MATTERS: Asia's chip rally wiped out in one day.",
     "src": "Korea Exchange \u00b7 Reuters"},
    {"n": 3, "region": "EAST ASIA", "cert": "C", "scene": "rocket",
     "badge": "08:18", "kicker": "JIUQUAN \u00b7 SPACE",
     "headline": "First foreign astronaut boards Tiangong",
     "deck": "Shenzhou-24 lifts off 08:18 Beijing time; Pakistan's Muhammad Zeeshan Ali, 40, joins the crew.",
     "why": "WHY IT MATTERS: First foreign crew member on Tiangong.",
     "src": "Xinhua \u00b7 Reuters"},
]

CARDS = [
    {"n": 4, "region": "MIDDLE EAST", "cert": "CL", "scene": "refinery",
     "badge": "4 DRONES", "kicker": "RAS TANURA \u00b7 GULF",
     "headline": "Houthis claim Saudi refinery, Riyadh strikes",
     "deck": "4 drones downed; Houthis claim fires at the refinery.",
     "src": "Reuters \u00b7 SPA"},
    {"n": 5, "region": "MIDDLE EAST", "cert": "CL", "scene": "tanker",
     "badge": "2 TANKERS", "kicker": "STRAIT OF HORMUZ",
     "headline": "Two tankers hit mines and catch fire",
     "deck": "IRGC: unauthorised route, no ships named.",
     "src": "IRNA via Reuters"},
    {"n": 6, "region": "MIDDLE EAST", "cert": "C", "scene": "buildings",
     "badge": "4 KILLED", "kicker": "GAZA CITY",
     "headline": "Hamas security chief killed with family",
     "deck": "Abuelouf, 47, wife and two daughters die in Shati camp.",
     "src": "Reuters \u00b7 IDF"},
    {"n": 7, "region": "AFRICA", "cert": "C", "scene": "flame",
     "badge": "31 DEAD", "kicker": "CAIRO \u00b7 EGYPT",
     "headline": "Fuel tanker blast kills 31 on ring road",
     "deck": "Fire spreads to 27 vehicles; 39 ambulances rush in.",
     "src": "AP \u00b7 Health Ministry"},
    {"n": 8, "region": "LATIN AMERICA", "cert": "C", "scene": "store",
     "badge": "76 FREED", "kicker": "CARTAGENA \u00b7 COLOMBIA",
     "headline": "All 76 supermarket hostages freed",
     "deck": "Troops storm the store after an 18-hour siege; 4 held.",
     "src": "Reuters \u00b7 Police"},
    {"n": 9, "region": "SOUTHEAST ASIA", "cert": "C", "scene": "mine",
     "badge": "9 DEAD", "kicker": "BOGOR \u00b7 INDONESIA",
     "headline": "9 dead, 17 trapped in flooded gold mine",
     "deck": "Miners stuck 100 m down since Monday.",
     "src": "AP \u00b7 Reuters"},
    {"n": 10, "region": "OCEANIA", "cert": "C", "scene": "islands",
     "badge": "$740M", "kicker": "CANBERRA \u00b7 PACIFIC",
     "headline": "Australia seals Solomons treaty",
     "deck": "$740m over 10 years; no foreign base in the islands.",
     "src": "pm.gov.au \u00b7 Reuters"},
    {"n": 11, "region": "NORTH AMERICA", "cert": "C", "scene": "blast",
     "badge": "9,500 LBS", "kicker": "IOWA \u00b7 USA",
     "headline": "Army blows up 5 tons of toxic explosive",
     "deck": "9,500 lbs detonated; EPA reads 0.0 lead in the air.",
     "src": "AP \u00b7 US Army"},
    {"n": 12, "region": "EUROPE", "cert": "C", "scene": "plane",
     "badge": "MADRID", "kicker": "MADRID \u00b7 SPAIN",
     "headline": "Abrego Garcia lands in Spain a free man",
     "deck": "\u201cLeaving with my freedom,\u201d he says in Madrid.",
     "src": "Reuters \u00b7 AP"},
    {"n": 13, "region": "NORTH AMERICA", "cert": "C", "scene": "chip",
     "badge": "\u22123.9%", "kicker": "WALL STREET \u00b7 USA",
     "headline": "S&P puts Nvidia on downgrade watch",
     "deck": "Shares fall 3.9% to $149.30; down ~38% since 6 Oct.",
     "src": "Reuters \u00b7 S&P"},
    {"n": 14, "region": "NORTH AMERICA", "cert": "C", "scene": "balloon",
     "badge": "100TH", "kicker": "NEW YORK \u00b7 USA",
     "headline": "Macy's parade delayed, a first in 100 years",
     "deck": "Gusts 50\u201365 mph ground balloons; parade Sat.",
     "src": "Reuters \u00b7 AP"},
    {"n": 15, "region": "NORTH AMERICA", "cert": "C", "scene": "chart_up",
     "badge": "+4.3%", "kicker": "WASHINGTON \u00b7 ECONOMY",
     "headline": "US growth revised up to 4.3% in Q3",
     "deck": "Confidence near two-year high; inflation 3.3%.",
     "src": "Reuters"},
]

# ALSO items 16-50: (n, region, cert, text) — text includes city + source.
ALSO = [
    (16, "MIDDLE EAST", "R", "Hodeidah: coalition strikes main Red Sea port (Reuters)"),
    (17, "MIDDLE EAST", "R", "Riyadh: missiles intercepted, blast heard late Wed (Reuters)"),
    (18, "MIDDLE EAST", "R", "Jazan: minor port damage; drones down near Jeddah (SPA)"),
    (19, "MIDDLE EAST", "CL", "Fars: a third tanker hits a mine in a restricted zone (Fars)"),
    (20, "MIDDLE EAST", "C", "US tells its citizens to leave Iran at once (US Embassy)"),
    (21, "LATIN AMERICA", "C", "Brazil: 10% tariff on Embraer jets; sugar duties rise (USTR)"),
    (22, "NORTH AMERICA", "C", "S&P 500 slips 0.25% as tariff news lands (Reuters)"),
    (23, "MIDDLE EAST", "R", "Gaza: second strike kills 1 in Karama district (Reuters)"),
    (24, "AFRICA", "R", "Reported Wed: 19 dead in Blue Nile raids, Tue night (Reuters)"),
    (25, "EAST ASIA", "C", "Shenzhou-24 docks 11:56; crew boards 06:35 GMT (Xinhua)"),
    (26, "SOUTH ASIA", "C", "Pakistan: Ali, first Pakistani in orbit, returns (Xinhua)"),
    (27, "OCEANIA", "C", "Solomons treaty bars foreign military bases (DFAT)"),
    (28, "OCEANIA", "C", "Australia: $670m grants + $70m loans over 10 yrs (DFAT)"),
    (29, "NORTH AMERICA", "C", "Iowa: EPA reads 0.0 lead; FEMA gives all-clear (EPA)"),
    (30, "NORTH AMERICA", "C", "Iowa: residents within 20 miles told to shelter (AP)"),
    (31, "EUROPE", "R", "Abrego Garcia enters Spain on a 90-day tourist visa (Reuters)"),
    (32, "EUROPE", "R", "Abrego Garcia: stay is temporary, lawyer says (Reuters)"),
    (33, "NORTH AMERICA", "C", "Nvidia down ~38% since 6 Oct peak; value $3.6tn (Reuters)"),
    (34, "NORTH AMERICA", "R", "Nvidia board review of Huang's return goes on (Reuters)"),
    (35, "NORTH AMERICA", "C", "Macy's: nor'easter gusts 50\u201365 mph ground balloons (NWS)"),
    (36, "NORTH AMERICA", "C", "Macy's parade moves to Sat 28 Nov, 08:30 ET (Reuters)"),
    (37, "NORTH AMERICA", "R", "Mamdani to miss parade after foot surgery (AP)"),
    (38, "NORTH AMERICA", "C", "US consumer confidence highest in nearly 2 years (Reuters)"),
    (39, "NORTH AMERICA", "C", "Core inflation 3.3%, Fed's gauge stays high (Reuters)"),
    (40, "GLOBAL", "C", "Brent +3.5% to ~$94.81 on Gulf attacks; WTI +2% (Reuters)"),
    (41, "GLOBAL", "C", "Tariffs: Vietnam 20%, India 17%, EU capped at 15% (USTR)"),
    (42, "LATIN AMERICA", "R", "Cartagena: airport flights briefly diverted (Reuters)"),
    (43, "LATIN AMERICA", "C", "Cartagena: 1 captor killed, 4 arrested (Police)"),
    (44, "AFRICA", "C", "Cairo: 39 ambulances; fire spread to 27 vehicles (AP)"),
    (45, "AFRICA", "R", "Cairo: cause of tanker crash disputed (Al-Ahram)"),
    (46, "MIDDLE EAST", "R", "Gaza: IDF says Abuelouf planned attacks (IDF)"),
    (47, "GLOBAL", "C", "Tariffs: hearing 25 Jan; duties may start in January (USTR)"),
    (48, "GLOBAL", "C", "Tariffs: Mexico and Norway excluded for now (USTR)"),
    (49, "GLOBAL", "C", "Tariffs follow 8-month probe of 16 partners (USTR)"),
    (50, "EAST ASIA", "R", "Kospi: foreigners sell \u20a91.95tn; circuit breaker trips (KRX)"),
]

NUMBERS = [
    ("+3.5%", "BRENT RISES ON GULF ATTACKS"),
    ("76", "HOSTAGES FREED, CARTAGENA"),
    ("31", "DEAD IN CAIRO TANKER FIRE"),
    ("\u22126.2%", "KOSPI FALLS, CHIP ROUT"),
    ("20%", "NEW US TARIFF ON CHINA"),
    ("$740m", "AUSTRALIA AID, 10 YEARS"),
]

UTC = [
    ("00:08", "Kospi breaker trips"),
    ("00:18", "Shenzhou lifts off"),
    ("03:56", "Shenzhou docks"),
    ("06:30", "Siege ends"),
    ("15:00", "Iowa blast goes off"),
    ("LATE", "Riyadh alert"),
]

REGIONS = [
    ("EUROPE", 3, (70, 110, 180)), ("MID EAST", 10, (192, 0, 32)),
    ("E ASIA", 4, (20, 140, 140)), ("SE ASIA", 1, (22, 120, 70)),
    ("S ASIA", 1, (204, 102, 0)), ("AFRICA", 4, (140, 100, 40)),
    ("N AMERICA", 14, (26, 42, 74)), ("LATIN AMER", 4, (110, 60, 140)),
    ("OCEANIA", 3, (30, 130, 180)), ("GLOBAL", 6, (110, 108, 100)),
]

# Map pins: (story n, lon, lat)
PINS = [(1, -77, 39), (2, 127, 37), (3, 100, 41), (4, 50, 27),
        (5, 56, 27), (6, 34, 31), (7, 31, 30), (8, -76, 10),
        (9, 107, -7), (10, 160, -10), (11, -91, 41), (12, -4, 40),
        (13, -121, 37), (14, -74, 41), (15, -84, 40)]

# ---------------- world map (rough equirectangular outlines) ----------------
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-110, 73), (-95, 80), (-85, 70),
     (-82, 66), (-76, 62), (-65, 60), (-55, 47), (-65, 44), (-70, 42),
     (-75, 35), (-80, 26), (-84, 30), (-90, 21), (-94, 17), (-97, 16),
     (-105, 20), (-110, 23), (-115, 29), (-122, 37), (-125, 48),
     (-135, 58), (-150, 60), (-162, 58)],
    [(-80, 10), (-77, 4), (-72, 0), (-60, -2), (-50, 0), (-40, -3),
     (-35, -8), (-38, -15), (-41, -22), (-48, -28), (-54, -34),
     (-60, -38), (-65, -45), (-68, -52), (-72, -54), (-73, -42),
     (-73, -30), (-72, -20), (-75, -15), (-80, -5), (-81, 2)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62),
     (32, 69), (28, 71), (20, 70), (12, 71), (6, 62), (5, 58),
     (0, 57), (-4, 53), (-8, 51), (-10, 43), (-9, 37)],
    [(-6, 35), (0, 36), (10, 37), (11, 34), (19, 32), (30, 31), (34, 28),
     (37, 22), (40, 15), (43, 12), (51, 11), (48, 4), (45, -2), (40, -10),
     (36, -18), (33, -26), (29, -33), (25, -34), (19, -35), (16, -28),
     (13, -18), (12, -10), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15),
     (-16, 20), (-15, 25), (-10, 31)],
    [(30, 36), (36, 36), (40, 40), (44, 41), (48, 39), (50, 37), (54, 38),
     (57, 27), (60, 25), (66, 25), (70, 22), (73, 20), (77, 8), (80, 8),
     (80, 14), (85, 19), (88, 22), (91, 22), (93, 17), (97, 16),
     (100, 10), (103, 2), (104, 8), (107, 11), (109, 15), (108, 21),
     (106, 28), (102, 31), (98, 36), (94, 40), (90, 43), (86, 47),
     (82, 53), (78, 58), (74, 64), (70, 69), (68, 73), (60, 69),
     (52, 68), (44, 68), (38, 65), (33, 62), (30, 58), (28, 52),
     (30, 47), (30, 41)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
     (130, -32), (136, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -11),
     (137, -12), (132, -11), (127, -14), (122, -17), (118, -20)],
    [(96, 5), (98, 8), (100, 10), (103, 4), (104, 1), (106, -2),
     (108, -5), (110, -7), (114, -8), (118, -9), (120, -10),
     (124, -10), (128, -8), (132, -4), (136, -2), (138, -4),
     (141, -8), (137, -8), (130, -5), (124, -3), (118, -2),
     (112, -6), (108, -7), (104, -6), (100, -2), (97, 2)],
    [(129, 31), (131, 33), (133, 34), (136, 35), (139, 37), (141, 40),
     (140, 43), (137, 44), (134, 42), (131, 38), (130, 33)],
    [(-18, 64), (-15, 64), (-13, 66), (-18, 66)],
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 238))
    d.rectangle([x, y, x + w, y + h], outline=(150, 160, 170), width=1)

    def px(lon, lat):
        mx = x + (lon + 180.0) / 360.0 * w
        my = y + (80.0 - lat) / 140.0 * h
        return (mx, my)

    for poly in CONTINENTS:
        d.polygon([px(lo, la) for lo, la in poly], fill=(168, 178, 168),
                  outline=(120, 130, 120))
    for n, lon, lat in PINS:
        cx, cy = px(lon, lat)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=WHITE, width=1)
        f = F(SANS_B, 9)
        tw = d.textlength(str(n), font=f)
        d.text((cx - tw / 2, cy - 5), str(n), font=f, fill=WHITE)
    d.text((x + 6, y + h - 14), "Pins carry story numbers 1\u201315.",
           font=F(SANS, 9), fill=GRAY)

# ---------------- layout ----------------

def draw_hero(d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LGRAY, width=1)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, 92)
    d.rectangle([x + 1, y + 1, x + 22, y + 20], fill=NAVY)
    d.text((x + 6, y + 3), str(s["n"]), font=F(SANS_B, 12), fill=WHITE)
    cert_chip(d, x + w - 20, y + 3, s["cert"])
    num_badge(d, x + 8, y + 92 - 26, s["badge"], font_size=15)
    ty = y + 98
    d.text((x + 8, ty), s["kicker"], font=F(SANS_B, 11), fill=RED)
    ty += 15
    lines = fit_text(d, s["headline"], F(SANS_B, 23), w - 16, 2,
                     "hero-head-%d" % s["n"])
    ty = text_block(d, x + 8, ty, lines, F(SANS_B, 23), INK, 26)
    ty += 3
    lines = fit_text(d, s["deck"], F(SANS, 12), w - 16, 2,
                     "hero-deck-%d" % s["n"])
    ty = text_block(d, x + 8, ty, lines, F(SANS, 12), INK, 14)
    ty += 3
    lines = fit_text(d, s["why"], F(SANS_O, 10), w - 16, 1,
                     "hero-why-%d" % s["n"])
    ty = text_block(d, x + 8, ty, lines, F(SANS_O, 10), DARKRED, 13)
    d.text((x + 8, y + h - 14), s["src"], font=F(SANS, 10), fill=GRAY)


def draw_card(d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LGRAY, width=1)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, 45)
    d.rectangle([x + 1, y + 1, x + 19, y + 17], fill=NAVY)
    d.text((x + 5, y + 3), str(s["n"]), font=F(SANS_B, 10), fill=WHITE)
    cert_chip(d, x + w - 18, y + 3, s["cert"], size=14)
    num_badge(d, x + 5, y + 45 - 21, s["badge"], font_size=11)
    ty = y + 49
    d.text((x + 6, ty), s["kicker"], font=F(SANS_B, 9), fill=RED)
    ty += 12
    lines = fit_text(d, s["headline"], F(SANS_B, 11), w - 12, 2,
                     "card-head-%d" % s["n"])
    ty = text_block(d, x + 6, ty, lines, F(SANS_B, 11), INK, 13)
    ty += 2
    lines = fit_text(d, s["deck"], F(SANS, 10), w - 12, 2,
                     "card-deck-%d" % s["n"])
    ty = text_block(d, x + 6, ty, lines, F(SANS, 10), INK, 12)
    d.text((x + 6, y + h - 12), s["src"], font=F(SANS, 9), fill=GRAY)


def draw_also(d, x, y, col_w, items, row_h):
    f = F(SANS, 9)
    fn = F(SANS_B, 9)
    fc = F(SANS_B, 9)
    for i, (n, region, cert, text) in enumerate(items):
        yy = y + i * row_h
        d.text((x, yy), "%d" % n, font=fn, fill=NAVY)
        cw = cert_chip(d, x + 22, yy + 1, cert, size=13)
        full = text
        lines = fit_text(d, full, f, col_w - 22 - cw - 6, 1, "also-%d" % n)
        d.text((x + 22 + cw + 6, yy), lines[0], font=f, fill=INK)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # kicker bar
    d.rectangle([0, 0, W, 22], fill=NAVY)
    d.text((8, 5), "THE WORLD IN ONE DAY", font=F(SANS_B, 11), fill=WHITE)
    right = "50 STORIES \u00b7 10 REGIONS \u00b7 EVERY ONE DATED WEDNESDAY 25 NOVEMBER 2026"
    d.text((W - 8 - d.textlength(right, font=F(SANS_B, 11)), 5), right,
           font=F(SANS_B, 11), fill=WHITE)

    # masthead
    d.text((8, 26), "Wednesday 25 November 2026", font=F(SERIF_B, 50), fill=INK)
    d.line([8, 90, W - 8, 90], fill=INK, width=1)

    # sub-kicker
    sub = "Trump\u2019s new tariffs \u00b7 Asia\u2019s chip rout \u00b7 First foreign crew on Tiangong"
    f_sub = F(SANS_O, 15)
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, 95), sub, font=f_sub,
           fill=RED)

    # NUMBERS strip
    col_w = (W - 16) / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = 8 + i * col_w
        f_num = F(SANS_B, 26)
        tw = d.textlength(num, font=f_num)
        d.text((cx + (col_w - tw) / 2, 114), num, font=f_num, fill=RED)
        lines = fit_text(d, label, F(SANS_B, 9), col_w - 8, 2, "num-%d" % i)
        for j, ln in enumerate(lines):
            lw = d.textlength(ln, font=F(SANS_B, 9))
            d.text((cx + (col_w - lw) / 2, 142 + j * 11), ln,
                   font=F(SANS_B, 9), fill=INK)
        if i:
            d.line([cx, 116, cx, 156], fill=LGRAY, width=1)

    # UTC strip
    d.rectangle([8, 160, W - 8, 180], fill=(232, 228, 216))
    d.rectangle([8, 160, 148, 180], fill=NAVY)
    d.text((16, 165), "WEDNESDAY IN UTC", font=F(SANS_B, 10), fill=WHITE)
    utc_w = (W - 8 - 156) / 6
    for i, (t, ev) in enumerate(UTC):
        ux = 156 + i * utc_w
        d.text((ux + 4, 164), t, font=F(SANS_B, 11), fill=GOLD)
        lines = fit_text(d, ev, F(SANS, 9), utc_w - 46, 1, "utc-%d" % i)
        d.text((ux + 46, 165), lines[0], font=F(SANS, 9), fill=INK)

    # region bar
    seg_w = (W - 16) / 10
    for i, (name, cnt, col) in enumerate(REGIONS):
        sx = 8 + i * seg_w
        d.rectangle([sx, 182, sx + seg_w - 1, 202], fill=col)
        lab = "%s %d" % (name, cnt)
        f_r = F(SANS_B, 9)
        tw = d.textlength(lab, font=f_r)
        d.text((sx + (seg_w - tw) / 2, 188), lab, font=f_r, fill=WHITE)

    # heroes
    for i, s in enumerate(HEROES):
        draw_hero(d, s, 8 + i * 340, 204, 328, 226)

    # cards: 6 per row, 2 rows
    for i, s in enumerate(CARDS):
        row, col = divmod(i, 6)
        draw_card(d, s, 8 + col * 169, 434 + row * 136, 161, 132)

    # section headers
    d.text((8, 706), "WHERE IT HAPPENED \u2014 PINS 1\u201315",
           font=F(SANS_B, 12), fill=INK)
    d.text((344, 706), "ALSO ON WEDNESDAY \u2014 STORIES 16\u201350",
           font=F(SANS_B, 12), fill=INK)
    d.line([8, 722, W - 8, 722], fill=INK, width=1)

    # map + ALSO
    draw_map(d, 8, 726, 327, 206)
    draw_also(d, 344, 728, 330, ALSO[:18], 11.5)
    draw_also(d, 690, 728, 326, ALSO[18:], 11.5)

    # legend bar (navy fill guarantees no dead band y860-960)
    d.rectangle([8, 936, W - 8, 958], fill=NAVY)
    leg = ("HOW SURE \u2014 C CONFIRMED = on the record  \u00b7  R REPORTED = wires / outlets  "
           "\u00b7  CL CLAIM = one side\u2019s account, unverified")
    d.text((16, 942), leg, font=F(SANS_B, 11), fill=WHITE)

    # DATE CHECK
    d.rectangle([8, 962, W - 8, 1012], outline=RED, width=2)
    d.rectangle([8, 962, 128, 1012], fill=RED)
    d.text((16, 980), "DATE", font=F(SANS_B, 15), fill=WHITE)
    d.text((16, 997), "CHECK", font=F(SANS_B, 15), fill=WHITE)
    dc1 = ("LEFT OUT \u2014 other days. Mon 23: Huang returns as Nvidia CEO \u00b7 "
           "Tue 24: Huawei guilty 10/12 \u00b7 Chen Jining probed \u00b7 "
           "PIF Tower, 11 hurt")
    dc2 = ("Sun 22: COP31 ends, no deal \u00b7 Mon 23: 3 tankers hit mines in "
           "Hormuz \u00b7 Tue 24: Hamas chief Naeem Abu Nahel killed \u00b7 "
           "Tue night: RSF raids kill 19")
    for j, ln in enumerate(fit_text(d, dc1, F(SANS, 10), W - 8 - 140, 1, "dc-1")):
        d.text((136, 968 + j * 13), ln, font=F(SANS, 10), fill=INK)
    for j, ln in enumerate(fit_text(d, dc2, F(SANS, 10), W - 8 - 140, 1, "dc-2")):
        d.text((136, 986 + j * 13), ln, font=F(SANS, 10), fill=INK)

    # footer
    foot = ("Compiled after Wednesday ended in UTC \u00b7 Sources: Reuters, AP, BBC, CNN, "
            "Xinhua \u00b7 Pictures drawn in code, not photos")
    d.text(((W - d.textlength(foot, font=F(SANS, 9))) / 2, 1015), foot,
           font=F(SANS, 9), fill=GRAY)

    img.save(OUT, "PNG", optimize=True)
    raw = img.tobytes()
    n = len(raw)
    dark = 0
    total = 0
    for yy in range(860, 960):
        for xx in range(W):
            r, g, b = raw[(yy * W + xx) * 3:(yy * W + xx) * 3 + 3]
            total += 1
            if 0.299 * r + 0.587 * g + 0.114 * b < 100:
                dark += 1
    regions = set([s["region"] for s in HEROES + CARDS] +
                  [a[1] for a in ALSO])
    stories = len(HEROES) + len(CARDS) + len(ALSO)
    print("stories=%d regions=%d clipped=%d dark_frac=%.4f" %
          (stories, len(regions), len(CLIPPED), dark / total))
    for c in CLIPPED:
        print("CLIP:", c)
    print("sha256=%s" % hashlib.sha256(open(OUT, "rb").read()).hexdigest())
    print("bytes=%d" % os.path.getsize(OUT))
    if CLIPPED:
        sys.exit(2)


if __name__ == "__main__":
    main()
