# -*- coding: utf-8 -*-
"""Проверить, не выжигает ли подъём яркости света: доля пикселей у 250 и потерю деталей."""
import sys

from PIL import Image

for path in sys.argv[1:]:
    im = Image.open(path).convert('RGB')
    W, H = im.size
    f = im.crop((0, 0, W, min(660, H)))
    g = f.convert('L')
    px = list(g.getdata())
    n = len(px)
    clip = sum(1 for v in px if v >= 250) / n * 100
    hot = sum(1 for v in px if v >= 230) / n * 100
    mean = sum(px) / n
    # контраст: стандартное отклонение
    var = sum((v - mean) ** 2 for v in px) / n
    print('%-24s mean %5.1f  sd %5.1f  >=250 %4.2f%%  >=230 %4.2f%%'
          % (path.split('/')[-1], mean, var ** 0.5, clip, hot))
