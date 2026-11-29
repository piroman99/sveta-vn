#!/usr/bin/env python3
"""Дописать абзац в STATUS.md (кириллица из файла, не из командной строки)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TXT = os.path.join(ROOT, 'STATUS.md')

BLOCK = """
- **«Мерс у клуба» — вернулся прежний кадр (2026-11-29, коммит `859faac`):** купе с правой
  передней дверью Иван не принял — «стал праворульным, Света сидит сзади», кадр внутри мерса
  менять не надо было. `tools/_sveta_merc_restore.py`: купе → `_frames/_rejected/f06_club_merc_0_coupe.png`
  (с причиной в `REJECTED.md`), старый седан с открытой правой задней дверью → `_frames/f06_club_merc_0.png`,
  промпт в `data/frames.json` — прежний. Пересборка 11 глав / 82 страницы, `_sveta_check.py` 18/18,
  `_sveta_pages_all.py` 19/19, Pages сверен побайтово.
  **Открытый вопрос — только по слову Ивана:** в тексте/озвучке осталась строка «Он открыл ей правую
  дверь» (правка «правая ПЕРЕДНЯЯ»), а на кадре дверь задняя. Текст и озвучку не трогаю:
  переозвучка = деньги.
"""

txt = open(TXT, encoding='utf-8').read().rstrip('\n')
open(TXT, 'w', encoding='utf-8').write(txt + '\n' + BLOCK)
print('STATUS.md: +%d символов' % len(BLOCK))
