# -*- coding: utf-8 -*-
"""CAB2 v4 — итоговая по трём его замечаниям (2026-12-01).

База: _sam/fix/CAB2_fix.png (13 944 px, x701-903 y362-469).
1) + его quad низа под поручнем: 842:479 830:495 893:495 890:479
   (низ до 493 — строки 494-495 по кадру уже тёмная кромка рамы, lum 67/62).
2) - лезвие дворника: отдельная тёмная компонента с семенем 862:374
   (x 861-886, y 372-452) + 1 px мягкой кромки → больше не остаётся в маске.
3) + два просвета стекла внутри обода руля (яркие острова вне маски).

Пишет: _sam/out/CAB2_v4.png, _sam/fix/ov_v4.png, v4_low/wiper/wheel.png.
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
OUTM = os.path.join('_sam', 'out')

im = Image.open(FR).convert('RGB')
a = np.asarray(im).astype(np.int16)
H, W = a.shape[:2]
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127
print('база: %d px  x %d-%d y %d-%d' % ((m.sum(),) + tuple(
    np.where(m)[k].min() for k in (1, 0)) + tuple(np.where(m)[k].max() for k in (1, 0))))

# --- 1) его quad низа ---
QUAD = [(842, 479), (830, 493), (893, 493), (890, 479)]
qm = Image.new('L', (W, H), 0)
ImageDraw.Draw(qm).polygon(QUAD, fill=255)
mq = np.asarray(qm) > 0
print('1) quad низа: %d px, пересечение с базой = %d' % (mq.sum(), int((mq & m).sum())))

# --- 2) лезвие дворника: компонента тёмного с семенем 862:374 ---
X0, X1, Y0, Y1 = 848, 906, 360, 453
dark = lum < 80
sub = np.zeros_like(dark)
sub[Y0:Y1, X0:X1] = True
dark = dark & sub
lab = np.zeros(dark.shape, np.int32)
n = 0
for yy in range(Y0, Y1):
    for xx in range(X0, X1):
        if dark[yy, xx] and lab[yy, xx] == 0:
            n += 1
            st = [(yy, xx)]
            lab[yy, xx] = n
            while st:
                cy, cx = st.pop()
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if Y0 <= ny < Y1 and X0 <= nx < X1 and dark[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = n
                            st.append((ny, nx))
cid = lab[374, 862]
if cid == 0:
    rr = np.where(dark[374, X0:X1])[0]
    cid = lab[374, rr.min() + X0]
blade = lab == cid
ys, xs = np.where(blade)
print('2) лезвие: %d px  x %d-%d  y %d-%d' % (blade.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
bl2 = blade.copy()
for _ in range(1):
    t = bl2.copy()
    t[1:, :] |= bl2[:-1, :]
    t[:-1, :] |= bl2[1:, :]
    t[:, 1:] |= bl2[:, :-1]
    t[:, :-1] |= bl2[:, 1:]
    bl2 = t
print('   + 1px кромки: %d px (срежет из маски %d)' % (bl2.sum(), int((bl2 & m).sum())))

# --- 3) просветы в ободе руля ---
RX0, RX1, RY0, RY1 = 784, 862, 444, 470
bright = (lum > 78) & ~m
subr = np.zeros_like(bright)
subr[RY0:RY1, RX0:RX1] = True
bright = bright & subr
dd = (lum < 72).copy()
for _ in range(1):
    t = dd.copy()
    t[1:, :] |= dd[:-1, :]
    t[:-1, :] |= dd[1:, :]
    t[:, 1:] |= dd[:, :-1]
    t[:, :-1] |= dd[:, 1:]
    dd = t
bright = bright & ~dd
lab2 = np.zeros(bright.shape, np.int32)
n2 = 0
for yy in range(RY0, RY1):
    for xx in range(RX0, RX1):
        if bright[yy, xx] and lab2[yy, xx] == 0:
            n2 += 1
            st = [(yy, xx)]
            lab2[yy, xx] = n2
            while st:
                cy, cx = st.pop()
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if RY0 <= ny < RY1 and RX0 <= nx < RX1 and bright[ny, nx] and lab2[ny, nx] == 0:
                            lab2[ny, nx] = n2
                            st.append((ny, nx))
sizes = sorted(((int((lab2 == i).sum()), i) for i in range(1, n2 + 1)), reverse=True)
keep = np.zeros_like(m)
print('3) просветы в руле:')
for s, i in sizes:
    ys2, xs2 = np.where(lab2 == i)
    ok = s >= 15
    print('   %4d px  x %d-%d  y %d-%d %s' % (s, xs2.min(), xs2.max(), ys2.min(), ys2.max(),
                                              'БЕРУ' if ok else ''))
    if ok:
        keep |= (lab2 == i)

# --- сборка ---
new = (m | mq | keep) & ~bl2
ys, xs = np.where(new)
print('\nИТОГО v4: %d px (база %d)  x %d-%d  y %d-%d' % (
    new.sum(), m.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
print('добавлено %d, срезано %d, нетронуто %d' % (
    int((new & ~m).sum()), int((~new & m).sum()), int((new & m).sum())))
Image.fromarray((new * 255).astype(np.uint8)).save(os.path.join(OUTM, 'CAB2_v4.png'))

# --- картинки ---
base = np.asarray(im).astype(np.float32)
ov = base.copy()
green = np.array([40, 230, 40], np.float32)
red = np.array([255, 40, 40], np.float32)
blue = np.array([80, 140, 255], np.float32)
ov[new] = ov[new] * 0.60 + green * 0.40
cutm = m & ~new
ov[cutm] = ov[cutm] * 0.40 + red * 0.60
o8 = Image.fromarray(ov.clip(0, 255).astype(np.uint8))
o8.save(os.path.join(OUT, 'ov_v4.png'))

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
            dr.text((ox - dr.textlength(t, font=font) / 2, PAD_T - 20), t,
                    fill=(240, 210, 60), font=font)
        elif x % 10 == 0:
            dr.line([(ox, PAD_T), (ox, PAD_T + h * sc)], fill=(70, 70, 70), width=1)
    for y in range(Y0, Y1 + 1):
        _, oy = px(X0, y)
        if y % 20 == 0:
            dr.line([(PAD_L, oy), (PAD_L + w * sc, oy)], fill=(240, 210, 60), width=1)
            t = str(y)
            dr.text((PAD_L - dr.textlength(t, font=font) - 6, oy - 7), t,
                    fill=(240, 210, 60), font=font)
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


shot('v4_low.png', (820, 468, 910, 505), 14)
shot('v4_wiper.png', (850, 366, 898, 442), 14,
     marks=[((862, 374), (80, 200, 255)), ((870, 398), (255, 120, 255))])
shot('v4_wheel.png', (782, 442, 868, 476), 16)
