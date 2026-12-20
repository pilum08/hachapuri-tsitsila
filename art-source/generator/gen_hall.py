# -*- coding: utf-8 -*-
"""Слои зала: обои, пол, потолок, окно, дверь, шторы, люстры, мебель (6 категорий × 5 уровней)."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(__file__))
from sketchkit import *
from PIL import Image, ImageDraw, ImageFilter

# Общие цвета
WALNUT = '#4a2a1c'
WOOD = '#8a5a34'
WOOD_L = '#b47a45'
GOLD = '#e7b54a'
GOLD_D = '#b8862e'
GOLD_L = '#ffe19a'
WINE = '#7b1e2b'
WINE_D = '#5a1420'
CREAM = '#fff1d6'


def glow(sk, cx, cy, rx, ry, color='#ffe08a', alpha=140, blur=12):
    lay, d = sk.layer()
    d.ellipse([sk.p(cx - rx, cy - ry), sk.p(cx + rx, cy + ry)], fill=rgba(color, alpha))
    sk.blend(lay, blur=blur)


def blotches(sk, bbox, colors, n, alpha=40, blur=12, seed=0, size=(0.15, 0.45)):
    rnd = random.Random(seed)
    lay, d = sk.layer()
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    for _ in range(n):
        cx = x0 + rnd.random() * w
        cy = y0 + rnd.random() * h
        rx = (size[0] + rnd.random() * (size[1] - size[0])) * w
        ry = (size[0] + rnd.random() * (size[1] - size[0])) * h
        col = rnd.choice(colors)
        d.ellipse([sk.p(cx - rx, cy - ry), sk.p(cx + rx, cy + ry)], fill=rgba(col, int(alpha * (0.6 + rnd.random() * 0.6))))
    sk.blend(lay, blur=blur)


def diamond(sk, cx, cy, rx, ry, fill, outline=INK, lw=4, seed=0, hatch=None, wash=None):
    sk.poly([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)], fill, outline=outline, lw=lw, seed=seed, hatch=hatch, wash=wash)


def motif_cross(sk, cx, cy, s, color, lw=5, outline=None, fill=None):
    """Упрощённый грузинский крест-орнамент с расширяющимися концами."""
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        p1 = (cx + dx * s, cy + dy * s)
        p2 = (cx + dx * s * 0.38 + px * s * 0.28, cy + dy * s * 0.38 + py * s * 0.28)
        p3 = (cx + dx * s * 0.38 - px * s * 0.28, cy + dy * s * 0.38 - py * s * 0.28)
        if fill:
            sk.poly([p1, p2, (cx, cy), p3], fill, outline=outline, lw=lw, seed=int(cx + cy + ang))
        else:
            sk.line([p2, p1, p3], color, lw, seed=int(cx + cy + ang), passes=1)
    if fill:
        sk.ellipse(cx, cy, s * 0.26, s * 0.26, fill, outline=outline, lw=lw, seed=int(cx + cy))


def motif_rosette(sk, cx, cy, r, petal_color, center_color=GOLD, outline=None, petals=8, lw=3, seed=0):
    for i in range(petals):
        a = 2 * math.pi * i / petals
        px, py = cx + math.cos(a) * r * 0.56, cy + math.sin(a) * r * 0.56
        sk.ellipse(px, py, r * 0.34, r * 0.22, petal_color, outline=outline, lw=lw, seed=seed + i, rot=a)
    sk.ellipse(cx, cy, r * 0.3, r * 0.3, center_color, outline=outline, lw=lw, seed=seed + 30)


def draw_jug(sk, cx, base_y, s=1.0, color='#c06a3f', seed=0, lid=False, decorative=False):
    """Глиняный кувшин. base_y — линия дна."""
    c = rgba(color)
    shadow = (cx, base_y - 4 * s)
    # тень
    sk.ellipse(cx, base_y, 44 * s, 9 * s, (40, 25, 18, 55), outline=None, seed=seed)
    # ручка
    hpts = [(cx + 34 * s, base_y - 78 * s), (cx + 68 * s, base_y - 74 * s), (cx + 68 * s, base_y - 34 * s), (cx + 38 * s, base_y - 28 * s)]
    sk.line(catmull_rom(hpts, 10), c, 15 * s, seed=seed + 1, passes=1)
    sk.line(catmull_rom(hpts, 10), INK, 5 * s, seed=seed + 1, passes=1)
    body = [(cx - 26 * s, base_y - 118 * s), (cx - 22 * s, base_y - 98 * s), (cx - 46 * s, base_y - 70 * s), (cx - 44 * s, base_y - 24 * s),
            (cx - 24 * s, base_y - 4 * s), (cx + 24 * s, base_y - 4 * s), (cx + 44 * s, base_y - 24 * s), (cx + 46 * s, base_y - 70 * s),
            (cx + 22 * s, base_y - 98 * s), (cx + 26 * s, base_y - 118 * s)]
    sk.poly(body, color, outline=INK, lw=5.5 * s, seed=seed + 2, smooth=True,
            hatch=(darker(color, 0.6), 8 * s, -35, 62, 1.7 * s), wash=(lighter(color, 1.25), 45, 9))
    # горлышко и венчик
    sk.rrect(cx - 27 * s, base_y - 132 * s, cx + 27 * s, base_y - 112 * s, 7 * s, c, lw=5.5 * s, seed=seed + 3)
    sk.ellipse(cx, base_y - 132 * s, 29 * s, 9 * s, lighter(c, 1.15), lw=5 * s, seed=seed + 4)
    if decorative:
        # орнамент на боку
        sk.line([(cx - 36 * s, base_y - 56 * s), (cx + 36 * s, base_y - 56 * s)], GOLD, 6 * s, seed=seed + 5, passes=1)
        sk.line([(cx - 34 * s, base_y - 46 * s), (cx + 34 * s, base_y - 46 * s)], GOLD, 4 * s, seed=seed + 6, passes=1)
        for i, dx in enumerate([-20, 0, 20]):
            sk.ellipse(cx + dx * s, base_y - 72 * s, 7 * s, 5 * s, lighter(c, 1.3), outline=None, seed=seed + 7 + i)
    if lid:
        sk.ellipse(cx, base_y - 138 * s, 21 * s, 8 * s, GOLD, lw=4 * s, seed=seed + 8)


# ================================================================ ОБОИ

def wallpaper_0():
    sk = Sketch(1280, 500, scale=2)
    sk.draw.rectangle([0, 0, 1280 * 2, 500 * 2], fill=rgba('#a6a394'))
    blotches(sk, (0, 0, 1280, 500), ['#8f8d7e', '#b7b09a', '#7f8a78'], 26, alpha=50, blur=26, seed=1)
    # потёки и плесень
    blotches(sk, (0, 330, 1280, 500), ['#6e6a54', '#7c6e55', '#5f6e5c'], 20, alpha=65, blur=16, seed=2, size=(0.03, 0.08))
    blotches(sk, (700, 80, 1280, 430), ['#b09c77', '#8c7a5f'], 12, alpha=38, blur=18, seed=3, size=(0.05, 0.11))
    # облупившиеся куски краски
    patches = [
        [(1110, 130), (1200, 104), (1272, 138), (1258, 226), (1176, 250), (1118, 214)],
        [(1128, 286), (1206, 270), (1264, 310), (1240, 366), (1150, 352)],
        [(694, 92), (760, 76), (806, 108), (766, 142), (702, 128)],
        [(0, 110), (42, 96), (58, 170), (34, 250), (0, 238)],
        [(468, 128), (560, 118), (604, 150), (560, 174), (482, 162)],
        [(1216, 62), (1278, 50), (1280, 96), (1240, 110)],
    ]
    rnd = random.Random(5)
    for i, pts in enumerate(patches):
        sk.poly(pts, '#c9bda5', outline='#6b6255', lw=4.5, seed=40 + i, wobble=2.5, hatch=('#b09f82', 7, 35, 55, 1.6))
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
        inner = [(cx + (x - cx) * 0.55 + rnd.uniform(-8, 8), cy + (y - cy) * 0.55 + rnd.uniform(-8, 8)) for x, y in pts]
        sk.poly(inner, '#8c8474', outline='#6b6255', lw=3.5, seed=50 + i, wobble=2.0, hatch=('#6f685b', 6, -30, 65, 1.5))
        # завернувшийся край краски
        sk.line([pts[0], (pts[0][0] - 10, pts[0][1] + 16), (pts[1][0] + 8, pts[1][1] - 8)], '#dcd2ba', 6, seed=60 + i, passes=1)
    # трещины
    cracks = [
        [(900, 110), (930, 146), (912, 190), (956, 232), (940, 282), (980, 330)],
        [(860, 88), (900, 110), (942, 124)],
        [(70, 300), (96, 340), (80, 396)],
        [(742, 180), (776, 200), (766, 242), (800, 270)],
        [(1210, 400), (1230, 430), (1214, 464), (1240, 486)],
    ]
    for i, c in enumerate(cracks):
        sk.line(c, '#5a5348', 4.5, seed=70 + i, passes=1)
    # старое пятно от картины
    sk.rrect(842, 150, 1010, 286, 6, (120, 104, 78, 28), outline='#7c7360', lw=4, seed=81, wobble=2.2)
    # плинтус
    sk.fill_poly(rect_points(0, 476, 1280, 500), '#6f6458', outline=None)
    sk.line([(0, 476), (1280, 476)], '#4f463d', 6, seed=90, passes=1)
    for i in range(11):
        x = 40 + i * 122
        sk.line([(x, 480), (x + 30, 496)], '#8a7e6d', 4, seed=91 + i, passes=1)
    return sk.finish(grain=1.2)


def wallpaper_1():
    sk = Sketch(1280, 500, scale=2)
    sk.draw.rectangle([0, 0, 1280 * 2, 500 * 2], fill=rgba('#e6d5b3'))
    # вертикальные полосы
    for x in range(0, 1280, 80):
        sk.draw.rectangle([x * 2, 0, (x + 34) * 2, 500 * 2], fill=rgba('#efdfc0'))
        sk.draw.line([x * 2, 0, x * 2, 500 * 2], fill=rgba('#d6c099', 160), width=2)
    # мелкие цветочки в шахматном порядке
    rnd = random.Random(12)
    for row, y in enumerate(range(112, 470, 84)):
        for col, x in enumerate(range(40, 1280, 96)):
            cx = x + (48 if row % 2 else 0)
            cy = y + rnd.uniform(-5, 5)
            colr = '#d9757a' if (col + row) % 3 else '#c58a4a'
            for i in range(5):
                a = i * 2 * math.pi / 5 + row
                sk.ellipse(cx + math.cos(a) * 9, cy + math.sin(a) * 9, 6.5, 6.5, colr, outline=None, seed=100 + col + row)
            sk.ellipse(cx, cy, 4.5, 4.5, '#f0c85a', outline=None, seed=120 + col)
            sk.ellipse(cx - 13, cy + 12, 8, 4, '#7fa05e', outline=None, seed=130 + col, rot=0.6)
            sk.ellipse(cx + 13, cy + 12, 8, 4, '#7fa05e', outline=None, seed=140 + col, rot=-0.6)
    # нижняя часть чуть грязнее
    blotches(sk, (0, 390, 1280, 500), ['#b7a27c', '#9f8d6c'], 18, alpha=45, blur=18, seed=3, size=(0.03, 0.08))
    blotches(sk, (0, 0, 1280, 500), ['#fff3dc', '#d9c49c'], 14, alpha=32, blur=28, seed=4, size=(0.05, 0.15))
    # деревянный плинтус
    sk.fill_poly(rect_points(0, 472, 1280, 500), '#8a5a34', outline=INK, lw=4, hatch=('#5f3a20', 6, -20, 55, 1.5), seed=9)
    sk.line([(0, 480), (1280, 480)], '#b47a45', 4, seed=10, passes=1)
    return sk.finish(grain=1.0)


def wallpaper_2():
    sk = Sketch(1280, 500, scale=2)
    sk.draw.rectangle([0, 0, 1280 * 2, 500 * 2], fill=rgba('#efd5a7'))
    blotches(sk, (0, 0, 1280, 500), ['#f7e3bd', '#e2c28f'], 22, alpha=42, blur=24, seed=21, size=(0.05, 0.16))
    # ромбовая сетка
    step_x, step_y = 96, 92
    for y in range(-10, 520, step_y):
        for x in range(-20, 1320, step_x):
            x2 = x + (step_x // 2 if ((y // step_y) % 2) else 0)
            if x2 > 1320: continue
            diamond(sk, x2, y, 46, 44, (0, 0, 0, 0), outline='#cfa36b', lw=3)
            # маленький орнамент в центре ромба
            colr = '#8f2f2f' if ((x2 // step_x + y // step_y) % 2) else '#3f6b56'
            sk.poly([(x2, y - 14), (x2 + 7, y), (x2, y + 14), (x2 - 7, y)], colr, outline=None, seed=x2 + y)
            sk.ellipse(x2 - 15, y, 4, 4, GOLD_D, outline=None, seed=x2)
            sk.ellipse(x2 + 15, y, 4, 4, GOLD_D, outline=None, seed=y)
    # верхний фриз
    sk.fill_poly(rect_points(0, 86, 1280, 124), '#8f2f2f', outline=INK, lw=5, seed=31, hatch=('#6e2024', 6, -30, 50, 1.4))
    sk.line([(0, 94), (1280, 94)], GOLD, 5, seed=32, passes=1)
    sk.line([(0, 116), (1280, 116)], GOLD, 5, seed=33, passes=1)
    for x in range(24, 1280, 52):
        diamond(sk, x, 105, 13, 11, GOLD, outline='#6e2024', lw=3, seed=x)
        sk.ellipse(x + 26, 105, 4, 4, GOLD_L, outline=None, seed=x + 1)
    # плинтус-панель
    sk.fill_poly(rect_points(0, 446, 1280, 500), '#7a4a2f', outline=INK, lw=5, seed=35, hatch=('#55311e', 7, -25, 55, 1.5))
    sk.line([(0, 456), (1280, 456)], '#b47a45', 5, seed=36, passes=1)
    for x in range(30, 1280, 120):
        sk.ellipse(x, 474, 6, 6, GOLD, outline=INK, lw=3, seed=x)
    # декоративная полка с глиняной посудой (слева от гостя)
    sk.rrect(690, 332, 780, 344, 4, '#6b3f28', lw=4, seed=40)
    draw_jug(sk, 718, 332, 0.55, '#c06a3f', seed=41)
    draw_jug(sk, 752, 332, 0.42, '#d9a05b', seed=42, decorative=True)
    # тарелки на стене справа
    for i, (cx, cy, rr) in enumerate([(1228, 180, 34), (1228, 268, 28)]):
        sk.ellipse(cx, cy, rr, rr, '#fff1d6', outline=INK, lw=5, seed=45 + i, hatch=('#d8c29a', 6, -35, 45, 1.4))
        sk.ellipse(cx, cy, rr * 0.68, rr * 0.68, '#f5e3c2', outline='#b8862e', lw=3, seed=47 + i)
        motif_rosette(sk, cx, cy, rr * 0.56, '#8f2f2f', center_color=GOLD, outline='#6e2024', petals=7, lw=2.5, seed=49 + i)
    return sk.finish(grain=1.0)


def wallpaper_3():
    sk = Sketch(1280, 500, scale=2)
    sk.draw.rectangle([0, 0, 1280 * 2, 500 * 2], fill=rgba('#74232f'))
    blotches(sk, (0, 0, 1280, 380), ['#8a2b38', '#5c1624', '#93323c'], 24, alpha=52, blur=26, seed=51, size=(0.06, 0.18))
    # золотой дамасский узор
    for row, y in enumerate(range(110, 390, 96)):
        for col, x in enumerate(range(30, 1300, 128)):
            cx = x + (64 if row % 2 else 0)
            if cx > 1290: continue
            colr = '#d9aa4e' if (row + col) % 2 == 0 else '#b9743d'
            # ромб-медальон
            diamond(sk, cx, y, 42, 48, (0, 0, 0, 0), outline=colr, lw=4)
            diamond(sk, cx, y, 30, 34, (0, 0, 0, 0), outline=darker(colr, 0.8), lw=3)
            motif_rosette(sk, cx, y, 23, colr, center_color='#f3d489', outline=darker(colr, 0.72), petals=6, lw=2, seed=cx + y)
            # соединительные завитки
            sk.line(catmull_rom([(cx + 44, y), (cx + 64, y - 14), (cx + 64, y - 44), (cx + 82, y - 48)], 8), colr, 4, seed=cx + y + 2, passes=1)
            sk.line(catmull_rom([(cx - 44, y), (cx - 64, y + 14), (cx - 64, y + 44), (cx - 82, y + 48)], 8), colr, 4, seed=cx + y + 3, passes=1)
    # фриз
    sk.fill_poly(rect_points(0, 86, 1280, 124), '#4f121c', outline=INK, lw=5, seed=61, hatch=('#3a0c14', 6, -30, 45, 1.4))
    sk.line([(0, 93), (1280, 93)], GOLD, 5, seed=62, passes=1)
    sk.line([(0, 117), (1280, 117)], GOLD, 5, seed=63, passes=1)
    for x in range(26, 1280, 64):
        motif_rosette(sk, x, 105, 15, GOLD, center_color='#8f2f2f', outline='#6a4a1e', petals=6, lw=2, seed=x)
    # деревянные панели-вайнскот
    sk.fill_poly(rect_points(0, 368, 1280, 500), '#4a2a1c', outline=INK, lw=5, seed=65, hatch=('#2f1a11', 8, -25, 55, 1.6))
    sk.line([(0, 380), (1280, 380)], GOLD, 6, seed=66, passes=1)
    sk.line([(0, 368), (1280, 368)], '#b47a45', 5, seed=67, passes=1)
    for x in range(34, 1280, 170):
        sk.rrect(x, 392, x + 136, 484, 8, (0, 0, 0, 0), outline='#8a5a34', lw=4, seed=x, hatch=('#2f1a11', 9, 35, 40, 1.4))
        diamond(sk, x + 68, 438, 16, 16, (0, 0, 0, 0), outline=GOLD, lw=4, seed=x + 1)
    # полка с кувшинами и блюдо на стене справа
    sk.rrect(688, 332, 782, 346, 5, '#3a2018', lw=4, seed=70)
    draw_jug(sk, 718, 334, 0.64, '#b85a34', seed=71, decorative=True)
    draw_jug(sk, 754, 334, 0.48, '#d99a4a', seed=72, decorative=True)
    for i, (cx, cy, rr) in enumerate([(1224, 178, 38), (1224, 272, 31)]):
        sk.ellipse(cx, cy, rr, rr, '#2f1a11', outline=GOLD, lw=5, seed=75 + i)
        sk.ellipse(cx, cy, rr * 0.7, rr * 0.7, '#8f2f2f', outline=GOLD_D, lw=3, seed=77 + i)
        motif_rosette(sk, cx, cy, rr * 0.56, GOLD, center_color='#7b1e2b', outline='#6a4a1e', petals=8, lw=2.5, seed=79 + i)
    return sk.finish(grain=1.0)


def wallpaper_4():
    sk = Sketch(1280, 500, scale=2)
    # шёлковый градиент
    for y in range(500):
        t = y / 499.0
        col = mix('#4a0f1f', '#8c2038', t)
        sk.draw.rectangle([0, y * 2, 1280 * 2, (y + 1) * 2 + 1], fill=rgba(col))
    # диагональные блики шёлка
    lay, d = sk.layer()
    for i, x in enumerate([-100, 260, 620, 980, 1300]):
        d.polygon(sk.pp([(x, 0), (x + 150, 0), (x - 80, 380), (x - 230, 380)]), fill=(255, 215, 180, 22))
    sk.blend(lay, blur=16)
    blotches(sk, (0, 80, 1280, 390), ['#a12a44', '#5a1226', '#b86a48'], 20, alpha=35, blur=30, seed=81, size=(0.06, 0.2))
    # крупный золотой орнамент
    for row, y in enumerate(range(134, 390, 128)):
        for col, x in enumerate(range(20, 1300, 160)):
            cx = x + (80 if row % 2 else 0)
            if cx > 1300: continue
            # лучи-ромбы вокруг
            for ang in range(0, 360, 45):
                a = math.radians(ang)
                px, py = cx + math.cos(a) * 62, y + math.sin(a) * 56
                diamond(sk, px, py, 9, 13, GOLD, outline=GOLD_D, lw=2.5, seed=cx + ang)
            diamond(sk, cx, y, 44, 46, '#6a1628', outline=GOLD, lw=5, seed=cx + y, hatch=(GOLD_D, 6, -35, 45, 1.5))
            motif_rosette(sk, cx, y, 29, GOLD, center_color='#2f6b56', outline='#73501f', petals=8, lw=2.5, seed=cx + y + 9)
            sk.ellipse(cx, y, 7, 7, GOLD_L, outline=None, seed=cx)
            # соединительные линии
            sk.line(catmull_rom([(cx + 46, y), (cx + 80, y), (cx + 96, y - 30), (cx + 80, y - 64)], 8), GOLD, 4, seed=cx + 3, passes=1)
            sk.line(catmull_rom([(cx - 46, y), (cx - 80, y), (cx - 96, y + 30), (cx - 80, y + 64)], 8), GOLD, 4, seed=cx + 4, passes=1)
    # богатый фриз
    sk.fill_poly(rect_points(0, 84, 1280, 126), '#2a4a3a', outline=INK, lw=5, seed=91, hatch=('#173024', 6, -30, 50, 1.4))
    sk.line([(0, 92), (1280, 92)], GOLD, 6, seed=92, passes=1)
    sk.line([(0, 118), (1280, 118)], GOLD, 6, seed=93, passes=1)
    sk.line([(0, 86), (1280, 86)], GOLD_L, 2, seed=94, passes=1)
    for x in range(28, 1280, 72):
        motif_rosette(sk, x, 105, 17, GOLD, center_color='#8c2038', outline='#5a3a14', petals=8, lw=2, seed=x)
        diamond(sk, x + 36, 105, 8, 9, GOLD_L, outline='#5a3a14', lw=2, seed=x + 1)
    # панели красного дерева с позолотой
    sk.fill_poly(rect_points(0, 360, 1280, 500), '#341712', outline=INK, lw=5, seed=95, hatch=('#1e0d0a', 8, -25, 55, 1.6))
    sk.line([(0, 372), (1280, 372)], GOLD, 7, seed=96, passes=1)
    sk.line([(0, 386), (1280, 386)], GOLD_D, 4, seed=97, passes=1)
    sk.line([(0, 360), (1280, 360)], '#c98a4a', 5, seed=98, passes=1)
    for x in range(30, 1280, 170):
        sk.rrect(x, 398, x + 140, 484, 10, (0, 0, 0, 0), outline=GOLD, lw=4, seed=x, hatch=('#1e0d0a', 9, 35, 40, 1.4))
        motif_rosette(sk, x + 70, 441, 24, GOLD, center_color='#7b1e2b', outline='#5a3a14', petals=8, lw=2.5, seed=x + 5)
    # золочёные кувшины на полке-нише
    sk.rrect(688, 332, 786, 348, 6, '#2a120e', outline=GOLD, lw=4, seed=100)
    draw_jug(sk, 718, 334, 0.68, '#c8872e', seed=101, decorative=True, lid=True)
    draw_jug(sk, 756, 334, 0.5, '#e0a94a', seed=102, decorative=True)
    # золотые блюда на стене
    for i, (cx, cy, rr) in enumerate([(1224, 170, 40), (1224, 268, 32)]):
        sk.ellipse(cx, cy, rr, rr, '#c8872e', outline=GOLD_L, lw=5, seed=105 + i, hatch=(GOLD_D, 6, -35, 55, 1.6))
        sk.ellipse(cx, cy, rr * 0.72, rr * 0.72, '#7b1e2b', outline='#5a3a14', lw=3, seed=107 + i)
        motif_rosette(sk, cx, cy, rr * 0.58, GOLD_L, center_color='#2f6b56', outline='#73501f', petals=8, lw=2.5, seed=109 + i)
    # золотая бахрома по верхнему краю панелей
    for x in range(8, 1280, 22):
        sk.line([(x, 378), (x, 392)], GOLD, 5, seed=111 + x, passes=1)
        sk.ellipse(x, 395, 4.5, 4.5, GOLD_L, outline=None, seed=121 + x)
    return sk.finish(grain=1.0)


# ================================================================ ПОЛ

def _plank_floor(sk, base, rows=5, h=44, tone=0.08, seed=0, glossy=False):
    rnd = random.Random(seed)
    sk.draw.rectangle([0, 0, 1280 * 2, 220 * 2], fill=rgba(base))
    for r in range(rows):
        y0 = r * h
        y1 = min(220, y0 + h)
        # горизонтальные доски
        offset = (r % 2) * 150
        x = -offset
        while x < 1280:
            w = rnd.choice([210, 260, 300])
            col = lighter(base, 1 + rnd.uniform(-tone, tone))
            sk.fill_poly(rect_points(max(0, x) + 1, y0 + 1, min(1280, x + w) - 1, y1 - 1), col, outline=None, wash=None)
            # текстура дерева
            for k in range(4):
                yy = y0 + 8 + k * 9 + rnd.uniform(-2, 2)
                pts = [(max(0, x) + 10, yy), (x + w * 0.4, yy + rnd.uniform(-3, 3)), (min(1280, x + w) - 12, yy + rnd.uniform(-2, 2))]
                if pts[0][0] < pts[2][0]:
                    sk.line(pts, darker(base, 0.82), 2.2, seed=seed + r + k + int(x), passes=1, wobble=0.4)
            if x > 0 and x < 1280:
                sk.line([(x, y0), (x, y1)], darker(base, 0.68), 3, seed=seed + int(x) + r, passes=1)
            x += w
        sk.line([(0, y0), (1280, y0)], darker(base, 0.62), 4, seed=seed + r * 7, passes=1)
    if glossy:
        lay, d = sk.layer()
        for x in [180, 540, 900, 1220]:
            d.polygon(sk.pp([(x, 0), (x + 90, 0), (x - 40, 220), (x - 130, 220)]), fill=(255, 240, 215, 26))
        sk.blend(lay, blur=10)


def floor_0():
    sk = Sketch(1280, 220, scale=2)
    _plank_floor(sk, '#96805f', rows=3, h=74, tone=0.06, seed=1)
    # швы линолеума
    for x in [320, 640, 960]:
        sk.line([(x, 0), (x + 6, 220)], '#5f503d', 4, seed=x, passes=1)
    blotches(sk, (0, 0, 1280, 220), ['#6e5f48', '#b09a75', '#857154'], 28, alpha=55, blur=18, seed=3, size=(0.04, 0.1))
    # протёртости и царапины
    rnd = random.Random(4)
    for i in range(38):
        x = rnd.uniform(20, 1260); y = rnd.uniform(10, 210)
        ln = rnd.uniform(20, 90); a = rnd.uniform(-0.4, 0.4)
        sk.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], rnd.choice(['#c2b08c', '#584a38', '#7a6a52']), rnd.uniform(3, 6), seed=10 + i, passes=1)
    # оторванный кусок линолеума
    hole = [(1030, 96), (1120, 84), (1180, 124), (1150, 180), (1062, 172), (1010, 136)]
    sk.poly(hole, '#6f6658', outline='#3f382e', lw=5, seed=50, wobble=2.5, hatch=('#4f483c', 7, -35, 65, 1.8))
    sk.line([(1016, 136), (1050, 120), (1100, 102)], '#c7b593', 8, seed=51, passes=1)  # загнувшийся край
    # мусор
    for i, (x, y) in enumerate([(820, 40), (180, 170), (640, 190), (1240, 60)]):
        sk.ellipse(x, y, 8, 5, '#7a6a52', outline=INK, lw=2.5, seed=60 + i, rot=0.4 * i)
    sk.line([(0, 0), (1280, 0)], '#4a3a2a', 6, seed=70, passes=1)
    return sk.finish(grain=1.2)


def floor_1():
    sk = Sketch(1280, 220, scale=2)
    _plank_floor(sk, '#b07a45', rows=5, h=44, tone=0.12, seed=11)
    blotches(sk, (0, 0, 1280, 220), ['#8a5a30', '#c9965a', '#6e4a2a'], 20, alpha=42, blur=16, seed=13, size=(0.04, 0.1))
    # царапины и потёртости
    rnd = random.Random(14)
    for i in range(26):
        x = rnd.uniform(20, 1260); y = rnd.uniform(10, 210)
        ln = rnd.uniform(15, 70); a = rnd.uniform(-0.3, 0.3)
        sk.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], rnd.choice(['#6e4a2a', '#d9aa72']), rnd.uniform(2.5, 4.5), seed=20 + i, passes=1)
    # пара выпавших/скрипучих плашек
    sk.poly([(760, 92), (880, 86), (900, 122), (770, 128)], '#8a5a34', outline=INK, lw=4, seed=40, wobble=1.5, hatch=('#5f3a20', 6, -30, 55, 1.4))
    return sk.finish(grain=1.1)


def floor_2():
    sk = Sketch(1280, 220, scale=2)
    _plank_floor(sk, '#cf9554', rows=4, h=55, tone=0.09, seed=21, glossy=True)
    blotches(sk, (0, 0, 1280, 220), ['#e6b577', '#b47a40'], 14, alpha=32, blur=20, seed=23, size=(0.06, 0.16))
    # аккуратный плинтус-переход у стены
    sk.fill_poly(rect_points(0, 0, 1280, 12), '#8a5a34', outline=INK, lw=4, seed=25)
    return sk.finish(grain=0.9)


def floor_3():
    sk = Sketch(1280, 220, scale=2)
    sk.draw.rectangle([0, 0, 1280 * 2, 220 * 2], fill=rgba('#e9dec8'))
    # шахматные ромбы
    rnd = random.Random(31)
    tile_w, tile_h = 120, 58
    for row in range(-1, 6):
        for col in range(-1, 13):
            cx = col * tile_w + (tile_w // 2 if row % 2 else 0)
            cy = row * tile_h + 10
            pts = [(cx, cy - tile_h / 2), (cx + tile_w / 2, cy), (cx, cy + tile_h / 2), (cx - tile_w / 2, cy)]
            fill = '#f2e8d6' if (row + col) % 2 == 0 else '#a5836c'
            sk.poly(pts, fill, outline='#8a6a54', lw=3, seed=col * 17 + row, hatch=(darker(fill, 0.82), 14, -30, 22, 1.8) if (row + col) % 2 else None)
            # мраморные прожилки на светлых плитках
            if (row + col) % 2 == 0:
                sk.line([(cx - 20, cy - 6), (cx - 4, cy + 4), (cx + 18, cy - 2)], '#cfc0a8', 2.5, seed=col + row * 3, passes=1)
    # бордюр у стены
    sk.fill_poly(rect_points(0, 0, 1280, 22), '#7a4a2f', outline=INK, lw=5, seed=40, hatch=('#55311e', 7, -20, 55, 1.6))
    sk.line([(0, 14), (1280, 14)], GOLD, 4, seed=41, passes=1)
    for x in range(24, 1280, 48):
        diamond(sk, x, 11, 10, 7, GOLD, outline='#5a3520', lw=2.5, seed=x)
    return sk.finish(grain=0.85)


def floor_4():
    sk = Sketch(1280, 220, scale=2)
    sk.draw.rectangle([0, 0, 1280 * 2, 220 * 2], fill=rgba('#efe3cc'))
    tile_w, tile_h = 100, 50
    for row in range(-1, 6):
        for col in range(-1, 15):
            cx = col * tile_w + (tile_w // 2 if row % 2 else 0)
            cy = row * tile_h + 8
            pts = [(cx, cy - tile_h / 2), (cx + tile_w / 2, cy), (cx, cy + tile_h / 2), (cx - tile_w / 2, cy)]
            kind = (row + col) % 3
            fill = ['#f7ecd8', '#e6c9b4', '#f2dcb8'][kind]
            sk.poly(pts, fill, outline=GOLD_D, lw=3, seed=col * 19 + row)
            if kind == 0:
                sk.ellipse(cx, cy, 9, 5, '#7b1e2b', outline=None, seed=col + row)
            elif kind == 1:
                sk.ellipse(cx, cy, 8, 5, '#2f6b56', outline=None, seed=col + row + 1)
            else:
                sk.ellipse(cx, cy, 7, 4, GOLD, outline=None, seed=col + row + 2)
    # большой медальон слева
    def medallion(cx, cy, rx, ry, seed):
        sk.ellipse(cx, cy, rx, ry, '#7b1e2b', outline=INK, lw=5, seed=seed, hatch=('#55121d', 8, -20, 55, 1.7))
        sk.ellipse(cx, cy, rx * 0.9, ry * 0.86, '#f3e2bf', outline=GOLD, lw=6, seed=seed + 1)
        sk.ellipse(cx, cy, rx * 0.74, ry * 0.68, '#fbf0dc', outline=GOLD_D, lw=4, seed=seed + 2)
        # лепестки-звезда
        n = 12
        cols = ['#8f2f2f', '#2f6b56', '#c8872e']
        for i in range(n):
            a = 2 * math.pi * i / n
            a2 = 2 * math.pi * (i + 0.5) / n
            p1 = (cx + math.cos(a) * rx * 0.74, cy + math.sin(a) * ry * 0.68)
            p2 = (cx + math.cos(a2) * rx * 0.36, cy + math.sin(a2) * ry * 0.34)
            p3 = (cx + math.cos(a2 + math.pi / n) * rx * 0.2, cy + math.sin(a2 + math.pi / n) * ry * 0.2)
            sk.poly([p1, p2, p3], cols[i % 3], outline=GOLD_D, lw=3.5, seed=seed + 10 + i, hatch=(darker(cols[i % 3], 0.7), 6, -30, 45, 1.4))
        sk.ellipse(cx, cy, rx * 0.2, ry * 0.2, GOLD, outline=INK, lw=4, seed=seed + 30)
        sk.ellipse(cx, cy, rx * 0.1, ry * 0.1, '#7b1e2b', outline=None, seed=seed + 31)
    medallion(360, 128, 260, 86, 100)
    medallion(985, 132, 170, 62, 200)
    # бордюр
    sk.fill_poly(rect_points(0, 0, 1280, 22), '#3a1c16', outline=INK, lw=5, seed=300, hatch=('#1e0d0a', 6, -20, 55, 1.6))
    sk.line([(0, 12), (1280, 12)], GOLD, 5, seed=301, passes=1)
    for x in range(24, 1280, 56):
        motif_rosette(sk, x, 10, 9, GOLD, center_color='#7b1e2b', outline='#5a3a14', petals=6, lw=1.8, seed=x)
    return sk.finish(grain=0.85)


# ================================================================ ПОТОЛОК

def ceiling_0():
    sk = Sketch(1280, 100, scale=2)
    sk.draw.rectangle([0, 0, 2560, 200], fill=rgba('#8d897e'))
    blotches(sk, (0, 0, 1280, 100), ['#747067', '#a49e90', '#6b665c'], 24, alpha=65, blur=14, seed=1, size=(0.05, 0.15))
    cracks = [[(120, 8), (180, 34), (160, 62), (230, 88)], [(180, 34), (240, 22), (300, 36)], [(880, 6), (930, 40), (910, 70), (980, 92)],
              [(520, 20), (560, 46), (620, 40), (650, 76)], [(1100, 30), (1140, 56), (1200, 52)]]
    for i, c in enumerate(cracks):
        sk.line(c, '#4f4b43', 4.5, seed=10 + i, passes=1)
    # отслоившаяся штукатурка
    for i, pts in enumerate([[(60, 60), (140, 48), (170, 84), (96, 96)], [(1060, 60), (1140, 50), (1180, 80), (1090, 96)], [(680, 64), (740, 58), (760, 86), (700, 94)]]):
        sk.poly(pts, '#a89f8c', outline='#514b42', lw=4, seed=20 + i, wobble=2.0, hatch=('#7d7567', 6, -30, 60, 1.5))
    sk.fill_poly(rect_points(0, 86, 1280, 100), '#5d584f', outline=None, hatch=('#413d36', 7, -20, 50, 1.6), seed=30)
    return sk.finish(grain=1.3)


def ceiling_1():
    sk = Sketch(1280, 100, scale=2)
    sk.draw.rectangle([0, 0, 2560, 200], fill=rgba('#efe7d6'))
    for y in range(100):
        col = mix('#f7f1e3', '#ddd4c0', y / 100.0)
        sk.draw.line([0, y * 2, 2560, y * 2], fill=rgba(col), width=2)
    blotches(sk, (0, 0, 1280, 100), ['#fffaf0', '#d8cfba'], 10, alpha=35, blur=16, seed=41, size=(0.05, 0.15))
    sk.line([(0, 86), (1280, 86)], '#c2b8a2', 5, seed=42, passes=1)
    sk.line([(0, 94), (1280, 94)], '#b0a58e', 4, seed=43, passes=1)
    return sk.finish(grain=0.9)


def ceiling_2():
    sk = Sketch(1280, 100, scale=2)
    sk.draw.rectangle([0, 0, 2560, 200], fill=rgba('#f6f0e2'))
    for y in range(100):
        col = mix('#fdf8ec', '#e6decd', y / 100.0)
        sk.draw.line([0, y * 2, 2560, y * 2], fill=rgba(col), width=2)
    blotches(sk, (0, 0, 1280, 70), ['#ffffff', '#e8e0d0'], 12, alpha=38, blur=16, seed=51, size=(0.05, 0.15))
    # ступенчатый карниз
    sk.fill_poly(rect_points(0, 66, 1280, 100), '#f9f4e8', outline=INK, lw=4, seed=52)
    sk.line([(0, 70), (1280, 70)], '#ffffff', 4, seed=53, passes=1)
    sk.line([(0, 80), (1280, 80)], '#b8c0c4', 5, seed=54, passes=1)
    sk.line([(0, 90), (1280, 90)], '#9aa5aa', 4, seed=55, passes=1)
    for x in range(10, 1280, 26):
        sk.rrect(x, 84, x + 15, 96, 2, '#f3ede0', outline='#8b989e', lw=2.5, seed=x, wobble=0.5)
    for x in range(0, 1280, 160):
        sk.ellipse(x, 62, 8, 8, '#f9f4e8', outline='#8b989e', lw=3, seed=x)
    return sk.finish(grain=0.85)


def ceiling_3():
    sk = Sketch(1280, 100, scale=2)
    sk.draw.rectangle([0, 0, 2560, 200], fill=rgba('#a56b3c'))
    rnd = random.Random(61)
    # доски поперёк
    for y in range(0, 100, 20):
        col = lighter('#a56b3c', 1 + rnd.uniform(-0.08, 0.08))
        sk.fill_poly(rect_points(0, y + 1, 1280, y + 19), col, outline=None)
        for k in range(3):
            yy = y + 5 + k * 5
            sk.line([(20, yy), (420, yy + rnd.uniform(-2, 2)), (860, yy), (1260, yy + rnd.uniform(-2, 2))], '#7a4a28', 2.5, seed=62 + y + k, passes=1, wobble=0.4)
        sk.line([(0, y), (1280, y)], '#5a3520', 4, seed=63 + y, passes=1)
    # тёмные балки
    for x in [110, 400, 700, 1000, 1265]:
        sk.fill_poly(rect_points(x - 16, 0, x + 16, 80), '#5a3520', outline=INK, lw=4, seed=x, hatch=('#3a2014', 6, -35, 60, 1.7))
        sk.ellipse(x, 22, 5, 5, '#2a160e', outline=None, seed=x + 1)
        sk.ellipse(x, 56, 5, 5, '#2a160e', outline=None, seed=x + 2)
    # деревянный карниз
    sk.fill_poly(rect_points(0, 78, 1280, 100), '#6b3f28', outline=INK, lw=4, seed=70, hatch=('#4a2a1c', 6, -20, 55, 1.6))
    sk.line([(0, 84), (1280, 84)], '#b47a45', 4, seed=71, passes=1)
    for x in range(12, 1280, 32):
        sk.ellipse(x, 91, 4.5, 4.5, '#c98a4a', outline='#4a2a1c', lw=2, seed=x)
    return sk.finish(grain=1.0)


def ceiling_4():
    sk = Sketch(1280, 100, scale=2)
    sk.draw.rectangle([0, 0, 2560, 200], fill=rgba('#fbf5e9'))
    for y in range(100):
        col = mix('#fffaf0', '#e9e0cf', y / 100.0)
        sk.draw.line([0, y * 2, 2560, y * 2], fill=rgba(col), width=2)
    blotches(sk, (0, 0, 1280, 70), ['#ffffff', '#f1e8d6'], 12, alpha=40, blur=16, seed=81, size=(0.05, 0.15))
    # лепной карниз с позолотой
    sk.fill_poly(rect_points(0, 58, 1280, 100), '#fdf8ee', outline=INK, lw=4, seed=82)
    sk.line([(0, 62), (1280, 62)], GOLD, 5, seed=83, passes=1)
    sk.line([(0, 72), (1280, 72)], GOLD_D, 4, seed=84, passes=1)
    sk.line([(0, 94), (1280, 94)], GOLD, 5, seed=85, passes=1)
    # расписная лента
    for x in range(18, 1280, 44):
        diamond(sk, x, 83, 17, 9, '#8f2f2f', outline=GOLD_D, lw=2.5, seed=x)
        diamond(sk, x, 83, 8, 4.5, '#2f6b56', outline=None, seed=x + 1)
        sk.ellipse(x + 22, 83, 4, 4, GOLD, outline='#7a5a24', lw=1.5, seed=x + 2)
    # лепные розетки
    for x in range(40, 1280, 160):
        motif_rosette(sk, x, 44, 22, '#fff8ec', center_color=GOLD, outline='#b9a786', petals=8, lw=2.5, seed=x + 50)
        motif_rosette(sk, x, 44, 10, GOLD_L, center_color='#8f2f2f', outline='#7a5a24', petals=6, lw=2, seed=x + 60)
    # зубчики по нижнему краю
    for x in range(6, 1280, 22):
        sk.rrect(x, 93, x + 12, 99, 2, GOLD_L, outline=GOLD_D, lw=2, seed=x, wobble=0.4)
    return sk.finish(grain=0.85)


# ================================================================ ОКНО И ДВЕРЬ

def draw_window():
    sk = Sketch(380, 330, scale=2)
    wx0, wy0, wx1, wy1 = 28, 28, 352, 270
    # вид из окна: небо
    for y in range(wy0, wy1 + 1):
        t = (y - wy0) / (wy1 - wy0)
        col = mix('#8fc6e0', '#f6ddb0', t ** 1.3)
        sk.draw.rectangle([wx0 * 2, y * 2, wx1 * 2, y * 2 + 2], fill=rgba(col))
    # солнце
    glow(sk, 300, 78, 44, 44, '#ffe9a8', 150, 8)
    sk.ellipse(300, 78, 26, 26, '#ffe08a', outline='#e0a43a', lw=4, seed=1)
    # облака
    for i, (cx, cy, s) in enumerate([(110, 74, 1.0), (230, 112, 0.7), (70, 128, 0.65)]):
        for j, (dx, dy, r) in enumerate([(-26, 4, 16), (0, -4, 22), (26, 2, 18), (8, 10, 18)]):
            sk.ellipse(cx + dx * s, cy + dy * s, r * s, r * s * 0.75, '#fff7e8', outline=None, seed=10 + i * 4 + j)
        sk.line([(cx - 46 * s, cy + 16 * s), (cx + 46 * s, cy + 16 * s)], (200, 210, 220, 140), 4, seed=20 + i, passes=1)
    # дальние горы
    far = [(28, 230), (78, 160), (118, 190), (160, 128), (205, 180), (242, 150), (290, 196), (326, 160), (352, 190), (352, 270), (28, 270)]
    sk.poly(far, '#8fa7bd', outline='#5f7488', lw=4, seed=30, smooth=False, hatch=('#6f869c', 10, -35, 45, 1.6))
    # снежные вершины
    for i, pts in enumerate([[(78, 160), (96, 178), (86, 184), (76, 176), (68, 184), (60, 176)], [(160, 128), (182, 152), (168, 160), (156, 150), (146, 160), (134, 150)], [(326, 160), (342, 174), (332, 180), (322, 172), (312, 180)]]):
        sk.poly(pts, '#fff8ec', outline='#7f93a6', lw=3, seed=40 + i, wobble=1.0)
    # ближние зелёные холмы
    hills = [(28, 218), (80, 196), (140, 210), (200, 188), (270, 210), (322, 198), (352, 212), (352, 270), (28, 270)]
    sk.poly(hills, '#7ba05a', outline='#4f6f3a', lw=4, seed=50, hatch=('#5d8242', 9, -35, 55, 1.6))
    hills2 = [(28, 242), (110, 224), (190, 240), (260, 226), (352, 242), (352, 270), (28, 270)]
    sk.poly(hills2, '#5f8a48', outline='#3f6030', lw=4, seed=51, hatch=('#416b33', 8, -35, 55, 1.6))
    # деревня: домики и кипарисы
    for i, (x, y, w, h) in enumerate([(88, 236, 26, 18), (120, 230, 22, 16), (252, 228, 24, 17)]):
        sk.rrect(x, y, x + w, y + h, 2, '#f0dfc0', lw=3, seed=60 + i)
        sk.poly([(x - 4, y), (x + w / 2, y - 13), (x + w + 4, y)], '#b8483a', lw=3, seed=64 + i)
        sk.rrect(x + w * 0.38, y + h * 0.4, x + w * 0.62, y + h, 1, '#7b4a2a', outline=None)
    for i, (x, y, h) in enumerate([(160, 244, 26), (192, 250, 22), (282, 244, 26), (64, 244, 20)]):
        sk.ellipse(x, y, 7, h * 0.6, '#356040', outline='#23432c', lw=3, seed=70 + i)
    # пара птиц
    for i, (x, y) in enumerate([(200, 100), (222, 90), (180, 86)]):
        sk.line([(x - 10, y), (x, y - 6), (x + 10, y)], '#4a3a2a', 3.5, seed=80 + i, passes=1)
    # стекло: блики
    lay, d = sk.layer()
    d.polygon(sk.pp([(wx0 + 20, wy0 + 10), (wx0 + 80, wy0 + 10), (wx0 + 20, wy0 + 130), (wx0 + 4, wy0 + 130)]), fill=(255, 255, 255, 36))
    d.polygon(sk.pp([(wx1 - 90, wy0 + 10), (wx1 - 60, wy0 + 10), (wx1 - 20, wy0 + 100), (wx1 - 40, wy0 + 100)]), fill=(255, 255, 255, 26))
    sk.blend(lay, blur=2)
    # рама
    sk.rrect(wx0, wy0, wx1, wy1, 8, (0, 0, 0, 0), outline=INK, lw=6, seed=90, wobble=0.8)
    sk.rrect(wx0 + 8, wy0 + 8, wx1 - 8, wy1 - 8, 5, (0, 0, 0, 0), outline='#fff1d6', lw=4, seed=91, wobble=0.6)
    # вертикальная перемычка
    sk.fill_poly(rect_points(184, wy0, 196, wy1), '#8a5a34', outline=INK, lw=4, seed=92)
    # наружная рама
    sk.rrect(0, 0, 380, 300, 14, (0, 0, 0, 0), outline=INK, lw=0, seed=93)
    frame_outer = [(0, 12), (12, 0), (368, 0), (380, 12), (380, 270), (392, 282), (392, 302), (380, 308), (0, 308), (-12, 302), (-12, 282), (0, 270)]
    # рисуем раму как 4 широкие доски с текстурой
    for i, (x0, y0, x1, y1) in enumerate([(0, 0, 380, 28), (0, 0, 28, 300), (352, 0, 380, 300), (0, 270, 380, 300)]):
        sk.rrect(x0, y0, x1, y1, 6, '#7a4a2f', lw=6, seed=100 + i, hatch=('#55311e', 7, -35, 55, 1.6), wobble=0.8)
    # резные уголки и гвоздики
    for i, (x, y) in enumerate([(14, 14), (366, 14), (14, 286), (366, 286)]):
        sk.ellipse(x, y, 9, 9, GOLD, lw=4, seed=110 + i)
        sk.ellipse(x, y, 3.5, 3.5, '#7a4a2f', outline=None, seed=114 + i)
    # подоконник
    sk.poly([(-14, 282), (394, 282), (404, 304), (390, 326), (-10, 326), (-24, 304)], '#a36a3d', outline=INK, lw=6, seed=120, wobble=1.0,
            hatch=('#7a4a2f', 8, -25, 55, 1.8), wash=(lighter('#a36a3d', 1.2), 40, 8))
    sk.line([(-4, 290), (388, 290)], '#d0a06a', 5, seed=121, passes=1)
    # маленький горшочек с цветком на подоконнике слева
    sk.poly([(30, 282), (34, 262), (66, 262), (70, 282)], '#c06a3f', outline=INK, lw=4, seed=130, wobble=0.8)
    sk.line([(50, 262), (48, 236), (40, 228)], '#3f7a3a', 5, seed=131, smooth=True)
    sk.line([(50, 250), (62, 232)], '#3f7a3a', 5, seed=132)
    for i, (x, y, c) in enumerate([(40, 224, '#e8788a'), (64, 228, '#f0c85a'), (48, 214, '#e8788a')]):
        for k in range(5):
            a = k * 2 * math.pi / 5
            sk.ellipse(x + math.cos(a) * 6, y + math.sin(a) * 6, 5, 5, c, outline=None, seed=140 + i * 5 + k)
        sk.ellipse(x, y, 4, 4, '#f7e2a0', outline=None, seed=145 + i)
    return sk.finish(grain=1.0)


def draw_door():
    sk = Sketch(210, 300, scale=3)
    # дверная коробка
    sk.rrect(0, 0, 210, 300, 8, '#5a3520', outline=INK, lw=6, seed=1, hatch=('#3a2014', 7, -35, 55, 1.6))
    # полотно
    sk.rrect(16, 16, 194, 298, 6, '#8a5a34', outline=INK, lw=5, seed=2, hatch=('#6b3f28', 9, -35, 45, 1.7), wash=('#b47848', 40, 10))
    # филёнки
    for i, (x0, y0, x1, y1) in enumerate([(32, 34, 178, 128), (32, 150, 100, 278), (110, 150, 178, 278)]):
        sk.rrect(x0, y0, x1, y1, 8, '#9a643b', outline=INK, lw=5, seed=10 + i, hatch=('#6b3f28', 8, 35, 45, 1.6))
        sk.rrect(x0 + 10, y0 + 10, x1 - 10, y1 - 10, 5, '#8a5a34', outline='#5a3520', lw=3, seed=15 + i, hatch=('#6b3f28', 9, -35, 40, 1.5))
    # стеклянное окошко в верхней филёнке
    sk.rrect(46, 46, 164, 116, 5, '#efd9a8', outline=INK, lw=4, seed=20, hatch=('#c8a878', 8, -35, 40, 1.4))
    sk.line([(70, 56), (86, 106)], (255, 250, 235, 160), 6, seed=21, passes=1)
    sk.line([(100, 56), (112, 94)], (255, 250, 235, 120), 5, seed=22, passes=1)
    # табличка "ОТКРЫТО"
    sk.rrect(104, 150, 168, 178, 4, '#f4e3c2', outline=INK, lw=3.5, seed=23)
    sk.text(136, 164, 'ОТКРЫТО', 11.5, '#7b1e2b', title=True)
    # ручка
    sk.ellipse(176, 204, 11, 11, GOLD, lw=4, seed=24)
    sk.rrect(170, 204, 182, 226, 4, GOLD, lw=4, seed=25)
    # порог
    sk.rrect(-4, 286, 214, 300, 4, '#4a2a1c', outline=INK, lw=4, seed=26)
    return sk.finish(grain=1.0)

# ================================================================ ЛЮСТРЫ

def _cord(sk, x, y0, y1, color='#3a2a22', lw=5, seed=0):
    sk.line([(x, y0), (x + 3, (y0 + y1) / 2), (x, y1)], color, lw, seed=seed, smooth=True, passes=1)


def _chain(sk, x, y0, y1, color='#8a6a3a', seed=0):
    y = y0
    i = 0
    while y < y1:
        sk.ellipse(x + (2 if i % 2 else -2), y + 5, 4.5, 8, color, outline=INK, lw=3, seed=seed + i)
        y += 12
        i += 1


def _bulb(sk, x, y, rx=15, ry=20, lit=True, glass='#ffe27a'):
    if lit:
        # Свечение не должно упираться в край спрайта (иначе появится видимая рамка).
        grx = rx * 3.6
        gry = min(ry * 2.7, max(10.0, y - 8.0))
        glow(sk, x, y, grx, min(gry, ry * 2.7), '#ffe08a', 90, 12)
    sk.ellipse(x, y, rx, ry, glass, outline=INK, lw=4.5, seed=int(x + y), hatch=('#e0a43a', 6, -35, 45, 1.3))
    sk.ellipse(x - rx * 0.3, y - ry * 0.35, rx * 0.3, ry * 0.25, '#fffbe0', outline=None, seed=int(x + y + 1))
    if lit:
        sk.line([(x - 4, y + 6), (x, y - 4), (x + 4, y + 5)], '#c87a2a', 3, seed=int(x + y + 2), passes=1)


def chandelier_0():
    sk = Sketch(300, 260, scale=3)
    _cord(sk, 150, 0, 136, '#4a3a2a', 5, seed=1)
    # патрон
    sk.rrect(138, 132, 162, 166, 6, '#6a5a4a', lw=5, seed=2, hatch=('#4a3a2e', 5, -35, 55, 1.3))
    # растрескавшийся патрон и пыль
    sk.line([(144, 142), (152, 150), (146, 158)], '#3a2a22', 3, seed=3, passes=1)
    _bulb(sk, 150, 188, 29, 38)
    sk.line([(130, 108), (170, 108)], '#6a5a4a', 6, seed=4, passes=1)
    return sk.finish(grain=0.9)


def chandelier_1():
    sk = Sketch(300, 260, scale=3)
    _cord(sk, 150, 0, 62, '#4a3a2a', 5, seed=1)
    sk.ellipse(150, 66, 14, 9, '#8a6a3a', lw=4, seed=2)
    # плафон-тарелка
    shade = [(112, 78), (188, 78), (226, 100), (252, 126), (242, 136), (150, 142), (58, 136), (48, 126), (74, 100)]
    sk.poly(shade, '#f3ead6', outline=INK, lw=5.5, seed=3, smooth=False, hatch=('#c9bda4', 8, -35, 50, 1.6), wobble=1.0,
            wash=('#fffaf0', 45, 10))
    sk.line([(60, 130), (150, 136), (240, 130)], '#c8872e', 5, seed=4, smooth=True, passes=1)
    for i, x in enumerate([88, 122, 156, 190, 220]):
        sk.ellipse(x, 112 + abs(x - 150) * 0.05, 5, 5, '#e7b54a', outline=INK, lw=2.5, seed=10 + i)
    _bulb(sk, 150, 158, 17, 22)
    sk.ellipse(150, 142, 34, 10, '#e0d3ba', outline=INK, lw=4, seed=20)
    return sk.finish(grain=0.9)


def chandelier_2():
    sk = Sketch(300, 260, scale=3)
    _chain(sk, 150, 0, 56, '#6a6a6a', seed=1)
    iron = '#3d3834'
    sk.ellipse(150, 62, 22, 10, iron, lw=5, seed=2, hatch=('#24201e', 5, -35, 50, 1.3))
    _cord(sk, 150, 62, 126, iron, 7, seed=3)
    # центральная чаша
    sk.poly([(112, 126), (188, 126), (172, 152), (150, 160), (128, 152)], iron, lw=5, seed=4, smooth=False, hatch=('#24201e', 6, -35, 55, 1.4))
    # изогнутые рожки
    for i, (sx, ex, ey) in enumerate([(-1, 58, 122), (1, 242, 122), (-1, 92, 164), (1, 208, 164)]):
        x_end = ex
        y_end = ey
        pts = [(150, 132), (150 + sx * 36, 150), (150 + sx * 74, 130 if y_end < 140 else 124), (x_end, y_end - 26), (x_end, y_end)]
        if ey > 140:
            pts = [(150, 138), (150 + sx * 30, 168), (150 + sx * 62, 182), (x_end, y_end + 22), (x_end, y_end)]
        sk.line(catmull_rom(pts, 12), iron, 10, seed=10 + i, passes=1)
        sk.line(catmull_rom(pts, 12), INK, 4, seed=10 + i, passes=1)
        # завиток
        sk.ellipse(x_end - sx * 20, y_end + (10 if ey < 140 else -14), 13, 9, (0, 0, 0, 0), outline=iron, lw=4, seed=20 + i)
        # чашечка и свеча
        sk.poly([(x_end - 20, y_end - 4), (x_end + 20, y_end - 4), (x_end + 12, y_end + 12), (x_end - 12, y_end + 12)], iron, lw=4.5, seed=30 + i)
        sk.rrect(x_end - 8, y_end - 34, x_end + 8, y_end - 2, 4, '#fff1d6', lw=3.5, seed=35 + i)
        _bulb(sk, x_end, y_end - 48, 12, 17)
    sk.ellipse(150, 162, 15, 17, iron, lw=5, seed=40, hatch=('#24201e', 5, -35, 50, 1.3))
    sk.ellipse(150, 188, 8, 8, iron, lw=4, seed=41)
    return sk.finish(grain=0.9)


def chandelier_3():
    sk = Sketch(300, 260, scale=3)
    bronze = '#8a5a2b'
    bronze_d = '#5e3a1a'
    _chain(sk, 150, 0, 42, '#b8862e', seed=1)
    sk.ellipse(150, 48, 28, 10, GOLD, lw=5, seed=2, hatch=(GOLD_D, 5, -35, 50, 1.3))
    # центральный стержень
    _cord(sk, 150, 48, 112, bronze, 10, seed=3)
    sk.ellipse(150, 78, 20, 14, bronze, lw=5, seed=4, hatch=(bronze_d, 5, -35, 55, 1.3))
    sk.ellipse(150, 108, 26, 13, bronze, lw=5, seed=5, hatch=(bronze_d, 5, -35, 55, 1.3))
    # пять рожков: (конец x, конец y, изгиб)
    arms = [(-104, 142, 46), (104, 142, -46), (-62, 96, 30), (62, 96, -30), (0, 68, 0)]
    for i, (ex, ey, bend) in enumerate(arms):
        x_end = 150 + ex
        y_end = ey
        if ex == 0:
            pts = [(150, 112), (150, 96), (150, 80)]
        elif abs(ex) > 80:
            sx = 1 if ex > 0 else -1
            pts = [(150, 118), (150 + sx * 30, 162), (150 + sx * 74, 164), (x_end, y_end + 24), (x_end, y_end)]
        else:
            sx = 1 if ex > 0 else -1
            pts = [(150, 100), (150 + sx * 28, 122), (150 + sx * 48, 116), (x_end, y_end + 20), (x_end, y_end)]
        sk.line(catmull_rom(pts, 12), bronze, 11, seed=10 + i, passes=1)
        sk.line(catmull_rom(pts, 12), INK, 4.5, seed=10 + i, passes=1)
        # завиток-лист
        if ex != 0:
            sx = 1 if ex > 0 else -1
            sk.ellipse(150 + sx * (abs(ex) - 34), y_end + (36 if abs(ex) > 80 else 26), 14, 10, (0, 0, 0, 0), outline=bronze, lw=4.5, seed=20 + i)
        # подсвечник с чашечкой
        sk.poly([(x_end - 24, y_end - 2), (x_end + 24, y_end - 2), (x_end + 14, y_end + 14), (x_end - 14, y_end + 14)], GOLD, lw=4.5, seed=30 + i, hatch=(GOLD_D, 5, -35, 50, 1.3))
        sk.rrect(x_end - 9, y_end - 36, x_end + 9, y_end - 2, 4, '#fff3dd', lw=3.5, seed=35 + i, hatch=('#d9c9ac', 5, 35, 45, 1.2))
        _bulb(sk, x_end, y_end - 52, 13, 18)
    # подвеска-финиал
    sk.ellipse(150, 172, 14, 16, bronze, lw=5, seed=45, hatch=(bronze_d, 5, -35, 55, 1.3))
    sk.poly([(150, 186), (160, 204), (150, 224), (140, 204)], GOLD, lw=4.5, seed=46, hatch=(GOLD_D, 4, -35, 50, 1.2))
    # хрустальные капельки на рожках
    for i, (ex, ey) in enumerate([(-82, 154), (82, 154), (-40, 108), (40, 108)]):
        sk.poly([(150 + ex, ey + 16), (150 + ex + 6, ey + 28), (150 + ex, ey + 42), (150 + ex - 6, ey + 28)], '#f4f8ff', outline='#7f95b8', lw=3, seed=50 + i)
    return sk.finish(grain=0.9)


def chandelier_4():
    sk = Sketch(300, 260, scale=3)
    gold = '#e0a83a'
    gold_d = '#9a6a1e'
    crystal = '#f2f8ff'
    crystal_b = '#8fb8d8'
    _chain(sk, 150, 0, 34, gold, seed=1)
    sk.ellipse(150, 40, 34, 11, gold, lw=5, seed=2, hatch=(gold_d, 5, -35, 50, 1.3))
    # верхний ярус
    _cord(sk, 150, 40, 86, gold, 8, seed=3)
    sk.ellipse(150, 68, 20, 12, gold, lw=5, seed=4, hatch=(gold_d, 5, -35, 50, 1.3))
    # кольца-ярусы (эллипсы)
    top_ring = (150, 114, 76, 22)
    low_ring = (150, 172, 128, 34)
    # задние дуги
    for (cx, cy, rx, ry) in (top_ring, low_ring):
        sk.stroke([(cx + math.cos(math.pi + math.pi * i / 30) * rx, cy + math.sin(math.pi + math.pi * i / 30) * ry) for i in range(31)], gold, 7, closed=False, seed=int(cy), passes=1)
        sk.stroke([(cx + math.cos(math.pi + math.pi * i / 30) * rx, cy + math.sin(math.pi + math.pi * i / 30) * ry) for i in range(31)], gold_d, 3, closed=False, seed=int(cy) + 1, passes=1)
    # центральные лучи
    for i, (ex, ey) in enumerate([(-72, 108), (72, 108), (-126, 166), (126, 166), (0, 104), (0, 168)]):
        sk.line(catmull_rom([(150, 76), (150 + ex * 0.5, 112 if abs(ex) < 100 else 150), (150 + ex, ey)], 10), gold, 7, seed=10 + i, passes=1)
        sk.line(catmull_rom([(150, 76), (150 + ex * 0.5, 112 if abs(ex) < 100 else 150), (150 + ex, ey)], 10), gold_d, 3, seed=10 + i, passes=1)
    # передние дуги колец с хрустальными бусинами
    for (cx, cy, rx, ry), n in ((top_ring, 13), (low_ring, 23)):
        arc = [(cx + math.cos(math.pi * i / 40) * rx, cy + math.sin(math.pi * i / 40) * ry) for i in range(41)]
        sk.stroke(arc, gold, 8, closed=False, seed=int(cy) + 5, passes=1)
        sk.stroke(arc, '#ffe6a0', 3, closed=False, seed=int(cy) + 6, passes=1)
        for k in range(n + 1):
            a = math.pi * k / n
            bx = cx + math.cos(a) * rx
            by = cy + math.sin(a) * ry
            sk.ellipse(bx, by, 6.5, 6.5, crystal, outline=crystal_b, lw=2.5, seed=k + int(cy))
            sk.ellipse(bx - 2, by - 2, 2, 2, '#ffffff', outline=None, seed=k)
    # свечи-лампочки на верхнем кольце (5)
    for i in range(5):
        a = math.pi * (i + 0.5) / 5
        x = top_ring[0] + math.cos(a) * top_ring[2]
        y = top_ring[1] + math.sin(a) * top_ring[3]
        sk.rrect(x - 7, y - 28, x + 7, y - 2, 4, '#fff4de', lw=3.5, seed=100 + i)
        sk.poly([(x - 15, y - 28), (x + 15, y - 28), (x + 9, y - 20), (x - 9, y - 20)], gold, lw=3.5, seed=110 + i)
        _bulb(sk, x, y - 42, 11, 15)
    # свечи на нижнем кольце (7)
    for i in range(7):
        a = math.pi * (i + 0.5) / 7
        x = low_ring[0] + math.cos(a) * low_ring[2]
        y = low_ring[1] + math.sin(a) * low_ring[3]
        sk.rrect(x - 8, y - 32, x + 8, y - 2, 4, '#fff4de', lw=3.5, seed=120 + i)
        sk.poly([(x - 17, y - 32), (x + 17, y - 32), (x + 10, y - 23), (x - 10, y - 23)], gold, lw=3.5, seed=130 + i)
        _bulb(sk, x, y - 48, 12, 17)
        # хрустальная подвеска снизу
        sk.line([(x, y + 2), (x, y + 14)], crystal_b, 3, seed=140 + i, passes=1)
        sk.poly([(x, y + 12), (x + 8, y + 26), (x, y + 44), (x - 8, y + 26)], crystal, outline=crystal_b, lw=3, seed=150 + i)
        sk.line([(x - 3, y + 20), (x - 2, y + 30)], '#ffffff', 3, seed=160 + i, passes=1)
    # центральный большой хрустальный кулон
    sk.line([(150, 86), (150, 128)], gold, 6, seed=170, passes=1)
    sk.poly([(150, 124), (172, 158), (150, 200), (128, 158)], crystal, outline=crystal_b, lw=4.5, seed=171, hatch=('#bfe0f5', 5, -35, 50, 1.4))
    sk.poly([(150, 138), (160, 158), (150, 180), (140, 158)], '#ffffff', outline=None, seed=172)
    # нижние подвески по краям
    for i, (x, y) in enumerate([(36, 190), (264, 190), (62, 204), (238, 204), (150, 214)]):
        sk.line([(x, y - 14), (x, y)], crystal_b, 3, seed=180 + i, passes=1)
        sk.poly([(x, y), (x + 8, y + 16), (x, y + 34), (x - 8, y + 16)], crystal, outline=crystal_b, lw=3, seed=185 + i)
    # искорки
    for i, (x, y, r) in enumerate([(52, 92, 10), (248, 84, 12), (102, 206, 8), (210, 218, 9), (24, 160, 7), (276, 146, 8)]):
        sk.line([(x - r, y), (x + r, y)], GOLD_L, 4, seed=190 + i, passes=1)
        sk.line([(x, y - r), (x, y + r)], GOLD_L, 4, seed=195 + i, passes=1)
        sk.ellipse(x, y, 2.5, 2.5, '#ffffff', outline=None, seed=199 + i)
    return sk.finish(grain=0.85)


# ================================================================ ШТОРЫ

def _panel_geometry(x_outer, x_inner, y0, y1, tie_y=None, tie_w=40):
    d = 1 if x_inner > x_outer else -1
    inner_bottom = x_inner + d * 8
    pts = [(x_outer, y0), (x_inner, y0)]
    if tie_y is None:
        pts += [(x_inner + d * 4, (y0 + y1) * 0.5), (inner_bottom, y1 - 8)]
    else:
        narrow = x_outer + d * tie_w
        pts += [((x_inner + narrow) * 0.5 + d * 4, y0 + (tie_y - y0) * 0.55), (narrow, tie_y - 8), (narrow + d * 2, tie_y + 8),
                ((narrow + inner_bottom) * 0.5, tie_y + (y1 - tie_y) * 0.5), (inner_bottom, y1 - 8)]
    # волнистый низ
    n = 6
    for k in range(n + 1):
        t = k / n
        x = inner_bottom + (x_outer - inner_bottom) * t
        pts.append((x, y1 + (7 if k % 2 else -2)))
    return pts


def _inner_x(x_outer, x_inner, y, y0, y1, tie_y, tie_w):
    d = 1 if x_inner > x_outer else -1
    if tie_y is None:
        t = (y - y0) / max(1, y1 - y0)
        return x_inner + d * 8 * t
    narrow = x_outer + d * tie_w
    if y <= tie_y:
        t = (y - y0) / max(1, tie_y - y0)
        return x_inner + (narrow - x_inner) * t
    t = (y - tie_y) / max(1, y1 - tie_y)
    return narrow + d * (tie_w * 0.2) + (x_inner + d * 8 - narrow - d * tie_w * 0.2) * t


def draw_curtain_panel(sk, x_outer, x_inner, y0, y1, color, tie_y=None, tie_w=42, folds=4, pattern=None,
                       fringe=None, seed=0, trim=None, outline=INK):
    pts = _panel_geometry(x_outer, x_inner, y0, y1, tie_y, tie_w)
    d = 1 if x_inner > x_outer else -1
    sk.poly(pts, color, outline=outline, lw=5.5, seed=seed, smooth=False, wobble=1.0,
            hatch=(darker(color, 0.62), 9, d * -35, 55, 1.7), wash=(lighter(color, 1.25), 40, 10))
    # узор, обрезанный по форме шторы
    if pattern:
        mask = sk.mask_poly(catmull_rom(pts, 4, closed=True))
        lay, dd = sk.layer()
        xmin, xmax = min(x_outer, x_inner) - 24, max(x_outer, x_inner) + 24
        if pattern == 'dots':
            for gy in range(int(y0) + 14, int(y1), 26):
                for gx in range(int(xmin), int(xmax), 26):
                    ox = gx + (13 if ((gy - int(y0)) // 26) % 2 else 0)
                    dd.ellipse([sk.p(ox - 4, gy - 4), sk.p(ox + 4, gy + 4)], fill=rgba('#fff4dc', 220))
        elif pattern == 'embroidery':
            col2 = trim or GOLD
            for gy in range(int(y0) + 18, int(y1), 34):
                for gx in range(int(xmin), int(xmax), 34):
                    ox = gx + (17 if ((gy - int(y0)) // 34) % 2 else 0)
                    dd.polygon(sk.pp([(ox, gy - 8), (ox + 7, gy), (ox, gy + 8), (ox - 7, gy)]), fill=rgba(col2, 200))
                    dd.ellipse([sk.p(ox - 2, gy - 2), sk.p(ox + 2, gy + 2)], fill=rgba('#7b1e2b', 220))
        elif pattern == 'brocade':
            col2 = trim or GOLD
            for gy in range(int(y0) + 10, int(y1) + 10, 46):
                for gx in range(int(xmin), int(xmax), 46):
                    ox = gx + (23 if ((gy - int(y0)) // 46) % 2 else 0)
                    dd.line([sk.p(ox - 13, gy), sk.p(ox, gy - 13), sk.p(ox + 13, gy), sk.p(ox, gy + 13), sk.p(ox - 13, gy)], fill=rgba(col2, 190), width=int(2.8 * sk.s), joint='curve')
                    dd.ellipse([sk.p(ox - 4, gy - 4), sk.p(ox + 4, gy + 4)], fill=rgba(GOLD_L, 220))
                    dd.ellipse([sk.p(ox - 1.5, gy - 1.5), sk.p(ox + 1.5, gy + 1.5)], fill=rgba('#7b1e2b', 230))
        sk.blend(lay, mask=mask)
    # вертикальные складки
    for k in range(1, folds + 1):
        t = k / (folds + 1.0)
        line1, line2 = [], []
        for y in [y0 + 4, (y0 + y1) * 0.5, y1 - 4]:
            ix = _inner_x(x_outer, x_inner, y, y0, y1, tie_y, tie_w)
            x = x_outer + (ix - x_outer) * t
            line1.append((x, y))
            line2.append((x - d * 6, y))
        sk.line(line1, darker(color, 0.58), 5, seed=seed + 10 + k, smooth=True, passes=1)
        sk.line(line2, lighter(color, 1.3), 3.5, seed=seed + 30 + k, smooth=True, passes=1)
    if trim:
        edge = []
        for k in range(9):
            y = y0 + (y1 - y0) * k / 8.0
            edge.append((_inner_x(x_outer, x_inner, y, y0, y1, tie_y, tie_w) - d * 7, y))
        sk.line(edge, trim, 7, seed=seed + 50, smooth=True, passes=1)
    if fringe:
        xa, xb = sorted([x_outer, x_inner + d * 8])
        n = max(4, int((xb - xa) / 11))
        for k in range(n + 1):
            x = xa + (xb - xa) * k / n
            y = y1 - 1 + (7 if k % 2 else -2)
            sk.line([(x, y), (x + 1, y + 15)], fringe, 4, seed=seed + 60 + k, passes=1)
            sk.ellipse(x + 1, y + 18, 4, 4.5, fringe, outline=INK, lw=2, seed=seed + 80 + k)
    return pts


def _rod(sk, x0, x1, y, color='#6b3f28', finial=GOLD, thick=11):
    sk.line([(x0, y), (x1, y)], color, thick, seed=3, passes=1)
    sk.line([(x0, y - 2), (x1, y - 2)], lighter(color, 1.3), 3, seed=4, passes=1)
    for sx, x in [(-1, x0), (1, x1)]:
        sk.ellipse(x + sx * 8, y, 12, 12, finial, outline=INK, lw=4.5, seed=5 + sx, hatch=(darker(finial, 0.65), 4, -35, 50, 1.2))
        sk.ellipse(x + sx * 22, y, 6, 6, finial, outline=INK, lw=3.5, seed=6 + sx)


def _ring(sk, x, y, color=GOLD_D):
    sk.ellipse(x, y, 8, 11, (0, 0, 0, 0), outline=color, lw=4, seed=int(x))
    sk.ellipse(x, y + 13, 5, 5, (0, 0, 0, 0), outline=color, lw=3.5, seed=int(x) + 1)


def _swag(sk, x0, x1, y_top, drop, color, trim=GOLD, fringe=True, seed=0):
    pts = [(x0, y_top), (x1, y_top), (x1, y_top + drop * 0.35)]
    mx = (x0 + x1) / 2
    pts += [(x0 + (x1 - x0) * 0.78, y_top + drop * 0.72), (x0 + (x1 - x0) * 0.62, y_top + drop * 0.9),
            (mx + (x1 - x0) * 0.08, y_top + drop), (mx, y_top + drop * 1.02), (mx - (x1 - x0) * 0.08, y_top + drop),
            (x0 + (x1 - x0) * 0.38, y_top + drop * 0.9), (x0 + (x1 - x0) * 0.22, y_top + drop * 0.72), (x0, y_top + drop * 0.35)]
    sk.poly(pts, color, outline=INK, lw=5.5, seed=seed, smooth=True, hatch=(darker(color, 0.6), 8, -35, 55, 1.6),
            wash=(lighter(color, 1.25), 40, 10), wobble=0.8)
    arc = [(x0 + (x1 - x0) * t, y_top + drop * (0.35 + 0.67 * math.sin(math.pi * t) ** 0.8)) for t in [i / 14.0 for i in range(15)]]
    sk.line(arc, trim, 6, seed=seed + 1, smooth=True, passes=1)
    if fringe:
        for k in range(3, 12):
            t = k / 14.0
            x = x0 + (x1 - x0) * t
            y = y_top + drop * (0.35 + 0.67 * math.sin(math.pi * t) ** 0.8)
            sk.line([(x, y + 4), (x, y + 16)], trim, 3.5, seed=seed + 10 + k, passes=1)
            sk.ellipse(x, y + 19, 3.5, 4, trim, outline=INK, lw=1.8, seed=seed + 20 + k)


def _tassel(sk, x, y, color=GOLD, size=1.0, seed=0, rope_to=None):
    if rope_to is not None:
        sk.line([rope_to, (x, y - 8 * size)], color, 6 * size, seed=seed, passes=1)
    sk.ellipse(x, y, 9 * size, 9 * size, color, outline=INK, lw=4 * size, seed=seed + 1, hatch=(darker(color, 0.65), 5, -35, 50, 1.3))
    skirt = [(x - 8 * size, y + 6 * size), (x + 8 * size, y + 6 * size), (x + 13 * size, y + 34 * size), (x, y + 30 * size), (x - 13 * size, y + 34 * size)]
    sk.poly(skirt, color, outline=INK, lw=4 * size, seed=seed + 2, wobble=0.7, hatch=(darker(color, 0.65), 5, -35, 55, 1.3))
    for dx in (-5, 0, 5):
        sk.line([(x + dx * size, y + 12 * size), (x + dx * 1.5 * size, y + 31 * size)], darker(color, 0.65), 2.5 * size, seed=seed + 3 + int(dx), passes=1)


def curtains_0():
    sk = Sketch(480, 400, scale=2)
    sk.line([(20, 26), (460, 26)], '#8a7a68', 7, seed=1, passes=1)
    sk.line([(30, 34), (40, 20)], '#8a7a68', 4, seed=2, passes=1)
    sk.line([(440, 34), (430, 20)], '#8a7a68', 4, seed=3, passes=1)
    # паутинка в углу
    for i, (cx, cy, r) in enumerate([(430, 32, 22), (402, 32, 15)]):
        for k in range(6):
            a = k * math.pi / 3 + 0.3
            sk.line([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)], '#c9c2b2', 2.5, seed=10 + i * 6 + k, passes=1)
        for k in range(3):
            t = k / 2.0
            x = cx - r + 2 * r * t
            sk.line([(x, cy - 8 + 10 * math.sin(math.pi * t)), (x, cy + 8 - 10 * math.sin(math.pi * t))], '#c9c2b2', 2.2, seed=20 + i * 4 + k, passes=1)
    return sk.finish(grain=0.9)


def curtains_1():
    sk = Sketch(480, 400, scale=2)
    _rod(sk, 18, 462, 26, '#8a6a4a', '#b8862e', 8)
    c = '#e6c349'
    for x in [40, 72, 96, 384, 408, 440]:
        _ring(sk, x, 27, '#b8862e')
    draw_curtain_panel(sk, 8, 116, 34, 316, c, folds=3, pattern='dots', trim='#c84a36', fringe=None, seed=31)
    draw_curtain_panel(sk, 472, 364, 34, 316, c, folds=3, pattern='dots', trim='#c84a36', fringe=None, seed=32)
    sk.poly([(6, 34), (474, 34), (470, 66), (360, 72), (240, 62), (120, 72), (10, 66)], c, outline=INK, lw=5, seed=33, wobble=1.0,
            hatch=(darker(c, 0.62), 8, -35, 50, 1.5))
    for x in range(28, 460, 44):
        sk.ellipse(x, 50 + 5 * math.sin(x * 0.05), 5, 5, '#fff4dc', outline=None, seed=x)
    _tassel(sk, 118, 70, '#c84a36', 0.55, seed=40)
    _tassel(sk, 362, 70, '#c84a36', 0.55, seed=41)
    return sk.finish(grain=0.9)


def curtains_2():
    sk = Sketch(480, 400, scale=2)
    _rod(sk, 12, 468, 26, '#7a4a2f', GOLD, 11)
    c = '#f0e2c4'
    for x in range(26, 125, 20):
        _ring(sk, x, 27)
    for x in range(355, 460, 20):
        _ring(sk, x, 27)
    draw_curtain_panel(sk, 6, 122, 32, 394, c, folds=4, pattern='embroidery', trim='#b8483a', fringe=None, seed=41)
    draw_curtain_panel(sk, 474, 358, 32, 394, c, folds=4, pattern='embroidery', trim='#b8483a', fringe=None, seed=42)
    for (x_outer, x_inner, d, seed) in [(6, 122, 1, 50), (474, 358, -1, 60)]:
        y = 352
        sk.line([(x_outer + 4, y), (x_inner - 4, y)], '#8f2f2f', 8, seed=seed, passes=1)
        sk.line([(x_outer + 4, y + 12), (x_inner - 4, y + 12)], GOLD, 6, seed=seed + 1, passes=1)
        for i in range(5):
            mx = x_outer + 14 + (x_inner - x_outer - 28) * i / 4.0
            diamond(sk, mx, y + 6, 8, 6, '#f7e2a0', outline='#8f2f2f', lw=3, seed=seed + 10 + i)
        for i in range(7):
            x = min(x_outer, x_inner) + 8 + (abs(x_inner - x_outer) - 16) * i / 6.0
            sk.line([(x, 386), (x, 399)], GOLD, 4, seed=seed + 30 + i, passes=1)
    sk.poly([(4, 32), (476, 32), (472, 58), (360, 66), (240, 54), (120, 66), (8, 58)], c, outline=INK, lw=5, seed=70, wobble=0.9,
            hatch=(darker(c, 0.68), 8, -35, 45, 1.5))
    for x in range(22, 470, 36):
        diamond(sk, x, 46, 8, 6, '#b8483a', outline=GOLD, lw=2.5, seed=80 + x)
    return sk.finish(grain=0.9)


def curtains_3():
    sk = Sketch(480, 400, scale=2)
    _rod(sk, 10, 470, 24, '#3a2018', GOLD, 13)
    c = '#7b1e2b'
    tie_y = 238
    draw_curtain_panel(sk, 4, 128, 30, 396, c, tie_y=tie_y, tie_w=48, folds=4, pattern=None, fringe=GOLD, seed=41, trim=GOLD)
    draw_curtain_panel(sk, 476, 352, 30, 396, c, tie_y=tie_y, tie_w=48, folds=4, pattern=None, fringe=GOLD, seed=42, trim=GOLD)
    for (xo, xi, seed) in [(4, 128, 50), (476, 352, 60)]:
        d = 1 if xi > xo else -1
        narrow = xo + d * 48
        mid = (xo + narrow) / 2
        sk.line(catmull_rom([(xo + d * 10, tie_y - 4), (mid, tie_y + 10), (narrow + d * 6, tie_y - 2)], 10), GOLD, 12, seed=seed, passes=1)
        sk.line(catmull_rom([(xo + d * 10, tie_y - 4), (mid, tie_y + 10), (narrow + d * 6, tie_y - 2)], 10), '#8a6a20', 4, seed=seed, passes=1)
        _tassel(sk, mid, tie_y + 20, GOLD, 0.9, seed=seed + 5, rope_to=(narrow + d * 4, tie_y + 2))
    _swag(sk, 8, 240, 28, 72, '#8c2434', GOLD, True, seed=70)
    _swag(sk, 240, 472, 28, 72, '#8c2434', GOLD, True, seed=71)
    _tassel(sk, 240, 86, GOLD, 0.85, seed=75)
    for x in range(24, 464, 26):
        sk.line([(x, 22), (x, 34)], GOLD, 4.5, seed=80 + x, passes=1)
    return sk.finish(grain=0.9)


def curtains_4():
    sk = Sketch(480, 400, scale=2)
    _rod(sk, 8, 472, 24, '#5a1a26', GOLD_L, 14)
    c = '#7b1e2b'
    draw_curtain_panel(sk, 54, 142, 38, 386, '#f0d9a0', folds=3, pattern='brocade', trim='#b8862e', fringe=GOLD, seed=31)
    draw_curtain_panel(sk, 426, 338, 38, 386, '#f0d9a0', folds=3, pattern='brocade', trim='#b8862e', fringe=GOLD, seed=32)
    tie_y = 242
    draw_curtain_panel(sk, 2, 126, 30, 397, c, tie_y=tie_y, tie_w=44, folds=4, pattern='brocade', trim=GOLD_L, fringe=GOLD_L, seed=41)
    draw_curtain_panel(sk, 478, 354, 30, 397, c, tie_y=tie_y, tie_w=44, folds=4, pattern='brocade', trim=GOLD_L, fringe=GOLD_L, seed=42)
    for (xo, xi, seed) in [(2, 126, 50), (478, 354, 60)]:
        d = 1 if xi > xo else -1
        narrow = xo + d * 44
        mid = (xo + narrow) / 2
        sk.line(catmull_rom([(xo + d * 8, tie_y - 4), (mid, tie_y + 12), (narrow + d * 8, tie_y - 2)], 10), GOLD_L, 14, seed=seed, passes=1)
        sk.line(catmull_rom([(xo + d * 8, tie_y - 4), (mid, tie_y + 12), (narrow + d * 8, tie_y - 2)], 10), '#8a5a1e', 5, seed=seed, passes=1)
        _tassel(sk, mid, tie_y + 24, GOLD, 1.05, seed=seed + 5, rope_to=(narrow + d * 6, tie_y + 4))
    _swag(sk, 4, 178, 26, 62, '#8f2536', GOLD, True, seed=70)
    _swag(sk, 176, 304, 26, 76, '#8f2536', GOLD, True, seed=71)
    _swag(sk, 302, 476, 26, 62, '#8f2536', GOLD, True, seed=72)
    _tassel(sk, 176, 82, GOLD_L, 0.8, seed=75)
    _tassel(sk, 302, 82, GOLD_L, 0.8, seed=76)
    crown = [(36, 30), (52, 8), (98, 22), (150, 4), (204, 20), (240, 6), (276, 20), (330, 4), (382, 22), (428, 8), (444, 30)]
    sk.poly(crown, '#5a1a26', outline=INK, lw=5, seed=80, smooth=False, wobble=0.8, hatch=(GOLD_D, 6, -35, 50, 1.5))
    sk.line([(38, 28), (98, 20), (150, 12), (204, 18), (240, 12), (276, 18), (330, 12), (382, 20), (442, 28)], GOLD_L, 5, seed=81, smooth=True, passes=1)
    for i, x in enumerate([70, 128, 186, 240, 294, 352, 410]):
        motif_rosette(sk, x, 22, 11, GOLD, center_color='#8f2536', outline='#6a4a1e', petals=6, lw=2, seed=90 + i)
    for x in range(30, 456, 24):
        sk.line([(x, 30), (x, 44)], GOLD, 4, seed=100 + x, passes=1)
        sk.ellipse(x, 47, 4.5, 4.5, GOLD_L, outline='#6a4a1e', lw=2, seed=110 + x)
    return sk.finish(grain=0.9)


# ================================================================ МЕБЕЛЬ

BASE_Y = 216


def _floor_shadow(sk, cx, rx, ry=14, a=62):
    sk.ellipse(cx, BASE_Y, rx, ry, (40, 25, 18, a), outline=None, seed=1)


def _plastic_chair(sk, x, seat_y, base_y, color='#c9d4d2', seed=0):
    dark = darker(color, 0.62)
    # задние ножки
    for sx in (-1, 1):
        sk.line([(x + sx * 30, seat_y + 6), (x + sx * 36, base_y)], dark, 9, seed=seed + sx, passes=1)
        sk.line([(x + sx * 30, seat_y + 6), (x + sx * 36, base_y)], INK, 3.5, seed=seed + sx, passes=1)
    # спинка
    back = [(x - 31, seat_y - 84), (x + 31, seat_y - 84), (x + 37, seat_y - 10), (x - 37, seat_y - 10)]
    sk.poly(back, color, outline=INK, lw=5, seed=seed + 1, smooth=True, hatch=(dark, 6, -35, 55, 1.5), wash=('#eef4f2', 40, 6))
    # прорези в спинке
    for k, bx in enumerate([x - 17, x, x + 17]):
        sk.rrect(bx - 5, seat_y - 70, bx + 5, seat_y - 28, 5, '#6f7b7a', outline=INK, lw=3, seed=seed + 10 + k)
    # сиденье
    seat = [(x - 40, seat_y - 8), (x + 40, seat_y - 8), (x + 34, seat_y + 16), (x - 34, seat_y + 16)]
    sk.poly(seat, lighter(color, 1.12), outline=INK, lw=5, seed=seed + 2, hatch=(dark, 6, -35, 50, 1.5))
    # передние ножки
    for sx in (-1, 1):
        sk.line([(x + sx * 31, seat_y + 12), (x + sx * 38, base_y)], color, 11, seed=seed + 3 + sx, passes=1)
        sk.line([(x + sx * 31, seat_y + 12), (x + sx * 38, base_y)], INK, 4, seed=seed + 3 + sx, passes=1)
    # грязь и потёртости
    sk.line([(x - 22, seat_y - 76), (x - 14, seat_y - 60)], '#8a8f8c', 3, seed=seed + 5, passes=1)
    sk.line([(x + 6, seat_y + 4), (x + 18, seat_y + 8)], '#8a8f8c', 3, seed=seed + 6, passes=1)
    sk.ellipse(x - 10, seat_y + 2, 8, 4, '#9a8f7c', outline=None, seed=seed + 7)  # пятнышко


def furniture_0():
    sk = Sketch(660, 230, scale=2)
    for cx, seed in [(160, 10), (490, 100)]:
        _floor_shadow(sk, cx, 122, 15)
        _plastic_chair(sk, cx - 88, 158, BASE_Y - 2, '#c9d4d2', seed)
        _plastic_chair(sk, cx + 88, 158, BASE_Y - 2, '#c9d4d2', seed + 20)
        # шаткая пластиковая ножка-крестовина
        sk.ellipse(cx, BASE_Y - 2, 62, 12, '#7f8a88', outline=INK, lw=4.5, seed=seed + 40)
        sk.rrect(cx - 12, 150, cx + 12, 204, 6, '#aab5b3', lw=5, seed=seed + 41, hatch=('#7f8a88', 5, -35, 55, 1.4))
        # столешница
        sk.ellipse(cx, 140, 94, 30, '#d6dcd8', outline=INK, lw=5.5, seed=seed + 42, hatch=('#9aa5a2', 8, -30, 52, 1.6),
                   wash=('#f5f7f4', 40, 8))
        sk.ellipse(cx, 136, 94, 28, '#e4e8e3', outline=INK, lw=5, seed=seed + 43)
        sk.ellipse(cx, 136, 80, 21, '#edf0eb', outline='#b8c0bc', lw=3, seed=seed + 44)
        # грязные разводы и крошки
        for k, (dx, dy, rx, ry) in enumerate([(-34, -4, 22, 8), (28, 6, 18, 6), (4, -10, 14, 5), (46, -8, 9, 4)]):
            sk.ellipse(cx + dx, 136 + dy, rx, ry, '#b7ae97', outline=None, seed=seed + 50 + k)
        # кетчуп и салфетница
        sk.rrect(cx + 34, 96, cx + 52, 128, 6, '#c84a36', lw=4, seed=seed + 60)
        sk.rrect(cx + 41, 88, cx + 45, 98, 2, '#e7b54a', lw=3, seed=seed + 61)
        sk.rrect(cx - 46, 108, cx - 18, 130, 3, '#8a8f8c', lw=4, seed=seed + 62)
        sk.poly([(cx - 44, 108), (cx - 30, 84), (cx - 18, 108)], '#f7f1e3', lw=3.5, seed=seed + 63)
    return sk.finish(grain=1.0)


def _stool_cheap(sk, x, seat_y, base_y, wood, seed=0):
    dk = darker(wood, 0.6)
    for sx in (-1, 1):
        sk.line([(x + sx * 24, seat_y + 10), (x + sx * 32, base_y)], dk, 9, seed=seed + sx, passes=1)
        sk.line([(x + sx * 24, seat_y + 10), (x + sx * 32, base_y)], INK, 3.8, seed=seed + sx, passes=1)
        sk.line([(x + sx * 28, seat_y + 44), (x + sx * 24, seat_y + 14)], wood, 5, seed=seed + 2 + sx, passes=1)  # перекладина
    seat = [(x - 34, seat_y - 10), (x + 34, seat_y - 10), (x + 30, seat_y + 12), (x - 30, seat_y + 12)]
    sk.poly(seat, wood, outline=INK, lw=5, seed=seed + 4, hatch=(dk, 6, -35, 55, 1.5), wobble=1.6)
    sk.line([(x - 24, seat_y - 2), (x + 18, seat_y + 2)], dk, 3, seed=seed + 5, passes=1)


def furniture_1():
    sk = Sketch(660, 230, scale=2)
    wood = '#c79a62'
    dk = darker(wood, 0.6)
    for cx, seed in [(160, 200), (490, 300)]:
        _floor_shadow(sk, cx, 122, 15)
        _stool_cheap(sk, cx - 86, 160, BASE_Y - 2, wood, seed)
        _stool_cheap(sk, cx + 86, 160, BASE_Y - 2, wood, seed + 20)
        # простой деревянный стол на четырёх ножках
        for sx in (-1, 1):
            sk.line([(cx + sx * 66, 142), (cx + sx * 74, BASE_Y)], dk, 10, seed=seed + 40 + sx, passes=1)
            sk.line([(cx + sx * 66, 142), (cx + sx * 74, BASE_Y)], INK, 4, seed=seed + 40 + sx, passes=1)
        # царга
        sk.fill_poly(rect_points(cx - 74, 138, cx + 74, 152), darker(wood, 0.85), outline=INK, lw=4, seed=seed + 44)
        top = [(cx - 80, 118), (cx + 80, 118), (cx + 92, 144), (cx - 92, 144)]
        sk.poly(top, wood, outline=INK, lw=5.5, seed=seed + 45, wobble=1.8, hatch=(dk, 8, -30, 58, 1.7), wash=(lighter(wood, 1.2), 40, 8))
        sk.line([(cx - 72, 126), (cx + 60, 124)], dk, 3, seed=seed + 46, passes=1)
        sk.line([(cx - 44, 136), (cx + 70, 134)], dk, 2.5, seed=seed + 47, passes=1)
        # кружка и тарелка с хлебом
        sk.rrect(cx - 34, 94, cx - 10, 122, 5, '#d9d2c2', lw=4, seed=seed + 50)
        sk.line(catmull_rom([(cx - 10, 102), (cx + 2, 106), (cx - 10, 116)], 8), INK, 4, seed=seed + 51, passes=1)
        sk.ellipse(cx + 30, 124, 26, 9, '#f3e6cc', lw=3.5, seed=seed + 52)
        sk.ellipse(cx + 30, 120, 16, 6, '#d99a4a', lw=3, seed=seed + 53)
    return sk.finish(grain=1.0)


def _chair_wood(sk, x, seat_y, base_y, wood, cushion=None, tall=False, seed=0):
    dk = darker(wood, 0.58)
    top_y = seat_y - (104 if tall else 82)
    # задние ножки (продолжение спинки)
    for sx in (-1, 1):
        sk.line([(x + sx * 28, top_y + 8), (x + sx * 30, seat_y - 8), (x + sx * 36, base_y)], dk, 10, seed=seed + sx, passes=1)
        sk.line([(x + sx * 28, top_y + 8), (x + sx * 30, seat_y - 8), (x + sx * 36, base_y)], INK, 3.8, seed=seed + sx, passes=1)
    # спинка: рама
    frame = [(x - 32, seat_y - 12), (x - 34, top_y + 18), (x - 24, top_y), (x + 24, top_y), (x + 34, top_y + 18), (x + 32, seat_y - 12)]
    sk.poly(frame, wood, outline=INK, lw=5.5, seed=seed + 2, smooth=True, hatch=(dk, 7, -35, 52, 1.6), wobble=1.0)
    # внутренняя филёнка / подушка
    inner = [(x - 20, seat_y - 24), (x - 21, top_y + 24), (x, top_y + 14), (x + 21, top_y + 24), (x + 20, seat_y - 24)]
    if cushion:
        sk.poly(inner, cushion, outline=INK, lw=4.5, seed=seed + 3, smooth=True, hatch=(darker(cushion, 0.6), 7, -35, 55, 1.5))
        for (dx, dy) in [(-8, 24), (8, 24), (-8, 48), (8, 48), (0, 36)]:
            sk.ellipse(x + dx, top_y + 24 + dy, 3, 3, GOLD, outline=INK, lw=1.8, seed=seed + 10 + int(dx + dy))
    else:
        sk.poly(inner, darker(wood, 0.86), outline=dk, lw=4, seed=seed + 3, smooth=True, hatch=(dk, 7, -35, 45, 1.5))
        for k in range(3):
            sk.line([(x - 10 + k * 10, top_y + 18), (x - 10 + k * 10, seat_y - 26)], dk, 4, seed=seed + 20 + k, passes=1)
    # верхняя перекладина с резьбой
    sk.rrect(x - 36, top_y - 4, x + 36, top_y + 14, 6, wood, lw=5, seed=seed + 4, hatch=(dk, 6, -35, 50, 1.5))
    if tall:
        motif_rosette(sk, x, top_y + 4, 11, GOLD if cushion else lighter(wood, 1.2), center_color=dk, outline=INK, petals=6, lw=2, seed=seed + 30)
    # сиденье
    seat = [(x - 39, seat_y - 8), (x + 39, seat_y - 8), (x + 34, seat_y + 14), (x - 34, seat_y + 14)]
    if cushion:
        sk.poly(seat, cushion, outline=INK, lw=5, seed=seed + 5, smooth=True, hatch=(darker(cushion, 0.6), 6, -35, 55, 1.5))
        sk.line([(x - 32, seat_y + 10), (x + 32, seat_y + 10)], GOLD, 4, seed=seed + 6, passes=1)
    else:
        sk.poly(seat, lighter(wood, 1.1), outline=INK, lw=5, seed=seed + 5, hatch=(dk, 6, -35, 50, 1.5), wobble=1.0)
    # передние ножки
    for sx in (-1, 1):
        sk.line([(x + sx * 28, seat_y + 10), (x + sx * 38, base_y)], wood, 11, seed=seed + 7 + sx, passes=1)
        sk.line([(x + sx * 28, seat_y + 10), (x + sx * 38, base_y)], INK, 4, seed=seed + 7 + sx, passes=1)
        sk.line([(x + sx * 32, seat_y + 38), (x + sx * 28, seat_y + 12)], lighter(wood, 1.2), 4, seed=seed + 9 + sx, passes=1)


def furniture_2():
    sk = Sketch(660, 230, scale=2)
    wood = '#b97a42'
    dk = darker(wood, 0.58)
    for cx, seed in [(160, 400), (490, 500)]:
        _floor_shadow(sk, cx, 122, 15)
        _chair_wood(sk, cx - 88, 160, BASE_Y - 2, wood, None, False, seed)
        _chair_wood(sk, cx + 88, 160, BASE_Y - 2, wood, None, False, seed + 30)
        # точеные ножки стола
        for sx in (-1, 1):
            leg_x = cx + sx * 62
            sk.rrect(leg_x - 8, 142, leg_x + 8, BASE_Y - 4, 5, dk, lw=4.5, seed=seed + 40 + sx, hatch=('#6b3f22', 5, -35, 55, 1.4))
            sk.ellipse(leg_x, 160, 13, 8, wood, lw=4, seed=seed + 42 + sx)
            sk.ellipse(leg_x, 190, 11, 7, wood, lw=4, seed=seed + 44 + sx)
        # царга с филёнкой
        sk.poly([(cx - 74, 138), (cx + 74, 138), (cx + 68, 158), (cx - 68, 158)], darker(wood, 0.82), lw=5, seed=seed + 46, hatch=('#6b3f22', 6, -20, 50, 1.4))
        # столешница
        top = [(cx - 82, 116), (cx + 82, 116), (cx + 94, 140), (cx - 94, 140)]
        sk.poly(top, wood, outline=INK, lw=5.5, seed=seed + 47, hatch=(dk, 8, -30, 55, 1.7), wash=(lighter(wood, 1.25), 45, 8), wobble=0.8)
        sk.line([(cx - 80, 122), (cx + 78, 120)], lighter(wood, 1.3), 4, seed=seed + 48, passes=1)
        sk.line([(cx - 54, 132), (cx + 62, 130)], dk, 3, seed=seed + 49, passes=1)
        # дорожка-раннер
        sk.poly([(cx - 28, 104), (cx + 28, 104), (cx + 36, 139), (cx - 34, 139)], '#f3e4c4', outline=INK, lw=4, seed=seed + 50, hatch=('#d4b88a', 6, -30, 45, 1.3))
        for k in range(3):
            sk.ellipse(cx, 112 + k * 10, 7, 4, '#b8483a', outline=None, seed=seed + 52 + k)
        # ваза с цветком
        sk.poly([(cx - 12, 104), (cx - 7, 128), (cx + 7, 128), (cx + 12, 104)], '#7fa8b8', lw=4, seed=seed + 55, wobble=0.8)
        sk.line([(cx, 104), (cx - 4, 78), (cx + 6, 64)], '#3f7a3a', 5, seed=seed + 56, smooth=True)
        sk.ellipse(cx - 12, 84, 11, 5, '#4f8f3a', lw=3, seed=seed + 57, rot=-0.6)
        for k in range(6):
            a = k * math.pi / 3
            sk.ellipse(cx + 8 + math.cos(a) * 8, 60 + math.sin(a) * 8, 6.5, 6.5, '#e8788a', lw=2.5, seed=seed + 60 + k)
        sk.ellipse(cx + 8, 60, 5, 5, '#f5d24a', outline=None, seed=seed + 67)
        # тарелки и приборы
        for sx in (-1, 1):
            px = cx + sx * 54
            sk.ellipse(px, 132, 24, 8, '#fff6e6', lw=3.5, seed=seed + 70 + sx)
            sk.ellipse(px, 131, 15, 5, '#f3e2c2', outline='#c9b08a', lw=2.5, seed=seed + 72 + sx)
            sk.line([(px + sx * 28, 120), (px + sx * 31, 138)], '#8a8a8a', 3.5, seed=seed + 74 + sx, passes=1)
    return sk.finish(grain=1.0)


def _chair_carved(sk, x, seat_y, base_y, wood, cushion, seed=0, gold=GOLD):
    dk = darker(wood, 0.55)
    top_y = seat_y - 112
    # изогнутые задние ножки
    for sx in (-1, 1):
        sk.line(catmull_rom([(x + sx * 28, top_y + 14), (x + sx * 32, seat_y - 12), (x + sx * 40, base_y - 2)], 10), wood, 12, seed=seed + sx, passes=1)
        sk.line(catmull_rom([(x + sx * 28, top_y + 14), (x + sx * 32, seat_y - 12), (x + sx * 40, base_y - 2)], 10), INK, 4.2, seed=seed + sx, passes=1)
    # резная спинка: рама с завитками
    frame = [(x - 36, seat_y - 10), (x - 38, top_y + 30), (x - 28, top_y + 8), (x, top_y - 4), (x + 28, top_y + 8), (x + 38, top_y + 30), (x + 36, seat_y - 10)]
    sk.poly(frame, wood, outline=INK, lw=5.5, seed=seed + 2, smooth=True, hatch=(dk, 7, -35, 55, 1.6), wobble=0.8, wash=(lighter(wood, 1.2), 35, 8))
    # мягкая спинка с пуговицами
    inner = [(x - 24, seat_y - 22), (x - 25, top_y + 32), (x, top_y + 20), (x + 25, top_y + 32), (x + 24, seat_y - 22)]
    sk.poly(inner, cushion, outline=INK, lw=4.5, seed=seed + 3, smooth=True, hatch=(darker(cushion, 0.6), 7, -35, 55, 1.5))
    for dy in (20, 44, 68):
        for dx in (-10, 10):
            sk.ellipse(x + dx, top_y + 20 + dy, 3.5, 3.5, gold, outline=INK, lw=2, seed=seed + 10 + dy + dx)
    # резной гребень
    sk.ellipse(x, top_y + 4, 26, 13, wood, lw=5, seed=seed + 4, hatch=(dk, 5, -35, 55, 1.4))
    motif_rosette(sk, x, top_y + 2, 12, gold, center_color=dk, outline=INK, petals=8, lw=2, seed=seed + 30)
    # подлокотники-завитки
    for sx in (-1, 1):
        sk.line(catmull_rom([(x + sx * 34, seat_y - 48), (x + sx * 48, seat_y - 44), (x + sx * 48, seat_y - 26), (x + sx * 36, seat_y - 22)], 10), wood, 10, seed=seed + 40 + sx, passes=1)
        sk.line(catmull_rom([(x + sx * 34, seat_y - 48), (x + sx * 48, seat_y - 44), (x + sx * 48, seat_y - 26), (x + sx * 36, seat_y - 22)], 10), INK, 4, seed=seed + 40 + sx, passes=1)
        sk.ellipse(x + sx * 49, seat_y - 34, 7, 7, gold, outline=INK, lw=2.5, seed=seed + 42 + sx)
    # сиденье с подушкой и золотой окантовкой
    seat = [(x - 42, seat_y - 10), (x + 42, seat_y - 10), (x + 37, seat_y + 16), (x - 37, seat_y + 16)]
    sk.poly(seat, cushion, outline=INK, lw=5, seed=seed + 5, smooth=True, hatch=(darker(cushion, 0.6), 6, -35, 55, 1.5))
    sk.line([(x - 34, seat_y + 11), (x + 34, seat_y + 11)], gold, 5, seed=seed + 6, passes=1)
    # резные передние ножки
    for sx in (-1, 1):
        leg = catmull_rom([(x + sx * 30, seat_y + 12), (x + sx * 42, seat_y + 34), (x + sx * 32, seat_y + 52), (x + sx * 40, base_y - 2)], 10)
        sk.line(leg, wood, 13, seed=seed + 7 + sx, passes=1)
        sk.line(leg, INK, 4.5, seed=seed + 7 + sx, passes=1)
        sk.ellipse(x + sx * 40, base_y - 2, 10, 6, wood, lw=4, seed=seed + 9 + sx)


def _candle(sk, x, base_y, h=36, s=1.0, seed=0):
    sk.rrect(x - 7 * s, base_y - h * s, x + 7 * s, base_y, 4 * s, '#fff1d6', lw=4 * s, seed=seed, hatch=('#d9c4a0', 5, 35, 45, 1.3))
    sk.poly([(x - 13 * s, base_y - h * s), (x + 13 * s, base_y - h * s), (x + 8 * s, base_y - h * s - 8 * s), (x - 8 * s, base_y - h * s - 8 * s)], GOLD, lw=3.5 * s, seed=seed + 1)
    _bulb(sk, x, base_y - h * s - 16 * s, 9 * s, 13 * s)


def furniture_3():
    sk = Sketch(660, 230, scale=2)
    wood = '#5e3520'
    cush = '#8f2f33'
    dk = darker(wood, 0.55)
    for cx, seed in [(160, 600), (490, 700)]:
        _floor_shadow(sk, cx, 126, 15)
        _chair_carved(sk, cx - 90, 160, BASE_Y - 2, wood, cush, seed)
        _chair_carved(sk, cx + 90, 160, BASE_Y - 2, wood, cush, seed + 40)
        # резной стол: столешница, царга, витые ножки
        for sx in (-1, 1):
            lx = cx + sx * 64
            leg = catmull_rom([(lx, 142), (lx + sx * 5, 162), (lx, 182), (lx + sx * 4, BASE_Y - 2)], 10)
            sk.line(leg, wood, 16, seed=seed + 80 + sx, passes=1)
            sk.line(leg, INK, 5, seed=seed + 80 + sx, passes=1)
            sk.ellipse(lx, 164, 12, 8, wood, lw=4, seed=seed + 82 + sx)
            sk.ellipse(lx, 186, 11, 7, wood, lw=4, seed=seed + 83 + sx)
            sk.ellipse(lx + sx * 4, BASE_Y - 2, 12, 7, GOLD, lw=4, seed=seed + 84 + sx)
        apron = [(cx - 76, 138), (cx + 76, 138), (cx + 68, 160), (cx + 40, 154), (cx, 164), (cx - 40, 154), (cx - 68, 160)]
        sk.poly(apron, darker(wood, 0.82), outline=INK, lw=5, seed=seed + 86, hatch=(dk, 6, -25, 55, 1.5), wobble=0.8)
        motif_rosette(sk, cx, 147, 11, GOLD, center_color=cush, outline=INK, petals=8, lw=2, seed=seed + 87)
        top = [(cx - 86, 112), (cx + 86, 112), (cx + 98, 138), (cx - 98, 138)]
        sk.poly(top, wood, outline=INK, lw=5.5, seed=seed + 88, hatch=(dk, 8, -30, 58, 1.7), wash=(lighter(wood, 1.3), 40, 8), wobble=0.8)
        # золотая кромка
        sk.line([(cx - 94, 134), (cx + 94, 134)], GOLD, 4.5, seed=seed + 89, passes=1)
        sk.line([(cx - 84, 116), (cx + 84, 114)], lighter(wood, 1.4), 3.5, seed=seed + 90, passes=1)
        # бордовая дорожка с золотом
        sk.poly([(cx - 27, 100), (cx + 27, 100), (cx + 34, 137), (cx - 34, 137)], '#8f2f33', outline=INK, lw=4, seed=seed + 91, hatch=('#5e1a20', 6, -30, 50, 1.4))
        sk.line([(cx - 22, 104), (cx - 28, 133)], GOLD, 4, seed=seed + 92, passes=1)
        sk.line([(cx + 22, 104), (cx + 28, 133)], GOLD, 4, seed=seed + 93, passes=1)
        for k in range(3):
            diamond(sk, cx, 110 + k * 10, 7, 5, GOLD, outline='#5a3a14', lw=2, seed=seed + 94 + k)
        # глиняный кувшин и свеча
        draw_jug(sk, cx - 42, 128, 0.34, '#b85a34', seed=seed + 100, decorative=True)
        _candle(sk, cx + 46, 122, 26, 0.85, seed=seed + 110)
        # тарелки
        for sx in (-1, 1):
            px = cx + sx * 68
            sk.ellipse(px, 124, 21, 7, '#fff6e6', lw=3.5, seed=seed + 120 + sx)
            sk.ellipse(px, 123, 13, 5, '#f3e2c2', outline='#c9b08a', lw=2.5, seed=seed + 122 + sx)
    return sk.finish(grain=0.95)


def _chair_velvet(sk, x, seat_y, base_y, velvet, gold=GOLD, seed=0):
    dk = darker(velvet, 0.55)
    top_y = seat_y - 118
    # задняя золочёная рама спинки
    outer = [(x - 40, seat_y - 8), (x - 44, top_y + 28), (x - 28, top_y + 4), (x, top_y - 10), (x + 28, top_y + 4), (x + 44, top_y + 28), (x + 40, seat_y - 8)]
    sk.poly(outer, gold, outline=INK, lw=5.5, seed=seed + 1, smooth=True, hatch=(GOLD_D, 7, -35, 55, 1.6), wobble=0.8, wash=('#fff0b0', 45, 8))
    # бархатная стёганая спинка
    inner = [(x - 29, seat_y - 20), (x - 32, top_y + 30), (x - 20, top_y + 14), (x, top_y + 6), (x + 20, top_y + 14), (x + 32, top_y + 30), (x + 29, seat_y - 20)]
    sk.poly(inner, velvet, outline=INK, lw=4.5, seed=seed + 2, smooth=True, hatch=(dk, 7, -35, 55, 1.5), wash=(lighter(velvet, 1.35), 50, 8))
    for dy in (20, 42, 64):
        for dx in (-12, 0, 12):
            if abs(dx) == 12 and dy == 20: continue
            sk.ellipse(x + dx, top_y + 16 + dy, 4, 4, gold, outline=INK, lw=2, seed=seed + 10 + dy + dx)
    # декоративные завитки на раме
    for sx in (-1, 1):
        sk.ellipse(x + sx * 42, top_y + 34, 9, 12, GOLD_L, outline=INK, lw=3, seed=seed + 20 + sx)
    sk.ellipse(x, top_y - 2, 18, 12, gold, outline=INK, lw=4.5, seed=seed + 22, hatch=(GOLD_D, 5, -35, 50, 1.3))
    motif_rosette(sk, x, top_y - 2, 9, '#7b1e2b', center_color=GOLD_L, outline=INK, petals=6, lw=2, seed=seed + 23)
    # сиденье: бархат с золотой окантовкой
    seat = [(x - 46, seat_y - 10), (x + 46, seat_y - 10), (x + 40, seat_y + 16), (x - 40, seat_y + 16)]
    sk.poly(seat, velvet, outline=INK, lw=5.5, seed=seed + 3, smooth=True, hatch=(dk, 6, -35, 55, 1.5), wash=(lighter(velvet, 1.3), 45, 8))
    sk.line([(x - 38, seat_y + 10), (x + 38, seat_y + 10)], gold, 5, seed=seed + 4, passes=1)
    # золочёные ножки
    for sx in (-1, 1):
        leg = catmull_rom([(x + sx * 32, seat_y + 12), (x + sx * 44, seat_y + 32), (x + sx * 34, seat_y + 46), (x + sx * 42, base_y - 2)], 10)
        sk.line(leg, gold, 13, seed=seed + 5 + sx, passes=1)
        sk.line(leg, INK, 4.5, seed=seed + 5 + sx, passes=1)
        sk.ellipse(x + sx * 42, base_y - 2, 11, 6, gold, lw=4, seed=seed + 7 + sx, hatch=(GOLD_D, 4, -35, 50, 1.2))
    # подлокотники
    for sx in (-1, 1):
        arm = catmull_rom([(x + sx * 38, seat_y - 42), (x + sx * 54, seat_y - 40), (x + sx * 54, seat_y - 18), (x + sx * 40, seat_y - 14)], 10)
        sk.line(arm, gold, 11, seed=seed + 30 + sx, passes=1)
        sk.line(arm, INK, 4, seed=seed + 30 + sx, passes=1)
        sk.ellipse(x + sx * 48, seat_y - 40, 12, 7, velvet, outline=INK, lw=3.5, seed=seed + 32 + sx)


def furniture_4():
    sk = Sketch(660, 230, scale=2)
    velvet = '#8f2038'
    for cx, seed in [(160, 800), (490, 900)]:
        _floor_shadow(sk, cx, 130, 16)
        _chair_velvet(sk, cx - 92, 160, BASE_Y - 2, velvet, GOLD, seed)
        _chair_velvet(sk, cx + 92, 160, BASE_Y - 2, velvet, GOLD, seed + 50)
        # золотая крестовина-основание
        sk.ellipse(cx, BASE_Y - 2, 84, 14, '#c8872e', outline=INK, lw=5, seed=seed + 100, hatch=(GOLD_D, 6, -25, 55, 1.6))
        sk.ellipse(cx, BASE_Y - 6, 64, 9, GOLD_L, outline=GOLD_D, lw=3, seed=seed + 101)
        # витая золотая ножка-колонна
        col = [(cx - 12, 142), (cx - 18, 158), (cx - 10, 174), (cx - 20, 190), (cx - 14, BASE_Y - 10), (cx + 14, BASE_Y - 10), (cx + 20, 190), (cx + 10, 174), (cx + 18, 158), (cx + 12, 142)]
        sk.poly(col, GOLD, outline=INK, lw=5, seed=seed + 102, hatch=(GOLD_D, 6, -35, 58, 1.6), wash=(GOLD_L, 45, 6), smooth=False)
        for yy in (158, 180, 198):
            sk.ellipse(cx, yy, 18, 8, GOLD_L, outline=INK, lw=3.5, seed=seed + 110 + yy)
        # мраморная столешница с золотым ободом
        sk.ellipse(cx, 140, 98, 30, '#b8862e', outline=INK, lw=5.5, seed=seed + 120, hatch=(GOLD_D, 6, -25, 55, 1.6))
        sk.ellipse(cx, 135, 96, 27, '#f6efdf', outline=INK, lw=5, seed=seed + 121, hatch=('#d8cbb4', 9, -35, 35, 1.5), wash=('#ffffff', 50, 8))
        for k, pts in enumerate([[(cx - 68, 130), (cx - 30, 122), (cx + 6, 134), (cx + 40, 126)], [(cx - 20, 144), (cx + 20, 138), (cx + 62, 144)], [(cx - 50, 142), (cx - 16, 132)]]):
            sk.line(catmull_rom(pts, 8), '#b9a88e', 3, seed=seed + 125 + k, passes=1)
        # золотая кайма по краю
        sk.stroke(ellipse_points(cx, 135, 86, 22, n=48), GOLD, 3.5, closed=True, seed=seed + 130, passes=1)
        # дорожка-раннер с золотой бахромой
        # канделябр с тремя свечами (слева)
        cand_x = cx - 44
        sk.rrect(cand_x - 24, 124, cand_x + 24, 134, 5, GOLD, lw=4, seed=seed + 140, hatch=(GOLD_D, 4, -35, 50, 1.3))
        sk.line(catmull_rom([(cand_x, 128), (cand_x - 18, 118), (cand_x - 22, 104)], 8), GOLD, 7, seed=seed + 141, passes=1)
        sk.line(catmull_rom([(cand_x, 128), (cand_x + 18, 118), (cand_x + 22, 104)], 8), GOLD, 7, seed=seed + 142, passes=1)
        sk.line(catmull_rom([(cand_x, 128), (cand_x - 18, 118), (cand_x - 22, 104)], 8), INK, 3, seed=seed + 141, passes=1)
        sk.line(catmull_rom([(cand_x, 128), (cand_x + 18, 118), (cand_x + 22, 104)], 8), INK, 3, seed=seed + 142, passes=1)
        _candle(sk, cand_x - 22, 106, 18, 0.68, seed=seed + 145)
        _candle(sk, cand_x, 124, 22, 0.72, seed=seed + 148)
        _candle(sk, cand_x + 22, 106, 18, 0.68, seed=seed + 151)
        # тарелки с золотой каёмкой, приборы и бокалы
        for sx in (-1, 1):
            px = cx + sx * 62
            sk.ellipse(px, 132, 24, 8, '#fffaf0', outline=INK, lw=3.5, seed=seed + 160 + sx)
            sk.ellipse(px, 131, 20, 6, (0, 0, 0, 0), outline=GOLD, lw=2.5, seed=seed + 162 + sx)
            sk.ellipse(px, 131, 12, 4, '#f3e2c2', outline='#c9b08a', lw=2, seed=seed + 164 + sx)
            # бокал
            gx = px + sx * 24
            sk.line([(gx, 122), (gx, 110)], '#e8e0d0', 4, seed=seed + 166 + sx, passes=1)
            sk.poly([(gx - 7, 100), (gx + 7, 100), (gx + 5, 112), (gx - 5, 112)], '#8e2438', outline=INK, lw=3, seed=seed + 168 + sx)
            sk.line([(gx, 100), (gx, 92)], '#e8e0d0', 3, seed=seed + 170 + sx, passes=1)
        # ваза с розами в центре
        sk.poly([(cx - 10, 108), (cx - 6, 127), (cx + 6, 127), (cx + 10, 108)], GOLD, outline=INK, lw=4, seed=seed + 180, wobble=0.7)
        sk.line([(cx, 108), (cx - 5, 86), (cx + 4, 72)], '#3f7a3a', 5, seed=seed + 181, smooth=True)
        sk.ellipse(cx - 11, 94, 10, 5, '#4f8f3a', lw=3, seed=seed + 182, rot=-0.6)
        sk.ellipse(cx + 8, 96, 10, 5, '#4f8f3a', lw=3, seed=seed + 183, rot=0.6)
        for (fx, fy, colr) in [(cx + 4, 68, '#c42f4a'), (cx - 8, 80, '#f0a0b8'), (cx + 14, 84, '#c42f4a')]:
            sk.ellipse(fx, fy, 11, 10, colr, outline=INK, lw=3.5, seed=seed + fx, hatch=(darker(colr, 0.6), 4, -35, 55, 1.3))
            sk.line(catmull_rom([(fx - 5, fy), (fx, fy - 4), (fx + 5, fy)], 6), darker(colr, 0.65), 3, seed=seed + fy, passes=1)
    return sk.finish(grain=0.9)


# ================================================================ СБОРКА И ПРЕВЬЮ

def build_all(root):
    out = os.path.join(root, 'art', 'hall')
    os.makedirs(out, exist_ok=True)
    groups = {
        'wallpaper': [wallpaper_0, wallpaper_1, wallpaper_2, wallpaper_3, wallpaper_4],
        'floor': [floor_0, floor_1, floor_2, floor_3, floor_4],
        'ceiling': [ceiling_0, ceiling_1, ceiling_2, ceiling_3, ceiling_4],
        'chandelier': [chandelier_0, chandelier_1, chandelier_2, chandelier_3, chandelier_4],
        'curtains': [curtains_0, curtains_1, curtains_2, curtains_3, curtains_4],
        'furniture': [furniture_0, furniture_1, furniture_2, furniture_3, furniture_4],
    }
    for name, funcs in groups.items():
        for i, fn in enumerate(funcs):
            img = fn()
            img.save(os.path.join(out, f'{name}_{i}.png'))
            print(f'  {name}_{i}.png')
    draw_window().save(os.path.join(out, 'window.png'))
    draw_door().save(os.path.join(out, 'door.png'))
    print('hall layers done')


def preview_all(root):
    out = os.path.join(root, 'art-source', 'preview')
    os.makedirs(out, exist_ok=True)
    # превью обоев/пола/потолка/люстр/штор/мебели
    sheets = {
        'preview_wallpapers.png': [wallpaper_0(), wallpaper_1(), wallpaper_2(), wallpaper_3(), wallpaper_4()],
        'preview_floors.png': [floor_0(), floor_1(), floor_2(), floor_3(), floor_4()],
        'preview_chandeliers.png': [chandelier_0(), chandelier_1(), chandelier_2(), chandelier_3(), chandelier_4()],
        'preview_curtains.png': [curtains_0(), curtains_1(), curtains_2(), curtains_3(), curtains_4()],
        'preview_furniture.png': [furniture_0(), furniture_1(), furniture_2(), furniture_3(), furniture_4()],
        'preview_window_door.png': [draw_window(), draw_door()],
    }
    for fname, imgs in sheets.items():
        if fname == 'preview_wallpapers.png':
            sheet = Image.new('RGBA', (640 * 2, 250 * 3), (247, 232, 202, 255))
            for i, im in enumerate(imgs):
                sheet.alpha_composite(im.resize((640, 250), Image.LANCZOS), ((i % 2) * 640, (i // 2) * 250))
        elif fname == 'preview_floors.png':
            sheet = Image.new('RGBA', (1280, 110 * 5), (247, 232, 202, 255))
            for i, im in enumerate(imgs):
                sheet.alpha_composite(im.resize((640, 110), Image.LANCZOS), ((i % 2) * 640, (i // 2) * 110))
        elif fname == 'preview_chandeliers.png':
            sheet = Image.new('RGBA', (300 * 5, 260), (247, 232, 202, 255))
            for i, im in enumerate(imgs):
                sheet.alpha_composite(im, (i * 300, 0))
        elif fname == 'preview_curtains.png':
            sheet = Image.new('RGBA', (480 * 3, 400 * 2), (247, 232, 202, 255))
            for i, im in enumerate(imgs):
                sheet.alpha_composite(im, ((i % 3) * 480, (i // 3) * 400))
        elif fname == 'preview_furniture.png':
            sheet = Image.new('RGBA', (660 * 2, 230 * 3), (247, 232, 202, 255))
            for i, im in enumerate(imgs):
                sheet.alpha_composite(im, ((i % 2) * 660, (i // 2) * 230))
        else:
            sheet = Image.new('RGBA', (380 + 210, 330), (247, 232, 202, 255))
            sheet.alpha_composite(imgs[0], (0, 0))
            sheet.alpha_composite(imgs[1], (380, 20))
        sheet.save(os.path.join(out, fname))
    # сводные сцены зала: уровень 0 и уровень 4
    for lvl in (0, 2, 4):
        scene = Image.new('RGBA', (1280, 720), (247, 232, 202, 255))
        scene.alpha_composite([wallpaper_0, wallpaper_1, wallpaper_2, wallpaper_3, wallpaper_4][lvl](), (0, 0))
        scene.alpha_composite([floor_0, floor_1, floor_2, floor_3, floor_4][lvl](), (0, 500))
        scene.alpha_composite([ceiling_0, ceiling_1, ceiling_2, ceiling_3, ceiling_4][lvl](), (0, 0))
        scene.alpha_composite(draw_window(), (60, 110))
        scene.alpha_composite(draw_door(), (488, 205))
        scene.alpha_composite([curtains_0, curtains_1, curtains_2, curtains_3, curtains_4][lvl](), (10, 70))
        scene.alpha_composite([chandelier_0, chandelier_1, chandelier_2, chandelier_3, chandelier_4][lvl](), (610, 30))
        scene.alpha_composite([furniture_0, furniture_1, furniture_2, furniture_3, furniture_4][lvl](), (55, 495))
        scene.save(os.path.join(out, f'hall_lvl{lvl}.png'))
    print('hall previews done')


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        build_all(root)
    else:
        preview_all(root)
