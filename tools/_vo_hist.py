# -*- coding: utf-8 -*-
"""История переозвучки: сравнить dur/text в _vo/manifest.json по коммитам."""
import json
import subprocess

KEYS = ('doroga_01_0', 'doroga_04_0', 'vecher_01_0', 'vecher_03_0', 'klub_01_0')


def show(rev):
    r = subprocess.run(['git', 'show', '%s:_vo/manifest.json' % rev], capture_output=True, text=True)
    if r.returncode:
        print(rev, 'нет манифеста:', r.stderr.strip()[:100])
        return
    m = json.loads(r.stdout)
    print('===', rev)
    for k in KEYS:
        v = m.get(k)
        if not v:
            print(' ', k, 'MISSING')
            continue
        print(' ', k, 'dur=%.2f' % v['dur'], 'sha=%s' % v.get('sha', '?'))
        print('    ', v['text'][:100])


for rev in ('ed79e83', 'b8de71b', 'HEAD'):
    show(rev)
