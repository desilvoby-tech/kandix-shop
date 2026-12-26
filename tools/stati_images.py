"""Обложки статей /stati/, список статей с картинками и блок «Статьи» на главной.
Запуск из корня репозитория: python3 tools/stati_images.py (повторный запуск безопасен)."""
import os, re, html, sys
sys.path.insert(0, 'tools')
import stati
from PIL import Image, ImageDraw, ImageChops
from illustrate import draw, COL
E = html.escape
FAM = {'kakoy-displey-vybrat': 'display', 'zamena-stekla-ili-displeya': 'prot', 'kogda-menyat-akkumulyator-telefona': 'battery',
       'telefon-ne-zaryazhaetsya': 'conn', 'kak-uznat-model-telefona': 'cam', 'kak-podobrat-matricu-noutbuka': 'display',
       'kak-vybrat-blok-pitaniya-noutbuka': 'conn', 'zalili-klaviaturu-noutbuka': 'kb', 'noutbuk-greetsya-i-shumit': 'cool',
       'stiralnaya-mashina-kakaya-detal-slomalas': 'screw', 'uplotnitel-holodilnika': 'tape', 'pylesos-ploho-tyanet': 'cool',
       'kak-zakazat-zapchasti-po-belarusi': 'box', 'remont-telefona-v-gomele-samomu-ili-v-servise': 'tool'}
CSS = ('<style id="art-css">.agrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin-top:12px}'
       '.acard{background:#fff;border:1px solid var(--line);border-radius:var(--r);overflow:hidden;display:block;color:var(--t)}'
       '.acard:hover{border-color:var(--a);text-decoration:none}.acard img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}'
       '.acard b{display:block;padding:10px 12px 4px;font-size:16px;line-height:1.3}.acard span{display:block;padding:0 12px 12px;color:var(--m);font-size:14px;line-height:1.35}'
       '.acard .tg{padding:10px 12px 0;color:var(--a);font-size:13px}img.cover{display:block;width:100%;max-width:600px;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:var(--r);margin:0 0 16px}</style>')
os.makedirs('stati/img', exist_ok=True)
for a in stati.ARTICLES:
    f = FAM[a['slug']]; ic = draw('', '', f, True).crop((120, 50, 480, 410)).resize((360, 360), Image.LANCZOS); bgc = ic.getpixel((2, 2))
    msk = Image.eval(Image.merge('L', [ImageChops.difference(ic.getchannel(i), Image.new('L', ic.size, bgc[i])) for i in range(3)][:1]), lambda v: 255 if v > 6 else 0)
    from PIL import ImageFilter
    full = ImageChops.lighter(ImageChops.lighter(*[ImageChops.difference(ic.getchannel(i), Image.new('L', ic.size, bgc[i])).point(lambda v: 255 if v > 6 else 0) for i in range(2)]), ImageChops.difference(ic.getchannel(2), Image.new('L', ic.size, bgc[2])).point(lambda v: 255 if v > 6 else 0)).filter(ImageFilter.GaussianBlur(0.8))
    im = Image.new('RGB', (800, 450), '#e6eef6'); d = ImageDraw.Draw(im)
    for y in range(450):
        k = y / 450; d.line([(0, y), (800, y)], fill=(int(236 - 18 * k), int(243 - 14 * k), int(250 - 8 * k)))
    im.paste(ic, (220, 45), full); im.save(f'stati/img/{a["slug"]}.webp', quality=86)
def cover_ext(a):
    return 'jpg' if os.path.isfile('stati/img/' + a['slug'] + '.jpg') else 'webp'
def card(a, tag=True):
    return (f'<a class="acard" href="/stati/{a["slug"]}.html"><img src="/stati/img/{a["slug"]}.{cover_ext(a)}" width="800" height="450" loading="lazy" alt="{E(a["title"])}">'
            + (f'<span class="tg">{E(a["tag"])}</span>' if tag else '') + f'<b>{E(a["title"])}</b><span>{E(a["desc"])}</span></a>')
def rw(path, fn):
    t = open(path, encoding='utf-8').read(); n = fn(t)
    if n != t: open(path, 'w', encoding='utf-8').write(n)
def addcss(t): return t if 'id="art-css"' in t else t.replace('</head>', CSS + '</head>', 1)
for a in stati.ARTICLES:
    def fa(t, a=a):
        t = addcss(t)
        if 'class="cover"' not in t: t = re.sub(r'(<article class="seo"><h1>.*?</h1>)', lambda m: m.group(1) + f'<img class="cover" src="/stati/img/{a["slug"]}.{cover_ext(a)}" width="800" height="450" alt="{E(a["title"])}">', t, count=1)
        return t.replace('<meta property="og:image" content="https://shop.kandix.by/og-kandix.png">', f'<meta property="og:image" content="https://shop.kandix.by/stati/img/{a["slug"]}.{cover_ext(a)}">')
    rw(f'stati/{a["slug"]}.html', fa)
def fl(t):
    t = addcss(t)
    body = ''.join(f'<h2>{E(g)}</h2><div class="agrid">' + ''.join(card(a, False) for a in stati.ARTICLES if a['tag'] == g) + '</div>' for g in dict.fromkeys(a['tag'] for a in stati.ARTICLES))
    return re.sub(r'<div class="seo">.*?</div></main>', lambda m: f'<div class="seo">{body}</div></main>', t, count=1, flags=re.S) if 'class="agrid"' not in t else t
rw('stati.html', fl)
def fi(t):
    t = addcss(t)
    if 'id="stati"' in t: return t
    pick = [a for a in stati.ARTICLES if a['slug'] in ('kakoy-displey-vybrat', 'kogda-menyat-akkumulyator-telefona', 'telefon-ne-zaryazhaetsya', 'noutbuk-greetsya-i-shumit', 'stiralnaya-mashina-kakaya-detal-slomalas', 'kak-zakazat-zapchasti-po-belarusi')]
    sec = '<section class="kg" id="stati"><h2>Статьи</h2><a href="/stati.html">Все статьи</a><div class="agrid">' + ''.join(card(a) for a in pick) + '</div></section>'
    i = t.rfind('<section class="seo">')
    return t[:i] + sec + t[i:]
rw('index.html', fi)
print('ok')
