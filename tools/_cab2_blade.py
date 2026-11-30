# -*- coding: utf-8 -*-
"""CAB2 v4 — срез дворника строго по компоненте лезвия (не по всей тёмной области).

Точка семени: 862:374 (его слова). Окно поиска y 360-452 / x 848-905.
Проверяет, не затекает ли компонента в раму справа.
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
H, W = a.shape[:2]
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127

X0, X1, Y0, Y1 = 848, 906, 360, 453
for TH in (72, 78, 84, 90):
    dark = (lum < TH)
    sub = np.zeros_like(dark)
    sub[Y0:Y1, X0:X1] = True
    dark = dark & sub
    lab = np.zeros(dark.shape, np.int32)
    seed_lab = 0
    n = 0
    for yy in range(Y0, Y1):
        for xx in range(X0, X1):
            if dark[yy, xx] and lab[yy, xx] == 0:
                n += 1
                st = [(yy, xx)]
                lab[yy, xx] = n
                while st:
                    cy, cx = st.pop()
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if Y0 <= ny < Y1 and X0 <= nx < X1 and dark[ny, nx] and lab[ny, nx] == 0:
                                lab[ny, nx] = n
                                st.append((ny, nx))
    # компонента под точкой 862:374 (если там тёмное) или ближайшая к ней
    cand = lab[374, 862]
    if cand == 0:
        # ищем ближайший тёмный пиксель в строке 374
        rr = np.where(dark[374, X0:X1])[0]
        if len(rr):
            cand = lab[374, rr.min() + X0]
    sizes = sorted(((int((lab == i).sum()), i) for i in range(1, n + 1)), reverse=True)
    top = sizes[0][1] if sizes else 0
    s_cand = int((lab == cand).sum()) if cand else 0
    ys, xs = np.where(lab == cand) if cand else ([], [])
    print('TH<%d: компонент %d; под точкой = #%d (%d px), крупнейшая = #%d (%d px)%s' % (
        TH, n, cand, s_cand, top, sizes[0][0] if sizes else 0,
        '' if cand == top else '  <-- под точкой НЕ крупнейшая'))
    if cand:
        print('   bbox x %d-%d  y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
        for y in (370, 374, 380, 390, 400, 410, 420, 430, 440, 450):
            rr = np.where(lab[y] == cand)[0]
            print('   y=%d  %s' % (y, '%d-%d' % (rr.min(), rr.max()) if len(rr) else '-'))
