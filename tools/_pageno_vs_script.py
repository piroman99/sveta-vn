#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сверка номеров страниц с дампом сценария «Обычного дня Светы». 0 ₽.

Абзац `assets/script.txt` = страница в сборке (так Иван и считает).
Скрипт берёт тексты страниц из `vn/content.js` и абзацы из `assets/script.txt`
и проверяет, что на одних и тех же номерах стоит один и тот же текст.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'assets', 'script.txt')
CONTENT = os.path.join(ROOT, 'vn', 'content.js')


def script_pages():
    """Абзацы сценария в том порядке, в каком их видит сборка."""
    pages = []
    for raw in open(SRC, encoding='utf-8'):
        s = raw.strip()
        if not s or s.startswith('#') or s.startswith('@'):
            continue
        pages.append(re.sub(r'\s+', ' ', s))
    return pages


def engine_pages():
    txt = open(CONTENT, encoding='utf-8').read()
    m = re.search(r'window\.VN\s*=\s*(\{.*\});?\s*$', txt, re.S)
    if not m:
        sys.exit('не нашёл window.VN в content.js')
    D = json.loads(m.group(1))
    out = []
    for nd in D.get('nodes', []):
        if nd.get('t') != 'scene':
            continue
        for pg in nd.get('pages', []):
            out.append((nd.get('id'), re.sub(r'\s+', ' ', pg.get('tx', ''))))
    return D, out


def main():
    sp = script_pages()
    D, ep = engine_pages()
    print('абзацев в script.txt: %d, страниц в content.js: %d, SCENES = %d'
          % (len(sp), len(ep), sum(len(n.get('pages', []))
                                   for n in D.get('nodes', []) if n.get('t') == 'scene')))
    bad = 0
    for i, (node, tx) in enumerate(ep, 1):
        if i > len(sp):
            print('#%d %s: нет абзаца в сценарии' % (i, node))
            bad += 1
            continue
        a, b = tx.strip(), sp[i - 1].strip()
        if a != b:
            bad += 1
            print('#%d %s: НЕ совпало\n  движок: %s\n  сценарий: %s'
                  % (i, node, a[:70], b[:70]))
    print('расхождений: %d из %d' % (bad, len(ep)))


if __name__ == '__main__':
    main()
