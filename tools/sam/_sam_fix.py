# -*- coding: utf-8 -*-
"""Точечная правка масок: лобовое (срезать «соплю» слева 445-460) и малое №2 (продлить до 520).

Пишет novella/sveta/_sam/fix/: CAB2_fix.png, W85_fix.png, overlay_fix.png и зум-кропы.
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


def poly_mask(poly):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in poly], fill=255)
    return np.array(m) > 0


def ascii_rows(m, ys, x0, x1):
    for y in ys:
        r = np.where(m[y])[0]
        if len(r):
            print("  y=%3d  x=%4d..%4d  w=%4d" % (y, r.min(), r.max(), r.max() - r.min() + 1))
        else:
            print("  y=%3d  -- пусто" % y)


# ---------- CAB2: срезать левый выступ y 441..469, x < 702 ----------
poly = [list(p) for p in d["panels"]["CAB2"]["poly"]]
print("CAB2 было:", " ".join("%d,%d" % tuple(p) for p in poly))
new_poly = []
for x, y in poly:
    if 441 <= y <= 469 and x < 702:
        x = 702
    new_poly.append([x, y])
m_cab = poly_mask(new_poly)
cut = 0
raw = np.array(Image.open(os.path.join(PROJ, "_sam", "out", "CAB2.png"))) > 0
cut = int(raw[441:470, :702].sum())
# нижний отдельный пузырь (y>=470 вне основного контура) не должен попасть
print("CAB2 удалено пикселов в полосе y441..469 x<702:", cut)
print("CAB2 после:", " ".join("%d,%d" % tuple(p) for p in new_poly))
ascii_rows(m_cab, [430, 438, 440, 441, 444, 445, 450, 455, 460, 465, 468, 470, 480, 494], 0, W)

# ---------- W85: продлить просвет до y=520 ----------
poly5 = [list(p) for p in d["panels"]["W85"]["poly"]]
print("\nW85 было:", " ".join("%d,%d" % tuple(p) for p in poly5))
m5 = poly_mask(poly5)
# нижняя часть: прямоугольник по раме 1166..1193, от 415 до 520
ext = np.zeros((H, W), bool)
ext[415:521, 1166:1194] = True
m5_new = m5 | ext
print("W85 добавлено пикселов:", int(ext.sum() - (ext & m5).sum()))
ascii_rows(m5_new, [357, 370, 400, 415, 420, 424, 430, 460, 500, 515, 519, 520, 521], 0, W)

Image.fromarray((m_cab * 255).astype(np.uint8)).save(os.path.join(OUT, "CAB2_fix.png"))
Image.fromarray((m5_new * 255).astype(np.uint8)).save(os.path.join(OUT, "W85_fix.png"))

# ---------- картинки для вердикта ----------
base = np.array(im).astype(np.float32)
ov = base.copy()
green = np.array([40, 220, 40], np.float32)
sel = m_cab | m5_new
ov[sel] = ov[sel] * 0.55 + green * 0.45
Image.fromarray(ov.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, "overlay_fix.png"))

for name, box, sc in (("zoom_cab", (660, 405, 790, 500), 6),
                      ("zoom_w85", (1130, 340, 1215, 540), 5)):
    cr = ov[int(box[1]):int(box[3]), int(box[0]):int(box[2])]
    img = Image.fromarray(cr.clip(0, 255).astype(np.uint8))
    img = img.resize((img.width * sc, img.height * sc), Image.NEAREST)
    img.save(os.path.join(OUT, name + ".png"))
    print(name, img.size)

for n, m in (("CAB2_fix", m_cab), ("W85_fix", m5_new)):
    ys, xs = np.where(m)
    print("%s область=%d bbox=%s" % (n, int(m.sum()), [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
