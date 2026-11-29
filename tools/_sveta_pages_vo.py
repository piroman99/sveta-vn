# -*- coding: utf-8 -*-
"""Сверка переозвученных mp3 с Pages побайтово."""
import hashlib
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SV = os.path.dirname(HERE)
BASE = 'https://piroman99.github.io/sveta-vn/vn/audio/vo/'
NAMES = ['klub_13_0.mp3', 'dom_04_0.mp3', 'kvartira_01_0.mp3', 'doroga_00_0.mp3',
         'koridor_04_0.mp3', 'doroga_dom_03_0.mp3', 'klub_08_3.mp3']
bad = 0
for n in NAMES:
    local = os.path.join(SV, 'vn', 'audio', 'vo', n)
    lm = hashlib.md5(open(local, 'rb').read()).hexdigest()
    req = urllib.request.Request(BASE + n, headers={'User-Agent': 'nanobot-check'})
    data = urllib.request.urlopen(req, timeout=30).read()
    ok = hashlib.md5(data).hexdigest() == lm
    bad += 0 if ok else 1
    print(('ok  ' if ok else 'DIFF'), n, len(data), 'Б')
print('расхождений:', bad)
