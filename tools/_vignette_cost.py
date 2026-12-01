# -*- coding: utf-8 -*-
"""Сколько «съедает» виньетка движка: снимок страницы против самого кадра.

Сравниваем яркость сырого webp и того, что видит Иван в игре (снимок headless
Chromium, снятый tools/_sveta_shot.py), плюс отдельно нижняя треть (там градиент
rgba(0,0,0,.55) и подпись).
"""
import os
import sys
from PIL import Image

PAIRS = [
    ('Дорога (утро)', 'vn/img/f03a_tram_salon_morning.webp', '_shots/doroga_1.png'),
]


def stats(im, box=None):
    im = im.convert('RGB')
    if box:
        im = im.crop(box)
    w, h = im.size
    im = im.resize((max(1, w // 4), max(1, h // 4)))
    px = list(im.getdata())
    lum = sorted(0.299 * r + 0.587 * g + 0.114 * b for r, g, b in px)
    n = len(lum)
    return sum(lum) / n, lum[n // 2], sum(1 for v in lum if v < 60) / n * 100


for label, raw, shot in PAIRS:
    if not (os.path.exists(raw) and os.path.exists(shot)):
        print('%s: нет файла (%s / %s)' % (label, raw, shot))
        continue
    a, b = Image.open(raw), Image.open(shot)
    print('=== %s' % label)
    for name, im, box in (('кадр как файл', a, None),
                          ('в игре целиком', b, None),
                          ('в игре, верх 2/3', b, (0, 0, b.width, int(b.height * 0.66))),
                          ('в игре, низ 1/3', b, (0, int(b.height * 0.66), b.width, b.height))):
        mean, med, dark = stats(im, box)
        print('  %-18s mean %5.1f  median %5.1f  пикселей <60: %4.1f%%' % (name, mean, med, dark))
