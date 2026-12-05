#!/usr/bin/env python3
"""Функциональная проверка шлюза 18+ на всех трёх сборках.

    python3 tools/_age_check.py

Проверяет числами (не на глаз):
 1. локально без ?age=1 шлюз НЕ появляется (иначе все снимки движка станут серыми);
 2. ?age=1 — шлюз есть, тексты маркировки на месте, знак «18+» виден;
 3. «Мне исполнилось 18» закрывает шлюз и запоминает сессию: повторный заход
    в ТУ ЖЕ вкладку шлюза не показывает;
 4. новая сессия (чистый sessionStorage) — шлюз спрашивает снова;
 5. «Мне ещё нет 18» ведёт на заглушку, карты открываются, «я нажал не туда»
    возвращает на маркировку, игра при этом закрыта (stage не виден);
 6. meta rating / age-rating в index.html, js-ошибок 0.
"""
import functools
import http.server
import os
import socketserver
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(WS, 'novella', 'zaryanka', 'tools'))
from _cdp import Browser                                          # noqa: E402

BUILDS = [('Света', 'novella/sveta', 'vn'),
          ('Выходной', 'novella/sveta_stories', 'vn'),
          ('Осталась', 'novella/sveta_stories', 'vn2')]
ok = fail = 0


def check(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  ok   %s' % name)
    else:
        fail += 1
        print('  FAIL %s %s' % (name, extra))


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0),
                                      functools.partial(H, directory=WS))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
PORT = srv.server_address[1]

b = Browser(1600, 1043)
b2 = Browser(1600, 1043)   # «новая вкладка»: своя sessionStorage, шлюз там не проходили
try:
    for label, proj, folder in BUILDS:
        base = 'http://127.0.0.1:%d/%s/%s/index.html' % (PORT, proj, folder)
        print('\n== %s (%s/%s)' % (label, proj, folder))

        html = open(os.path.join(WS, proj, folder, 'index.html'), encoding='utf-8').read()
        check('meta name="rating"', 'name="rating" content="RTA-' in html)
        check('meta name="age-rating"', 'name="age-rating" content="18+"' in html)
        check('age.js подключён до app.js',
              html.find('src="age.js"') < html.find('src="app.js"')
              and 'src="age.js"' in html)

        # 1. локально без ?age= шлюза нет
        b.navigate(base + '?instant=1&auto=0&music=0&voice=0', wait=1.0)
        check('без ?age= шлюза нет (локально)', b.js('!document.getElementById("agegate")'))
        # 2. ?age=1 — маркировка
        b.navigate(base + '?age=1&instant=1&auto=0&music=0&voice=0', wait=1.0)
        check('шлюз появился', b.js('!!document.getElementById("agegate")'))
        badge = b.js('(document.querySelector(".ag-badge")||{}).textContent')
        check('знак 18+', badge == '18+', repr(badge))
        warn = b.js('(document.querySelector(".ag-warn")||{}).textContent') or ''
        check('описание содержания', 'табака' in warn and 'алкоголя' in warn, warn[:60])
        warn2 = b.js('(document.querySelector(".ag-warn2")||{}).textContent') or ''
        check('«не для лиц, не достигших 18»', 'не достигших 18' in warn2, warn2[:60])
        check('сцена скрыта под шлюзом',
              b.js('getComputedStyle(document.getElementById("stage")).visibility') == 'hidden')
        check('заглушка спрятана', b.js('document.getElementById("ag-kid").classList.contains("ag-hide")'))

        # 5. «мне нет 18» → заглушка, карты, возврат
        b.js('document.getElementById("ag-no").click()')
        check('заглушка открылась', b.js('!document.getElementById("ag-kid").classList.contains("ag-hide")'))
        b.js('Array.from(document.querySelectorAll(".agc")).forEach(function(c){c.click()})')
        check('карты открываются', b.js('document.querySelectorAll(".agc.flip").length') == 3)
        check('вердикт сменился',
              b.js('document.getElementById("ag-verdict").textContent') != 'Карты ждут. Тяните любую.')
        b.js('document.getElementById("ag-back").click()')
        check('«не туда» возвращает на маркировку',
              b.js('!document.getElementById("ag-main").classList.contains("ag-hide")'))

        # 3–4. память сессии проверяем в режиме ?age=2 (ведёт себя как на сайте)
        #      sessionStorage у одной вкладки общий для всего origin, а сборки
        #      живут на одном порту — перед сменой сборки чистим память сами.
        b.navigate(base + '?age=0', wait=0.6)
        b.js('sessionStorage.clear()')
        b.navigate(base + '?age=2&instant=1&auto=0&music=0&voice=0', wait=1.0)
        check('первый заход в вкладку — шлюз есть',
              b.js('!!document.getElementById("agegate")'))
        b.js('document.getElementById("ag-yes").click()')
        b.wait_js('!document.getElementById("agegate")', timeout=5)
        check('шлюз закрыт по кнопке', b.js('!document.getElementById("agegate")'))
        check('сцена снова видна',
              b.js('getComputedStyle(document.getElementById("stage")).visibility') != 'hidden')
        check('сессия запомнена', b.js('sessionStorage.getItem("sveta.age.v1")') == 'ok')
        b.navigate(base + '?age=2&instant=1&auto=0&music=0&voice=0', wait=1.0)
        check('повторный заход в ту же вкладку — без шлюза',
              b.js('!document.getElementById("agegate")'))

        # 5. другая вкладка (своя sessionStorage) — спрашивает снова
        b2.navigate(base + '?age=2&instant=1&auto=0&music=0&voice=0', wait=1.0)
        check('новая вкладка — шлюз снова',
              b2.js('!!document.getElementById("agegate")'))

        errs = [e for e in b.errors() if 'agegate' in e or 'age.js' in e or 'EXC' in e]
        check('js-ошибок нет', len(errs) == 0, str(errs[:2]))
finally:
    b.close()
    b2.close()
    srv.shutdown()

print('\n%d ok / %d FAIL' % (ok, fail))
sys.exit(1 if fail else 0)
