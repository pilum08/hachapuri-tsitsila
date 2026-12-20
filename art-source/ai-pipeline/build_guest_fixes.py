# -*- coding: utf-8 -*-
import os, json
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PROD = os.path.join(ROOT, ".tools", "prod")
OUT = os.path.join(PROD, "out")
man = json.load(open(os.path.join(PROD,"manifest_all.json"), encoding="utf-8"))
by_id = {a["id"]: a for a in man["assets"]}
fixes = {
 "gia": ("happy", ["neutral","angry"], 0.42),
 "tamara": ("neutral", ["happy","angry"], 0.42),
 "luka": ("neutral", ["happy","angry"], 0.42),
 "nino": ("neutral", ["happy","angry"], 0.42),
 "manana": ("happy", ["neutral","angry"], 0.42),
}
entries=[]
for g,(base,moods,strength) in fixes.items():
    base_raw = os.path.join(OUT, f"guests__{g}_{base}.png")
    if not os.path.exists(base_raw):
        print("missing base", g, base_raw); continue
    for m in moods:
        src = by_id[f"guests/{g}_{m}"]
        init_path = os.path.join(PROD, "inits", f"fix__guests__{g}_{m}.png")
        Image.open(base_raw).convert("RGB").save(init_path)
        e = dict(src)
        e["id"] = f"fix/guests/{g}_{m}"
        e["init"] = init_path
        e["seed"] = int(src["seed"]) + 1000
        e["strength"] = strength
        entries.append(e)
json.dump({"assets": entries}, open(os.path.join(PROD,"manifest_guest_fixes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for e in entries:
    print(e["id"], "->", e["seed"], e["strength"])
