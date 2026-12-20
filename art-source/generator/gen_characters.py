# -*- coding: utf-8 -*-
"""Гости ресторана (6 характеров × 3 настроения) и кошечка Цицила (4 позы)."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(__file__))
from sketchkit import *
from PIL import Image

W, H = 360, 450


def _hair_front(sk, cfg, skin, hair):
    """Причёски и головные уборы, рисуемые поверх головы."""
    style = cfg['hair_style']
    if style == 'papakha':
        # папаха из тёмного меха
        pts = [(78, 104), (102, 62), (180, 42), (258, 62), (284, 104), (262, 122), (98, 122)]
        sk.poly(pts, cfg.get('hat_color', '#5a463c'), lw=6, smooth=True, seed=21, wobble=2.0,
                hatch=('#2e211b', 7, -30, 80, 1.6))
        for i in range(9):
            x = 98 + i * 20
            sk.line([(x, 92), (x + 7, 116)], '#3a2a22', 3, seed=30 + i)
    elif style == 'curly':
        for i, (x, y, r) in enumerate([(100, 96, 34), (126, 72, 36), (164, 58, 38), (204, 58, 38), (242, 74, 36), (268, 100, 32), (88, 132, 24), (278, 132, 24)]):
            sk.ellipse(x, y, r, r * 0.9, hair, lw=6, seed=40 + i, wobble=0.05,
                       hatch=(darker(hair, 0.55), 6, -35, 75, 1.5))
    elif style == 'long':
        # длинные волосы по бокам
        left = [(96, 96), (62, 160), (58, 262), (88, 300), (112, 250), (108, 160)]
        right = [(264, 96), (298, 160), (302, 262), (272, 300), (248, 250), (252, 160)]
        sk.poly(left, hair, lw=6, smooth=True, seed=51, hatch=(darker(hair, 0.55), 7, -30, 75, 1.5))
        sk.poly(right, hair, lw=6, smooth=True, seed=52, hatch=(darker(hair, 0.55), 7, -30, 75, 1.5))
        # чёлка
        bangs = [(100, 92), (122, 64), (180, 52), (238, 64), (260, 92), (242, 112), (210, 86), (180, 100), (150, 86), (118, 112)]
        sk.poly(bangs, hair, lw=6, smooth=True, seed=53, hatch=(darker(hair, 0.55), 6, -30, 70, 1.4))
    elif style == 'scarf':
        # платок бабули: рисуем поверх головы, с узелком под подбородком
        sc = cfg.get('scarf', '#d96a4a')
        pts = [(96, 126), (102, 76), (146, 48), (196, 46), (244, 70), (266, 124), (250, 140), (228, 108), (180, 96), (132, 108), (110, 142)]
        sk.poly(pts, sc, lw=6, smooth=True, seed=61, hatch=(darker(sc, 0.6), 8, -35, 65, 1.6))
        # горошек
        for (x, y) in [(128, 84), (160, 70), (196, 68), (228, 86), (146, 108), (210, 104), (115, 118)]:
            sk.ellipse(x, y, 6, 6, '#ffe2b8', outline=None, seed=x)
        # узелок под подбородком
        sk.poly([(150, 222), (132, 262), (160, 250)], sc, lw=5, seed=62)
        sk.poly([(206, 222), (226, 262), (196, 250)], sc, lw=5, seed=63)
        sk.ellipse(179, 238, 16, 13, sc, lw=5, seed=64)
    elif style == 'beret':
        br = cfg.get('beret', '#3f7c78')
        pts = [(104, 92), (98, 54), (150, 30), (220, 34), (264, 60), (258, 98), (224, 78), (180, 70), (136, 76)]
        sk.poly(pts, br, lw=6, smooth=True, seed=71, hatch=(darker(br, 0.6), 7, -35, 70, 1.5))
        sk.line([(198, 34), (204, 18)], INK, 6, seed=72)
        sk.ellipse(204, 16, 7, 7, br, lw=4, seed=73)
    elif style == 'widehat':
        hat = cfg.get('hat', '#6b3f73')
        # поля шляпы
        sk.ellipse(180, 82, 150, 30, hat, lw=6, seed=81, rot=-0.04, hatch=(darker(hat, 0.6), 8, -25, 70, 1.6))
        # тулья
        sk.poly([(120, 78), (128, 26), (176, 12), (226, 28), (238, 82), (180, 90)], hat, lw=6, smooth=True, seed=82,
                hatch=(darker(hat, 0.6), 7, -28, 70, 1.6))
        # лента и перо
        sk.line([(122, 66), (180, 78), (236, 64)], '#e7b54a', 10, seed=83, smooth=True)
        feather = catmull_rom([(232, 60), (286, 20), (318, 24), (290, 56), (250, 74)], 8, closed=True)
        sk.poly(feather, '#e8a0b8', lw=5, seed=84, hatch=('#b25078', 5, -50, 70, 1.3))
        sk.line([(236, 62), (302, 28)], '#b25078', 3, seed=85)
    elif style == 'bald':
        # редкие волосинки по бокам и блик на лысине
        sk.ellipse(104, 126, 14, 26, hair, lw=5, seed=91)
        sk.ellipse(256, 126, 14, 26, hair, lw=5, seed=92)
        sk.line(catmull_rom([(150, 96), (166, 86), (188, 86), (204, 96)], 8), (255, 255, 255, 130), 5, seed=93)
    # чёлка/волосы для остальных
    if style in ('short', 'papakha', 'bald') and cfg.get('fringe', True):
        if style == 'short':
            pts = [(102, 100), (118, 66), (162, 48), (208, 52), (248, 72), (260, 102), (238, 88), (208, 76), (170, 80), (134, 86), (114, 104)]
            sk.poly(pts, hair, lw=6, smooth=True, seed=95, hatch=(darker(hair, 0.55), 6, -30, 75, 1.5))


def _accessories_face(sk, cfg, skin, mood):
    style = cfg.get('face', '')
    if style == 'glasses':
        # круглые очки: только ободки и блики, чтобы глаза оставались видны
        for (cx, cy) in [(150, 152), (212, 152)]:
            sk.stroke(ellipse_points(cx, cy, 29, 27, n=48, wobble=0.02, seed=110 + cx), INK, 5, closed=True, seed=110 + cx, passes=2)
        sk.line([(178, 150), (184, 150)], INK, 5, seed=113)
        sk.line([(122, 148), (99, 142)], INK, 5, seed=114)
        sk.line([(241, 148), (263, 142)], INK, 5, seed=115)
        sk.line([(132, 137), (141, 131)], (255, 255, 255, 190), 4, seed=116)
        sk.line([(194, 137), (203, 131)], (255, 255, 255, 190), 4, seed=117)
    if style == 'round_glasses':
        for (cx, cy) in [(150, 152), (212, 152)]:
            sk.stroke(ellipse_points(cx, cy, 28, 26, n=48, wobble=0.02, seed=120 + cx), '#5a463c', 4, closed=True, seed=120 + cx, passes=2)
        sk.line([(178, 150), (184, 150)], '#5a463c', 4, seed=123)
        sk.line([(122, 150), (100, 144)], '#5a463c', 4, seed=124)
        sk.line([(241, 150), (262, 144)], '#5a463c', 4, seed=125)


def _moustache(sk, color, big=False):
    if big:
        pts_l = [(180, 184), (154, 178), (124, 184), (112, 204), (134, 220), (162, 206), (180, 198)]
        pts_r = [(180, 184), (206, 178), (236, 184), (248, 204), (226, 220), (198, 206), (180, 198)]
    else:
        pts_l = [(180, 186), (158, 180), (136, 188), (130, 204), (150, 210), (170, 202), (180, 198)]
        pts_r = [(180, 186), (202, 180), (224, 188), (230, 204), (210, 210), (190, 202), (180, 198)]
    sk.poly(pts_l, color, lw=6, smooth=True, seed=131, hatch=(darker(color, 0.5), 5, -30, 75, 1.4))
    sk.poly(pts_r, color, lw=6, smooth=True, seed=132, hatch=(darker(color, 0.5), 5, -30, 75, 1.4))


def _mouth(sk, mood, cx=180, cy=203, wide=1.0):
    if mood == 'happy':
        pts = [(cx - 26 * wide, cy), (cx - 14 * wide, cy + 16), (cx, cy + 21), (cx + 14 * wide, cy + 16), (cx + 26 * wide, cy)]
        sk.fill_poly(catmull_rom(pts, 8, closed=True), '#7b2d2a', wobble=0)
        sk.stroke(catmull_rom(pts + [(cx + 26 * wide, cy), (cx - 26 * wide, cy)] if False else pts, 8, closed=False), INK, 6, closed=True, seed=141)
        # зубы и язык
        sk.fill_poly([(cx - 15 * wide, cy + 2), (cx + 15 * wide, cy + 2), (cx + 10 * wide, cy + 8), (cx - 10 * wide, cy + 8)], '#fff7e6')
        sk.ellipse(cx, cy + 17, 11 * wide, 6, '#e87878', outline=None, seed=142)
    elif mood == 'angry':
        pts = [(cx - 24 * wide, cy + 14), (cx - 10 * wide, cy + 4), (cx, cy + 2), (cx + 10 * wide, cy + 4), (cx + 24 * wide, cy + 14)]
        sk.line(pts, INK, 7, smooth=True, seed=143)
        # пар / раздражение
        sk.line([(cx + 38, cy - 14), (cx + 52, cy - 26)], '#c84a36', 5, seed=144)
        sk.line([(cx + 46, cy - 2), (cx + 62, cy - 8)], '#c84a36', 5, seed=145)
    else:
        pts = [(cx - 20 * wide, cy + 2), (cx - 8 * wide, cy + 9), (cx + 8 * wide, cy + 10), (cx + 22 * wide, cy + 1)]
        sk.line(pts, INK, 7, smooth=True, seed=146)


def draw_guest(sk, cfg, mood):
    skin = rgba(cfg['skin'])
    hair = rgba(cfg['hair'])
    top = rgba(cfg['top'])
    bottom = rgba(cfg['bottom'])
    shoes = rgba(cfg.get('shoes', '#4a2a1c'))
    # тень на полу
    sk.ellipse(180, 428, 108, 17, (50, 30, 20, 65), outline=None, seed=1)
    # задние волосы (для длинных причёсок)
    if cfg['hair_style'] == 'long':
        sk.ellipse(180, 160, 105, 110, hair, outline=INK, lw=6, seed=5, hatch=(darker(hair, 0.55), 8, -30, 75, 1.6))
    # ноги
    sk.rrect(116, 342, 166, 408, 18, bottom, lw=6, seed=6, hatch=(darker(bottom, 0.62), 6, -35, 65, 1.5))
    sk.rrect(194, 342, 244, 408, 18, bottom, lw=6, seed=7, hatch=(darker(bottom, 0.62), 6, -35, 65, 1.5))
    # ботинки
    for i, (sx, flip) in enumerate([(134, False), (228, True)]):
        sk.ellipse(sx, 418, 38, 18, shoes, lw=6, seed=10 + i, hatch=(darker(shoes, 0.55), 5, -20, 65, 1.4))
        sk.line([(sx - 22 if not flip else sx - 18, 410), (sx + 16 if not flip else sx + 24, 410)], (255, 235, 200, 90), 4, seed=14 + i)
    # руки (позади туловища)
    if cfg.get('dress', False):
        # открытые руки для платьев
        sk.poly([(112, 252), (80, 274), (62, 338), (88, 352), (112, 318), (122, 280)], skin, lw=6, smooth=True, seed=20,
                hatch=(darker(skin, 0.72), 6, -35, 60, 1.4))
        sk.poly([(248, 252), (280, 274), (298, 338), (272, 352), (248, 318), (238, 280)], skin, lw=6, smooth=True, seed=21,
                hatch=(darker(skin, 0.72), 6, 35, 60, 1.4))
        sk.ellipse(72, 346, 17, 20, skin, lw=6, seed=22)
        sk.ellipse(288, 346, 17, 20, skin, lw=6, seed=23)
    else:
        # рукава + кисти рук
        sleeve_col = rgba(cfg.get('sleeve', cfg['top']))
        sk.poly([(108, 252), (70, 278), (56, 342), (84, 352), (108, 310), (122, 276)], sleeve_col, lw=6, smooth=True, seed=20,
                hatch=(darker(sleeve_col, 0.62), 6, -35, 65, 1.5))
        sk.poly([(252, 252), (290, 278), (304, 342), (276, 352), (252, 310), (238, 276)], sleeve_col, lw=6, smooth=True, seed=21,
                hatch=(darker(sleeve_col, 0.62), 6, 35, 65, 1.5))
        sk.ellipse(70, 348, 19, 20, skin, lw=6, seed=22)
        sk.ellipse(290, 348, 19, 20, skin, lw=6, seed=23)
    # туловище
    if cfg.get('dress', False):
        torso = [(122, 236), (180, 226), (238, 236), (252, 300), (286, 368), (180, 382), (74, 368), (108, 300)]
        sk.poly(torso, top, lw=6, smooth=True, seed=25, hatch=(darker(top, 0.62), 8, -35, 65, 1.7),
                wash=(lighter(top, 1.25), 40, 10))
        # пояс
        sk.line([(112, 316), (180, 330), (248, 316)], rgba(cfg.get('belt', '#e7b54a')), 10, smooth=True, seed=26)
        sk.ellipse(180, 326, 13, 11, rgba(cfg.get('belt', '#e7b54a')), lw=5, seed=27)
    elif cfg.get('chokha', False):
        # грузинский чоха с газырями
        torso = [(110, 238), (180, 226), (250, 238), (264, 340), (252, 366), (108, 366), (96, 340)]
        sk.poly(torso, top, lw=6, smooth=True, seed=25, hatch=(darker(top, 0.6), 8, -35, 68, 1.7))
        # газыри — трубочки для пороха
        for i in range(5):
            gx = 142 + i * 19
            sk.rrect(gx - 5, 258, gx + 5, 306, 4, '#e7b54a', lw=4, seed=30 + i)
            sk.ellipse(gx, 258, 5, 4, '#f7e2a0', lw=3, seed=40 + i)
        sk.line([(180, 232), (180, 364)], '#2e1c15', 5, seed=45)
    else:
        extra = 1.0 if not cfg.get('fat', False) else 1.18
        torso = [(108, 240), (180, 226), (252, 240), (268 * extra - 50, 336), (246, 366), (114, 366), (86, 336)]
        if cfg.get('fat', False):
            torso = [(100, 240), (180, 224), (260, 240), (286, 326), (254, 372), (106, 372), (74, 326)]
        sk.poly(torso, top, lw=6, smooth=True, seed=25, hatch=(darker(top, 0.62), 8, -35, 65, 1.7),
                wash=(lighter(top, 1.25), 40, 10))
    # детали одежды
    if cfg.get('apron', False):
        sk.poly([(126, 262), (234, 262), (250, 368), (110, 368)], '#fff1d6', lw=5, seed=47,
                hatch=('#c9b08a', 7, 40, 45, 1.4))
        sk.line([(126, 262), (118, 246)], '#fff1d6', 8, seed=48)
        sk.line([(234, 262), (242, 246)], '#fff1d6', 8, seed=49)
        # кармашек с сердечком
        sk.rrect(154, 310, 206, 346, 8, '#f6d7a6', lw=4, seed=50)
        sk.ellipse(180, 326, 8, 7, '#c84a36', outline=None, seed=51)
    if cfg.get('backpack', False):
        # лямка рюкзака
        sk.line([(122, 244), (156, 320), (178, 368)], '#4a2a1c', 11, smooth=True, seed=53)
        sk.rrect(236, 252, 272, 330, 14, '#b86a3a', lw=5, seed=54)
    if cfg.get('headphones', False):
        sk.line(catmull_rom([(98, 236), (112, 258), (180, 274), (248, 258), (262, 236)], 8), '#3a3a44', 12, seed=55)
        sk.ellipse(100, 240, 15, 19, '#d95b3a', lw=5, seed=56)
        sk.ellipse(260, 240, 15, 19, '#d95b3a', lw=5, seed=57)
    if cfg.get('vest', False):
        # жилет поверх рубашки
        sk.poly([(112, 242), (150, 232), (166, 366), (112, 366), (96, 324)], cfg['vest'], lw=5, smooth=True, seed=58,
                hatch=(darker(cfg['vest'], 0.6), 7, -30, 65, 1.5))
        sk.poly([(248, 242), (210, 232), (194, 366), (248, 366), (264, 324)], cfg['vest'], lw=5, smooth=True, seed=59,
                hatch=(darker(cfg['vest'], 0.6), 7, 30, 65, 1.5))
    if cfg.get('bowtie', False):
        sk.poly([(180, 240), (154, 226), (154, 254)], '#c84a36', lw=5, seed=60)
        sk.poly([(180, 240), (206, 226), (206, 254)], '#c84a36', lw=5, seed=61)
        sk.ellipse(180, 240, 9, 9, '#a52f2a', lw=4, seed=62)
    if cfg.get('necklace', False):
        col = rgba(cfg.get('necklace_color', '#fff1d6'))
        for i in range(9):
            t = i / 8.0
            x = 132 + 96 * t
            y = 240 + math.sin(math.pi * t) * 28
            sk.ellipse(x, y, 6, 6, col, lw=3, seed=70 + i)
        sk.ellipse(180, 272, 9, 9, '#e7b54a', lw=4, seed=79)
    # шея
    sk.rrect(158, 208, 202, 244, 10, darker(skin, 0.86), lw=5, seed=80)
    # уши
    sk.ellipse(92, 158, 17, 24, skin, lw=6, seed=81)
    sk.ellipse(268, 158, 17, 24, skin, lw=6, seed=82)
    if cfg.get('earrings', False):
        sk.ellipse(90, 184, 8, 11, '#e7b54a', lw=4, seed=83)
        sk.ellipse(270, 184, 8, 11, '#e7b54a', lw=4, seed=84)
    # голова
    sk.ellipse(180, 152, 90, 84, skin, lw=6, seed=85, wobble=0.025,
               hatch=(darker(skin, 0.7), 9, -35, 50, 1.6))
    # румянец
    sk.ellipse(124, 186, 18, 11, '#e8786a', outline=None, seed=86)
    sk.ellipse(236, 186, 18, 11, '#e8786a', outline=None, seed=87)
    if cfg.get('freckles', False):
        for (x, y) in [(128, 176), (140, 182), (232, 176), (220, 182)]:
            sk.ellipse(x, y, 3.5, 3.5, '#9a5a3a', outline=None, seed=x)
    # волосы/головной убор
    _hair_front(sk, cfg, skin, hair)
    # глаза
    look = {'neutral': (3, 1), 'happy': (0, 0), 'angry': (-2, 2)}[mood]
    for i, (ex, ey) in enumerate([(150, 152), (212, 152)]):
        sk.ellipse(ex, ey, 21, 24, WHITE, lw=5, seed=90 + i)
        if mood == 'happy':
            # довольно прищуренные глаза
            sk.ellipse(ex, ey + 2, 15, 17, '#5a3a2a', outline=None, seed=93 + i)
            sk.ellipse(ex - 5, ey - 5, 5, 5, WHITE, outline=None, seed=95 + i)
        else:
            sk.ellipse(ex + look[0], ey + look[1], 10, 12, '#2a1a14', outline=None, seed=93 + i)
            sk.ellipse(ex + look[0] - 3, ey + look[1] - 5, 3.5, 4, WHITE, outline=None, seed=95 + i)
        # брови
        if mood == 'angry':
            br = [(ex - 22, ey - 34), (ex, ey - 28), (ex + 22, ey - 36)] if i == 0 else [(ex - 22, ey - 36), (ex, ey - 28), (ex + 22, ey - 34)]
            sk.line(br, rgba(cfg.get('brow', darker(hair, 0.7))), 7, seed=97 + i)
        elif mood == 'happy':
            sk.line([(ex - 20, ey - 33), (ex, ey - 40), (ex + 20, ey - 33)], rgba(cfg.get('brow', darker(hair, 0.7))), 6, smooth=True, seed=97 + i)
        else:
            sk.line([(ex - 20, ey - 35), (ex, ey - 37), (ex + 20, ey - 33)], rgba(cfg.get('brow', darker(hair, 0.7))), 6, smooth=True, seed=97 + i)
    # очки поверх глаз
    _accessories_face(sk, cfg, skin, mood)
    # нос
    sk.ellipse(181, 180, 20, 16, darker(skin, 0.9), lw=5, seed=100)
    if cfg.get('nose_big', False):
        sk.ellipse(183, 184, 29, 22, darker(skin, 0.9), lw=5, seed=101)
        sk.ellipse(175, 178, 8, 5, lighter(skin, 1.2), outline=None, seed=102)
    else:
        sk.ellipse(176, 176, 6, 4, lighter(skin, 1.25), outline=None, seed=102)
    # усы
    if cfg.get('moustache', False):
        _moustache(sk, rgba(cfg.get('moustache_color', '#3a2a22')), cfg.get('big_moustache', False))
    # рот
    _mouth(sk, mood, 180, 205, 1.0)
    # мелкие детали: веснушки-точки, шрам и т.п.
    if cfg.get('beard', False):
        beard = rgba(cfg.get('beard_color', '#5a463c'))
        sk.poly([(118, 190), (130, 226), (160, 244), (180, 248), (200, 244), (230, 226), (242, 190), (232, 218), (204, 236), (180, 240), (156, 236), (128, 218)],
                beard, lw=5, smooth=True, seed=104, hatch=(darker(beard, 0.55), 5, -30, 65, 1.3))


GUESTS = {
    'gia': dict(skin='#d9a071', hair='#3d2b23', top='#8f2f2f', bottom='#3a2c34', shoes='#2b1b16', face='', fringe=False,
                moustache=True, big_moustache=True, moustache_color='#2e211b', chokha=True, hair_style='papakha',
                hat_color='#58463b', brow='#2e211b', nose_big=True, earrings=False, necklace=False),
    'tamara': dict(skin='#e8b48a', hair='#b8b0a8', hair_style='scarf', top='#7f9d6a', bottom='#6a4a3a', shoes='#4a2a1c', face='round_glasses',
                   fringe=False, scarf='#d96a4a', apron=True, dress=True, belt='#f0c76a', freckles=True, earrings=False,
                   brow='#8a7f76'),
    'luka': dict(skin='#e7b38f', hair='#4a3024', hair_style='curly', top='#e78a3a', bottom='#3f5f7a', shoes='#e8e1cf', face='glasses',
                 fringe=False, backpack=True, headphones=True, freckles=True, brow='#3d2b23', sneakers=True),
    'nino': dict(skin='#e3ad86', hair='#2f221d', hair_style='long', top='#3f8f86', bottom='#3f8f86', shoes='#7b1e2b', face='', fringe=False,
                 dress=True, belt='#e7b54a', beret='#d95b3a', earrings=True, necklace=True, necklace_color='#fff1d6',
                 brow='#2f221d'),
    'badri': dict(skin='#d99c6c', hair='#5a4032', hair_style='bald', top='#f3e4c4', bottom='#4a3f5a', shoes='#4a2a1c', face='',
                  fringe=False, fat=True, bald=True, moustache=True, big_moustache=True, moustache_color='#5a4032',
                  vest='#3f6f8a', bowtie=True, brow='#4a3024'),
    'manana': dict(skin='#edc4a3', hair='#6b4a3a', hair_style='widehat', top='#7b1e2b', bottom='#7b1e2b', shoes='#7b1e2b', face='',
                   fringe=False, dress=True, belt='#e7b54a', widehat=True, hat='#5b3a6e', earrings=True,
                   necklace=True, necklace_color='#fff7e6', brow='#5a3a2a'),
}


def render_guest(guest_id, mood):
    sk = Sketch(W, H, scale=3)
    draw_guest(sk, GUESTS[guest_id], mood)
    return sk.finish(grain=0.9)


# ---------------------------------------------------------------- кошечка

def draw_cat_pose(sk, pose):
    fur = '#e8a25a'
    fur_d = '#c97a3e'
    cream = '#fff0d2'
    ink = INK
    # тень
    sk.ellipse(110, 180, 84, 12, (50, 30, 20, 60), outline=None, seed=1)
    if pose == 'sleep':
        # спящая кошечка-калачик
        body = [(32, 162), (28, 118), (62, 92), (112, 86), (164, 102), (190, 140), (184, 168), (120, 178), (58, 174)]
        sk.poly(body, fur, lw=6, smooth=True, seed=2, hatch=(fur_d, 7, -35, 70, 1.5))
        # полоски
        for i, x in enumerate([78, 100, 124, 148]):
            sk.line([(x, 94), (x + 6, 116)], fur_d, 6, seed=10 + i)
        # голова
        sk.ellipse(72, 144, 45, 38, fur, lw=6, seed=3, hatch=(fur_d, 7, -30, 50, 1.4))
        # ушки
        sk.poly([(38, 122), (44, 92), (66, 112)], fur, lw=6, seed=4)
        sk.poly([(92, 112), (112, 94), (112, 128)], fur, lw=6, seed=5)
        sk.poly([(45, 116), (48, 100), (60, 112)], '#f0a0a0', lw=3, seed=6)
        sk.poly([(98, 113), (108, 102), (108, 122)], '#f0a0a0', lw=3, seed=7)
        # мордочка и закрытые глаза
        sk.ellipse(68, 158, 24, 15, cream, outline=None, seed=8)
        sk.line([(52, 144), (60, 149), (68, 144)], ink, 5, smooth=True, seed=9)
        sk.line([(80, 144), (88, 149), (96, 144)], ink, 5, smooth=True, seed=10)
        sk.poly([(65, 152), (71, 152), (68, 157)], '#d97a7a', lw=3, seed=11)
        sk.line([(60, 162), (68, 160), (76, 162)], ink, 4, smooth=True, seed=12)
        # хвост вокруг
        tail = [(176, 160), (198, 150), (200, 124), (176, 120), (160, 140)]
        sk.line(tail, fur, 22, smooth=True, seed=13)
        sk.line(tail, ink, 5, smooth=True, seed=13, passes=1)
        # полоски на хвосте
        sk.line([(188, 132), (192, 142)], fur_d, 6, seed=14)
        # zzz
        for i, (x, y, s) in enumerate([(130, 66, 22), (152, 44, 17), (168, 28, 13)]):
            sk.text(x, y, 'z', s, '#5a4a7a', title=True)
    elif pose == 'sit':
        # сидящая кошечка
        body = [(86, 172), (80, 118), (96, 94), (132, 92), (148, 122), (152, 172)]
        sk.poly(body, fur, lw=6, smooth=True, seed=20, hatch=(fur_d, 7, -35, 65, 1.5))
        sk.ellipse(118, 140, 24, 34, cream, outline=None, seed=21)
        # хвост
        tail = [(148, 168), (186, 174), (196, 150), (184, 134)]
        sk.line(tail, fur, 20, smooth=True, seed=22)
        sk.line(tail, ink, 5, smooth=True, seed=22, passes=1)
        # лапки
        sk.ellipse(104, 174, 17, 10, cream, lw=5, seed=23)
        sk.ellipse(134, 174, 17, 10, cream, lw=5, seed=24)
        # голова
        sk.ellipse(114, 76, 52, 44, fur, lw=6, seed=25, hatch=(fur_d, 8, -30, 50, 1.4))
        # ушки
        sk.poly([(70, 56), (72, 20), (100, 42)], fur, lw=6, seed=26)
        sk.poly([(130, 42), (158, 22), (160, 58)], fur, lw=6, seed=27)
        sk.poly([(77, 48), (78, 30), (92, 42)], '#f0a0a0', lw=3, seed=28)
        sk.poly([(139, 42), (153, 31), (154, 50)], '#f0a0a0', lw=3, seed=29)
        # полоски на лбу
        sk.line([(104, 38), (108, 54)], fur_d, 6, seed=30)
        sk.line([(116, 34), (116, 52)], fur_d, 6, seed=31)
        sk.line([(128, 38), (124, 54)], fur_d, 6, seed=32)
        # мордочка
        sk.ellipse(100, 92, 24, 17, cream, outline=None, seed=33)
        sk.ellipse(128, 92, 24, 17, cream, outline=None, seed=34)
        # глаза большие зелёные
        for i, ex in enumerate([96, 132]):
            sk.ellipse(ex, 76, 13, 15, '#c9e07a', lw=5, seed=35 + i)
            sk.ellipse(ex, 77, 4, 12, '#2a1a14', outline=None, seed=37 + i)
            sk.ellipse(ex - 4, 70, 3.5, 4, WHITE, outline=None, seed=39 + i)
        # носик и рот
        sk.poly([(108, 88), (120, 88), (114, 96)], '#d97a7a', lw=4, seed=41)
        sk.line([(114, 96), (114, 102), (104, 106)], ink, 4, smooth=True, seed=42)
        sk.line([(114, 102), (124, 106)], ink, 4, smooth=True, seed=43)
        # усы
        for i, (x1, y1, x2, y2) in enumerate([(94, 98, 64, 92), (94, 104, 66, 108), (134, 98, 164, 92), (134, 104, 162, 108)]):
            sk.line([(x1, y1), (x2, y2)], ink, 3, seed=44 + i)
    elif pose == 'happy':
        # довольная кошечка с поднятой лапкой и сердечками
        body = [(86, 172), (80, 118), (96, 94), (132, 92), (148, 122), (152, 172)]
        sk.poly(body, fur, lw=6, smooth=True, seed=50, hatch=(fur_d, 7, -35, 65, 1.5))
        sk.ellipse(118, 140, 24, 34, cream, outline=None, seed=51)
        tail = [(148, 166), (184, 168), (196, 146), (186, 124), (170, 130)]
        sk.line(tail, fur, 20, smooth=True, seed=52)
        sk.line(tail, ink, 5, smooth=True, seed=52, passes=1)
        sk.ellipse(104, 174, 17, 10, cream, lw=5, seed=53)
        sk.ellipse(134, 174, 17, 10, cream, lw=5, seed=54)
        # поднятая лапка
        sk.poly([(150, 118), (180, 92), (192, 104), (166, 136)], fur, lw=6, smooth=True, seed=55)
        sk.ellipse(188, 98, 13, 12, cream, lw=5, seed=56)
        # голова
        sk.ellipse(114, 76, 52, 44, fur, lw=6, seed=57, hatch=(fur_d, 8, -30, 50, 1.4))
        sk.poly([(70, 56), (72, 20), (100, 42)], fur, lw=6, seed=58)
        sk.poly([(130, 42), (158, 22), (160, 58)], fur, lw=6, seed=59)
        sk.poly([(77, 48), (78, 30), (92, 42)], '#f0a0a0', lw=3, seed=60)
        sk.poly([(139, 42), (153, 31), (154, 50)], '#f0a0a0', lw=3, seed=61)
        sk.line([(104, 38), (108, 54)], fur_d, 6, seed=62)
        sk.line([(116, 34), (116, 52)], fur_d, 6, seed=63)
        sk.line([(128, 38), (124, 54)], fur_d, 6, seed=64)
        sk.ellipse(100, 92, 24, 17, cream, outline=None, seed=65)
        sk.ellipse(128, 92, 24, 17, cream, outline=None, seed=66)
        # счастливые глаза-дуги
        sk.line([(84, 78), (96, 68), (108, 78)], ink, 6, smooth=True, seed=67)
        sk.line([(120, 78), (132, 68), (144, 78)], ink, 6, smooth=True, seed=68)
        sk.poly([(108, 88), (120, 88), (114, 96)], '#d97a7a', lw=4, seed=69)
        # открытый смайл
        mouth = [(102, 98), (114, 106), (126, 98), (120, 112), (108, 112)]
        sk.fill_poly(catmull_rom(mouth, 8, closed=True), '#7b2d2a', wobble=0)
        sk.stroke(mouth, ink, 4, closed=True, seed=70)
        for i, (x1, y1, x2, y2) in enumerate([(94, 98, 64, 92), (94, 104, 66, 108), (134, 98, 164, 92), (134, 104, 162, 108)]):
            sk.line([(x1, y1), (x2, y2)], ink, 3, seed=71 + i)
        # сердечки
        for i, (hx, hy, hs) in enumerate([(38, 52, 10), (184, 40, 8), (196, 66, 6)]):
            _heart(sk, hx, hy, hs, '#d9485a', seed=80 + i)
    else:  # curious — любопытная, выглядывает сбоку
        body = [(50, 172), (44, 132), (70, 108), (124, 104), (162, 124), (176, 156), (164, 176), (96, 180)]
        sk.poly(body, fur, lw=6, smooth=True, seed=90, hatch=(fur_d, 7, -35, 65, 1.5))
        tail = [(166, 156), (200, 150), (206, 124), (184, 116)]
        sk.line(tail, fur, 20, smooth=True, seed=91)
        sk.line(tail, ink, 5, smooth=True, seed=91, passes=1)
        sk.ellipse(140, 174, 17, 10, cream, lw=5, seed=92)
        # голова с наклоном
        sk.ellipse(82, 98, 50, 42, fur, lw=6, seed=93, rot=-0.18, hatch=(fur_d, 8, -30, 50, 1.4))
        sk.poly([(38, 84), (38, 48), (66, 68)], fur, lw=6, seed=94)
        sk.poly([(96, 66), (124, 44), (126, 82)], fur, lw=6, seed=95)
        sk.poly([(45, 76), (46, 58), (60, 70)], '#f0a0a0', lw=3, seed=96)
        sk.poly([(105, 66), (120, 53), (121, 74)], '#f0a0a0', lw=3, seed=97)
        sk.ellipse(70, 112, 23, 16, cream, outline=None, seed=98)
        sk.ellipse(98, 112, 23, 16, cream, outline=None, seed=99)
        for i, ex in enumerate([64, 100]):
            sk.ellipse(ex, 96, 14, 16, WHITE, lw=5, seed=100 + i)
            sk.ellipse(ex + 4, 98, 7, 10, '#2a1a14', outline=None, seed=102 + i)
            sk.ellipse(ex + 2, 93, 3, 4, WHITE, outline=None, seed=104 + i)
        sk.poly([(79, 108), (91, 108), (85, 116)], '#d97a7a', lw=4, seed=105)
        sk.line([(85, 116), (85, 122), (75, 126)], ink, 4, smooth=True, seed=106)
        sk.line([(85, 122), (95, 126)], ink, 4, smooth=True, seed=107)
        for i, (x1, y1, x2, y2) in enumerate([(64, 118, 36, 112), (64, 124, 38, 128), (104, 118, 132, 112), (104, 124, 130, 128)]):
            sk.line([(x1, y1), (x2, y2)], ink, 3, seed=108 + i)
        # вопросительный знак
        sk.text(158, 54, '?', 44, '#5a4a7a', title=True)


def _heart(sk, x, y, s, color, seed=0):
    pts = [(x, y + s * 0.9), (x - s * 1.2, y - s * 0.1), (x - s * 0.9, y - s * 0.9), (x - s * 0.3, y - s * 0.8),
           (x, y - s * 0.3), (x + s * 0.3, y - s * 0.8), (x + s * 0.9, y - s * 0.9), (x + s * 1.2, y - s * 0.1)]
    sk.poly(pts, color, lw=4, smooth=True, seed=seed)


def render_cat(pose):
    sk = Sketch(220, 200, scale=3)
    draw_cat_pose(sk, pose)
    return sk.finish(grain=0.8)


def main(root):
    out_guests = os.path.join(root, 'art', 'guests')
    os.makedirs(out_guests, exist_ok=True)
    for gid in GUESTS:
        for mood in ('neutral', 'happy', 'angry'):
            img = render_guest(gid, mood)
            img.save(os.path.join(out_guests, f'{gid}_{mood}.png'))
    out_cat = os.path.join(root, 'art', 'cat')
    os.makedirs(out_cat, exist_ok=True)
    for pose in ('sleep', 'sit', 'happy', 'curious'):
        render_cat(pose).save(os.path.join(out_cat, f'cat_{pose}.png'))
    print('characters & cat done')


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    os.makedirs(os.path.join(root, 'art-source', 'preview'), exist_ok=True)
    # пробный лист
    sheet = Image.new('RGBA', (W * 3, H), (247, 232, 202, 255))
    for i, (gid, mood) in enumerate([('gia', 'neutral'), ('tamara', 'happy'), ('luka', 'neutral')]):
        sheet.alpha_composite(render_guest(gid, mood), (i * W, 0))
    sheet.save(os.path.join(root, 'art-source', 'preview', 'guests_test.png'))
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        main(root)
