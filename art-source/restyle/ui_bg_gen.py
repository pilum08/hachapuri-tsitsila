# -*- coding: utf-8 -*-
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R="C:/Games/hachapuri"
# ---------- title.png: keep lettering, replace old side icons with new dish icons ----------
title=Image.open(R+"/art/ui/title.png").convert("RGBA"); arr=np.array(title); arr[:, :248, 3]=0; arr[:, 845:, 3]=0
title=Image.fromarray(arr,"RGBA")
kh=Image.open(R+"/art/dishes/khinkali.png").convert("RGBA").resize((225,225),Image.LANCZOS)
title.alpha_composite(kh,(14,100))
hach=Image.open(R+"/art/dishes/khachapuri_adjar.png").convert("RGBA").resize((225,225),Image.LANCZOS)
title.alpha_composite(hach,(858,98))
title.save(R+"/art/ui/title.png")
# ---------- kitchen_bg: approved hall illustration as cozy tavern kitchen backdrop, darkened ----------
bg=Image.open(R+"/art-source/preview/hall_corner.png").convert("RGB").resize((1280,720),Image.LANCZOS)
a=np.array(bg).astype(np.float32)
a*=np.array([0.86,0.81,0.76])[None,None,:]
a=np.clip(a*0.94+6,0,255).astype(np.uint8)
# warm vignette
h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w]
r=np.sqrt(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
vig=1-np.clip((r-0.55)/0.8,0,1)**1.4*0.35
a=(a*vig[...,None]).astype(np.uint8)
Image.fromarray(a,"RGB").save(R+"/art/ui/kitchen_bg.png")
# ---------- splash 960x480: reference group art + title ----------
ref=Image.open(R+"/art-source/reference/style.png").convert("RGB")
small=ref.resize((960,640),Image.LANCZOS).crop((0,80,960,560))
canvas=Image.new("RGBA",(960,480),(0,0,0,255)); canvas.paste(small,(0,0))
# top gradient to make logo readable
overlay=Image.new("RGBA",(960,480),(0,0,0,0)); d=ImageDraw.Draw(overlay)
for y in range(0,200):
    alpha=int(170*(1-y/200)**1.2)
    d.line([(0,y),(960,y)],fill=(30,15,10,alpha))
canvas.alpha_composite(overlay)
lg=Image.open(R+"/art/ui/title.png").convert("RGBA")
lg.thumbnail((600,180),Image.LANCZOS)
canvas.alpha_composite(lg,((960-lg.width)//2,6))
d2=ImageDraw.Draw(canvas); font=ImageFont.truetype(R+"/fonts/Neucha-Regular.ttf",25)
txt="уютный симулятор грузинского ресторана"
bb=d2.textbbox((0,0),txt,font=font); tw=bb[2]-bb[0]
tx=(960-tw)//2; ty=180
for ox in (-3,-1,0,1,3):
    for oy in (-2,-1,0,1,2):
        d2.text((tx+ox,ty+oy),txt,font=font,fill=(42,20,14,255))
d2.text((tx,ty),txt,font=font,fill=(255,241,214,255))
canvas.convert("RGB").save(R+"/art/ui/splash.png")
# previews
canvas.convert("RGB").save(R+"/.tools/splash_preview.jpg",quality=92)
Image.fromarray(a,"RGB").resize((960,540),Image.LANCZOS).save(R+"/.tools/kitchen_bg_preview.jpg",quality=92)
title.save(R+"/.tools/title_preview.png")
print("ok")
