# -*- coding: utf-8 -*-
"""Собирает веб-ассеты для docs/: скриншоты и иллюстрации в WebP, иконки, OG-обложку, шрифты, QR.

Запуск из корня репозитория:
    python tools/build_site_assets.py
Зависимости: Pillow; для QR-кода — пакет qrcode (pip install qrcode[pil]).
"""
import os, shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
A = DOCS / "assets"
for sub in ["screens", "dishes", "guests", "fonts", "icons", "img"]:
    (A / sub).mkdir(parents=True, exist_ok=True)
PAGE_URL = "https://pilum08.github.io/hachapuri-tsitsila/"

SHOTS = ROOT / "art-source" / "screenshots"
screen_map = {
    "hall-luxury": "06_restaurant_luxury.png",
    "menu": "02_menu_main.png",
    "khinkali-pinch": "15_khinkali_pinch.png",
    "khinkali-serve": "19_khinkali_serve.png",
    "hachapuri-toppings": "24_hachapuri_toppings.png",
    "hachapuri-serve": "25_hachapuri_serve.png",
    "drink-pour": "32_drink_pour.png",
    "rating": "11_rating.png",
    "recipes": "08_recipes_book.png",
    "start-guest": "05_restaurant_start_guest.png",
    "upgrade": "07_upgrade_shop.png",
    "khinkali-timer": "17_khinkali_timer.png",
    "kitchen-intro": "09_kitchen_intro.png",
    "hachapuri-bake": "23_hachapuri_bake.png",
    "kharcho-add": "27_kharcho_add.png",
}
for key, fn in screen_map.items():
    im = Image.open(SHOTS / fn).convert("RGB")
    im.resize((1280, 720), Image.LANCZOS).save(A / "screens" / (key + "-lg.webp"), "WEBP", quality=83, method=6)
    im.resize((800, 450), Image.LANCZOS).save(A / "screens" / (key + "-sm.webp"), "WEBP", quality=80, method=6)

for did in ["khinkali", "khachapuri_adjar", "khachapuri_imeruli", "kharcho", "lobio", "pkhali"]:
    Image.open(ROOT / "art" / "dishes" / (did + ".png")).convert("RGBA").resize((300, 300), Image.LANCZOS).save(A / "dishes" / (did + ".webp"), "WEBP", quality=86, method=6)
for did in ["wine", "chacha", "tarhunch"]:
    Image.open(ROOT / "art" / "drinks" / (did + ".png")).convert("RGBA").resize((240, 312), Image.LANCZOS).save(A / "dishes" / ("drink-" + did + ".webp"), "WEBP", quality=86, method=6)
for gid in ["gia", "tamara", "luka", "nino", "badri", "manana"]:
    Image.open(ROOT / "art" / "guests" / (gid + "_happy.png")).convert("RGBA").resize((288, 360), Image.LANCZOS).save(A / "guests" / (gid + ".webp"), "WEBP", quality=83, method=6)
Image.open(ROOT / "art" / "cat" / "cat_happy.png").convert("RGBA").resize((300, 273), Image.LANCZOS).save(A / "img" / "cat-happy.webp", "WEBP", quality=84, method=6)
style_sheet = Image.open(ROOT / "art-source" / "preview" / "preview_sheet.jpg").convert("RGB")
style_canvas = Image.new("RGB", (1400, 933), (244, 227, 203))
style_canvas.paste(style_sheet.resize((1185, 933), Image.LANCZOS), ((1400 - 1185) // 2, 0))
style_canvas.save(A / "img" / "style-art.webp", "WEBP", quality=86, method=6)
style_canvas.resize((800, 533), Image.LANCZOS).save(A / "img" / "style-art-800.webp", "WEBP", quality=84, method=6)

icon = Image.open(ROOT / "art" / "icon.png").convert("RGBA")
for size, name in [(32, "favicon-32.png"), (48, "favicon-48.png"), (180, "apple-touch-icon.png"), (192, "icon-192.png"), (512, "icon-512.png")]:
    icon.resize((size, size), Image.LANCZOS).save(A / "icons" / name, "PNG", optimize=True)
icon.resize((64, 64), Image.LANCZOS).save(DOCS / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])

menu = Image.open(SHOTS / "02_menu_main.png").convert("RGB").resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652))
menu.save(A / "img" / "og-cover.jpg", "JPEG", quality=86, optimize=True, progressive=True)

for fn in ["Neucha-Regular.ttf", "RussoOne-Regular.ttf"]:
    shutil.copyfile(ROOT / "fonts" / fn, A / "fonts" / fn)

try:
    import qrcode
    from qrcode.constants import ERROR_CORRECT_M
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_M, box_size=18, border=2)
    qr.add_data(PAGE_URL); qr.make(fit=True)
    qr.make_image(fill_color=(42, 22, 13), back_color=(248, 236, 215)).convert("RGB").resize((560, 560), Image.NEAREST).save(A / "img" / "qr-page.png", optimize=True)
except ImportError:
    print("qrcode не установлен — QR-код не обновлён (pip install qrcode[pil])")
print("Web-ассеты собраны в", A)
