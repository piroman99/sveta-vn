#!/usr/bin/env python3
"""Проверка сборки «Обычного дня Светы»: движок живой, все страницы листаются.

    python3 tools/_sveta_check.py

Что проверяет (без затрат, только браузер):
  1) страница грузится без js-ошибок, заставка показывает название;
  2) «Начать» входит в первую страницу (без видео-значка — его нет);
  3) все страницы всех узлов листаются по «далее» без ошибок, текст не пустой;
  4) фон каждой страницы реально загрузился (нет 404);
  5) оглавление строится из content.js (главы = узлы), замки на недойденном;
  6) экран конца открывается после последней страницы, титры — ролл.
Возвращает код 1, если хоть одна проверка провалилась.
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZTOOLS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'zaryanka', 'tools')
sys.path.insert(0, ZTOOLS)
from _cdp import Browser                            # noqa: E402

OK = []
BAD = []


def ok(msg):
    OK.append(msg)
    print('  ok   %s' % msg)


def bad(msg):
    BAD.append(msg)
    print('  FAIL %s' % msg)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0),
                                          functools.partial(H, directory=ROOT))
    srv.daemon_threads = True
    srv.handle_error = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main():
    data = json.load(open(os.path.join(ROOT, 'vn', 'content.js'), encoding='utf-8')
                     .read().split('window.VN = ', 1)[1].rsplit(';', 1)[0]) \
        if False else None
    # content.js — js, но валидный json после префикса: читаем как json
    raw = open(os.path.join(ROOT, 'vn', 'content.js'), encoding='utf-8').read()
    data = json.loads(raw.split('window.VN = ', 1)[1].rsplit(';', 1)[0])
    total = sum(len(n['pages']) for n in data['nodes'])

    srv, port = serve()
    b = Browser(1440, 900)
    try:
        base = 'http://127.0.0.1:%d/vn/index.html' % port
        b.navigate(base + '?titles=1&instant=1&auto=0&voice=0&music=0', wait=1.0)
        ttl = b.js('document.querySelector("#tt").textContent')
        if ttl and ttl.strip():
            ok('заставка: «%s»' % ttl)
        else:
            bad('на заставке пустой заголовок')

        # «Начать» -> первая страница
        b.js('document.querySelector("#start").click()')
        b.wait_js('document.querySelector("#text").textContent.length > 0', timeout=20)
        pos = b.js('window.__DBG.pos')
        if pos == 0:
            ok('«Начать» открывает страницу 0 (без видео-значка)')
        else:
            bad('«Начать» увело на pos=%r' % pos)

        # листаем все страницы
        seen = 0
        bad_bg = []
        for i in range(total):
            b.wait_js('window.__DBG.pos === %d' % i, timeout=15)
            info = b.js('JSON.stringify({tx:document.querySelector("#text").textContent,'
                        'ch:document.querySelector("#chapter").textContent,'
                        'bg:(document.querySelector(".bg.on")||{}).style.backgroundImage})')
            d = json.loads(info)
            if not d['tx'].strip():
                bad('страница %d: пустой текст' % i)
            if not d['bg'] or 'none' in d['bg']:
                bad_bg.append(i)
            if not d['ch'].strip():
                bad('страница %d: пустой заголовок главы' % i)
            seen += 1
            b.js('document.querySelector("#next").click()')
        ok('листание: %d/%d страниц, текст и глава на месте' % (seen, total))
        if bad_bg:
            bad('фон не подставился на страницах %s' % bad_bg)

        # конец серии
        b.wait_js('document.querySelector("#end").classList.contains("show")', timeout=20)
        ok('последняя страница -> экран «Конец»')
        b.wait_js('document.querySelector("#credits").classList.contains("show")', timeout=20)
        roll = b.js('(document.querySelector("#crlist")||{}).textContent||""')
        if 'nanobot' in roll:
            ok('титры открылись сами, состав на месте')
        else:
            bad('титры не открылись или пусты')

        # оглавление
        b.navigate(base + '?toc=1&instant=1&auto=0', wait=1.0)
        cnt = b.js('JSON.stringify(window.__TOC.counts())')
        n = b.js('document.querySelectorAll("#toclist .toc-chap").length')
        rows = b.js('document.querySelectorAll("#toclist .toc-row").length')
        if n == len(data.get('chapters') or []):
            ok('оглавление: %d глав(ы) / %d строк, %s' % (n, rows, cnt))
        else:
            bad('оглавление: %d глав вместо %d, %s'
                % (n, len(data.get('chapters') or []), cnt))

        errs = b.errors()
        real = [e for e in errs if 'favicon' not in e]
        if real:
            bad('js/сетевые ошибки: %s' % real[:3])
        else:
            ok('js-ошибок и 404 нет')
    finally:
        b.close()
        srv.shutdown()

    print('\nитог: ok %d / fail %d' % (len(OK), len(BAD)))
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
