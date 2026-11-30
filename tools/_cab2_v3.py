# -*- coding: utf-8 -*-
"""CAB2 v3 — по трём его замечаниям (2026-12-01):

1) Низ: добавлен его многоугольник стекла под поручнем
   842:479  830:495  893:495  890:479  (низ обрезан на 493 — ниже тёмная кромка).
2) Дворник: вырез продлён вверх до 862:374 по реальным тёмным пикселям лезвия
   (было обрезано на 870:398, из-за чего верх лезвия попадал в маску).
3) Две дыры в руле: залиты просветы стекла внутри обода (яркие острова вне маски).

Пишет: _sam/out/CAB2_v3.png, _sam/fix/ov_v3.png,
       v3_low.png (низ), v3_wiper.png (дворник), v3_wheel.png (руль).
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
OUTM = os.path.join('_sam', 'out')
os.makedirs(OUT, exist_ok=True)

im = Image.open(FR).convert('RGB')
a = np.asarray(im).astype(np.int16)
H, W = a.shape[:2]
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127
print('база: %d px' % m.sum())

# ---------- 1) его многоугольник низа ----------
QUAD = [(842, 479), (830, 493), (893, 493), (890, 479)]
qm = Image.new('L', (W, H), 0)
ImageDraw.Draw(qm).polygon(QUAD, fill=255)
mq = np.asarray(qm) > 0
ys, xs = np.where(mq)
print('1) его quad (низ на 493): %d px  x %d-%d  y %d-%d' % (mq.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
print('   пересечение с текущей маской: %d px' % int((mq & m).sum()))

# ---------- 2) дворник: вырез по тёмному лезвию ----------
dark = lum < 80
bl = np.zeros_like(dark)
bl[368:441, 855:896] = True
blade = dark & bl
# дилатация на 1 px
d = blade.copy()
d[1:, :] |= blade[:-1, :]
d[:-1, :] |= blade[1:, :]
d[:, 1:] |= blade[:, :-1]
d[:, :-1] |= blade[:, 1:]
ys, xs = np.where(d)
print('2) лезвие дворника + 1px: %d px  x %d-%d  y %d-%d' % (d.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
for y in (372, 374, 380, 390, 398, 410, 420, 431, 440):
    rr = np.where(d[y])[0]
    print('   y=%d  %s' % (y, '%d-%d' % (rr.min(), rr.max()) if len(rr) else '-'))

# ---------- 3) просветы внутри руля ----------
X0, X1, Y0, Y1 = 784, 862, 444, 470
bright = (lum > 78) & ~m
sub = np.zeros_like(bright)
sub[Y0:Y1, X0:X1] = True
bright = bright & sub
# 1 px от тёмного не берём (мягкая кромка спицы)
dd = dark.copy()
for _ in range(1):
    t = dd.copy()
    t[1:, :] |= dd[:-1, :]
    t[:-1, :] |= dd[1:, :]
    t[:, 1:] |= dd[:, :-1]
    t[:, :-1] |= dd[:, 1:]
    dd = t
bright = bright & ~dd
lab = np.zeros(bright.shape, np.int32)
n = 0
for yy in range(Y0, Y1):
    for xx in range(X0, X1):
        if bright[yy, xx] and lab[yy, xx] == 0:
            n += 1
            st = [(yy, xx)]
            lab[yy, xx] = n
            while st:
                cy, cx = st.pop()
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if Y0 <= ny < Y1 and X0 <= nx < X1 and bright[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = n
                            st.append((ny, nx))
sizes = sorted(((int((lab == i).sum()), i) for i in range(1, n + 1)), reverse=True)
print('3) просветы в руле (порог lum>78, минус 1px от тёмного):')
keep = np.zeros_like(m)
for s, i in sizes:
    ys, xs = np.where(lab == i)
    tag = 'БЕРУ' if s >= 15 else 'мимо'
    print('   %4d px  x %d-%d  y %d-%d  %s' % (s, xs.min(), xs.max(), ys.min(), ys.max(), tag))
    if s >= 15:
        keep |= (lab == i)
print('   всего взято: %d px' % keep.sum())

# ---------- сборка ----------
new = (m | mq | keep) & ~d
ys, xs = np.where(new)
print('\nИТОГО v3: %d px (было %d)  x %d-%d  y %d-%d' % (new.sum(), m.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
new[new & m].sum()
print('добавлено: %d   срезано: %d' % (int((new & ~m).sum()), int((~new & m).sum())))
Image.fromarray((new * 255).astype(np.uint8)).save(os.path.join(OUTM, 'CAB2_v3.png'))

# ---------- картинки ----------
base = np.asarray(im).astype(np.float32)
ov = base.copy()
green = np.array([40, 230, 40], np.float32)
ov[new] = ov[new] * 0.62 + green * 0.38
red = np.array([255, 40, 40], np.float32)
cut = m & ~new
ov[cut] = ov[cut] * 0.45 + red * 0.55
o8 = Image.fromarray(ov.clip(0, 255).astype(np.uint8))
o8.save(os.path.join(OUT, 'ov_v3.png'))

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


def shot(name, box, sc, marks=()):
    X0, Y0, X1, Y1 = box
    w, h = X1 - X0, Y1 - Y0
    crop = o8.crop(box).resize((w * sc, h * sc), Image.NEAREST)
    PAD_L, PAD_T = 78, 34
    canvas = Image.new('RGB', (PAD_L + w * sc, PAD_T + h * sc), (14, 14, 14))
    canvas.paste(crop, (PAD_L, PAD_T))
    dr = ImageDraw.Draw(canvas)

    def px(x, y):
        return PAD_L + (x - X0) * sc, PAD_T + (y - Y0) * sc

    for x in range(X0, X1 + 1):
        ox, _ = px(x, Y0)
        if x % 20 == 0:
            dr.line([(ox, PAD_T), (ox, PAD_T + h * sc)], fill=(240, 210, 60), width=1)
            t = str(x)
            dr.text((ox - dr.textlength(t, font=font) / 2, PAD_T - 20), t, fill=(240, 210, 60), font=font)
        elif x % 10 == 0:
            dr.line([(ox, PAD_T), (ox, PAD_T + h * sc)], fill=(70, 70, 70), width=1)
    for y in range(Y0, Y1 + 1):
        _, oy = px(X0, y)
        if y % 20 == 0:
            dr.line([(PAD_L, oy), (PAD_L + w * sc, oy)], fill=(240, 210, 60), width=1)
            t = str(y)
            dr.text((PAD_L - dr.textlength(t, font=font) - 6, oy - 7), t, fill=(240, 210, 60), font=font)
        elif y % 10 == 0:
            dr.line([(PAD_L, oy), (PAD_L + w * sc, oy)], fill=(70, 70, 70), width=1)
    for (x, y), col in marks:
        cx, cy = px(x, y)
        dr.line([(cx - 8, cy), (cx + 8, cy)], fill=col, width=2)
        dr.line([(cx, cy - 8), (cx, cy + 8)], fill=col, width=2)
        dr.text((cx + 10, cy - 18), '%d:%d' % (x, y), fill=col, font=font)
    p = os.path.join(OUT, name)
    canvas.save(p)
    print(p, canvas.size)


shot('v3_low.png', (815, 465, 915, 510), 12)
shot('v3_wiper.png', (845, 362, 900, 440), 12,
     marks=[((862, 374), (80, 200, 255)), ((870, 398), (255, 120, 255))])
shot('v3_wheel.png', (780, 440, 870, 478), 14)
