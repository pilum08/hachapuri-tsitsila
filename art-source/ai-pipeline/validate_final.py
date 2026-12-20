import os, json
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FINAL = os.path.join(ROOT, ".tools", "prod", "final", "art")
man = json.load(open(os.path.join(ROOT, ".tools", "prod", "manifest_all.json"), encoding="utf-8"))
errs=[]; rows=[]
for a in man["assets"]:
    p = os.path.join(FINAL, a["src"])
    if not os.path.exists(p): errs.append("missing "+a["src"]); continue
    im = Image.open(p)
    if im.size != (a["target_w"], a["target_h"]): errs.append(f"size {a['src']} {im.size} != {(a['target_w'],a['target_h'])}")
    if a["cutout"]:
        if im.mode != "RGBA": errs.append("not rgba "+a["src"])
        else:
            al = im.getchannel("A").getextrema()
            if al[0] > 20: errs.append(f"alpha no transparent {a['src']} {al}")
# derived
for name,size in [("icon.png",(512,512)),("icon_192.png",(192,192)),("icon_adaptive_fg.png",(432,432)),("icon_adaptive_bg.png",(432,432)),("ui/title.png",(1100,330)),("ui/splash.png",(960,480))]:
    p = os.path.join(FINAL, name)
    if not os.path.exists(p): errs.append("missing derived "+name); continue
    im = Image.open(p)
    if im.size != size: errs.append(f"size {name} {im.size} != {size}")
total = sum(len(fs) for _,_,fs in os.walk(FINAL))
print("errors:", len(errs))
for e in errs[:30]: print(" -", e)
print("total files in final:", total)
# sizes listing
for name in ["icon.png","icon_192.png","icon_adaptive_fg.png","ui/title.png","ui/splash.png","dishes/khachapuri_adjar.png","ui_icons/clock.png"]:
    im=Image.open(os.path.join(FINAL,name)); print(name, im.size, im.mode)
