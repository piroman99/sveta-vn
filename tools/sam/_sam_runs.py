# -*- coding: utf-8 -*-
"""Связные интервалы по строкам в масках SAM (кто отдельный компонент)."""
import numpy as np
from PIL import Image


def runs(row):
    out = []
    x = 0
    n = len(row)
    while x < n:
        if row[x]:
            x0 = x
            while x < n and row[x]:
                x += 1
            out.append((x0, x - 1))
        else:
            x += 1
    return out


for name in ("CAB2", "W85", "W84"):
    m = np.array(Image.open("novella/sveta/_sam/out/%s.png" % name)) > 0
    ys = np.where(m.any(axis=1))[0]
    print("== %s  строки %d..%d" % (name, ys.min(), ys.max()))
    for y in list(range(ys.min(), ys.min() + 3)) + [430, 436, 440, 442, 444, 446, 450, 456, 460, 464, 466, 468, 470, 478, 482, 490, 494] + list(range(max(ys.min(), ys.max() - 3), ys.max() + 1)):
        if y > ys.max() or y < ys.min():
            continue
        r = runs(m[y])
        if r:
            print("  y=%3d  %s" % (y, " ".join("%d-%d(%d)" % (a, b, b - a + 1) for a, b in r)))
