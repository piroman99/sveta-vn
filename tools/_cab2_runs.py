# -*- coding: utf-8 -*-
"""Полосы/дыры в маске CAB2 по строкам."""
import numpy as np
from PIL import Image

M = '_sam/fix/CAB2_fix.png'
m = np.asarray(Image.open(M).convert('L')) > 127


def runs(row, off):
    out = []
    x = 0
    n = len(row)
    while x < n:
        if row[x]:
            s = x
            while x < n and row[x]:
                x += 1
            out.append((s + off, x - 1 + off))
        else:
            x += 1
    return out


print('--- низ 430..472 ---')
for y in range(430, 473):
    print(y, runs(m[y, 690:920], 690))
print('--- верх 360..430 (каждые 2) ---')
for y in range(360, 431, 2):
    print(y, runs(m[y, 690:920], 690))
