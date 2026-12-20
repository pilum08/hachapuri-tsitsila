# -*- coding: utf-8 -*-
"""Unify existing hall layers with a light warm gouache/paper finish, preserving alpha."""
import os, numpy as np, cv2
from PIL import Image
R="C:/Games/hachapuri"
rng=np.random.default_rng(2027)
def finish(path,out):
    im=Image.open(path).convert("RGBA"); arr=np.array(im).astype(np.float32); h,w=arr.shape[:2]
    low=cv2.resize(rng.normal(0,1,(max(2,h//70),max(2,w//70))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    low=cv2.GaussianBlur(low,(0,0),max(2,min(h,w)//80)); low/=low.std()+1e-6
    fine=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),0.55)
    rgb=arr[...,:3]
    # slight warm, slightly lower blue; preserve dark ink and light windows
    rgb*=np.array([1.025,1.005,0.955])[None,None,:]
    rgb=np.clip(rgb*(1+low[...,None]*0.016)+fine[...,None]*2.2,0,255)
    arr[...,:3]=rgb
    Image.fromarray(arr.astype(np.uint8),"RGBA").save(out)
os.makedirs(R+"/.tools/artgen/out/hall",exist_ok=True)
targets=[]
for prefix,count in [("wallpaper",5),("floor",5),("ceiling",5),("curtains",5),("chandelier",5),("furniture",5)]:
    for i in range(count):
        if prefix=="wallpaper" and i==0: continue
        targets.append(("art/hall/"+prefix+"_"+str(i)+".png", f"{prefix}_{i}.png"))
for n in ["door.png","sign_plank.png"]:
    targets.append(("art/hall/"+n if n=="door.png" else "art/ui/"+n, n))
for src,name in targets:
    finish(os.path.join(R,src), os.path.join(R,".tools/artgen/out/hall",name))
print("hall finish",len(targets))
