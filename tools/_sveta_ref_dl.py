#!/usr/bin/env python3
"""Скачать референс-фото (Wikimedia) с докачкой по Range.

    python3 _sveta_ref_dl.py <url> <out.jpg>

Прокси песочницы иногда обрезает крупные ответы (rc=28, файл недокачан),
поэтому тянем кусками по 256 КБ через заголовок Range и проверяем,
что итоговый размер совпал с Content-Range.
"""
import os
import sys
import time
import urllib.error
import urllib.request

CHUNK = 256 * 1024
UA = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/141.0.0.0 Safari/537.36')


def fetch(url, out):
    total = None
    got = 0
    if os.path.exists(out):
        got = os.path.getsize(out)
    for attempt in range(60):
        headers = {'User-Agent': UA, 'Accept': 'image/avif,image/webp,image/*,*/*;q=0.8',
                   'Accept-Language': 'ru,en;q=0.8',
                   'Referer': 'https://commons.wikimedia.org/'}
        if got:
            headers['Range'] = 'bytes=%d-' % got
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                if total is None:
                    cr = r.headers.get('Content-Range')
                    if cr and '/' in cr:
                        total = int(cr.rsplit('/', 1)[1])
                    elif r.headers.get('Content-Length'):
                        total = got + int(r.headers['Content-Length'])
                while True:
                    buf = r.read(CHUNK)
                    if not buf:
                        break
                    with open(out, 'ab') as fh:
                        fh.write(buf)
                    got += len(buf)
                    if total and got >= total:
                        break
        except urllib.error.HTTPError as e:
            print('  попытка %d: HTTP %s (есть %d)' % (attempt + 1, e.code, got))
            if e.code in (400, 403, 404, 429):
                break
            time.sleep(2.0)
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            print('  попытка %d: %s (есть %d%s)' % (
                attempt + 1, e, got, '/%d' % total if total else ''))
            time.sleep(1.5)
        if total and got >= total:
            break
        if not total and got:
            break
    size = os.path.getsize(out) if os.path.exists(out) else 0
    print('%s: %d Б (ожидалось %s)' % (out, size, total if total else '?'))
    if total and size != total:
        sys.exit('недокачано: %d из %d' % (size, total))
    return size


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if os.path.exists(sys.argv[2]):
        os.remove(sys.argv[2])
    fetch(sys.argv[1], sys.argv[2])
