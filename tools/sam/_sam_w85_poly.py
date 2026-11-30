# -*- coding: utf-8 -*-
"""Полигон SAM для W85 из cont.json: где он проходит и что я отрезал прямоугольником."""
import json
import os

import numpy as np
from PIL import Image, ImageDraw

PROJ = "novella/sveta"
d = json.load(open(os.path.join(PROJ, "_sam", "out", "cont.json")))
for name, p in d["panels"].items():
    print(name, "score=%.2f" % p.get("score", -1), "bbox=", p.get("bbox"), "n_poly=", len(p["poly"]))
print()
w = d["panels"].get("W85")
if w is None:
    print("нет W85 в cont.json; есть:", list(d["panels"]))
else:
    for pt in w["poly"]:
        print("  ", tuple(int(round(v)) for v in pt))
