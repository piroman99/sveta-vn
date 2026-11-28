#!/usr/bin/env python3
"""Архив отклонённых кадров: _frames/_rejected/<имя>_0.png + строка в REJECTED.md.

    python3 tools/_sveta_reject.py <файл.png> "почему отклонён"

Правило Ивана: кадры не удаляем, а складываем с причиной — потом видно,
почему направление бросили.
"""
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REJ = os.path.join(ROOT, '_frames', '_rejected')
NOTE = os.path.join(REJ, 'REJECTED.md')


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src = sys.argv[1]
    why = sys.argv[2]
    if not os.path.exists(src):
        sys.exit('нет файла %s' % src)
    os.makedirs(REJ, exist_ok=True)
    dst = os.path.join(REJ, os.path.basename(src))
    shutil.move(src, dst)
    new = not os.path.exists(NOTE)
    with open(NOTE, 'a', encoding='utf-8') as fh:
        if new:
            fh.write('# Отклонённые кадры «Обычного дня Светы»\n\n')
            fh.write('| файл | почему | дата |\n|---|---|---|\n')
        fh.write('| `%s` | %s | %s |\n' % (os.path.basename(src), why,
                                           time.strftime('%Y-%m-%d')))
    print('архив: %s' % dst)
    print('причина: %s' % why)


if __name__ == '__main__':
    main()
