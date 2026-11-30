# -*- coding: utf-8 -*-
"""CAB2 (лобовое) — что поймано, а что нет. Его слова: «нижнюю часть не поймал».

Показывает: текущая маска CAB2_fix.png (полигон, 13 944 px, 701–903 × 362–469),
ниже неё — где ещё есть синее стекло (карта по строкам) и где стоит рама/торпедо.

Пишет: _sam/fix/cab2_now_overlay.png (всё лобовое с зелёным),
zoom_cab2_low.png (низ x 690–915, y 425–545, x9, с сеткой и точками рамы).
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJ = "novella/sveta"
FR = os.path.join(PROJ, "_frames", "f03a_tram_salon_anime2_0.png")
OUT = os.path.join(PROJ, "_sam", "fix")
OUTM = os.path.join(PROJ, "_sam", "out")

m = np.asarray(Image.open(os.path.join(OUT, "CAB2_fix.png")).convert("L")) > 127
ys, xs = np.where(m)
print("текущая маска CAB2: %d px  x %d-%d  y %d-%d" % (m.sum(), xs.min(), xs.max(), ys.min(), ys.max()))

im = Image.open(FR).convert("RGB")
a = np.asarray(im).astype(np.int16)
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
bluish = ((b - g) >= 7) & (lum > 42)
warm = (r - b) >= 40

# --- профиль: маска и синева по строкам в полосе окна ---
print("\n y   | маска x-диапазон | синее стекло x-диапазон (вне маски)")
for y in range(355, 545):
    rm = np.where(m[y])[0]
    rb = np.where(bluish[y, 690:920])[0]
    rb = rb + 690
    rb2 = np.array([x for x in rb if not m[y, x]], dtype=int)
    s1 = ("%d-%d (%d)" % (rm.min(), rm.max(), len(rm))) if len(rm) else "-"
    if len(rb2) > 6:
        s2 = "%d-%d (%d px)" % (rb2.min(), rb2.max(), len(rb2))
    else:
        s2 = "%d px" % len(rb2)
    print("%4d | %-18s| %s" % (y, s1, s2))

# --- оверлей всего лобового ---
base = a.astype(np.float32)
ov = base.copy()
ov[m] = ov[m] * 0.68 + np.array([40, 230, 40], np.float32) * 0.32
o8 = Image.fromarray(ov.clip(0, 255).astype(np.uint8))
o8.save(os.path.join(OUT, "cab2_now_overlay.png"))
cr = o8.crop((680, 340, 930, 500))
cr = cr.resize((cr.width * 4, cr.height * 4), Image.NEAREST)
cr.save(os.path.join(OUT, "zoom_cab2_now.png"))
print("\nzoom_cab2_now", cr.size)

# --- сетка низа: x 690-915, y 425-545 ---
X0, X1, Y0, Y1, SC = 690, 915, 425, 545, 9
crop = im.crop((X0, Y0, X1, Y1))
w, h = crop.size
crop = crop.resize((w * SC, h * SC), Image.NEAREST)
# маску подсветить
green = Image.new("RGB", (w, h), (0, 255, 0))
gmask = Image.fromarray((m[Y0:Y1, X0:X1] * 160).astype(np.uint8))
crop = Image.composite(green.resize((w * SC, h * SC), Image.NEAREST), crop,
                       gmask.resize((w * SC, h * SC), Image.NEAREST))
PAD_L, PAD_T = 74, 36
canvas = Image.new("RGB", (PAD_L + w * SC, PAD_T + h * SC), (18, 18, 18))
canvas.paste(crop, (PAD_L, PAD_T))
dr = ImageDraw.Draw(canvas)
font = None
for pat in ("/usr/share/fonts/**/DejaVuSansMono.ttf", "/usr/share/fonts/**/DejaVuSans.ttf"):
    hits = glob.glob(pat, recursive=True)
    if hits:
        try:
            font = ImageFont.truetype(hits[0], 15)
            break
        except Exception:
            continue
if font is None:
    font = ImageFont.load_default()
for x in range(X0, X1 + 1):
    px = PAD_L + (x - X0) * SC
    if x % 20 == 0:
        dr.line([(px, PAD_T), (px, PAD_T + h * SC)], fill=(255, 230, 60), width=2)
        t = str(x)
        dr.text((px - dr.textlength(t, font=font) / 2, PAD_T - 20), t, fill=(255, 230, 60), font=font)
    elif x % 10 == 0:
        dr.line([(px, PAD_T), (px, PAD_T + h * SC)], fill=(105, 105, 105), width=1)
for y in range(Y0, Y1 + 1):
    py = PAD_T + (y - Y0) * SC
    if y % 20 == 0:
        dr.line([(PAD_L, py), (PAD_L + w * SC, py)], fill=(255, 230, 60), width=2)
        t = str(y)
        dr.text((PAD_L - dr.textlength(t, font=font) - 8, py - 8), t, fill=(255, 230, 60), font=font)
    elif y % 10 == 0:
        dr.line([(PAD_L, py), (PAD_L + w * SC, py)], fill=(105, 105, 105), width=1)
p = os.path.join(OUT, "zoom_cab2_low.png")
canvas.save(p)
print("zoom_cab2_low", canvas.size, "x %d-%d y %d-%d x%d" % (X0, X1, Y0, Y1, SC))
