# -*- coding: utf-8 -*-
"""Верхняя кромка головы пассажира внутри малого окна №2, по колонкам."""
import numpy as np
from PIL import Image

im = np.array(Image.open("novella/sveta/_frames/f03a_tram_salon_anime2_0.png").convert("RGB")).astype(np.int16)


def LD(x, y):
    r, g, b = im[y, x]
    return 0.299 * r + 0.587 * g + 0.114 * b, int(r - b)


def head_row(x, y_from=395, y_to=520):
    """первая строка, где начинается голова: тёплое ИЛИ тёмное, устойчиво 3 строки."""
    for y in range(y_from, y_to - 2):
        ok = True
        for k in range(3):
            v, d = LD(x, y + k)
            if not (d >= 40 or v <= 62):
                ok = False
                break
        if ok:
            return y
    return y_to


print(" x    row  (lum/R-B в этой и предыдущей строке)")
rows = {}
for x in range(1160, 1200):
    r = head_row(x)
    rows[x] = r
    v0, d0 = LD(x, r)
    v1, d1 = LD(x, r - 1)
    print("%4d  %4d   y=%d lum=%3d R-B=%+4d | y=%d lum=%3d R-B=%+4d" % (x, r, r, v0, d0, r - 1, v1, d1))

print("\nвнутри окна 1166..1193:", [rows[x] for x in range(1166, 1194)])
