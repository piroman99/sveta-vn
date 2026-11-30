# -*- coding: utf-8 -*-
"""Забрать с станции SAM-выход (frame, masks, cont.json) в novella/sveta/_sam/."""
import os
import shlex
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEY = os.path.join(ROOT, ".ssh", "home_ed25519")
KNOWN = os.path.join(ROOT, ".ssh", "known_hosts_station")
HOST = "nanobot@192.168.1.114"
SSH = ["ssh", "-i", KEY, "-o", "IdentitiesOnly=yes", "-o", "UserKnownHostsFile=" + KNOWN,
       "-o", "StrictHostKeyChecking=yes", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]
RSYNC = ["rsync", "-a", "--no-perms", "--no-owner", "--no-group",
         "-e", " ".join(shlex.quote(x) for x in SSH)]

PROJ = os.path.join(ROOT, "novella", "sveta")
OUT = os.path.join(PROJ, "_sam", "out")
FR = os.path.join(PROJ, "_frames")
os.makedirs(OUT, exist_ok=True)
os.makedirs(FR, exist_ok=True)

subprocess.run(RSYNC + [HOST + ":/home/nanobot/bench/sam/out/", OUT + "/"], check=True)
subprocess.run(RSYNC + [HOST + ":/home/nanobot/bench/sam/in/frame.png",
                        os.path.join(FR, "f03a_tram_salon_anime2_0.png")], check=True)
for p in (OUT, FR):
    print(p, len(os.listdir(p)))
