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

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0),
                                      functools.partial(H, directory=WS))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
P = srv.server_address[1]
url = 'http://127.0.0.1:%d/novella/sveta/vn/index.html?age=1&music=0' % P
W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (390, 844)
b = Browser(1600, 1043)
b.send('Emulation.setDeviceMetricsOverride', width=W, height=H,
       deviceScaleFactor=1, mobile=True)
b.navigate(url, wait=1.5)
print('inner', b.js('innerWidth'), b.js('innerHeight'))
for sel in ['.ag-yes', '.ag-no', '.ag-btns', '.agc']:
    print(sel, b.js('''(function(){var e=document.querySelector("%s"); if(!e) return "нет";
      var s=getComputedStyle(e), r=e.getBoundingClientRect();
      return JSON.stringify({bg:s.backgroundColor, bgi:s.backgroundImage.slice(0,30),
        col:s.color, pad:s.padding, fs:s.fontSize, br:s.borderRadius, bs:s.boxShadow.slice(0,20),
        w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.x), y:Math.round(r.y)});
    })()''' % sel))
print('css-файл размер', os.path.getsize(os.path.join(WS, 'novella/sveta/vn/style.css')))
b.close()
srv.shutdown()
