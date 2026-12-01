import json, sys
d = json.load(open('data/vo_plan.json', encoding='utf-8'))
pages = d['pages']
print('всего страниц в vo_plan:', len(pages))
want = sys.argv[1] if len(sys.argv) > 1 else 'vecher'
for i, p in enumerate(pages):
    key = p.get('node') or p.get('id') or ''
    if want in str(key) or want in str(p.get('page', '')):
        segs = p.get('segments') or p.get('segs') or []
        print(i, key, 'segs=%d' % len(segs))
        for s in segs:
            t = s.get('text') if isinstance(s, dict) else str(s)
            print('   -', len(t), t[:90].replace('\n', ' '))
