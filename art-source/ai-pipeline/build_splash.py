# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONT_B = os.path.join(ROOT, "fonts", "Neucha-Regular.ttf")
OUT = os.path.join(ROOT, ".tools", "prod", "ui_code")
TITLE = os.path.join(OUT, "title.png")
EX = os.path.join(ROOT, "art-source", "photoshop", "out", "example_one.png")
W,H = 960,480
bg = Image.open(EX).convert("RGB")
# crop 2:1 from the example, preserving faces and food
crop = bg.crop((0, 190, 1536, 958)).resize((W,H), Image.LANCZOS)
# warm dark overlay for legibility
arr = np.array(crop).astype(np.float32)/255.0
yy = np.linspace(0,1,H)[:,None,None]
top_dark = 0.58*(1 - np.clip(yy/0.72,0,1))
bot_dark = 0.28*np.clip((yy-0.72)/0.28,0,1)
arr = arr*(1-top_dark) + np.array([0.13,0.065,0.035])[None,None,:]*top_dark
arr = arr*(1-bot_dark) + np.array([0.10,0.05,0.03])[None,None,:]*bot_dark
arr = np.clip(arr,0,1)
bg = Image.fromarray((arr*255).astype('uint8')).convert("RGBA")
# title
title = Image.open(TITLE).convert("RGBA")
tw = 640; th = round(title.height*tw/title.width)
title = title.resize((tw,th), Image.LANCZOS)
bg.alpha_composite(title, ((W-tw)//2, 22))
# subtitle
d = ImageDraw.Draw(bg)
f = ImageFont.truetype(FONT_B, 34)
sub = "уютный симулятор грузинского ресторана"
bbox = d.textbbox((0,0), sub, font=f, stroke_width=4)
sw = bbox[2]-bbox[0]
y = 250
d.text(((W-sw)//2, y), sub, font=f, fill=(255, 240, 212, 255), stroke_width=4, stroke_fill=(45, 22, 12, 255))
# small ornament line
d.line([(W//2-190, y+48), (W//2+190, y+48)], fill=(240, 190, 95, 200), width=2)
bg.convert("RGB").save(os.path.join(OUT, "splash.png"))
print("saved splash", bg.size)
