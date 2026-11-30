# -*- coding: utf-8 -*-
"""Диагностика по трём замечаниям: контур текущей маски (красный) на кадре.

Пишет: q_bnd_wiper.png (дворник, x 840-900 / y 360-420, x14),
q_bnd_wheel.png (руль, x 730-890 / y 430-500, x10),
q_bnd_low.png (низ, x 800-935 / y 455-540, x12).
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
im = Image.open(FR).convert('RGB')
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127

# контур: расширить минус сжать
p = np.zeros((m.shape[0], m.shape[1]), bool)
p[1:, :] |= m[:-1, :]
p[:-1, :] |= m[1:, :]
p[:, 1:] |= m[:, :-1]
p[:, :-1] |= m[:, 1:]
e = m.copy()
e[1:, :] &= m[:-1, :]
e[:-1, :] &= m[1:, :]
e[:, 1:] &= m[:, :-1]
e[:, :-1] &= m[:, 1:]
edge = (m & ~e) | (p & ~m)

font = None
for pat in ('/usr/share/fonts/**/DejaVuSansMono.ttf',
            '/usr/share/fonts/**/DejaVuSans.ttf'):
    hits = glob.glob(pat, recursive=True)
    if hits:
        try:
            font = ImageFont.truetype(hits[0], 16)
            break
        except Exception:
            continue
if font is None:
    font = ImageFont.load_default()

QUAD = [(842, 479), (830, 495), (893, 495), (890, 479)]


def shot(name, box, sc, pts=(), quad=False):
    X0, Y0, X1, Y1 = box
    w, h = X1 - X0, Y1 - Y0
    a = np.asarray(im).astype(np.uint8).copy()
    sel = np.zeros(a.shape[:2], bool)
    sel[Y0:Y1, X0:X1] = True
    a[edge & sel] = (255, 0, 0)
    crop = Image.fromarray(a[Y0:Y1, X0:X1])
    crop = crop.resize((w * sc, h * sc), Image.NEAREST)
    PAD_L, PAD_T = 78, 36
    canvas = Image.new('RGB', (PAD_L + w * sc, PAD_T + h * sc), (16, 16, 16))
    canvas.paste(crop, (PAD_L, PAD_T))
    dr = ImageDraw.Draw(canvas)

    def px(x, y):
        return PAD_L + (x - X0) * sc, PAD_T + (y - Y0) * sc

    for x in range(X0, X1 + 1):
        ox, _ = px(x, Y0)
        if x % 10 == 0:
            dr.line([(ox, PAD_T), (ox, PAD_T + h * sc)], fill=(255, 225, 60), width=1)
            t = str(x)
            dr.text((ox - dr.textlength(t, font=font) / 2, PAD_T - 22), t,
                    fill=(255, 225, 60), font=font)
    for y in range(Y0, Y1 + 1):
        _, oy = px(X0, y)
        if y % 10 == 0:
            dr.line([(PAD_L, oy), (PAD_L + w * sc, oy)], fill=(255, 225, 60), width=1)
            t = str(y)
            dr.text((PAD_L - dr.textlength(t, font=font) - 8, oy - 8), t,
                    fill=(255, 225, 60), font=font)
    if quad:
        dr.polygon([px(x, y) for x, y in QUAD], outline=(255, 60, 60), width=2)
    for (x, y), col in pts:
        cx, cy = px(x, y)
        dr.line([(cx - 9, cy), (cx + 9, cy)], fill=col, width=2)
        dr.line([(cx, cy - 9), (cx, cy + 9)], fill=col, width=2)
        dr.text((cx + 11, cy - 20), '%d:%d' % (x, y), fill=col, font=font)
    pth = os.path.join(OUT, name)
    canvas.save(pth)
    print(pth, canvas.size, 'x %d-%d y %d-%d x%d' % (X0, X1, Y0, Y1, sc))


shot('q_bnd_wiper.png', (840, 358, 900, 424), 14,
     pts=[((862, 374), (80, 200, 255)), ((870, 398), (255, 120, 255))])
shot('q_bnd_wheel.png', (730, 430, 890, 500), 10)
shot('q_bnd_low.png', (800, 455, 935, 540), 12, quad=True)
