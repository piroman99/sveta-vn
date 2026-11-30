# -*- coding: utf-8 -*-
"""Руль: где маска стоит на ТЁМНОМ (т.е. на самом руле) — это и есть «дыры в руле».

Считает кластеры тёмных пикселей, попавших в маску, в области руля x 730-895 y 425-480.
Печатает bbox каждого кластера и пишет кроп с красным по этим пикселям.
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
im = Image.open(FR).convert('RGB')
a = np.asarray(im).astype(np.int16)
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127

X0, X1, Y0, Y1 = 730, 900, 425, 482
dark = lum < 72
bad = m & dark
sub = np.zeros_like(bad)
sub[Y0:Y1, X0:X1] = True
bad = bad & sub
print('тёмных пикселей внутри маски в области руля:', int(bad.sum()))

# кластеры
lab = np.zeros(bad.shape, np.int32)
n = 0
for yy in range(Y0, Y1):
    for xx in range(X0, X1):
        if bad[yy, xx] and lab[yy, xx] == 0:
            n += 1
            st = [(yy, xx)]
            lab[yy, xx] = n
            while st:
                cy, cx = st.pop()
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if Y0 <= ny < Y1 and X0 <= nx < X1 and bad[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = n
                            st.append((ny, nx))
sizes = [(int((lab == i).sum()), i) for i in range(1, n + 1)]
sizes.sort(reverse=True)
print('кластеров:', n)
for s, i in sizes[:12]:
    ys, xs = np.where(lab == i)
    print('  %4d px  x %d-%d  y %d-%d' % (s, xs.min(), xs.max(), ys.min(), ys.max()))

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

SC = 10
arr = np.asarray(im).astype(np.uint8).copy()
arr[bad] = (255, 0, 0)
crop = Image.fromarray(arr[Y0:Y1, X0:X1])
w, h = crop.size
crop = crop.resize((w * SC, h * SC), Image.NEAREST)
PAD_L, PAD_T = 78, 36
canvas = Image.new('RGB', (PAD_L + w * SC, PAD_T + h * SC), (16, 16, 16))
canvas.paste(crop, (PAD_L, PAD_T))
dr = ImageDraw.Draw(canvas)
for x in range(X0, X1 + 1):
    ox = PAD_L + (x - X0) * SC
    if x % 10 == 0:
        dr.line([(ox, PAD_T), (ox, PAD_T + h * SC)], fill=(255, 225, 60), width=1)
        t = str(x)
        dr.text((ox - dr.textlength(t, font=font) / 2, PAD_T - 22), t,
                fill=(255, 225, 60), font=font)
for y in range(Y0, Y1 + 1):
    oy = PAD_T + (y - Y0) * SC
    if y % 10 == 0:
        dr.line([(PAD_L, oy), (PAD_L + w * SC, oy)], fill=(255, 225, 60), width=1)
        t = str(y)
        dr.text((PAD_L - dr.textlength(t, font=font) - 8, oy - 8), t,
                fill=(255, 225, 60), font=font)
p = os.path.join(OUT, 'q_wheel_bad.png')
canvas.save(p)
print(p, canvas.size)
