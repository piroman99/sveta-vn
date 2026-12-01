# -*- coding: utf-8 -*-
"""Что браузер реально видит в #vignette: вычисленный background и геометрия.

Снимки с виньеткой и без неё вышли одинаковыми, значит надо смотреть не на файл
style.css, а на вычисленный стиль в живом движке.
"""
import functools
import http.server
import os
import socketserver
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZTOOLS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'zaryanka', 'tools')
sys.path.insert(0, ZTOOLS)
from _cdp import Browser  # noqa: E402


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def serve():
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0),
                                          functools.partial(H, directory=ROOT))
    srv.daemon_threads = True
    srv.handle_error = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main():
    srv, port = serve()
    url = 'http://127.0.0.1:%d/vn/index.html?node=5&page=3&instant=1&auto=0&text=1&voice=0&music=0' % port
    b = Browser(1600, 900)
    try:
        b.navigate(url, wait=1.5)
        b.wait_js('window.VN && document.querySelector("#text").textContent.length > 0', timeout=20)
        info = b.js("""(() => {
          const v = document.querySelector('#vignette');
          if (!v) return 'НЕТ элемента #vignette';
          const cs = getComputedStyle(v);
          const r = v.getBoundingClientRect();
          const sh = document.querySelector('#stage');
          const scr = sh ? getComputedStyle(sh) : null;
          return JSON.stringify({
            bg: cs.backgroundImage,
            display: cs.display, opacity: cs.opacity, zIndex: cs.zIndex,
            rect: [r.width|0, r.height|0, r.top|0, r.left|0],
            stageFilter: scr ? scr.filter : null,
            win: [innerWidth, innerHeight],
            docH: document.documentElement.clientHeight,
            stageRect: sh ? [sh.getBoundingClientRect().width|0, sh.getBoundingClientRect().height|0] : null,
            stageLeft: sh ? sh.getBoundingClientRect().left|0 : null,
            boxRect: (() => { const b = document.querySelector('#box'); if (!b) return null;
                       const r = b.getBoundingClientRect();
                       return [r.left|0, r.top|0, r.width|0, r.height|0]; })(),
            sheets: [...document.styleSheets].map(s => s.href)
          });
        })()""")
        print(info)
        errs = b.errors()
        print('js-ошибок:', len(errs))
        for e in errs[:5]:
            print(' ', e)
    finally:
        b.close()
        srv.shutdown()


main()
