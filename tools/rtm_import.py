# -*- coding: utf-8 -*-
"""Товары rtm.by (запчасти для бытовой техники) для магазина.
    python3 tools/rtm_import.py КАТАЛОГ.json [ФОТО]     -> tools/rtm.json, img/<товар>/N.jpg
Берём только то, что есть в наличии у поставщика. Цена = розница rtm.by + 10%, округление вверх до 0,10 р.
После запуска: python3 tools/watermark.py && python3 tools/upgrade.py"""
import collections, glob, json, os, re, sys
from decimal import Decimal, ROUND_CEILING
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MARKUP = Decimal("1.10")
# раздел rtm.by -> (адрес раздела у нас, название, «для …», подраздел, если переносим целиком)
TOP = {"stiralnye-mashiny": ("stiralnye_mashiny", "стиральных машин", ""), "sushilnye-mashiny": ("stiralnye_mashiny", "стиральных машин", "Детали сушильных машин"),
       "kholodilniki": ("kholodilniki", "холодильников", ""), "myasorubki": ("myasorubki", "мясорубок", ""), "myasorubki-promyshlennye": ("myasorubki", "мясорубок", "Ножи и решётки для МИМ"),
       "pylesosy": ("pylesosy", "пылесосов", ""), "roboty-pylesosy": ("pylesosy", "пылесосов", "Детали роботов-пылесосов"), "plity-i-dukhovye-shkafy": ("plity_i_dukhovki", "плит и духовок", ""),
       "posudomoechnye-mashiny": ("posudomoechnye_mashiny", "посудомоечных машин", ""), "boylery": ("boylery", "бойлеров", ""), "kofemashiny-kofemolki": ("kofemashiny", "кофемашин и кофемолок", ""),
       "blendery": ("blendery", "блендеров", ""), "mikrovolnovye-pechi": ("mikrovolnovki", "микроволновок", ""), "khlebopechki": ("khlebopechki", "хлебопечек", ""),
       "kukhonnye-kombayny": ("kukhonnye_kombayny", "кухонных комбайнов", ""), "aerogrili": ("melkaya_kukhonnaya_tekhnika", "мелкой кухонной техники", "-"),
       "miksery": ("melkaya_kukhonnaya_tekhnika", "мелкой кухонной техники", "-"), "multivarki": ("melkaya_kukhonnaya_tekhnika", "мелкой кухонной техники", "-"),
       "elektrogrili": ("melkaya_kukhonnaya_tekhnika", "мелкой кухонной техники", "-"), "sokovyzhimalki": ("melkaya_kukhonnaya_tekhnika", "мелкой кухонной техники", "-"), "parogeneratory": ("melkaya_kukhonnaya_tekhnika", "мелкой кухонной техники", "-")}
NOM = dict(stiralnye_mashiny="Стиральные машины", kholodilniki="Холодильники", myasorubki="Мясорубки", pylesosy="Пылесосы", plity_i_dukhovki="Плиты и духовки", posudomoechnye_mashiny="Посудомоечные машины",
           boylery="Бойлеры", kofemashiny="Кофемашины и кофемолки", blendery="Блендеры", mikrovolnovki="Микроволновки", khlebopechki="Хлебопечки", kukhonnye_kombayny="Кухонные комбайны", melkaya_kukhonnaya_tekhnika="Мелкая кухонная техника")
SHORT = {"Нагревательные элементы (тэны)": "ТЭНы", "Нагреватели (тэны)": "ТЭНы", "Тэны для духовых шкафов": "ТЭНы духовок", "Уплотнители для духовых шкафов": "Уплотнители духовок", "Стекла духовых шкафов (духовок)": "Стёкла духовок",
         "Переключатели и таймеры для плит и духовых шкафов": "Переключатели и таймеры", "Прочее для плит и духовых шкафов": "Прочие детали", "Термостаты и термопары для плит и духовых шкафов": "Термостаты и термопары",
         "Конфорки для плит": "Конфорки", "Ручки переключения (регулировки)": "Ручки переключения", "Горелки, крышки, смесители": "Горелки и крышки", "Предохранители, диоды, моторчики вращения тарелки и др.": "Предохранители, диоды, моторчики",
         "Насосы (помпы)": "Насосы (помпы)", "Моторы (двигатели)": "Моторы", "Фильтры насоса (пробки)": "Фильтры насоса", "Обрамление люка, стекла, люки": "Люки, стёкла и обрамление", "Датчики": "Датчики", "Пластиковые элементы": "Пластиковые детали",
         "Щетки, насадки, аксессуары для пылесосов": "Щётки и насадки", "Угольные щетки": "Угольные щётки", "Чистящие средства от накипи": "Средства от накипи", "Ножки для стиральных машин": "Ножки", "Смазка для сальников и подшипников": "Смазка",
         "Оборудование и инструменты для ремонта холодильников": "Инструмент для ремонта", "Заслонки, нагреватели, таймеры оттайки": "Таймеры и нагреватели оттайки", "Прочие запчасти": "Прочие детали", "Решетки": "Решётки"}
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя", "a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch  y  e yu ya".split(" ")))
sl = lambda s: re.sub(r"[^a-z0-9]+", "_", "".join(TR.get(c, c) for c in s.lower())).strip("_")


def sub_name(n):
    n = SHORT.get(n, n)
    if n.startswith("Воздушные фильтры"): return "Воздушные фильтры"
    if n.startswith("Пылесборники"): return "Мешки и пылесборники"
    if n.startswith("Держатели (рамки)"): return "Мешки и пылесборники"
    if n.startswith("Двигатели (моторы)"): return "Двигатели"
    if n.startswith("Элементы корпусов пыл") or n in ("Трубки", "Фитинги", "Переходники (адаптеры)", "Рукоятки шлангов", "Шланги и элементы шлангов"): return n if n in ("Трубки",) else "Шланги, фитинги, корпус"
    return re.sub(r"\s*\(.*?\)$", "", n) if len(n) > 34 else n


src = json.load(open(sys.argv[1], encoding="utf-8"))
names, items, spec, jobs = src.get("jobs", {}), src["items"], src.get("spec", {}), []
photos = sys.argv[2] if len(sys.argv) > 2 else ""
busy = {os.path.basename(f)[:-5] for f in glob.glob(ROOT + "/p/*.html")}
old = json.load(open(HERE + "/rtm.json", encoding="utf-8")) if os.path.exists(HERE + "/rtm.json") else {"items": []}
slugs = {i["rid"]: i["slug"] for i in old["items"]}                       # адреса товаров не меняются при обновлении
busy -= set(slugs.values())
res, skip = [], collections.Counter()
for i in sorted(items, key=lambda i: int(i["id"])):
    if "Есть" not in i["st"] or not i["p"]: skip["нет в наличии или без цены"] += 1; continue
    tops = [c.split("/") for c in i["c"] if c.split("/")[0] in TOP]
    if not tops: skip["не запчасти (стеллажи, сауны)"] += 1; continue
    top, leaf = next((c for c in tops if c[0] != c[1]), tops[0])
    root, gen, forced = TOP[top]
    sub = "" if forced == "-" else forced or (sub_name(names.get(leaf, "Прочие детали")) if leaf != top else "Прочие детали")
    slug = slugs.get(i["id"])
    if not slug:
        slug = b = sl(i["u"].strip("/").split("/")[-1])[:90].strip("_"); n = 2
        while slug in busy: slug, n = f"{b}_{n}", n + 1
    busy.add(slug)
    pr = (Decimal(str(i["p"])) * MARKUP * 10).to_integral_value(ROUND_CEILING) / 10
    sp = {k.strip(" :"): v for k, v in spec.get(i["id"], {}).items() if k.strip(" :").lower() not in ("артикул", "наличие", "хит", "новинка", "в наличии")}
    br = [x.strip() for x in re.split(r"[,/;]", sp.get("Для производителей", "")) if x.strip() and len(x.strip()) < 25]
    res.append(dict(rid=i["id"], slug=slug, title=(lambda t: t[:1].upper() + t[1:])(re.sub(r"\s+", " ", i["t"]).strip()), sku=i["a"], price=float(pr), top=root, gen=gen, sub=sub, brands=br, specs=[[k, v] for k, v in sp.items() if k != "Для производителей"]))
cnt = collections.Counter((r["top"], r["sub"]) for r in res)
for r in res:                                                                # подразделы из 1–2 товаров сливаем
    if r["sub"] and cnt[(r["top"], r["sub"])] < 3: r["sub"] = "Прочие детали"
for r in res:
    r["path"] = [r["top"]] + ([f"{r['top']}_{sl(r['sub'])}"] if r["sub"] else [])
cats = {}
for r in res:
    cats[r["top"]] = ["Запчасти для " + r["gen"], NOM[r["top"]]]
    if r["sub"]: cats["/".join(r["path"])] = [r["sub"] if re.search(r" (для|роботов|сушильных) ", r["sub"]) else f"{r['sub']} для {r['gen']}", r["sub"]]
    for k in ("top", "gen", "sub"): del r[k]
json.dump({"cats": cats, "items": res}, open(HERE + "/rtm.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0, separators=(",", ":"))
print("товаров", len(res), "категорий", len(cats), dict(skip), "цены", min(r["price"] for r in res), "–", max(r["price"] for r in res))
for k, v in cats.items(): print("  ", k, "|", v, sum("/".join(r["path"]).startswith(k) for r in res)) if "/" not in k else 0
