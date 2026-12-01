#!/usr/bin/env python3
"""Снимок страницы «Обычного дня Светы» в headless Chromium.

    python3 tools/_sveta_shot.py <узел> <страница> [выходной.png]

Пример: python3 tools/_sveta_shot.py utro 0
Поднимает http-сервер над novella/sveta (file:// движок не переваривает),
открывает vn/index.html?node=<НОМЕР>&page=<стр>&instant=1&auto=0 и снимает кадр
в _shots/<узел>_<стр>.png. Порт свободный, поднимается на время снимка.

ВНИМАНИЕ (2026-12-01):
1) движок ждёт в ?node= ЧИСЛО (индекс в VN.nodes), а не имя узла — со сменой формата
   снимки молча выходили чёрными. Имя -> номер считается по vn/content.js.
2) окно и вьюпорт не одно и то же: Browser(1600, 900) даёт контент 1600x757, и сцена 16:9
   встаёт с чёрными полями по 127 px по бокам. Для честного 16:9 зови 1600 1043.
3) флаг --bright=N в конце вставляет .bg{filter:brightness(N)} только для снимка —
   так показываются варианты яркости, пока в сборку ничего не запечено.
"""
import functools
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # novella/sveta
ZTOOLS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'zaryanka', 'tools')
sys.path.insert(0, ZTOOLS)
from _cdp import Browser                            # noqa: E402


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *a):
        if os.environ.get('SVETA_LOG'):
            sys.stderr.write('  HTTP %s\n' % (fmt % a))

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


def node_index(name):
    """Имя узла ('doroga') -> его номер в VN.nodes (движок берёт только число)."""
    src = open(os.path.join(ROOT, 'vn', 'content.js'), encoding='utf-8').read()
    m = re.search(r'window\.VN\s*=\s*', src)
    data = json.loads(src[m.end():].rstrip().rstrip(';'))
    for i, nd in enumerate(data['nodes']):
        if nd.get('id') == name:
            return i
    raise SystemExit('в content.js нет узла %r' % name)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    node, page = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, '_shots',
                                                             '%s_%s.png' % (node, page))
    W, H = 1600, 900
    if len(sys.argv) > 5:
        W, H = int(sys.argv[4]), int(sys.argv[5])
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    srv, port = serve()
    if node == 'title':
        url = ('http://127.0.0.1:%d/vn/index.html?titles=1&instant=1' % port)
    elif node == 'toc':
        url = ('http://127.0.0.1:%d/vn/index.html?toc=1&instant=1' % port)
    else:
        url = ('http://127.0.0.1:%d/vn/index.html?node=%d&page=%s&instant=1&auto=0'
               '&text=1&voice=0&music=0' % (port, node_index(node), page))
    b = Browser(W, H)
    bright = 1.0
    for a in sys.argv[4:]:
        if a.startswith('--bright='):
            bright = float(a.split('=', 1)[1])
    try:
        b.navigate(url, wait=1.2)
        if node not in ('title', 'toc'):
            b.wait_js('window.VN && document.querySelector("#text").textContent.length > 0',
                      timeout=20)
        if bright != 1.0:
            # пробный подъём яркости кадра БЕЗ правки сборки: только для снимка
            b.js('(() => { const s = document.createElement("style");'
                 ' s.textContent = ".bg{filter:brightness(%s)}";'
                 ' document.head.appendChild(s); return 1; })()' % bright)
            b.wait_js('getComputedStyle(document.querySelector(".bg.on")).filter !== "none"',
                      timeout=10)
            time.sleep(0.35)
        b.shot(out)
        info = b.js('JSON.stringify({t:document.querySelector("#text").textContent,'
                    'ch:document.querySelector("#chapter").textContent,'
                    'bg:(document.querySelector(".bg.on")||{}).style&&'
                    '(document.querySelector(".bg.on")||{}).style.backgroundImage,'
                    'pos:window.__DBG?window.__DBG.pos:null})')
        errs = b.errors()
        print('кадр:', out)
        print('инфо:', info)
        print('js-ошибок:', len(errs))
        for e in errs[:5]:
            print('  ', e)
    finally:
        b.close()
        srv.shutdown()


if __name__ == '__main__':
    main()
