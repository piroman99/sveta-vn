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
url = 'http://127.0.0.1:%d/novella/sveta/vn/index.html?instant=1&auto=0&music=0' % P
b = Browser(1600, 1043)
b.navigate(url, wait=2.0)
print('url  ', b.js('location.href'))
print('gate ', b.js('!!document.getElementById("agegate")'))
print('ss   ', b.js('sessionStorage.getItem("sveta.age.v1")'))
print('host ', b.js('location.hostname'))
print('errs ', b.errors()[:3])
b.close()
srv.shutdown()
