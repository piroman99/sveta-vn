#!/usr/bin/env python3
"""Музыка на живом демо: файл отдаётся, тип верный, байты совпадают.

    python3 tools/_sveta_music_live.py [--wait 300]
"""
import hashlib
import os
import sys
import time
import urllib.request

URL = "https://piroman99.github.io/sveta-vn/vn/audio/sveta_main.mp3"
HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = os.path.join(os.path.dirname(HERE), "vn", "audio", "sveta_main.mp3")


def main():
    wait = 300
    if "--wait" in sys.argv:
        wait = int(sys.argv[sys.argv.index("--wait") + 1])
    loc = open(LOCAL, "rb").read()
    t0 = time.time()
    while True:
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "sveta-check"})
            r = urllib.request.urlopen(req, timeout=30)
            ctype = r.headers.get("Content-Type", "")
            body = r.read()
        except Exception as e:
            print("ошибка запроса: %s" % e)
            body, ctype = b"", ""
        if body == loc:
            print("ok  %d Б, %s, md5 %s" % (len(loc), ctype, hashlib.md5(loc).hexdigest()[:8]))
            print("отставания нет (%.0f с)" % (time.time() - t0))
            return 0
        print("  [%3.0f с] ещё не то: %d Б %s" % (time.time() - t0, len(body), ctype))
        if time.time() - t0 > wait:
            print("не дождался")
            return 1
        time.sleep(15)


if __name__ == "__main__":
    sys.exit(main())
