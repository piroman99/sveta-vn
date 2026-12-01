# -*- coding: utf-8 -*-
"""Сверка «текст страницы в сборке» ↔ «текст сегментов в vo_plan.json».

    python3 tools/_vo_vs_text.py            # все узлы, печатает только расхождения
    python3 tools/_vo_vs_text.py vecher     # один узел, печатает всё

Нужна после любой резки/правки script.txt: ключ озвучки — (узел, номер страницы),
поэтому вставка страницы сдвигает чужие mp3 и молча ставит не ту реплику.

Грабля: текст страницы в content.js лежит в ключе `tx`, а не `text` — прежняя
версия проверки читала `text`, получала пустую строку и печатала «РАСХОЖДЕНИЕ»
на каждой странице, то есть не проверяла ничего.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SV = os.path.dirname(HERE)
src = open(os.path.join(SV, 'vn', 'content.js'), encoding='utf-8').read()
data = json.loads(src.split('window.VN = ', 1)[1].rsplit(';', 1)[0])
plan = json.load(open(os.path.join(SV, 'data', 'vo_plan.json'), encoding='utf-8'))
bykey = {(r['node'], r['p']): r for r in plan['pages']}

only = sys.argv[1] if len(sys.argv) > 1 else None
bad = 0
n = 0
for nd in data['nodes']:
    if only and nd.get('id') != only:
        continue
    for i, pg in enumerate(nd['pages']):
        n += 1
        tx = (pg.get('tx') or '').strip()
        rec = bykey.get((nd['id'], i))
        if not rec:
            print('[%s %d] нет записи в плане: %s' % (nd['id'], i, tx[:60]))
            bad += 1
            continue
        seg = ' '.join(s['text'] for s in rec['segs'])
        seg = ' '.join(s['text'] for s in rec['segs']).strip()
        # ёлочки и тире в плане расходятся с текстом намеренно (clean() для TTS)
        norm = lambda s: ''.join(ch for ch in s if ch.isalnum() or ch == ' ').lower().split()
        ok = norm(seg) == norm(tx)
        has_vo = bool(pg.get('vo'))
        if not ok:
            bad += 1
        if only or not ok or not has_vo:
            print('[%s %d] vo=%s' % (nd['id'], i, 'да' if has_vo else 'НЕТ'))
            print('   текст:', tx[:90])
            print('   план :', seg[:90])
            print('   ' + ('совпало' if ok else 'РАСХОЖДЕНИЕ'))
print('страниц %d, расхождений %d' % (n, bad))
sys.exit(1 if bad else 0)
