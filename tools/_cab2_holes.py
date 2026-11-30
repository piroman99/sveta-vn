# -*- coding: utf-8 -*-
"""«Две дыры в руле»: яркие (стекло за спицами) пятна внутри обода руля.

Область руля: x 735-875, y 446-472. Ищем вне текущей маски пиксели с lum > 85
и печатаем компоненты — это просветы стекла между спицами.
"""
import os

import numpy as np
from PIL import Image

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
a = np.asarray(Image.open(FR).convert('RGB')).astype(np.int16)
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127

X0, X1, Y0, Y1 = 735, 880, 444, 472
bright = (lum > 85) & ~m
sub = np.zeros_like(bright)
sub[Y0:Y1, X0:X1] = True
bright = bright & sub
print('ярких вне маски в области руля:', int(bright.sum()))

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
print('компонент:', n)
for s, i in sizes[:12]:
    ys, xs = np.where(lab == i)
    print('  %4d px  x %d-%d  y %d-%d  средний lum %.0f' % (
        s, xs.min(), xs.max(), ys.min(), ys.max(), lum[lab == i].mean()))
    # профиль по строкам
    for y in range(ys.min(), ys.max() + 1):
        rr = np.where(lab[y] == i)[0]
        if len(rr):
            print('       y=%d  x %d-%d' % (y, rr.min(), rr.max()))
