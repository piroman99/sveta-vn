# -*- coding: utf-8 -*-
"""SAM-маски для окон троллейбуса: локальный драйвер.

    python3 _sveta_sam.py <panels.json> [кадр]

panels.json — {"panels":[{"name":"L3","pos":[[385,320]],"neg":[]}]}
Результат: novella/sveta/_sam/out/<name>.png, all.png, overlay.png, cont.json
"""
import json
import os
import shlex
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEY = os.path.join(ROOT, ".ssh", "home_ed25519")
KNOWN = os.path.join(ROOT, ".ssh", "known_hosts_station")
HOST = "nanobot@192.168.1.114"
SSH = ["ssh", "-i", KEY, "-o", "IdentitiesOnly=yes", "-o", "UserKnownHostsFile=" + KNOWN,
       "-o", "StrictHostKeyChecking=yes", "-o", "BatchMode=yes"]
RSYNC = ["rsync", "-a", "--no-perms", "--no-owner", "--no-group",
         "-e", " ".join(shlex.quote(x) for x in SSH)]

PROJ = os.path.join(ROOT, "novella", "sveta")
FRAME = os.path.join(PROJ, "_frames", "f03a_tram_salon_anime2_0.png")
OUT = os.path.join(PROJ, "_sam", "out")
RD = "/home/nanobot/bench/sam"


def run(cmd, ok_fail=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode and not ok_fail:
        sys.exit("FAIL %s\n%s\n%s" % (cmd[0], r.stdout[-800:], r.stderr[-2000:]))
    return r


panels_path = sys.argv[1]
frame = sys.argv[2] if len(sys.argv) > 2 else FRAME
cfg = json.load(open(panels_path))
w, h = Image.open(frame).size
print("кадр %s  %dx%d  панелей %d" % (os.path.basename(frame), w, h, len(cfg["panels"])))

job = {"ckpt": "/home/nanobot/models/sams/sam_vit_h_4b8939.pth",
       "image": RD + "/in/frame.png", "outdir": RD + "/out", "panels": cfg["panels"]}
os.makedirs(os.path.dirname(OUT) + "/out", exist_ok=True)
os.makedirs(os.path.join(PROJ, "_sam"), exist_ok=True)
loc_job = os.path.join(PROJ, "_sam", "_job.json")
json.dump(job, open(loc_job, "w"), indent=1)

run(SSH + [HOST, "mkdir -p %s/in %s/out" % (RD, RD)])
run(RSYNC + [frame, HOST + ":" + RD + "/in/frame.png"])
run(RSYNC + [os.path.join(HERE, "_st_sam_mask.py"), HOST + ":" + RD + "/sam_mask.py"])
run(RSYNC + [loc_job, HOST + ":" + RD + "/job.json"])
r = run(SSH + [HOST, "~/opt/cvenv/bin/python %s/sam_mask.py %s/job.json" % (RD, RD)])
print(r.stdout.strip())
if r.stderr.strip():
    print("--- stderr ---\n" + r.stderr.strip()[-1500:])
run(RSYNC + [HOST + ":" + RD + "/out/", OUT + "/"])
print("локально:", OUT)
