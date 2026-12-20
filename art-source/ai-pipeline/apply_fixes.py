# -*- coding: utf-8 -*-
"""Copies consistency-fixed outputs (fix__*.png) over the base outputs they replace."""
import os, shutil, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, ".tools", "prod", "out")
n = 0
for p in glob.glob(os.path.join(OUT, "fix__*.png")):
    dst = os.path.join(OUT, os.path.basename(p).replace("fix__", "", 1))
    shutil.copyfile(p, dst)
    n += 1
    print("applied", os.path.basename(dst))
print("total", n)
