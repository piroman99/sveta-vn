# -*- coding: utf-8 -*-
"""Полигоны панелей из cont.json + маска по строкам."""
import json
import sys

import numpy as np
from PIL import Image

d = json.load(open("novella/sveta/_sam/out/cont.json"))
for name, p in d["panels"].items():
    print("%-5s score=%.3f area=%d bbox=%s nvert=%s" % (
        name, p["pick_score"], p["area"], p["bbox"], p.get("nvert")))
    if "poly" in p:
        print("   poly:", " ".join("%d,%d" % (x, y) for x, y in p["poly"]))

for name in ("CAB2", "W84", "W85"):
    try:
        m = np.array(Image.open("novella/sveta/_sam/out/%s.png" % name)) > 0
    except FileNotFoundError:
        print(name, "нет маски")
        continue
    ys, xs = np.where(m)
    print("\n== %s rows %d..%d" % (name, ys.min(), ys.max()))
    for y in range(ys.min(), ys.max() + 1, 1):
        r = np.where(m[y])[0]
        if len(r) == 0:
            continue
        if y % 5 == 0 or y < ys.min() + 6 or y > ys.max() - 6:
            print("  y=%3d  x=%4d..%4d  w=%4d" % (y, r.min(), r.max(), r.max() - r.min() + 1))
