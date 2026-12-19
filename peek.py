import os, json, glob
h = os.path.expanduser("~/zmout")
def head(p, n=1500):
    try:
        with open(p, "rb") as f: return f.read(n).decode("utf-8", "replace")
    except Exception as e: return "ERR %s" % e
print("== items_all.jsonl"); print(head(h + "/items_all.jsonl", 1300))
print("== items.json"); print(head(h + "/items.json", 500))
z = h + "/zp"; ds = sorted(os.listdir(z)); print("== zp dirs", len(ds), ds[0])
for f in sorted(os.listdir(z + "/" + ds[0])):
    p = z + "/" + ds[0] + "/" + f
    print(f, os.path.getsize(p), head(p, 120) if f.startswith(".") else "")
