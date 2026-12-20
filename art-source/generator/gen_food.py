# -*- coding: utf-8 -*-
"""Иконки блюд и напитков, а также переиспользуемые функции рисования еды."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(__file__))
from sketchkit import *
from PIL import Image

CHEESE_GOLD = '#f5d47a'
DOUGH = '#f0d6a4'
DOUGH_D = '#c79a62'
GOLDEN = '#dc9a46'


def shadow(sk, cx, cy, rx, ry, a=60):
    sk.ellipse(cx, cy, rx, ry, (50, 30, 20, a), outline=None, seed=1)


def draw_plate(sk, cx, cy, rx, ry, rim='#7b1e2b', body='#fff1d6', pattern=True):
    shadow(sk, cx, cy + ry * 0.25, rx * 0.95, ry * 0.7)
    sk.ellipse(cx, cy + 6, rx, ry, '#e7d6b4', lw=6, seed=3)
    sk.ellipse(cx, cy, rx, ry, body, lw=6, seed=4, hatch=('#c9b08a', 10, -35, 38, 1.6))
    sk.ellipse(cx, cy + 3, rx * 0.76, ry * 0.7, '#fff8e8', outline='#d5b98a', lw=4, seed=5)
    if pattern:
        for i in range(22):
            t = 2 * math.pi * i / 22
            x = cx + math.cos(t) * rx * 0.88
            y = cy + math.sin(t) * ry * 0.88
            sk.ellipse(x, y, rx * 0.028, ry * 0.036, rim, outline=None, seed=10 + i)


def draw_steam(sk, cx, cy, s=1.0, seed=0, color='#fffaf0'):
    rnd = random.Random(seed)
    for i, dx in enumerate([-34, 4, 40]):
        pts = []
        x0 = cx + dx * s
        for k in range(5):
            pts.append((x0 + math.sin(k * 1.4 + i) * 10 * s + (k * 3 * s), cy - k * 18 * s))
        lay, d = sk.layer()
        d.line(sk.pp(catmull_rom(pts, 10)), fill=(255, 250, 240, 150), width=int(8 * s * sk.s), joint='curve')
        sk.blend(lay, blur=0.8)


def draw_khinkali(sk, cx, cy, s=1.0, seed=0, detail=2):
    """Одна хинкали: мешочек с защипами и хвостиком."""
    body = [
        (cx, cy - 50 * s), (cx + 11 * s, cy - 34 * s), (cx + 32 * s, cy - 21 * s), (cx + 46 * s, cy + 3 * s),
        (cx + 41 * s, cy + 31 * s), (cx + 22 * s, cy + 47 * s), (cx, cy + 51 * s),
        (cx - 22 * s, cy + 47 * s), (cx - 41 * s, cy + 31 * s), (cx - 46 * s, cy + 3 * s),
        (cx - 32 * s, cy - 21 * s), (cx - 11 * s, cy - 34 * s)
    ]
    sk.poly(body, DOUGH, outline=INK, lw=5.5 * max(0.8, s), smooth=True, seed=seed,
            hatch=(DOUGH_D, 8 * max(0.7, s), -35, 60, 1.7 * max(0.7, s)), wobble=1.0,
            wash=(lighter(DOUGH, 1.15), 35, 10))
    # защипы-складки, сходящиеся к хвостику
    fold_col = '#8f6a42'
    for i, dx in enumerate([-34, -22, -10, 2, 14, 26, 36]):
        end_y = cy - 2 * s + abs(dx) * 0.18 * s
        mid_x = cx + dx * 0.62 * s
        pts = [(cx + dx * 0.08 * s, cy - 42 * s), (mid_x + dx * 0.08 * s, cy - 24 * s), (cx + dx * 0.92 * s, end_y)]
        sk.line(pts, fold_col, 3.0 * max(0.7, s), smooth=True, seed=seed + 10 + i, passes=1)
    # хвостик
    sk.poly([(cx - 9 * s, cy - 44 * s), (cx - 3 * s, cy - 62 * s), (cx + 9 * s, cy - 48 * s), (cx + 3 * s, cy - 58 * s)],
            DOUGH, outline=INK, lw=5 * max(0.8, s), seed=seed + 3, smooth=False)
    # блик
    sk.line([(cx - 24 * s, cy + 16 * s), (cx - 28 * s, cy + 30 * s)], (255, 250, 235, 140), 4 * s, seed=seed + 4, passes=1)


def draw_khinkali_icon():
    sk = Sketch(320, 320, scale=3)
    draw_steam(sk, 160, 105, 1.0, seed=4)
    draw_plate(sk, 160, 222, 140, 74)
    # задний ряд
    draw_khinkali(sk, 108, 166, 0.86, seed=21)
    draw_khinkali(sk, 212, 162, 0.86, seed=22)
    # передний ряд
    draw_khinkali(sk, 136, 206, 0.98, seed=23)
    draw_khinkali(sk, 194, 200, 0.95, seed=24)
    # зелень и перец
    for i, (x, y, a) in enumerate([(86, 228, 20), (232, 234, -30), (160, 258, 5), (116, 262, 40), (208, 262, -20)]):
        sk.ellipse(x, y, 11, 5, '#4f8f3a', lw=3, seed=30 + i, rot=math.radians(a))
    for i, (x, y) in enumerate([(174, 250), (150, 240), (220, 246), (98, 244), (190, 264)]):
        sk.ellipse(x, y, 3.5, 3.5, '#2e1c15', outline=None, seed=40 + i)
    return sk.finish()


def draw_hachapuri_boat(sk, cx, cy, s=1.0, toppings=True, seed=0):
    # лодочка из теста
    crust = [
        (cx - 132 * s, cy - 22 * s), (cx - 110 * s, cy + 26 * s), (cx - 64 * s, cy + 62 * s), (cx, cy + 72 * s),
        (cx + 64 * s, cy + 62 * s), (cx + 110 * s, cy + 26 * s), (cx + 132 * s, cy - 22 * s),
        (cx + 118 * s, cy - 42 * s), (cx + 64 * s, cy - 30 * s), (cx, cy - 26 * s), (cx - 64 * s, cy - 30 * s),
        (cx - 118 * s, cy - 42 * s)
    ]
    sk.poly(crust, GOLDEN, outline=INK, lw=6 * max(0.8, s), smooth=True, seed=seed + 1,
            hatch=('#a56624', 9 * max(0.7, s), -35, 65, 1.8 * max(0.7, s)), wobble=1.2,
            wash=(lighter(GOLDEN, 1.18), 40, 12))
    # подрумяненные пятна на бортиках
    for i, (dx, dy) in enumerate([(-104, -20), (-84, 20), (-44, 46), (44, 46), (84, 20), (104, -20)]):
        sk.ellipse(cx + dx * s, cy + dy * s, 13 * s, 8 * s, '#b8742c', outline=None, seed=seed + 10 + i)
    # начинка внутри
    inner = ellipse_points(cx, cy - 6 * s, 96 * s, 30 * s, n=48, wobble=0.03, seed=seed + 2)
    inner = [(x, y + 10 * s) for x, y in inner]
    sk.poly(inner, CHEESE_GOLD, outline='#a56f2c', lw=4 * max(0.8, s), seed=seed + 2,
            hatch=('#d9a94e', 7 * max(0.7, s), -25, 55, 1.5 * max(0.7, s)), smooth=True)
    # сырные пузырьки
    for i, (dx, dy, r) in enumerate([(-64, -2, 9), (-42, 8, 6), (58, 0, 10), (38, 12, 6), (-12, 18, 7)]):
        sk.ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.6 * s, '#f9e6a4', outline='#c99a3f', lw=3, seed=seed + 20 + i)
    if toppings:
        # яйцо в центре
        white = [(cx - 48 * s, cy - 10 * s), (cx - 26 * s, cy - 27 * s), (cx + 4 * s, cy - 22 * s), (cx + 36 * s, cy - 26 * s),
                 (cx + 52 * s, cy - 6 * s), (cx + 30 * s, cy + 12 * s), (cx - 8 * s, cy + 15 * s), (cx - 38 * s, cy + 10 * s)]
        sk.poly(white, '#fffaf0', outline='#c9ad7a', lw=4 * max(0.8, s), smooth=True, seed=seed + 30)
        sk.ellipse(cx + 2 * s, cy - 6 * s, 19 * s, 15 * s, '#f3b336', lw=4.5 * max(0.8, s), seed=seed + 31,
                   hatch=('#d68e22', 5 * max(0.7, s), -35, 50, 1.5 * max(0.7, s)))
        sk.ellipse(cx - 4 * s, cy - 11 * s, 6 * s, 4 * s, '#ffe08a', outline=None, seed=seed + 32)
        # кусочек масла
        butter = [(cx + 38 * s, cy - 18 * s), (cx + 64 * s, cy - 24 * s), (cx + 72 * s, cy - 8 * s), (cx + 46 * s, cy - 2 * s)]
        sk.poly(butter, '#ffe27a', outline='#b8862e', lw=4 * max(0.8, s), seed=seed + 33)
        sk.line([(cx + 46 * s, cy - 4 * s), (cx + 52 * s, cy + 12 * s)], '#ffe27a', 8 * s, seed=seed + 34, passes=1)
    # зелень
    for i, (dx, dy) in enumerate([(-70, -18), (72, -8), (-34, -20), (30, 16)]):
        sk.ellipse(cx + dx * s, cy + dy * s, 7 * s, 3.5 * s, '#4f8f3a', lw=2.5, seed=seed + 40 + i, rot=math.radians(20 * i))


def draw_hachapuri_adjar_icon():
    sk = Sketch(320, 320, scale=3)
    draw_steam(sk, 160, 106, 0.95, seed=8)
    draw_plate(sk, 160, 224, 146, 66)
    draw_hachapuri_boat(sk, 160, 176, 1.0, True, seed=50)
    return sk.finish()


def draw_hachapuri_round(sk, cx, cy, s=1.0, seed=0, sliced=True):
    rx, ry = 122 * s, 92 * s
    # основа
    pts = ellipse_points(cx, cy, rx, ry, n=72, wobble=0.035, seed=seed + 1)
    sk.poly(pts, GOLDEN, outline=INK, lw=6 * max(0.8, s), seed=seed + 1,
            hatch=('#a56624', 9 * max(0.7, s), -35, 62, 1.8 * max(0.7, s)), wobble=0.8,
            wash=(lighter(GOLDEN, 1.2), 45, 12))
    # румяные пятна
    for i, (dx, dy, r) in enumerate([(-60, -35, 22), (-20, -55, 18), (35, -45, 24), (70, -10, 20), (-80, 10, 18), (10, 10, 26), (-35, 42, 20), (55, 44, 16)]):
        sk.ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.55 * s, '#b9752c', outline=None, seed=seed + 10 + i)
    # масляный блик
    sk.line(catmull_rom([(cx - 74 * s, cy - 28 * s), (cx - 42 * s, cy - 54 * s), (cx + 2 * s, cy - 62 * s)], 8), (255, 240, 190, 170), 7 * s, seed=seed + 2, passes=1)
    # надрез и вынутый кусочек с сыром
    if sliced:
        # разрез
        sk.line([(cx - 4 * s, cy + 6 * s), (cx + 48 * s, cy - 48 * s)], INK, 5 * s, seed=seed + 3, passes=1)
        sk.line([(cx - 4 * s, cy + 6 * s), (cx + 76 * s, cy + 6 * s)], INK, 5 * s, seed=seed + 4, passes=1)
        # треугольный кусочек справа
        slice_pts = [(cx + 44 * s, cy + 2 * s), (cx + 134 * s, cy - 6 * s), (cx + 96 * s, cy + 62 * s), (cx + 50 * s, cy + 24 * s)]
        sk.poly(slice_pts, GOLDEN, outline=INK, lw=5.5 * s, seed=seed + 5, smooth=True,
                hatch=('#a56624', 7 * s, 30, 62, 1.6 * s))
        # сыр внутри кусочка
        cheese = [(cx + 58 * s, cy + 20 * s), (cx + 122 * s, cy - 2 * s), (cx + 100 * s, cy + 36 * s)]
        sk.poly(cheese, '#f7dc86', outline='#b9862e', lw=4 * s, seed=seed + 6, smooth=True,
                hatch=('#d9b452', 5 * s, -20, 50, 1.4 * s))
        # тянущаяся сырная ниточка
        for i, off in enumerate([(0, -10), (4, 2), (-2, 12)]):
            pts = catmull_rom([(cx + 46 * s, cy + 14 * s), (cx + 30 * s, cy + (10 + off[1]) * s), (cx + 14 * s, cy + (12 + off[1] * 0.5) * s)], 8)
            sk.line(pts, '#f7dc86', 7 * s, seed=seed + 20 + i, passes=1)
            sk.line(pts, '#b9862e', 2.5 * s, seed=seed + 23 + i, passes=1)
    # зелень
    for i, (dx, dy) in enumerate([(-46, -8), (18, -22), (24, 48)]):
        sk.ellipse(cx + dx * s, cy + dy * s, 9 * s, 4 * s, '#4f8f3a', lw=3, seed=seed + 30 + i, rot=math.radians(25 * i))


def draw_hachapuri_imeruli_icon():
    sk = Sketch(320, 320, scale=3)
    draw_steam(sk, 140, 110, 0.95, seed=18)
    draw_plate(sk, 160, 232, 148, 62)
    draw_hachapuri_round(sk, 144, 174, 0.92, seed=70, sliced=True)
    return sk.finish()


def draw_soup_bowl(sk, cx, cy, s=1.0, soup_color='#b5482d', seed=0, clay='#b8663a'):
    # тень
    shadow(sk, cx, cy + 58 * s, 122 * s, 28 * s)
    # подставка-блюдце
    sk.ellipse(cx, cy + 52 * s, 106 * s, 26 * s, '#7b3a24', lw=6 * s, seed=seed + 1)
    # тело миски
    bowl = [(cx - 126 * s, cy - 28 * s), (cx - 114 * s, cy + 28 * s), (cx - 66 * s, cy + 66 * s), (cx, cy + 76 * s),
            (cx + 66 * s, cy + 66 * s), (cx + 114 * s, cy + 28 * s), (cx + 126 * s, cy - 28 * s)]
    sk.poly(bowl, clay, outline=INK, lw=6 * s, seed=seed + 2, smooth=True,
            hatch=(darker(clay, 0.6), 9 * s, -35, 65, 1.8 * s), wash=(lighter(clay, 1.2), 40, 10))
    # орнамент на миске
    for i in range(9):
        t = -0.82 + i * 0.205
        x = cx + math.sin(t * 2.4) * 90 * s
        y = cy + 32 * s + math.cos(t * 2.4) * 14 * s
        sk.ellipse(x, y, 7 * s, 9 * s, '#f0c76a', lw=3 * s, seed=seed + 10 + i)
    # бульон
    rim = ellipse_points(cx, cy - 28 * s, 124 * s, 38 * s, n=64, wobble=0.02, seed=seed + 3)
    sk.poly(rim, clay, outline=INK, lw=6 * s, seed=seed + 3)
    soup = ellipse_points(cx, cy - 24 * s, 106 * s, 28 * s, n=64, wobble=0.02, seed=seed + 4)
    sk.poly(soup, soup_color, outline='#7a2c1e', lw=4 * s, seed=seed + 4,
            hatch=(darker(soup_color, 0.7), 7 * s, -30, 45, 1.5 * s))
    # рис, мясо, зелень, ткемали
    for i, (dx, dy, r, c) in enumerate([(-48, -30, 8, '#fff0cf'), (-18, -18, 7, '#fff0cf'), (24, -32, 8, '#fff0cf'), (52, -22, 7, '#fff0cf'), (-60, -16, 6, '#fff0cf'), (4, -36, 6, '#fff0cf'),
                                        (-20, -28, 17, '#8a4b36'), (-28, -22, 13, '#a45a42'), (36, -22, 8, '#4f8f3a'), (10, -14, 7, '#4f8f3a'), (62, -32, 9, '#8f2f45'), (-42, -40, 7, '#8f2f45')]):
        sk.ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.62 * s, c, lw=3, seed=seed + 20 + i)
    # пар
    draw_steam(sk, cx - 8 * s, cy - 64 * s, 1.0 * s, seed=seed + 5)
    # ложка деревянная
    sk.line([(cx + 66 * s, cy - 18 * s), (cx + 118 * s, cy - 90 * s)], '#9a6335', 13 * s, seed=seed + 6, passes=1)
    sk.line([(cx + 66 * s, cy - 18 * s), (cx + 118 * s, cy - 90 * s)], INK, 4 * s, seed=seed + 6, passes=1)
    sk.ellipse(cx + 58 * s, cy - 12 * s, 17 * s, 11 * s, '#b47840', lw=4 * s, seed=seed + 7, rot=-0.6)


def draw_kharcho_icon():
    sk = Sketch(320, 320, scale=3)
    draw_soup_bowl(sk, 154, 178, 1.12, '#b5482d', seed=120)
    return sk.finish()


def draw_lobio_pot(sk, cx, cy, s=1.0, seed=0):
    shadow(sk, cx, cy + 60 * s, 112 * s, 26 * s)
    clay = '#8a4a32'
    # ручки горшочка
    for i, sx in enumerate([-1, 1]):
        sk.ellipse(cx + sx * 104 * s, cy + 2 * s, 28 * s, 24 * s, clay, lw=6 * s, seed=seed + 1 + i,
                   hatch=(darker(clay, 0.6), 6 * s, -30, 60, 1.6 * s))
        sk.ellipse(cx + sx * 104 * s, cy + 2 * s, 13 * s, 10 * s, (0, 0, 0, 0), outline=None)
        # внутреннее отверстие ручки
        sk.ellipse(cx + sx * 105 * s, cy + 2 * s, 12 * s, 10 * s, '#3a2018', outline=INK, lw=4 * s, seed=seed + 3 + i)
    pot = [(cx - 98 * s, cy - 28 * s), (cx - 102 * s, cy + 22 * s), (cx - 74 * s, cy + 62 * s), (cx, cy + 72 * s),
           (cx + 74 * s, cy + 62 * s), (cx + 102 * s, cy + 22 * s), (cx + 98 * s, cy - 28 * s)]
    sk.poly(pot, clay, outline=INK, lw=6 * s, seed=seed + 5, smooth=True,
            hatch=(darker(clay, 0.58), 9 * s, -35, 66, 1.8 * s), wash=(lighter(clay, 1.25), 45, 10))
    # ободок
    rim = ellipse_points(cx, cy - 28 * s, 100 * s, 32 * s, n=64, wobble=0.02, seed=seed + 6)
    sk.poly(rim, '#a35a3c', outline=INK, lw=6 * s, seed=seed + 6)
    stew = ellipse_points(cx, cy - 26 * s, 84 * s, 23 * s, n=64, wobble=0.02, seed=seed + 7)
    sk.poly(stew, '#7c3a2c', outline='#4a2118', lw=4 * s, seed=seed + 7)
    # фасоль, зелень, орехи
    rnd = random.Random(seed)
    for i in range(18):
        a = rnd.random() * 6.28
        r = math.sqrt(rnd.random()) * 0.82
        x = cx + math.cos(a) * 76 * s * r
        y = cy - 27 * s + math.sin(a) * 19 * s * r
        col = rnd.choice(['#b45a45', '#9a3f38', '#c97a55', '#8f3b3b'])
        sk.ellipse(x, y, 8 * s, 5 * s, col, lw=2.5, seed=seed + 20 + i, rot=rnd.random() * 3)
    for i in range(5):
        x = cx + (-56 + i * 27) * s
        y = cy - 34 * s + (i % 2) * 8 * s
        sk.ellipse(x, y, 8 * s, 4 * s, '#4f8f3a', lw=2.5, seed=seed + 45 + i, rot=-0.4 + i * 0.2)
    for i, (dx, dy) in enumerate([(-22, -32), (36, -18)]):
        sk.ellipse(cx + dx * s, cy + dy * s, 9 * s, 7 * s, '#e3c08a', lw=3, seed=seed + 55 + i)
    # пар
    draw_steam(sk, cx - 8 * s, cy - 64 * s, 1.0 * s, seed=seed + 8)


def draw_lobio_icon():
    sk = Sketch(320, 320, scale=3)
    draw_lobio_pot(sk, 160, 184, 1.18, seed=140)
    return sk.finish()


def draw_pkhali_ball(sk, cx, cy, r, color, seed=0, garnish=True):
    pts = ellipse_points(cx, cy, r, r * 0.86, n=48, wobble=0.05, seed=seed)
    sk.poly(pts, color, outline=INK, lw=5.5, seed=seed, hatch=(darker(color, 0.55), 6, -35, 65, 1.6),
            wash=(lighter(color, 1.2), 40, 8))
    # крошка зелени/орехов
    rnd = random.Random(seed + 5)
    for i in range(7):
        a = rnd.random() * 6.28
        rr = rnd.random() * r * 0.62
        x = cx + math.cos(a) * rr
        y = cy + math.sin(a) * rr * 0.8
        col = rnd.choice(['#f3e3b0', '#ffffff', darker(color, 0.65), '#8fbf5a'])
        sk.ellipse(x, y, r * 0.075, r * 0.06, col, outline=None, seed=seed + 10 + i)
    if garnish:
        for i, dx in enumerate([-r * 0.22, 0.0, r * 0.24]):
            sk.ellipse(cx + dx, cy - r * 0.12 + abs(dx) * 0.25, r * 0.12, r * 0.12, '#c42f4a', lw=3, seed=seed + 20 + i)
            sk.ellipse(cx + dx - r * 0.03, cy - r * 0.16 + abs(dx) * 0.25, r * 0.035, r * 0.035, '#ffd6de', outline=None, seed=seed + 24 + i)


def draw_pkhali_icon():
    sk = Sketch(320, 320, scale=3)
    draw_plate(sk, 160, 214, 142, 76)
    # лист салата
    sk.ellipse(160, 198, 100, 46, '#7fae54', outline=INK, lw=4, seed=5, hatch=('#4f7f3a', 9, -35, 50, 1.6))
    draw_pkhali_ball(sk, 108, 176, 46, '#5b8f3f', seed=31)
    draw_pkhali_ball(sk, 212, 180, 44, '#7a3b58', seed=32)
    draw_pkhali_ball(sk, 160, 212, 50, '#4f8440', seed=33)
    # половинки грецкого ореха и гранат на тарелке
    for i, (x, y) in enumerate([(78, 246), (244, 240), (178, 268)]):
        sk.ellipse(x, y, 13, 9, '#d8b27c', lw=3.5, seed=40 + i, rot=0.3 * i)
        sk.ellipse(x - 2, y - 2, 6, 4, '#f0d6a8', outline=None, seed=44 + i)
    for i, (x, y) in enumerate([(60, 220), (268, 216), (100, 264), (226, 262)]):
        sk.ellipse(x, y, 6, 6, '#c42f4a', lw=2.5, seed=50 + i)
    return sk.finish()


# ---------------------------------------------------------------- напитки

def draw_wine_icon():
    sk = Sketch(200, 260, scale=3)
    shadow(sk, 100, 242, 60, 11)
    cx = 100
    # ножка и основание
    sk.rrect(cx - 7, 150, cx + 7, 226, 6, '#e8dcc8', lw=5, seed=2)
    sk.ellipse(cx, 230, 52, 13, '#efe3cd', lw=5, seed=3)
    # чаша
    bowl = [(cx - 56, 44), (cx - 62, 88), (cx - 40, 132), (cx, 152), (cx + 40, 132), (cx + 62, 88), (cx + 56, 44)]
    sk.poly(bowl, '#f4ebdb', outline=INK, lw=6, seed=4, smooth=True, hatch=('#cfc2ad', 9, -35, 35, 1.4))
    # вино внутри
    wine = [(cx - 52, 86), (cx - 38, 124), (cx, 143), (cx + 38, 124), (cx + 52, 86), (cx + 20, 94), (cx - 10, 90), (cx - 32, 96)]
    sk.poly(wine, '#8e2438', outline='#5e1524', lw=4, seed=5, smooth=True, hatch=('#5e1524', 7, -35, 55, 1.5),
            wash=('#c94860', 45, 8))
    # блик на стекле
    sk.line(catmull_rom([(cx - 44, 58), (cx - 48, 86), (cx - 36, 112)], 8), (255, 255, 255, 190), 5, seed=6, passes=1)
    sk.ellipse(cx, 44, 56, 13, (244, 235, 219, 0), outline=INK, lw=6, seed=7)
    sk.line(catmull_rom([(cx - 56, 44), (cx, 56), (cx + 56, 44)], 8), INK, 5, seed=8)
    # виноград
    for i, (x, y) in enumerate([(150, 120), (168, 132), (152, 146), (168, 158), (150, 170), (160, 184)]):
        sk.ellipse(x, y, 14, 14, '#7b3a7a', lw=4, seed=20 + i, hatch=('#4f2352', 5, -30, 55, 1.3))
    sk.line([(160, 108), (166, 94), (180, 88)], '#4f7f3a', 6, seed=27, smooth=True)
    sk.ellipse(180, 86, 16, 8, '#5d9442', lw=4, seed=28, rot=-0.4)
    return sk.finish()


def draw_chacha_icon():
    sk = Sketch(200, 260, scale=3)
    shadow(sk, 96, 238, 56, 11)
    cx = 96
    # маленькая рюмка с утолщённым дном
    glass = [(cx - 44, 96), (cx - 38, 214), (cx + 38, 214), (cx + 44, 96)]
    sk.poly(glass, '#f4ebdb', outline=INK, lw=6, seed=1)
    liquid = [(cx - 38, 142), (cx - 34, 204), (cx + 34, 204), (cx + 38, 142), (cx + 16, 148), (cx - 14, 146)]
    sk.poly(liquid, '#efe1bd', outline='#b8a375', lw=4, seed=2, smooth=True, hatch=('#d0bd90', 7, -35, 50, 1.4))
    sk.ellipse(cx, 96, 44, 12, '#f4ebdb', outline=INK, lw=6, seed=3)
    sk.line(catmull_rom([(cx - 40, 100), (cx, 108), (cx + 40, 100)], 8), INK, 4, seed=4)
    sk.line(catmull_rom([(cx - 32, 112), (cx - 32, 160)], 6), (255, 255, 255, 190), 5, seed=5, passes=1)
    # гранёные блики
    sk.line([(cx + 30, 122), (cx + 28, 190)], (255, 255, 255, 130), 4, seed=6, passes=1)
    # виноградная ветка и этикетка-звёздочка
    for i, (x, y) in enumerate([(146, 170), (164, 182), (146, 196), (162, 208), (148, 218)]):
        sk.ellipse(x, y, 13, 13, '#8f9a4a', lw=4, seed=10 + i)
    sk.line([(154, 160), (166, 144), (182, 138)], '#5d7a35', 6, seed=17, smooth=True)
    # искорки
    for i, (x, y, r) in enumerate([(152, 84, 10), (168, 104, 6), (136, 62, 6)]):
        sk.line([(x - r, y), (x + r, y)], '#e7b54a', 4, seed=20 + i)
        sk.line([(x, y - r), (x, y + r)], '#e7b54a', 4, seed=24 + i)
    return sk.finish()


def draw_tarhunch_icon():
    sk = Sketch(200, 260, scale=3)
    shadow(sk, 100, 242, 64, 12)
    cx = 100
    glass = [(cx - 48, 52), (cx - 40, 228), (cx + 40, 228), (cx + 48, 52)]
    sk.poly(glass, '#eef3e4', outline=INK, lw=6, seed=1)
    liquid = [(cx - 45, 92), (cx - 38, 216), (cx + 38, 216), (cx + 45, 92), (cx + 16, 98), (cx - 16, 98)]
    sk.poly(liquid, '#7fb543', outline='#4f7f2d', lw=4, seed=2, smooth=True, hatch=('#5d9630', 8, -35, 55, 1.6),
            wash=('#b7e06a', 45, 8))
    # лёд
    for i, (x, y, w, h) in enumerate([(cx - 28, 112, 26, 24), (cx + 4, 100, 25, 22), (cx - 10, 144, 24, 22), (cx + 16, 162, 20, 20)]):
        sk.rrect(x, y, x + w, y + h, 5, (220, 245, 220, 120), outline='#3f6f2a', lw=3, seed=10 + i, wobble=1.2)
    # пузырьки
    for i, (x, y, r) in enumerate([(cx - 18, 190, 6), (cx + 22, 136, 5), (cx + 8, 182, 7), (cx - 26, 128, 4), (cx + 26, 202, 4)]):
        sk.ellipse(x, y, r, r, (240, 255, 220, 200), outline='#4f7f2d', lw=2.5, seed=20 + i)
    # трубочка
    straw = [(cx + 22, 40), (cx + 30, 120), (cx + 26, 200)]
    sk.line(straw, '#d9483a', 12, smooth=True, seed=30, passes=1)
    sk.line(straw, INK, 4, smooth=True, seed=30, passes=1)
    # долька лимона на ободе
    sk.ellipse(cx - 42, 56, 27, 25, '#f5d24a', lw=5, seed=31, hatch=('#d9a92c', 5, -35, 50, 1.4))
    sk.ellipse(cx - 42, 56, 18, 17, '#fff2a8', outline='#d9a92c', lw=3, seed=32)
    for i in range(6):
        a = i * math.pi / 3
        sk.line([(cx - 42, 56), (cx - 42 + math.cos(a) * 17, 56 + math.sin(a) * 16)], '#d9a92c', 3, seed=35 + i, passes=1)
    # блик
    sk.line([(cx - 36, 70), (cx - 34, 120)], (255, 255, 255, 180), 5, seed=40, passes=1)
    # мята
    sk.ellipse(cx + 22, 52, 18, 9, '#3f8a3a', lw=4, seed=41, rot=-0.5)
    sk.ellipse(cx + 4, 46, 15, 8, '#5aa54a', lw=4, seed=42, rot=0.4)
    return sk.finish()


DISH_FUNCS = {
    'khinkali': draw_khinkali_icon,
    'khachapuri_adjar': draw_hachapuri_adjar_icon,
    'khachapuri_imeruli': draw_hachapuri_imeruli_icon,
    'kharcho': draw_kharcho_icon,
    'lobio': draw_lobio_icon,
    'pkhali': draw_pkhali_icon,
}
DRINK_FUNCS = {'wine': draw_wine_icon, 'chacha': draw_chacha_icon, 'tarhunch': draw_tarhunch_icon}


def main(root):
    od = os.path.join(root, 'art', 'dishes'); os.makedirs(od, exist_ok=True)
    for k, fn in DISH_FUNCS.items():
        fn().save(os.path.join(od, k + '.png'))
    ok = os.path.join(root, 'art', 'drinks'); os.makedirs(ok, exist_ok=True)
    for k, fn in DRINK_FUNCS.items():
        fn().save(os.path.join(ok, k + '.png'))
    print('food & drinks done')


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    os.makedirs(os.path.join(root, 'art-source', 'preview'), exist_ok=True)
    sheet = Image.new('RGBA', (320 * 3, 320 * 2), (247, 232, 202, 255))
    for i, k in enumerate(['khinkali', 'khachapuri_adjar', 'khachapuri_imeruli', 'kharcho', 'lobio', 'pkhali']):
        sheet.alpha_composite(DISH_FUNCS[k](), ((i % 3) * 320, (i // 3) * 320))
    sheet.save(os.path.join(root, 'art-source', 'preview', 'dishes_test.png'))
    ds = Image.new('RGBA', (200 * 3, 260), (247, 232, 202, 255))
    for i, k in enumerate(['wine', 'chacha', 'tarhunch']):
        ds.alpha_composite(DRINK_FUNCS[k](), (i * 200, 0))
    ds.save(os.path.join(root, 'art-source', 'preview', 'drinks_test.png'))
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        main(root)
