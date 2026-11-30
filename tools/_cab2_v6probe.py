# -*- coding: utf-8 -*-
"""CAB2 v6 — дворник строго по лезвию (окно x 850-889 / y 360-467, чтобы не слиплось с рамой).

Проверяет компоненту: bbox, постр. экстенты, и что она не уходит в правую раму (>890).
"""
import os

import numpy as np
from PIL import Image

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
a = np.asarray(Image.open(FR).convert('RGB')).astype(np.int16)
H, W = a.shape[:2]
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127


def comps(mask, y0, y1, x0, x1):
    lab = np.zeros(mask.shape, np.int32)
    n = 0
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            if mask[yy, xx] and lab[yy, xx] == 0:
                n += 1
                st = [(yy, xx)]
                lab[yy, xx] = n
                while st:
                    cy, cx = st.pop()
                    for dy, dx in nb:
                        ny, nx = cy + dy, cx + dx
                        if y0 <= ny < y1 and x0 <= nx < x1 and mask[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = n
                            st.append((ny, nx))
    return lab, n


for (X0, X1, Y0, Y1, TH) in ((850, 889, 360, 467, 80),
                             (850, 890, 360, 470, 76),
                             (852, 888, 366, 466, 82)):
    dark = np.zeros((H, W), bool)
    dark[Y0:Y1, X0:X1] = lum[Y0:Y1, X0:X1] < TH
    lab, n = comps(dark, Y0, Y1, X0, X1)
    rr = np.where(dark[374, X0:X1])[0]
    cid = lab[374, 862] or (lab[374, rr.min() + X0] if len(rr) else 0)
    blade = lab == cid
    ys, xs = np.where(blade)
    print('окно x%d-%d y%d-%d TH<%d: компонент %d, лезвие %d px  x %d-%d y %d-%d' % (
        X0, X1, Y0, Y1, TH, n, blade.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
    for y in (373, 380, 390, 400, 410, 420, 430, 440, 450, 460, 465):
        rr2 = np.where(blade[y])[0]
        print('    y=%d  %s' % (y, '%d-%d' % (rr2.min(), rr2.max()) if len(rr2) else '-'))
    bl2 = blade.copy()
    t = bl2.copy()
    t[1:, :] |= bl2[:-1, :]
    t[:-1, :] |= bl2[1:, :]
    t[:, 1:] |= bl2[:, :-1]
    t[:, :-1] |= bl2[:, 1:]
    print('    +1px: срежет из маски %d px' % int((t & m).sum()))
    print()
