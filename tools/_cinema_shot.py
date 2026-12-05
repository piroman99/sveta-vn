#!/usr/bin/env python3
"""Снимок плашки 18+ в кинозале (перед тизером).

    python3 tools/_age_shot.py cinema [сборка] [W] [H]  — см. ниже
    python3 tools/_cinema_shot.py [сборка] [W] [H]

Открывает заставку, жмёт «▶ Тизер», дожидается плашки и снимает её в
_shots/cage_<сборка>_<W>x<H>.png. Печатает числами: размер плашки, текст.
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(WS, 'novella', 'zaryanka', 'tools'))
from _cdp import Browser                                          # noqa: E402

BUILD = {'sveta': ('novella/sveta', 'vn', '_shots'),
         'stories': ('novella/sveta_stories', 'vn', '_shots'),
         'stories2': ('novella/sveta_stories', 'vn2', '_shots')}


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else 'sveta'
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 1600
    Hh = int(sys.argv[3]) if len(sys.argv) > 3 else 1043
    proj, folder, shots = BUILD[name]
    outdir = os.path.join(WS, proj, shots)
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0),
                                          functools.partial(H, directory=WS))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    url = 'http://127.0.0.1:%d/%s/%s/index.html?titles=1&instant=1&auto=0&music=0&voice=0' % (
        port, proj, folder)
    b = Browser(1600, 1043)
    try:
        if W < 600:
            b.send('Emulation.setDeviceMetricsOverride', width=W, height=Hh,
                   deviceScaleFactor=1, mobile=True)
        b.navigate(url, wait=1.2)
        b.js('document.querySelector("#teaser").click()')
        b.wait_js('!!document.querySelector("#cage.on")', timeout=10)
        box = b.js('''(function(){var c=document.querySelector("#cage");
          if(!c) return "нет плашки";
          var r=c.getBoundingClientRect();
          return JSON.stringify({w:Math.round(r.width), h:Math.round(r.height),
            op:getComputedStyle(c).opacity,
            note:(c.querySelector(".cage-note")||{}).textContent,
            btn:(c.querySelector(".cage-go")||{}).textContent,
            paused:document.querySelector("#avm").paused});
        })()''')
        print('плашка:', box)
        p = os.path.join(outdir, 'cage_%s_%dx%d.png' % (name, W, Hh))
        b.shot(p)
        print(os.path.relpath(p, WS), os.path.getsize(p), 'Б')
        # «Смотреть» пускает ролик
        b.js('document.querySelector("#cage .cage-go").click()')
        b.wait_js('!document.querySelector("#avm").paused', timeout=10)
        st = b.js('JSON.stringify({paused:document.querySelector("#avm").paused,'
                  ' dur:document.querySelector("#avm").duration,'
                  ' cageOn:document.querySelector("#cage").classList.contains("on")})')
        print('после «Смотреть»:', st)
        errs = b.errors()
        print('js-ошибок:', len(errs))
        for e in errs:
            print('  ', e)
    finally:
        b.close()
        srv.shutdown()


if __name__ == '__main__':
    main()
