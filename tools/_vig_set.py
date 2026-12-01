# -*- coding: utf-8 -*-
"""Переключить виньетку в движке «Светы»: python3 tools/_vig_set.py 0.55 0.5

Первый аргумент — низ (linear-gradient), второй — радиал. Нужно для замеров
и для возврата значений; печатает, что стало в файле.
"""
import re
import sys

p = 'vn/style.css'
low = sys.argv[1]
rad = sys.argv[2] if len(sys.argv) > 2 else None
s = open(p, encoding='utf-8').read()
s2 = re.sub(r'linear-gradient\(to top, rgba\(0,0,0,\.[0-9]+\), transparent 35%\)',
            'linear-gradient(to top, rgba(0,0,0,%s), transparent 35%%)' % low, s)
if rad:
    s2 = re.sub(r'transparent 55%, rgba\(0,0,0,\.[0-9]+\) 100%\)',
                'transparent 55%%, rgba(0,0,0,%s) 100%%)' % rad, s2)
open(p, 'w', encoding='utf-8').write(s2)
i = s2.find('#vignette{')
print(s2[i:i + 230])
