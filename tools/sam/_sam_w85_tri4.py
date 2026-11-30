# -*- coding: utf-8 -*-
"""Уточнённая карта: «синева» как b-g (стекло холодное, салон тёплый)."""
import os

import numpy as np
from PIL import Image

FR = os.path.join("novella", "sveta", "_frames", "f03a_tram_salon_anime2_0.png")
a = np.asarray(Image.open(FR).convert("RGB")).astype(np.int16)

X0, X1 = 1140, 1210

def cls(r, g, b):
    lum = (r + g + b) / 3.0
    if b - g >= 10 and lum > 45:
        return "B"
    if r - b >= 40:
        return "S"
    if lum <= 62:
        return "K"
    if lum >= 200:
        return "W"
    return "."

print("      " + "".join(str((x // 100) % 10) for x in range(X0, X1 + 1)))
print("      " + "".join(str((x // 10) % 10) for x in range(X0, X1 + 1)))
print("      " + "".join(str(x % 10) for x in range(X0, X1 + 1)))
for y in range(345, 460):
    print("%4d  %s" % (y, "".join(cls(*a[y, x]) for x in range(X0, X1 + 1))))
