# -*- coding: utf-8 -*-
"""Руль: маска (зелёное) + яркое вне маски (синим) — ищем «две дыры».

Пишет _sam/fix/w_wheel.png (x 765-875, y 432-476, x16, сетка 5/10).
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
im = Image.open(FR).convert('RGB')
a = np.asarray(im).astype(np.int16)
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127

X0, X1, Y0, Y1, SC = 765, 878, 430, 476, 16
arr = np.asarray(im).astype(np.float32)
g = np.array([0, 235, 0], np.float32)
bl = np.array([70, 130, 255], np.float32)
arr[m] = arr[m] * 0.55 + g * 0.45
hole = (lum > 85) & ~m
arr[hole] = arr[hole] * 0.25 + bl * 0.75
crop = Image.fromarray(arr.clip(0, 255).astype(np.uint8)[Y0:Y1, X0:X1])
w, h = crop.size
crop = crop.resize((w * SC, h * SC), Image.NEAREST)
PAD_L, PAD_T = 80, 36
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
    elif x % 5 == 0:
        dr.line([(ox, PAD_T), (ox, PAD_T + h * SC)], fill=(70, 70, 70), width=1)
for y in range(Y0, Y1 + 1):
    oy = PAD_T + (y - Y0) * SC
    if y % 10 == 0:
        dr.line([(PAD_L, oy), (PAD_L + w * SC, oy)], fill=(240, 210, 60), width=1)
        t = str(y)
        dr.text((PAD_L - dr.textlength(t, font=font) - 6, oy - 7), t, fill=(240, 210, 60), font=font)
    elif y % 5 == 0:
        dr.line([(PAD_L, oy), (PAD_L + w * SC, oy)], fill=(70, 70, 70), width=1)
p = os.path.join(OUT, 'w_wheel.png')
canvas.save(p)
print(p, canvas.size)
