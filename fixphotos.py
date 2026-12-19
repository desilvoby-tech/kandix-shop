# Replaces watermarked shop photos with watermark-free originals from z-market (permission confirmed by owner).
# Usage: python3 fixphotos.py test   -> 15 items, results to ~/shopimg/fixtest, repo untouched
#        python3 fixphotos.py        -> full run, commits+pushes img/ in batches to main
import os, re, sys, json, time, io, subprocess, urllib.request, urllib.error
from PIL import Image

H = os.path.expanduser("~")
ZP = H + "/zmout/zp"; KS = H + "/shopimg/ks"; OLD = H + "/shopimg/img2"
DONE = H + "/shopimg/fixdone.txt"; LOG = H + "/shopimg/fixlog.txt"; TESTDIR = H + "/shopimg/fixtest"
TEST = len(sys.argv) > 1 and sys.argv[1] == "test"
DELAY = 0.5 if TEST else 0.7
BATCH = 400
THRESH = 10.0
UA = "Mozilla/5.0 (X11; Linux x86_64) kandix-photo-sync"

def log(m):
    print(m, flush=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(m + "\n")

def git(*a):
    return subprocess.run(["git", "-C", KS] + list(a), capture_output=True, text=True)

def find_slug(url):
    s = url.rstrip("/").rsplit("/", 1)[-1].replace(".html", "").lower()
    for c in (re.sub(r"[^a-z0-9_]+", "-", s)[:90], re.sub(r"[^a-z0-9_-]+", "-", s)[:90], s[:90]):
        if os.path.isdir(KS + "/img/" + c): return c
    return None

def orig_url(u):
    u = u.split("?")[0]
    if "/upload/iblock/" in u and "resize_cache" not in u:
        return u if u.startswith("http") else "https://z-market.by" + u
    if u.startswith("/"): u = "https://z-market.by" + u
    m = re.match(r"(https?://[^/]+)/upload/resize_cache/(iblock/[0-9a-zA-Z]+)/[^/]+/(.+)$", u)
    return "%s/upload/%s/%s" % (m.group(1), m.group(2), m.group(3)) if m else None

errs = 0
def fetch(url):
    global errs
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
            errs = 0
            return data
        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 503): errs += 1
            if e.code == 404: return None
        except Exception:
            errs += 1
        time.sleep(2)
    return None

def conv(data):
    im = Image.open(io.BytesIO(data))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.split()[-1]); im = bg
    im = im.convert("RGB"); im.thumbnail((600, 600))
    return im

def sig(im):
    im = im.convert("RGB").copy(); im.thumbnail((32, 32))
    c = Image.new("RGB", (32, 32), "white"); c.paste(im, ((32 - im.width) // 2, (32 - im.height) // 2))
    return list(c.convert("L").getdata())

def diff(a, b): return sum(abs(x - y) for x, y in zip(a, b)) / len(a)

def push(msg):
    git("add", "-A", "img")
    r = git("commit", "-q", "-m", msg, "--", "img")
    p = git("push", "origin", "HEAD:main")
    if p.returncode != 0:
        log("PUSH FAIL " + (p.stderr or "")[-300:]); return False
    log("PUSHED " + msg); return True

if not TEST:
    g = git("pull", "--ff-only", "origin", "main")
    log("pull rc=%d %s" % (g.returncode, (g.stdout or g.stderr)[-120:].strip()))
    if g.returncode != 0: sys.exit("pull failed")
else:
    os.makedirs(TESTDIR, exist_ok=True)

items = {}
for line in open(H + "/zmout/items_all.jsonl", encoding="utf-8"):
    try: it = json.loads(line)
    except Exception: continue
    items[(it.get("url") or "").strip().rstrip("/").rsplit("/", 1)[-1].replace(".html", "").lower()] = it
log("items %d" % len(items))

done = set(open(DONE, encoding="utf-8").read().split()) if os.path.exists(DONE) and not TEST else set()
cnt = {"ok": 0, "nomatch": 0, "manual": 0, "noitem": 0, "noorig": 0}
pending = 0; seen = 0
for d in sorted(os.listdir(ZP)):
    try: url = open(ZP + "/" + d + "/.ok", encoding="utf-8").read().strip()
    except Exception: continue
    slug = find_slug(url)
    if not slug or slug in done: continue
    if TEST and seen >= 15: break
    seen += 1
    cur = KS + "/img/" + slug + "/1.jpg"; old = OLD + "/" + slug + "/1.jpg"
    try:
        if not os.path.exists(old) or open(old, "rb").read() != open(cur, "rb").read():
            cnt["manual"] += 1; log("SKIP manual " + slug); continue
    except Exception:
        cnt["manual"] += 1; continue
    it = items.get(url.strip().rstrip("/").rsplit("/", 1)[-1].replace(".html", "").lower())
    if not it or not it.get("zm_photos"):
        cnt["noitem"] += 1; log("SKIP noitem %s item=%s keys=%s url=%s" % (slug, bool(it), list(it)[:12] if it else "", url[-60:])); continue
    cursig = sig(Image.open(cur)); best = None; tried = []
    cands = []
    for u in it["zm_photos"]:
        o = orig_url(u)
        if o and o not in cands: cands.append(o)
    for o in cands[::-1][:5]:
        tried.append(o)
        data = fetch(o); time.sleep(DELAY)
        if errs >= 5:
            log("TOO MANY ERRORS, pause 120s"); time.sleep(120); errs = 0
        if not data: continue
        try: im = conv(data)
        except Exception: continue
        if min(im.size) < 200 and max(im.size) < 400: continue
        sc = diff(sig(im), cursig)
        if TEST: log("  cand %s bytes=%d size=%s score=%.1f" % (o[-70:], len(data), im.size, sc))
        if best is None or sc < best[0]: best = (sc, im)
        if sc < THRESH: break
    if not best: cnt["noorig"] += 1; log("SKIP noorig " + slug); continue
    if TEST:
        n = len(os.listdir(TESTDIR)) // 2 + 1
        best[1].save("%s/%02d-new-%d.jpg" % (TESTDIR, n, best[0]), "JPEG", quality=80)
        Image.open(cur).convert("RGB").save("%s/%02d-old.jpg" % (TESTDIR, n), "JPEG", quality=80)
    if best[0] >= THRESH:
        cnt["nomatch"] += 1; log("SKIP nomatch %.1f %s" % (best[0], slug)); continue
    dst = (TESTDIR + "/" + slug + ".jpg") if TEST else cur
    if not TEST: best[1].save(dst, "JPEG", quality=72, optimize=True, progressive=True)
    cnt["ok"] += 1; pending += 1
    log("OK %.1f %s" % (best[0], slug))
    if not TEST:
        with open(DONE, "a", encoding="utf-8") as f: f.write(slug + "\n")
        if pending >= BATCH:
            if not push("Photos without watermark (%d)" % cnt["ok"]): sys.exit("push failed")
            pending = 0
if not TEST and pending: push("Photos without watermark (%d)" % cnt["ok"])
log("DONE " + json.dumps(cnt))
