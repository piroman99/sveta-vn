# -*- coding: utf-8 -*-
"""Яркость снимков ИГРЫ (с виньеткой): вечерний салон против улицы в той же главе."""
import os
import sys
from PIL import Image

for path in sys.argv[1:]:
    if not os.path.exists(path):
        print('НЕТ', path)
        continue
    im = Image.open(path).convert('RGB')
    w, h = im.size
    small = im.resize((w // 4, h // 4))
    px = list(small.get_flattened_data()) if hasattr(small, 'get_flattened_data') else list(small.getdata())
    if px and not isinstance(px[0], (tuple, list)):
        px = [tuple(px[i:i + 3]) for i in range(0, len(px), 3)]
    n = len(px)
    lum = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b in px]
    low = im.crop((0, int(h * 2 / 3), w, h)).convert('L')
    lp = list(low.resize((w // 8, h // 8)).getdata())
    print('%-30s mean %5.1f  низ %5.1f  тёмных<60 %4.1f%%  ярче>170 %4.1f%%'
          % (os.path.basename(path), sum(lum) / n, sum(lp) / len(lp),
             sum(1 for v in lum if v < 60) / n * 100,
             sum(1 for v in lum if v > 170) / n * 100))
