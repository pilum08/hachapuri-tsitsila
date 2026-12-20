# -*- coding: utf-8 -*-
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONT_T = os.path.join(ROOT, "fonts", "RussoOne-Regular.ttf")
FONT_B = os.path.join(ROOT, "fonts", "Neucha-Regular.ttf")
PROD = os.path.join(ROOT, ".tools", "prod")
OUT = os.path.join(PROD, "ui_code")
os.makedirs(OUT, exist_ok=True)

def gradient_text_mask(text, font, size, W, H, pos, top, bottom, stroke, outline_col, shadow_off=(0,9), shadow_blur=2.0, highlight=True):
    mask = Image.new("L",(W,H),0)
    d = ImageDraw.Draw(mask)
    d.text(pos, text, font=font, fill=255, anchor="mm")
    fill = Image.new("RGBA",(W,H),(0,0,0,0))
    # outline + shadow layers
    out = Image.new("RGBA",(W,H),(0,0,0,0))
    od = ImageDraw.Draw(out)
    od.text((pos[0]+shadow_off[0], pos[1]+shadow_off[1]), text, font=font, fill=(26,11,5,210), stroke_width=stroke, stroke_fill=(26,11,5,210), anchor="mm")
    out = out.filter(ImageFilter.GaussianBlur(shadow_blur))
    out2 = Image.new("RGBA",(W,H),(0,0,0,0))
    ImageDraw.Draw(out2).text(pos, text, font=font, fill=outline_col, stroke_width=stroke, stroke_fill=outline_col, anchor="mm")
    # gradient fill
    ys = np.linspace(0,1,H)[:,None]
    grads = np.zeros((H,W,4), dtype=np.uint8)
    for c in range(3):
        grads[...,c] = (top[c]*(1-ys) + bottom[c]*ys).astype(np.uint8)
    grads[...,3] = 255
    grad_img = Image.fromarray(grads,"RGBA")
    fill = Image.composite(grad_img, Image.new("RGBA",(W,H),(0,0,0,0)), mask)
    # subtle noise texture in fill
    rng = np.random.default_rng(5)
    noise = rng.normal(0, 6, (H,W)).astype(np.float32)
    nimg = Image.fromarray(np.clip(noise+128,0,255).astype('uint8'),"L")
    nimg = nimg.filter(ImageFilter.GaussianBlur(0.6))
    noise_rgba = Image.merge("RGBA", (nimg,nimg,nimg,Image.new("L",(W,H),40)))
    fill = Image.alpha_composite(fill, Image.composite(noise_rgba, Image.new("RGBA",(W,H),(0,0,0,0)), mask))
    res = Image.new("RGBA",(W,H),(0,0,0,0))
    res = Image.alpha_composite(res, out)
    res = Image.alpha_composite(res, out2)
    res = Image.alpha_composite(res, fill)
    if highlight:
        hl = Image.new("RGBA",(W,H),(0,0,0,0))
        ImageDraw.Draw(hl).text((pos[0], pos[1]-4), text, font=font, fill=(255,248,225,110), anchor="mm")
        # keep highlight only inside top part of glyph mask
        topmask = Image.new("L",(W,H),0)
        ImageDraw.Draw(topmask).rectangle([0,0,W,max(0,pos[1]-8)], fill=255)
        hl.putalpha(ImageChops.multiply(hl.getchannel("A"), ImageChops.multiply(mask, topmask)))
        res = Image.alpha_composite(res, hl)
    return res

def trim_alpha(im):
    bbox = im.getchannel("A").getbbox()
    return im.crop(bbox) if bbox else im

def make_title(dishes=True):
    W,H = 1100,330
    title = Image.new("RGBA",(W,H),(0,0,0,0))
    f1 = ImageFont.truetype(FONT_T, 98)
    f2 = ImageFont.truetype(FONT_T, 126)
    # line 1 and 2 centered
    title = Image.alpha_composite(title, gradient_text_mask("ХАЧАПУРИ", f1, 98, W, H, (W//2-6, 88), (255,247,225), (238,218,180), 10, (57,27,14,255), shadow_off=(0,8)))
    title = Image.alpha_composite(title, gradient_text_mask("ЦИЦИЛА", f2, 126, W, H, (W//2-6, 205), (255,216,98), (226,136,42), 12, (57,27,14,255), shadow_off=(0,10)))
    # side painted dishes
    if dishes:
        try:
            left = trim_alpha(Image.open(os.path.join(PROD,"out","dishes__khinkali_cut.png")).convert("RGBA"))
            left.thumbnail((185, 170), Image.LANCZOS)
            left = left.rotate(-8, resample=Image.BICUBIC, expand=True)
            title.alpha_composite(left, (6, 155))
            right = trim_alpha(Image.open(os.path.join(PROD,"out","dishes__khachapuri_adjar_cut.png")).convert("RGBA"))
            right.thumbnail((185, 165), Image.LANCZOS)
            right = right.rotate(7, resample=Image.BICUBIC, expand=True)
            title.alpha_composite(right, (W-8-right.width, 170))
        except Exception as e:
            print("dish decoration skipped:", e)
    # small sparkles
    d = ImageDraw.Draw(title)
    for (x,y,r,c) in [(190,58,3,(245,196,96,210)),(905,58,3,(245,196,96,210)),(130,276,2,(232,92,52,160)),(975,280,2,(232,92,52,160)),(250,306,2,(245,196,96,160)),(860,306,2,(245,196,96,160))]:
        d.ellipse([x-r,y-r,x+r,y+r], fill=c)
    return title

title = make_title()
title.save(os.path.join(OUT,"title.png"))
# preview on dark tavern-like background
bg = Image.open(os.path.join(ROOT,"art-source","photoshop","out","example_one.png")).convert("RGB").resize((1100,734)).crop((0,0,1100,330))
prev = bg.copy().convert("RGBA"); prev.alpha_composite(title)
prev.convert("RGB").save(os.path.join(OUT,"title_preview.png"))
print("title saved", title.size)
