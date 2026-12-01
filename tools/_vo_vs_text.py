import json
src = open('vn/content.js', encoding='utf-8').read()
data = json.loads(src.split('window.VN = ', 1)[1].rsplit(';', 1)[0])
plan = json.load(open('data/vo_plan.json', encoding='utf-8'))
bykey = {(r['node'], r['p']): r for r in plan['pages']}
for nd in data['nodes']:
    if nd.get('id') != 'vecher':
        continue
    for i, pg in enumerate(nd['pages']):
        rec = bykey.get(('vecher', i))
        txt = pg.get('text', '')
        print('--- стр.%d  bg=%s' % (i, pg.get('bg')))
        print('    текст:', txt[:70])
        print('    vo   :', pg.get('vo'))
        if rec:
            seg = ''.join(s['text'] for s in rec['segs'])
            print('    plan :', seg[:70])
            print('    СОВПАЛО' if seg.strip() == txt.strip() else '    РАСХОЖДЕНИЕ')
        else:
            print('    plan : (нет)')
