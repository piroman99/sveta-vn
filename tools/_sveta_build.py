#!/usr/bin/env python3
"""Сборка vn/content.js для «Обычного дня Светы» из assets/script.txt.

    python3 tools/_sveta_build.py

Читает:
  assets/script.txt   — узлы (# node: id | Название | кадр) и страницы (пустая строка = новая страница)
  data/frames.json    — ключ кадра = имя файла в _frames/<имя>_0.png
Пишет:
  vn/img/<имя>.webp   — кадры (пересжимаются только если исходник новее)
  vn/content.js       — контент в схеме движка «Зарянки»

Движок (app.js/style.css/index.html) скопирован из novella/zaryanka/vn2 и не правится.
"""
import json
import hashlib
import os
import re
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # novella/sveta
sys.path.insert(0, os.path.dirname(ROOT))         # novella/ — общий модуль версии
import _vn_cache as _cache                        # noqa: E402
import _vn_seo as _seo                            # noqa: E402
SEO_KEY = 'obyknovennyy-den'                      # папка на sveta1996.ru
SCRIPT = os.path.join(ROOT, 'assets', 'script.txt')
FRAMES = os.path.join(ROOT, 'data', 'frames.json')
SRC = os.path.join(ROOT, '_frames')
MUSDIR = os.path.join(ROOT, 'assets', 'music')
VN = os.path.join(ROOT, 'vn')
IMG = os.path.join(VN, 'img')
AUD = os.path.join(VN, 'audio')
MEDIA = os.path.join(VN, 'media')
TEASER = os.path.join(ROOT, 'out', 'sveta_teaser_v2.mp4')
VO_PLAN = os.path.join(ROOT, 'data', 'vo_plan.json')
VO_MAN = os.path.join(ROOT, '_vo', 'manifest.json')
VO_MP3 = os.path.join(ROOT, '_vo', 'mp3')
VOAUD = os.path.join(AUD, 'vo')

# Подъём яркости кадра НА СБОРКЕ (мастер в _frames не трогаем): множитель в том виде,
# в каком он показан Ивану на снимке игры. Ключ — имя кадра из data/frames.json.
# Решение его, 2026-12-01: вечерний салон «поехала стоя» — вариант C (+20 %).
# Его правка 2026-12-02: «в первом кадре с троллейбусом сделать потемнее» — это половина
# пятого в конце октября, уже сумерки, а мастер читался днём. Гасим до 0.82.
BRIGHT = {'f03a_tram_ride_evening': 1.20, 'f03a_tram_street': 0.82}
BRIGHT_STAMP = os.path.join(SRC, '.bright.json')   # кэш «какой коэффициент уже впечён»

TITLE = 'ОБЫЧНЫЙ ДЕНЬ СВЕТЫ'
EPISODE = ''            # «Эпизод 1 · «Утро»» убрано 2026-11-29: произведение закончено,
                        # делений на эпизоды в титрах и на заставке нет
BYLINE = 'Москва, 1996'
CREDITS = [
    {'h': 'Над новеллой работали',
     'rows': ['Иван Карпухин · piroman99', 'nanobot 🐈'],
     'notes': ['Отбор кадров и решений — Иван; текст, кадры и сборка — nanobot']},
    # Его слово 2026-12-02: «Екатерина Сенина — она смотрела и полезные советы давала»,
    # затем «и Пётр Паламарчук тоже давал полезные советы». Должности и роли НЕ выдумываем
    # (запрет в USER.md): только имя + что именно человек делал, по словам Ивана.
    {'h': 'Помощь',
     'rows': ['Екатерина Сенина · Пётр Паламарчук'],
     'notes': ['Смотрели и давали полезные советы']},
    {'h': 'Кадры и музыка',
     'rows': ['Иллюстрации|gpt-image-2', 'Тема|lyria-3-5'],
     'notes': ['Кадры 16:9 по промптам из data/frames.json; тема одна на всю новеллу']},
    {'h': 'Сделано на',
     'rows': ['Движок|«Зарянка» · веб-новелла'],
     'notes': ['Москва, октябрь 1996. Все персонажи вымышлены.']},
    {'h': 'Лицензия',
     'rows': ['MIT'],
     'notes': ['© 2026 Иван Карпухин (Ivan S. Karpoukhin)']},
]


def repo_url():
    """Ссылка на репо — из git remote, не по памяти."""
    try:
        out = subprocess.run(['git', '-C', ROOT, 'remote', 'get-url', 'origin'],
                             capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return ''
    if out.startswith('git@github.com:'):
        out = 'https://github.com/' + out[len('git@github.com:'):]
    return out[:-4] if out.endswith('.git') else out


def parse_script(path):
    nodes = []
    cur = None
    buf = []
    music = []          # [(ключ, файл)] из строк "# music: ключ | файл.mp3"
    state = {'bg': None}

    def flush():
        nonlocal buf
        text = '\n'.join(buf).strip()
        if cur is not None and text:
            cur['pages'].append({'tx': text, 'bg': state['bg']})
        buf = []

    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            line = raw.rstrip('\n')
            if line.startswith('#'):
                body = line.lstrip('#').strip()
                if body.startswith('node:'):
                    flush()
                    parts = [p.strip() for p in body[len('node:'):].split('|')]
                    if len(parts) != 3:
                        sys.exit('битая строка узла: %r' % line)
                    cur = {'id': parts[0], 'label': parts[1], 'bg': parts[2], 'pages': []}
                    nodes.append(cur)
                    state['bg'] = None      # @bg живёт до следующего @bg, но не через узел
                elif body.startswith('music:'):
                    parts = [p.strip() for p in body[len('music:'):].split('|')]
                    if len(parts) != 2:
                        sys.exit('битая строка музыки: %r' % line)
                    music.append((parts[0], parts[1]))
                continue
            if line.strip().startswith('@bg '):
                flush()
                state['bg'] = line.strip()[4:].strip()
                continue
            if not line.strip():
                flush()
                continue
            buf.append(line)
    flush()
    return nodes, music


def ensure_music(key, fname):
    """assets/music/<fname> -> vn/audio/<fname>. Возвращает путь для content.js
    или None, если файла нет (тогда музыка просто не включается)."""
    src = os.path.join(MUSDIR, fname)
    if not os.path.exists(src):
        print('  музыка %-20s нет файла assets/music/%s — пропускаю' % (key, fname))
        return None
    os.makedirs(AUD, exist_ok=True)
    dst = os.path.join(AUD, fname)
    if not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst):
        with open(src, 'rb') as fi, open(dst, 'wb') as fo:
            fo.write(fi.read())
        print('  музыка %-20s %s -> %.2f МБ' % (key, fname, os.path.getsize(dst) / 1048576.0))
    return 'audio/%s' % fname


def ensure_teaser():
    """out/sveta_teaser_v2.mp4 -> vn/media/teaser_v2.mp4. Возвращает путь для
    content.js (D.avm) или None, если тизера ещё нет — тогда кнопки «Тизер» скрыты."""
    if not os.path.exists(TEASER):
        print('  тизер — нет файла out/%s, кнопки скрыты' % os.path.basename(TEASER))
        return None
    os.makedirs(MEDIA, exist_ok=True)
    dst = os.path.join(MEDIA, 'teaser_v2.mp4')
    if not os.path.exists(dst) or os.path.getmtime(TEASER) > os.path.getmtime(dst):
        with open(TEASER, 'rb') as fi, open(dst, 'wb') as fo:
            fo.write(fi.read())
        print('  тизер %-24s -> %.2f МБ' % (os.path.basename(TEASER),
                                           os.path.getsize(dst) / 1048576.0))
    return 'media/teaser_v2.mp4'


def ensure_frame(name, frames):
    """_frames/<name>_0.png -> vn/img/<name>.webp. Возвращает имя webp без расширения
    или None, если кадр ещё не снят (узел тогда не попадает в сборку)."""
    src = os.path.join(SRC, '%s_0.png' % name)
    if name not in frames:
        sys.exit('кадра %s нет в data/frames.json' % name)
    if not os.path.exists(src):
        return None
    dst = os.path.join(IMG, name + '.webp')
    k = BRIGHT.get(name, 1.0)
    # Грабля 2026-12-02: кэш был только по mtime мастера, поэтому правка BRIGHT молча
    # не перепекала кадр. Теперь коэффициент — часть ключа кэша (_frames/.bright.json).
    prev = _bright_prev().get(name)
    stale = (not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst)
             or (prev is None and abs(k - 1.0) > 1e-6)
             or (prev is not None and abs(prev - k) > 1e-6))
    if stale:
        im = Image.open(src).convert('RGB')
        if abs(k - 1.0) > 1e-6:
            from PIL import ImageEnhance
            im = ImageEnhance.Brightness(im).enhance(k)
        im.save(dst, 'WEBP', quality=90, method=5)
        _bright_save(name, k)
        print('  кадр %-24s %dx%d%s -> %.0f КБ' % (name, im.width, im.height,
                                                    ('  яркость x%.2f' % k) if abs(k - 1.0) > 1e-6 else '',
                                                    os.path.getsize(dst) / 1024))
    return name


def _bright_prev():
    try:
        with open(BRIGHT_STAMP, encoding='utf-8') as fh:
            return json.load(fh)
    except Exception:
        return {}


def _bright_save(name, k):
    d = _bright_prev()
    d[name] = k
    with open(BRIGHT_STAMP, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, indent=1, sort_keys=True)


def _md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def ensure_vo():
    """data/vo_plan.json + _vo/manifest.json + _vo/mp3 -> {(узел, стр): (vo, vwho)}.

    Озвучка постраничная: обычно один файл, но на странице с репликой их два-три
    (закадр + персонаж), тогда vo/vwho — списки, движок играет их подряд.
    Страница попадает в озвучку только если готовы ВСЕ её сегменты: половина
    реплики хуже тишины. Возвращает (карта, voVer).
    """
    if not (os.path.exists(VO_PLAN) and os.path.exists(VO_MAN)):
        return {}, 0
    plan = json.load(open(VO_PLAN, encoding='utf-8'))
    man = json.load(open(VO_MAN, encoding='utf-8'))
    os.makedirs(VOAUD, exist_ok=True)
    out = {}
    sigs = {}
    missing = 0
    for rec in plan['pages']:
        vo, who, ok = [], [], True
        sig = []
        for k, seg in enumerate(rec['segs']):
            key = '%s_%02d_%d' % (rec['node'], rec['p'], k)
            m = man.get(key)
            if not m:
                ok = False
                missing += 1
                break
            dst = os.path.join(VOAUD, key + '.mp3')
            src = os.path.join(VO_MP3, os.path.splitext(m['file'])[0] + '.mp3')
            if os.path.exists(src):
                # Сравнение по содержимому, не по mtime: mtime-проверка один раз
                # уже пропустила подмену mp3 старой раскладкой (2026-12-05).
                same = (os.path.exists(dst)
                        and os.path.getsize(dst) == os.path.getsize(src)
                        and _md5(dst) == _md5(src))
                if not same:
                    with open(src, 'rb') as fi, open(dst, 'wb') as fo:
                        fo.write(fi.read())
                    if os.path.exists(dst):
                        print('  mp3 %-18s перезаписан по содержимому' % key)
            elif not os.path.exists(dst):
                # _vo/mp3 — промежуточный каталог (в git не едет); в репо живёт
                # готовая копия vn/audio/vo, её и считаем достаточной
                ok = False
                missing += 1
                break
            vo.append('audio/vo/%s.mp3' % key)
            who.append(seg['role'])
            sig.append('%s:%s:%s' % (key, m.get('sha', ''), _md5(dst)[:8]))
        if not ok:
            continue
        out[(rec['node'], rec['p'])] = (vo[0] if len(vo) == 1 else vo,
                                        who[0] if len(who) == 1 else who)
        sigs[(rec['node'], rec['p'])] = ','.join(sig)
    # voVer двигает URL аудио (?v=...): в хеш идёт sha каждого сегмента, а не
    # только имя файла — имена при переозвучке не меняются, из-за чего браузер
    # держал старый mp3 и «правок в озвучке не слышно» (нашёл 2026-12-01).
    ver = 0
    if sigs:
        h = hashlib.md5()
        for k in sorted(sigs):
            h.update(('%s|%s' % (k, sigs[k])).encode('utf-8'))
        ver = int(h.hexdigest()[:8], 16)
    print('  озвучка %-20s страниц %d из %d%s'
          % ('', len(out), len(plan['pages']),
             ', не хватает сегментов: %d' % missing if missing else ''))
    return out, ver


def main():
    os.makedirs(IMG, exist_ok=True)
    nodes, music = parse_script(SCRIPT)
    if not nodes:
        sys.exit('в script.txt нет ни одного узла')
    frames = json.load(open(FRAMES, encoding='utf-8'))

    music_map = {}
    for key, fname in music:
        rel = ensure_music(key, fname)
        if rel:
            music_map[key] = rel
    music_key = list(music_map)[0] if music_map else None
    teaser = ensure_teaser()
    vo, vo_ver = ensure_vo()

    out_nodes = []
    total = 0
    skipped = []
    chapters = []
    for nd in nodes:
        bg = ensure_frame(nd['bg'], frames)
        if bg is None:
            skipped.append(nd)
            continue
        pages = []
        for pi, page in enumerate(nd['pages']):
            out = {'tx': page['tx']}
            if page['bg']:
                pbg = ensure_frame(page['bg'], frames)
                if pbg is None:
                    sys.exit('кадр страницы %s не снят' % page['bg'])
                out['bg'] = 'img/%s.webp' % pbg
            v = vo.get((nd['id'], pi))
            if v:
                out['vo'], out['vwho'] = v
            pages.append(out)
        total += len(pages)
        out_nodes.append({'id': nd['id'], 't': 'scene', 'label': nd['label'],
                          'music': music_key,
                          'bg': 'img/%s.webp' % bg, 'pages': pages})
        chapters.append({'t': nd['label'], 'items': [[nd['id'], '']]})

    data = {
        'title': TITLE,
        'story': 'sveta',
        'episode': EPISODE,
        'byline': BYLINE,
        'credits': CREDITS,
        'voVer': vo_ver,
        'avm': teaser or '',
        'music': music_map,
        'chars': {},
        'chapters': chapters,
        'nodes': out_nodes,
        'qr': 'img/qr_repo.png' if os.path.exists(os.path.join(IMG, 'qr_repo.png')) else '',
        'qrUrl': repo_url(),
        'qrNote': 'Исходники новеллы — по коду',
    }
    body = json.dumps(data, ensure_ascii=False, indent=1)
    ver = _cache.build_ver(VN, data, body)
    data['ver'] = ver
    body = json.dumps(data, ensure_ascii=False, indent=1)
    with open(os.path.join(VN, 'content.js'), 'w', encoding='utf-8') as fh:
        fh.write('// Сгенерировано tools/_sveta_build.py — не править вручную.\n')
        fh.write('window.VN = ')
        fh.write(body)
        fh.write(';\n')
    _cache.stamp_index(VN, ver)
    _seo.apply(VN, SEO_KEY)
    print('content.js -> %d узлов / %d страниц' % (len(out_nodes), total))
    if music_map:
        print('  музыка: %s (%s)' % (music_key, ', '.join(music_map.values())))
    for nd in out_nodes:
        print('  %-10s %-12s %2d стр.  %s' % (nd['id'], nd['label'], len(nd['pages']), nd['bg']))
    if skipped:
        print('отложено (кадр не снят): %s' % ', '.join(
            '%s (%d стр.)' % (s['id'], len(s['pages'])) for s in skipped))


if __name__ == '__main__':
    main()
