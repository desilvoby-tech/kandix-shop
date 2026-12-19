import os, json
h = os.path.expanduser("~/zmout"); n = 0
for line in open(h + "/items_all.jsonl", encoding="utf-8"):
    it = json.loads(line)
    if n in (0, 1, 2000):
        print(n, "photos:", json.dumps(it.get("zm_photos"))[:420])
        print("   imgs:", len(it.get("zm_imgs") or []))
    n += 1
    if n > 2000: break
z = h + "/zp"; ds = sorted(os.listdir(z))
for d in ds[:2]:
    print(d[:50], [(f, os.path.getsize(z + "/" + d + "/" + f)) for f in sorted(os.listdir(z + "/" + d))])
