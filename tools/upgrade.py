# -*- coding: utf-8 -*-
"""
Доработка магазина shop.kandix.by поверх результата shopgen.py.
    python3 tools/upgrade.py [ПАПКА_САЙТА]      (по умолчанию — корень репозитория)
Читает товары и категории из готовых страниц, пересобирает все страницы по шаблонам ниже.
Можно запускать повторно: названия, цены, адреса и фото не меняются.
"""
import collections, datetime, glob, hashlib, html, json, os, re, sys, urllib.parse
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo, stati

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
SITE = "https://shop.kandix.by"
PHONE, TEL = "+375 (29) 321-33-33", "+375293213333"
ADDR, HOURS = "г. Гомель, ул. Рогачёвская, 13", "Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00"
MAIL = "vtop100k@gmail.com"
OWNER = "ИП Купцов Д. И., УНП 491544930"      # как в реквизитах на kepler.by
DELIVERY = 5                      # курьер по Гомелю, р.
TG, VIBER = f"https://t.me/{TEL}", "viber://chat?number=%2B375293213333"
PER_PAGE = 48
E = html.escape
U = html.unescape
TODAY = datetime.date.today().isoformat()
rd = lambda p: open(p, encoding="utf-8").read()
price = lambda x: f"{x:.2f}".replace(".", ",")
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
LD = lambda o: '<script type="application/ld+json">' + J(o).replace("</", "<\\/") + "</script>"


def plural(n, a, b, c):
    return a if n % 10 == 1 and n % 100 != 11 else b if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else c


def goods(n):
    return f"{n:,}".replace(",", " ") + " " + plural(n, "товар", "товара", "товаров")


# ---------------------------------------------------------------- категории
BRAND = {
    "xiaomi_moduli_zashchitnye_stekla_akkumulyatory": "Xiaomi", "samsung_moduli_akkumulyatory": "Samsung",
    "apple_iphone_moduli_zashchitnye_stekla_akkumulyatory": "iPhone", "huawei_moduli_akkumulyatory": "Huawei и Honor",
    "zte_moduli_akkumulyatory": "Realme, Vivo, Oppo, Tecno, Infinix, ZTE", "nokia_akkumulyatory_dlya_telefonov": "Nokia, Lenovo, LG, Sony"}
PREFIX = {"xiaomi_moduli_zashchitnye_stekla_akkumulyatory": "Xiaomi", "samsung_moduli_akkumulyatory": "Samsung",
          "apple_iphone_moduli_zashchitnye_stekla_akkumulyatory": "iPhone", "huawei_moduli_akkumulyatory": "Huawei"}
# (начало адреса подкатегории, вид, короткое название)
SUB = [("moduli", "display", "Дисплеи"), ("akkumulyatory", "battery", "Аккумуляторы"), ("dinamiki", "sound", "Динамики и микрофоны"),
       ("kamery", "camera", "Камеры"), ("komplekty_metal", "plates", "Металлические пластины"),
       ("stekla_kamery_konteynery", "camglass", "Стёкла камер и держатели SIM"), ("konteynery", "sim", "Держатели и коннекторы SIM"),
       ("shleyfy", "flex", "Шлейфы, платы, кнопки"), ("skotchi", "tape", "Скотч для сборки и АКБ"),
       ("stekla_dlya_perekleyki", "reglass", "Стёкла для переклейки"), ("stekla_kamer", "camglass", "Стёкла камер"), ("vinty", "screws", "Винты"),
       ("zadnie_kryshki_korpusa", "cover", "Задние крышки и корпуса"), ("zadnie_kryshki", "cover", "Задние крышки и рамки"),
       ("zashchitnye", "film", "Защитные стёкла"), ("gidrogelevye", "film", "Гидрогелевые плёнки")]
LAP = {"akkumulyatory": ("battery", "Аккумуляторы"), "bloki_pitaniya": ("psu", "Блоки питания"), "klaviatury": ("keyboard", "Клавиатуры"),
       "kulera": ("fan", "Кулеры"), "ekrany": ("matrix", "Матрицы")}
LAPBR = {"apple_macbook": "Apple MacBook", "fujitsu_siemens": "Fujitsu-Siemens", "hp": "HP", "hp_compaq": "HP Compaq", "msi": "MSI",
         "lenovo_ibm": "Lenovo IBM", "packard_bell": "Packard Bell", "acer_packard_bell_emachines": "Acer, Packard Bell, eMachines"}
NAMES = {
    "akkumulyatory_noutbukov": ("battery", "Аккумуляторы для ноутбуков"), "bloki_pitaniya_noutbukov": ("psu", "Блоки питания для ноутбуков"),
    "klaviatury_noutbukov": ("keyboard", "Клавиатуры для ноутбуков"), "kulery_ventilyatory_noutbukov": ("fan", "Кулеры для ноутбуков"),
    "matritsy_noutbukov": ("matrix", "Матрицы для ноутбуков"), "petli_noutbukov": ("hinge", "Петли для ноутбуков"),
    "shleyfy_matrits_noutbukov": ("lvds", "Шлейфы матриц для ноутбуков"), "pamyat_noutbukov": ("ram", "Оперативная память для ноутбуков"),
    "privody_hdd_ssd_optibay_noutbukov": ("ssd", "SSD, HDD и Optibay для ноутбуков"), "fleshki_microsd_1": ("", "Флешки USB и карты MicroSD"),
    "shnury_blokov_pitaniya_noutbukov": ("cord", "Шнуры для блоков питания ноутбуков"), "universalnye_akkumulyatory": ("", "Универсальные аккумуляторы"),
    "bloki_pitaniya_zaryadki_telefonov_planshetov": ("", "Зарядки для телефонов и планшетов"),
    "kabeli_shnury_usb_telefonov_planshetov": ("", "USB-кабели для телефонов и планшетов"),
    "besprovodnye_naushniki": ("", "Наушники, колонки, аудиоаксессуары"), "led_podsvetka_dlya_tv": ("tvled", "LED-подсветка для телевизоров"),
    "gidrogelevye_zashchitnye_plenki_dlya_telefonov": ("film", "Гидрогелевые плёнки для телефонов"),
    "zapchasti_pristavok_sony_playstation": ("console", "Запчасти для Sony PlayStation"), "mikroskhemy": ("chip", "Микросхемы"),
    "chipy_bga": ("chip", "Чипы BGA"), "instrument": ("tool", "Инструмент для ремонта"), "oborudovanie": ("tool", "Оборудование для ремонта"),
    "raskhodnye_materialy_dlya_payki_i_remonta_tekhniki_1": ("supply", "Расходные материалы для пайки и ремонта"),
    "razemy_noutbukov_telefonov_planshetov_naushnikov_usb": ("conn", "Разъёмы для ноутбуков, телефонов, планшетов"),
    "naushnikov_audio_noutbukov_razemy": ("conn", "Аудиоразъёмы для ноутбуков"), "pitaniya_noutbuka_razemy": ("conn", "Разъёмы питания для ноутбуков"),
    "telefona_plansheta_razemy": ("conn", "Разъёмы для телефонов и планшетов"), "usb_razemy_noutbukov": ("conn", "USB-разъёмы для ноутбуков"),
    "arkhiv_": ("", "Разное"), "bokorezy_tonkogubtsy": ("tool", "Бокорезы и тонкогубцы"), "skalpelya_nozhi": ("tool", "Скальпели и ножи"),
    "otvertki": ("tool", "Отвёртки"), "shchetki": ("tool", "Щётки"), "prisoski": ("tool", "Присоски и зажимы"),
    "kabelya_pitaniya_iphone": ("tool", "Кабели питания iPhone"), "multimetry_testory": ("tool", "Мультиметры и тестеры"),
    "chistyashchie_sredstva_ochistiteli_plat": ("supply", "Очистители плат"), "ochistititeli_zhal": ("supply", "Очистители жал"),
    "opletka_dlya_vypaivaniya": ("supply", "Оплётка для выпаивания"), "oca_plenka_universalnaya": ("supply", "OCA-плёнка универсальная")}
INHERIT = {"instrument": "tool", "oborudovanie": "tool", "raskhodnye_materialy_dlya_payki_i_remonta_tekhniki_1": "supply"}

GROUPS = [
    ("appliance", "Запчасти для бытовой техники", "Стиральные машины, холодильники, пылесосы", "__BT__", " ".join(k for k in ("stiralnye_mashiny kholodilniki myasorubki pylesosy plity_i_dukhovki "
     "posudomoechnye_mashiny boylery kofemashiny blendery mikrovolnovki kukhonnye_kombayny khlebopechki melkaya_kukhonnaya_tekhnika").split())),
    ("laptop", "Запчасти для ноутбуков", "Клавиатуры, матрицы, кулеры и петли", '<i style="background-position:0% 0%"></i>',
     "klaviatury_noutbukov matritsy_noutbukov kulery_ventilyatory_noutbukov petli_noutbukov shleyfy_matrits_noutbukov"),
    ("storage", "Память и накопители", "Оперативная память, SSD, HDD и флешки", "/categories/optibay.jpg",
     "privody_hdd_ssd_optibay_noutbukov pamyat_noutbukov fleshki_microsd_1"),
    ("mobile", "Запчасти для телефонов", "Дисплеи, аккумуляторы, стёкла и крышки",
     "/img/displey_huawei_p_smart_z_honor_9x_y9s_y9_prime_2019_100_original_s_tachskrinom_chernyy/1.jpg",
     "xiaomi_moduli_zashchitnye_stekla_akkumulyatory samsung_moduli_akkumulyatory apple_iphone_moduli_zashchitnye_stekla_akkumulyatory "
     "huawei_moduli_akkumulyatory zte_moduli_akkumulyatory nokia_akkumulyatory_dlya_telefonov gidrogelevye_zashchitnye_plenki_dlya_telefonov"),
    ("parts", "Электронные компоненты", "Разъёмы, микросхемы, чипы и подсветка ТВ", '<i style="background-position:100% 0%"></i>',
     "razemy_noutbukov_telefonov_planshetov_naushnikov_usb mikroskhemy chipy_bga led_podsvetka_dlya_tv zapchasti_pristavok_sony_playstation"),
    ("accessories", "Аксессуары и кабели", "Наушники, переходники и USB-кабели", '<i style="background-position:0% 100%"></i>',
     "kabeli_shnury_usb_telefonov_planshetov perekhodniki besprovodnye_naushniki poleznye_veshchi"),
    ("tools", "Инструменты и расходники", "Пайка, термопасты и оборудование", "/img/mx_4_termopasta_arctic_cooling_4gr_mx4_4g/1.jpg",
     "instrument raskhodnye_materialy_dlya_payki_i_remonta_tekhniki_1 oborudovanie"),
    ("power", "Питание и аккумуляторы", "Батареи, зарядные устройства и шнуры",
     "/img/blok_pitaniya_dlya_asus_zenbook_ux301_ux302_ux32_ux52_19v_3_42a_65w_4x1_35mm_orig/1.jpg",
     "akkumulyatory_noutbukov bloki_pitaniya_noutbukov universalnye_akkumulyatory shnury_blokov_pitaniya_noutbukov bloki_pitaniya_zaryadki_telefonov_planshetov")]


def cat_info(path, h1):
    """(вид детали, полное короткое название, название внутри родителя, подпись)"""
    top, leaf = path[0], path[-1]
    if "/".join(path) in RTM["cats"]:
        return "bt", *RTM["cats"]["/".join(path)], ""
    if len(path) == 1 and top in BRAND:
        return "", "Запчасти для " + BRAND[top], BRAND[top], "Дисплеи, аккумуляторы, стёкла, крышки, шлейфы"
    if top in BRAND:
        for pre, kind, nm in SUB:
            if leaf.startswith(pre):
                return kind, f"{nm} для {BRAND[top]}", nm, ""
    m = re.match(r"(.+)_(akkumulyatory|bloki_pitaniya|klaviatury|kulera|ekrany)_noutbukov$", leaf)
    if m and len(path) > 1:
        kind, nm = LAP[m[2]]
        if m[2] == "ekrany":
            size = m[1].replace("_", ".") + "″"
            return kind, f"{nm} {size} для ноутбуков", size, ""
        b = LAPBR.get(m[1], m[1].replace("_", " ").title())
        return kind, f"{nm} для ноутбуков {b}", b, ""
    kind, nm = NAMES.get(leaf, (INHERIT.get(top, ""), h1.rstrip(". ")))
    return kind, nm, nm, ""


# ---------------------------------------------------------------- чтение данных
def split_models(v):
    out, depth, cur = [], 0, ""
    for part in re.split(r"( / |[()])", v):
        if part == "(": depth += 1
        if part == ")": depth = max(0, depth - 1)
        if part == " / " and not depth:
            out.append(cur); cur = ""
        else:
            cur += part
    return [x.strip() for x in out + [cur] if x.strip()]


COLORS = [("Чёрный", r"ч[её]рн|\bblack"), ("Белый", r"\bбел(ый|ая|ое)|\bwhite"), ("Золотой", r"золот|\bgold"), ("Серебристый", r"серебр|\bsilver"),
          ("Серый", r"\bсер(ый|ая|ое)\b|графит|graphite|space gr"), ("Синий", r"\bсин(ий|яя|ее)|\bblue"), ("Голубой", r"голуб"),
          ("Зелёный", r"зел[её]н|\bgreen"), ("Красный", r"красн|\bred\b(?! ?mi)"), ("Розовый", r"розов|\bpink"),
          ("Фиолетовый", r"фиолет|сирен|purple|лаванд"), ("Жёлтый", r"ж[её]лт|yellow"), ("Прозрачный", r"прозрачн")]


LABELS = json.load(open(HERE + "/labels.json")) if os.path.exists(HERE + "/labels.json") else {}   # метки поставщика (tools/labels.py)
WARRANTY = json.load(open(HERE + "/warranty.json")) if os.path.exists(HERE + "/warranty.json") else {}   # срок гарантии поставщика
MOVED = json.load(open(HERE + "/moved.json"))   # товары, чей адрес называл чужую модель: старый адрес → новый (со старого стоит переадресация)
RTM = json.load(open(HERE + "/rtm.json", encoding="utf-8")) if os.path.exists(HERE + "/rtm.json") else {"cats": {}, "items": []}   # запчасти для бытовой техники (tools/rtm_import.py)
STUBS = {"31effe9d863e368f5d2cef81002d9c87"}         # картинка-заглушка «нет фото», лежит у части товаров вместо снимка


def finish(it, slug):
    """Цвет, фото и метка товара."""
    specs = it["specs"]
    t = it["title"].lower()
    it["colors"] = [n for n, r in COLORS if re.search(r, t)] or [n for n, r in COLORS for k, v in specs if k == "Цвет" and re.search(r, v.lower())]
    d = f"{ROOT}/img/{slug}"
    ph = sorted(x for x in os.listdir(d) if re.fullmatch(r"[1-5]\.(jpe?g|png|webp)", x, re.I)) if os.path.isdir(d) else []
    it["ph"], it["big"], it["label"] = [], [], LABELS.get(slug, "")
    for x in ph[:5]:
        if os.path.getsize(f"{d}/{x}") < 40000 and hashlib.md5(open(f"{d}/{x}", "rb").read()).hexdigest() in STUBS:
            continue
        with Image.open(f"{d}/{x}") as im:
            it["ph"].append((f"/img/{slug}/{x}", *im.size))
        big = f"/wm/{slug}/{x.split('.')[0]}.webp"                 # крупное фото со знаком (tools/watermark.py)
        if os.path.exists(ROOT + big):
            with Image.open(ROOT + big) as im:
                it["big"].append((big, *im.size))
        else:
            it["big"].append(it["ph"][-1])


def load():
    items, own = [], {}
    for r in RTM["items"]:
        own[r["slug"]] = dict(slug=r["slug"], title=r["title"], sku=r["sku"], price=r["price"], path=tuple(r["path"]), ok=True, av="В наличии",
                              specs=[tuple(x) for x in r["specs"]], models=[(b, b) for b in r["brands"]])
    for f in sorted(set(glob.glob(ROOT + "/p/*.html")) | {f"{ROOT}/p/{x}.html" for x in own}):
        slug = os.path.basename(f)[:-5]
        if slug in MOVED: continue
        if slug in own:
            finish(own[slug], slug); items.append(own[slug]); continue
        s = rd(f)
        ld = next(json.loads(x.replace("<\\/", "</")) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
                  if '"Product"' in x)
        cr = re.search(r'<div class="crumbs">(.*?)</div>', s, re.S)[1]
        path = tuple(re.findall(r'href="/c/([^"]+)/"', cr)[-1].split("/"))
        av = re.search(r'class="av (\w+)">([^<]*)', s)
        specs = [(U(a), U(b)) for a, b in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", s)]
        specs = [(a.rstrip(". "), b) for a, b in specs if b.strip() not in ("<>", "") and a != "Ячейка"]
        it = dict(slug=slug, title=ld["name"], sku=str(ld.get("sku") or ""), price=float(ld["offers"]["price"]), path=path,
                  ok=av[1] == "ok", av=U(av[2]).split(" — ")[0], specs=specs, models=[])
        for k, v in specs:
            if k.startswith("Модель"):
                pre = PREFIX.get(path[0], "")
                for m in split_models(v):
                    full = m if not pre or re.match(rf"{pre}\b|Honor|Huawei", m, re.I) else f"{pre} {m}"
                    short = re.sub(r"\s+", " ", re.sub(r"\s*\((?!\d{4}\))[^()]*\)?", "", full)).strip(" .")
                    it["models"].append((short, full))
        finish(it, slug)
        items.append(it)
    canon = {}
    for it in items:                                     # один регистр для одинаковых моделей
        it["models"] = [(canon.setdefault(a.lower(), a), b) for a, b in it["models"]]
        it["mset"] = {a for a, _ in it["models"]}
    return items


# ---------------------------------------------------------------- тексты
ABOUT = {
    "display": ("Дисплейный модуль — экран вместе с сенсорным стеклом. Нужен, если изображение пропало, появились полосы или пятна, не работает сенсор.",
                "До приклейки подключите модуль и проверьте изображение и сенсор: после установки это сделать сложнее."),
    "battery": ("Аккумулятор на замену изношенному. Менять батарею пора, если устройство быстро разряжается, выключается на морозе или корпус начал вздуваться.",
                "Сверьте маркировку на старой батарее с названием товара. Вздувшийся аккумулятор не прокалывайте и не заряжайте."),
    "sound": ("Деталь для ремонта звука: динамик, звонок или микрофон. Нужна, если собеседник не слышен, звук хрипит или пропал.",
              "Перед заменой проверьте, не забита ли сетка пылью."),
    "camera": ("Камера на замену неисправной: когда снимок мутный, не фокусируется или приложение камеры не запускается.", "Сверьте форму разъёма и количество модулей."),
    "camglass": ("Стекло камеры. Меняют, если оно разбито или поцарапано, а сама камера исправна.", "Сверьте форму блока камер и цвет рамки."),
    "sim": ("Держатель или коннектор SIM-карты: на замену сломанному или потерянному лотку.", "Сверьте цвет корпуса и число SIM-карт."),
    "flex": ("Шлейф или плата для ремонта зарядки, кнопок, разъёмов или соединения между платами.", "Сверьте код модели: у версий одного телефона платы могут отличаться."),
    "tape": ("Скотч для сборки корпуса или крепления аккумулятора. Нужен после каждого вскрытия устройства.", "Перед приклейкой удалите остатки старого клея и обезжирьте поверхность."),
    "reglass": ("Стекло для переклейки: меняют только разбитое стекло, а рабочая матрица остаётся.", "Для работы нужны нагрев и сепаратор, проще отдать дисплей мастеру."),
    "cover": ("Корпусная деталь на замену разбитой или поцарапанной.", "Сверьте код модели, цвет и форму выреза под камеру."),
    "film": ("Защита экрана от царапин и трещин при падении.", "Перед наклейкой обезжирьте экран и уберите пылинки."),
    "keyboard": ("Клавиатура для ноутбука на замену залитой или с неработающими клавишами.", "Сверьте форму клавиши Enter, крепления и положение шлейфа со старой клавиатурой."),
    "matrix": ("Матрица для ноутбука: на замену разбитой, с полосами или пятнами.", "Сверьте диагональ, разрешение, число контактов разъёма и расположение креплений."),
    "fan": ("Кулер для ноутбука: на замену шумному или остановившемуся вентилятору.", "Вместе с кулером меняйте термопасту."),
    "hinge": ("Петли крышки ноутбука: на замену сломанным или разболтавшимся.", "Сверьте форму обеих петель, левой и правой."),
    "lvds": ("Шлейф матрицы ноутбука. Меняют, если изображение мерцает или пропадает при движении крышки.", "Сверьте число контактов и маркировку на старом шлейфе."),
    "psu": ("Блок питания для ноутбука на замену потерянному или неисправному.", "Сверьте напряжение, ток и размер штекера с вашим блоком."),
    "conn": ("Разъём для пайки на плату на замену расшатанному или сгоревшему.", "Сверьте форму, число контактов и посадочное место. Для замены нужен паяльник."),
    "chip": ("Микросхема для ремонта плат.", "Сверьте полную маркировку корпуса."),
    "tvled": ("LED-подсветка для телевизора. Нужна, если звук есть, а экран тёмный.", "Сверьте длину планок, число диодов и маркировку."),
    "ram": ("Оперативная память для ноутбука.", "Сверьте поколение (DDR3, DDR4, DDR5) и напряжение."),
    "bt": ("Запчасть для ремонта бытовой техники.", "Перед покупкой сверьте размеры, форму и код со старой деталью. Если сомневаетесь, пришлите фото и модель техники, поможем подобрать."),
    "tool": ("Товар для мастерской и домашнего ремонта техники.", ""), "supply": ("Расходный материал для пайки и ремонта техники.", "")}
INSTALL = {"display", "battery", "sound", "camera", "camglass", "sim", "flex", "reglass", "cover", "film", "keyboard", "matrix", "fan", "hinge", "lvds", "conn", "ram", "ssd", "chip", "tvled"}
FAQ = [("Как понять, что деталь подойдёт?", "Сверьте код модели (он указан на корпусе или в настройках устройства) и маркировку старой детали с названием товара. Если сомневаетесь, пришлите модель в Telegram или Viber, подберём."),
       ("Можно купить деталь сразу с установкой?", f"Да. Привезите устройство в сервис Kandix: {ADDR}. При заказе ремонта диагностика бесплатна, стоимость согласуем до начала работ."),
       ("Как получить заказ?", "Самовывоз в Гомеле, доставка по Гомелю 5 р. или Европочта по Беларуси с оплатой при получении.")]


def cut(t, n):
    t = t.strip(" .,")
    if len(t) > n:
        t = t[:n + 1].rsplit(" ", 1)[0]
    if t.count("(") > t.count(")"):
        t = t[:t.rfind("(")]
    return re.sub(r"[\s.,;:/(+\-–—]+$", "", t)


# ---------------------------------------------------------------- шаблоны
ICON = {
    "guard": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "tool": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.1-.6-.6-2.1z"/>',
    "truck": '<rect x="2" y="7" width="12" height="9" rx="1"/><path d="M14 10h4l3 3v3h-7"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="17.5" cy="17.5" r="1.8"/>',
    "card": '<rect x="2" y="6" width="20" height="13" rx="2"/><path d="M2 10h20"/><path d="M6 15h4"/>',
    "cart": '<circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.6 12h11l2-8H6"/>',
    "heart": '<path d="M12 20S4 15 4 9.2A4.2 4.2 0 0 1 12 7a4.2 4.2 0 0 1 8 2.2C20 15 12 20 12 20z"/>',
    "grid": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
    "send": '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/>', "chat": '<path d="M4 5h16v11H10l-5 4v-4H4z"/>'}


def ico(n, s=24):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{ICON[n]}</svg>')


MARK = "M92.8 20.4L91.1 20.2L87.8 21.1L85.3 21.2L84.4 21.0L82.9 19.6L82.1 19.5L79.8 21.4L77.3 24.4L77.9 25.6L81.8 30.9L84.6 36.7L86.6 43.7L86.9 52.0L86.5 56.7L84.6 63.2L82.5 67.8L80.8 70.5L77.1 75.3L73.8 78.4L67.9 82.4L63.4 84.6L56.7 86.5L52.2 86.9L43.7 86.6L39.6 85.6L35.5 84.1L34.6 84.2L22.1 92.1L21.4 92.9L22.1 93.9L26.9 96.7L28.1 97.0L33.2 92.7L34.0 92.3L35.4 92.3L42.5 94.6L43.2 95.5L43.9 98.1L56.0 98.1L56.8 95.3L57.3 94.6L64.1 92.4L65.9 92.3L67.4 93.2L71.2 96.7L72.4 97.0L79.6 92.8L79.7 91.1L78.8 87.7L78.8 84.9L79.0 84.2L83.8 79.3L84.8 78.8L85.8 78.7L92.2 79.7L93.2 79.1L96.7 73.0L97.0 71.8L92.5 66.4L92.3 64.6L94.6 57.4L95.5 56.7L98.1 56.0L98.1 43.9L95.3 43.1L94.5 42.4L92.4 35.8L92.3 34.0L92.7 33.2L97.0 28.1L96.9 27.2ZM49.9 93.3L50.6 93.5L51.4 94.8L51.2 96.2L50.3 97.1L49.3 96.9L48.5 95.6L48.8 93.9ZM93.5 49.3L94.3 48.7L95.6 48.5L96.9 49.3L97.1 50.3L96.2 51.2L94.8 51.4L93.5 50.6ZM94.3 1.8L92.2 1.8L91.5 2.8L28.5 43.3L28.3 44.1L28.7 44.8L42.1 58.1L42.5 59.0L42.4 59.9L41.7 61.0L6.1 97.1L5.6 98.1L7.8 98.1L8.3 97.2L71.5 56.5L71.6 55.7L57.8 41.8L57.4 40.9L57.5 40.0L58.2 38.9L93.9 2.7ZM77.9 6.0L73.0 3.2L71.8 2.9L66.7 7.2L65.9 7.6L64.6 7.6L57.4 5.4L56.7 4.4L56.0 1.8L43.9 1.8L43.1 4.6L42.4 5.4L35.8 7.5L34.0 7.6L32.5 6.7L28.7 3.2L27.5 2.9L20.4 7.1L20.2 8.8L21.1 12.1L21.2 15.0L20.8 15.8L16.1 20.6L15.4 21.1L14.1 21.2L7.7 20.2L6.7 20.8L3.2 26.9L2.9 28.1L7.2 33.2L7.6 34.0L7.6 35.4L5.4 42.5L4.4 43.2L1.8 43.9L1.8 56.0L4.6 56.8L5.4 57.5L7.5 64.1L7.6 65.9L7.2 66.7L2.9 71.8L3.0 72.7L7.1 79.6L8.8 79.7L12.1 78.8L14.7 78.7L15.8 79.1L17.1 80.3L17.9 80.4L20.1 78.5L22.6 75.5L22.2 74.6L20.0 71.8L17.3 67.6L14.4 60.6L13.3 56.2L13.0 47.8L13.4 43.2L15.4 36.4L17.3 32.2L19.2 29.2L22.8 24.7L26.7 21.1L32.1 17.4L36.7 15.3L43.2 13.4L47.5 13.0L56.3 13.3L60.4 14.3L64.4 15.8L65.4 15.7L77.9 7.8L78.5 7.1ZM2.9 49.4L4.0 48.6L5.1 48.5L6.0 48.8L6.6 50.0L6.0 51.1L4.4 51.4L3.0 50.6ZM49.6 2.9L50.6 3.0L51.4 4.4L51.1 6.0L50.0 6.6L49.3 6.4L48.5 5.1L48.8 3.7Z"      # знак Kandix: шестерёнка с молнией, контур с kandix.by
def pic(n, s=72):                                     # круглые фотозначки icons/*.webp
    return f'<img class="pic" src="/icons/{n}.webp" width="{s}" height="{s}" alt="">'


LOGO = f'<svg class="mark" width="38" height="38" viewBox="0 0 100 100" aria-hidden="true"><path fill="#1ea896" fill-rule="evenodd" d="{MARK}"/></svg>'
MENU = [("/delivery.html", "Доставка и оплата"), ("/garantiya.html", "Гарантия"), ("/ustanovka.html", "Установка"),
        ("/o-magazine.html", "О магазине"), ("/contacts.html", "Контакты")]
VER = ""
OUT = {}


def layout(title, body, desc, canon, head="", image="/og-kandix.png", typ="website", robots="", kw=""):
    t, d = E(title), E(desc)
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title>
<meta name="description" content="{d}">{f'<meta name="keywords" content="{E(kw)}">' if kw else ""}{robots}<link rel="canonical" href="{SITE}{canon}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#16222c">
<meta property="og:site_name" content="Kandix"><meta property="og:locale" content="ru_BY"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{SITE}{canon}"><meta property="og:type" content="{typ}"><meta property="og:image" content="{SITE}{image}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/s.css?v={VER}">{head}</head><body>
<header class="top"><div class="in"><a class="logo" href="/" aria-label="Kandix — на главную">{LOGO}<span>KANDIX<small>запчасти · Гомель</small></span></a>
<a class="catbtn" id="catbtn" href="/#catalog">{ico("grid", 20)}Каталог</a>
<nav class="mnav" aria-label="Меню">{"".join(f'<a href="{u}">{n}</a>' for u, n in MENU)}</nav>
<a class="repair" href="https://kandix.by/">Ремонт техники</a>
<a class="ic" href="/izbrannoe.html" aria-label="Избранное">{ico("heart")}<b id="favn" hidden></b></a><a class="ic" href="/cart.html" aria-label="Корзина">{ico("cart")}<b id="cartn" hidden></b></a><a id="cartsum" href="/cart.html" tabindex="-1" hidden></a></div></header>
<div class="srch"><input id="q" type="search" aria-label="Поиск по каталогу" placeholder="Модель, деталь или артикул" autocomplete="off"><div id="res"></div></div>
<main>{body}</main>
<footer><div class="in"><div class="fl">{"".join(f'<a href="{u}">{n}</a>' for u, n in [("/", "Каталог")] + MENU + [("/voprosy.html", "Вопросы и ответы"), ("/brendy.html", "Бренды"), ("/hity.html", "Хиты продаж"), ("/novinki.html", "Новинки"), ("/modeli.html", "Запчасти по моделям"), ("/stati.html", "Статьи"), ("/politika.html", "Персональные данные и cookie"), ("https://kandix.by/", "Ремонт техники")])}</div>
<b>Kandix</b> — {ADDR}. {OWNER}. Тел. <a href="tel:{TEL}">{PHONE}</a>, <a href="mailto:{MAIL}">{MAIL}</a>. {HOURS}.<br>
Цены указаны в белорусских рублях. Наличие и сроки поставки уточняйте по телефону. Информация на сайте не является публичной офертой.</div></footer>
<button id="chatbtn" type="button" aria-label="Открыть чат">{ico("chat", 28)}</button>
<script src="/search.js?v={VER}" defer></script></body></html>"""


def img(it, big=False, eager=False):
    if not it["ph"]:
        return '<img class="ph-img" src="/kandix-no-photo.png" width="600" height="600" loading="lazy" alt="Фото пока нет">'
    u, w, h = it["ph"][0]
    return f'<img class="ph-img" src="{u}" width="{w}" height="{h}" alt="{E(it["title"][:90])}"' + ("" if eager else ' loading="lazy"') + ">"


def data(it):
    return f'data-id="{it["slug"]}" data-t="{E(it["title"][:120])}" data-p="{price(it["price"])}" data-a="{E(it["sku"])}"'


LAB = {"hit": '<span class="bdg hit">Хит</span>', "new": '<span class="bdg new">Новинка</span>'}


def card(it, eager=False):
    badge = LAB.get(it["label"]) or ('<span class="bdg">Есть установка</span>' if CATS[it["path"]]["kind"] in INSTALL else "")
    return (f'<div class="card" data-p="{it["price"]:.2f}" data-s="{int(it["ok"])}"><a href="/p/{it["slug"]}.html">{badge}{img(it, eager=eager)}<div class="t">{E(it["title"])}</div></a>'
            f'<div class="price">{price(it["price"])} р.</div><div class="av {"ok" if it["ok"] else "wait"}">{E(it["av"])}</div>'
            f'<div class="cb"><button class="add" {data(it)}>В корзину</button><button class="fav" aria-label="В избранное" {data(it)}>{ico("heart", 20)}</button></div></div>')


def mini(its):
    return '<div class="grid minis">' + "".join(
        f'<a class="card" href="/p/{i["slug"]}.html">{LAB.get(i["label"], "")}{img(i)}<div class="t">{E(i["title"])}</div><div class="price">{price(i["price"])} р.</div></a>' for i in its) + "</div>"


def crumbs(path, last=None, extra=None):
    """Полный путь Каталог › Раздел › Категория › Товар и та же цепочка в BreadcrumbList."""
    ch = [("Каталог", "/")]
    for d in range(1, len(path) + 1):
        c = CATS[path[:d]]
        ch.append((c["full"] if d == 1 else c["in"], c["url"]))
    if last: ch.append(last)
    h = "".join(f'<a href="{u}">{E(n)}</a> › ' for n, u in ch[:-1]) + f"<span>{E(ch[-1][0])}</span>"
    return f'<div class="crumbs">{h}</div>', LD({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": a, "item": SITE + u} for n, (a, u) in enumerate(ch, 1)]})


def pager(base, n, cur):
    if n < 2: return ""
    out, last = [], 0
    for k in range(1, n + 1):
        if k in (1, n) or abs(k - cur) <= 2:
            if last and k - last > 1: out.append("<span>…</span>")
            out.append(f"<b>{k}</b>" if k == cur else f'<a href="{base}{"" if k == 1 else f"page{k}.html"}">{k}</a>')
            last = k
    return '<nav class="pages" aria-label="Страницы">' + "".join(out) + "</nav>"


def tg(text):
    return f"{TG}?text={urllib.parse.quote(text)}"


natural = lambda s: [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", s)]

def human(t, kind):
    """Название так, как деталь ищут: «Дисплей», а не «Модуль», «Аккумулятор BN5D», а не «BN5D АКБ»."""
    if kind == "display" or t.startswith("Модуль для "): t = re.sub(r"^Модуль\b( для)?", "Дисплей для", t)
    if kind == "battery":
        w = r"(?:аккумуляторная батарея|аккумулятор|аккум\.?|акб)"
        t = re.sub(rf"^((?:[A-Z0-9][\w./-]*\s)+?){w}(?=\s)", lambda m: "Аккумулятор " + m[1].strip(), t, flags=re.I) if re.match(r"[A-Z0-9]", t) else re.sub(rf"^{w}(?=\s)", "Аккумулятор", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip()


def kwords(*parts):
    out = []
    for x in parts:
        x = re.sub(r"[\s,;\"«»]+", " ", x).strip().lower()
        if x and x not in out: out.append(x)
    return ", ".join(out)[:250].rsplit(", ", 1)[0] if len(", ".join(out)) > 250 else ", ".join(out)


# ================================================================ сборка
items = load()
CATS = {}
tree = collections.defaultdict(list)
for it in items:
    for d in range(1, len(it["path"]) + 1):
        tree[it["path"][:d]].append(it)
for p, its in tree.items():
    f = f"{ROOT}/c/{'/'.join(p)}/index.html"
    h1 = re.sub(r" в Гомеле( и по Беларуси)?$", "", U(re.search(r"<h1>(.*?)</h1>", rd(f))[1])) if os.path.exists(f) else p[-1].replace("_", " ").capitalize()
    kind, full, inn, sub = cat_info(p, h1)
    CATS[p] = dict(kind=kind, full=full, sub=sub, url="/c/" + "/".join(p) + "/", n=len(its), **{"in": inn})
for it in items: it["title"] = human(it["title"], CATS[it["path"]]["kind"])   # одно и то же название в карточках, поиске, корзине и на странице
kids = collections.defaultdict(list)
for p in sorted(tree, key=lambda k: -len(tree[k])):
    if len(p) > 1: kids[p[:-1]].append(p)

theme = {n: rd(f"{HERE}/theme/{n}") for n in ("s.css", "search.js")}
menu = [[g[1], [[CATS[(c,)]["in"], CATS[(c,)]["url"]] for c in g[4].split() if (c,) in CATS]] for g in GROUPS[1:] + GROUPS[:1]]
menu = [g for g in menu if g[1]]
theme["search.js"] = theme["search.js"].replace("__MENU__", J(menu)).replace("__MOVED__", J(MOVED)).replace("__INFO__", J(MENU + [("https://kandix.by/", "Ремонт техники")]))
VER = hashlib.md5("".join(theme.values()).encode()).hexdigest()[:8]
OUT.update({"/" + k: v for k, v in theme.items()})

# --- страницы моделей: телефон, для которого есть детали разных типов
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя", "a b v g d e e zh z i y k l m n o p r s t u f h c ch sh sch _ y _ e yu ya".split()))
by_phone = collections.defaultdict(list)
for it in items:
    if it["path"][0] in BRAND:
        for m in it["mset"]: by_phone[(it["path"][0], m)].append(it)
MODEL = {}
for (b, m), its in sorted(by_phone.items(), key=lambda x: (x[0][0], natural(x[0][1]))):
    if len(its) < 6 or len({i["path"] for i in its}) < 3: continue
    u = re.sub(r"[^a-z0-9]+", "-", "".join(TR.get(ch, ch) for ch in m.lower().replace("+", " plus"))).strip("-")
    while f"/modeli/{u}.html" in {x["url"] for x in MODEL.values()}: u += "-2"
    MODEL[(b, m)] = dict(url=f"/modeli/{u}.html", its=its, name=m)
PLACES = "Минск, Брест, Витебск, Гродно, Могилёв и другие города"


def mlink(b, m):
    """Страница модели, а если её нет — фильтр в разделе."""
    return MODEL[(b, m)]["url"] if (b, m) in MODEL else f"/c/{b}/?model={urllib.parse.quote(m)}"


def span(its):
    a, z = min(i["price"] for i in its), max(i["price"] for i in its)
    return f"{price(a)} р." if a == z else f"от {price(a)} до {price(z)} р."


def allm(b):
    l = [x for (k, _), x in MODEL.items() if k == b]
    return f'<div class="chips"><b>Запчасти по моделям:</b>' + "".join(f'<a href="{x["url"]}">{E(x["name"])}</a>' for x in l) + "</div>" if l else ""


def guide(p, c, its):
    """Советы и цены внизу категории."""
    top, deep = p[0], len(p) > 1 and p[0] not in BRAND
    g = seo.BT.get(top) if c["kind"] == "bt" else seo.GUIDE.get(c["kind"])
    out = ""
    if len(p) == 1 and top in BRAND:
        g = ("Как найти деталь для своей модели", [seo.WHERE[BRAND[top]], "Выберите тип детали или модель. На странице модели собраны все подходящие запчасти: экран, аккумулятор, шлейфы, крышка, защитное стекло."], "kak-uznat-model-telefona")
    if g:
        h, ps, art = g
        out += f"<h2>{h}</h2>" + "".join(f"<p>{x}</p>" for x in (ps[:1] if deep else ps)) + (f'<p><a href="/stati/{art}.html">{E(stati.TITLE[art])}</a></p>' if art else "")
    cnt = collections.defaultdict(list)
    for i in its:
        for m in i["mset"]: cnt[m].append(i)
    best = sorted((m for m in cnt if len(cnt[m]) > 1), key=lambda m: (-len(cnt[m]), natural(m)))[:12]
    if len(best) > 3 and c["kind"] != "bt":
        out += (f"<h2>{E(c['full'])}: цены по моделям</h2><table class=sp>" + "".join(
            f'<tr><td><a href="{mlink(top, m) if top in BRAND else c["url"] + "?model=" + urllib.parse.quote(m)}">{E(m)}</a></td><td>{goods(len(cnt[m]))}, {span(cnt[m])}</td></tr>' for m in sorted(best, key=natural)) + "</table>")
    pr = sorted(i["price"] for i in its)
    out += (f"<h2>Купить в Гомеле и с доставкой по Беларуси</h2><p>{E(c['full'])} стоят {span(its)}" + (f", половина товаров — до {price(pr[len(pr) // 2])} р." if len(pr) > 7 else "") +
            f" Забрать заказ можно в Гомеле, ул. Рогачёвская, 13. По городу привезём за 5 р., по Беларуси отправим Европочтой: {PLACES}. Оплата при получении.</p>")
    return f'<section class="seo">{out}</section>'


# --- категории
faq = '<section class="faq"><h2>Вопросы и ответы</h2>' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ) + "</section>"
faq_bt = re.sub(r"<details><summary>Можно купить деталь сразу.*?</details>", "", faq).replace("(он указан на корпусе или в настройках устройства)", "(он указан на табличке техники)")
FILTER = ('<div class="tools"><select id="sort" aria-label="Сортировка"><option value="">По названию</option><option value="pa">Сначала дешевле</option>'
          '<option value="pd">Сначала дороже</option><option value="lb">Сначала хиты и новинки</option></select><button id="fbtn" type="button" aria-expanded="false">Фильтры</button><span id="fcount"></span></div>'
          '<div id="fbox" hidden></div>')
for p, its in tree.items():
    c = CATS[p]
    own = sorted(its, key=lambda i: i["title"])
    n = max(1, -(-len(own) // PER_PAGE))
    og = next((i["ph"][0][0] for i in own if i["ph"]), "/og-kandix.png")
    what, tip = ABOUT.get(c["kind"], ("", ""))
    cnt = collections.Counter(m for i in own for m in i["mset"])
    pm = [m for m, k in sorted(cnt.items(), key=lambda x: (-x[1], natural(x[0])))[:14] if k > 1]
    chips = ""
    if pm:
        chips = '<div class="chips"><b>Чаще всего в разделе:</b>' + "".join(f'<a href="{c["url"]}?model={urllib.parse.quote(m)}">{E(m)}</a>' for m in pm) + "</div>"
    subs = "".join(f'<a class="sec" href="{CATS[k]["url"]}"><img class="cat-img" loading="lazy" src="{next((i["ph"][0][0] for i in tree[k] if i["ph"]), "/kandix-no-photo.png")}" '
                   f'width="600" height="600" alt=""><b>{E(CATS[k]["in"])}</b><span>{goods(CATS[k]["n"])}</span></a>' for k in kids[p])
    sib = [k for k in kids[p[:-1]] if k != p] if len(p) > 1 else []
    near = ('<div class="chips"><b>Другие разделы:</b>' + "".join(f'<a href="{CATS[k]["url"]}">{E(CATS[k]["in"])}</a>' for k in sib) + "</div>") if sib else ""
    models, colors = sorted(cnt, key=natural), [x for x, _ in COLORS]
    mi = {m: k for k, m in enumerate(models)}
    types = [CATS[k]["in"] for k in kids[p]]
    ti = {k: j for j, k in enumerate(kids[p])}
    OUT[c["url"] + "items.json"] = J({"m": models, "c": colors, "t": types, "i": [
        [i["slug"], i["title"], price(i["price"]), sorted(mi[m] for m in i["mset"]), [colors.index(x) for x in i["colors"]], ti.get(i["path"][:len(p) + 1], -1),
         int(i["ok"]), i["sku"], i["ph"][0][0].rsplit("/", 1)[1] if i["ph"] else "", {"hit": 2, "new": 3}.get(i["label"], int(CATS[i["path"]]["kind"] in INSTALL))] for i in own]})
    lo = min(i["price"] for i in own)
    for k in range(1, n + 1):
        chunk = own[(k - 1) * PER_PAGE:k * PER_PAGE]
        url = c["url"] + ("" if k == 1 else f"page{k}.html")
        cr, ld = crumbs(p)
        intro = (f'<p class="cat-intro">{c["full"]}: {goods(len(own))}, цены от {price(lo)} р. {what} '
                 + ("Деталь можно купить с установкой в сервисе Kandix. " if c["kind"] in INSTALL or p[0] in BRAND else "") +
                 "Доставка по Гомелю 5 р., по Беларуси Европочтой.</p>") if k == 1 else ""
        body = (cr + f"<h1>{E(c['full'])} в Гомеле и по Беларуси</h1>" + intro + (f'<div class="grid subs">{subs}</div>' if subs and k == 1 else "") + (chips if k == 1 else "") + FILTER +
                f'<div class="grid" id="grid" data-src="{c["url"]}items.json">{"".join(card(i, k == 1 and not subs and j < 4) for j, i in enumerate(chunk))}</div>'
                f'<div id="more"></div>' + pager(c["url"], n, k) + near + (guide(p, c, own) if k == 1 else "") + (allm(p[0]) if k == 1 and len(p) == 1 and p[0] in BRAND else "") + ((faq_bt if c["kind"] == "bt" else faq) if k == 1 else ""))
        ld += LD({"@context": "https://schema.org", "@type": "ItemList", "numberOfItems": len(chunk), "itemListElement": [
            {"@type": "ListItem", "position": j, "url": f"{SITE}/p/{i['slug']}.html"} for j, i in enumerate(chunk, (k - 1) * PER_PAGE + 1)]})
        pg = "" if k == 1 else f", страница {k}"
        OUT[url + ("index.html" if k == 1 else "")] = layout(
            f"{cut(c['full'], 54)} — купить в Гомеле и Беларуси{pg} | Kandix", body,
            f"{c['full']}{pg}: {goods(len(own))}, цены от {price(lo)} р. Магазин в Гомеле, доставка по всей Беларуси, оплата при получении. Тел. {PHONE}.", url, ld, og, kw=kwords(c["full"], *pm[:5], "купить", "цена", "гомель", "беларусь", "доставка"))

# --- товары
by_model = collections.defaultdict(list)
for it in items:
    for m in it["mset"]: by_model[(it["path"][0], m)].append(it)
seen_titles = collections.Counter()
NOUN = {"display": "дисплей", "battery": "аккумулятор", "cover": "крышка", "reglass": "стекло для переклейки", "film": "защитное стекло", "flex": "шлейф", "camglass": "стекло камеры", "camera": "камера", "sound": "динамик", "sim": "держатель sim", "tape": "скотч"}
nouns = lambda kind, c: NOUN.get(kind, "запчасти для")
WITH = {"display": ("tape", "film"), "battery": ("tape", "cover"), "cover": ("tape", "camglass"), "reglass": ("tape", "film"), "flex": ("tape", "sound"), "sound": ("tape",), "camera": ("camglass", "tape"), "camglass": ("tape",)}
WHYW = {"tape": "скотч для сборки", "film": "защита нового экрана", "cover": "крышка, если старая треснула при снятии", "camglass": "стекло камеры", "sound": "динамик или микрофон"}


def describe(it, c, kind, head, what, own_text, tip, same):
    """Описание из данных самого товара: модели, параметры, место по цене среди похожих, что взять вместе."""
    b, ms, pr = it["path"][0], sorted(it["mset"], key=natural), it["price"]
    spec = [(k, v) for k, v in it["specs"] if not k.startswith(("Модель", "Страна", "Примеч", "Тест", "Категория", "Доступно", "Особен")) and len(v) < 60]
    o = f"<h2>Описание</h2><p>{E(head)}. {what}</p>"
    if own_text: o += f"<h3>Особенности</h3><p>{own_text}</p>"
    if spec and not own_text: o += "<h3>Параметры</h3><p>" + E("; ".join(f"{k[:1].lower() + k[1:] if not k[:2].isupper() else k}: {v}" for k, v in spec[:5])) + ".</p>"
    if ms and b in BRAND:
        codes = list(dict.fromkeys(y.strip() for _, full in it["models"] for cd in re.findall(r"\(([^()]*\d[^()]*)\)", full) for y in re.split(r"[,/]", cd) if re.fullmatch(r"[A-Z0-9][A-Za-z0-9-]{4,}", y.strip())))
        o += (f"<h3>Для каких телефонов</h3><p>" + (f"Деталь для {E(ms[0])}. " if len(ms) == 1 else f"Одна деталь подходит для {len(ms)} моделей: {E(', '.join(ms[:8]))}{' и других' if len(ms) > 8 else ''}. ") +
              (f"Код на корпусе или в настройках: {E(', '.join(codes[:6]))}. " if codes else "") + "Сверьте код своего телефона перед заказом.</p>")
    peers = [x for x in same if (x["mset"] & it["mset"] if it["mset"] and kind != "bt" else True)][:12]
    if peers:
        ps = [x["price"] for x in peers]
        place = ("Это самый доступный вариант" if pr < min(ps) else "Это самый дорогой вариант" if pr > max(ps) else "" if max(ps) - min(ps) < .01 else "Это верхняя граница цен" if pr == max(ps) else "Это нижняя граница цен" if pr == min(ps) else "По цене это середина выбора") if len(ps) > 1 and kind not in ("flex", "sound", "camera", "tape", "sim", "camglass") else ""
        li = ""
        for x in sorted(peers, key=lambda x: (abs(x["price"] - pr), x["slug"]))[:3]:
            d = x["price"] - pr
            li += f'<li><a href="/p/{x["slug"]}.html">{E(cut(human(x["title"], kind), 80))}</a> — ' + ("цена та же" if abs(d) < .005 else f"{'дороже' if d > 0 else 'дешевле'} на {price(abs(d))} р.") + "</li>"
        o += (f"<h3>{'Похожие детали' if not it['mset'] or kind == 'bt' else 'Другие детали этого типа для модели' if kind in ('flex', 'sound', 'camera', 'tape', 'sim', 'camglass') else 'Другие варианты для этой модели'} и цены</h3>" + (f"<p>{place}: похожие товары стоят {span(peers)} Этот — {price(pr)} р.</p>" if place else "") + f"<ul>{li}</ul>")
    if tip: o += f"<h3>Что проверить</h3><p>{tip}</p>"
    ext = []
    for k in WITH.get(kind, ()):
        need = {"battery": "аккум|акб", "cover": "крышк", "display": "диспле|сборк", "reglass": "диспле|сборк"}.get(kind, "крышк|сборк") if k == "tape" else ""
        l = [x for m in ms for x in by_model[(b, m)] if CATS[x["path"]]["kind"] == k and x["ok"] and re.search(need, x["title"], re.I)]
        if l: ext.append((k, min(l, key=lambda x: (x["price"], x["slug"]))))
    if ext and b in BRAND:
        o += "<h3>Что взять вместе</h3><ul>" + "".join(f'<li><a href="/p/{x["slug"]}.html">{E(cut(x["title"], 80))}</a>, {price(x["price"])} р. — {WHYW[k]}</li>' for k, x in ext) + "</ul>"
    return o + (f"<h3>Как купить</h3><p>Заберите в Гомеле на ул. Рогачёвской, 13 или закажите доставку: по городу 5 р., по Беларуси Европочтой. Оплата при получении." +
                (' <a href="/ustanovka.html">Установим в сервисе</a>.' if kind in INSTALL else "") + "</p>")


for it in items:
    p = it["path"]; c = CATS[p]; kind = c["kind"]; pr = price(it["price"])
    same, other, used = [], [], set()
    pool = {id(o): o for m in it["mset"] for o in by_model[(p[0], m)] if o is not it}.values()
    for o in sorted(pool, key=lambda o: (-len(o["mset"] & it["mset"]) / max(1, len(o["mset"])), o["title"], o["slug"])):
        if o["path"] == p:
            same.append(o)
        elif o["path"] not in used and o["ph"]:
            used.add(o["path"]); other.append(o)
    if len(same) < 4:
        w = set(re.findall(r"\w{2,}", it["title"].lower()))
        have = {id(o) for o in same}
        cand = [o for o in tree[p] if o is not it and id(o) not in have]
        same += sorted(cand, key=lambda o: (-len(w & o.setdefault("_w", set(re.findall(r"\w{2,}", o["title"].lower())))), abs(o["price"] - it["price"]), o["slug"]))[:4 - len(same)]
    name = it["title"].strip(" .")
    cr, ld = crumbs(p, (cut(it["title"], 70), f"/p/{it['slug']}.html"))
    spec = dict(it["specs"])
    brand = next((spec[k] for k in ("Бренд",) if spec.get(k)), "")
    what, tip = ABOUT.get(kind, ("", ""))
    if kind == "cover" and re.match(r"рамка", name, re.I): what = "Рамка дисплея на замену погнутой или треснувшей: на неё крепится экран."
    fits = [b for _, b in it["models"]]
    fit_html = ""
    if fits:
        fit_html = ('<section class="fit"><h2>Подходит для</h2><p>' + ", ".join(f'<a href="{mlink(p[0], a)}" title="Все запчасти для этой модели">{E(b)}</a>' for a, b in it["models"]) +
                    '</p><p class="mut">' + ("Нажмите на бренд, чтобы увидеть все детали для него." if kind == "bt" else "Нажмите на модель, чтобы увидеть все запчасти для неё.") + '</p></section>')
    own_text = " ".join(seo.attrs(kind, name))
    head = human(name, kind)
    h1 = human(it["title"], kind)
    desc_html = describe(it, c, kind, head, what, own_text, tip, same)
    sp = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in it["specs"])
    gal = f'<a class="main" href="{it["big"][0][0]}">{img(dict(it, ph=it["big"]), True, True)}</a>' if it["ph"] else img(it)
    if len(it["ph"]) > 1:
        gal += '<div class="thumbs">' + "".join(f'<button type="button" data-u="{it["big"][j - 1][0]}"><img src="{u}" width="{w}" height="{h}" loading="lazy" alt="Фото {j}"></button>' for j, (u, w, h) in enumerate(it["ph"], 1)) + "</div>"
    m = re.search(r"гаранти\S* (\d+ (?:месяц\w*|год\w*|лет))", name, re.I)
    w0 = WARRANTY.get(it["slug"])
    war = f"Гарантия {m[1]}." if m else f"Гарантия {w0[0]}{', действует и после установки' if w0[1] else ''}." if w0 else "Срок гарантии на деталь уточните перед покупкой."
    inst = ""
    if kind in INSTALL:
        inst = (f'<div class="note">{ico("tool", 28)}<div><b>Купите с установкой</b><p>Поставим деталь в сервисе Kandix: {ADDR}. При заказе ремонта диагностика бесплатна, стоимость согласуем до начала работ. '
                f'<a href="/ustanovka.html">Цены и порядок</a></p><a class="btn alt sm" href="{tg(f"Здравствуйте! Хочу записаться на установку: {name[:90]}, артикул " + it["sku"])}">Записаться в Telegram</a></div></div>')
    ask = f'<a class="btn alt" href="{tg(f"Здравствуйте! Сообщите о поступлении: {name[:90]}, артикул " + it["sku"])}">Сообщить о поступлении</a>' if not it["ok"] else ""
    body = (cr + f'<div class="prod"><div class="gal">{gal}</div><div><h1>{E(h1)}</h1><div class="sku">Артикул: <b>{E(it["sku"])}</b></div>'
            f'<div class="price big">{pr} р.</div><div class="av {"ok" if it["ok"] else "wait"}">{E(it["av"])}{"" if it["ok"] else " — срок поставки в Гомель уточняйте по телефону"}</div>'
            f'<div class="buy"><button class="btn add" {data(it)}>В корзину</button><a class="btn alt" href="tel:{TEL}">Позвонить</a>{ask}<button class="btn alt fav" aria-label="В избранное" {data(it)}>{ico("heart", 20)}</button></div>'
            f'<ul class="facts"><li>{pic("dostavka", 40)}<span>По Гомелю 5 р., по Беларуси Европочтой, самовывоз: ул. Рогачёвская, 13</span></li><li>{pic("oplata", 40)}<span>Оплата при получении или в магазине</span></li>'
            f'<li>{pic("garantiya", 40)}<span>{war} <a href="/garantiya.html">Условия гарантии</a></span></li></ul>{inst}</div></div>'
            f'<div class="info">{fit_html}{desc_html}' + (f'<h2>Характеристики</h2><table class=sp>{sp}</table>' if sp else "") + "</div>" +
            (f"<h2>Другие детали для {'этого бренда' if kind == 'bt' else 'этой модели'}</h2>{mini(other[:6])}" if other else "") + (f"<h2>Похожие товары</h2>{mini(same[:6])}" if same else "") +
            f'<div class="chips"><b>Ещё:</b><a href="{c["url"]}">{E(c["full"])}</a>' + (f'<a href="{CATS[p[:1]]["url"]}">{E(CATS[p[:1]]["full"])}</a>' if len(p) > 1 else "") +
            ('<a href="/c/instrument/lopatki/">Лопатки для вскрытия</a><a href="/c/instrument/otvertki/">Отвёртки</a>' if kind in INSTALL - {"conn", "chip", "film"} else "") + "</div>")
    d1 = f"{name}. " + (f"Подходит для: {', '.join(fits[:4])}. " if fits else "") + (what + " " if what else "") + (own_text + " " if own_text else "") + ("Доставка по Беларуси." if kind == "bt" else "Доставка по Беларуси, установка в сервисе Kandix в Гомеле.")
    prod = {"@context": "https://schema.org", "@type": "Product", "name": it["title"], "sku": it["sku"], "description": d1, "category": c["full"],
            "offers": {"@type": "Offer", "price": f"{it['price']:.2f}", "priceCurrency": "BYN", "availability": "https://schema.org/" + ("InStock" if it["ok"] else "BackOrder"),
                       "itemCondition": "https://schema.org/NewCondition", "url": f"{SITE}/p/{it['slug']}.html", "seller": {"@type": "Organization", "name": "Kandix"}}}
    if it["ph"]: prod["image"] = [SITE + u for u, _, _ in it["big"]]
    if brand: prod["brand"] = {"@type": "Brand", "name": brand}
    tail = f" — {pr} р., купить в Беларуси | Kandix"
    title = cut(head, 92 - len(tail)) + tail
    seen_titles[title] += 1
    if seen_titles[title] > 1:
        tail = f", {it['sku']}{tail}"
        title = cut(head, 92 - len(tail)) + tail
    OUT[f"/p/{it['slug']}.html"] = layout(title, body, f"{cut(head, 95)}. Цена {pr} р., артикул {it['sku']}. Доставка по Гомелю и всей Беларуси, оплата при получении.{' Установка в Гомеле.' if kind in INSTALL else ''}",
                                          f"/p/{it['slug']}.html", LD(prod) + ld, it["ph"][0][0] if it["ph"] else "/og-kandix.png", "product",
                                          kw=kwords(re.split(r" (?:для|к) |,|\(", head)[0], *[f"{nouns(kind, c)} {a}" for a, _ in it["models"][:4]], c["full"], f"артикул {it['sku']}", "купить в гомеле", "беларусь", "цена"))


# --- главная
def pick(cat, pats):
    out = []
    for r in pats:
        o = [i for i in tree[cat] if i["ph"] and i["ok"] and any(re.fullmatch(r, m, re.I) for m in i["mset"])]
        o = [i for i in o if i not in out]
        if o: out.append(min(o, key=lambda i: (len(i["mset"]), i["title"])))
    return out[:6]


I, X, S = "apple_iphone_moduli_zashchitnye_stekla_akkumulyatory", "xiaomi_moduli_zashchitnye_stekla_akkumulyatory", "samsung_moduli_akkumulyatory"
PICKS = [((I, "moduli_apple_iphone"), [f"iPhone {x}" for x in ("11", "12.*", "13", "XR", "14", "13 Pro", "XS")]),
         ((S, "moduli_samsung"), [rf"Samsung {x}\b.*" for x in ("A54", "A34", "A52", "A32", "A14", "A15", "A12", "A51")]),
         ((X, "akkumulyatory_xiaomi"), [rf"Xiaomi {x}.*" for x in ("Redmi Note 10", "Redmi Note 11", "Redmi Note 12", "Redmi 9", "Redmi Note 9", "Redmi 10", "Redmi Note 8")])]
sel = "".join(f'<section class="pick"><h2>{E(CATS[c]["full"])}</h2><a href="{CATS[c]["url"]}">Все {CATS[c]["n"]} →</a>{mini(pick(c, r))}</section>' for c, r in PICKS if c in CATS)
hits, news = [sorted((i for i in items if i["label"] == k), key=lambda i: i["title"]) for k in ("hit", "new")]


def spread(l, n=6):                                  # разные разделы, с фото
    out, used = [], set()
    for i in l:
        if i["ph"] and i["path"] not in used: used.add(i["path"]); out.append(i)
    return (out + [i for i in l if i["ph"] and i not in out])[:n]


for u, nm, l in (("/hity.html", "Хиты продаж", hits), ("/novinki.html", "Новинки", news)):
    if l:
        sel = f'<section class="pick"><h2>{nm}</h2><a href="{u}">Все {len(l)} →</a>{mini(spread(l))}</section>' + sel
        cr, ld = crumbs((), (nm, u))
        OUT[u] = layout(f"{nm}: запчасти в Гомеле | Kandix", f'{cr}<h1>{nm}</h1><div class="grid">{"".join(card(i) for i in l)}</div>',
                        f"{nm} в магазине запчастей Kandix в Гомеле: {goods(len(l))}. Доставка по Беларуси, установка в сервисе.", u, ld)
tiles = secs = ""
for gid, nm, sub, art, cs in GROUPS[1:] + GROUPS[:1]:
    ps = [(x,) for x in cs.split() if (x,) in CATS]
    if not ps: continue
    if art == "__BT__": art = next((i["ph"][0][0] for i in tree[("stiralnye_mashiny",)] if i["ph"]), "/kandix-no-photo.png")
    a = art if art.startswith("<") else f'<img src="{art}" width="142" height="142" alt="">'
    tiles += f'<a class="kc" href="#{gid}"><div class="art">{a}</div><strong>{nm}</strong><span>{sub}</span><em>{goods(sum(CATS[x]["n"] for x in ps))} <b aria-hidden="true">→</b></em></a>'
    secs += (f'<section class="kg" id="{gid}"><h2>{nm}</h2><a href="#catalog">К разделам ↑</a><div class="grid">' +
             "".join(f'<a class="sec" href="{CATS[x]["url"]}"><b>{E(CATS[x]["in"])}</b><span>{CATS[x]["sub"] + ", " if CATS[x]["sub"] else ""}{goods(CATS[x]["n"])}</span></a>' for x in ps) + "</div></section>")
tiles += ('<a class="kc" href="https://kandix.by/"><div class="art"><i style="background-position:100% 100%"></i></div><strong>Ремонт и сервис</strong><span>Ремонт и установка деталей в Гомеле</span>'
          '<em>Сайт сервиса <b aria-hidden="true">→</b></em></a>')
ben = "".join(f'<a href="{u}">{pic(i)}<span><b>{a}</b>{b}</span></a>' for u, i, a, b in [
    ("/delivery.html", "dostavka", "Доставка", "По Гомелю 5 р., по Беларуси Европочтой"), ("/contacts.html", "samovyvoz", "Самовывоз", "Ул. Рогачёвская, 13. Пн–Пт до 18:30, Сб–Вс до 16:00"),
    ("/delivery.html", "oplata", "Оплата", "При получении или в магазине"), ("/cart.html", "zakaz", "Онлайн-заказ", "Оформляйте на сайте в любое время"),
    ("/garantiya.html", "garantiya", "Гарантия", "На запчасти и на работу сервиса"), (TG, "podderzhka", "Поможем выбрать", "По телефону, в Telegram и Viber"),
    ("/novinki.html" if news else "#catalog", "novinki", "Новинки", "Свежие поступления"), ("https://kandix.by/otzyvy/", "otzyvy", "Отзывы", "Что говорят о сервисе")])
biz = {"@context": "https://schema.org", "@type": "Store", "@id": SITE + "/#store", "name": "Kandix", "url": SITE + "/", "telephone": TEL, "email": MAIL, "image": SITE + "/og-kandix.png",
       "logo": SITE + "/logo.svg", "priceRange": "BYN", "currenciesAccepted": "BYN", "openingHours": ["Mo-Fr 10:00-18:30", "Sa-Su 10:00-16:00"], "sameAs": ["https://kandix.by/"],
       "address": {"@type": "PostalAddress", "streetAddress": "ул. Рогачёвская, 13", "addressLocality": "Гомель", "addressCountry": "BY"}, "areaServed": [{"@type": "City", "name": "Гомель"}, {"@type": "Country", "name": "Беларусь"}]}
def top_models(b, n=12):
    l = sorted((x for (k, _), x in MODEL.items() if k == b), key=lambda x: (-len(x["its"]), natural(x["name"])))[:n]
    return "".join(f'<a href="{x["url"]}">{E(x["name"])}</a>' for x in l)


home_seo = ('<section class="seo"><h2>Запчасти по моделям телефонов</h2>' + "".join(f'<div class="chips"><b>{E(BRAND[b])}:</b>{top_models(b, 8)}</div>' for b in list(BRAND)[:5]) +
            f'<p><a href="/modeli.html">Все модели</a></p><h2>Полезные статьи</h2><ul>' + "".join(f'<li><a href="/stati/{a["slug"]}.html">{E(a["title"])}</a></li>' for a in stati.ARTICLES[:8]) +
            f'</ul><p><a href="/stati.html">Все статьи</a></p><h2>Магазин запчастей в Гомеле с доставкой по Беларуси</h2><p>Kandix продаёт детали для телефонов, ноутбуков и бытовой техники и сам их устанавливает: магазин и сервис работают по одному адресу, {ADDR}. '
            f'По Гомелю привозит курьер, в остальные города отправляем Европочтой: {PLACES}. Платите при получении.</p><p>Не знаете, какая деталь нужна? Пришлите модель или фото старой детали в <a href="{TG}">Telegram</a> или <a href="{VIBER}">Viber</a>, поможем подобрать.</p></section>')
home = (f'<div class="banner"><div><h1>Запчасти для телефонов, ноутбуков и бытовой техники в Гомеле и по всей Беларуси</h1><p>{goods(len(items))}. Купите деталь, а мы установим её в сервисе Kandix. При заказе ремонта диагностика бесплатна, на работу даём гарантию.</p>'
        f'<div class="buy"><a class="btn" href="/ustanovka.html">Установка в сервисе</a><a class="btn alt" href="{TG}">Подобрать деталь в Telegram</a></div></div></div>'
        f'<section class="k-benefits">{ben}</section><nav id="catalog" class="kgrid" aria-label="Категории товаров и сервис">{tiles}</nav>{sel}{secs}{home_seo}')
OUT["/index.html"] = layout("Запчасти для телефонов, ноутбуков и бытовой техники — Гомель, Беларусь | Kandix", home,
                            f"Магазин запчастей Kandix: {goods(len(items))}. Дисплеи, аккумуляторы, клавиатуры, детали бытовой техники. Гомель, доставка по всей Беларуси, установка в сервисе.", "/",
                            kw="запчасти для телефонов, запчасти для ноутбуков, запчасти для бытовой техники, дисплей, аккумулятор, купить в гомеле, доставка по беларуси", head=LD(biz) + LD({"@context": "https://schema.org", "@type": "WebSite", "name": "Kandix", "url": SITE + "/"}))


# --- модели
def ask_price(m, its, kinds, q):
    l = [i for i in its if CATS[i["path"]]["kind"] in kinds]
    return f"<details><summary>{q} {E(m)}?</summary><p>В магазине {goods(len(l))}, цена детали {span(l)} Работа мастера считается отдельно: ремонт телефона стоит от 30 р., точную сумму назовём после диагностики.</p></details>" if l else ""


DUO = {"display": ("displey", "Дисплей", "дисплея", ("дисплей", "дисплея", "дисплеев"), "kakoy-displey-vybrat"), "battery": ("akkumulyator", "Аккумулятор", "аккумулятора", ("аккумулятор", "аккумулятора", "аккумуляторов"), "kogda-menyat-akkumulyator-telefona")}
def duo(b, m, x, kind):
    """Страница «Дисплей для Samsung A52»: сравнение вариантов. Нужна, когда выбор из трёх и больше."""
    l = sorted((i for i in x["its"] if CATS[i["path"]]["kind"] == kind), key=lambda i: (i["price"], i["title"]))
    return l if len(l) >= 3 else []


def tech(t, kind):
    t = t.lower()
    if kind == "display":
        k = "Soft OLED" if "soft oled" in t else "Hard OLED" if "hard oled" in t else "OLED" if re.search(r"\boled|amoled", t) else "In-Cell" if re.search("in-?cell", t) else "TFT" if "tft" in t else "оригинал, по данным поставщика" if "оригинал" in t else "тип уточняйте"
        return k + (", в раме" if re.search(r"в рам|с рамкой", t) else ", без рамы")
    a = seo.num(r"(\d{3,5}) ?m ?ah", t)
    return f"{a} мА·ч" if a else "ёмкость уточняйте"


for (b, m), x in MODEL.items():
    for kind, (sl, N1, N2, N3, art) in DUO.items():
        l = duo(b, m, x, kind)
        if not l: continue
        u = x["url"][:-5] + f"-{sl}.html"
        x.setdefault("duo", []).append((u, N1))
        ch = [("Каталог", "/"), (CATS[(b,)]["full"], CATS[(b,)]["url"]), (m, x["url"]), (N1, u)]
        g = seo.GUIDE[kind]
        tab = "".join(f'<tr><td><a href="/p/{i["slug"]}.html">{E(cut(human(i["title"], kind), 90))}</a></td><td>{tech(i["title"], kind)}</td><td>{price(i["price"])} р.</td></tr>' for i in l)
        oth = [i for k in WITH[kind] for i in x["its"] if CATS[i["path"]]["kind"] == k][:6]
        body = ('<div class="crumbs">' + "".join(f'<a href="{y}">{E(n)}</a> › ' for n, y in ch[:-1]) + f'<span>{N1}</span></div><h1>{N1} для {E(m)}</h1><p class="cat-intro">Для {E(m)} есть {len(l)} {plural(len(l), *N3)}: цены {span(l)} '
                f'Самый доступный: {tech(l[0]["title"], kind)}. Купить можно в Гомеле или с доставкой по Беларуси, установим в своём сервисе.</p><h2>Сравнение вариантов и цен</h2><table class="sp cmpt">{tab}</table><h2>{N1} {E(m)}: товары</h2><div class="grid">{"".join(card(i) for i in l)}</div>'
                f'<section class="seo"><h2>{g[0]}</h2>' + "".join(f"<p>{y}</p>" for y in g[1]) + f'<p><a href="/stati/{art}.html">{E(stati.TITLE[art])}</a></p><h2>Замена {N2} {E(m)} в Гомеле</h2><h3>Сколько стоит</h3><p>Деталь: {span(l)} Работа считается отдельно, ремонт телефона от 30 р. Точную сумму назовём после диагностики и согласуем до начала работ.</p>'
                f'<h3>Где</h3><p>Сервис Kandix, {ADDR}. {HOURS}. <a href="/ustanovka.html">Как проходит установка</a></p><h3>Если вы в другом городе</h3><p>Отправим деталь Европочтой: {PLACES}. Оплата при получении.</p><p><a href="{x["url"]}">Все запчасти для {E(m)}</a></p></section>' + (f"<h2>Пригодится при замене</h2>{mini(oth)}" if oth else ""))
        OUT[u] = layout(f"{N1} {m} — купить в Беларуси, цена от {price(l[0]['price'])} р. | Kandix", body, f"{N1} для {m}: {len(l)} {plural(len(l), *N3)}, цены {span(l)} Сравнение вариантов, установка в Гомеле, доставка по всей Беларуси.", u,
            LD({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n, "name": q, "item": SITE + y} for n, (q, y) in enumerate(ch, 1)]}) +
            LD({"@context": "https://schema.org", "@type": "ItemList", "numberOfItems": len(l), "itemListElement": [{"@type": "ListItem", "position": n, "url": f"{SITE}/p/{i['slug']}.html"} for n, i in enumerate(l, 1)]}),
            next((i["ph"][0][0] for i in l if i["ph"]), "/og-kandix.png"), kw=kwords(f"{N1} {m}", f"замена {N2} {m}", f"купить {N1} {m}", "цена", "гомель", "беларусь"))
ORDER = ["display", "battery", "reglass", "cover", "film", "flex", "camglass", "camera", "sound", "sim", "tape"]
for (b, m), x in MODEL.items():
    its, grp = x["its"], collections.defaultdict(list)
    for i in its: grp[i["path"]].append(i)
    ks = sorted(grp, key=lambda k: (ORDER.index(CATS[k]["kind"]) if CATS[k]["kind"] in ORDER else 99, k))
    cr, ld = crumbs((b,), (m, x["url"]))
    codes = []
    for i in its:
        for a, full in i["models"]:
            if a == m:
                for cd in re.findall(r"\(([^()]*\d[^()]*)\)", full):
                    codes += [y.strip() for y in re.split(r"[,/]", cd) if re.fullmatch(r"[A-Z0-9][A-Za-z0-9-]{3,}", y.strip()) and y.strip() not in codes and not re.fullmatch(r"\d{4}", y.strip())]
    tab = "".join(f'<tr><td><a href="#g{n}">{E(CATS[k]["in"])}</a></td><td>{len(grp[k])} шт.</td><td>{span(grp[k])}</td></tr>' for n, k in enumerate(ks))
    names = [CATS[k]["in"].lower() for k in ks]
    body = (f'{cr}<h1>Запчасти для {E(m)}</h1><p class="cat-intro">Для {E(m)} есть {goods(len(its))}: {", ".join(names[:5])}{" и другое" if len(names) > 5 else ""}. Цены {span(its)} '
            f'Магазин в Гомеле, отправляем по всей Беларуси.' + (f' Коды модели: {E(", ".join(codes[:8]))}.' if codes else "") + f'</p>' + ("<p>Сравнить: " + ", ".join(f'<a href="{y}">{n} для {E(m)}</a>' for y, n in x.get("duo", [])) + "</p>" if x.get("duo") else "") + f'<table class="sp">{tab}</table>' +
            "".join(f'<h2 id="g{n}">{E(CATS[k]["in"])} для {E(m)}</h2><div class="grid">{"".join(card(i) for i in sorted(grp[k], key=lambda i: (i["price"], i["title"])))}</div>' for n, k in enumerate(ks)))
    l = [y for (bb, _), y in MODEL.items() if bb == b]
    j = l.index(x)
    near = "".join(f'<a href="{y["url"]}">{E(y["name"])}</a>' for y in l[max(0, j - 5):j + 6] if y is not x)
    body += (f'<section class="faq"><h2>Вопросы о ремонте {E(m)}</h2>' + ask_price(m, its, {"display"}, "Сколько стоит экран на") + ask_price(m, its, {"battery"}, "Сколько стоит аккумулятор для") +
             f'<details><summary>Поставите деталь?</summary><p>Да, в сервисе Kandix в Гомеле: {ADDR}. При заказе ремонта диагностика бесплатна. <a href="/ustanovka.html">Цены и порядок</a></p></details>'
             f'<details><summary>Как получить заказ в другом городе?</summary><p>Отправим Европочтой: {PLACES}. Оплата при получении.</p></details>'
             f'<details><summary>Как убедиться, что деталь подойдёт?</summary><p>{seo.WHERE[BRAND[b]]} Если сомневаетесь, пришлите код в Telegram или Viber, проверим.</p></details></section>'
             f'<div class="chips"><b>Соседние модели:</b>{near}<a href="{CATS[(b,)]["url"]}">Все запчасти для {E(BRAND[b])}</a></div>')
    first = [CATS[k]["in"].lower() for k in ks[:2]]
    ld += LD({"@context": "https://schema.org", "@type": "ItemList", "name": f"Запчасти для {m}", "numberOfItems": len(its), "itemListElement": [
        {"@type": "ListItem", "position": n, "url": f"{SITE}/p/{i['slug']}.html"} for n, i in enumerate(its, 1)]})
    OUT[x["url"]] = layout(f"Запчасти для {m}: {', '.join(first)} — купить в Беларуси | Kandix", body,
                           f"Запчасти для {m}: {goods(len(its))}, {', '.join(names[:4])}. Цены от {price(min(i['price'] for i in its))} р. Гомель, доставка по всей Беларуси, установка в сервисе.",
                           x["url"], ld, next((i["ph"][0][0] for k in ks for i in grp[k] if i["ph"]), "/og-kandix.png"), kw=kwords(f"запчасти {m}", *[f"{NOUN.get(CATS[k]['kind'], CATS[k]['in'])} {m}" for k in ks[:6]], *codes[:3], "купить", "гомель", "беларусь"))
cr, ld = crumbs((), ("Запчасти по моделям", "/modeli.html"))
OUT["/modeli.html"] = layout("Запчасти для телефонов по моделям — Гомель, Беларусь | Kandix", f'{cr}<h1>Запчасти для телефонов по моделям</h1><p class="cat-intro">Выберите телефон, и увидите все детали для него: экран, аккумулятор, шлейфы, крышку, защитное стекло. '
    f'Не знаете модель? <a href="/stati/kak-uznat-model-telefona.html">Как её узнать</a></p>' + "".join(f'<h2>{E(BRAND[b])}</h2>{allm(b).replace("<b>Запчасти по моделям:</b>", "").replace('"chips"', '"chips all"')}' for b in BRAND),
    f"Запчасти для {len(MODEL)} моделей Xiaomi, Samsung, iPhone, Huawei, Honor, Realme, Tecno, Infinix. Гомель, доставка по всей Беларуси.", "/modeli.html", ld)


# --- статьи
def fill(t):
    """{{c:путь}} — ссылка на категорию с ценой, {{u:адрес|текст}} — ссылка."""
    def cat(x):
        c = CATS[tuple(x[1].split("/"))]
        return f'<a href="{c["url"]}">{E(c["full"])}</a> (от {price(min(i["price"] for i in tree[tuple(x[1].split("/"))]))} р.)'
    return re.sub(r"\{\{u:([^|}]+)\|([^}]+)\}\}", r'<a href="\1">\2</a>', re.sub(r"\{\{c:([^}]+)\}\}", cat, t))


for a in stati.ARTICLES:
    u = f"/stati/{a['slug']}.html"
    ch = [("Каталог", "/"), ("Статьи", "/stati.html"), (a["title"], u)]
    rel = "".join(f'<li><a href="/stati/{o["slug"]}.html">{E(o["title"])}</a></li>' for o in stati.ARTICLES if o is not a and o["tag"] == a["tag"])
    body = ('<div class="crumbs">' + "".join(f'<a href="{y}">{E(n)}</a> › ' for n, y in ch[:-1]) + f'<span>{E(a["title"])}</span></div><article class="seo"><h1>{E(a["title"])}</h1>{fill(a["body"])}'
            f'<div class="note">{ico("tool", 28)}<div><b>Поможем подобрать деталь</b><p>Пришлите модель и фото в <a href="{TG}">Telegram</a> или <a href="{VIBER}">Viber</a>, или позвоните: <a href="tel:{TEL}">{PHONE}</a>. Магазин и сервис: {ADDR}. По Беларуси отправляем Европочтой.</p></div></div>' +
            (f"<h2>Читайте также</h2><ul>{rel}</ul>" if rel else "") + "</article>")
    OUT[u] = layout(f"{a['title']} | Kandix", body, a["desc"], u, LD({"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"], "datePublished": a["date"], "dateModified": a["date"],
        "image": SITE + "/og-kandix.png", "mainEntityOfPage": SITE + u, "author": {"@type": "Organization", "name": "Kandix", "url": SITE + "/"}, "publisher": {"@type": "Organization", "name": "Kandix", "logo": {"@type": "ImageObject", "url": SITE + "/og-kandix.png"}}}) +
        LD({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n, "name": q, "item": SITE + y} for n, (q, y) in enumerate(ch, 1)]}), typ="article", kw=kwords(*re.split(r"[:,] ", a["title"]), a["tag"], "запчасти", "ремонт", "гомель", "беларусь"))
cr, ld = crumbs((), ("Статьи", "/stati.html"))
OUT["/stati.html"] = layout("Статьи о ремонте телефонов, ноутбуков и бытовой техники | Kandix", f'{cr}<h1>Статьи о ремонте и подборе запчастей</h1><div class="seo">' + "".join(
    f"<h2>{t}</h2><ul>" + "".join(f'<li><a href="/stati/{a["slug"]}.html"><b>{E(a["title"])}</b></a><br>{E(a["desc"])}</li>' for a in stati.ARTICLES if a["tag"] == t) + "</ul>" for t in dict.fromkeys(a["tag"] for a in stati.ARTICLES)) + "</div>",
    "Как подобрать экран, аккумулятор, матрицу или деталь для стиральной машины и что проверить до ремонта. Советы магазина и сервиса Kandix в Гомеле.", "/stati.html", ld)


# --- служебные страницы
def page(url, title, desc, body, robots="", crumb=True):
    cr, ld = crumbs((), (title, url)) if crumb else ("", "")
    OUT[url] = layout(f"{PG_T.get(url, title)} | Kandix", f'{cr}<h1>{title}</h1><div class="hero">{body}</div>', desc, url, ld, robots=robots, kw="" if robots else kwords(PG_T.get(url, title), "запчасти", "kandix", "гомель", "беларусь"))


PG_T = {"/delivery.html": "Доставка запчастей по Гомелю и всей Беларуси, оплата", "/garantiya.html": "Гарантия на запчасти для телефонов и ноутбуков", "/ustanovka.html": "Установка запчастей в Гомеле: цены и порядок",
        "/o-magazine.html": "О магазине запчастей в Гомеле", "/contacts.html": "Контакты: магазин запчастей в Гомеле, адрес и часы работы", "/voprosy.html": "Вопросы о подборе и доставке запчастей"}
NOIDX = '<meta name="robots" content="noindex,follow">'
contact = f'<a href="tel:{TEL}">{PHONE}</a>, <a href="{TG}">Telegram</a>, <a href="{VIBER}">Viber</a>'
page("/delivery.html", "Доставка и оплата", "Доставка запчастей по всей Беларуси Европочтой: Минск, Брест, Витебск, Гродно, Могилёв. По Гомелю курьер 5 р., самовывоз. Оплата при получении.",
     f"""<h2 class="hp">{pic("dostavka", 56)}Доставка</h2><p><b>По Гомелю</b> — курьером, 5 р.</p><p><b>По Беларуси</b> — Европочтой, по тарифам Европочты. Отправляем в {PLACES}, где есть отделение Европочты.</p><h2 class="hp">{pic("samovyvoz", 56)}Самовывоз</h2><p>{ADDR}, {HOURS}.</p>
<p>Товары «под заказ» поставляются в Гомель; срок уточняйте: {contact}.</p><h2 class="hp">{pic("oplata", 56)}Оплата</h2><p>При получении на Европочте, курьеру или в магазине.</p>""")
page("/garantiya.html", "Гарантия", "Гарантия на запчасти в магазине Kandix в Гомеле: дисплеи для телефонов 1 месяц, как обратиться.",
     f"""<h2 class="hp">{pic("garantiya", 56)}Дисплеи для телефонов</h2><p>Гарантия 1 месяц. Она действует и на уже установленный дисплей.</p>
<h2 class="hp">{pic("upakovka", 56)}Другие детали</h2><p>Если срок гарантии указан в карточке товара, действует он. Если не указан, уточните его перед покупкой: {contact}. До установки подключите деталь и убедитесь, что всё работает.</p>
<h2>Установка в сервисе</h2><p>На работу мастера тоже даём гарантию. Срок записываем в документ, который вы получаете вместе с техникой.</p>
<h2>Если что-то не так</h2><p>1. Позвоните или напишите: {contact}.</p><p>2. Привезите деталь или устройство и документ о покупке либо ремонте: {ADDR}, {HOURS}.</p><p>3. Мастер проверит и устранит гарантийную неисправность.</p>""")
page("/ustanovka.html", "Установка в сервисе", "Установка запчастей в Гомеле: ремонт телефонов и ноутбуков от 30 р., бесплатная диагностика при заказе ремонта, гарантия.",
     f"""<p>Купите деталь в магазине и установите её в сервисе по тому же адресу: {ADDR}.</p><h2>Сколько стоит работа</h2>
<table class=sp><tr><td>Ремонт телефона</td><td>от 30 р.</td></tr><tr><td>Ремонт ноутбука</td><td>от 30 р.</td></tr><tr><td>Ремонт компьютера</td><td>от 35 р.</td></tr><tr><td>Чистка ноутбука с заменой термопасты</td><td>от 40 р.</td></tr></table>
<p>Цены ориентировочные. Точную назовём после диагностики и согласуем до начала работ. При заказе ремонта диагностика бесплатна. <a href="https://kandix.by/ceny-na-remont/">Все цены сервиса</a></p>
<h2>Как это проходит</h2><p>1. Вы называете модель, мы проверяем, что деталь подходит.</p><p>2. Привозите устройство, мастер проводит диагностику.</p><p>3. Согласуем цену, ставим деталь и проверяем при вас.</p>
<div class="buy"><a class="btn" href="{tg("Здравствуйте! Хочу записаться на установку. Модель устройства: ")}">Записаться в Telegram</a><a class="btn alt" href="tel:{TEL}">Позвонить</a></div>""")
page("/o-magazine.html", "О магазине", "Kandix — магазин запчастей и сервис по ремонту техники в Гомеле, ул. Рогачёвская, 13.",
     f"""<p class="hp">{pic("katalog", 72)}<span>Kandix — магазин запчастей и сервис по ремонту техники в одном месте: {ADDR}. В каталоге {goods(len(items))} для телефонов, ноутбуков, планшетов и мастерских.</span></p>
<p>Здесь можно купить деталь для самостоятельного ремонта или сразу заказать установку. Если не уверены, какая деталь нужна, пришлите модель устройства, подберём.</p>
<p>Работаем {HOURS}. Связь: {contact}.</p><p><a href="https://kandix.by/otzyvy/">Отзывы о сервисе</a> · <a href="https://kandix.by/">Сайт сервиса</a></p>""")
page("/contacts.html", "Контакты", f"Магазин запчастей Kandix: {ADDR}, {HOURS}, тел. {PHONE}.",
     f"""<p><b>Адрес:</b> {ADDR}</p><p><b>Телефон:</b> <a href="tel:{TEL}">{PHONE}</a></p><p><b>Мессенджеры:</b> <a href="{TG}">Telegram</a>, <a href="{VIBER}">Viber</a></p><p><b>Почта:</b> <a href="mailto:{MAIL}">{MAIL}</a></p><p><b>Режим работы:</b> {HOURS}</p>
<div class="buy"><a class="btn" href="https://yandex.by/maps/?text={urllib.parse.quote('Гомель, Рогачёвская улица, 13')}">Открыть на карте</a><a class="btn alt" href="https://kandix.by/">Ремонт техники</a></div>
<h2 class="hp">{pic("podderzhka", 56)}Не нашли деталь?</h2><form class="order" id="ask"><label>Модель устройства<input id="a_m" required></label><label>Какая деталь нужна<input id="a_d" required></label><button class="btn" type="submit">Отправить в Telegram</button></form>""")
page("/voprosy.html", "Вопросы и ответы", "Как подобрать запчасть, заказать доставку и установку в магазине Kandix в Гомеле.",
     "".join(f"<h2>{q}</h2><p>{a}</p>" for q, a in FAQ) + f'<h2>Чем отличаются дисплеи с пометками OR, Original, In-Cell?</h2><p>Пометка в названии указывает на исполнение экрана. Напишите нам модель телефона, подскажем разницу между вариантами: {contact}.</p>'
     '<h2>Как оформить возврат или обмен?</h2><p>Порядок описан на странице <a href="/garantiya.html">«Гарантия»</a>.</p>')
br = "".join(f"<h2>{E(CATS[(t,)]['full'])}</h2><div class='chips'>" + "".join(f'<a href="{CATS[k]["url"]}">{E(CATS[k]["in"])}</a>' for k in kids[(t,)]) + "</div>" for t in BRAND if (t,) in CATS)
br += "".join(f"<h2>{E(CATS[(t,)]['full'])}</h2><div class='chips'>" + "".join(f'<a href="{CATS[k]["url"]}">{E(CATS[k]["in"])}</a>' for k in kids[(t,)]) + "</div>"
              for t in ("akkumulyatory_noutbukov", "klaviatury_noutbukov", "kulery_ventilyatory_noutbukov", "bloki_pitaniya_noutbukov") if (t,) in CATS)
page("/brendy.html", "Бренды", "Запчасти по брендам: Xiaomi, Samsung, iPhone, Huawei, Honor, Realme, Asus, Acer, HP, Lenovo и другие.", br)
page("/politika.html", "Персональные данные и cookie", "Какие данные собирает магазин Kandix при заказе, зачем они нужны, кому передаются и как отозвать согласие.",
     f"""<p>Здесь описано, какие данные собирает сайт shop.kandix.by, зачем и что вы можете с этим сделать. Действует с 28.12.2026.</p>
<h2>Кто отвечает за данные</h2><p>Оператор: {OWNER}, 246022, {ADDR}, оф. 2. Телефон <a href="tel:{TEL}">{PHONE}</a>, почта <a href="mailto:{MAIL}">{MAIL}</a>. Данные обрабатываем по Закону Республики Беларусь от 7 мая 2021 г. № 99-З «О защите персональных данных».</p>
<h2>Заказ на сайте</h2><p><b>Какие данные:</b> имя, телефон, адрес или отделение Европочты, комментарий и состав заказа.</p><p><b>Зачем:</b> подтвердить наличие, передать заказ, выполнить гарантийные обязательства. Рекламу по этим данным не рассылаем.</p>
<p><b>Основание:</b> ваше согласие, которое вы даёте отметкой в форме заказа, и сам заказ. Без имени и телефона оформить заказ на сайте нельзя, но можно позвонить или прийти в магазин.</p>
<p><b>Что делаем с данными:</b> собираем, записываем, храним, уточняем, используем, передаём тем, кто указан ниже, и удаляем. Заказ попадает в нашу программу учёта, его видят сотрудники магазина и сервиса.</p>
<p><b>Сколько храним:</b> согласие действует до выполнения заказа и окончания гарантии или до его отзыва. Документы о продаже храним столько, сколько требует закон.</p>
<h2>Кому передаём</h2><ul><li>Европочте или курьеру — имя, телефон и адрес, если вы выбрали доставку.</li><li>Telegram, Viber или почтовому сервису, если вы сами отправляете заказ или пишете нам через них. Дальше действуют правила этих сервисов.</li><li>Государственным органам — только в случаях, предусмотренных законом.</li></ul>
<h2>Чат на сайте</h2><p>Чат открывается, только если вы нажали на его кнопку. Сообщения получают наши сотрудники и бот; часть ответов готовит сервис искусственного интеллекта, его серверы находятся за границей. Не пишите в чат паспортные данные, пароли и номера карт.</p>
<h2>Cookie и статистика</h2><p>Корзина, избранное и ваш выбор по cookie хранятся в памяти вашего браузера. Без них сайт не запомнит товары.</p>
<p>Яндекс Метрика включается только после кнопки «Принять». Она использует cookie, получает IP-адрес и сведения о браузере, записывает посещённые страницы, клики и движения по странице. Мы видим, откуда приходят покупатели и что на сайте неудобно. Поля с именем, телефоном, адресом и комментарием исключены из записи. Данные обрабатывает компания «Яндекс».</p>
<div class="buy"><button class="btn alt" type="button" id="ckreset">Изменить выбор по cookie</button></div>
<p>Сайт размещён на GitHub Pages (США). Этот хостинг, как любой другой, получает IP-адрес посетителя при загрузке страниц.</p>
<h2>Ваши права</h2><ul><li>Отозвать согласие в любой момент, без объяснения причин.</li><li>Узнать, какие ваши данные у нас есть и кому мы их передавали.</li><li>Исправить неточные данные.</li><li>Потребовать прекратить обработку и удалить данные, если для неё нет других законных оснований.</li><li>Пожаловаться в Национальный центр защиты персональных данных Республики Беларусь.</li></ul>
<p>Для этого напишите на <a href="mailto:{MAIL}">{MAIL}</a> или принесите заявление в магазин: {ADDR}. Укажите имя, телефон из заказа и суть просьбы. Сведения о ваших данных предоставим за 5 рабочих дней, остальные просьбы выполним за 15 дней. После отзыва согласия мы не сможем завершить заказ, который ещё не выдан.</p>""")
page("/izbrannoe.html", "Избранное", "Избранные товары", '<div id="favs"></div>', NOIDX)
way = "".join(f'<label class="way"><input type="radio" name="o_way" value="{v}" data-p="{p}"{" checked" if k == 0 else ""}><span><b>{n}</b>{t}</span></label>' for k, (v, p, n, t) in enumerate([
    ("Самовывоз: Гомель, ул. Рогачёвская, 13", 0, "Самовывоз", "Бесплатно. " + HOURS), ("Курьер по Гомелю", DELIVERY, "Курьер по Гомелю", f"{DELIVERY} р."),
    ("Европочта по Беларуси", 0, "Европочта", "По Беларуси, оплата при получении"), ("Установка в сервисе", 0, "Установка в сервисе", "Привезёте устройство, поставим деталь")]))
OUT["/cart.html"] = layout("Корзина | Kandix", f"""{crumbs((), ("Корзина", "/cart.html"))[0]}<h1>Корзина</h1><div class="cartg"><div><div id="cart"></div>
<div id="ordbox" class="hero" hidden><h2 id="oform">Оформление заказа</h2><form class="order" id="ord"><fieldset><legend>Как получить</legend>{way}</fieldset>
<label id="adr" hidden><span id="adrt">Адрес</span><input class="ym-disable-keys" id="o_city" autocomplete="street-address"></label>
<label>Имя<input class="ym-disable-keys" id="o_name" autocomplete="name" required></label><label>Телефон<input class="ym-disable-keys" id="o_phone" type="tel" autocomplete="tel" placeholder="+375 29 123-45-67" required></label>
<label>Комментарий<textarea class="ym-disable-keys" id="o_note" placeholder="Модель устройства, пожелания"></textarea></label><input id="o_web" name="website" tabindex="-1" autocomplete="off" hidden>
<label class="agree"><input type="checkbox" id="o_ok" required><span>Даю согласие на обработку имени, телефона и адреса для выполнения заказа. <a href="/politika.html" target="_blank">Как мы обращаемся с данными</a></span></label>
<div class="buy"><button class="btn" id="o_send" type="submit" value="crm" hidden>Отправить заказ</button><button class="btn alt" type="submit" value="tg">Отправить в Telegram</button><button class="btn alt" type="submit" value="vb">В Viber</button><button class="btn alt" type="submit" value="ml">Письмом</button></div></form>
<p id="ordmsg" role="status">Для Telegram, Viber и почты: откроется чат с готовым текстом заказа, останется нажать «Отправить». Или позвоните: <a href="tel:{TEL}">{PHONE}</a>.</p></div></div>
<aside id="sum" class="hero" hidden><h2>Ваш заказ</h2><dl><dt>Товары, <span id="s_n"></span></dt><dd id="s_sum"></dd><dt>Доставка</dt><dd id="s_ship"></dd><dt class="all">Итого</dt><dd class="all" id="s_all"></dd></dl><a class="btn" href="#oform">Оформить заказ</a><p class="mut">Оплата при получении или в магазине. Наличие подтвердим по телефону.</p></aside></div>""", "Корзина", "/cart.html", robots=NOIDX)
OUT["/404.html"] = layout("Страница не найдена | Kandix", f'<h1>Страница не найдена</h1><div class="hero"><p>Возможно, товар сняли с продажи. Найдите деталь через поиск выше или напишите нам: {contact}.</p>'
                          f'<div class="buy"><a class="btn" href="/">Перейти в каталог</a></div></div><nav class="kgrid">{tiles.replace(chr(34) + "#", chr(34) + "/#")}</nav>', "Страница не найдена", "/404.html", robots=NOIDX)
OUT["/logo.svg"] = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path fill="#12695e" fill-rule="evenodd" d="{MARK}"/></svg>'
OUT["/favicon.svg"] = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 124 124"><rect x="-12" y="-12" width="124" height="124" rx="26" fill="#16222c"/><path fill="#1ea896" fill-rule="evenodd" d="{MARK}"/></svg>'
OUT["/search.json"] = J([[i["slug"], i["title"], price(i["price"]), i["sku"], i["ph"][0][0].rsplit("/", 1)[1] if i["ph"] else ""] for i in items])
OUT["/robots.txt"] = f"User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /cart.html\nDisallow: /izbrannoe.html\n\nUser-agent: Yandex\nAllow: /\nDisallow: /tools/\nDisallow: /cart.html\nDisallow: /izbrannoe.html\nClean-param: model&color&type&min&max&sort&stock\n\nSitemap: {SITE}/sitemap.xml\n"
OUT["/f3a91c5e7b2d4086a1c9e4d7528b60af.txt"] = "f3a91c5e7b2d4086a1c9e4d7528b60af"          # ключ IndexNow (.github/workflows/indexnow.yml)

for a, b in MOVED.items():
    u = f"{SITE}/p/{b}.html"
    OUT[f"/p/{a}.html"] = f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Товар переехал | Kandix</title><link rel="canonical" href="{u}"><meta http-equiv="refresh" content="0;url={u}"></head><body><a href="{u}">Страница товара</a></body></html>'

# --- sitemap: дата меняется только у изменившихся страниц
old = {}
for f in glob.glob(ROOT + "/sitemap*.xml"):
    old.update(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", rd(f)))
loc = lambda k: SITE + re.sub(r"index\.html$", "", k)
norm = lambda s: re.sub(r"\?v=\w+", "", s)
changed, maps = 0, {"products": [], "categories": [], "pages": []}
model_images = json.loads(rd(f"{HERE}/model-images.json"))
def model_card(match):
    src = model_images.get(match[2], "/kandix-no-photo.png")
    return match[1] + f'<img src="{E(src)}" width="128" height="128" loading="lazy" decoding="async" alt="">'
for page in ("/index.html", "/modeli.html", "/"):
    if page in OUT:
        cards = re.sub(r'class="(chips(?: all)?)"(?=>(?:<b>[^<]+</b>)?<a href="/modeli/)', r'class="\1 model-grid"', OUT[page])
        OUT[page] = re.sub(r'(<a href="/modeli/([^"]+)\.html">)', model_card, cards)

for k, v in OUT.items():
    f = ROOT + k
    before = rd(f) if os.path.exists(f) else None
    diff = before is None or norm(before) != norm(v)
    changed += diff
    if k.endswith(".html") and k not in ("/404.html", "/cart.html", "/izbrannoe.html") and k[3:-5] not in MOVED:
        g = "products" if k.startswith("/p/") else "categories" if k.startswith("/c/") else "pages"
        maps[g].append(f"<url><loc>{loc(k)}</loc><lastmod>{TODAY if diff else old.get(loc(k), TODAY)}</lastmod></url>")
    if before != v:
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "w", encoding="utf-8") as h: h.write(v)
X_ = '<?xml version="1.0" encoding="UTF-8"?>\n'
NS = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
for g, u in maps.items():
    open(f"{ROOT}/sitemap-{g}.xml", "w", encoding="utf-8").write(f"{X_}<urlset {NS}>\n" + "\n".join(u) + "\n</urlset>\n")
open(ROOT + "/sitemap.xml", "w", encoding="utf-8").write(f"{X_}<sitemapindex {NS}>" + "".join(
    f"<sitemap><loc>{SITE}/sitemap-{g}.xml</loc><lastmod>{max(re.findall(r'<lastmod>([^<]+)', ''.join(u)))}</lastmod></sitemap>" for g, u in maps.items()) + "</sitemapindex>\n")
with open(ROOT + "/tools/bez-foto.csv", "w", encoding="utf-8-sig") as h:       # список для съёмки
    h.write("Артикул;Товар;Категория;Цена;Ссылка\n" + "".join(f'{i["sku"]};"{i["title"].replace(chr(34), chr(39))}";{CATS[i["path"]]["full"]};{price(i["price"])};{SITE}/p/{i["slug"]}.html\n'
                                                            for i in sorted(items, key=lambda i: (i["path"], i["title"])) if not i["ph"]))
print(f"Товаров {len(items)}, категорий {len(CATS)}, файлов {len(OUT)}, изменено {changed}, без фото {sum(not i['ph'] for i in items)}, с моделями {sum(bool(i['mset']) for i in items)}")
