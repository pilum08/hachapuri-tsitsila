# -*- coding: utf-8 -*-
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FINAL = os.path.join(ROOT, ".tools", "prod", "final", "art")
FONT_T = os.path.join(ROOT, "fonts", "RussoOne-Regular.ttf")
FONT_B = os.path.join(ROOT, "fonts", "Neucha-Regular.ttf")

def fit_paste(canvas, path, box):
    im = Image.open(path).convert("RGBA")
    canvas.alpha_composite(im.resize((box[2],box[3]), Image.LANCZOS), (box[0],box[1]))

def hall(levels, cat="cat_sit", out=None, name="Хачапури Цицила"):
    W,H = 1280,720
    c = Image.new("RGBA",(W,H),(30,18,12,255))
    lv = {"wallpaper":levels[0],"floor":levels[1],"ceiling":levels[2],"curtains":levels[3],"chandelier":levels[4],"furniture":levels[5]}
    fit_paste(c, os.path.join(FINAL,"hall",f"wallpaper_{lv['wallpaper']}.png"), (0,0,1280,500))
    fit_paste(c, os.path.join(FINAL,"hall",f"floor_{lv['floor']}.png"), (0,500,1280,220))
    fit_paste(c, os.path.join(FINAL,"hall",f"ceiling_{lv['ceiling']}.png"), (0,0,1280,100))
    fit_paste(c, os.path.join(FINAL,"hall","window.png"), (60,110,380,330))
    fit_paste(c, os.path.join(FINAL,"hall","door.png"), (488,205,210,300))
    fit_paste(c, os.path.join(FINAL,"hall",f"curtains_{lv['curtains']}.png"), (10,70,480,400))
    fit_paste(c, os.path.join(FINAL,"hall",f"chandelier_{lv['chandelier']}.png"), (610,30,300,260))
    fit_paste(c, os.path.join(FINAL,"hall",f"furniture_{lv['furniture']}.png"), (55,495,660,230))
    fit_paste(c, os.path.join(FINAL,"ui","sign_plank.png"), (433,140,324,78))
    fit_paste(c, os.path.join(FINAL,"cat",cat+".png"), (284,270,156,140))
    # sign text
    d = ImageDraw.Draw(c)
    f = ImageFont.truetype(FONT_T, 31)
    # fit text width
    fs = 31
    while fs>14 and d.textlength(name, font=ImageFont.truetype(FONT_T,fs)) > 286:
        fs -= 1
    f = ImageFont.truetype(FONT_T, fs)
    tw = d.textlength(name, font=f)
    d.text((595 - tw/2, 163), name, font=f, fill=(255,228,168,255), stroke_width=4, stroke_fill=(44,25,14,255))
    if out: c.convert("RGB").save(out)
    return c

def menu(out=None, title_path=None, name="Хачапури Цицила"):
    W,H = 1280,720
    bg = Image.open(os.path.join(FINAL,"ui","menu_bg.png")).convert("RGB").resize((W,H), Image.LANCZOS).convert("RGBA")
    tint = Image.new("RGBA",(W,H),(20,13,10,36)); bg.alpha_composite(tint)
    title = Image.open(title_path or os.path.join(FINAL,"ui","title.png")).convert("RGBA").resize((1100,330), Image.LANCZOS)
    bg.alpha_composite(title, (90,4))
    d = ImageDraw.Draw(bg)
    sub = "уютный симулятор грузинского ресторана"
    f = ImageFont.truetype(FONT_B, 30)
    tw = d.textlength(sub, font=f)
    d.text(((W-tw)/2, 322), sub, font=f, fill=(255,241,214,255), stroke_width=4, stroke_fill=(43,25,15,255))
    if out: bg.convert("RGB").save(out)
    return bg

if __name__ == "__main__":
    OUT = os.path.join(ROOT, ".tools", "prod", "previews")
    os.makedirs(OUT, exist_ok=True)
    for name, levels in [("hall_000000",[0,0,0,0,0,0]),("hall_111111",[1,1,1,1,1,1]),("hall_222222",[2,2,2,2,2,2]),("hall_333333",[3,3,3,3,3,3]),("hall_444444",[4,4,4,4,4,4])]:
        try:
            hall(levels, out=os.path.join(OUT,name+".png"))
        except FileNotFoundError as e:
            print("missing for", name, e.filename)
    menu(out=os.path.join(OUT,"menu_preview.png"))
    print("previews done")
