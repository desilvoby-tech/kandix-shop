# Добавляет фото к товарам магазина на abisto.by (аккаунт Abisto), у которых фото ещё нет.
# Ничего не создаёт, не публикует и не удаляет: меняет только пустое поле photos. Можно прерывать и запускать снова.
# python3 abisto_foto.py ПАПКА_kandix-shop [сколько]     Ключ Supabase service_role спросит сам, ввод не виден и нигде не сохраняется.
import getpass, json, os, random, re, string, sys, time, urllib.error, urllib.parse, urllib.request
API = os.environ.get("ABISTO_API", "https://api.abisto.by")


def api(method, path, key, data=None, ctype="application/json", extra=None):
    h = {"apikey": key, "Authorization": "Bearer " + key, "Content-Type": ctype, **(extra or {})}
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(API + path, data=data, method=method, headers=h), timeout=60) as r:
                b = r.read(); return json.loads(b) if b[:1] in (b"[", b"{") else None
        except urllib.error.HTTPError as e:
            if e.code < 500 or n == 2: raise
        except OSError:
            if n == 2: raise
        time.sleep(3)


def main():
    root = sys.argv[1]; limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
    shop = [r[0] for r in json.load(open(root + "/search.json", encoding="utf-8"))]
    norm = lambda s: re.sub(r"[^a-z0-9]+", "", s.lower())[:78]
    n = {}
    for s in shop:
        if os.path.exists(f"{root}/wm/{s}/1.webp"): n.setdefault(norm(s), []).append(s)
    key = os.environ.get("ABISTO_TEST_KEY") or getpass.getpass("Ключ Supabase service_role для abisto (ввод не виден): ").strip()
    try:
        prof = api("GET", "/rest/v1/profiles?select=id&name=eq.Abisto", key)
    except urllib.error.HTTPError as e:
        sys.exit(f"Ключ не подошёл (HTTP {e.code})")
    if len(prof) != 1: sys.exit("Не нашёл ровно один профиль Abisto")
    uid = prof[0]["id"]; ads = []
    while True:
        r = api("GET", f"/rest/v1/ads?select=id,status,attrs,photos&user_id=eq.{uid}&order=id&limit=1000&offset={len(ads)}", key); ads += r
        if len(r) < 1000: break
    src = [(a, re.search(r"/([^/]+?)\.html", (a.get("attrs") or {}).get("src") or "")) for a in ads]
    src = [(a, m[1]) for a, m in src if m]
    todo = []
    for a, s in src:
        c = n.get(norm(s), []); c = [s] if s in c else c
        if not a.get("photos") and len(c) == 1: todo.append((a, c[0]))       # неоднозначные совпадения пропускаем
    print(f"Объявлений Abisto: {len(ads)}, из магазина: {len(src)}, без фото и фото готово: {len(todo)}", flush=True)
    ok = 0
    for i, (a, s) in enumerate(todo[:limit], 1):
        name = uid + "/" + "".join(random.choices(string.ascii_lowercase + string.digits, k=14))
        try:
            api("POST", "/storage/v1/object/photos/" + name, key, open(f"{root}/wm/{s}/1.webp", "rb").read(), "image/webp")
            api("PATCH", f"/rest/v1/ads?id=eq.{a['id']}", key, json.dumps({"photos": [name]}).encode(), extra={"Prefer": "return=minimal"}); ok += 1
        except Exception as e:
            print("не вышло", s, str(e)[:120], flush=True)
        if i % 50 == 0: print(f"{i}/{len(todo)}", flush=True)
    print(f"ГОТОВО: фото добавлено к {ok} объявлениям")


main()
