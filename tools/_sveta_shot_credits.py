#!/usr/bin/env python3
"""Снимок ЭКРАНА ТИТРОВ «Светы» (ролл) в headless Chromium.

    python3 tools/_sveta_shot_credits.py [выходной.png] [--scroll]

Открывает vn/index.html?node=1&page=0&credits=1&instant=1&preload=0 и снимает
экран титров; --scroll прокручивает ролл до конца (второй снимок с суффиксом _end).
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
from _cdp import Browser                            # noqa: E402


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
    scroll = '--scroll' in sys.argv
    W, H = 1600, 900
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    srv, port = serve()
    url = ('http://127.0.0.1:%d/vn/index.html?node=1&page=0&credits=1&instant=1&preload=0'
           '&text=1&voice=0&music=0' % port)
    b = Browser(W, H)
    try:
        b.navigate(url, wait=1.0)
        b.wait_js('document.querySelector("#credits").classList.contains("show")', timeout=25)
        # ролл стартует за нижним краем (translateY 100vh) — ставим его вручную,
        # чтобы снять именно текст, а не пустое небо
        b.js('(function(){var l=document.getElementById("crlist");'
             'l.style.animation="none"; l.style.transform="translate(-50%,6vh)"; return 1;})()')
        b.js('new Promise(function(r){setTimeout(r,350)})')
        b.shot(out)
        print('кадр:', out)
        info = b.js('JSON.stringify({groups:(window.VN.credits||[]).length,'
                    'rows:[].map.call(document.querySelectorAll(".crname"),function(e){return e.textContent}),'
                    'heads:[].map.call(document.querySelectorAll(".crh"),function(e){return e.textContent}),'
                    'notes:[].map.call(document.querySelectorAll(".crnote"),function(e){return e.textContent})})')
        print('инфо:', info)
        print('js-ошибок:', len(b.errors()))
        for e in b.errors()[:5]:
            print('  ', e)
        if scroll:
            b.js('(function(){var l=document.getElementById("crlist");'
                 'l.style.animation="none"; l.style.transform="translateY(-"+(l.scrollHeight-'
                 'document.getElementById("crview").clientHeight)+"px)"; return 1;})()')
            b.navigate(url + '#end', wait=0.6) if False else None
            b.shot(out.replace('.png', '_end.png'))
            print('кадр:', out.replace('.png', '_end.png'))
    finally:
        b.close()
        srv.shutdown()


if __name__ == '__main__':
    main()
