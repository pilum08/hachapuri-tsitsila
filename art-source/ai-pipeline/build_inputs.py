# -*- coding: utf-8 -*-
import os, json, math
from PIL import Image, ImageDraw
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PROD = os.path.join(ROOT, ".tools", "prod")
ART = os.path.join(ROOT, "art-source", "legacy", "art_v1")
OUT = os.path.join(PROD, "inits")
os.makedirs(OUT, exist_ok=True)
BG = (231, 211, 179, 255)

STYLE = "lush painterly storybook illustration, warm gouache and oil painting, bold hand-drawn dark brown outlines, textured brushwork, rich terracotta ochre ruby and olive palette, warm golden tavern light, lively expressive semi-realistic style, highly detailed"
NEG = "photo, photorealistic, 3d render, cgi, blurry, lowres, watermark, signature, text, letters, deformed, extra limbs, bad hands, extra fingers, ugly, flat vector, simple shapes, modern, plain white background"

assets = []
def add(aid, category, src, gen, cutout=True, strength=0.5, seed=1, prompt="", neg_extra="", steps=8, guidance=1.5, init_mode=None, crop_center=None, special=None, lora_scale=0.9):
    assets.append(dict(id=aid, category=category, src=src, gen=list(gen), cutout=cutout, strength=strength, seed=seed, prompt=prompt, negative=NEG + (", " + neg_extra if neg_extra else ""), steps=steps, guidance=guidance, init_mode=init_mode, crop_center=crop_center, special=special, lora_scale=lora_scale))

# ---------------- guests ----------------
guest_info = {
 "gia": ("middle-aged Georgian man with a dark fluffy papakha fur hat, big curled handlebar mustache, deep burgundy chokha coat with gold gazyr cartridge holders and white shirt, dark trousers", 201),
 "tamara": ("kind elderly Georgian woman with white hair, red polka-dot headscarf, round glasses, rosy cheeks, sage green dress and white embroidered apron", 211),
 "luka": ("young Georgian student man with a mop of curly brown hair, round glasses, orange shirt, brown backpack straps, blue jeans", 221),
 "nino": ("young Georgian woman with long black hair, teal dress with golden sash, pearl necklace, earrings, rosy cheeks", 231),
 "badri": ("plump cheerful Georgian man with mustache, balding head with brown side hair, blue vest over white shirt, dark trousers", 241),
 "manana": ("elegant Georgian woman with a wide-brimmed purple hat with pink feather, pearl necklace, burgundy dress with gold belt, earrings", 251),
}
moods = {
 "neutral": ("calm friendly expression", 0),
 "happy": ("joyful open-mouthed smile, sparkling eyes, rosy cheeks", 1),
 "angry": ("angry frown, furrowed brows, red flushed cheeks, annoyed expression", 2),
}
for g,(desc,seed) in guest_info.items():
    for m,(mood,mi) in moods.items():
        prompt = f"Full figure storybook character illustration of a {desc}, {mood}, standing, {STYLE}"
        add(f"guests/{g}_{m}", "guests", f"guests/{g}_{m}.png", (384,480), True, 0.55, seed+mi*7, prompt, "cropped head, cropped feet, extra characters")

# ---------------- cat ----------------
cat_poses = {
 "cat_sit": ("sitting upright, tail curled, big green eyes, looking forward", 301),
 "cat_sleep": ("sleeping curled up, eyes closed, gentle smile", 311),
 "cat_happy": ("happy closed-eye smile, one paw raised, little floating hearts", 321),
 "cat_curious": ("head tilted, wide curious eyes, a floating question mark", 331),
}
for name,(pose,seed) in cat_poses.items():
    prompt = f"Storybook illustration of a cute fluffy ginger tabby cat with white chest, big green eyes, {pose}, {STYLE}"
    add(f"cat/{name}", "cat", f"cat/{name}.png", (448,408), True, 0.45, seed, prompt, "dog, human, text")

# ---------------- dishes ----------------
dishes = {
 "khinkali": ("plate of Georgian khinkali dumplings, soft pale ivory-white dough with twisted tops, one dumpling cut open showing juicy meat filling, fresh herbs, steam, patterned ceramic plate", 401, "golden brown, yellow, burnt, fried"),
 "khachapuri_adjar": ("boat-shaped Adjarian khachapuri bread with golden baked crust, molten white cheese, ONE single glossy raw chicken egg yolk only in the center, no egg white, no butter, fresh herbs, patterned ceramic plate", 411, "egg white, butter, two yolks, double yolk, fried egg, white ring around yolk"),
 "khachapuri_imeruli": ("round Imeretian khachapuri flatbread with golden-brown baked crust, melted cheese, one wedge cut out, fresh herbs, no egg, no butter, patterned ceramic plate", 421, "egg, egg yolk, butter, egg white"),
 "kharcho": ("Georgian kharcho soup in a painted clay bowl, rich red beef broth, tender beef pieces, rice, fresh herbs, tkemali, steam, decorative clay bowl with Georgian ornaments", 431, "pasta, noodles"),
 "lobio": ("Georgian lobio red bean stew in a painted clay bowl, red beans, onions, cilantro, pomegranate seeds, steam, warm decorative clay bowl", 441, "soup, meat"),
 "pkhali": ("plate of Georgian pkhali, green spinach-walnut balls with pomegranate seeds, fresh herbs, walnut sauce, patterned ceramic plate", 451, "meat, fried"),
}
for name,(desc,seed,bad) in dishes.items():
    prompt = f"Richly painted storybook food illustration of a {desc}, {STYLE}"
    add(f"dishes/{name}", "dishes", f"dishes/{name}.png", (512,512), True, 0.45, seed, prompt, bad, special=("adjar_no_white" if name=="khachapuri_adjar" else None))
# ---------------- drinks ----------------
drinks = {
 "wine": ("glass of ruby red Georgian wine with a bunch of purple grapes beside it", 501, "water, juice"),
 "chacha": ("small clear glass of chacha grape vodka with golden highlights, a bunch of green grapes beside it", 511, "beer, milk"),
 "tarhunch": ("tall glass of green tarragon lemonade, ice cubes, lemon slice, mint leaves, red straw", 521, "soda can, bottle"),
}
for name,(desc,seed,bad) in drinks.items():
    prompt = f"Richly painted storybook drink still life of a {desc}, {STYLE}"
    add(f"drinks/{name}", "drinks", f"drinks/{name}.png", (400,520), True, 0.45, seed, prompt, bad)

# ---------------- wallpapers ----------------
walls = {
 0: "old cracked grey-ochre plaster wall with peeling paint patches and fine cracks, aged, empty wall",
 1: "warm cream wallpaper with small repeating pink flowers and green leaves, vintage cozy style, empty wall",
 2: "cream and ochre wallpaper with geometric diamond patterns and a decorative ornamental band of Georgian motifs, empty wall",
 3: "deep burgundy wallpaper with intricate gold Georgian diamond lattice and floral ornaments, rich silk-like texture, empty wall",
 4: "luxurious ruby red and gold silk wallpaper with large ornate Georgian floral medallions and gilded borders, warm sheen, empty wall",
}
for lvl,desc in walls.items():
    add(f"hall/wallpaper_{lvl}", "hall", f"hall/wallpaper_{lvl}.png", (768,300), False, 0.5, 601+lvl, f"Lush painterly storybook interior background of a {desc}, {STYLE}, no furniture, no people", "furniture, people, window, door")
# ---------------- floors ----------------
floors = {
 0: "old worn wooden plank floor, grey-brown, cracks, peeling paint and scuffs",
 1: "warm honey-colored aged wooden parquet floor with planks, nails and gaps",
 2: "polished golden wooden parquet floor with neat rows of planks",
 3: "ornate cream and burgundy diamond-patterned tile floor with Georgian ornaments",
 4: "luxurious ornate palace floor with cream, ruby, gold and turquoise geometric rosette inlay",
}
for lvl,desc in floors.items():
    add(f"hall/floor_{lvl}", "hall", f"hall/floor_{lvl}.png", (768,192), False, 0.5, 651+lvl, f"Lush painterly storybook floor texture of a {desc}, {STYLE}, flat top-down view, no furniture, no walls", "furniture, walls, people", init_mode="width_pad", crop_center=(768,132))
# ---------------- ceilings ----------------
ceilings = {
 0: "old cracked grey plaster ceiling with peeling paint",
 1: "fresh cream plaster ceiling with a simple molding",
 2: "elegant ivory ceiling with ornate plaster molding and repeating rosettes",
 3: "dark carved wood beamed ceiling with warm oak planks",
 4: "ornate palatial cream and gold ceiling with repeating painted floral rosettes and gilded molding",
}
for lvl,desc in ceilings.items():
    add(f"hall/ceiling_{lvl}", "hall", f"hall/ceiling_{lvl}.png", (768,192), False, 0.5, 701+lvl, f"Lush painterly storybook ceiling band of a {desc}, {STYLE}, decorative panel, no fixtures, no people", "furniture, walls, people, chandelier", init_mode="width_pad", crop_center=(768,60))
# ---------------- curtains ----------------
curtains = {
 0: ("a simple wooden curtain rod with finials, empty, no fabric", 751),
 1: ("golden-yellow folk curtains with small white dots hanging on both sides of an opening, simple straight valance", 761),
 2: ("cream curtains with red floral embroidery and decorative red trim, hanging panels", 771),
 3: ("deep burgundy velvet curtains with gold fringe, swags, tassels and tie-backs", 781),
 4: ("opulent burgundy and gold brocade curtains with cream embroidered under-curtains, ornate swags, tassels and tie-backs", 791),
}
for lvl,(desc,seed) in curtains.items():
    add(f"hall/curtains_{lvl}", "hall", f"hall/curtains_{lvl}.png", (512,432), True, 0.5, seed, f"Lush painterly storybook illustration of {desc}, {STYLE}", "window, people, text")
# ---------------- chandeliers ----------------
chands = {
 0: ("a simple bare light bulb hanging from a cord, warm glow", 801),
 1: ("a hanging lamp with a wide cream and gold painted lampshade and a glowing bulb", 811),
 2: ("a bronze chandelier with three candle-style lights, warm golden glow", 821),
 3: ("an ornate bronze chandelier with six glowing candle lamps, warm golden light", 831),
 4: ("a luxurious bronze and gold chandelier with crystal drops and many glowing candles", 841),
}
for lvl,(desc,seed) in chands.items():
    add(f"hall/chandelier_{lvl}", "hall", f"hall/chandelier_{lvl}.png", (448,384), True, 0.5, seed, f"Lush painterly storybook illustration of {desc}, {STYLE}", "text, people")
# ---------------- furniture ----------------
furn = {
 0: ("two sets of simple old cafe tables with two white chairs each, a bottle and a plate on each table, worn wood", 851),
 1: ("two sets of cozy wooden tables with simple chairs, cups and plates on the tables", 861),
 2: ("two carved wooden dining tables with flower vases and ornate chairs", 871),
 3: ("two rich dark carved-wood dining sets with ruby-red upholstered chairs, plates and wine, gold ornaments", 881),
 4: ("two luxurious palatial dining sets, gilded carved wood, red velvet chairs, white tablecloths, flowers and wine", 891),
}
for lvl,(desc,seed) in furn.items():
    add(f"hall/furniture_{lvl}", "hall", f"hall/furniture_{lvl}.png", (768,272), True, 0.5, seed, f"Lush painterly storybook illustration of {desc}, {STYLE}", "people, text")
# ---------------- window & door ----------------
add("hall/window", "hall", "hall/window.png", (448,392), True, 0.5, 901,
    f"Cozy wooden-framed window with a view of snow-capped Caucasus mountains, green valley, red-roofed village houses and a hilltop church, warm sun, flowers on the windowsill, {STYLE}", "people, text, curtains")
add("hall/door", "hall", "hall/door.png", (320,456), True, 0.5, 911,
    f"Wooden paneled tavern door with a small top window, carved Georgian ornaments, brass handle, small blank plaque, no text, {STYLE}", "text, letters, people")

# ---------------- UI backgrounds ----------------
menu_prompt = f"Cozy Georgian tavern exterior at dusk in the Caucasus mountains, stone and wood facade with warm glowing windows, wooden door, hanging blank signboard, clay jugs, flower pots, grapevine, pomegranate tree, lanterns, big moon and stars, snow-capped mountains, cute ginger cat sitting by the entrance, lush painterly storybook illustration, bold dark-brown hand-drawn outlines, rich gouache and oil texture, warm golden and deep blue night palette, highly detailed, no text, no letters"
add("ui/menu_bg", "ui", "ui/menu_bg.png", (768,432), False, 0.52, 1001, menu_prompt, "text, letters, logo, typography, sign text", special="blank_menu_sign")
kitchen_prompt = f"Cozy Georgian tavern kitchen interior, copper pots and ladles hanging on a wooden rack, shelves with ceramic plates and clay jars, strings of red peppers and garlic, brick and plaster wall, wooden table with dough and khinkali, warm hanging lamps, small window showing mountains, lush painterly storybook illustration, bold dark-brown hand-drawn outlines, warm golden light, rich terracotta ochre and copper palette, highly detailed, no text"
add("ui/kitchen_bg", "ui", "ui/kitchen_bg.png", (768,432), False, 0.6, 1011, kitchen_prompt, "text, letters, people")
sign_prompt = f"Wooden hanging tavern sign board, dark carved wood with an ornate gold Georgian border, a small painted pomegranate motif in the corners, empty center for lettering, no text, {STYLE}"
add("ui/sign_plank", "ui", "ui/sign_plank.png", (768,184), True, 0.5, 1021, sign_prompt, "text, letters, people")

# ---------------- UI icons ----------------
icons = {
 "coin": ("a round gold coin with an embossed Georgian ornament and grape cluster", 1101),
 "star": ("a golden five-pointed star with warm highlights", 1111),
 "star_empty": ("an empty golden five-pointed star outline", 1121),
 "heart": ("a glossy red heart with warm highlights", 1131),
 "clock": ("a round cream clock face with brown hands and small red center", 1141),
 "sound_on": ("a wooden speaker with three warm golden sound waves", 1151),
 "sound_off": ("a wooden speaker with a red cross for muted sound", 1161),
}
for name,(desc,seed) in icons.items():
    add(f"ui_icons/{name}", "icons", f"ui_icons/{name}.png", (320,320), True, 0.45, seed,
        f"Painterly storybook icon of {desc}, bold dark-brown hand-drawn outline, rich warm gouache texture, centered, simple beige background, highly detailed", "extra objects")
# ---------------- app icon ----------------
add("icon", "icon", "icon.png", (512,512), False, 0.5, 1201,
    "Lush painterly storybook app icon, cute smiling khinkali dumpling mascot with big eyes, rosy cheeks and a little dark papakha hat, inside an ornate round golden frame with Georgian ornaments, ruby red and gold background, pomegranate branches, warm gouache and oil texture, bold dark-brown outlines, centered, no text", "text, letters, banner", special="blank_icon_banner")

# ---------- build inits ----------
def build_one(a):
    src_path = os.path.join(ART, a["src"])
    im = Image.open(src_path).convert("RGBA")
    tw, th = im.size
    gw, gh = a["gen"]
    mode = a["init_mode"] or ("cutout" if a["cutout"] else "cover")
    mask = None
    if mode == "cutout":
        # fit whole RGBA into gen canvas, preserving its own transparent margins
        s = min(gw/im.width, gh/im.height)
        nw, nh = max(1,round(im.width*s)), max(1,round(im.height*s))
        r = im.resize((nw,nh), Image.LANCZOS)
        canvas = Image.new("RGBA",(gw,gh),BG)
        ox, oy = (gw-nw)//2, (gh-nh)//2
        canvas.alpha_composite(r,(ox,oy))
        m = Image.new("L",(gw,gh),0); m.paste(r.getchannel("A"),(ox,oy))
        mask = m
        init = canvas.convert("RGB")
    elif mode == "cover":
        # cover-crop to gen aspect
        target_ar = gw/gh; ar = im.width/im.height
        if ar > target_ar:
            nh = gh; nw = round(gh*ar); r = im.resize((nw,nh), Image.LANCZOS)
            x0 = (nw-gw)//2; r = r.crop((x0,0,x0+gw,gh))
        else:
            nw = gw; nh = round(gw/ar); r = im.resize((nw,nh), Image.LANCZOS)
            y0 = (nh-gh)//2; r = r.crop((0,y0,gw,y0+gh))
        canvas = Image.new("RGBA",(gw,gh),BG); canvas.alpha_composite(r)
        init = canvas.convert("RGB")
    elif mode == "width_pad":
        # fit width, pad top/bottom with bg
        nw = gw; nh = round(im.height*gw/im.width)
        r = im.resize((nw,nh), Image.LANCZOS)
        canvas = Image.new("RGBA",(gw,gh),BG)
        oy = (gh-nh)//2
        canvas.alpha_composite(r,(0,oy))
        init = canvas.convert("RGB")
    else:
        raise ValueError(mode)
    # special init edits
    if a.get("special") == "blank_menu_sign":
        d = ImageDraw.Draw(init)
        sx = gw/1280.0
        box = [round(480*sx), round(384*sx), round(808*sx), round(466*sx)]
        d.rounded_rectangle(box, radius=7, fill=(88, 47, 28), outline=(205, 150, 64), width=3)
        d.rounded_rectangle([box[0]+5,box[1]+5,box[2]-5,box[3]-5], radius=5, outline=(120, 68, 34), width=2)
    elif a.get("special") == "blank_icon_banner":
        d = ImageDraw.Draw(init)
        sx = gw/512.0
        box = [round(28*sx), round(404*sx), round(484*sx), round(478*sx)]
        d.rounded_rectangle(box, radius=10, fill=(94, 20, 30), outline=(214, 164, 68), width=4)
        # decorative zigzag lines instead of text
        for yy in (box[1]+12, box[3]-12):
            pts=[]
            for k in range(0, 23):
                x = box[0]+16 + (box[2]-box[0]-32)*k/22.0
                pts.append((x, yy + (5 if k%2 else -5)))
            d.line(pts, fill=(214, 164, 68), width=2)
    if a.get("special") == "adjar_no_white":
        hc_path = os.path.join(ROOT, "art-source", "ai-pipeline", "sources", "hachapuri_yolk_cut.png")
        if os.path.exists(hc_path):
            hc = Image.open(hc_path).convert("RGBA")
            nw = int(gw*1.0); nh = int(round(hc.height*nw/hc.width))
            hc = hc.resize((nw,nh), Image.LANCZOS)
            hx = (gw-nw)//2; hy = int(gh*0.30)
            init_rgba = init.convert("RGBA"); init_rgba.alpha_composite(hc, (hx,hy))
            init = init_rgba.convert("RGB")
            print("adjar init uses one-yolk overlay", hx, hy, nw, nh)
    aid = a["id"].replace("/","__")
    init_path = os.path.join(OUT, aid + ".png")
    init.save(init_path)
    a["init"] = init_path
    a["target_w"], a["target_h"] = tw, th
    if mask is not None:
        mp = os.path.join(OUT, aid + "_mask.png"); mask.save(mp); a["mask"] = mp
    # special case: menu bg blanked pixels should stay blank in final? handled in generation prompt
    a["gen_w"], a["gen_h"] = gw, gh
    return a

for a in assets:
    build_one(a)
manifest = {"assets": assets}
json.dump(manifest, open(os.path.join(PROD, "manifest_all.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(manifest, open(os.path.join(PROD, "manifest_full.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("assets", len(assets))
cats = {}
for a in assets: cats[a["category"]] = cats.get(a["category"],0)+1
print(cats)
