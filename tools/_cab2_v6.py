# -*- coding: utf-8 -*-
"""CAB2 v6 — ИТОГ по трём замечаниям Ивана (2026-12-01).

База: _sam/fix/CAB2_fix.png (13 944 px, x701-903 y362-469).
1) + его многоугольник стекла под поручнем:
      842:479  830:495  893:495  890:479
   низ взят по 493: строки 494-495 по кадру уже тёмная кромка рамы (lum 67/62).
2) - дворник сверху: лезвие восстановлено от его точки 862:374 вниз до поручня
   (тёмная компонента в окне x850-889 y360-467, lum<80) + 1 px мягкой кромки.
   Раньше верх лезвия (y 373-397) сидел в маске — он и «торчал».
3) + два просвета стекла внутри обода руля (яркие острова вне маски).

Пишет: _sam/out/CAB2_v6.png, _sam/fix/ov_v6.png,
       v6_low.png / v6_wiper.png / v6_wheel.png / v6_full.png.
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


def comps(mask, y0, y1, x0, x1):
    lab = np.zeros(mask.shape, np.int32)
    n = 0
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            if mask[yy, xx] and lab[yy, xx] == 0:
                n += 1
                st = [(yy, xx)]
                lab[yy, xx] = n
                while st:
                    cy, cx = st.pop()
                    for dy, dx in nb:
                        ny, nx = cy + dy, cx + dx
                        if y0 <= ny < y1 and x0 <= nx < x1 and mask[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = n
                            st.append((ny, nx))
    return lab, n


# ---------- 1) quad низа ----------
QUAD = [(842, 479), (830, 495), (893, 495), (890, 479)]
qm = Image.new('L', (W, H), 0)
ImageDraw.Draw(qm).polygon(QUAD, fill=255)
mq = np.asarray(qm) > 0
print('1) quad низа: %d px  x %d-%d y %d-%d  (в базе уже было %d)' % (
    mq.sum(), min(p[0] for p in QUAD), max(p[0] for p in QUAD),
    min(p[1] for p in QUAD), max(p[1] for p in QUAD), int((mq & m).sum())))

# ---------- 2) дворник ----------
B = dict(X0=850, X1=889, Y0=360, Y1=467, TH=80)
dark = np.zeros((H, W), bool)
dark[B['Y0']:B['Y1'], B['X0']:B['X1']] = lum[B['Y0']:B['Y1'], B['X0']:B['X1']] < B['TH']
lab, n = comps(dark, B['Y0'], B['Y1'], B['X0'], B['X1'])
cid = lab[374, 862]
blade = lab == cid
ys, xs = np.where(blade)
print('2) лезвие: %d px  x %d-%d  y %d-%d (верх = его точка 862:374)' % (
    blade.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
bl2 = blade.copy()
t = bl2.copy()
t[1:, :] |= bl2[:-1, :]
t[:-1, :] |= bl2[1:, :]
t[:, 1:] |= bl2[:, :-1]
t[:, :-1] |= bl2[:, 1:]
bl2 = t
print('   +1px кромки: срежет из маски %d px' % int((bl2 & m).sum()))

# ---------- 3) дыры в руле ----------
RX0, RX1, RY0, RY1 = 784, 862, 442, 470
bright = np.zeros((H, W), bool)
bright[RY0:RY1, RX0:RX1] = (lum[RY0:RY1, RX0:RX1] > 78) & ~m[RY0:RY1, RX0:RX1]
dd = lum < 72
t = dd.copy()
t[1:, :] |= dd[:-1, :]
t[:-1, :] |= dd[1:, :]
t[:, 1:] |= dd[:, :-1]
t[:, :-1] |= dd[:, 1:]
bright &= ~t
lab2, n2 = comps(bright, RY0, RY1, RX0, RX1)
keep = np.zeros((H, W), bool)
print('3) просветы в руле:')
for i in range(1, n2 + 1):
    sel = lab2 == i
    s = int(sel.sum())
    if s < 15:
        continue
    ys2, xs2 = np.where(sel)
    print('   %4d px  x %d-%d  y %d-%d' % (s, xs2.min(), xs2.max(), ys2.min(), ys2.max()))
    keep |= sel

# ---------- сборка ----------
new = (m | mq | keep) & ~bl2
ys, xs = np.where(new)
print('\nИТОГО v6: %d px (база %d)  x %d-%d  y %d-%d' % (
    new.sum(), m.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
print('добавлено %d, срезано %d, осталось от базы %d' % (
    int((new & ~m).sum()), int((~new & m).sum()), int((new & m).sum())))
Image.fromarray((new * 255).astype(np.uint8)).save(os.path.join(OUTM, 'CAB2_v6.png'))

# контроль: тёмное стекло? (lum<85 внутри маски)
bad = new & (lum < 85)
sub = np.zeros((H, W), bool)
sub[360:500, 730:910] = True
bad &= sub
lab3, n3 = comps(bad, 360, 500, 730, 910)
sz = sorted(((int((lab3 == i).sum()), i) for i in range(1, n3 + 1)), reverse=True)
print('тёмное (lum<85) внутри маски в окне: %d px' % int(bad.sum()))
for s, i in sz[:5]:
    ys3, xs3 = np.where(lab3 == i)
    print('   %4d px  x %d-%d  y %d-%d  ср.lum %.0f' % (
        s, xs3.min(), xs3.max(), ys3.min(), ys3.max(), lum[lab3 == i].mean()))

# ---------- картинки ----------
base = np.asarray(im).astype(np.float32)
ov = base.copy()
green = np.array([40, 230, 40], np.float32)
red = np.array([255, 40, 40], np.float32)
ov[new] = ov[new] * 0.62 + green * 0.38
cut = m & ~new
ov[cut] = ov[cut] * 0.42 + red * 0.58
o8 = Image.fromarray(ov.clip(0, 255).astype(np.uint8))
o8.save(os.path.join(OUT, 'ov_v6.png'))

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


def shot(name, box, sc, marks=(), step=10):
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
        if x % (step * 2) == 0:
            dr.line([(ox, PAD_T), (ox, PAD_T + h * sc)], fill=(240, 210, 60), width=1)
            tt = str(x)
            dr.text((ox - dr.textlength(tt, font=font) / 2, PAD_T - 20), tt,
                    fill=(240, 210, 60), font=font)
        elif x % step == 0:
            dr.line([(ox, PAD_T), (ox, PAD_T + h * sc)], fill=(70, 70, 70), width=1)
    for y in range(Y0, Y1 + 1):
        _, oy = px(X0, y)
        if y % (step * 2) == 0:
            dr.line([(PAD_L, oy), (PAD_L + w * sc, oy)], fill=(240, 210, 60), width=1)
            tt = str(y)
            dr.text((PAD_L - dr.textlength(tt, font=font) - 6, oy - 7), tt,
                    fill=(240, 210, 60), font=font)
        elif y % step == 0:
            dr.line([(PAD_L, oy), (PAD_L + w * sc, oy)], fill=(70, 70, 70), width=1)
    for (x, y), col in marks:
        cx, cy = px(x, y)
        dr.line([(cx - 8, cy), (cx + 8, cy)], fill=col, width=2)
        dr.line([(cx, cy - 8), (cx, cy + 8)], fill=col, width=2)
        dr.text((cx + 10, cy - 18), '%d:%d' % (x, y), fill=col, font=font)
    p = os.path.join(OUT, name)
    canvas.save(p)
    print(p, canvas.size)


shot('v6_low.png', (818, 468, 912, 505), 14)
shot('v6_wiper.png', (850, 366, 898, 444), 14,
     marks=[((862, 374), (80, 200, 255)), ((870, 398), (255, 120, 255))])
shot('v6_wheel.png', (782, 442, 868, 476), 16)
shot('v6_full.png', (690, 350, 930, 510), 4)
