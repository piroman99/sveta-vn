# -*- coding: utf-8 -*-
"""Яркость кадров салона: вечерний оригинал, утренний вариант, что стоит в сборке."""
import os
from PIL import Image

FILES = [
    ('evening png', '_frames/f03a_tram_salon_anime2_0.png'),
    ('morning png', '_frames/f03a_tram_salon_morning_0.png'),
    ('morning webp (в игре)', 'vn/img/f03a_tram_salon_morning.webp'),
    ('street png', '_frames/f03a_tram_street_0.png'),
    ('street webp (в игре)', 'vn/img/f03a_tram_street.webp'),
]

for label, path in FILES:
    if not os.path.exists(path):
        print('%-24s НЕТ %s' % (label, path))
        continue
    im = Image.open(path).convert('RGB')
    w, h = im.size
    small = im.resize((max(1, w // 4), max(1, h // 4)))
    px = list(small.getdata())
    n = len(px)
    lum = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b in px]
    mean = sum(lum) / n
    srt = sorted(lum)
    p50 = srt[n // 2]
    dark = sum(1 for v in lum if v < 60) / n * 100
    bright = sum(1 for v in lum if v > 170) / n * 100
    # тёплая желтизна: доля пикселей, где r и g заметно выше b
    warm = sum(1 for r, g, b in px if (r + g) / 2 - b > 35) / n * 100
    print('%-24s %4dx%-4d mean %5.1f  median %5.1f  <60: %4.1f%%  >170: %4.1f%%  warm %4.1f%%  %6.0f КБ'
          % (label, w, h, mean, p50, dark, bright, warm, os.path.getsize(path) / 1024))
