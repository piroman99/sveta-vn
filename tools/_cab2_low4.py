# -*- coding: utf-8 -*-
"""Низ лобового: тёмные/яркие полосы по строкам x 815-915 y 476-500 + где дворник внизу."""
import os

import numpy as np
from PIL import Image

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
a = np.asarray(Image.open(FR).convert('RGB')).astype(np.int16)
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b


def runs(mask_row, off):
    out = []
    x = 0
    n = len(mask_row)
    while x < n:
        if mask_row[x]:
            s = x
            while x < n and mask_row[x]:
                x += 1
            out.append((s + off, x - 1 + off))
        else:
            x += 1
    return out


print('y |  dark(lum<85) x820-915 | bright(lum>=115)')
for y in range(476, 501):
    d = lum[y, 820:916] < 85
    br = lum[y, 820:916] >= 115
    print('%d | %s | %s' % (y, runs(d, 820), runs(br, 820)))

print()
print('столбцы x 880-905, y 479-495: lum')
print('     ' + ' '.join('%4d' % x for x in range(880, 906)))
for y in range(479, 496):
    print('%4d ' % y + ' '.join('%4.0f' % lum[y, x] for x in range(880, 906)))
