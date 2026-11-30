# -*- coding: utf-8 -*-
"""CAB2 v5 — дворник целиком + дыры в руле (2026-12-01).

Отличие от v4: окно поиска лезвия продлено до y 470 (в v4 обрезка на 453
оставляла нижний хвост лезвия внутри маски: 37 px тёмного в x 876-880 y 454-466).

База: _sam/fix/CAB2_fix.png.
"""
import os

import numpy as np
from PIL import Image, ImageDraw

FR = os.path.join('_frames', 'f03a_tram_salon_anime2_0.png')
OUT = os.path.join('_sam', 'fix')
OUTM = os.path.join('_sam', 'out')

im = Image.open(FR).convert('RGB')
a = np.asarray(im).astype(np.int16)
H, W = a.shape[:2]
lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
m = np.asarray(Image.open(os.path.join(OUT, 'CAB2_fix.png')).convert('L')) > 127


def comps(mask, y0, y1, x0, x1, conn=8):
    lab = np.zeros(mask.shape, np.int32)
    n = 0
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if conn == 8:
        nb += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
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


# --- 1) лезвие дворника: окно до 470 ---
X0, X1, Y0, Y1 = 850, 906, 360, 470
dark = np.zeros((H, W), bool)
dark[Y0:Y1, X0:X1] = lum[Y0:Y1, X0:X1] < 80
lab, n = comps(dark, Y0, Y1, X0, X1)
cid = lab[374, 862] or lab[374, int(np.where(dark[374, X0:X1])[0].min()) + X0]
blade = lab == cid
ys, xs = np.where(blade)
print('лезвие: %d px  x %d-%d  y %d-%d' % (blade.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
for y in (373, 380, 390, 400, 410, 420, 430, 440, 450, 460, 466, 469):
    rr = np.where(blade[y])[0]
    print('   y=%d  %s' % (y, '%d-%d' % (rr.min(), rr.max()) if len(rr) else '-'))
# не прилипло ли к раме/поручню
print('   в y>=462: %d px, x %d-%d' % (
    int(blade[462:].sum()),
    np.where(blade[462:])[1].min() if blade[462:].any() else -1,
    np.where(blade[462:])[1].max() if blade[462:].any() else -1))

bl2 = blade.copy()
for _ in range(1):
    t = bl2.copy()
    t[1:, :] |= bl2[:-1, :]
    t[:-1, :] |= bl2[1:, :]
    t[:, 1:] |= bl2[:, :-1]
    t[:, :-1] |= bl2[:, 1:]
    bl2 = t
print('   +1px: %d px, срежет из маски %d' % (bl2.sum(), int((bl2 & m).sum())))

# --- 2) его quad низа ---
QUAD = [(842, 479), (830, 493), (893, 493), (890, 479)]
qm = Image.new('L', (W, H), 0)
ImageDraw.Draw(qm).polygon(QUAD, fill=255)
mq = np.asarray(qm) > 0

# --- 3) дыры в руле ---
RX0, RX1, RY0, RY1 = 784, 862, 442, 470
bright = np.zeros((H, W), bool)
bright[RY0:RY1, RX0:RX1] = (lum[RY0:RY1, RX0:RX1] > 78) & ~m[RY0:RY1, RX0:RX1]
dd = lum < 72
for _ in range(1):
    t = dd.copy()
    t[1:, :] |= dd[:-1, :]
    t[:-1, :] |= dd[1:, :]
    t[:, 1:] |= dd[:, :-1]
    t[:, :-1] |= dd[:, 1:]
    dd = t
bright &= ~dd
lab2, n2 = comps(bright, RY0, RY1, RX0, RX1)
keep = np.zeros((H, W), bool)
print('просветы в руле:')
for i in range(1, n2 + 1):
    sel = lab2 == i
    s = int(sel.sum())
    if s < 15:
        continue
    ys2, xs2 = np.where(sel)
    print('   %4d px  x %d-%d  y %d-%d' % (s, xs2.min(), xs2.max(), ys2.min(), ys2.max()))
    keep |= sel

# --- сборка ---
new = (m | mq | keep) & ~bl2
ys, xs = np.where(new)
print('\nv5: %d px (база %d)  x %d-%d  y %d-%d' % (new.sum(), m.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
print('добавлено %d, срезано %d' % (int((new & ~m).sum()), int((~new & m).sum())))
Image.fromarray((new * 255).astype(np.uint8)).save(os.path.join(OUTM, 'CAB2_v5.png'))

# --- контроль: тёмное внутри маски ---
bad = new & (lum < 85)
sub = np.zeros((H, W), bool)
sub[424:501, 730:886] = True
bad &= sub
lab3, n3 = comps(bad, 424, 501, 730, 886)
sz = sorted(((int((lab3 == i).sum()), i) for i in range(1, n3 + 1)), reverse=True)
print('тёмное (lum<85) внутри маски в зоне руля/низа: %d px' % int(bad.sum()))
for s, i in sz[:6]:
    ys3, xs3 = np.where(lab3 == i)
    print('   %4d px  x %d-%d  y %d-%d  ср.lum %.0f' % (
        s, xs3.min(), xs3.max(), ys3.min(), ys3.max(), lum[lab3 == i].mean()))
