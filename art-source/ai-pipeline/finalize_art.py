# -*- coding: utf-8 -*-
import os, json, shutil, sys
from PIL import Image, ImageFilter
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PROD = os.path.join(ROOT, ".tools", "prod")
OUTDIR = os.path.join(PROD, "out")
FINAL = os.path.join(PROD, "final", "art")
os.makedirs(FINAL, exist_ok=True)
man = json.load(open(os.path.join(PROD,"manifest_all.json"), encoding="utf-8"))

def grade(im, strength=1.0):
    arr = np.asarray(im.convert("RGBA")).astype(np.float32)/255.0
    rgb = arr[...,:3]
    # warm golden grade
    rgb[...,0] *= 1.022; rgb[...,1] *= 0.995; rgb[...,2] *= 0.945
    # saturation
    lum = (0.299*rgb[...,0]+0.587*rgb[...,1]+0.114*rgb[...,2])[...,None]
    rgb = lum + (rgb-lum)*1.045
    # gentle contrast
    rgb = (rgb-0.48)*1.035+0.48
    # lift warm highlights
    rgb = np.clip(rgb,0,1)
    arr[...,:3] = rgb
    out = Image.fromarray((arr*255).round().astype('uint8'), "RGBA")
    return out

ok=[]; missing=[]
for a in man["assets"]:
    aid = a["id"]; tag = aid.replace("/","__")
    rawp = os.path.join(OUTDIR, tag+".png")
    cutp = os.path.join(OUTDIR, tag+"_cut.png")
    srcp = cutp if a["cutout"] else rawp
    if not os.path.exists(srcp):
        missing.append(aid); continue
    im = Image.open(srcp).convert("RGBA")
    if a.get("crop_center"):
        cw,ch = a["crop_center"]; w,h = im.size
        x0=(w-cw)//2; y0=(h-ch)//2
        im = im.crop((x0,y0,x0+cw,y0+ch))
    if not a["cutout"]:
        im = im.convert("RGB").resize((a["target_w"],a["target_h"]), Image.LANCZOS).convert("RGBA")
    else:
        im = im.resize((a["target_w"],a["target_h"]), Image.LANCZOS)
    im = grade(im)
    dest = os.path.join(FINAL, a["src"])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    im.save(dest)
    ok.append(aid)
# copy/generate code-made ui assets if present
ui_code = os.path.join(PROD, "ui_code")
for name in ["title.png", "splash.png"]:
    p = os.path.join(ui_code, name)
    if os.path.exists(p):
        shutil.copyfile(p, os.path.join(FINAL, "ui", name))
        ok.append("ui/"+name)
    else:
        missing.append("ui/"+name)
print("finalized", len(ok), "missing", len(missing))
print("MISSING:", ", ".join(missing))
