#!/usr/bin/env python3
"""Сборка vn/content.js для «Обычного дня Светы» из assets/script.txt.

    python3 tools/_sveta_build.py

Читает:
  assets/script.txt   — узлы (# node: id | Название | кадр) и страницы (пустая строка = новая страница)
  data/frames.json    — ключ кадра = имя файла в _frames/<имя>_0.png
Пишет:
  vn/img/<имя>.webp   — кадры (пересжимаются только если исходник новее)
  vn/content.js       — контент в схеме движка «Зарянки»

Движок (app.js/style.css/index.html) скопирован из novella/zaryanka/vn2 и не правится.
"""
import json
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # novella/sveta
SCRIPT = os.path.join(ROOT, 'assets', 'script.txt')
FRAMES = os.path.join(ROOT, 'data', 'frames.json')
SRC = os.path.join(ROOT, '_frames')
VN = os.path.join(ROOT, 'vn')
IMG = os.path.join(VN, 'img')

TITLE = 'ОБЫЧНЫЙ ДЕНЬ СВЕТЫ'
EPISODE = 'Эпизод 1 · «Утро»'
BYLINE = 'Москва, 1996'
CREDITS = [
    {'h': 'Над эпизодом работали', 'rows': ['Иван Карпухин · piroman99', 'nanobot 🐈'],
     'notes': ['Отбор кадров и решений — Иван; кадры и движок — nanobot']},
]


def parse_script(path):
    nodes = []
    cur = None
    buf = []
    state = {'bg': None}

    def flush():
        nonlocal buf
        text = '\n'.join(buf).strip()
        if cur is not None and text:
            cur['pages'].append({'tx': text, 'bg': state['bg']})
        buf = []
        state['bg'] = None

    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            line = raw.rstrip('\n')
            if line.startswith('#'):
                body = line.lstrip('#').strip()
                if body.startswith('node:'):
                    flush()
                    parts = [p.strip() for p in body[len('node:'):].split('|')]
                    if len(parts) != 3:
                        sys.exit('битая строка узла: %r' % line)
                    cur = {'id': parts[0], 'label': parts[1], 'bg': parts[2], 'pages': []}
                    nodes.append(cur)
                continue
            if line.strip().startswith('@bg '):
                flush()
                state['bg'] = line.strip()[4:].strip()
                continue
            if not line.strip():
                flush()
                continue
            buf.append(line)
    flush()
    return nodes


def ensure_frame(name, frames):
    """_frames/<name>_0.png -> vn/img/<name>.webp. Возвращает имя webp без расширения
    или None, если кадр ещё не снят (узел тогда не попадает в сборку)."""
    src = os.path.join(SRC, '%s_0.png' % name)
    if name not in frames:
        sys.exit('кадра %s нет в data/frames.json' % name)
    if not os.path.exists(src):
        return None
    dst = os.path.join(IMG, name + '.webp')
    if not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst):
        im = Image.open(src).convert('RGB')
        im.save(dst, 'WEBP', quality=90, method=5)
        print('  кадр %-24s %dx%d -> %.0f КБ' % (name, im.width, im.height,
                                                 os.path.getsize(dst) / 1024))
    return name


def main():
    os.makedirs(IMG, exist_ok=True)
    nodes = parse_script(SCRIPT)
    if not nodes:
        sys.exit('в script.txt нет ни одного узла')
    frames = json.load(open(FRAMES, encoding='utf-8'))

    out_nodes = []
    total = 0
    skipped = []
    chapters = []
    for nd in nodes:
        bg = ensure_frame(nd['bg'], frames)
        if bg is None:
            skipped.append(nd)
            continue
        pages = []
        for page in nd['pages']:
            out = {'tx': page['tx']}
            if page['bg']:
                pbg = ensure_frame(page['bg'], frames)
                if pbg is None:
                    sys.exit('кадр страницы %s не снят' % page['bg'])
                out['bg'] = 'img/%s.webp' % pbg
            pages.append(out)
        total += len(pages)
        out_nodes.append({'id': nd['id'], 't': 'scene', 'label': nd['label'],
                          'bg': 'img/%s.webp' % bg, 'pages': pages})
        chapters.append({'t': nd['label'], 'items': [[nd['id'], '']]})

    data = {
        'title': TITLE,
        'episode': EPISODE,
        'byline': BYLINE,
        'credits': CREDITS,
        'voVer': 0,
        'music': {},
        'chars': {},
        'chapters': chapters,
        'nodes': out_nodes,
    }
    body = json.dumps(data, ensure_ascii=False, indent=1)
    with open(os.path.join(VN, 'content.js'), 'w', encoding='utf-8') as fh:
        fh.write('// Сгенерировано tools/_sveta_build.py — не править вручную.\n')
        fh.write('window.VN = ')
        fh.write(body)
        fh.write(';\n')
    print('content.js -> %d узлов / %d страниц' % (len(out_nodes), total))
    for nd in out_nodes:
        print('  %-10s %-12s %2d стр.  %s' % (nd['id'], nd['label'], len(nd['pages']), nd['bg']))
    if skipped:
        print('отложено (кадр не снят): %s' % ', '.join(
            '%s (%d стр.)' % (s['id'], len(s['pages'])) for s in skipped))


if __name__ == '__main__':
    main()
