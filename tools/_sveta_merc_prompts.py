#!/usr/bin/env python3
"""Показать промпты кадров мерса в разных коммитах."""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

for c in ['73d0a4c', 'ed79e83^', 'ed79e83']:
    p = subprocess.run(['git', 'show', '%s:data/frames.json' % c], cwd=ROOT,
                       capture_output=True, text=True)
    if p.returncode:
        print('===', c, 'FAIL', p.stderr.strip()[:200])
        continue
    d = json.loads(p.stdout)
    print('===', c)
    for k in ('f06_club_merc', 'f06_car_night'):
        t = d.get(k, {}).get('ru', '')
        print(k, '::', t.replace('\n', ' '))
        print()
