import functools
import http.server
import os
import socketserver
import sys
import threading

WS = '/home/ivan/.nanobot/workspace'
sys.path.insert(0, os.path.join(WS, 'novella', 'zaryanka', 'tools'))
from _cdp import Browser


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0),
                                      functools.partial(H, directory=WS))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
P = srv.server_address[1]
b = Browser(1600, 1043)
try:
    for path in ['novella/sveta_stories/vn2/index.html']:
        b.navigate('http://127.0.0.1:%d/%s?age=1&instant=1' % (P, path), wait=2.0)
        print(path)
        for e in b.errors():
            print('  ', e[:160])
        print('  cage в cinema:', b.js('!!document.querySelector("#cage")'))
        print('  тизер в D.avm:', b.js('JSON.stringify(window.VN.avm||"")'))
finally:
    b.close()
    srv.shutdown()
