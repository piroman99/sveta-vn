# -*- coding: utf-8 -*-
"""Правый край лобового: белая стойка и контур маски (красный) — v4.

Кроп x 872-940 / y 355-505, x14. Слева — контур новой маски.
Плюс построчный текст: где начинается светлая стойка (lum>150) и где кончается маска.
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
OUTM = os.path.join('_sam', 'out')
im = Image.open(FR).convert('RGB')
a = np.asarray(im).astype(np.int16)
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
m = np.asarray(Image.open(os.path.join(OUTM, 'CAB2_v4.png')).convert('L')) > 127

p = np.zeros_like(m)
p[1:, :] |= m[:-1, :]
p[:-1, :] |= m[1:, :]
p[:, 1:] |= m[:, :-1]
p[:, :-1] |= m[:, 1:]
edge = p & ~m

print(' y  | маска x-max | светлое (lum>150) в x 880-930 | тёмное (lum<90)')
for y in range(360, 500, 5):
    rm = np.where(m[y])[0]
    br = np.where(lum[y, 880:931] > 150)[0] + 880
    dk = np.where(lum[y, 880:931] < 90)[0] + 880
    print('%4d | %-4s | %-28s | %s' % (
        y,
        rm.max() if len(rm) else '-',
        ('%d-%d' % (br.min(), br.max()) if len(br) else '-'),
        ('%d-%d' % (dk.min(), dk.max()) if len(dk) else '-')))

X0, X1, Y0, Y1, SC = 872, 940, 355, 505, 14
arr = np.asarray(im).astype(np.uint8).copy()
arr[edge] = (255, 0, 0)
crop = Image.fromarray(arr[Y0:Y1, X0:X1])
w, h = crop.size
crop = crop.resize((w * SC, h * SC), Image.NEAREST)
PAD_L, PAD_T = 78, 34
canvas = Image.new('RGB', (PAD_L + w * SC, PAD_T + h * SC), (14, 14, 14))
canvas.paste(crop, (PAD_L, PAD_T))
dr = ImageDraw.Draw(canvas)
font = None
for pat in ('/usr/share/fonts/**/DejaVuSansMono.ttf',
            '/usr/share/fonts/**/DejaVuSans.ttf'):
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
    ox = PAD_L + (x - X0) * SC
    if x % 10 == 0:
        dr.line([(ox, PAD_T), (ox, PAD_T + h * SC)], fill=(240, 210, 60), width=1)
        t = str(x)
        dr.text((ox - dr.textlength(t, font=font) / 2, PAD_T - 20), t, fill=(240, 210, 60), font=font)
for y in range(Y0, Y1 + 1):
    oy = PAD_T + (y - Y0) * SC
    if y % 20 == 0:
        dr.line([(PAD_L, oy), (PAD_L + w * SC, oy)], fill=(240, 210, 60), width=1)
        t = str(y)
        dr.text((PAD_L - dr.textlength(t, font=font) - 6, oy - 7), t, fill=(240, 210, 60), font=font)
pp = os.path.join(OUT, 'v4_right_col.png')
canvas.save(pp)
print(pp, canvas.size)
