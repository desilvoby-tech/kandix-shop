# Отправляет скачанные фото (без баннеров) в ветку foto-fajly, пока идёт проход bezfoto.py. Магазин не меняет.
import collections, io, json, os, shutil, subprocess, time
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.expanduser("~/bezfoto"); D = HERE + "/fajly"
G = ["git", "-C", HERE, "-c", "user.name=kandix-foto", "-c", "user.email=noreply@kandix.by"]
total = sum(1 for _ in open(HERE + "/bez-foto.csv", encoding="utf-8-sig")) - 1
while True:
    st = {}
    for line in open(B + "/state.jsonl", encoding="utf-8"):
        try: r = json.loads(line); st[r["slug"]] = r
        except Exception: pass
    n = collections.Counter(h for r in st.values() for h in {f[1] for f in r["files"]}); new = 0
    for s, r in st.items():
        k = 0
        for fn, h, u, sz in r["files"]:
            src = f"{B}/foto/{s}/{fn}"
            if n[h] >= 8 or not os.path.exists(src): continue
            k += 1; dst = f"{D}/{s}/{k}.jpg"
            if os.path.exists(dst): continue
            os.makedirs(os.path.dirname(dst), exist_ok=True); im = Image.open(src); im.thumbnail((1200, 1200)); im.save(dst, "JPEG", quality=88); new += 1
    os.makedirs(D, exist_ok=True); shutil.copy(B + "/state.jsonl", D + "/state.jsonl")
    subprocess.run(G + ["add", "-f", "fajly"], capture_output=True); subprocess.run(G + ["commit", "-q", "-m", f"Фото z-market: {len(st)} из {total}"], capture_output=True)
    p = subprocess.run(G + ["push", "-f", "origin", "HEAD:refs/heads/foto-fajly"], capture_output=True, text=True)
    print(time.strftime("%H:%M"), len(st), "из", total, "новых", new, "OK" if p.returncode == 0 else p.stderr[-150:], flush=True)
    if len(st) >= total: break
    time.sleep(600)
