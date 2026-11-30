# -*- coding: utf-8 -*-
"""SAM-сегментация кадра на станции. Запуск: ~/opt/cvenv/bin/python sam_mask.py job.json

job.json:
{
  "ckpt": "/home/nanobot/models/sams/sam_vit_h_4b8939.pth",
  "image": "/home/nanobot/bench/in/frame.png",
  "outdir": "/home/nanobot/bench/out",
  "panels": [{"name": "L3", "pos": [[385,320]], "neg": [], "box": [x0,y0,x1,y1]|null, "pick": null, "eps": 1.5}]
}
Пишет: <name>.png (маска 0/255), all.png (индексы панелей 1..N), overlay.png, cont.json
"""
import json
import os
import sys

import cv2
import numpy as np
from segment_anything import sam_model_registry, SamPredictor

job = json.load(open(sys.argv[1]))
bgr = cv2.imread(job["image"])
if bgr is None:
    sys.exit("no image " + job["image"])
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
H, W = rgb.shape[:2]

sam = sam_model_registry["vit_h"](checkpoint=job["ckpt"]).to("cuda")
pred = SamPredictor(sam)
pred.set_image(rgb)

os.makedirs(job["outdir"], exist_ok=True)
allm = np.zeros((H, W), np.uint8)
cont = {"image": job["image"], "size": [W, H], "panels": {}}
ov = rgb.astype(np.float32)

for idx, p in enumerate(job["panels"], 1):
    pts = [[float(x), float(y)] for x, y in p.get("pos", [])]
    lbl = [1] * len(pts)
    for x, y in p.get("neg", []):
        pts.append([float(x), float(y)])
        lbl.append(0)
    kw = {"multimask_output": True}
    if pts:
        kw["point_coords"] = np.array(pts, np.float32)
        kw["point_labels"] = np.array(lbl, np.int32)
    if p.get("box"):
        kw["box"] = np.array(p["box"], np.float32)
    masks, scores, _ = pred.predict(**kw)
    k = int(p["pick"]) if p.get("pick") is not None else int(np.argmax(scores))
    allinfo = [(i, round(float(scores[i]), 3), int(masks[i].sum())) for i in range(len(masks))]
    m = masks[k].astype(np.uint8)
    m = (cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) * 255).astype(np.uint8)

    cv2.imwrite(os.path.join(job["outdir"], p["name"] + ".png"), m)
    allm[m > 0] = idx
    ys, xs = np.where(m > 0)
    info = {"pick": k, "scores": [round(float(s), 4) for s in scores],
            "area": int(len(xs)), "pick_score": round(float(scores[k]), 4)}
    if len(xs):
        info["bbox"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        c = max(cs, key=cv2.contourArea)
        ap = cv2.approxPolyDP(c, float(p.get("eps", 1.5)), True).reshape(-1, 2)
        info["poly"] = ap.tolist()
        info["nvert"] = len(ap)
        cv2.drawContours(ov, [ap.reshape(-1, 1, 2)], -1, (0, 255, 0), 2)
    info["frac"] = round(info["area"] / float(W * H), 5)
    info["allscores"] = allinfo
    cont["panels"][p["name"]] = info
    print("%-5s pick=%d score=%.3f area=%7d %.4f%% bbox=%s vert=%s   all=%s"
          % (p["name"], k, scores[k], info["area"], 100.0 * info["frac"],
             info.get("bbox"), info.get("nvert"), allinfo))

cv2.imwrite(os.path.join(job["outdir"], "all.png"), allm)
ov3 = ov.copy()
ov3[m > 0] = ov3[m > 0] * 0.55 + np.array([40, 220, 40], np.float32) * 0.45
ov = ov3
cv2.imwrite(os.path.join(job["outdir"], "overlay.png"), cv2.cvtColor(ov.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
json.dump(cont, open(os.path.join(job["outdir"], "cont.json"), "w"), indent=1)
print("OK", W, "x", H)
