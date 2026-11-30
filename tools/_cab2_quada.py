# -*- coding: utf-8 -*-
"""CAB2: картинка для разбора его замечаний.

Кроп x 690-930, y 350-515, x6, NEAREST, сетка каждые 10/20 px.
Зелёное = текущая маска CAB2_fix. Отмечено:
  - его многоугольник низа стойки 842:479 830:495 893:495 890:479 (жёлтый контур)
  - точка 862:374 (верх дворника) и 870:398 (мой срез) — красные кресты.
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJ = ''
FR = os.path.join(PROJ, '_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join(PROJ, '_sam', 'fix')
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127

X0, X1, Y0, Y1, SC = 690, 930, 350, 515, 6
im = Image.open(FR).convert('RGB')
w, h = X1 - X0, Y1 - Y0
crop = im.crop((X0, Y0, X1, Y1)).resize((w * SC, h * SC), Image.NEAREST)
green = Image.new('RGB', (w, h), (0, 255, 60))
gm = Image.fromarray((m[Y0:Y1, X0:X1] * 140).astype(np.uint8))
crop = Image.composite(green.resize((w * SC, h * SC), Image.NEAREST), crop,
                       gm.resize((w * SC, h * SC), Image.NEAREST))

PAD_L, PAD_T = 78, 36
canvas = Image.new('RGB', (PAD_L + w * SC, PAD_T + h * SC), (16, 16, 16))
canvas.paste(crop, (PAD_L, PAD_T))
dr = ImageDraw.Draw(canvas)
font = None
for pat in ('/usr/share/fonts/**/DejaVuSansMono.ttf',
            '/usr/share/fonts/**/DejaVuSans.ttf'):
    hits = glob.glob(pat, recursive=True)
    if hits:
        try:
            font = ImageFont.truetype(hits[0], 16)
            break
        except Exception:
            continue
if font is None:
    font = ImageFont.load_default()


def px(x, y):
    return PAD_L + (x - X0) * SC, PAD_T + (y - Y0) * SC


for x in range(X0, X1 + 1):
    ox, _ = px(x, Y0)
    if x % 20 == 0:
        dr.line([(ox, PAD_T), (ox, PAD_T + h * SC)], fill=(255, 225, 60), width=2)
        t = str(x)
        dr.text((ox - dr.textlength(t, font=font) / 2, PAD_T - 22), t,
                fill=(255, 225, 60), font=font)
    elif x % 10 == 0:
        dr.line([(ox, PAD_T), (ox, PAD_T + h * SC)], fill=(95, 95, 95), width=1)
for y in range(Y0, Y1 + 1):
    _, oy = px(X0, y)
    if y % 20 == 0:
        dr.line([(PAD_L, oy), (PAD_L + w * SC, oy)], fill=(255, 225, 60), width=2)
        t = str(y)
        dr.text((PAD_L - dr.textlength(t, font=font) - 8, oy - 8), t,
                fill=(255, 225, 60), font=font)
    elif y % 10 == 0:
        dr.line([(PAD_L, oy), (PAD_L + w * SC, oy)], fill=(95, 95, 95), width=1)

# его многоугольник
QUAD = [(842, 479), (830, 495), (893, 495), (890, 479)]
dr.polygon([px(x, y) for x, y in QUAD], outline=(255, 60, 60), width=2)
for x, y in QUAD:
    cx, cy = px(x, y)
    dr.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 60, 60))
# его две точки
for (x, y), col, lab in (((862, 374), (80, 200, 255), '862:374'),
                         ((870, 398), (255, 120, 255), '870:398')):
    cx, cy = px(x, y)
    dr.line([(cx - 8, cy), (cx + 8, cy)], fill=col, width=2)
    dr.line([(cx, cy - 8), (cx, cy + 8)], fill=col, width=2)
    dr.text((cx + 9, cy - 18), lab, fill=col, font=font)

p = os.path.join(OUT, 'cab2_quada.png')
canvas.save(p)
print(p, canvas.size, 'x %d-%d y %d-%d x%d' % (X0, X1, Y0, Y1, SC))
