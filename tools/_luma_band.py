# -*- coding: utf-8 -*-
"""Средняя яркость полосы КАДРА в снимке игры (y 0-660 при 1600x900).

    python3 tools/_luma_band.py _shots/v4.png [_shots/v3.png ...]

Снимок должен быть сделан `tools/_sveta_shot.py <узел> <стр> <png> 1600 1043`
(контент 1600x900, сцена без полей). Мерить PNG 1600x757 нельзя: по бокам
чёрные поля, снизу подложка текстового бокса — это не кадр.
"""
import os
import sys

from PIL import Image, ImageStat

BAND = 660

for p in sys.argv[1:]:
    im = Image.open(p).convert("L")
    w, h = im.size
    band = im.crop((0, 0, w, min(BAND, h)))
    st = ImageStat.Stat(band)
    hist = band.histogram()
    px = float(w * min(BAND, h))
    hi = sum(hist[250:]) / px * 100.0
    print("%-22s %dx%d  mean %.1f  низ-треть %.1f  >=250 %.2f%%"
          % (os.path.basename(p), w, h, st.mean[0],
             ImageStat.Stat(im.crop((0, int(h * 2 / 3), w, h))).mean[0], hi))
