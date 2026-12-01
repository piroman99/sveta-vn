# -*- coding: utf-8 -*-
"""Яркость вечернего кадра «едем стоя» — с чем он войдёт в игру (виньетка съест ещё)."""
import os
from PIL import Image

FILES = [
    ('ride_evening png', '_frames/f03a_tram_ride_evening_0.png'),
    ('street png (в игре)', 'vn/img/f03a_tram_street.webp'),
    ('salon morning (в игре)', 'vn/img/f03a_tram_salon_morning.webp'),
]

for label, path in FILES:
    if not os.path.exists(path):
        print('%-26s НЕТ %s' % (label, path))
        continue
    im = Image.open(path).convert('RGB')
    w, h = im.size
    small = im.resize((max(1, w // 4), max(1, h // 4)))
    px = list(small.getdata())
    n = len(px)
    lum = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b in px]
    mean = sum(lum) / n
    dark = sum(1 for v in lum if v < 60) / n * 100
    warm = sum(1 for r, g, b in px if (r + g) / 2 - b > 35) / n * 100
    # низ 1/3 — там виньетка сильнее всего
    low = im.crop((0, int(h * 2 / 3), w, h)).resize((max(1, w // 8), max(1, h // 8)))
    lp = list(low.getdata())
    llow = sum(0.299 * r + 0.587 * g + 0.114 * b for r, g, b in lp) / len(lp)
    print('%-26s %s mean %5.1f  низ %5.1f  тёмных<60 %4.1f%%  тёплых %4.1f%%'
          % (label, im.size, mean, llow, dark, warm))
