# -*- coding: utf-8 -*-
"""Метки поставщика «Новинка» и «Хит продаж» -> tools/labels.json, срок гарантии -> tools/warranty.json.
    python3 tools/labels.py ПУТЬ/zmitems.jsonl.gz      (запускать после обновления каталога, до upgrade.py)"""
import gzip, json, os, re, sys

out, war, seen = {}, {}, set()
for l in gzip.open(sys.argv[1], "rt", encoding="utf-8"):
    if not l.strip(): continue
    it = json.loads(l)
    s = re.sub(r"[^a-z0-9_-]+", "-", it["url"].rstrip("/").rsplit("/", 1)[-1].replace(".html", "").lower())[:90]   # как в shopgen.py
    while s in seen: s += "-1"
    seen.add(s)
    v = " ".join(b for a, b in it.get("specs") or [] if a == "Наши предложения")
    m = re.search(r"гаранти\w* (\d+ \w+)", " ".join([v, it["title"], it.get("descr") or ""] + [b for a, b in it.get("specs") or []]), re.I)
    if m: war[s] = [m[1], "на установленный" in v]          # срок и действует ли на установленную деталь
    if "Хит" in v: out[s] = "hit"
    elif "Новинка" in v: out[s] = "new"
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "labels.json"), "w"), indent=0, sort_keys=True)
json.dump(war, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "warranty.json"), "w"), ensure_ascii=False, indent=0, sort_keys=True)
print("С гарантией:", len(war), "Хитов:", sum(v == "hit" for v in out.values()), "новинок:", sum(v == "new" for v in out.values()))
