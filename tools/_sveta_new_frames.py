#!/usr/bin/env python3
"""Проверка двух новых кадров «Квартиры» на живом демо (Pages).

Сверяет длину и md5 webp на https://piroman99.github.io/sveta-vn/vn/img/<имя>.webp
с локальной сборкой.
"""
import hashlib
import os
import sys
import time
import urllib.request

BASE = "https://piroman99.github.io/sveta-vn/vn/img/%s.webp"
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(os.path.dirname(HERE), "vn", "img")
NAMES = ["f06_flat_dark", "f06_flat_bed"]


def md5(b):
    return hashlib.md5(b).hexdigest()


def main():
    wait = 300
    if "--wait" in sys.argv:
        wait = int(sys.argv[sys.argv.index("--wait") + 1])
    left = set(NAMES)
    t0 = time.time()
    while True:
        for n in list(left):
            loc = open(os.path.join(IMG, n + ".webp"), "rb").read()
            try:
                req = urllib.request.Request(BASE % n, headers={"User-Agent": "sveta-check"})
                live = urllib.request.urlopen(req, timeout=20).read()
            except Exception as e:
                print("  %-16s ошибка: %s" % (n, e))
                continue
            if live == loc:
                print("  %-16s ok  %d Б" % (n, len(loc)))
                left.discard(n)
            else:
                print("  %-16s отличается: живой %d Б %s / локальный %d Б %s"
                      % (n, len(live), md5(live)[:8], len(loc), md5(loc)[:8]))
        if not left:
            print("итог: оба новых кадра совпали (%.0f с)" % (time.time() - t0))
            return 0
        if time.time() - t0 > wait:
            print("итог: не дождался (%s)" % ", ".join(sorted(left)))
            return 1
        time.sleep(20)


if __name__ == "__main__":
    sys.exit(main())
