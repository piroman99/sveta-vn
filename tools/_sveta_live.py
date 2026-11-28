#!/usr/bin/env python3
"""Снимок ЖИВОГО демо (GitHub Pages) — доказательство, что в браузере видно то же.

    python3 tools/_sveta_live.py <узел> <страница> [выходной.png]

Открывает https://piroman99.github.io/sveta-vn/vn/index.html?node=..&page=..
и снимает кадр в _shots/live_<узел>_<стр>.png. Никакого локального сервера.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZTOOLS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'zaryanka', 'tools')
sys.path.insert(0, ZTOOLS)
from _cdp import Browser                            # noqa: E402

BASE = 'https://piroman99.github.io/sveta-vn/vn/index.html'


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    node, page = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(
        ROOT, '_shots', 'live_%s_%s.png' % (node, page))
    W, H = 1600, 900
    if len(sys.argv) > 5:
        W, H = int(sys.argv[4]), int(sys.argv[5])
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    url = '%s?node=%s&page=%s&instant=1&auto=0&text=1&voice=0&music=0' % (BASE, node, page)
    b = Browser(W, H)
    try:
        b.navigate(url, wait=3.0)
        b.wait_js('window.VN && document.querySelector("#text").textContent.length > 0',
                  timeout=40)
        b.shot(out)
        info = b.js('JSON.stringify({t:document.querySelector("#text").textContent,'
                    'ch:document.querySelector("#chapter").textContent,'
                    'bg:(document.querySelector(".bg.on")||{}).style&&'
                    '(document.querySelector(".bg.on")||{}).style.backgroundImage})')
        print('кадр:', out)
        print('инфо:', info)
        errs = [e for e in b.errors() if 'favicon' not in e]
        print('js-ошибок:', len(errs))
        for e in errs[:5]:
            print('  ', e)
        return 0 if not errs else 1
    finally:
        b.close()


if __name__ == '__main__':
    sys.exit(main())
