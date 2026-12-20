# -*- coding: utf-8 -*-
"""Аппетитная еда для новой растровой графики: хинкали на тарелке (с разрезом),
хачапури-лодочка, интерьерная виньетка с кошечкой. Всё нарисовано кистями."""
import math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from brushkit import *


def _draw_steam_wisps(p, items, color='#fff9ee', alpha=95, width=11.0, blur=3.2, seed=0):
    for i, pts in enumerate(items):
        p.highlight(pts, color=color, alpha=alpha, width=width * (0.8 + 0.25 * ((i * 3) % 4) / 3.0), blur=blur, seed=seed + i, taper=True)


def _whole_khinkali(p, cx, cy, r, style: Style, seed, lean=0.0, dough='#eac48c', tilt=0.0):
    """Одна сочная хинкали: пухлый мешочек, короткие уникальные складки у хвостика."""
    rng = np.random.default_rng(seed)
    # мягкая тень под хинкали
    p.paint_soft(blob(cx + r * 0.12, cy + r * 0.78, r * 0.9, r * 0.28, seed=seed + 1, irregularity=0.06), (52, 31, 18), blur=6, alpha=98, smooth=False)
    # пухлое тело-мешочек (широкое снизу, с лёгким наклоном)
    base_pts = [(0.0, -0.74), (0.30, -0.62), (0.62, -0.4), (0.9, -0.06), (1.01, 0.28), (0.84, 0.6), (0.46, 0.82),
                (0.0, 0.88), (-0.46, 0.82), (-0.84, 0.6), (-1.0, 0.28), (-0.9, -0.08), (-0.62, -0.4), (-0.3, -0.62)]
    ctrl = []
    for i, (bx, by) in enumerate(base_pts):
        k = 1.0 + rng.uniform(-0.045, 0.045)
        x = bx * r * k + lean * (-by + 0.2) * r
        y = by * r * k * (1.0 + rng.uniform(-0.03, 0.03))
        ctrl.append((cx + x, cy + y))
    p.paint(ctrl, dough, style, outline_w=7.4, seed=seed + 3, swath_mult=1.0, vol_mult=1.15)
    # тёплый бульон просвечивает, румянец и объём
    p.paint_soft(blob(cx + r * 0.02, cy + r * 0.36, r * 0.54, r * 0.36, seed=seed + 5), '#bb7b4d', blur=12, alpha=62, smooth=False)
    p.paint_soft(blob(cx - r * 0.34, cy - r * 0.02, r * 0.34, r * 0.44, seed=seed + 6), '#ffe6bc', blur=10, alpha=85, smooth=False)
    p.paint_soft(blob(cx + r * 0.46, cy + r * 0.3, r * 0.36, r * 0.38, seed=seed + 7), '#9f623d', blur=11, alpha=52, smooth=False)
    p.paint_soft(blob(cx - r * 0.1, cy - r * 0.54, r * 0.36, r * 0.2, seed=seed + 8), '#f6dcae', blur=8, alpha=66, smooth=False)
    # нежные блики на тесте
    p.highlight([(cx - r * 0.52, cy + r * 0.08), (cx - r * 0.42, cy - r * 0.24), (cx - r * 0.16, cy - r * 0.46)], '#fff2da', 160, r * 0.12, 2.0, seed=seed + 9)
    p.highlight([(cx + r * 0.42, cy - r * 0.02), (cx + r * 0.56, cy + r * 0.22), (cx + r * 0.46, cy + r * 0.48)], '#f3d1a2', 110, r * 0.09, 2.2, seed=seed + 10)
    # складки: короткие, живые, каждая со своим изгибом и длиной
    knot_x = cx + lean * r * 0.74 + rng.uniform(-0.06, 0.06) * r
    knot_y = cy - r * 0.72
    n_pleats = 11
    for i in range(n_pleats):
        u = (i / float(n_pleats - 1)) * 2.0 - 1.0
        a = u * 1.9 + rng.uniform(-0.1, 0.1) + tilt
        length = r * (0.78 + 0.22 * (1.0 - abs(u)) + rng.uniform(-0.1, 0.14))
        # изогнутая складка: от хвостика сначала наружу, потом слегка вбок
        sx = knot_x + math.cos(a) * r * 0.1 + rng.uniform(-0.03, 0.03) * r
        sy = knot_y + r * 0.1 + math.sin(a) * r * 0.04
        m1 = (sx + math.cos(a) * length * 0.42 - math.sin(a) * rng.uniform(-0.08, 0.08) * r,
              sy + math.sin(a) * length * 0.34 + r * 0.12)
        ex = sx + math.cos(a + rng.uniform(-0.22, 0.22)) * length * 0.74
        ey = sy + math.sin(a) * length * 0.5 + r * rng.uniform(0.14, 0.22) + abs(math.sin(a)) * r * 0.08
        # не даём складке выйти за силуэт мешочка
        dx_, dy_ = (ex - cx) / (0.8 * r), (ey - cy - 0.05 * r) / (0.72 * r)
        ell = dx_ * dx_ + dy_ * dy_
        if ell > 0.86:
            sc_ = math.sqrt(0.86 / ell)
            ex = cx + (ex - cx) * sc_
            ey = cy + 0.05 * r + (ey - cy - 0.05 * r) * sc_
        m1 = (cx + (m1[0] - cx) * 0.72, cy + (m1[1] - cy) * 0.8 + r * 0.14)
        pts = [(sx, sy), m1, (ex, ey)]
        groove_w = rng.uniform(4.0, 6.4) * (r / 62.0)
        p.line(pts, style, groove_w, '#a57446', seed=seed + 20 + i, variation=0.32, alpha=205, smooth=True)
        # светлый гребень складки (смещён наружу от центра)
        off = rng.uniform(0.035, 0.06) * r
        ridge = [(px + (-math.sin((math.atan2(py - sy, px - sx) or 0.01))) * off, py - off * 0.6) for px, py in pts]
        p.line(ridge, style, groove_w * 0.7, '#f8e2ba', seed=seed + 45 + i, variation=0.3, alpha=165, smooth=True)
    # короткие складочки у донышка и по бокам
    for i in range(5):
        a = rng.uniform(0.25, 2.3) * (1 if i % 2 == 0 else -1)
        sx = cx + math.cos(a) * r * rng.uniform(0.62, 0.82)
        sy = cy + abs(math.sin(a)) * r * rng.uniform(0.3, 0.5) + r * 0.08
        p.line([(sx, sy), (sx + math.cos(a + 0.4) * r * 0.14, sy + rng.uniform(0.05, 0.14) * r), (sx + math.cos(a + 0.2) * r * 0.2, sy + rng.uniform(0.14, 0.22) * r)],
               style, rng.uniform(3.0, 4.4), '#a97b4d', seed=seed + 70 + i, alpha=175, smooth=True)
    # румяные подпечённые пятнышки и мука
    for i in range(5):
        a = rng.uniform(0, 6.28); rr = r * rng.uniform(0.3, 0.68)
        bx, by = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.68 + r * 0.1
        p.paint_soft(blob(bx, by, rng.uniform(0.1, 0.2) * r, rng.uniform(0.06, 0.12) * r, seed=seed + 80 + i), '#bd7f4c', blur=4, alpha=32, smooth=False)
    for i in range(4):
        fx, fy = cx + rng.uniform(-0.62, 0.62) * r, cy + rng.uniform(-0.1, 0.56) * r
        p.dot(fx, fy, rng.uniform(1.6, 3.0), '#fff2d8', seed=seed + 90 + i, outline=False)
    # маленький закрученный хвостик (не «пуговица», а защип теста)
    kx = knot_x + lean * r * 0.08
    ky = knot_y - r * 0.06
    knot = [(kx - r * 0.13, ky + r * 0.16), (kx - r * 0.17, ky - r * 0.02), (kx - r * 0.05, ky - r * 0.22), (kx + r * 0.1, ky - r * 0.17),
            (kx + r * 0.16, ky + r * 0.0), (kx + r * 0.1, ky + r * 0.16), (kx - r * 0.02, ky + r * 0.22)]
    p.paint(knot, shade(dough, 0.97), style, outline_w=6.2, seed=seed + 100, swath_mult=0.45, vol_mult=0.7)
    p.line([(kx - r * 0.07, ky + r * 0.08), (kx - r * 0.04, ky - r * 0.06), (kx + r * 0.06, ky - r * 0.03), (kx + r * 0.02, ky + r * 0.09), (kx - r * 0.03, ky + r * 0.03)], style, 4.2, '#9c6f45', seed=seed + 101, variation=0.3)
    p.highlight([(kx - r * 0.1, ky - r * 0.03), (kx - r * 0.04, ky - r * 0.16), (kx + r * 0.05, ky - r * 0.12)], '#fff1d7', 155, r * 0.06, 1.0, seed=seed + 102)


def _cut_khinkali(p, cx, cy, r, style: Style, seed, dough='#e9c48d'):
    """Разрезанная (надкушенная) хинкали с сочной мясной начинкой и бульоном."""
    p.paint_soft(blob(cx + 8, cy + r * 0.62, r * 1.05, r * 0.36, seed=seed + 1), (52, 31, 18), blur=7, alpha=105, smooth=False)
    # тестяная оболочка-лодочка
    shell = [(cx - r * 1.04, cy + r * 0.2), (cx - r * 0.9, cy - r * 0.26), (cx - r * 0.46, cy - r * 0.62), (cx + r * 0.1, cy - r * 0.7),
             (cx + r * 0.64, cy - r * 0.52), (cx + r * 1.04, cy - r * 0.18), (cx + r * 1.08, cy + r * 0.2), (cx + r * 0.72, cy + r * 0.5),
             (cx + r * 0.12, cy + r * 0.62), (cx - r * 0.52, cy + r * 0.54), (cx - r * 0.88, cy + r * 0.4)]
    p.paint(shell, dough, style, outline_w=7.8, seed=seed + 3, swath_mult=0.95)
    # складки по краю оболочки
    for i in range(6):
        a = -2.3 + i * 0.52
        sx = cx + math.cos(a) * r * 0.92
        sy = cy + math.sin(a) * r * 0.5 - r * 0.08
        p.line([(sx, sy), (sx + r * 0.16 * math.cos(a + 0.8), sy + r * 0.14), (sx + r * 0.28 * math.cos(a + 0.4), sy + r * 0.28)], style, 5.2, '#a97b4d', seed=seed + 10 + i, variation=0.3, alpha=220)
        p.line([(sx - 4, sy - 4), (sx + r * 0.14 * math.cos(a + 0.7) - 3, sy + r * 0.12 - 4), (sx + r * 0.24 * math.cos(a + 0.3), sy + r * 0.24)], style, 3.8, '#f9e5c0', seed=seed + 20 + i, alpha=170)
    # начинка (срез): сочное мясо с луком, зеленью и бульоном
    fill_c = (cx + r * 0.04, cy + r * 0.05)
    fill = blob(fill_c[0], fill_c[1], r * 0.78, r * 0.45, seed=seed + 30, irregularity=0.07, n=11)
    p.paint(fill, '#87482e', style, outline_w=6.2, seed=seed + 31, smooth=False, swath_mult=1.1, vol_mult=0.9, edge_mult=1.3)
    rng = np.random.default_rng(seed + 33)
    # кусочки мяса (разные по форме и цвету)
    for i in range(12):
        ang = rng.uniform(0, 6.28); rr = rng.uniform(0.05, 0.62)
        bx, by = fill_c[0] + math.cos(ang) * r * 0.68 * rr, fill_c[1] + math.sin(ang) * r * 0.38 * rr
        colr = ['#9b5637', '#743a25', '#a96545', '#693221', '#b06e4a'][i % 5]
        bp = blob(bx, by, rng.uniform(0.08, 0.17) * r, rng.uniform(0.05, 0.1) * r, seed=seed + 40 + i, n=7, irregularity=0.15, rot=rng.uniform(0, 3.14))
        p.paint(bp, colr, style, outline_w=0, seed=seed + 40 + i, smooth=False, swath_mult=0.25, vol_mult=0.5, edge_mult=0.2)
        p.highlight([(bx - r * 0.05, by - r * 0.03), (bx + r * 0.02, by - r * 0.045), (bx + r * 0.07, by - r * 0.01)], '#e8b48c', 130, r * 0.035, 0.6, seed=seed + 60 + i)
    # лук, зелень, перец
    for i in range(8):
        ang = rng.uniform(0, 6.28); rr = rng.uniform(0.1, 0.7)
        bx, by = fill_c[0] + math.cos(ang) * r * 0.62 * rr, fill_c[1] + math.sin(ang) * r * 0.34 * rr
        if i % 3 == 0:
            p.dot(bx, by, rng.uniform(3.2, 5.0), '#7fa653', seed=seed + 80 + i, style=style, outline_w=1.8)
        elif i % 3 == 1:
            p.paint([(bx - 7, by), (bx, by - 4), (bx + 8, by - 1), (bx, by + 4)], '#f2dfbd', style, outline_w=2.2, seed=seed + 90 + i, swath_mult=0.2, vol_mult=0.3)
        else:
            p.dot(bx, by, rng.uniform(2.4, 3.6), '#e0b070', seed=seed + 100 + i, outline=False)
    # бульонные блики и стекающая капля
    p.highlight([(fill_c[0] - r * 0.4, fill_c[1] - r * 0.12), (fill_c[0] - r * 0.1, fill_c[1] - r * 0.24), (fill_c[0] + r * 0.3, fill_c[1] - r * 0.18)], '#ffe4c2', 145, r * 0.09, 1.2, seed=seed + 110)
    p.highlight([(fill_c[0] - r * 0.22, fill_c[1] + r * 0.1), (fill_c[0] + r * 0.1, fill_c[1] + r * 0.14), (fill_c[0] + r * 0.36, fill_c[1] + r * 0.06)], '#d99b6c', 130, r * 0.07, 1.4, seed=seed + 111)
    # капля бульона на ободке
    p.paint(blob(cx + r * 0.42, cy + r * 0.46, r * 0.09, r * 0.14, seed=seed + 112, n=7, irregularity=0.1), '#c7833f', style, outline_w=3.2, seed=seed + 112, smooth=False, swath_mult=0.2, vol_mult=0.5)
    p.highlight([(cx + r * 0.4, cy + r * 0.4), (cx + r * 0.43, cy + r * 0.47)], '#fff1d2', 190, 4.5, 0.5, seed=seed + 113)


def draw_khinkali_plate(style: Style, S=2, seed=505):
    """Тарелка с хинкали: 4 целых + 1 разрезанная, зелень, перец, пар. Холст 520×460."""
    p = Painter(520, 460, S, bg=None, seed=seed)
    # тень под тарелкой
    p.paint_soft(blob(268, 384, 232, 44, seed=3, irregularity=0.05), (48, 31, 22), blur=12, alpha=92, smooth=False)
    p.paint_soft(blob(252, 376, 200, 34, seed=4, irregularity=0.05), (42, 27, 18), blur=6, alpha=70, smooth=False)
    # тарелка (ручной работы, с неровным краем)
    plate = blob(260, 248, 226, 162, seed=5, n=13, irregularity=0.035)
    p.paint(plate, '#f2e7d4', style, outline_w=8.2, seed=5, smooth=False, swath_mult=0.85, vol_mult=1.0)
    # голубовато-серая тень на керамике справа и тёплый блик слева
    p.paint_soft(blob(392, 300, 92, 86, seed=6), '#8d9aa6', blur=22, alpha=60, smooth=False)
    p.paint_soft(blob(138, 196, 96, 70, seed=7), '#fff7e6', blur=18, alpha=72, smooth=False)
    # внутренняя впадина тарелки
    well = blob(260, 256, 178, 122, seed=8, n=12, irregularity=0.04)
    p.paint(well, '#e7d8c2', style, outline_w=4.2, seed=8, smooth=False, swath_mult=0.6, vol_mult=0.8, edge_mult=1.0)
    # мягкая тень по верхнему краю впадины (глубина)
    p.paint_soft(blob(264, 172, 132, 22, seed=9), (104, 82, 64), blur=9, alpha=75, smooth=False)
    p.highlight([(260, 326), (320, 322), (384, 300)], '#fffdf6', 115, 13, 3.0, seed=10)
    # ручная роспись по борту: вьющиеся веточки, листики и ягоды — все разные
    rim_pts = []
    for i in range(9):
        t = -0.55 + i * 0.26
        a = math.pi * (0.12 + 0.76 * (i / 8.0))
        rx_, ry_ = 196, 138
        px_ = 260 + math.cos(a) * rx_ * (1 if i > 0 else 0.98)
        py_ = 248 + math.sin(a) * ry_
        rim_pts.append((px_, py_))
    # волнистая линия-узор по нижней дуге
    p.line([(92, 282), (128, 318), (176, 342), (232, 354), (292, 352), (350, 336), (400, 306), (434, 266)], style, 5.2, '#8f3a34', seed=11, variation=0.3)
    for i, (vx, vy) in enumerate([(126, 302), (182, 330), (246, 340), (312, 336), (370, 314), (414, 282)]):
        # ягодка
        p.dot(vx + (i % 2) * 6, vy + 10, 6.2 - (i % 3) * 0.7, '#9a3e37' if i % 2 == 0 else '#c0653e', seed=12 + i, style=style, outline_w=2.6)
        # листик рядом (каждый со своим наклоном)
        ang = -0.5 + i * 0.23
        lp = [(vx - 14 + i * 2, vy - 2), (vx - 4 + i, vy - 12 - (i % 2) * 3), (vx + 12 - i, vy - 6 + i), (vx + 2, vy + 2)]
        p.paint(lp, '#6f8f63' if i % 2 else '#57795a', style, outline_w=2.6, seed=20 + i, swath_mult=0.3, vol_mult=0.4)
    # пара бликов на керамике
    p.highlight([(96, 240), (120, 190), (166, 150)], '#fffaf0', 160, 14, 2.6, seed=28)
    p.highlight([(398, 352), (432, 326), (452, 290)], '#fff3de', 90, 9, 3.0, seed=29)

    # пар за хинкали
    _draw_steam_wisps(p, [
        [(156, 196), (138, 164), (160, 132), (142, 98)],
        [(286, 162), (270, 126), (294, 94), (278, 58)],
        [(376, 186), (398, 154), (378, 120), (392, 88)],
    ], alpha=80, width=12.0, blur=4.0, seed=seed + 300)
    # хинкали: задний ряд, средний, передний
    _whole_khinkali(p, 160, 186, 58, style, seed + 10, lean=-0.04, dough='#e9c38b')
    _whole_khinkali(p, 318, 174, 62, style, seed + 20, lean=0.05, dough='#ecc891')
    _whole_khinkali(p, 200, 254, 66, style, seed + 30, lean=-0.03, dough='#e8c088')
    _whole_khinkali(p, 358, 242, 68, style, seed + 40, lean=0.06, dough='#ecc68f')
    # разрезанная хинкали на переднем плане
    _cut_khinkali(p, 268, 308, 62, style, seed + 50, dough='#e9c48d')
    # зелень и перец на тарелке
    _herb_sprig(p, 100, 352, 1.35, style, seed + 60, angle=-0.35)
    _herb_sprig(p, 408, 330, 1.15, style, seed + 70, angle=0.55)
    _herb_sprig(p, 324, 370, 0.7, style, seed + 80, angle=0.2)
    rng = np.random.default_rng(seed + 99)
    for i in range(22):
        ang = rng.uniform(0, 6.28); rr = rng.uniform(0.2, 0.95)
        bx, by = 260 + math.cos(ang) * 180 * rr, 252 + math.sin(ang) * 118 * rr
        p.dot(bx, by, rng.uniform(1.6, 3.4), '#2e1f19' if i % 4 else '#5b3a28', seed=seed + 400 + i, outline=False)
    # лёгкий пар перед тарелкой
    _draw_steam_wisps(p, [
        [(222, 306), (206, 278), (226, 246), (214, 218)],
        [(338, 302), (352, 270), (334, 240), (344, 212)],
    ], alpha=55, width=9.0, blur=4.0, seed=seed + 320)
    return p.finish(paper=True, paper_strength=0.55, seed=seed)


def _herb_sprig(p, x, y, scale, style: Style, seed, angle=0.0):
    """Веточка зелени: стебель плавный, каждый листик уникален."""
    # стебель
    pts = [(x, y), (x + math.cos(angle) * 22 * scale, y + math.sin(angle) * 22 * scale - 8 * scale),
           (x + math.cos(angle) * 46 * scale, y + math.sin(angle) * 46 * scale - 10 * scale)]
    p.line(pts, style, 4.6 * scale, '#4f7a3c', seed=seed, variation=0.3)
    rng = np.random.default_rng(seed + 3)
    for i in range(5):
        t = 0.25 + i * 0.17
        bx = x + math.cos(angle) * 46 * scale * t
        by = y + math.sin(angle) * 46 * scale * t - 9 * scale * t
        side = 1 if i % 2 == 0 else -1
        la = angle + side * (0.95 + rng.uniform(-0.15, 0.15)) + (0.25 if side > 0 else -0.25)
        ll = (16 + rng.uniform(-3, 4)) * scale * (1.0 - 0.1 * i)
        tip = (bx + math.cos(la) * ll, by + math.sin(la) * ll)
        mid = ((bx + tip[0]) / 2, (by + tip[1]) / 2)
        n1 = (mid[0] + math.sin(la) * ll * 0.32, mid[1] - math.cos(la) * ll * 0.32)
        n2 = (mid[0] - math.sin(la) * ll * 0.3, mid[1] + math.cos(la) * ll * 0.3)
        leaf = [((bx + tip[0]) / 2 - 2, (by + tip[1]) / 2), n1, (tip[0] + 3, tip[1] - 2), tip, n2]
        colr = ['#5f9048', '#4f7d3e', '#70a253', '#598a43', '#66974c'][i]
        p.paint(leaf, colr, style, outline_w=3.6 * max(0.8, scale), seed=seed + 5 + i, swath_mult=0.4, vol_mult=0.5)
        p.line([(bx, by), mid, tip], style, 2.6 * scale, '#a9c987', seed=seed + 15 + i, alpha=160)


# ============================================================ ХАЧАПУРИ-ЛОДОЧКА

def draw_hachapuri_boat(style: Style, S=2, seed=707):
    """Хачапури по-аджарски: румяная лодочка, тянущийся сыр, желток, масло, зелень. Холст 460×360."""
    p = Painter(460, 360, S, bg=None, seed=seed)
    # тень
    p.paint_soft(blob(238, 300, 192, 34, seed=2), (48, 31, 22), blur=9, alpha=95, smooth=False)
    # деревянная доска-подложка с изогнутым краем (вместо тарелки — уютно и «по-домашнему»)
    board = [(30, 250), (60, 300), (148, 334), (246, 344), (344, 330), (414, 290), (436, 240), (420, 206), (336, 222),
             (240, 230), (142, 224), (62, 208), (34, 220)]
    p.paint(board, '#c98e55', style, outline_w=8.0, seed=4, swath_mult=0.85)
    # прожилки дерева
    for i, pts in enumerate([[(70, 244), (150, 256), (250, 262), (356, 246)], [(84, 268), (170, 284), (260, 288), (372, 270)], [(122, 304), (214, 314), (312, 304)]]):
        p.line(pts, style, 4.6, '#9c6a3c', seed=6 + i, alpha=190, variation=0.3)
    # лодочка-тесто: внешний контур с приподнятыми бортиками
    crust_col = '#d89a4c'
    boat = [(42, 186), (36, 210), (62, 248), (108, 280), (164, 300), (226, 308), (290, 300), (342, 278), (392, 244),
            (418, 206), (410, 178), (374, 170), (338, 190), (292, 206), (226, 212), (152, 206), (98, 194), (66, 176)]
    p.paint(boat, crust_col, style, outline_w=9.0, seed=10, swath_mult=1.05)
    # румяные подпечённые пятна и масляный блеск на тесте
    for i, (bx, by, brx, bry) in enumerate([(76, 214, 22, 14), (116, 266, 26, 12), (190, 292, 28, 11), (296, 292, 24, 11), (366, 254, 25, 12), (398, 206, 18, 13), (68, 190, 14, 8), (332, 200, 16, 9)]):
        p.paint_soft(blob(bx, by, brx, bry, seed=12 + i, irregularity=0.1), '#9c5a24', blur=5, alpha=95, smooth=False)
        p.dot(bx - 6, by - 3, 2.6, '#f6d79a', seed=25 + i, outline=False)
    p.highlight([(78, 190), (128, 208), (184, 214)], '#ffe6b4', 130, 10, 2.2, seed=30)
    p.highlight([(300, 214), (352, 194), (392, 184)], '#ffe2aa', 110, 9, 2.2, seed=31)
    # внутренняя полость с сыром
    cavity = [(94, 188), (126, 204), (178, 214), (238, 218), (296, 212), (344, 198), (374, 186), (392, 202), (366, 232),
              (320, 258), (262, 276), (206, 278), (152, 266), (108, 242), (82, 208)]
    p.paint(cavity, '#f3cc6f', style, outline_w=6.4, seed=35, swath_mult=0.7, vol_mult=0.95)
    # расплавленный сыр: потёки, пузырьки, румяные точки
    p.paint_soft(blob(250, 250, 80, 30, seed=36), '#ffe9a6', blur=10, alpha=95, smooth=False)
    p.paint_soft(blob(160, 236, 40, 20, seed=37), '#e8b858', blur=8, alpha=75, smooth=False)
    p.paint_soft(blob(332, 226, 36, 20, seed=38), '#ecc06a', blur=8, alpha=70, smooth=False)
    for i, (bx, by, br) in enumerate([(122, 214, 14), (154, 232, 9), (196, 224, 12), (300, 238, 12), (334, 218, 8), (262, 260, 10), (182, 260, 8), (352, 204, 7)]):
        # сырные пузыри-«блинчики»: мягкая тень снизу и нежный румяный край, без чёрных колец
        p.paint_soft(blob(bx + 2, by + br * 0.28, br * 1.0, br * 0.55, seed=40 + i, irregularity=0.1), '#b9862f', blur=3, alpha=110, smooth=False)
        p.paint(blob(bx, by, br, br * 0.74, seed=45 + i, irregularity=0.14), '#fae7a6', style, outline_w=0, seed=45 + i, smooth=False, swath_mult=0.35, vol_mult=0.7, edge_mult=0.4)
        p.line([(bx - br * 0.82, by + br * 0.18), (bx - br * 0.25, by + br * 0.62), (bx + br * 0.42, by + br * 0.55), (bx + br * 0.86, by + br * 0.05)], style, max(2.4, br * 0.2), '#a87428', seed=55 + i, variation=0.25, alpha=205)
        p.highlight([(bx - br * 0.4, by - br * 0.25), (bx, by - br * 0.45), (bx + br * 0.35, by - br * 0.2)], '#fffbe8', 200, 4.2, 0.7, seed=65 + i)
    # сырные «нити» и потёк через бортик
    p.line([(372, 196), (392, 214), (384, 240), (398, 258)], style, 13.0, '#f6da86', seed=60, variation=0.25)
    p.line([(372, 196), (392, 214), (384, 240), (398, 258)], style, 4.8, '#b88732', seed=61, variation=0.2, alpha=200)
    # желток и белок
    white = [(196, 216), (222, 202), (258, 208), (284, 200), (306, 216), (310, 242), (288, 262), (250, 268), (214, 258), (194, 238)]
    p.paint(white, '#fffaf0', style, outline_w=5.4, seed=65, swath_mult=0.55, vol_mult=0.5, edge_mult=0.7)
    p.paint_soft(blob(252, 250, 44, 20, seed=66), '#d8c8a8', blur=7, alpha=70, smooth=False)
    yolk = blob(256, 234, 29, 23, seed=67, irregularity=0.045)
    p.paint(yolk, '#f2a52e', style, outline_w=5.6, seed=67, smooth=False, swath_mult=0.75, vol_mult=1.1)
    p.paint_soft(blob(264, 242, 16, 11, seed=68), '#d27e1e', blur=5, alpha=90, smooth=False)
    p.highlight([(240, 226), (252, 216), (266, 216)], '#ffe6a0', 225, 8.0, 1.2, seed=69)
    p.dot(272, 222, 3.6, '#fff6d8', seed=70, outline=False)
    # кусочек масла, тающий в сыре
    butter = [(302, 214), (324, 204), (348, 212), (346, 232), (324, 240), (304, 232)]
    p.paint(butter, '#ffe27a', style, outline_w=5.4, seed=72, swath_mult=0.55, vol_mult=0.8)
    p.highlight([(310, 216), (326, 210), (340, 214)], '#fff8cf', 200, 6.5, 1.0, seed=73)
    p.paint_soft(blob(322, 244, 28, 10, seed=74), '#ffe27a', blur=5, alpha=130, smooth=False)
    # зелень (петрушка/кинза) — каждый листок уникален
    for i, (lx, ly, ang, sc) in enumerate([(150, 198, -0.4, 1.35), (172, 190, 0.25, 1.05), (338, 186, 0.5, 1.25), (360, 178, -0.25, 1.0), (208, 242, 0.3, 0.85), (296, 262, -0.35, 0.9)]):
        _leaf_cluster(p, lx, ly, sc, style, seed + 200 + i * 7, ang)
    # перец и лёгкая сладость румяности
    rng = np.random.default_rng(seed + 500)
    for i in range(16):
        bx, by = rng.uniform(110, 380), rng.uniform(200, 286)
        p.dot(bx, by, rng.uniform(1.4, 2.8), '#2f2019', seed=seed + 510 + i, outline=False)
    # пар
    _draw_steam_wisps(p, [
        [(146, 178), (128, 146), (150, 114), (132, 80)],
        [(268, 176), (252, 140), (276, 106), (258, 72)],
        [(358, 168), (378, 138), (358, 104), (372, 72)],
    ], alpha=85, width=11.5, blur=3.8, seed=seed + 600)
    return p.finish(paper=True, paper_strength=0.55, seed=seed)


def _leaf_cluster(p, x, y, scale, style: Style, seed, ang):
    rng = np.random.default_rng(seed)
    p.line([(x, y + 8 * scale), (x + 4 * scale * math.cos(ang), y - 2 * scale), (x + 10 * scale * math.cos(ang), y - 10 * scale)], style, 3.6 * scale, '#4f7a3c', seed=seed, variation=0.25)
    for j in range(3):
        a = ang + (j - 1) * 0.85 + rng.uniform(-0.1, 0.1)
        ll = (16 - j * 1.8 + rng.uniform(-1.5, 1.5)) * scale
        tip = (x + 8 * scale * math.cos(ang) + math.cos(a) * ll, y - 8 * scale + math.sin(a) * ll)
        cxl = (x + 8 * scale * math.cos(ang) + tip[0]) / 2
        cyl = (y - 8 * scale + tip[1]) / 2
        nx, ny = -math.sin(a) * ll * 0.3, math.cos(a) * ll * 0.3
        leaf = [(cxl - math.cos(a) * ll * 0.1, cyl - math.sin(a) * ll * 0.1), (cxl + nx, cyl + ny), tip, (cxl - nx, cyl - ny)]
        c = ['#5d9148', '#4e7f3c', '#6ea052'][j]
        p.paint(leaf, c, style, outline_w=3.4 * max(0.8, scale), seed=seed + 3 + j, swath_mult=0.35, vol_mult=0.5)


# ============================================================ ИНТЕРЬЕРНАЯ ВИНЬЕТКА

def _arch_points(cx, bottom, top, half_w, bulge=0.0):
    """Плавная арка окна (без единой прямой): опорные точки для кривой Кэтмалла."""
    return [(cx - half_w, bottom), (cx - half_w - 4, bottom - (bottom - top) * 0.34), (cx - half_w * 0.86, top + (bottom - top) * 0.38),
            (cx - half_w * 0.56, top + (bottom - top) * 0.15), (cx - half_w * 0.14, top), (cx + half_w * 0.3, top + (bottom - top) * 0.05),
            (cx + half_w * 0.74, top + (bottom - top) * 0.26), (cx + half_w * 0.98, top + (bottom - top) * 0.5), (cx + half_w + 2, bottom - (bottom - top) * 0.3),
            (cx + half_w - 2, bottom)]


def draw_interior(style: Style, S=2, seed=808):
    """Уголок зала: арочное окно с горами, шторы, кошечка на подоконнике, кувшин и лоза. Холст 720×400."""
    p = Painter(720, 400, S, bg='#d9b88b', seed=seed)
    # живописная стена
    p.paint_canvas('#d8b587', style, seed=seed + 2, swath_mult=1.15)
    p.wash(120, 90, 180, 120, '#f4d9a8', alpha=60, blur=26, seed=seed + 3)
    p.wash(620, 80, 150, 100, '#8f6b52', alpha=45, blur=30, seed=seed + 4)
    p.wash(470, 250, 160, 90, '#b46a4a', alpha=28, blur=32, seed=seed + 5)

    # --- панель-вайнскот внизу (плавная волна, без прямых)
    wains = [(-30, 368), (70, 356), (170, 362), (280, 352), (390, 360), (500, 350), (610, 358), (750, 348), (750, 440), (-30, 440)]
    p.paint(wains, '#446f68', style, outline_w=8.0, seed=seed + 8, swath_mult=1.15, vol_mult=0.6)
    molding = [(-20, 356), (80, 344), (176, 350), (286, 340), (396, 348), (506, 338), (616, 346), (740, 336)]
    p.line(molding, style, 13.0, '#7c4c30', seed=seed + 9, variation=0.22)
    p.line([(x, y - 2) for x, y in molding], style, 4.6, '#c98f57', seed=seed + 10, alpha=190, variation=0.3)
    # вьющаяся золотая ветвь по вайнскоту (все завитки и листочки разные)
    wain_vine = [(-10, 384), (56, 374), (118, 386), (184, 372), (248, 384), (314, 370), (382, 382), (448, 368), (514, 380), (582, 366), (646, 378), (730, 366)]
    p.line(wain_vine, style, 5.2, '#d9a54a', seed=seed + 20, variation=0.34, alpha=200)
    for i, (vx, vy, rr, kind) in enumerate([(52, 372, 10, 0), (124, 390, 8, 1), (190, 370, 11, 2), (262, 388, 9, 0), (326, 370, 10, 1), (394, 386, 12, 2), (462, 366, 9, 0), (528, 384, 11, 1), (596, 366, 8, 2), (660, 380, 10, 0)]):
        if kind == 0:   # спиралька
            sp = [(vx + math.cos(a) * (rr - k * 1.1), vy + math.sin(a) * (rr - k * 1.1) * 0.8) for k, a in enumerate([k * 0.5 for k in range(12)])]
            p.line(sp, style, 3.8, '#e2b25a', seed=seed + 30 + i, variation=0.3, alpha=215)
        elif kind == 1: # листик
            p.paint([(vx - rr, vy + 3), (vx - rr * 0.2, vy - rr * 0.8), (vx + rr, vy - 2), (vx + rr * 0.1, vy + rr * 0.6)], '#d9a54a', style, outline_w=3.0, seed=seed + 30 + i, swath_mult=0.3, vol_mult=0.4)
        else:           # ягодка с росчерком
            p.dot(vx, vy, rr * 0.62, '#e7b95e', seed=seed + 30 + i, style=style, outline_w=2.8)
            p.line([(vx + rr * 0.7, vy), (vx + rr * 1.5, vy - rr * 0.5), (vx + rr * 1.7, vy - rr * 0.1)], style, 3.2, '#d9a54a', seed=seed + 60 + i, variation=0.3, alpha=200)

    # --- окно: рама-арка
    outer = _arch_points(220, 300, 36, 156)
    p.paint(outer, '#7a4a2f', style, outline_w=9.0, seed=seed + 40, swath_mult=0.7)
    glass = _arch_points(220, 282, 60, 128)
    glass_dense = catmull(glass, 20, closed=True)
    # вид из окна рисуем на отдельном холсте и вклеиваем по маске-арке
    v = Painter(720, 400, S, bg=None, seed=seed + 50)
    v.paint_canvas('#9fcbe0', style, seed=seed + 51, swath_mult=0.7)
    v.wash(220, 250, 150, 80, '#ffe2ae', alpha=110, blur=24, seed=seed + 52)
    v.wash(160, 120, 120, 70, '#c9e4ef', alpha=70, blur=22, seed=seed + 53)
    # солнце и облака
    sun = blob(286, 118, 26, 25, seed=seed + 55, n=8, irregularity=0.06)
    v.paint(sun, '#ffe29a', style, outline_w=0, seed=seed + 55, smooth=False, swath_mult=0.5, vol_mult=0.4, edge_mult=0.3)
    v.paint_soft(blob(286, 118, 56, 52, seed=seed + 56), '#fff0c0', blur=16, alpha=110, smooth=False)
    for i, (cx_, cy_, rx_, ry_) in enumerate([(156, 128, 38, 17), (182, 118, 24, 15), (132, 122, 20, 11), (250, 160, 26, 11), (270, 152, 18, 10)]):
        v.paint_soft(blob(cx_, cy_, rx_, ry_, seed=seed + 60 + i, irregularity=0.1), '#fff6e6', blur=5, alpha=210, smooth=False)
    # дальние горы
    far = [(70, 246), (98, 196), (128, 214), (160, 164), (196, 206), (226, 180), (262, 214), (300, 178), (338, 208), (380, 188), (380, 310), (60, 310)]
    v.paint(far, '#8da3be', style, outline_w=5.5, seed=seed + 70, swath_mult=0.8)
    snow_cols = ['#fff7ea', '#f4ecdd']
    for i, (px_, py_, w_, h_) in enumerate([(160, 164, 30, 30), (300, 178, 26, 24), (98, 196, 16, 16), (226, 180, 15, 14)]):
        cap = [(px_, py_), (px_ + w_ * 0.42, py_ + h_ * 0.74), (px_ + w_ * 0.14, py_ + h_ * 0.6), (px_ - w_ * 0.06, py_ + h_ * 0.82), (px_ - w_ * 0.22, py_ + h_ * 0.62), (px_ - w_ * 0.48, py_ + h_ * 0.8)]
        v.paint(cap, snow_cols[i % 2], style, outline_w=4.0, seed=seed + 75 + i, swath_mult=0.4, vol_mult=0.4)
    # ближние холмы и деревня
    hills = [(60, 246), (110, 226), (172, 240), (236, 220), (300, 240), (356, 222), (386, 240), (386, 316), (60, 316)]
    v.paint(hills, '#7fa25c', style, outline_w=5.5, seed=seed + 82, swath_mult=0.8)
    hills2 = [(60, 266), (130, 250), (210, 266), (290, 250), (386, 264), (386, 320), (60, 320)]
    v.paint(hills2, '#618a4c', style, outline_w=5.0, seed=seed + 83, swath_mult=0.8)
    for i, (hx, hy, hw, hh) in enumerate([(160, 252, 28, 22), (194, 248, 22, 20), (268, 250, 26, 20)]):
        wallp = [(hx, hy + hh), (hx - 2, hy + 2), (hx + hw * 0.5, hy - 4), (hx + hw + 2, hy + 2), (hx + hw, hy + hh)]
        v.paint(wallp, '#f0dfc0', style, outline_w=3.6, seed=seed + 86 + i, swath_mult=0.3, vol_mult=0.4)
        roof = [(hx - 8, hy + 4), (hx + hw * 0.48, hy - 18), (hx + hw + 7, hy + 3), (hx + hw * 0.5, hy + 10)]
        v.paint(roof, '#b3503c', style, outline_w=3.6, seed=seed + 90 + i, swath_mult=0.3, vol_mult=0.5)
    for i, (tx, ty, th) in enumerate([(226, 274, 34), (122, 270, 26), (314, 270, 30)]):
        tp = [(tx, ty), (tx - 9, ty - th * 0.45), (tx - 3, ty - th), (tx + 7, ty - th * 0.62), (tx + 11, ty - th * 0.2)]
        v.paint(tp, '#335c3d', style, outline_w=4.0, seed=seed + 94 + i, swath_mult=0.4, vol_mult=0.4)
    # птицы
    for i, (bx, by) in enumerate([(168, 110), (194, 98), (228, 104)]):
        v.line([(bx - 10, by + 2), (bx - 2, by - 5), (bx + 2, by + 1), (bx + 8, by - 6), (bx + 14, by - 2)], style, 3.8, '#4a3a2c', seed=seed + 100 + i, variation=0.3)
    # вклеиваем вид по маске арки
    mask = Image.new('L', v.img.size, 0)
    ImageDraw.Draw(mask).polygon(v.px(glass_dense), fill=255)
    view_img = v.img.copy()
    view_img.putalpha(ImageChops.multiply(view_img.getchannel('A'), mask))
    p.img.alpha_composite(view_img, (0, 0))
    # контур стекла и переплёт-веточка
    p.outline(glass_dense, 5.8, style, seed=seed + 110)
    mullion = [(216, 64), (224, 110), (214, 158), (226, 204), (217, 246), (224, 284)]
    p.line(mullion, style, 11.0, '#7a4a2f', seed=seed + 111, variation=0.22, smooth=True)
    p.line([(x - 2, y) for x, y in mullion], style, 3.6, '#c08a56', seed=seed + 112, alpha=180, variation=0.3)
    # резной декор на раме
    for i, (dx_, dy_) in enumerate([(220, 42), (146, 78), (294, 86)]):
        p.line([(dx_ - 16, dy_ + 4), (dx_ - 4, dy_ - 8), (dx_ + 9, dy_ + 2), (dx_ + 20, dy_ - 6)], style, 5.0, '#c98f57', seed=seed + 114 + i, alpha=205, variation=0.3)
    # блик на раме
    p.highlight([(102, 118), (124, 78), (164, 52)], '#e3b37b', 130, 9, 2.2, seed=seed + 118)

    # --- подоконник
    sill = [(48, 298), (120, 292), (220, 296), (318, 290), (392, 296), (388, 316), (330, 326), (220, 330), (110, 326), (48, 316)]
    p.paint_soft(blob(230, 334, 190, 18, seed=seed + 120), (50, 32, 22), blur=8, alpha=80, smooth=False)
    p.paint(sill, '#a26a40', style, outline_w=8.2, seed=seed + 121, swath_mult=0.85)
    p.line([(72, 306), (150, 302), (238, 306), (318, 300), (374, 304)], style, 4.6, '#d29b66', seed=seed + 122, alpha=195, variation=0.3)
    p.line([(92, 318), (180, 314), (270, 318), (356, 312)], style, 4.2, '#7c4c2c', seed=seed + 123, alpha=190, variation=0.3)

    # --- шторы (бордовый бархат с золотой каймой)
    wine_c = '#7c2534'
    # левая штора: собирается в пучок и струится вниз
    left_curtain = [(28, 38), (72, 40), (96, 62), (94, 130), (84, 196), (92, 250), (74, 288), (30, 312), (8, 292), (30, 244), (26, 186), (14, 110), (10, 62)]
    p.paint(left_curtain, wine_c, style, outline_w=8.5, seed=seed + 130, swath_mult=1.05)
    for i, pts in enumerate([[(38, 62), (28, 128), (40, 198), (52, 250)], [(62, 58), (56, 130), (66, 196), (62, 238)], [(82, 78), (78, 140), (80, 206), (72, 250)]]):
        p.line(pts, style, 6.0, '#4e1421', seed=seed + 132 + i, alpha=205, variation=0.3, smooth=True)
        p.line([(x + 5, y) for x, y in pts], style, 4.0, '#b9576e', seed=seed + 136 + i, alpha=140, variation=0.3, smooth=True)
    # золотая кайма по внутреннему краю
    p.line([(72, 44), (96, 68), (94, 132), (84, 196), (92, 250), (76, 286)], style, 6.4, '#d9a94e', seed=seed + 140, variation=0.3)
    # подхват с кистью
    p.line([(22, 228), (58, 244), (96, 228)], style, 11.0, '#d9a94e', seed=seed + 141, variation=0.2)
    p.line([(22, 228), (58, 244), (96, 228)], style, 4.2, '#8a6426', seed=seed + 142, alpha=190, variation=0.2)
    p.paint(blob(60, 250, 12, 12, seed=seed + 143, n=7, irregularity=0.1), '#e0ae52', style, outline_w=4.6, seed=seed + 143, smooth=False, swath_mult=0.4, vol_mult=0.5)
    tassel = [(50, 258), (70, 258), (78, 292), (58, 300), (44, 290)]
    p.paint(tassel, '#d9a94e', style, outline_w=4.8, seed=seed + 144, swath_mult=0.4, vol_mult=0.5)
    for k in range(3):
        p.line([(54 + k * 6, 268), (52 + k * 7, 294)], style, 3.0, '#8a6426', seed=seed + 146 + k, alpha=200)
    # правая штора
    right_curtain = [(414, 38), (370, 42), (346, 66), (348, 130), (356, 194), (346, 244), (362, 276), (404, 296), (428, 274), (404, 240), (410, 178), (422, 108), (430, 60)]
    p.paint(right_curtain, shade(wine_c, 0.96), style, outline_w=8.5, seed=seed + 150, swath_mult=1.05)
    for i, pts in enumerate([[(402, 62), (412, 124), (398, 190), (386, 238)], [(380, 58), (386, 128), (376, 192), (378, 232)], [(360, 80), (364, 138), (362, 196), (366, 238)]]):
        p.line(pts, style, 6.0, '#4e1421', seed=seed + 152 + i, alpha=205, variation=0.3, smooth=True)
        p.line([(x - 5, y) for x, y in pts], style, 4.0, '#b9576e', seed=seed + 156 + i, alpha=140, variation=0.3, smooth=True)
    p.line([(370, 46), (346, 70), (348, 132), (356, 194), (346, 244), (362, 276)], style, 6.4, '#d9a94e', seed=seed + 160, variation=0.3)
    p.line([(418, 226), (384, 242), (348, 226)], style, 11.0, '#d9a94e', seed=seed + 161, variation=0.2)
    p.line([(418, 226), (384, 242), (348, 226)], style, 4.2, '#8a6426', seed=seed + 162, alpha=190, variation=0.2)
    p.paint(blob(384, 248, 12, 12, seed=seed + 163, n=7, irregularity=0.1), '#e0ae52', style, outline_w=4.6, seed=seed + 163, smooth=False, swath_mult=0.4, vol_mult=0.5)
    tassel2 = [(374, 256), (394, 256), (400, 292), (380, 298), (368, 290)]
    p.paint(tassel2, '#d9a94e', style, outline_w=4.8, seed=seed + 164, swath_mult=0.4, vol_mult=0.5)
    for k in range(3):
        p.line([(378 + k * 6, 266), (376 + k * 7, 292)], style, 3.0, '#8a6426', seed=seed + 166 + k, alpha=200)
    # верхний ламбрекен-сваг
    swag = [(30, 34), (118, 22), (222, 30), (324, 20), (418, 34), (402, 70), (352, 88), (286, 74), (222, 96), (152, 76), (82, 90), (44, 68)]
    p.paint(swag, shade(wine_c, 1.06), style, outline_w=8.5, seed=seed + 170, swath_mult=0.95)
    for i, pts in enumerate([[(64, 42), (108, 52), (156, 46)], [(164, 58), (216, 72), (272, 60)], [(286, 58), (336, 66), (382, 50)]]):
        p.line(pts, style, 5.2, '#4e1421', seed=seed + 172 + i, alpha=200, variation=0.3)
        p.line([(x, y + 5) for x, y in pts], style, 3.6, '#c16a7e', seed=seed + 176 + i, alpha=140, variation=0.3)
    p.line([(44, 68), (82, 90), (152, 76), (222, 96), (286, 74), (352, 88), (402, 70)], style, 7.0, '#d9a94e', seed=seed + 180, variation=0.28)
    for k in range(11):
        t_ = k / 10.0
        # «бахрома» по нижней дуге свага
        xs = [44, 82, 152, 222, 286, 352, 402]
        fx = 44 + (402 - 44) * t_
        fy = 52 + 36 * (math.sin(t_ * math.pi) ** 0.8) + 5 * math.sin(t_ * 13 + 1)
        p.line([(fx, fy), (fx + 2 * math.sin(t_ * 9), fy + 13 + 3 * math.sin(t_ * 17))], style, 4.0, '#d9a94e', seed=seed + 182 + k, variation=0.3)
        p.dot(fx, fy + 17 + 2 * math.sin(t_ * 9), 3.4, '#f0cd7f', seed=seed + 196 + k, outline=False)

    # --- кошечка Цицила на подоконнике (сидит, смотрит на зрителя)
    _draw_cat(p, 302, 286, 1.0, style, seed + 220)
    # звёздочки-искорки и пар от воображаемого чая? лёгкие акценты
    for i, (sx_, sy_, sr) in enumerate([(132, 92, 6), (318, 84, 5), (500, 140, 6), (678, 54, 5)]):
        p.line([(sx_ - sr, sy_), (sx_ + sr, sy_)], style, 3.6, '#ffe6a8', seed=seed + 480 + i, alpha=210)
        p.line([(sx_, sy_ - sr), (sx_, sy_ + sr)], style, 3.6, '#ffe6a8', seed=seed + 490 + i, alpha=210)

    # --- виноградная лоза на стене (справа)
    vine = [(430, 80), (470, 64), (512, 82), (548, 62), (592, 84), (634, 66), (678, 88)]
    p.line(vine, style, 9.0, '#4f6f3a', seed=seed + 300, variation=0.3)
    p.line(vine, style, 3.8, '#7fa35a', seed=seed + 301, alpha=165, variation=0.3)
    for i, (lx, ly, ang, sc_) in enumerate([(456, 58, -0.7, 0.9), (494, 76, 0.6, 0.8), (532, 56, -0.5, 0.95), (570, 72, 0.7, 0.85), (610, 62, -0.6, 0.9), (652, 76, 0.55, 0.8), (690, 68, -0.4, 0.7)]):
        _leaf_cluster(p, lx, ly, sc_ * 1.15, style, seed + 310 + i * 7, ang)
    # гроздья винограда (каждая ягода уникальна)
    rng = np.random.default_rng(seed + 330)
    for gi, (gx, gy, gs) in enumerate([(522, 102, 1.0), (648, 98, 0.82), (592, 110, 0.7)]):
        p.line([(gx, gy - 22 * gs), (gx + 4 * gs, gy - 32 * gs), (gx + 16 * gs, gy - 38 * gs)], style, 4.6, '#4f6f3a', seed=seed + 332 + gi)
        for k in range(8):
            row = int((-1 + math.sqrt(1 + 8 * k)) / 2)
            col = k - row * (row + 1) // 2
            bx = gx + (col - row * 0.5) * 15 * gs + rng.uniform(-2, 2)
            by = gy + row * 12 * gs + rng.uniform(-2, 2)
            colr = ['#733f7e', '#8a4a8f', '#5f326c', '#9a5798'][k % 4]
            p.paint(blob(bx, by, 9.5 * gs, 9.8 * gs, seed=seed + 340 + gi * 10 + k, n=7, irregularity=0.1), colr, style, outline_w=4.0, seed=seed + 340 + gi * 10 + k, smooth=False, swath_mult=0.3, vol_mult=0.5)
            p.highlight([(bx - 3, by - 4), (bx - 1, by - 6)], '#e2b8e2', 190, 3.4, 0.4, seed=seed + 360 + gi * 10 + k)

    # --- консольный столик с кувшином и бокалом
    table_top = [(440, 296), (512, 288), (602, 292), (694, 284), (708, 300), (688, 316), (598, 320), (504, 318), (436, 312)]
    p.paint_soft(blob(574, 350, 144, 22, seed=seed + 380), (48, 30, 20), blur=8, alpha=85, smooth=False)
    # ножки-завитки
    for i, (leg_pts) in enumerate([[(466, 310), (456, 336), (466, 362), (482, 374)], [(676, 308), (686, 334), (676, 360), (660, 374)]]):
        p.line(leg_pts, style, 15.0, '#6d4228', seed=seed + 382 + i, variation=0.25)
        p.line(leg_pts, style, 5.2, '#b9804c', seed=seed + 384 + i, variation=0.3, alpha=170)
    p.paint(table_top, '#7c4c2f', style, outline_w=8.2, seed=seed + 386, swath_mult=0.85)
    p.line([(460, 302), (540, 298), (620, 302), (690, 294)], style, 4.4, '#c08a56', seed=seed + 387, alpha=185, variation=0.3)

    # глиняный кувшин
    jug_base_y = 304
    jug = [(514, 166), (520, 182), (500, 200), (478, 228), (474, 262), (486, 292), (522, 300), (558, 296), (574, 268), (572, 232), (552, 200), (536, 180), (540, 164)]
    # ручка
    handle = [(558, 208), (596, 198), (608, 232), (588, 264), (568, 270)]
    p.line(handle, style, 19.0, '#a95531', seed=seed + 400, variation=0.2)
    p.line(handle, style, 7.0, '#d98a5e', seed=seed + 401, variation=0.3, alpha=160)
    p.paint(jug, '#b75a36', style, outline_w=8.2, seed=seed + 402, swath_mult=1.0)
    # горлышко и орнамент
    neck = [(504, 158), (520, 148), (540, 150), (550, 160), (540, 176), (514, 178)]
    p.paint(neck, '#c46a43', style, outline_w=7.2, seed=seed + 403, swath_mult=0.6)
    p.line([(492, 236), (512, 246), (538, 242), (562, 248), (570, 236)], style, 5.4, '#e6bb63', seed=seed + 404, variation=0.3)
    p.line([(488, 252), (514, 262), (544, 258), (568, 264)], style, 4.0, '#e6bb63', seed=seed + 405, variation=0.3, alpha=210)
    for i, (dx_, dy_) in enumerate([(506, 270), (526, 274), (548, 272)]):
        p.dot(dx_, dy_, 4.6, '#f0d08a', seed=seed + 406 + i, style=style, outline_w=2.2)
    p.highlight([(494, 210), (486, 240), (492, 272)], '#f2b085', 150, 12, 2.2, seed=seed + 410)
    p.highlight([(520, 158), (508, 166)], '#ffe0c0', 190, 7, 1.4, seed=seed + 411)
    # бокал вина рядом
    gx = 636
    glass_bowl = [(612, 214), (616, 246), (628, 266), (640, 272), (652, 264), (662, 242), (664, 214), (652, 206), (624, 206)]
    p.line([(638, 270), (638, 296)], style, 7.5, '#d8cfc0', seed=seed + 420, variation=0.15)
    p.paint(blob(638, 298, 22, 6, seed=seed + 421, n=7, irregularity=0.08), '#d8cfc0', style, outline_w=5.2, seed=seed + 421, smooth=False, swath_mult=0.3, vol_mult=0.4)
    p.paint(glass_bowl, '#efe6d8', style, outline_w=6.4, seed=seed + 422, swath_mult=0.45, vol_mult=0.35)
    wine = [(617, 234), (620, 248), (630, 263), (640, 268), (650, 262), (658, 244), (661, 232), (646, 226), (630, 228)]
    p.paint(wine, '#822338', style, outline_w=4.4, seed=seed + 423, swath_mult=0.7, vol_mult=0.7)
    p.highlight([(624, 216), (622, 232), (626, 246)], '#fffdf6', 155, 5.0, 1.0, seed=seed + 424)
    p.dot(640, 238, 3.4, '#e8a0a8', seed=seed + 425, outline=False)

    return p.finish(paper=True, paper_strength=0.55, seed=seed)


def _draw_cat(p, cx, base_y, scale, style: Style, seed):
    """Рыжая кошечка Цицила: большие глаза, полосатая шубка, пушистый хвост."""
    fur = '#e29a55'
    fur_d = '#b96c36'
    cream = '#fff0d8'
    s = scale
    # тень на подоконнике
    p.paint_soft(blob(cx + 4 * s, base_y + 2 * s, 52 * s, 9 * s, seed=seed + 1), (52, 32, 20), blur=4, alpha=100, smooth=False)
    # хвост, закрученный вокруг лап (уникальная дуга)
    tail = [(cx + 18 * s, base_y - 18 * s), (cx + 52 * s, base_y - 10 * s), (cx + 68 * s, base_y - 30 * s), (cx + 56 * s, base_y - 48 * s), (cx + 44 * s, base_y - 40 * s)]
    p.line(tail, style, 22 * s, fur_d, seed=seed + 3, variation=0.25)
    p.line(tail, style, 6.2 * s, style.ink, seed=seed + 3, variation=0.25)
    for i, (tx, ty) in enumerate([(cx + 34 * s, base_y - 12 * s), (cx + 54 * s, base_y - 18 * s), (cx + 65 * s, base_y - 34 * s)]):
        p.line([(tx, ty - 7 * s), (tx + 4 * s, ty + 7 * s)], style, 5.2 * s, '#8f4f28', seed=seed + 5 + i, alpha=210)
    p.line([(cx + 20 * s, base_y - 24 * s), (cx + 44 * s, base_y - 18 * s), (cx + 58 * s, base_y - 30 * s)], style, 5.5 * s, fur, seed=seed + 8, variation=0.25)
    # тело (сидит, пухлое)
    body = [(cx - 34 * s, base_y - 4 * s), (cx - 30 * s, base_y - 40 * s), (cx - 14 * s, base_y - 58 * s), (cx + 14 * s, base_y - 58 * s),
            (cx + 32 * s, base_y - 38 * s), (cx + 36 * s, base_y - 6 * s), (cx + 4 * s, base_y + 2 * s)]
    p.paint(body, fur, style, outline_w=7.2 * s, seed=seed + 10, swath_mult=0.8)
    # светлая грудка
    chest = [(cx - 16 * s, base_y - 8 * s), (cx - 14 * s, base_y - 34 * s), (cx, base_y - 42 * s), (cx + 14 * s, base_y - 32 * s), (cx + 14 * s, base_y - 6 * s), (cx, base_y - 2 * s)]
    p.paint(chest, cream, style, outline_w=0, seed=seed + 11, swath_mult=0.5, vol_mult=0.5, edge_mult=0.4)
    # лапки
    for i, (fx, fy, fw, fh) in enumerate([(cx - 22 * s, base_y - 4 * s, 20 * s, 10 * s), (cx + 4 * s, base_y - 3 * s, 21 * s, 10 * s)]):
        p.paint(blob(fx, fy, fw, fh, seed=seed + 15 + i, irregularity=0.08), cream, style, outline_w=5.0 * s, seed=seed + 15 + i, smooth=False, swath_mult=0.3, vol_mult=0.4)
        for k in range(2):
            p.line([(fx + (-4 + k * 6) * s, fy - 2 * s), (fx + (-4 + k * 6) * s, fy + 5 * s)], style, 3.0 * s, '#a9794f', seed=seed + 18 + i * 2 + k, alpha=200)
    # полоски на боку
    for i, (sx_, sy_, ex_, ey_) in enumerate([(cx - 28 * s, base_y - 38 * s, cx - 18 * s, base_y - 30 * s), (cx + 24 * s, base_y - 36 * s, cx + 16 * s, base_y - 26 * s), (cx - 26 * s, base_y - 22 * s, cx - 18 * s, base_y - 16 * s)]):
        p.line([(sx_, sy_), (ex_, ey_)], style, 6.0 * s, fur_d, seed=seed + 22 + i, variation=0.3, alpha=220)
    # голова (большая, почти круглая, чуть наклонена)
    hx, hy = cx + 2 * s, base_y - 74 * s
    # ушки
    for i, ear in enumerate([[(hx - 36 * s, hy - 20 * s), (hx - 42 * s, hy - 52 * s), (hx - 16 * s, hy - 36 * s)],
                             [(hx + 18 * s, hy - 36 * s), (hx + 44 * s, hy - 52 * s), (hx + 38 * s, hy - 18 * s)]]):
        p.paint(ear, fur, style, outline_w=6.8 * s, seed=seed + 30 + i, swath_mult=0.4, vol_mult=0.5)
        inner = [(ear[0][0] + (5 * s if i == 0 else -3 * s), ear[0][1] + 3 * s), (ear[1][0] + (4 * s if i == 0 else -6 * s), ear[1][1] + 9 * s), (ear[2][0] + (-4 * s if i == 0 else 4 * s), ear[2][1] + 7 * s)]
        p.paint(inner, '#ef9d9d', style, outline_w=0, seed=seed + 32 + i, swath_mult=0.2, vol_mult=0.3, edge_mult=0.3)
    head = [(hx - 42 * s, hy - 18 * s), (hx - 30 * s, hy - 42 * s), (hx + 2 * s, hy - 48 * s), (hx + 32 * s, hy - 40 * s), (hx + 46 * s, hy - 16 * s),
            (hx + 42 * s, hy + 14 * s), (hx + 20 * s, hy + 34 * s), (hx - 8 * s, hy + 36 * s), (hx - 34 * s, hy + 24 * s), (hx - 44 * s, hy + 2 * s)]
    p.paint(head, fur, style, outline_w=7.6 * s, seed=seed + 36, swath_mult=0.75)
    # полоски на лбу
    for i, pts in enumerate([[(hx - 8 * s, hy - 44 * s), (hx - 4 * s, hy - 30 * s), (hx - 10 * s, hy - 24 * s)],
                             [(hx + 6 * s, hy - 45 * s), (hx + 8 * s, hy - 31 * s), (hx + 4 * s, hy - 24 * s)],
                             [(hx + 20 * s, hy - 40 * s), (hx + 18 * s, hy - 28 * s), (hx + 24 * s, hy - 22 * s)]]):
        p.line(pts, style, 5.6 * s, fur_d, seed=seed + 40 + i, variation=0.3, alpha=225)
    # мордочка: щёчки и подбородок
    p.paint(blob(hx - 14 * s, hy + 18 * s, 22 * s, 16 * s, seed=seed + 45, irregularity=0.08), cream, style, outline_w=0, seed=seed + 45, smooth=False, swath_mult=0.4, vol_mult=0.4, edge_mult=0.3)
    p.paint(blob(hx + 16 * s, hy + 18 * s, 21 * s, 16 * s, seed=seed + 46, irregularity=0.08), cream, style, outline_w=0, seed=seed + 46, smooth=False, swath_mult=0.4, vol_mult=0.4, edge_mult=0.3)
    # глаза большие, зелёно-жёлтые, как у кошечки из мультфильма
    for i, (ex, ey, erx, ery) in enumerate([(hx - 17 * s, hy - 4 * s, 15.5 * s, 17.5 * s), (hx + 17 * s, hy - 4 * s, 15.5 * s, 17.5 * s)]):
        eye = blob(ex, ey, erx, ery, seed=seed + 50 + i, n=8, irregularity=0.04, pointy_top=0.15)
        p.paint(eye, '#f6f1dc', style, outline_w=5.8 * s, seed=seed + 50 + i, smooth=False, swath_mult=0.3, vol_mult=0.3, edge_mult=0.3)
        iris = blob(ex + 1.5 * s, ey + 1.5 * s, 10.5 * s, 14 * s, seed=seed + 54 + i, n=8, irregularity=0.05)
        p.paint(iris, '#b7d264', style, outline_w=3.6 * s, seed=seed + 54 + i, smooth=False, swath_mult=0.3, vol_mult=0.4, edge_mult=0.3)
        pupil = blob(ex + 2 * s, ey + 2 * s, 3.4 * s, 11.5 * s, seed=seed + 58 + i, n=7, irregularity=0.08)
        p.paint(pupil, '#241812', style, outline_w=0, seed=seed + 58 + i, smooth=False, swath_mult=0.1, vol_mult=0.2, edge_mult=0.2)
        p.dot(ex - 4.5 * s, ey - 5 * s, 3.2 * s, '#fffdf2', seed=seed + 62 + i, outline=False)
        p.dot(ex + 5 * s, ey + 7 * s, 1.8 * s, '#fffdf2', seed=seed + 64 + i, outline=False)
        # верхнее веко
        p.line([(ex - erx * 0.9, ey - ery * 0.36), (ex, ey - ery * 1.04), (ex + erx * 0.9, ey - ery * 0.36)], style, 5.6 * s, '#2b1b15', seed=seed + 66 + i, variation=0.22)
    # носик-треугольничек и улыбка
    nose = [(hx - 7 * s, hy + 13 * s), (hx + 2 * s, hy + 9 * s), (hx + 9 * s, hy + 13 * s), (hx + 2 * s, hy + 20 * s)]
    p.paint(nose, '#dd8a8a', style, outline_w=4.6 * s, seed=seed + 70, swath_mult=0.25, vol_mult=0.3)
    p.line([(hx + 1 * s, hy + 20 * s), (hx - 2 * s, hy + 27 * s), (hx - 12 * s, hy + 28 * s), (hx - 18 * s, hy + 22 * s)], style, 4.8 * s, '#3a231b', seed=seed + 71, variation=0.25, smooth=True)
    p.line([(hx + 1 * s, hy + 27 * s), (hx + 10 * s, hy + 28 * s), (hx + 18 * s, hy + 22 * s)], style, 4.8 * s, '#3a231b', seed=seed + 72, variation=0.25, smooth=True)
    # усы (все разной длины)
    for i, (x1, y1, x2, y2) in enumerate([(hx - 24 * s, hy + 18 * s, hx - 52 * s, hy + 12 * s), (hx - 24 * s, hy + 23 * s, hx - 50 * s, hy + 26 * s),
                                          (hx + 26 * s, hy + 16 * s, hx + 54 * s, hy + 10 * s), (hx + 26 * s, hy + 22 * s, hx + 52 * s, hy + 27 * s)]):
        p.line([(x1, y1), ((x1 + x2) / 2, (y1 + y2) / 2 - 3 * s), (x2, y2)], style, 3.4 * s, '#3a231b', seed=seed + 74 + i, variation=0.3)
    # сердечко-настроение и лёгкий румянец
    p.paint_soft(blob(hx - 34 * s, hy + 12 * s, 10 * s, 6 * s, seed=seed + 80), '#e88282', blur=3, alpha=110, smooth=False)
    p.paint_soft(blob(hx + 34 * s, hy + 12 * s, 10 * s, 6 * s, seed=seed + 81), '#e88282', blur=3, alpha=110, smooth=False)


if __name__ == '__main__':
    out = os.path.join(os.path.dirname(__file__), 'out')
    os.makedirs(out, exist_ok=True)
    sheet = Image.new('RGBA', (520 * 3, 460), (238, 225, 202, 255))
    for i, k in enumerate('ABC'):
        img = draw_khinkali_plate(STYLES[k], S=2, seed=505 + i * 13)
        img.save(os.path.join(out, f'khinkali_{k}.png'))
        sheet.alpha_composite(img, (i * 520, 0))
    sheet.save(os.path.join(out, 'khinkali_ABC.png'))
    sheet2 = Image.new('RGBA', (460 * 3, 360), (238, 225, 202, 255))
    for i, k in enumerate('ABC'):
        img = draw_hachapuri_boat(STYLES[k], S=2, seed=707 + i * 13)
        img.save(os.path.join(out, f'hachapuri_{k}.png'))
        sheet2.alpha_composite(img, (i * 460, 0))
    sheet2.save(os.path.join(out, 'hachapuri_ABC.png'))
    sheet3 = Image.new('RGBA', (720 * 3, 400), (238, 225, 202, 255))
    for i, k in enumerate('ABC'):
        img = draw_interior(STYLES[k], S=2, seed=808 + i * 13)
        img.save(os.path.join(out, f'interior_{k}.png'))
        sheet3.alpha_composite(img, (i * 720, 0))
    sheet3.save(os.path.join(out, 'interior_ABC.png'))
    print('food & interior done')
