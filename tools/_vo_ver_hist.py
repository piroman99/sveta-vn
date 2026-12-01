# -*- coding: utf-8 -*-
"""Менялся ли voVer при переозвучке (кеш-бастинг аудио в движке)."""
import re
import subprocess

for rev in ('27b54e4', '66522f3', '73d0a4c', 'ed79e83', 'b8de71b'):
    r = subprocess.run(['git', 'show', '%s:vn/content.js' % rev], capture_output=True, text=True)
    if r.returncode:
        print(rev, 'нет content.js')
        continue
    m = re.search(r'"voVer":\s*(\d+)', r.stdout)
    print(rev, '-> voVer', m.group(1) if m else 'н/д')
