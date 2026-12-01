# -*- coding: utf-8 -*-
"""Сверка текста сценария с планом озвучки: какие страницы разошлись.

    python3 tools/_vo_sync.py            # только показать
    python3 tools/_vo_sync.py --write    # перенести новый текст в vo_plan.json
                                         # (только страницы с ОДНИМ сегментом;
                                         #  многосегментные — правятся руками)

План озвучки — data/vo_plan.json: [{'node','p','segs':[{'role','text'}]}].
Страницы берутся тем же разбором, что и в сборке (tools/_sveta_build.py).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from _sveta_build import SCRIPT, parse_script      # noqa: E402

PLAN = os.path.join(ROOT, "data", "vo_plan.json")
# старый план собран парсером, который клал строку «@bg имя» в текст страницы
# (в слух она не идёт: скорость речи у таких сегментов та же, что у остальных).
# При сверке префикс снимаем.
BG = re.compile(r"^@bg\s+\S+\s*")
# кавычки-ёлочки и концевые точки в слух не идут — при сверке их не считаем
QUOT = str.maketrans({"«": "", "»": "", "\u201e": "", "\u201c": "", "\u201d": ""})


def clean(t):
    t = BG.sub("", t).translate(QUOT).strip()
    return t.rstrip(".… ").strip()


def main():
    write = "--write" in sys.argv
    nodes, _music = parse_script(SCRIPT)
    pages = {}
    for nd in nodes:
        for i, pg in enumerate(nd["pages"]):
            pages[(nd["id"], i)] = pg["tx"]

    plan = json.load(open(PLAN, encoding="utf-8"))
    diff = []
    for rec in plan["pages"]:
        key = (rec["node"], rec["p"])
        if key not in pages:
            print("  лишняя запись плана: %s стр.%d" % key)
            continue
        cur = pages[key]
        if len(rec["segs"]) == 1:
            old = clean(rec["segs"][0]["text"])
            if old != clean(cur):
                diff.append((rec, old, cur))
            elif rec["segs"][0]["text"] != cur:
                rec["segs"][0]["text"] = cur      # только сняли префикс @bg/кавычки
        else:
            joined = " ".join(s["text"] for s in rec["segs"])
            if clean(joined) != clean(cur):
                print("  многосегментная страница разошлась: %s стр.%d (%d сегм.)"
                      % (key[0], key[1], len(rec["segs"])))

    print("\nразошлось страниц: %d" % len(diff))
    for rec, old, cur in diff:
        print("\n  %s стр.%d (%s)" % (rec["node"], rec["p"], rec["segs"][0]["role"]))
        print("    было:  %s" % old[:150])
        print("    стало: %s" % cur[:150])

    if write and diff:
        for rec, _old, cur in diff:
            rec["segs"][0]["text"] = cur
        json.dump(plan, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("\nvo_plan.json обновлён: %d страниц" % len(diff))
    elif diff:
        print("\n(ничего не записано: нужен --write)")


if __name__ == "__main__":
    main()
