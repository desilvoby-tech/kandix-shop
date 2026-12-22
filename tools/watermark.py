# -*- coding: utf-8 -*-
"""
Водяной знак на крупные фото. Чистые исходники img/<товар>/ не меняются.
    python3 tools/watermark.py                                      # логотип Kandix + shop.kandix.by -> wm/ (для магазина)
    python3 tools/watermark.py --brand abisto --out ../abisto-foto  # те же фото с логотипом и адресом abisto.by
    python3 tools/watermark.py --text example.by                    # другой адрес в знаке
Логотипы: tools/theme/logo-kandix.png и logo-abisto.png.
Повторный запуск обрабатывает только новые и изменённые фото. При смене текста переделывает все.
Крупный исходник, если есть, лежит рядом как 1-big.jpg.
"""
import argparse, glob, hashlib, json, os, re
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STUBS = {"31effe9d863e368f5d2cef81002d9c87"}      # картинка «нет фото»
STYLE = "3"                                        # увеличить при смене вида знака, чтобы переделать все фото
# На этих фото остался чужой знак: свой поверх не ставим, нужно новое фото
SKIP = {"bn5x_akkumulyatornaya_batareya_deji_dlya_xiaomi_redmi_14c_poco_c75_5060mah"}


BRANDS = {"kandix": "shop.kandix.by", "abisto": "abisto.by"}
STRENGTH = {"kandix": .32}                        # доля от обычной непрозрачности: в магазине знак еле заметный


def mark(size, brand, text):
    """Полупрозрачные логотип и адрес по диагонали через центр. Белые с тёмным контуром, видны на любом фоне."""
    w, h = size
    k = 2
    target = min(w * .9, h * 1.6) * k
    font = lambda n: ImageFont.truetype(HERE + "/theme/wm-font.ttf", n)
    fs = max(18, int(100 * target / (font(100).getlength(text) + 215)))
    f = font(fs)
    lh, gap, st = int(fs * 1.85), int(fs * .3), max(2, fs // 16)
    logo = Image.open(f"{HERE}/theme/logo-{brand}.png")
    logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
    p = 3 * st
    box = (logo.width + gap + int(f.getlength(text)) + 2 * p, lh + 2 * p)
    fill = Image.new("L", box, 0)
    ImageDraw.Draw(fill).text((p + logo.width + gap, box[1] // 2), text, font=f, fill=255, anchor="lm")
    color = logo.mode == "RGBA"
    if not color: fill.paste(logo.convert("L"), (p, p))
    ring = fill.filter(ImageFilter.MaxFilter(2 * st + 1)).point(lambda v: v * 105 // 255)
    ring.paste(0, mask=fill)
    layer, white = Image.new("RGBA", box, (30, 45, 55, 0)), Image.new("RGBA", box, (255, 255, 255, 0))
    layer.putalpha(ring)
    white.putalpha(fill.point(lambda v: v * 125 // 255))
    layer = Image.alpha_composite(layer, white)
    if color:                                      # цветной логотип оставляем в своих цветах
        logo.putalpha(logo.getchannel("A").point(lambda v: v * 165 // 255))
        layer.alpha_composite(logo, (p, p))
    k_a = STRENGTH.get(brand, 1)
    if k_a != 1: layer.putalpha(layer.getchannel("A").point(lambda v: round(v * k_a)))
    layer = layer.rotate(18, expand=True, resample=Image.BICUBIC)
    return layer.resize((layer.width // k, layer.height // k), Image.LANCZOS)


def one(a):
    src, dst, brand, text = a
    im = Image.open(src).convert("RGB")
    im.thumbnail((1200, 1200), Image.LANCZOS)
    m = mark(im.size, brand, text)
    im.paste(m, ((im.width - m.width) // 2, (im.height - m.height) // 2), m)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=80, method=4)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--brand", choices=BRANDS, default="kandix")
    p.add_argument("--text", default="")
    p.add_argument("--out", default=ROOT + "/wm")
    p.add_argument("--src", default=ROOT + "/img")
    o = p.parse_args()
    o.text = o.text or BRANDS[o.brand]
    man = os.path.join(o.out, "manifest.json")
    old = json.load(open(man)) if os.path.exists(man) else {}
    new, jobs = {}, []
    for d in sorted(os.listdir(o.src)):
        if d in SKIP: continue
        for n in range(1, 6):
            s = next((x for x in (f"{o.src}/{d}/{n}-big.jpg", *sorted(glob.glob(f"{glob.escape(o.src)}/{glob.escape(d)}/{n}.*"))) if os.path.exists(x)), None)
            if not s: continue
            b = open(s, "rb").read()
            if hashlib.md5(b).hexdigest() in STUBS: continue
            key = f"{d}/{n}.webp"
            new[key] = hashlib.md5(b + (o.brand + o.text + STYLE + str(STRENGTH.get(o.brand, ""))).encode()).hexdigest()[:10]
            if old.get(key) != new[key] or not os.path.exists(f"{o.out}/{key}"): jobs.append((s, f"{o.out}/{key}", o.brand, o.text))
    for key in set(old) - set(new):
        if os.path.exists(f"{o.out}/{key}"): os.remove(f"{o.out}/{key}")
    with ProcessPoolExecutor() as ex:
        list(ex.map(one, jobs, chunksize=32))
    os.makedirs(o.out, exist_ok=True)
    json.dump(new, open(man, "w"), separators=(",", ":"), sort_keys=True)
    print(f"Знак «{o.text}»: всего {len(new)}, обработано {len(jobs)} -> {o.out}")
