# -*- coding: utf-8 -*-
"""Сравнить два снимка игры по полосе чистого кадра (y 0..660 при 1600x900)."""
import sys

from PIL import Image

FRAME_BOTTOM = 660


def m(im):
    r = im.convert('L')
    px = list(r.getdata())
    return sum(px) / len(px)


def regions(path):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    f = im.crop((0, 0, W, min(FRAME_BOTTOM, H)))
    w, h = f.size
    return {
        'кадр': m(f),
        'центр': m(f.crop((int(w * .3), 0, int(w * .7), h))),
        'левый край': m(f.crop((0, 0, int(w * .12), h))),
        'правый край': m(f.crop((int(w * .88), 0, w, h))),
        'низ кадра': m(f.crop((0, int(h * .8), w, h))),
    }, (W, H)


a, sa = regions(sys.argv[1])
b, sb = regions(sys.argv[2])
print('%s %s  vs  %s %s' % (sys.argv[1], sa, sys.argv[2], sb))
print('%-12s %8s %8s %8s' % ('область', 'A', 'B', 'B-A'))
for k in a:
    print('%-12s %8.1f %8.1f %+8.1f' % (k, a[k], b[k], b[k] - a[k]))
