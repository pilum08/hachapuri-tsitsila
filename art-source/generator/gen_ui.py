# -*- coding: utf-8 -*-
"""Иконка приложения, заглавный логотип, фоны меню и кухни, мелкие игровые иконки."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(__file__))
from sketchkit import *
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GOLD = '#e7b54a'
GOLD_D = '#b8862e'
GOLD_L = '#ffe19a'
GOLD_LIGHT = '#ffe19a'
from gen_hall import diamond


def load_art(rel):
    return Image.open(os.path.join(ROOT, 'art', rel)).convert('RGBA')


def paste_center(sk, img, cx, cy, w=None, h=None, angle=0.0):
    if w is not None and h is not None:
        img = img.resize((int(w * sk.s), int(h * sk.s)), Image.LANCZOS)
    elif w is not None:
        hh = int(w * sk.s * img.height / img.width)
        img = img.resize((int(w * sk.s), hh), Image.LANCZOS)
    if angle:
        img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    x = int(cx * sk.s - img.width / 2)
    y = int(cy * sk.s - img.height / 2)
    sk.img.alpha_composite(img, (x, y))
    sk.draw = ImageDraw.Draw(sk.img)


def text_sticker(text, size, title=True, fill=CREAM, stroke=INK, stroke_w=10, angle=0.0, shadow=(6, 8, '#3a1c14'), scale=2):
    """Готовая картинка с крупной надписью (с обводкой, тенью и поворотом)."""
    font = ImageFont.truetype(FONT_TITLE if title else FONT_BODY, size * scale)
    pad = 40
    dummy = Image.new('RGBA', (10, 10))
    dd = ImageDraw.Draw(dummy)
    bbox = dd.textbbox((0, 0), text, font=font, stroke_width=stroke_w * scale)
    w = bbox[2] - bbox[0] + pad * 2
    h = bbox[3] - bbox[1] + pad * 2
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if shadow:
        dx, dy, scol = shadow
        d.text((pad - bbox[0] + dx * scale, pad - bbox[1] + dy * scale), text, font=font, fill=rgba(scol), stroke_width=stroke_w * scale, stroke_fill=rgba(scol))
    d.text((pad - bbox[0], pad - bbox[1]), text, font=font, fill=rgba(fill), stroke_width=stroke_w * scale, stroke_fill=rgba(stroke))
    if angle:
        lay = lay.rotate(angle, resample=Image.BICUBIC, expand=True)
    return lay


# ---------------------------------------------------------------- логотип

def make_title():
    W, H = 1100, 330
    sk = Sketch(W, H, scale=2)
    # верхняя строка
    l1 = text_sticker('ХАЧАПУРИ', 124, True, fill='#fff1d6', stroke=INK, stroke_w=15, angle=1.8, shadow=(8, 10, '#3a1a12'))
    paste_logical(sk, l1, 550 - 14, 92)
    # нижняя строка — золотая
    l2 = text_sticker('ЦИЦИЛА', 168, True, fill='#ffc247', stroke=INK, stroke_w=18, angle=-2.0, shadow=(9, 12, '#3a1a12'))
    paste_logical(sk, l2, 566, 232)
    # небольшие хинкали и хачапури по бокам
    kh = load_art('dishes/khinkali.png')
    ad = load_art('dishes/khachapuri_adjar.png')
    paste_center(sk, kh, 86, 190, 190, 190, angle=8)
    paste_center(sk, ad, 1016, 186, 196, 196, angle=-7)
    # звёздочки и листики
    for i, (x, y, r) in enumerate([(222, 30, 9), (884, 32, 10), (297, 74, 6), (806, 72, 6), (505, 312, 7), (620, 308, 5), (364, 276, 5), (744, 278, 6)]):
        sk.line([(x - r, y), (x + r, y)], GOLD, 4, seed=i, passes=1)
        sk.line([(x, y - r), (x, y + r)], GOLD, 4, seed=10 + i, passes=1)
    for i, (x, y, a) in enumerate([(180, 286, -25), (938, 284, 25), (160, 140, 30), (962, 138, -30)]):
        sk.ellipse(x, y, 15, 7, '#6a9c4a', outline=INK, lw=3.5, seed=20 + i, rot=math.radians(a))
    return sk.finish(grain=0.7)


def paste_logical(sk, img, cx, cy):
    x = int(cx * sk.s - img.width / 2)
    y = int(cy * sk.s - img.height / 2)
    sk.img.alpha_composite(img, (x, y))
    sk.draw = ImageDraw.Draw(sk.img)


# ---------------------------------------------------------------- иконка

def make_icon():
    sk = Sketch(512, 512, scale=2)
    sk.draw.rectangle([0, 0, 1024, 1024], fill=rgba('#6f1a2a'))
    # лучи-солнце
    lay, d = sk.layer()
    for i in range(24):
        a0 = 2 * math.pi * i / 24
        a1 = a0 + math.pi / 24
        pts = [(256, 270), (256 + math.cos(a0) * 520, 270 + math.sin(a0) * 520), (256 + math.cos(a1) * 520, 270 + math.sin(a1) * 520)]
        d.polygon(sk.pp(pts), fill=rgba('#d9a441' if i % 2 else '#8f2534', 150))
    sk.blend(lay)
    blotches(sk, (0, 0, 512, 512), ['#a12c40', '#4f0f1c'], 14, alpha=45, blur=26, seed=4, size=(0.08, 0.22))
    # золотая рамка с орнаментом
    sk.rrect(14, 14, 498, 498, 46, (0, 0, 0, 0), outline=GOLD, lw=10, seed=5)
    sk.rrect(28, 28, 484, 484, 38, (0, 0, 0, 0), outline=GOLD_D, lw=4, seed=6)
    for i in range(20):
        t = i / 20.0
        # ромбики по углам и сторонам
        for (x, y) in [(40 + t * 432, 22), (40 + t * 432, 490)]:
            diamond(sk, x, y, 8, 7, GOLD_L, outline='#8a5a1e', lw=2.5, seed=i)
    for (x, y) in [(22, 40), (22, 256), (22, 472), (490, 40), (490, 256), (490, 472)]:
        diamond(sk, x, y, 8, 9, GOLD, outline='#8a5a1e', lw=2.5, seed=x + y)
    # тарелка-медальон
    sk.ellipse(256, 252, 198, 198, '#f7e3bd', outline=INK, lw=12, seed=10, hatch=('#d9b77e', 14, -35, 35, 3.0), wash=('#fff8e8', 55, 14))
    sk.ellipse(256, 252, 178, 178, (0, 0, 0, 0), outline='#c8872e', lw=7, seed=11)
    for i in range(24):
        a = 2 * math.pi * i / 24
        sk.ellipse(256 + math.cos(a) * 188, 252 + math.sin(a) * 188, 6, 6, '#8f2f33', outline=None, seed=20 + i)
    # пар
    for i, dx in enumerate([-62, 0, 62]):
        pts = [(256 + dx + math.sin(k * 1.3 + i) * 12, 96 - k * 17) for k in range(4)]
        lay, d = sk.layer()
        d.line(sk.pp(catmull_rom(pts, 10)), fill=(255, 250, 235, 190), width=int(10 * sk.s), joint='curve')
        sk.blend(lay, blur=1.2)
    # хинкали-маскот
    from gen_food import draw_khinkali
    draw_khinkali(sk, 256, 270, 2.28, seed=31)
    # лицо
    for i, ex in enumerate([216, 296]):
        sk.ellipse(ex, 286, 26, 30, WHITE, lw=7, seed=40 + i)
        sk.ellipse(ex + (4 if i == 0 else -4), 290, 12, 15, '#2a1a14', outline=None, seed=42 + i)
        sk.ellipse(ex - 2, 280, 4.5, 5, WHITE, outline=None, seed=44 + i)
    # румянец
    sk.ellipse(184, 326, 17, 10, '#e8786a', outline=None, seed=46)
    sk.ellipse(328, 326, 17, 10, '#e8786a', outline=None, seed=47)
    # улыбка
    mouth = [(232, 336), (246, 354), (266, 358), (286, 346), (278, 356), (256, 368), (236, 356)]
    sk.poly(mouth, '#7b2d2a', outline=INK, lw=6, seed=48, smooth=True)
    sk.ellipse(256, 358, 12, 6, '#e87878', outline=None, seed=49)
    # маленькие ручки
    for sx in (-1, 1):
        sk.ellipse(256 + sx * 124, 366, 17, 14, DOUGH if 'DOUGH' in globals() else '#f0d6a4', outline=INK, lw=6, seed=50 + sx)
    # ленточка с названием
    rib = [(42, 432), (470, 432), (486, 460), (470, 488), (42, 488), (26, 460)]
    sk.poly(rib, '#8f2534', outline=INK, lw=8, seed=60, wobble=1.0, hatch=('#5e1420', 10, -25, 45, 2.2))
    sk.line([(44, 440), (468, 440)], GOLD, 4, seed=61, passes=1)
    sk.line([(44, 480), (468, 480)], GOLD, 4, seed=62, passes=1)
    sk.text(256, 461, 'ХАЧАПУРИ ЦИЦИЛА', 41, '#fff1d6', title=True, anchor='mm', stroke=3, stroke_fill=INK)
    return sk.finish(grain=0.6)


def make_splash():
    sk = Sketch(960, 480, scale=2)
    sk.draw.rectangle([0, 0, 1920, 960], fill=rgba('#2a1812'))
    blotches(sk, (0, 0, 960, 480), ['#3f2418', '#1f120d', '#5a2a1e'], 14, alpha=60, blur=30, seed=1, size=(0.1, 0.25))
    paste_center(sk, load_art('ui/title.png'), 480, 190, 760, 228)
    sk.text(480, 372, 'уютный симулятор грузинского ресторана', 30, '#f3d9a8', anchor='mm')
    for i, (x, y) in enumerate([(160, 100), (800, 100), (120, 360), (840, 360), (250, 400), (710, 400)]):
        sk.line([(x - 8, y), (x + 8, y)], GOLD, 4, seed=i, passes=1)
        sk.line([(x, y - 8), (x, y + 8)], GOLD, 4, seed=10 + i, passes=1)
    return sk.finish(grain=0.9)


# ---------------------------------------------------------------- фоны

def _facade(sk):
    """Уютный фасад ресторана на фоне вечерних гор."""
    rnd = random.Random(5)
    # небо
    for y in range(0, 420):
        t = y / 420.0
        col = mix('#243a5e', '#f2a566', t ** 1.25)
        sk.draw.rectangle([0, y * sk.s, 1280 * sk.s, y * sk.s + sk.s + 1], fill=rgba(col))
    # звёзды
    for i in range(70):
        x, y = rnd.uniform(0, 1280), rnd.uniform(0, 240)
        sk.ellipse(x, y, rnd.uniform(1.2, 2.8), rnd.uniform(1.2, 2.8), '#fff3d0', outline=None, seed=i)
    # луна
    glow(sk, 1100, 120, 105, 105, '#ffe8b0', 100, 20)
    sk.ellipse(1100, 120, 54, 54, '#ffe9b8', lw=6, seed=2)
    sk.ellipse(1082, 104, 12, 10, '#edd59c', outline=None, seed=3)
    sk.ellipse(1118, 136, 9, 8, '#edd59c', outline=None, seed=4)
    # дальние горы
    far = [(0, 380), (80, 300), (150, 340), (240, 250), (330, 330), (420, 280), (520, 360), (640, 290), (740, 350), (860, 270), (960, 330), (1060, 290), (1160, 340), (1280, 300), (1280, 520), (0, 520)]
    sk.poly(far, '#5c6f96', outline='#3a4a6a', lw=5, seed=10, hatch=('#47597e', 14, -35, 45, 2.4))
    for i, pts in enumerate([[(240, 250), (272, 288), (250, 302), (232, 288), (216, 302), (204, 286)], [(860, 270), (894, 306), (874, 318), (854, 304), (838, 318), (826, 300)], [(640, 290), (666, 318), (650, 328), (634, 318), (622, 328)]]):
        sk.poly(pts, '#f6ecda', outline='#8392ae', lw=4, seed=20 + i)
    # ближние холмы
    hills = [(0, 420), (150, 380), (310, 410), (470, 370), (650, 405), (820, 372), (1010, 410), (1150, 382), (1280, 405), (1280, 620), (0, 620)]
    sk.poly(hills, '#55764a', outline='#314a2c', lw=6, seed=30, hatch=('#3f5c38', 13, -35, 55, 2.4))
    hills2 = [(0, 485), (180, 455), (360, 480), (560, 450), (760, 482), (980, 452), (1180, 486), (1280, 470), (1280, 720), (0, 720)]
    sk.poly(hills2, '#41603c', outline='#294026', lw=6, seed=31, hatch=('#2f4a2d', 12, -35, 55, 2.4))
    # кипарисы и деревья
    for i, (x, y, h) in enumerate([(150, 470, 120), (216, 480, 86), (1060, 478, 130), (1130, 468, 94), (1190, 482, 70), (80, 490, 70)]):
        sk.ellipse(x, y - h * 0.45, h * 0.22, h * 0.56, '#2f5132', lw=6, seed=40 + i, hatch=('#1f3a24', 8, -35, 60, 2.0))
        sk.line([(x, y), (x, y + 18)], '#3a2a1c', 7, seed=45 + i, passes=1)
    # терраса-двор
    sk.fill_poly(rect_points(0, 590, 1280, 720), '#9a7654', outline=INK, lw=6, seed=50, hatch=('#72553a', 16, -12, 55, 2.6), wash=('#c49a6a', 45, 14))
    for row, y in enumerate(range(606, 720, 34)):
        for x in range(-40 + (row % 2) * 45, 1280, 90):
            sk.rrect(x, y, x + 74, y + 24, 8, '#b08a62', outline='#72553a', lw=3, seed=x + y, wobble=1.4)
    # фасад
    fx0, fx1, fy0 = 330, 950, 350
    # стены
    sk.rrect(fx0, fy0 + 60, fx1, 640, 10, '#e6c691', lw=8, seed=60, hatch=('#c2a06a', 13, -35, 45, 2.6), wash=('#fff0cf', 45, 14))
    # каменный цоколь
    sk.rrect(fx0 - 6, 590, fx1 + 6, 646, 8, '#8d725d', lw=7, seed=61, hatch=('#5f4a3a', 11, -25, 55, 2.4))
    for x in range(fx0 + 10, fx1, 64):
        sk.line([(x, 594), (x + 6, 640)], '#5f4a3a', 4, seed=x, passes=1)
    # крыша
    roof = [(270, 372), (330, 324), (950, 324), (1010, 372), (990, 398), (290, 398)]
    sk.poly(roof, '#8f3a2f', outline=INK, lw=8, seed=62, hatch=('#5e211a', 10, -25, 60, 2.6), wash=('#c25a40', 45, 12))
    for i in range(1, 9):
        x = 290 + i * 80
        sk.line([(x, 326), (x - 10, 394)], '#5e211a', 4, seed=70 + i, passes=1)
    for i, y in enumerate([342, 362, 382]):
        sk.line([(292, y), (988, y)], '#5e211a', 4, seed=80 + i, passes=1)
    sk.rrect(300, 388, 980, 408, 8, '#f0d6a0', lw=6, seed=85)
    # труба и кошка на крыше? (кошка — символ ресторана)
    sk.rrect(840, 286, 890, 342, 6, '#9a5a3a', lw=6, seed=86, hatch=('#6b3f28', 8, -35, 55, 2.2))
    sk.rrect(832, 278, 898, 296, 6, '#b86a45', lw=6, seed=87)
    # окна с тёплым светом
    for i, wx in enumerate([fx0 + 46, fx1 - 196]):
        glow(sk, wx + 75, 480, 95, 85, '#ffd27a', 95, 16)
        sk.rrect(wx - 8, 418, wx + 158, 548, 10, '#7a4a2f', lw=7, seed=90 + i, hatch=('#55311e', 10, -35, 55, 2.4))
        sk.rrect(wx + 4, 430, wx + 146, 536, 8, '#ffd27a', lw=5, seed=92 + i, wash=('#fff0b0', 60, 10))
        # занавески
        sk.poly([(wx + 6, 432), (wx + 52, 432), (wx + 24, 500), (wx + 6, 500)], '#b8483a', lw=5, seed=94 + i, hatch=('#7e2a24', 7, -35, 55, 2.0))
        sk.poly([(wx + 144, 432), (wx + 98, 432), (wx + 126, 500), (wx + 144, 500)], '#b8483a', lw=5, seed=96 + i, hatch=('#7e2a24', 7, 35, 55, 2.0))
        sk.line([(wx + 75, 432), (wx + 75, 534)], '#7a4a2f', 8, seed=98 + i, passes=1)
        sk.line([(wx + 6, 482), (wx + 144, 482)], '#7a4a2f', 7, seed=100 + i, passes=1)
        # ящик с цветами
        sk.rrect(wx - 6, 546, wx + 156, 572, 8, '#8a5a34', lw=6, seed=102 + i, hatch=('#5f3a20', 7, -25, 55, 2.0))
        for k in range(7):
            bx = wx + 4 + k * 23
            sk.ellipse(bx, 544, 12, 7, '#4f8f3a', lw=4, seed=110 + i * 7 + k, rot=-0.4 + 0.15 * k)
            sk.ellipse(bx + 3, 534, 7, 7, ['#e8788a', '#f0c85a', '#d9485a'][k % 3], lw=3.5, seed=120 + i * 7 + k)
    # дверь по центру
    dx0, dx1 = 570, 710
    glow(sk, 640, 570, 95, 95, '#ffd27a', 80, 14)
    sk.rrect(dx0 - 10, 452, dx1 + 10, 640, 12, '#6b3f28', lw=8, seed=130, hatch=('#4a2a1c', 10, -35, 55, 2.4))
    sk.rrect(dx0, 462, dx1, 638, 8, '#a0623a', lw=6, seed=131, hatch=('#7a4a2f', 9, -35, 50, 2.2))
    sk.rrect(dx0 + 14, 478, dx1 - 14, 548, 6, '#ffe09a', lw=5, seed=132, wash=('#fff3cf', 60, 8))
    sk.line([(640, 480), (640, 546)], '#6b3f28', 6, seed=133, passes=1)
    sk.rrect(dx0 + 14, 562, dx1 - 14, 622, 6, '#b47848', lw=5, seed=134, hatch=('#7a4a2f', 8, 35, 45, 2.0))
    sk.ellipse(dx1 - 24, 580, 9, 9, GOLD, lw=4, seed=135)
    # вывеска над входом
    sk.rrect(518, 396, 762, 448, 10, '#5a2f1e', lw=7, seed=140, hatch=('#3a1c14', 9, -30, 55, 2.2))
    sk.rrect(526, 402, 754, 442, 7, (0, 0, 0, 0), outline=GOLD, lw=4, seed=141)
    sk.text(640, 423, 'ХАЧАПУРИ ЦИЦИЛА', 27, '#ffe4a8', title=True, stroke=2, stroke_fill='#3a1c14')
    # виноградные лозы по фасаду
    vine_pts = [(330, 410), (350, 440), (336, 480), (352, 520), (334, 560)]
    sk.line(catmull_rom(vine_pts, 10), '#3f6b32', 9, seed=150, passes=1)
    for i in range(7):
        x = 335 + (i % 2) * 20; y = 420 + i * 22
        sk.ellipse(x + 14, y, 16, 9, '#5e9440', lw=4.5, seed=160 + i, rot=0.6 if i % 2 else -0.5, hatch=('#3f6b32', 6, -35, 55, 1.8))
    for i, (x, y) in enumerate([(344, 486), (358, 468), (346, 508)]):
        sk.ellipse(x, y, 11, 11, '#7b3a7a', lw=4, seed=170 + i)
    sk.line(catmull_rom([(950, 410), (930, 450), (948, 500), (930, 540)], 10), '#3f6b32', 9, seed=180, passes=1)
    for i in range(6):
        x = 948 - (i % 2) * 18; y = 420 + i * 22
        sk.ellipse(x - 14, y, 16, 9, '#5e9440', lw=4.5, seed=190 + i, rot=-0.6 if i % 2 else 0.5)
    for i, (x, y) in enumerate([(938, 478), (924, 500), (940, 516)]):
        sk.ellipse(x, y, 10, 10, '#7b3a7a', lw=4, seed=200 + i)
    # гирлянда лампочек над входом
    gar = [(286, 400), (360, 426), (460, 418), (520, 404), (640, 390), (760, 404), (820, 418), (920, 426), (994, 400)]
    sk.line(catmull_rom(gar, 12), '#3a2a22', 5, smooth=True, seed=210, passes=1)
    for i in range(11):
        t = i / 10.0
        # приблизительная точка на проводе
        x = 286 + (994 - 286) * t
        y = 400 + 24 * math.sin(math.pi * t)
        glow(sk, x, y + 12, 26, 30, '#ffe08a', 90, 8)
        sk.ellipse(x, y + 10, 10, 14, '#ffe27a', outline=INK, lw=4, seed=220 + i)
    # вывеска поверх гирлянды
    sk.rrect(494, 378, 786, 440, 10, '#5a2f1e', lw=8, seed=225, hatch=('#3a1c14', 9, -30, 55, 2.2))
    sk.rrect(502, 385, 778, 433, 7, (0, 0, 0, 0), outline=GOLD, lw=4, seed=226)
    sk.text(640, 410, 'ХАЧАПУРИ ЦИЦИЛА', 30, '#ffe4a8', title=True, stroke=2, stroke_fill='#3a1c14')
    # глиняные кувшины у двери
    from gen_hall import draw_jug
    draw_jug(sk, 756, 640, 0.8, '#b85a34', seed=230, decorative=True)
    draw_jug(sk, 520, 640, 0.62, '#d99a4b', seed=231)
    # коврик у входа
    sk.rrect(576, 642, 704, 668, 10, '#b8483a', lw=5, seed=232, hatch=('#7e2a24', 7, -20, 55, 2.0))
    sk.line([(590, 652), (690, 652)], GOLD, 4, seed=233, passes=1)
    # большая кошечка на переднем плане справа (сидит на каменной тумбе)
    sk.rrect(1010, 592, 1160, 672, 14, '#8d725d', lw=7, seed=240, hatch=('#5f4a3a', 10, -25, 55, 2.2))
    cat = load_art('cat/cat_sit.png')
    paste_center(sk, cat, 1085, 560, 190, 173)
    # виноградник слева на переднем плане
    sk.rrect(20, 560, 260, 700, 14, '#7a5136', lw=7, seed=250, hatch=('#553522', 10, -35, 55, 2.2))
    for i in range(5):
        x = 40 + i * 46
        sk.line(catmull_rom([(x, 590), (x + 6, 540), (x - 12, 500), (x + 14, 466)], 10), '#4a3524', 9, seed=260 + i, passes=1)
        for k in range(5):
            lx = x + (-18 + k * 12) + math.sin(i + k) * 8
            ly = 470 + k * 20 + (i % 3) * 6
            sk.ellipse(lx + (14 if k % 2 else -14), ly, 18, 10, '#5e9440', lw=4.5, seed=270 + i * 5 + k, rot=0.5 - k * 0.2)
        for k in range(3):
            sk.ellipse(x + 2 + k * 8, 520 + (i % 2) * 14 + k * 4, 11, 11, '#7b3a7a', lw=4, seed=300 + i * 3 + k)
    # фонарики на переднем плане
    for i, x in enumerate([300, 990]):
        sk.line([(x, 510), (x, 540)], '#3a2a22', 5, seed=330 + i, passes=1)
        glow(sk, x, 558, 40, 44, '#ffd27a', 95, 10)
        sk.rrect(x - 16, 540, x + 16, 576, 8, '#ffd27a', lw=5, seed=332 + i, hatch=('#e0a43a', 6, -35, 45, 1.8))
        sk.rrect(x - 20, 534, x + 20, 544, 4, '#5a2f1e', lw=4, seed=334 + i)
    # лёгкая тёмная виньетка по краям
    lay, d = sk.layer()
    d.rectangle([0, 0, 1280 * sk.s, 720 * sk.s], fill=(20, 12, 8, 0))
    sk.img.alpha_composite(lay)


def make_menu_bg():
    sk = Sketch(1280, 720, scale=2)
    _facade(sk)
    return sk.finish(grain=0.9)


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
        cx = x0 + rnd.random() * w; cy = y0 + rnd.random() * h
        rx = (size[0] + rnd.random() * (size[1] - size[0])) * w
        ry = (size[0] + rnd.random() * (size[1] - size[0])) * h
        d.ellipse([sk.p(cx - rx, cy - ry), sk.p(cx + rx, cy + ry)], fill=rgba(rnd.choice(colors), int(alpha * (0.6 + rnd.random() * 0.6))))
    sk.blend(lay, blur=blur)


def make_kitchen_bg():
    sk = Sketch(1280, 720, scale=2)
    # стена
    sk.draw.rectangle([0, 0, 2560, 1440], fill=rgba('#e7c48c'))
    blotches(sk, (0, 0, 1280, 720), ['#f2d5a2', '#d3ab72', '#c49a60'], 24, alpha=50, blur=30, seed=1, size=(0.06, 0.18))
    # нижняя часть: плитка/кирпич
    sk.fill_poly(rect_points(0, 430, 1280, 720), '#c98b5c', outline=INK, lw=6, seed=2, hatch=('#9a623c', 13, -35, 45, 2.4))
    for row, y in enumerate(range(440, 720, 56)):
        for x in range(-40 + (row % 2) * 50, 1280, 100):
            sk.rrect(x, y, x + 88, y + 46, 8, '#d9a06c', outline='#8f5a36', lw=4, seed=x + y, wobble=1.4)
    # окно с видом на горы (справа вверху)
    sk.rrect(1000, 90, 1220, 300, 12, '#7a4a2f', lw=7, seed=10, hatch=('#55311e', 10, -35, 55, 2.2))
    sk.rrect(1020, 110, 1200, 280, 8, '#a8d3e6', lw=5, seed=11)
    for y in range(112, 280):
        sk.draw.line([1020 * 2, y * 2, 1200 * 2, y * 2], fill=rgba(mix('#9fd0e8', '#f2d9a8', (y - 112) / 168.0)), width=2)
    sk.poly([(1020, 280), (1050, 200), (1090, 240), (1120, 180), (1160, 236), (1180, 210), (1200, 240), (1200, 280)], '#8fa7bd', outline='#5f7488', lw=4, seed=12)
    sk.poly([(1050, 200), (1064, 220), (1052, 224), (1042, 214), (1036, 222)], '#fff8ec', outline=None, seed=13)
    sk.poly([(1120, 180), (1140, 206), (1124, 212), (1110, 200), (1100, 210)], '#fff8ec', outline=None, seed=14)
    sk.poly([(1020, 260), (1060, 244), (1120, 260), (1160, 246), (1200, 258), (1200, 280), (1020, 280)], '#6f9a52', outline='#47683a', lw=4, seed=15)
    sk.fill_poly(rect_points(1102, 110, 1118, 280), '#7a4a2f', outline=INK, lw=4, seed=16)
    sk.fill_poly(rect_points(1020, 190, 1200, 202), '#7a4a2f', outline=INK, lw=4, seed=17)
    # полка с посудой
    for shelf_y in (300, 505):
        sk.rrect(40, shelf_y, 660 if shelf_y == 300 else 420, shelf_y + 20, 6, '#7a4a2f', lw=6, seed=20 + shelf_y, hatch=('#55311e', 9, -25, 55, 2.2))
    from gen_hall import draw_jug
    for i, (x, s, c) in enumerate([(120, 0.8, '#b85a34'), (230, 0.65, '#d99a4b'), (330, 0.85, '#9a5a3a'), (450, 0.6, '#c06a3f'), (545, 0.75, '#8f6a4a')]):
        draw_jug(sk, x, 300, s, c, seed=30 + i, decorative=(i % 2 == 0), lid=(i == 3))
    for i, (x, r) in enumerate([(100, 46), (220, 38), (320, 50), (420, 34), (500, 40), (600, 34)]):
        sk.ellipse(x, 480, r, r, '#fff1d6' if i % 2 else '#d9c9a8', lw=6, seed=40 + i, hatch=('#b8a482', 9, -35, 45, 2.0))
        sk.ellipse(x, 480, r * 0.62, r * 0.62, (0, 0, 0, 0), outline='#b8862e', lw=4, seed=45 + i)
    # связки перца и чеснока
    for i, x in enumerate([720, 790, 860]):
        sk.line([(x, 0), (x + 4, 90)], '#7a4a2f', 8, seed=50 + i, passes=1)
        for k in range(7):
            sk.ellipse(x + (k % 2 - 0.5) * 20, 70 + k * 20, 14, 20, '#c84a36', lw=5, seed=55 + i * 7 + k, rot=0.3 * (k % 3 - 1))
        sk.line([(x, 0), (x + 4, 34)], '#4f8f3a', 9, seed=60 + i, passes=1)
    for i, x in enumerate([640, 900]):
        for k in range(5):
            sk.ellipse(x + (k % 2) * 14 - 7, 96 + k * 26, 18, 20, '#fff1d6', lw=5, seed=65 + i * 5 + k)
            sk.ellipse(x + (k % 2) * 14 - 7, 86 + k * 26, 8, 7, '#b8a482', outline=None, seed=70 + i * 5 + k)
    # подвешенные медные кастрюли
    for i, (x, y, r) in enumerate([(120, 170, 46), (220, 190, 34), (310, 160, 40)]):
        sk.line([(x, 0), (x, y - r)], '#3a2a22', 8, seed=80 + i, passes=1)
        sk.ellipse(x, y, r, r, '#c97a3a', lw=7, seed=82 + i, hatch=('#8f4f20', 9, -35, 55, 2.2), wash=('#f0a860', 45, 8))
        sk.ellipse(x, y, r * 0.7, r * 0.7, (0, 0, 0, 0), outline='#8f4f20', lw=4, seed=86 + i)
        sk.line([(x - r * 0.6, y - r * 0.3), (x - r * 0.2, y - r * 0.65)], '#ffe0b0', 5, seed=88 + i, passes=1)
    # столешница внизу
    sk.fill_poly(rect_points(0, 640, 1280, 720), '#8a5a34', outline=INK, lw=7, seed=90, hatch=('#5f3a20', 12, -20, 55, 2.6))
    sk.line([(0, 648), (1280, 648)], '#c08a54', 6, seed=91, passes=1)
    return sk.finish(grain=1.0)


# ---------------------------------------------------------------- мелкие иконки

def make_coin():
    sk = Sketch(128, 128, scale=3)
    sk.ellipse(64, 66, 50, 50, '#b8862e', outline=INK, lw=7, seed=1)
    sk.ellipse(64, 61, 50, 50, '#f2c14e', outline=INK, lw=7, seed=2, hatch=('#d99a2e', 7, -35, 55, 2.2), wash=('#ffe89a', 55, 8))
    sk.ellipse(64, 61, 36, 36, (0, 0, 0, 0), outline='#b8862e', lw=5, seed=3)
    for i in range(8):
        a = 2 * math.pi * i / 8
        sk.ellipse(64 + math.cos(a) * 22, 61 + math.sin(a) * 22, 5, 5, '#b8862e', outline=None, seed=10 + i)
    sk.ellipse(64, 61, 11, 11, '#ffe27a', outline='#b8862e', lw=4, seed=4)
    return sk.finish(grain=0.6)


def make_star(empty=False):
    sk = Sketch(128, 128, scale=3)
    cx, cy, R, r = 64, 68, 54, 24
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    if empty:
        sk.poly(pts, '#d9cdb8', outline='#5a463c', lw=7, seed=1, wobble=0.8)
        sk.poly([(cx, cy - 32), (cx + 14, cy - 4), (cx + 34, cy), (cx + 10, cy + 10), (cx + 16, cy + 34), (cx, cy + 18)], '#b8ab96', outline=None, seed=2)
    else:
        sk.poly(pts, '#ffc247', outline=INK, lw=7, seed=1, wobble=0.8, hatch=('#e0912e', 7, -35, 55, 2.0), wash=('#fff0b0', 55, 6))
        sk.poly([(cx, cy - 34), (cx + 10, cy - 10), (cx + 24, cy - 6), (cx + 8, cy + 2), (cx, cy - 2)], '#ffe89a', outline=None, seed=2)
    return sk.finish(grain=0.6)


def make_clock():
    sk = Sketch(128, 128, scale=3)
    sk.ellipse(64, 68, 50, 50, '#b8862e', outline=INK, lw=7, seed=1)
    sk.ellipse(64, 64, 50, 50, '#fff1d6', outline=INK, lw=7, seed=2)
    sk.ellipse(64, 64, 39, 39, (0, 0, 0, 0), outline='#b8a482', lw=4, seed=3)
    for i in range(12):
        a = 2 * math.pi * i / 12
        sk.ellipse(64 + math.cos(a) * 32, 64 + math.sin(a) * 32, 3.5, 3.5, INK, outline=None, seed=10 + i)
    sk.line([(64, 64), (64, 36)], INK, 7, seed=4, passes=1)
    sk.line([(64, 64), (86, 76)], INK, 7, seed=5, passes=1)
    sk.ellipse(64, 64, 7, 7, '#c84a36', outline=INK, lw=3.5, seed=6)
    return sk.finish(grain=0.6)


def make_heart():
    sk = Sketch(128, 128, scale=3)
    pts = [(64, 112), (18, 66), (16, 42), (32, 24), (52, 24), (64, 40), (76, 24), (96, 24), (112, 42), (110, 66)]
    sk.poly(pts, '#d9485a', outline=INK, lw=7, seed=1, smooth=True, wobble=0.8, hatch=('#9a2a3a', 7, -35, 55, 2.0), wash=('#ff9aa8', 55, 6))
    sk.ellipse(42, 46, 10, 7, '#ffb8c2', outline=None, seed=2, rot=-0.5)
    return sk.finish(grain=0.6)


def make_sound_icon(on=True):
    sk = Sketch(128, 128, scale=3)
    sp = [(18, 48), (42, 48), (68, 24), (68, 104), (42, 80), (18, 80)]
    sk.poly(sp, '#7a4a2f' if on else '#8a7f72', outline=INK, lw=6, seed=1, wobble=0.8)
    if on:
        for i, r in enumerate([22, 38, 54]):
            sk.stroke([(72 + math.cos(a) * r, 64 + math.sin(a) * r) for a in [(-0.9 + 1.8 * k / 20.0) for k in range(21)]], '#e7b54a', 7, closed=False, seed=10 + i, passes=1)
    else:
        sk.line([(82, 44), (114, 84)], '#c84a36', 8, seed=2, passes=1)
        sk.line([(114, 44), (82, 84)], '#c84a36', 8, seed=3, passes=1)
    return sk.finish(grain=0.6)


def make_sign_plank():
    sk = Sketch(340, 82, scale=2)
    sk.rrect(4, 10, 336, 74, 10, '#5a2f1e', outline=INK, lw=6, seed=1, hatch=('#3a1c14', 8, -25, 55, 1.8), wash=('#8a4a2f', 45, 8))
    sk.rrect(12, 17, 328, 67, 7, (0, 0, 0, 0), outline=GOLD, lw=4, seed=2)
    for i, x in enumerate([22, 318]):
        sk.ellipse(x, 30, 4.5, 4.5, GOLD, outline=INK, lw=2, seed=10 + i)
        sk.ellipse(x, 54, 4.5, 4.5, GOLD, outline=INK, lw=2, seed=12 + i)
    # цветочки по краям
    for i, (x, y) in enumerate([(36, 42), (304, 42)]):
        for k in range(5):
            a = 2 * math.pi * k / 5
            sk.ellipse(x + math.cos(a) * 6, y + math.sin(a) * 6, 4.5, 4.5, '#e7b54a', outline=None, seed=20 + i * 5 + k)
        sk.ellipse(x, y, 3.5, 3.5, '#8f2f33', outline=None, seed=30 + i)
    return sk.finish(grain=0.8)


def build_all(root):
    ui = os.path.join(root, 'art', 'ui'); os.makedirs(ui, exist_ok=True)
    ui_ic = os.path.join(root, 'art', 'ui_icons'); os.makedirs(ui_ic, exist_ok=True)
    make_title().save(os.path.join(ui, 'title.png'))
    make_icon().save(os.path.join(root, 'art', 'icon.png'))
    make_splash().save(os.path.join(ui, 'splash.png'))
    make_menu_bg().save(os.path.join(ui, 'menu_bg.png'))
    make_kitchen_bg().save(os.path.join(ui, 'kitchen_bg.png'))
    make_sign_plank().save(os.path.join(ui, 'sign_plank.png'))
    make_coin().save(os.path.join(ui_ic, 'coin.png'))
    make_star().save(os.path.join(ui_ic, 'star.png'))
    make_star(True).save(os.path.join(ui_ic, 'star_empty.png'))
    make_clock().save(os.path.join(ui_ic, 'clock.png'))
    make_heart().save(os.path.join(ui_ic, 'heart.png'))
    make_sound_icon(True).save(os.path.join(ui_ic, 'sound_on.png'))
    make_sound_icon(False).save(os.path.join(ui_ic, 'sound_off.png'))
    print('ui assets done')


def preview(root):
    out = os.path.join(root, 'art-source', 'preview')
    os.makedirs(out, exist_ok=True)
    for name, img, bg in [('title', make_title(), '#7b1e2b'), ('icon', make_icon(), '#7b1e2b'), ('menu_bg', make_menu_bg(), '#2a1812'), ('kitchen_bg', make_kitchen_bg(), '#2a1812')]:
        im = Image.new('RGBA', img.size, rgba(bg))
        im.alpha_composite(img)
        im.save(os.path.join(out, f'ui_{name}.png'))
    print('ui previews done')


if __name__ == '__main__':
    root = ROOT
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        build_all(root)
    else:
        preview(root)
