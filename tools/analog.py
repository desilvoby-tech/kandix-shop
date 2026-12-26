"""Фото аналога для товаров без своего фото (26.12.2026): снимок такого же товара другой фирмы/комплектации с подписью «Фото аналога».
Пары - tools/analog.json {товар: товар-источник}. Запуск из корня: python3 tools/analog.py. Своё фото появилось - уберите пару и положите его в img/."""
import json, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watermark
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
def make(src, crop):
    big = f'img/{src}/1-big.jpg'; im = Image.open(big if os.path.exists(big) else f'img/{src}/1.jpg').convert('RGB')
    if crop: im = im.crop((int(im.width * .07), int(im.height * crop[0]), int(im.width * .93), int(im.height * crop[1])))
    box = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox()
    if box: im = im.crop(box)
    k = min(560 / im.width, 510 / im.height); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    c = Image.new('RGB', (600, 600), 'white'); c.paste(im, ((600 - im.width) // 2, 12 + (510 - im.height) // 2))
    return c
def label(c):
    d = ImageDraw.Draw(c); w = d.textlength('Фото аналога', font=F)
    d.rounded_rectangle([300 - w / 2 - 16, 540, 300 + w / 2 + 16, 596], 10, fill='#e8eef4'); d.text((300, 567), 'Фото аналога', font=F, fill='#33475b', anchor='mm'); return c
def main():
    cfg = json.load(open('tools/analog.json', encoding='utf-8'))
    for slug, v in cfg.items():
        c = make(v['src'], v.get('crop')); label(c.copy()).save(f'img/{slug}/1.jpg', quality=88, optimize=True)
        m = watermark.mark(c.size, 'kandix', watermark.BRANDS['kandix']); w = c.convert('RGBA')
        w.alpha_composite(m, (max(0, (600 - m.width) // 2), max(0, (600 - m.height) // 2))) if m.width <= 600 and m.height <= 600 else None
        label(w.convert('RGB')).save(f'wm/{slug}/1.webp', quality=86)
    print('товаров', len(cfg))
if __name__ == '__main__': main()
