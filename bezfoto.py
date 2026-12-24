# Ищет на z-market фото для товаров из bez-foto.csv. Магазин и сайты не меняет: всё складывает в ~/bezfoto.
# python3 bezfoto.py        - полный проход (можно прерывать, продолжит с места остановки)
# python3 bezfoto.py test   - первые 15 товаров
# Итог: ~/bezfoto/foto/<товар>/N.jpg, ~/bezfoto/report.csv, ~/bezfoto/sheets/*.jpg; отчёт и обзорные листы уходят в ветку foto-otchet.
import collections, csv, hashlib, html, io, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
H = os.environ.get("BF_HOME") or os.path.expanduser("~")
OUT = H + "/bezfoto"; FOTO = OUT + "/foto"; STATE = OUT + "/state.jsonl"
TEST = "test" in sys.argv[1:]
DELAY = float(os.environ.get("BF_DELAY", "0.7"))
SITE = os.environ.get("BF_SITE", "https://z-market.by")
UA = "Mozilla/5.0 (X11; Linux x86_64) kandix-photo-sync"
errs = 0


class Blocked(Exception):
    pass


def norms(url):
    s = urllib.parse.unquote(url).rstrip("/").rsplit("/", 1)[-1].replace(".html", "").lower()
    return {s[:90], re.sub(r"[^a-z0-9_]+", "-", s)[:90], re.sub(r"[^a-z0-9_-]+", "-", s)[:90], re.sub(r"[^a-z0-9]+", "", s)[:80]}


def fetch(url):
    global errs
    p = urllib.parse.urlsplit(url)
    url = urllib.parse.urlunsplit((p.scheme, p.netloc, urllib.parse.quote(urllib.parse.unquote(p.path)), p.query, ""))
    for _ in range(2):
        time.sleep(DELAY)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40) as r:
                errs = 0
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return None
            errs += 1
        except Exception:
            errs += 1
        if errs >= 8:                      # сайт не пускает - не настаиваем
            raise Blocked("z-market не отвечает или не пускает, остановился")
        time.sleep(3)
    return None


def orig(u):
    u = html.unescape(u).split("?")[0]
    u = urllib.parse.urljoin(SITE + "/", u)
    m = re.match(r"(https?://[^/]+)/upload/resize_cache/(iblock/.+?)/\d+_\d+_[^/]+/(.+)$", u)
    return f"{m[1]}/upload/{m[2]}/{m[3]}" if m else u


def page_photos(raw):
    """Фото из самой карточки: og:image, разметка Product, увеличенные снимки галереи. Соседние товары не берём."""
    t = raw.decode("utf-8", "replace")
    us = re.findall(r'<meta[^>]+og:image"[^>]+content="([^"]+)', t) + re.findall(r'<meta[^>]+content="([^"]+)"[^>]+og:image"', t)
    us += re.findall(r'itemprop="image"[^>]+(?:href|src|content)="([^"]+)', t)
    us += re.findall(r'<a[^>]+(?:data-fancybox|data-lightbox|rel="gallery)[^>]*href="([^"]+)', t) + re.findall(r'<a[^>]+href="([^"]+)"[^>]*(?:data-fancybox|data-lightbox)', t)
    return [u for u in us if "/upload/" in u and re.search(r"\.(jpe?g|png|webp)", u, re.I)]


def main():
    os.makedirs(FOTO, exist_ok=True)
    rows = list(csv.DictReader(open(HERE + "/bez-foto.csv", encoding="utf-8-sig"), delimiter=";"))
    if TEST:
        rows = rows[::max(1, len(rows) // 15)][:15]
    part = next((int(a[1:]) for a in sys.argv[1:] if re.fullmatch(r"p\d", a)), None)      # p0, p1, p2 - три потока
    if part is not None:
        rows = rows[part::3]
    idx = {}
    for line in open(H + "/zmout/items_all.jsonl", encoding="utf-8"):
        try:
            it = json.loads(line)
        except Exception:
            continue
        if it.get("url"):
            for k in norms(it["url"]):
                idx.setdefault(k, it)
    done = {}
    if os.path.exists(STATE):
        for line in open(STATE, encoding="utf-8"):
            r = json.loads(line); done[r["slug"]] = r
    print(f"товаров {len(rows)}, в выгрузке z-market {len(idx)} ключей, уже проверено {len(done)}", flush=True)
    stop = ""
    with open(STATE, "a", encoding="utf-8") as st:
        for i, r in enumerate(rows, 1):
            slug = r["Ссылка"].rsplit("/", 1)[-1][:-5]
            if slug in done:
                continue
            it = next((idx[k] for k in norms(slug) if k in idx), None)
            res = {"slug": slug, "url": it["url"] if it else "", "st": "", "files": []}
            try:
                if not it:
                    res["st"] = "нет в выгрузке z-market"
                else:
                    cand = [u if isinstance(u, str) else "" for u in it.get("zm_photos") or []]
                    raw = fetch(urllib.parse.urljoin(SITE + "/", it["url"]))
                    if raw:
                        cand = page_photos(raw) + cand
                    elif not cand:
                        res["st"] = "страницы больше нет"
                    seen = []
                    for u in cand:
                        u = orig(u)
                        if u and u not in seen:
                            seen.append(u)
                    d = FOTO + "/" + slug
                    hs = set()
                    for u in seen[:6]:
                        data = fetch(u)
                        h = hashlib.md5(data).hexdigest() if data else ""
                        if not data or h in hs:
                            continue
                        try:
                            im = Image.open(io.BytesIO(data)); im.load()
                        except Exception:
                            continue
                        if max(im.size) < 250:
                            continue
                        hs.add(h); os.makedirs(d, exist_ok=True)
                        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.split()[-1])
                        fn = f"{len(res['files']) + 1}.jpg"; bg.save(f"{d}/{fn}", "JPEG", quality=92)
                        res["files"].append([fn, h, u, f"{im.width}x{im.height}"])
                    res["st"] = res["st"] or ("скачано" if res["files"] else "фото на странице нет")
            except Blocked as e:
                stop = str(e); break
            done[slug] = res; st.write(json.dumps(res, ensure_ascii=False) + "\n"); st.flush()
            if i % 25 == 0:
                print(f"{i}/{len(rows)} с фото {sum(bool(x['files']) for x in done.values())}", flush=True)
    if part is not None:
        print("ПОТОК", part, "готов", stop, flush=True); return
    finish(rows, done, stop)


def finish(rows, done, stop):
    n = collections.Counter(h for r in done.values() for h in {f[1] for f in r["files"]})
    banner = {h for h, k in n.items() if h == "122d0631111ba18b2b57ab4770e24a0d"}          # график работы вместо фото
    c = collections.Counter(); good = []
    with open(OUT + "/report.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["Артикул", "Товар", "Категория", "Итог", "Фото", "Размер", "Страница z-market", "Та же картинка у товаров", "Папка"])
        for r in rows:
            slug = r["Ссылка"].rsplit("/", 1)[-1][:-5]; d = done.get(slug)
            if not d:
                c["не проверено"] += 1; w.writerow([r["Артикул"], r["Товар"], r["Категория"], "не проверено", 0, "", "", "", slug]); continue
            ok = [x for x in d["files"] if x[1] not in banner]
            for x in d["files"]:
                if x[1] in banner and os.path.exists(f"{FOTO}/{slug}/{x[0]}"):
                    os.remove(f"{FOTO}/{slug}/{x[0]}")
            if d["files"] and not ok and os.path.isdir(FOTO + "/" + slug) and not os.listdir(FOTO + "/" + slug):
                os.rmdir(FOTO + "/" + slug)
            s = "есть фото" if ok else "только баннер" if d["files"] else d["st"]
            c[s] += 1; w.writerow([r["Артикул"], r["Товар"], r["Категория"], s, len(ok), ok[0][3] if ok else "", d["url"], n[ok[0][1]] if ok else "", slug])
            if ok:
                good.append((r["Артикул"], f"{FOTO}/{slug}/{ok[0][0]}"))
    os.makedirs(OUT + "/sheets", exist_ok=True)
    for f in os.listdir(OUT + "/sheets"):
        os.remove(OUT + "/sheets/" + f)
    for k in range(0, len(good), 60):
        s = Image.new("RGB", (1500, 1080), "white"); dr = ImageDraw.Draw(s)
        for j, (a, p) in enumerate(good[k:k + 60]):
            try:
                im = Image.open(p); im.thumbnail((145, 160)); x, y = j % 10 * 150, j // 10 * 180; s.paste(im, (x, y + 14)); dr.text((x + 2, y + 1), a.encode("ascii", "replace").decode(), fill="black")
            except Exception:
                pass
        s.save(f"{OUT}/sheets/{k // 60 + 1:02d}.jpg", "JPEG", quality=70)
    txt = ("ТЕСТ. " if TEST else "") + ", ".join(f"{k}: {v}" for k, v in c.most_common()) + (". " + stop if stop else "")
    open(OUT + "/itog.txt", "w", encoding="utf-8").write(txt + "\n"); print("ITOG", txt, flush=True)
    if os.environ.get("BF_NOPUSH"):
        return
    os.makedirs(HERE + "/otchet", exist_ok=True)
    subprocess.run(f"rm -rf {HERE}/otchet/* && cp -r {OUT}/report.csv {OUT}/itog.txt {OUT}/sheets {HERE}/otchet/", shell=True)
    g = lambda *a: subprocess.run(["git", "-C", HERE, "-c", "user.name=kandix-foto", "-c", "user.email=noreply@kandix.by", *a], capture_output=True, text=True)
    g("add", "-f", "otchet"); q = g("commit", "-m", "Отчёт по фото z-market"); print("COMMIT", q.returncode, (q.stdout + q.stderr)[-200:], flush=True)
    p = g("push", "-f", "origin", "HEAD:refs/heads/foto-otchet"); print("PUSH", "OK" if p.returncode == 0 else p.stderr[-200:], flush=True)


main()
