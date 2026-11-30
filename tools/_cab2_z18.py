# -*- coding: utf-8 -*-
"""Крупный зум низа (x 820-908, y 465-505, x18) без масок — только кадр и сетка 5/10 px."""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
im = Image.open(FR).convert('RGB')

font = None
for pat in ('/usr/share/fonts/**/DejaVuSansMono.ttf',
            '/usr/share/fonts/**/DejaVuSans.ttf'):
    hits = glob.glob(pat, recursive=True)
    if hits:
        try:
            font = ImageFont.truetype(hits[0], 15)
            break
        except Exception:
            continue
if font is None:
    font = ImageFont.load_default()

QUAD = [(842, 479), (830, 495), (893, 495), (890, 479)]

for name, box, sc in (('z_low18.png', (820, 465, 908, 505), 18),
                      ('z_low_right18.png', (885, 465, 935, 545), 18),
                      ('z_wiper18.png', (852, 366, 890, 412), 18),
                      ('z_wheelH.png', (740, 440, 880, 500), 14)):
    X0, Y0, X1, Y1 = box
    w, h = X1 - X0, Y1 - Y0
    crop = im.crop(box).resize((w * sc, h * sc), Image.NEAREST)
    PAD_L, PAD_T = 76, 34
    canvas = Image.new('RGB', (PAD_L + w * sc, PAD_T + h * sc), (14, 14, 14))
    canvas.paste(crop, (PAD_L, PAD_T))
    dr = ImageDraw.Draw(canvas)

    def px(x, y):
        return PAD_L + (x - X0) * sc, PAD_T + (y - Y0) * sc

    for x in range(X0, X1 + 1):
        ox, _ = px(x, Y0)
        if x % 10 == 0:
            dr.line([(ox, PAD_T), (ox, PAD_T + h * sc)], fill=(255, 220, 60), width=1)
            t = str(x)
            dr.text((ox - dr.textlength(t, font=font) / 2, PAD_T - 20), t,
                    fill=(255, 220, 60), font=font)
        elif x % 5 == 0:
            dr.line([(ox, PAD_T), (ox, PAD_T + h * sc)], fill=(70, 70, 70), width=1)
    for y in range(Y0, Y1 + 1):
        _, oy = px(X0, y)
        if y % 10 == 0:
            dr.line([(PAD_L, oy), (PAD_L + w * sc, oy)], fill=(255, 220, 60), width=1)
            t = str(y)
            dr.text((PAD_L - dr.textlength(t, font=font) - 6, oy - 7), t,
                    fill=(255, 220, 60), font=font)
        elif y % 5 == 0:
            dr.line([(PAD_L, oy), (PAD_L + w * sc, oy)], fill=(70, 70, 70), width=1)
    if name.startswith('z_low18'):
        dr.polygon([px(x, y) for x, y in QUAD], outline=(255, 50, 50), width=2)
    if name.startswith('z_wiper18'):
        for (x, y), col in (((862, 374), (80, 200, 255)), ((870, 398), (255, 120, 255))):
            cx, cy = px(x, y)
            dr.line([(cx - 9, cy), (cx + 9, cy)], fill=col, width=2)
            dr.line([(cx, cy - 9), (cx, cy + 9)], fill=col, width=2)
            dr.text((cx + 10, cy - 18), '%d:%d' % (x, y), fill=col, font=font)
    p = os.path.join(OUT, name)
    canvas.save(p)
    print(p, canvas.size, 'x %d-%d y %d-%d x%d' % (X0, X1, Y0, Y1, sc))
