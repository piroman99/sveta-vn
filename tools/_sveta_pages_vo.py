# -*- coding: utf-8 -*-
"""Сверка mp3 озвучки на live GitHub Pages с локальной сборкой, побайтово.

    python3 tools/_sveta_pages_vo.py              # файлы, изменённые последним коммитом
    python3 tools/_sveta_pages_vo.py a.mp3 b.mp3  # явный список
    python3 tools/_sveta_pages_vo.py --all        # все mp3 из vn/audio/vo

Список по умолчанию раньше был зашит семью именами прошлой переозвучки и после
следующей правки молча проверял не то.
"""
import hashlib
import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SV = os.path.dirname(HERE)
BASE = 'https://piroman99.github.io/sveta-vn/vn/audio/vo/'
VODIR = os.path.join(SV, 'vn', 'audio', 'vo')

args = [a for a in sys.argv[1:]]
if args and args[0] == '--all':
    names = sorted(f for f in os.listdir(VODIR) if f.endswith('.mp3'))
elif args:
    names = args
else:
    out = subprocess.run(['git', 'show', '--name-only', '--pretty=format:', 'HEAD'],
                         cwd=SV, capture_output=True, text=True).stdout.split()
    names = sorted(os.path.basename(p) for p in out
                   if p.startswith('vn/audio/vo/') and p.endswith('.mp3'))
    if not names:
        sys.exit('последний коммит не менял mp3 — назови файлы или --all')

bad = 0
for n in names:
    local = os.path.join(VODIR, n)
    lm = hashlib.md5(open(local, 'rb').read()).hexdigest()
    req = urllib.request.Request(BASE + n, headers={'User-Agent': 'nanobot-check'})
    try:
        data = urllib.request.urlopen(req, timeout=30).read()
    except Exception as e:
        print('ERR ', n, e)
        bad += 1
        continue
    ok = hashlib.md5(data).hexdigest() == lm
    bad += 0 if ok else 1
    print(('ok  ' if ok else 'DIFF'), n, len(data), 'Б')
print('файлов %d, расхождений %d' % (len(names), bad))
sys.exit(1 if bad else 0)
