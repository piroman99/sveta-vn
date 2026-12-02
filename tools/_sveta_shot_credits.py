# -*- coding: utf-8 -*-
"""Снимок титров «Светы»: верх титров и низ (QR).

    python3 tools/_sveta_shot_credits.py [выходной.png] [W] [H] [top|bottom]
"""
import functools
import http.server
import os
import socketserver
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZTOOLS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'zaryanka', 'tools')
sys.path.insert(0, ZTOOLS)
from _cdp import Browser  # noqa: E402


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *a):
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
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_shots', 'credits.png')
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 1600
    Hh = int(sys.argv[3]) if len(sys.argv) > 3 else 900
    where = sys.argv[4] if len(sys.argv) > 4 else 'top'
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    srv, port = serve()
    url = 'http://127.0.0.1:%d/vn/index.html?node=99&credits=1&auto=0&music=0' % port
    b = Browser(W, Hh)
    try:
        b.navigate(url, wait=2.0)
        b.js("""(function(where){
            var l=document.getElementById('crlist'), v=document.getElementById('credits');
            if(!l) return 'no-list';
            var a=l.style.animation; l.style.animation='none';
            /* Грабля 2026-12-02: ключи crUp теперь translate(-50%,...), а снимок ставил
               только translateY -> текст уезжал вправо и обрезался краем кадра.
               Центровку -50% надо сохранять. */
            var dx = 'translate(-50%,';
            l.style.transform = where==='bottom'
                ? dx + (v.clientHeight - l.offsetHeight) + 'px)'
                : dx + '0)';
            return 'ok';
        })(__WHERE__) """.replace('__WHERE__', repr(where)))
        time.sleep(0.8)
        info = b.js("""JSON.stringify({
            qr: !!document.querySelector('.crqr img'),
            w: (document.querySelector('.crqr img')||{}).naturalWidth || 0,
            note: (document.querySelector('.crqr-note')||{}).textContent || '',
            groups: document.querySelectorAll('.crgrp').length
        })""")
        print('инфо:', info)
        print('js-ошибок:', len(b.errors()))
        for e in b.errors()[:5]:
            print('  ', e)
        b.shot(out)
        print('снимок:', out, os.path.getsize(out), 'Б')
    finally:
        b.close()
        srv.shutdown()


if __name__ == '__main__':
    main()
