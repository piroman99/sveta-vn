# -*- coding: utf-8 -*-
"""Сверка ВСЕХ кадров (включая @bg страниц) и QR с Pages побайтово."""
import hashlib
import json
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = 'https://piroman99.github.io/sveta-vn/'

s = open(os.path.join(ROOT, 'vn', 'content.js'), encoding='utf-8').read()
d = json.loads(s[s.index('{'):s.rindex('}') + 1])

paths = set()
for n in d['nodes']:
    if n.get('bg'):
        paths.add(n['bg'])
    for p in n['pages']:
        if p.get('bg'):
            paths.add(p['bg'])
if d.get('qr'):
    paths.add(d['qr'])
paths.add('img/qr_repo.png')

bad = 0
for rel in sorted(paths):
    local = os.path.join(ROOT, 'vn', rel)
    if not os.path.exists(local):
        print('MISSING LOCAL', rel)
        bad += 1
        continue
    lm = hashlib.md5(open(local, 'rb').read()).hexdigest()
    try:
        req = urllib.request.Request(BASE + 'vn/' + rel, headers={'User-Agent': 'nanobot-check'})
        data = urllib.request.urlopen(req, timeout=30).read()
    except Exception as e:
        print('FETCH FAIL', rel, e)
        bad += 1
        continue
    rm = hashlib.md5(data).hexdigest()
    ok = (lm == rm)
    if not ok:
        bad += 1
    print(('ok  ' if ok else 'DIFF'), rel, len(data), 'Б')
print('итог: файлов', len(paths), 'расхождений', bad)
