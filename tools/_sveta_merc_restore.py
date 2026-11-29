#!/usr/bin/env python3
"""Возврат прежнего кадра «мерс у клуба» (слово Ивана 2026-11-29):
кадр внутри купе он не принял — «стал праворульным, Света сидит сзади»,
в старом кадре и куртка, и посадка нормальные.

    python3 tools/_sveta_merc_restore.py

1. текущий (купе) _frames/f06_club_merc_0.png -> _frames/_rejected/f06_club_merc_0_coupe.png
2. _frames/_rejected/f06_club_merc_0.png (седан) -> _frames/f06_club_merc_0.png
3. в data/frames.json возвращается прежний промпт (седан, правая задняя дверь)
4. vn/img/f06_club_merc.webp удаляется — сборка пересожмёт из вернувшегося исходника
5. отметки в _frames/_rejected/REJECTED.md
"""
import json
import os
import shutil
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REJ = os.path.join(ROOT, '_frames', '_rejected')
NOTE = os.path.join(REJ, 'REJECTED.md')
CUR = os.path.join(ROOT, '_frames', 'f06_club_merc_0.png')
OLD = os.path.join(REJ, 'f06_club_merc_0.png')
COUPE = os.path.join(REJ, 'f06_club_merc_0_coupe.png')
FRAMES = os.path.join(ROOT, 'data', 'frames.json')
WEBP = os.path.join(ROOT, 'vn', 'img', 'f06_club_merc.webp')

OLD_PROMPT = ("Москва, 1996, поздний вечер, темно, после дождя. Широкий горизонтальный кадр 16:9. "
              "У тротуара перед входом в ночной клуб стоит чёрный «мерседес» середины девяностых: "
              "длинный тяжёлый седан, широкая блестящая хромированная решётка радиатора, "
              "прямоугольные фары, тонированные стёкла, хром по борту. Машина стоит носом вправо, "
              "правым бортом к тротуару. Правая задняя дверь открыта настежь, из салона на мокрый "
              "асфальт падает тёплый жёлтый свет. Над машиной в кадре — розовая светящаяся "
              "вывеска-короб без букв, её свет ложится на крышу и капот. Тротуар мокрый, в лужах "
              "дрожат отражения розового и жёлтого. Позади у стены — металлическая пожарная "
              "лестница. Людей в кадре нет, ни одного человека. Композиция сбоку, три четверти, "
              "вертикали здания ровные, горизонт горизонтален. Ночной свет: холодный синий вечер "
              "и тёплые розовые пятна от вывески. Никаких букв, надписей и водяных знаков.")


def main():
    assert os.path.exists(CUR), 'нет текущего кадра'
    assert os.path.exists(OLD), 'нет старого кадра в _rejected'
    if os.path.exists(COUPE):
        os.remove(COUPE)
    shutil.move(CUR, COUPE)
    shutil.copy2(OLD, CUR)
    os.remove(OLD)
    print('кадр вернулся: %s (%d Б)' % (CUR, os.path.getsize(CUR)))

    d = json.load(open(FRAMES, encoding='utf-8'))
    d['f06_club_merc']['ru'] = OLD_PROMPT
    with open(FRAMES, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print('промпт f06_club_merc: седан, правая задняя дверь')

    if os.path.exists(WEBP):
        os.remove(WEBP)
        print('webp удалён — пересоберётся')

    txt = open(NOTE, encoding='utf-8').read()
    txt = txt.replace(
        '| `f06_club_merc_0.png` | седан с открытой задней дверью; Иван: «мерс сломан, пусть будет купе» и дверь нужна правая пассажирская, не задняя | 2026-11-29 |',
        '| `f06_club_merc_0_coupe.png` | купе с правой передней дверью: Иван 2026-11-29 — «стал праворульным, Света сидит сзади», кадр внутри мерса менять не надо было | %s |'
        % time.strftime('%Y-%m-%d'))
    open(NOTE, 'w', encoding='utf-8').write(txt)
    print('REJECTED.md обновлён')


if __name__ == '__main__':
    main()
