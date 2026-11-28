#!/usr/bin/env python3
"""Print prompts of the requested frames from data/frames.json."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
d = json.load(open(os.path.join(ROOT, 'data', 'frames.json'), encoding='utf-8'))
for k in sys.argv[1:]:
    v = d.get(k)
    if not v:
        print('== %s MISSING' % k)
        continue
    print('== %s | refs: %s | ar: %s' % (k, v.get('refs'), v.get('aspect_ratio')))
    print(v.get('ru'))
    print()
