#!/usr/bin/env python3
"""Скачать набор референсов салона ЗиУ-682 с Wikimedia (curl, разрешённые размеры).

    python3 tools/_sveta_refs_get.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REFS = os.path.join(ROOT, 'refs')

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36')

JOBS = [
    ('ziu682_salon_sofia.jpg',
     'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0e/'
     '85th_anniversary_of_trolleybuses_in_Sofia_-_ZiU_682_-_03.jpg/1920px-'
     '85th_anniversary_of_trolleybuses_in_Sofia_-_ZiU_682_-_03.jpg'),
    ('ziu682_salon_vert.jpg',
     'https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/'
     'Ziu-682_interior_%282020-10-01%29.jpg/1920px-'
     'Ziu-682_interior_%282020-10-01%29.jpg'),
    ('ziu682_salon_vert2.jpg',
     'https://upload.wikimedia.org/wikipedia/commons/thumb/6/6b/'
     'Ziu-682_interior_%282020-11-17%29.jpg/1920px-'
     'Ziu-682_interior_%282020-11-17%29.jpg'),
]


def main():
    os.makedirs(REFS, exist_ok=True)
    for name, url in JOBS:
        out = os.path.join(REFS, name)
        p = subprocess.run(['curl', '-sS', '-o', out, '-w', '%{http_code}', '-A', UA,
                            '-H', 'Accept-Language: ru-RU,ru;q=0.9',
                            '-H', 'Referer: https://commons.wikimedia.org/',
                            '--max-time', '120', url],
                           capture_output=True, text=True)
        size = os.path.getsize(out) if os.path.exists(out) else 0
        print('%-26s HTTP %s  %8d Б' % (name, p.stdout.strip(), size))
        if p.stdout.strip() != '200' or size < 50000:
            print('   !! не скачалось, пропускаю')
    from PIL import Image
    for f in sorted(os.listdir(REFS)):
        if not f.endswith('.jpg'):
            continue
        try:
            print('  %-26s %s' % (f, Image.open(os.path.join(REFS, f)).size))
        except Exception as e:
            print('  %-26s битый: %s' % (f, e))


if __name__ == '__main__':
    sys.exit(main())
