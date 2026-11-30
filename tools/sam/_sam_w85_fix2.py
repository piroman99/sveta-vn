# -*- coding: utf-8 -*-
"""Малое окно №2 (W85) — правка Ивана 2026-12-01 (третья).

Его слова: «извини неправильно выразился, верх был правильный у #2, а вот треугольник
между лицом и рамкой ты потерял. Он синего цвета».

Что было не так: я строил маску прямоугольником x1166-1193 с РОВНЫМ низом (418-424
по колонкам) — и срезал нижний клин стекла между головой пассажира и рамой:
y415 -> x1192, y417 -> x1188, y419 -> x1181, y421 -> x1174, y423 -> x1168.
Верх 350 тоже был мой (правильный — 357, со скосом к левому верхнему углу).

Правильная форма — сырая маска SAM этого окна: одна компонента 1 707 px,
x 1165-1193, y 357-424, верх со скосом (y357 x1185-1187 -> y363 x1166-1193),
низ клином по силуэту головы. Паразитов в ней нет (в отличие от лобового).

Выход: _sam/fix/W85_fix.png (новая), W85_fix_rect_old.png (прежняя, для сверки),
overlay_w85fix.png, zoom_w85_top.png, zoom_w85_ctx.png.
"""
import os

import numpy as np
from PIL import Image, ImageDraw

PROJ = "novella/sveta"
FR = os.path.join(PROJ, "_frames", "f03a_tram_salon_anime2_0.png")
OUT = os.path.join(PROJ, "_sam", "fix")
os.makedirs(OUT, exist_ok=True)

# --- сырая SAM-маска окна, крупнейшая компонента ---
raw = np.asarray(Image.open(os.path.join(PROJ, "_sam", "out", "W85.png")).convert("L")) > 127
H, W = raw.shape
lab = np.zeros(raw.shape, np.int32)
n = 0
for yy in range(H):
    for xx in range(W):
        if raw[yy, xx] and lab[yy, xx] == 0:
            n += 1
            st = [(yy, xx)]
            lab[yy, xx] = n
            while st:
                cy, cx = st.pop()
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < H and 0 <= nx < W and raw[ny, nx] and lab[ny, nx] == 0:
                        lab[ny, nx] = n
                        st.append((ny, nx))
big = max(range(1, n + 1), key=lambda i: int((lab == i).sum()))
m = lab == big
ys, xs = np.where(m)
print("W85 новая: %d px  bbox x %d-%d  y %d-%d  компонент: %d" % (
    m.sum(), xs.min(), xs.max(), ys.min(), ys.max(), n))

# --- прежняя (прямоугольная) — в бэкап для сверки ---
old_p = os.path.join(OUT, "W85_fix.png")
if os.path.exists(old_p):
    old = np.asarray(Image.open(old_p).convert("L")) > 127
    Image.fromarray((old * 255).astype(np.uint8)).save(os.path.join(OUT, "W85_fix_rect_old.png"))
    lost = old & ~m
    gain = m & ~old
    print("было %d px, из них лишних (голова/рама) %d, потеряно стекла %d" % (
        old.sum(), lost.sum(), gain.sum()))
    for y in (414, 415, 416, 417, 418, 419, 420, 421, 422, 423):
        rl = np.where(lost[y])[0]
        rg = np.where(gain[y])[0]
        print("  y=%3d  лишние: %-16s  возвращено стекла: %s" % (
            y,
            ("%d-%d" % (rl.min(), rl.max())) if len(rl) else "-",
            ("%d-%d" % (rg.min(), rg.max())) if len(rg) else "-"))

Image.fromarray((m * 255).astype(np.uint8)).save(old_p)

im = Image.open(FR).convert("RGB")
base = np.asarray(im).astype(np.float32)
ov = base.copy()
ov[m] = ov[m] * 0.70 + np.array([30, 230, 30], np.float32) * 0.30
o8 = Image.fromarray(ov.clip(0, 255).astype(np.uint8))
o8.save(os.path.join(OUT, "overlay_w85fix.png"))

for name, box, sc in (("zoom_w85_top", (1150, 338, 1210, 450), 7),
                      ("zoom_w85_ctx", (1110, 330, 1240, 540), 4)):
    cr = o8.crop(box)
    cr = cr.resize((cr.width * sc, cr.height * sc), Image.NEAREST)
    cr.save(os.path.join(OUT, name + ".png"))
    print(name, cr.size)

print("\nпрофиль низа (последняя строка по колонкам):")
for x in range(1165, 1194):
    r = np.where(m[:, x])[0]
    print("  x=%d -> %s" % (x, r.max() if len(r) else "-"))
