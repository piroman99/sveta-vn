# -*- coding: utf-8 -*-
"""Замеры под все три замечания.

1) Дворник: тёмный след (blade) в x 845-900 / y 360-432, средний x слева/справа по строкам.
2) Низ: полоса под поручнем x 815-905 / y 477-500 — что там по цвету (стекло/тёмное).
3) «Две дыры в руле»: синева вне текущей маски в x 740-880 / y 440-472 — компоненты.
"""
import os

import numpy as np
from PIL import Image

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
a = np.asarray(Image.open(FR).convert('RGB')).astype(np.int16)
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
bluish = ((b - g) >= 7) & (lum > 42)
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127

print('=== 1) ДВОРНИК: тёмные пиксели (lum<80) по строкам x 845-900 ===')
for y in range(362, 432):
    xs = np.where((lum[y, 845:901] < 80))[0] + 845
    # только непрерывная полоса вокруг 858-882
    if len(xs):
        seg = xs[(xs >= 852) & (xs <= 890)]
        if len(seg):
            # самый длинный непрерывный run
            runs = []
            s = seg[0]
            p = seg[0]
            for v in seg[1:]:
                if v - p <= 1:
                    p = v
                else:
                    runs.append((s, p))
                    s = v
                    p = v
            runs.append((s, p))
            runs.sort(key=lambda t: t[1] - t[0], reverse=True)
            print('%4d  %s' % (y, '  '.join('%d-%d' % t for t in runs[:3])))

print()
print('=== 2) НИЗ: средняя яркость/цвет по строкам x 835-890 ===')
for y in range(474, 502):
    seg = a[y, 835:891]
    L = lum[y, 835:891]
    bl = bluish[y, 835:891]
    print('%4d  lum %.0f  RGB %3.0f,%3.0f,%3.0f  синих %2d/%d' % (
        y, L.mean(), seg[:, 0].mean(), seg[:, 1].mean(), seg[:, 2].mean(),
        int(bl.sum()), seg.shape[0]))
print()
print('--- правый край низа: по столбцам x 880-905, y 481-494 ---')
for x in range(878, 906):
    seg = a[481:495, x]
    L = lum[481:495, x]
    bl = bluish[481:495, x]
    print('%4d  lum %.0f  RGB %3.0f,%3.0f,%3.0f  синих %2d/14' % (
        x, L.mean(), seg[:, 0].mean(), seg[:, 1].mean(), seg[:, 2].mean(), int(bl.sum())))

print()
print('=== 3) ДЫРЫ В РУЛЕ: синева вне маски, x 735-885 / y 438-474 ===')
bad = bluish & ~m
sub = np.zeros_like(bad)
sub[438:475, 735:886] = True
bad = bad & sub
print('синих вне маски:', int(bad.sum()))
lab = np.zeros(bad.shape, np.int32)
n = 0
for yy in range(438, 475):
    for xx in range(735, 886):
        if bad[yy, xx] and lab[yy, xx] == 0:
            n += 1
            st = [(yy, xx)]
            lab[yy, xx] = n
            while st:
                cy, cx = st.pop()
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 438 <= ny < 475 and 735 <= nx < 886 and bad[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = n
                            st.append((ny, nx))
sizes = sorted(((int((lab == i).sum()), i) for i in range(1, n + 1)), reverse=True)
for s, i in sizes[:14]:
    ys, xs = np.where(lab == i)
    print('  %4d px  x %d-%d  y %d-%d' % (s, xs.min(), xs.max(), ys.min(), ys.max()))
