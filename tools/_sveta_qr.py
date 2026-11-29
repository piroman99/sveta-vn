# -*- coding: utf-8 -*-
"""QR-код со ссылкой на репозиторий для титров «Обычного дня Светы».

    python3 tools/_sveta_qr.py

Пишет novella/sveta/vn/img/qr_repo.png (белое поле, чёрные модули, без логотипа).
Ссылка берётся из git remote, а не из памяти (правило: не публиковать URL по памяти).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # …/workspace
sys.path.insert(0, os.path.join(WS, ".pylibs"))

import qrcode  # noqa: E402
from qrcode.constants import ERROR_CORRECT_M  # noqa: E402


def remote_url():
    try:
        out = subprocess.run(["git", "-C", ROOT, "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        out = ""
    if not out:
        raise SystemExit("не нашёл git remote origin — ссылку не выдумываю")
    if out.startswith("git@github.com:"):
        out = "https://github.com/" + out[len("git@github.com:"):]
    if out.endswith(".git"):
        out = out[:-4]
    return out


def main():
    url = remote_url()
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_M,
                       box_size=10, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    out = os.path.join(ROOT, "vn", "img", "qr_repo.png")
    img.save(out)
    print("url:", url)
    print("qr:", out, img.size, os.path.getsize(out), "B")


if __name__ == "__main__":
    main()
