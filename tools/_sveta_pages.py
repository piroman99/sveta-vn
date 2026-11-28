#!/usr/bin/env python3
"""Сверить живой GitHub Pages с локальной сборкой «Обычного дня Светы».

    python3 tools/_sveta_pages.py            # один замер
    python3 tools/_sveta_pages.py --wait 480 # ждать, пока Pages догонит (до 8 мин)

Сравнивает по байтам `vn/content.js` и наличие кадров-фонов на демо.
Pages после пуша отстаёт на 1–8 минут: это нормально, а не провал пуша.
"""
import hashlib
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = 'https://piroman99.github.io/sveta-vn/'
UA = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/141.0.0.0 Safari/537.36')

FILES = ['vn/content.js', 'vn/index.html', 'vn/app.js']


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read()


def local_md5(rel):
    with open(os.path.join(ROOT, rel), 'rb') as fh:
        return hashlib.md5(fh.read()).hexdigest()


def probe():
    out = []
    for rel in FILES:
        try:
            b = fetch(BASE + rel)
        except urllib.error.HTTPError as e:
            out.append((rel, 'HTTP %d' % e.code, None, None))
            continue
        out.append((rel, 'ok', hashlib.md5(b).hexdigest(), local_md5(rel)))
    # кадры-фоны из content.js
    import json
    raw = open(os.path.join(ROOT, 'vn', 'content.js'), encoding='utf-8').read()
    data = json.loads(raw.split('window.VN = ', 1)[1].rsplit(';', 1)[0])
    for nd in data['nodes']:
        rel = 'vn/' + nd['bg']
        try:
            b = fetch(BASE + rel)
            out.append((rel, 'ok %d Б' % len(b), None, None))
        except urllib.error.HTTPError as e:
            out.append((rel, 'HTTP %d' % e.code, None, None))
    return out


def main():
    wait = 0
    if '--wait' in sys.argv:
        wait = int(sys.argv[sys.argv.index('--wait') + 1])
    t0 = time.time()
    while True:
        rows = probe()
        same = [r for r in rows if r[2] and r[2] == r[3]]
        diff = [r for r in rows if r[2] and r[2] != r[3]]
        err = [r for r in rows if r[1].startswith('HTTP')]
        print('[%4.0f с] совпало %d / отличается %d / ошибок %d'
              % (time.time() - t0, len(same), len(diff), len(err)))
        for r in diff:
            print('   отличается: %s (живой %s, локальный %s)' % (r[0], r[2][:8], r[3][:8]))
        for r in err:
            print('   %s -> %s' % (r[0], r[1]))
        if not diff and not err:
            print('\nPages == локальная сборка')
            for r in rows:
                print('   %-28s %s' % (r[0], r[1]))
            return 0
        if time.time() - t0 > wait:
            print('\nне дождались за %d с — Pages отстаёт, повторить позже' % wait)
            return 1
        time.sleep(20)


if __name__ == '__main__':
    sys.exit(main())
