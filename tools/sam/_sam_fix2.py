# -*- coding: utf-8 -*-
"""Финальные маски двух окон: лобовое (без «сопли») и малое №2 (до 520).

Маска строится ИЗ ПОЛИГОНА cont.json — отдельные пузыри SAM (сопля y444-466 x698-704,
нижний блик y480-494) в полигон не входят, поэтому отваливаются сами.
Малое №2 достраивается прямоугольником по раме до y=520.

Выход: novella/sveta/_sam/fix/{CAB2_fix,W85_fix,overlay_fix,zoom_cab,zoom_w85}.png
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw

PROJ = "novella/sveta"
FR = os.path.join(PROJ, "_frames", "f03a_tram_salon_anime2_0.png")
OUT = os.path.join(PROJ, "_sam", "fix")
os.makedirs(OUT, exist_ok=True)

d = json.load(open(os.path.join(PROJ, "_sam", "out", "cont.json")))
im = Image.open(FR).convert("RGB")
W, H = im.size


def fill(poly):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in poly], fill=255)
    return np.array(m) > 0


def runs(row):
    out, x, n = [], 0, len(row)
    while x < n:
        if row[x]:
            x0 = x
            while x < n and row[x]:
                x += 1
            out.append("%d-%d" % (x0, x - 1))
        else:
            x += 1
    return " ".join(out)


cab = fill(d["panels"]["CAB2"]["poly"])

poly5 = [list(p) for p in d["panels"]["W85"]["poly"]]
w85 = fill(poly5)
ext = np.zeros((H, W), bool)
ext[410:521, 1166:1194] = True
w85e = w85 | ext

print("CAB2  пикс=%d bbox=%s" % (cab.sum(), [int(np.where(cab)[1].min()), int(np.where(cab)[0].min()),
                                              int(np.where(cab)[1].max()), int(np.where(cab)[0].max())]))
for y in (362, 400, 430, 440, 445, 450, 455, 460, 465, 468, 469):
    print("  CAB2 y=%3d  %s" % (y, runs(cab[y])))
print("W85   пикс=%d  добавлено=%d" % (w85e.sum(), int((w85e & ~w85).sum())))
for y in (357, 370, 400, 424, 430, 460, 490, 510, 519, 520, 521):
    print("  W85  y=%3d  %s" % (y, runs(w85e[y])))

Image.fromarray((cab * 255).astype(np.uint8)).save(os.path.join(OUT, "CAB2_fix.png"))
Image.fromarray((w85e * 255).astype(np.uint8)).save(os.path.join(OUT, "W85_fix.png"))

base = np.array(im).astype(np.float32)
ov = base.copy()
sel = cab | w85e
ov[sel] = ov[sel] * 0.72 + np.array([30, 230, 30], np.float32) * 0.28
edge = np.zeros((H, W), bool)
edge[1:] |= sel[1:] != sel[:-1]
edge[:, 1:] |= sel[:, 1:] != sel[:, :-1]
ov[edge] = np.array([0, 255, 0], np.float32)
o8 = Image.fromarray(ov.clip(0, 255).astype(np.uint8))
o8.save(os.path.join(OUT, "overlay_fix.png"))

for name, box, sc in (("zoom_cab", (665, 400, 795, 490), 6), ("zoom_w85", (1135, 335, 1210, 535), 5)):
    cr = o8.crop(box)
    cr = cr.resize((cr.width * sc, cr.height * sc), Image.NEAREST)
    cr.save(os.path.join(OUT, name + ".png"))
    print(name, cr.size)
