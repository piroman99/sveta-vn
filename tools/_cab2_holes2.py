# -*- coding: utf-8 -*-
"""«Две дыры в руле»: тёмное (материал руля) ВНУТРИ маски — это и есть дыры.

Считает для базы CAB2_fix и для v4, кластеры >=5 px, область x 730-885 y 424-500.
"""
import os

import numpy as np
from PIL import Image

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
OUTM = os.path.join('_sam', 'out')
a = np.asarray(Image.open(FR).convert('RGB')).astype(np.int16)
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]

X0, X1, Y0, Y1 = 730, 886, 424, 501

for name, path in (('fix (база)', os.path.join(OUT, 'CAB2_fix.png')),
                   ('v4', os.path.join(OUTM, 'CAB2_v4.png'))):
    m = np.asarray(Image.open(path).convert('L')) > 127
    for TH in (70, 85):
        bad = m & (lum < TH)
        sub = np.zeros_like(bad)
        sub[Y0:Y1, X0:X1] = True
        bad = bad & sub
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
        sizes = sorted(((int((lab == i).sum()), i) for i in range(1, n + 1)), reverse=True)
        big = [(s, i) for s, i in sizes if s >= 5]
        print('%s  порог lum<%d : всего %d px, кластеров >=5 px: %d' % (name, TH, int(bad.sum()), len(big)))
        for s, i in big[:10]:
            ys, xs = np.where(lab == i)
            print('    %4d px  x %d-%d  y %d-%d  ср.lum %.0f' % (
                s, xs.min(), xs.max(), ys.min(), ys.max(), lum[lab == i].mean()))
    print()
