# -*- coding: utf-8 -*-
"""Собирает три согласовательных листа (варианты А, Б, В) из новых растровых элементов."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from brushkit import *
from gen_characters_lab import draw_gia, draw_tamara
from gen_food_lab import draw_khinkali_plate, draw_hachapuri_boat, draw_interior

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'out')
FONT_T = os.path.join(ROOT, 'fonts', 'RussoOne-Regular.ttf')
FONT_B = os.path.join(ROOT, 'fonts', 'Neucha-Regular.ttf')

TITLES = {
    'A': ('А', 'Тушь и акварель', 'мягкие потёки, зерно бумаги, тёплый контур'),
    'B': ('Б', 'Гуашь и уголь', 'плотные мазки, угольный контур, больше объёма'),
    'C': ('В', 'Комикс-гуашь', 'чёткий контур, крупные пятна, меньше зерна'),
}


def make_card(key, style: Style):
    W, H = 1800, 1090
    bg = Painter(W, H, 1, bg='#ead9bb', seed=900 + ord(key))
    bg.paint_canvas('#e9d7b8', style, seed=910 + ord(key), swath_mult=0.5)
    bg.wash(180, 430, 360, 420, '#f2d9b0', alpha=62, blur=46, seed=920 + ord(key))
    bg.wash(760, 520, 300, 380, '#d7a98a', alpha=40, blur=50, seed=930 + ord(key))
    bg.wash(1460, 640, 420, 430, '#9fb7a0', alpha=50, blur=50, seed=940 + ord(key))
    bg.wash(1320, 180, 380, 180, '#f2c68f', alpha=48, blur=44, seed=950 + ord(key))
    # декоративные мазки-подложки под персонажей (мягкие цветовые поля)
    bg.paint_soft(blob(285, 612, 250, 424, seed=960, irregularity=0.06), '#f3e1c1', blur=34, alpha=58, smooth=False)
    bg.paint_soft(blob(832, 640, 240, 400, seed=961, irregularity=0.06), '#f3dfc2', blur=34, alpha=52, smooth=False)
    # шапка-лента
    ribbon = [(34, 74), (120, 44), (380, 34), (660, 44), (984, 34), (1022, 74), (976, 112), (660, 104), (380, 118), (130, 110), (42, 108)]
    bg.paint(ribbon, '#4a1c27', style, outline_w=6.0, seed=970 + ord(key), swath_mult=0.9, vol_mult=0.7)
    bg.highlight([(90, 58), (240, 48), (420, 50)], '#c98a95', 95, 10, 2.4, seed=975 + ord(key))
    # круглый жетон с буквой
    badge = blob(76, 74, 32, 32, seed=980 + ord(key), n=8, irregularity=0.06)
    bg.paint(badge, '#e0aa4a', style, outline_w=5.0, seed=980 + ord(key), smooth=False, swath_mult=0.5, vol_mult=0.6)
    card = bg.finish(paper=True, paper_strength=0.5, seed=990 + ord(key))

    # элементы (каждый рисуется на своём холсте и вклеивается)
    gia = draw_gia(style, S=2, seed=101)
    tam = draw_tamara(style, S=2, seed=303)
    interior = draw_interior(style, S=2, seed=808)
    kh = draw_khinkali_plate(style, S=2, seed=505)
    hp = draw_hachapuri_boat(style, S=2, seed=707)

    # лёгкие цветные подложки-«ореолы» уже есть; композит
    card.alpha_composite(gia, (14, 146))
    card.alpha_composite(tam, (560, 186))
    # правая колонка
    inter = interior.resize((720, 400), Image.LANCZOS)
    card.alpha_composite(inter, (1068, 136))
    kh_s = kh.resize((480, 425), Image.LANCZOS)
    card.alpha_composite(kh_s, (1068, 558))
    hp_s = hp.resize((312, 244), Image.LANCZOS)
    card.alpha_composite(hp_s, (1486, 774))
    # подпись под интерьером не нужна; добавляем аккуратные подписи-указатели
    d = ImageDraw.Draw(card)
    # текст на ленте
    letter, title, desc = TITLES[key]
    f_letter = ImageFont.truetype(FONT_T, 38)
    f_title = ImageFont.truetype(FONT_T, 30)
    f_desc = ImageFont.truetype(FONT_B, 29)
    # буква на жетоне
    bb = d.textbbox((0, 0), letter, font=f_letter)
    d.text((76 - (bb[2] - bb[0]) / 2 - bb[0], 74 - (bb[3] - bb[1]) / 2 - bb[1] - 1), letter, font=f_letter, fill=(56, 30, 20, 255))
    x = 128
    d.text((x, 72), title, font=f_title, fill=(255, 236, 206, 255), anchor='lm', stroke_width=2, stroke_fill=(43, 26, 20, 255))
    tw_ = d.textlength(title, font=f_title)
    d.text((x + tw_ + 18, 73), '— ' + desc, font=f_desc, fill=(244, 216, 170, 255), anchor='lm')
    return card.convert('RGB')


def main():
    os.makedirs(OUT, exist_ok=True)
    cards = []
    for k in 'ABC':
        card = make_card(k, STYLES[k])
        path = os.path.join(OUT, f'style_{k}.png')
        card.save(path)
        cards.append(card)
        print('saved', path, card.size)
    # сводный лист (три варианта рядом в уменьшенном виде)
    w, h = 1200, 727
    sheet = Image.new('RGB', (w, h * 3 + 20), (240, 230, 214))
    for i, c in enumerate(cards):
        sheet.paste(c.resize((w, h), Image.LANCZOS), (0, i * (h + 10)))
    sheet.save(os.path.join(OUT, 'style_all.png'))
    print('all done')


if __name__ == '__main__':
    main()
