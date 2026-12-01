"""Сравнить проходы прихожей с принятым кадром: где именно отличается картинка."""
import sys
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent.parent
REJ = HERE / "_frames" / "_rejected"
ACC = HERE / "_frames" / "f07_home_hall_0.png"


def diff_box(a, b):
    ia = Image.open(a).convert("RGB")
    ib = Image.open(b).convert("RGB")
    if ia.size != ib.size:
        return f"размер {ia.size} != {ib.size}", None

    d = ImageChops.difference(ia, ib).convert("L")
    d = d.point(lambda v: 255 if v > 12 else 0)
    return d.getbbox(), ia.size


def main():
    print(f"принят: {ACC.name} {Image.open(ACC).size} {ACC.stat().st_size} Б")
    for name in sorted(sys.argv[1:]) or []:
        p = REJ / name
        if not p.exists():
            print(f"{name}: нет файла")
            continue
        box, size = diff_box(ACC, p)
        sz = p.stat().st_size
        print(f"{name}: {sz} Б  отличия={box}  ({size})")
        # доля площади отличий
        if box and size:
            w = box[2] - box[0]
            h = box[3] - box[1]
            print(f"   bbox {w}x{h} = {100.0 * w * h / (size[0] * size[1]):.1f}% кадра")


main()
