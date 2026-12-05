#!/usr/bin/env python3
"""Снимки шлюза 18+ (vn/age.js): экран маркировки → заглушка с картами → карты открыты.

    python3 tools/_age_shot.py [сборка] [W] [H]

    сборка: sveta (по умолчанию) | stories | stories2
    W H:    размер окна; честный 16:9 — 1600 1043; телефон — 390 844; боком — 844 390

Открывает vn/index.html?age=1 (шлюз показан принудительно, локально он молчит)
и кладёт три PNG в _shots/age_<сборка>_<W>x<H>_{gate,kid,cards}.png.
"""
import functools
import http.server
import os
import socketserver
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # workspace
sys.path.insert(0, os.path.join(WS, 'novella', 'zaryanka', 'tools'))
from _cdp import Browser                                          # noqa: E402

BUILD = {'sveta': ('novella/sveta', 'vn', '_shots'),
         'stories': ('novella/sveta_stories', 'vn', '_shots'),
         'stories2': ('novella/sveta_stories', 'vn2', '_shots')}


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *a):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def serve():
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0),
                                          functools.partial(H, directory=WS))
    srv.daemon_threads = True
    srv.handle_error = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else 'sveta'
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 1600
    H = int(sys.argv[3]) if len(sys.argv) > 3 else 1043
    proj, folder, shots = BUILD[name]
    outdir = os.path.join(WS, proj, shots)
    os.makedirs(outdir, exist_ok=True)
    srv, port = serve()
    url = 'http://127.0.0.1:%d/%s/%s/index.html?age=1&instant=1&auto=0&music=0&voice=0' % (
        port, proj, folder)
    b = Browser(W, H)
    try:
        # headless Chrome не разрешает окно уже 500 px — для телефона включаем
        # эмуляцию метрик, иначе «390x844» снимался бы на 500 px ширины.
        b.send('Emulation.setDeviceMetricsOverride', width=W, height=H,
               deviceScaleFactor=1, mobile=(W < 600))
        b.navigate(url, wait=1.2)
        b.wait_js('!!document.getElementById("agegate")', timeout=10)
        tag = 'age_%s_%dx%d' % (name, W, H)
        p1 = os.path.join(outdir, tag + '_gate.png')
        b.shot(p1)
        print(os.path.relpath(p1, WS), os.path.getsize(p1), 'Б')

        b.js('document.getElementById("ag-no").click()')
        time.sleep(0.35)
        p2 = os.path.join(outdir, tag + '_kid.png')
        b.shot(p2)
        print(os.path.relpath(p2, WS), os.path.getsize(p2), 'Б')

        b.js('Array.from(document.querySelectorAll(".agc")).forEach(function(c){c.click()})')
        time.sleep(1.1)
        p3 = os.path.join(outdir, tag + '_cards.png')
        b.shot(p3)
        print(os.path.relpath(p3, WS), os.path.getsize(p3), 'Б')

        # состояние шлюза и вердикт — цифрами, не на глаз
        print('шлюз в DOM:', b.js('!!document.getElementById("agegate")'))
        print('вердикт:', b.js('document.getElementById("ag-verdict").textContent'))
        print('открыто карт:', b.js('document.querySelectorAll(".agc.flip").length'))
        errs = b.errors()
        print('js-ошибок:', len(errs))
        for e in errs:
            print('  ', e)
    finally:
        b.close()
        srv.shutdown()


if __name__ == '__main__':
    main()
