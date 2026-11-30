# -*- coding: utf-8 -*-
"""Просветы стекла внутри руля: компоненты (lum>70, вне маски) в x 782-862 / y 442-470.

Печатает построчные полосы каждой компоненты — из них и соберём острова.
"""
import os

import numpy as np
from PIL import Image

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
a = np.asarray(Image.open(FR).convert('RGB')).astype(np.int16)
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127

X0, X1, Y0, Y1 = 782, 864, 442, 470
for TH in (70, 78, 85):
    bright = (lum > TH) & ~m
    sub = np.zeros_like(bright)
    sub[Y0:Y1, X0:X1] = True
    bright = bright & sub
    lab = np.zeros(bright.shape, np.int32)
    n = 0
    for yy in range(Y0, Y1):
        for xx in range(X0, X1):
            if bright[yy, xx] and lab[yy, xx] == 0:
                n += 1
                st = [(yy, xx)]
                lab[yy, xx] = n
                while st:
                    cy, cx = st.pop()
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if Y0 <= ny < Y1 and X0 <= nx < X1 and bright[ny, nx] and lab[ny, nx] == 0:
                                lab[ny, nx] = n
                                st.append((ny, nx))
    sizes = sorted(((int((lab == i).sum()), i) for i in range(1, n + 1)), reverse=True)
    print('=== порог lum>%d : компонент %d ===' % (TH, n))
    for s, i in sizes[:6]:
        ys, xs = np.where(lab == i)
        if s < 8:
            continue
        print('  %4d px  x %d-%d  y %d-%d' % (s, xs.min(), xs.max(), ys.min(), ys.max()))
        for y in range(ys.min(), ys.max() + 1):
            rr = np.where(lab[y] == i)[0]
            if len(rr):
                print('      y=%d  %d-%d' % (y, rr.min(), rr.max()))
    print()
