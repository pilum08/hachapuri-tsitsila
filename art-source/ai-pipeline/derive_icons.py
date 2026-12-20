# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FINAL = os.path.join(ROOT, ".tools", "prod", "final", "art")
icon_path = os.path.join(FINAL, "icon.png")
if not os.path.exists(icon_path):
    raise SystemExit("icon.png not ready")
icon = Image.open(icon_path).convert("RGBA")
icon_192 = icon.resize((192,192), Image.LANCZOS)
icon_192.convert("RGB").save(os.path.join(FINAL, "icon_192.png"))
# adaptive background from wallpaper_4
wp = Image.open(os.path.join(FINAL, "hall", "wallpaper_4.png")).convert("RGB")
w,h = wp.size
side = min(w,h)
x0=(w-side)//2; y0=(h-side)//2
bg = wp.crop((x0,y0,x0+side,y0+side)).resize((432,432), Image.LANCZOS)
# slightly darken/blur center so foreground reads
bg.save(os.path.join(FINAL, "icon_adaptive_bg.png"))
# adaptive foreground: circular emblem sticker
fg = Image.new("RGBA",(432,432),(0,0,0,0))
em = icon.resize((292,292), Image.LANCZOS)
mask = Image.new("L",(292,292),0)
ImageDraw.Draw(mask).ellipse([2,2,290,290], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(1.5))
em.putalpha(mask)
fg.alpha_composite(em, ((432-292)//2, (432-292)//2))
fg.save(os.path.join(FINAL, "icon_adaptive_fg.png"))
# preview
prev = Image.new("RGBA",(432,432),(255,255,255,255))
prev.alpha_composite(bg.convert("RGBA")); prev.alpha_composite(fg)
prev.convert("RGB").save(os.path.join(ROOT, ".tools", "prod", "adaptive_preview.png"))
print("icons derived")
