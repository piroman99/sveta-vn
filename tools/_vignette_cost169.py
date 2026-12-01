# -*- coding: utf-8 -*-
"""Снимок 16:9 и настоящая цена виньетки: сцена заполняет окно, полей нет.

Сцена = весь снимок. Текстовый бокс лежит на y 587..722 при высоте 757; при 16:9
(1600x900) он считается от низа, поэтому меряем полосу y 0..660 — чистый кадр.
"""
import os

from PIL import Image

FRAME_BOTTOM = 660


def m(im):
    r = im.convert('L')
    px = list(r.getdata())
    return sum(px) / len(px)


def cover(im, W, H):
    w, h = im.size
    k = max(W / w, H / h)
    nw, nh = int(round(w * k)), int(round(h * k))
    im = im.resize((nw, nh), Image.LANCZOS)
    x, y = (nw - W) // 2, (nh - H) // 2
    return im.crop((x, y, x + W, y + H))


def regions(im, W, H):
    f = im.crop((0, 0, W, FRAME_BOTTOM))
    w, h = f.size
    return {
        'кадр': m(f),
        'центр': m(f.crop((int(w * .3), 0, int(w * .7), h))),
        'левый край': m(f.crop((0, 0, int(w * .12), h))),
        'правый край': m(f.crop((int(w * .88), 0, w, h))),
        'низ кадра': m(f.crop((0, int(h * .8), w, h))),
    }


for shot, src in [('_shots/stage_169_v35.png', 'vn/img/f03a_tram_street.webp')]:
    a_im = Image.open(shot).convert('RGB')
    W, H = a_im.size
    b_im = cover(Image.open(src).convert('RGB'), W, H)
    a, b = regions(a_im, W, H), regions(b_im, W, H)
    print('окно %dx%d, %s vs %s' % (W, H, os.path.basename(shot), os.path.basename(src)))
    print('%-12s %8s %8s %8s' % ('область', 'в игре', 'файл', 'цена'))
    for k in a:
        print('%-12s %8.1f %8.1f %+8.1f' % (k, a[k], b[k], a[k] - b[k]))
