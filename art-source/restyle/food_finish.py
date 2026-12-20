# -*- coding: utf-8 -*-
"""Mild gouache homogenisation for existing dish/drink icons (v1.2.0): warm wash + paper grain, alpha preserved."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R="C:/Games/hachapuri"
rng=np.random.default_rng(123)
def finish(path):
    im=Image.open(path).convert("RGBA"); arr=np.array(im).astype(np.float32); h,w=arr.shape[:2]
    low=cv2.resize(rng.normal(0,1,(max(2,h//40),max(2,w//40))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    low=cv2.GaussianBlur(low,(0,0),4); low/=low.std()+1e-6
    fine=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),0.6)
    a=arr[...,3:4]/255.0
    rgb=arr[...,:3]
    rgb*=np.array([1.025,1.005,0.965])[None,None,:]  # warm grade
    rgb=np.clip(rgb*(1+low[...,None]*0.018)+fine[...,None]*2.0,0,255)
    arr[...,:3]=rgb
    return Image.fromarray(arr.astype(np.uint8),"RGBA")
for sub in ["dishes","drinks"]:
    for n in os.listdir(os.path.join(R,"art",sub)):
        if not n.endswith(".png") or n=="khinkali.png": continue
        p=os.path.join(R,"art",sub,n); out=finish(p); out.save(p)
# cat sheet
names=[("sit","Сидит"),("curious","Любопытная"),("happy","Довольная"),("sleep","Спит")]
W,H=4*240,290; sheet=Image.new("RGB",(W,H),(244,231,210)); d=ImageDraw.Draw(sheet)
f=ImageFont.truetype(R+"/docs/assets/fonts/Neucha-Regular.ttf",22)
for i,(n,l) in enumerate(names):
    a=Image.open(os.path.join(R,"art","cat","cat_"+n+".png")).convert("RGBA")
    sheet.paste(a,(i*240+10,10),a); d.text((i*240+14,228),l,font=f,fill=(42,24,16))
sheet.save(R+"/.tools/cats_sheet.jpg",quality=92)
print("done")
