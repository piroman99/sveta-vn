#!/usr/bin/env python3
"""Правка Ивана 2026-11-29 (вторая итерация): он говорил про кадр ВНУТРИ салона.

    python3 tools/_sveta_merc_fix2.py

Снаружи (f06_club_merc, страница «Он открыл ей правую дверь»):
  задняя дверь не нужна -> возвращается КУПЕ с открытой ПРАВОЙ ПЕРЕДНЕЙ дверью
  (версия коммита ed79e83); седан с задней дверью уходит в _rejected.
Внутри салона (f06_car_night, глава «Машина»):
  кадр переделывать не надо было -> возвращается версия до ed79e83
  (принята 2026-11-28); новая (правый руль, Света сзади) уходит в _rejected.
"""
import hashlib
import json
import os
import shutil
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REJ = os.path.join(ROOT, '_frames', '_rejected')
NOTE = os.path.join(REJ, 'REJECTED.md')
FRAMES = os.path.join(ROOT, 'data', 'frames.json')
TODAY = time.strftime('%Y-%m-%d')


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def git_show(spec):
    p = subprocess.run(['git', 'show', spec], cwd=ROOT, capture_output=True)
    if p.returncode:
        raise SystemExit('git show %s: %s' % (spec, p.stderr.decode()[:300]))
    return p.stdout


def put(name, data):
    path = os.path.join(ROOT, '_frames', name)
    with open(path, 'wb') as fh:
        fh.write(data)
    print('  %-24s %d Б  md5 %s' % (name, len(data), md5(path)))
    return path


def reject(name, why):
    src = os.path.join(ROOT, '_frames', name)
    if not os.path.exists(src):
        print('  (нет %s — пропуск)' % name)
        return None
    dst_name = name.replace('.png', '') + '__rejected.png'
    dst = os.path.join(REJ, dst_name)
    if os.path.exists(dst):
        os.remove(dst)
    shutil.move(src, dst)
    print('  -> _rejected/%s' % dst_name)
    return dst_name


def main():
    print('1) наружный кадр: купе, правая ПЕРЕДНЯЯ дверь')
    coupe = os.path.join(REJ, 'f06_club_merc_0_coupe.png')
    data = open(coupe, 'rb').read() if os.path.exists(coupe) else git_show('ed79e83:_frames/f06_club_merc_0.png')
    ref = git_show('ed79e83:_frames/f06_club_merc_0.png')
    assert hashlib.md5(data).hexdigest() == hashlib.md5(ref).hexdigest(), 'купе не совпало с ed79e83'
    rej_merc = reject('f06_club_merc_0.png', 'снаружи задняя дверь не нужна')
    if os.path.exists(coupe):
        os.remove(coupe)
    put('f06_club_merc_0.png', data)

    print('2) кадр внутри салона: версия до ed79e83 (принята 2026-11-28)')
    inside = git_show('ed79e83^:_frames/f06_car_night_0.png')
    rej_inside = reject('f06_car_night_0.png', 'внутри салона переделывать не надо было')
    put('f06_car_night_0.png', inside)

    print('3) промпт наружного кадра -> купе')
    d = json.load(open(FRAMES, encoding='utf-8'))
    old = json.loads(git_show('ed79e83:data/frames.json').decode('utf-8'))
    d['f06_club_merc']['ru'] = old['f06_club_merc']['ru']
    with open(FRAMES, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print('  ok, %d символов' % len(d['f06_club_merc']['ru']))

    print('4) webp удалены, сборка пересожмёт')
    for n in ('f06_club_merc.webp', 'f06_car_night.webp'):
        p = os.path.join(ROOT, 'vn', 'img', n)
        if os.path.exists(p):
            os.remove(p)
            print('  -', n)

    print('5) REJECTED.md')
    txt = open(NOTE, encoding='utf-8').read()
    txt = txt.replace(
        '| `f06_club_merc_0_coupe.png` | купе с правой передней дверью: Иван 2026-11-29 — «стал праворульным, Света сидит сзади», кадр внутри мерса менять не надо было | 2026-11-29 |\n',
        '')
    rows = []
    if rej_merc:
        rows.append('| `%s` | снаружи: задняя дверь не нужна — на улице открыта правая ПЕРЕДНЯЯ (купе) | %s |'
                    % (rej_merc, TODAY))
    if rej_inside:
        rows.append('| `%s` | кадр внутри салона переснят зря: правый руль, Света сзади — вернули принятый 2026-11-28 | %s |'
                    % (rej_inside, TODAY))
    txt = txt.rstrip('\n') + '\n' + '\n'.join(rows) + '\n'
    open(NOTE, 'w', encoding='utf-8').write(txt)
    print('  ok')


if __name__ == '__main__':
    main()
