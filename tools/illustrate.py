"""Иллюстрации (не фото) для товаров без фото: значок типа детали + название.
Запуск из корня репозитория: python3 tools/illustrate.py
Пишет img/<slug>/1.jpg и wm/<slug>/1.webp, правит страницы, списки и search.json."""
import json, re, os, glob, html
from PIL import Image, ImageDraw, ImageFont
R = [('battery', r'аккумулят|батарейк'), ('glasscam', r'стекло камер|стёкла камер|стекла камер'),
     ('prot', r'защитн|гидрогел|oca'), ('back', r'задн.{0,10}крышк|рамк|корпус'),
     ('display', r'дисплей|модуль|матриц|led'), ('flex', r'шлейф|плата|кнопк'),
     ('spk', r'динамик|микрофон'), ('sim', r'sim|сим|держател'), ('chip', r'микросхем|чип|bga|шарик'),
     ('conn', r'разъ[её]м|гнездо|usb|переходник|кабел|шнур|зарядк|блок питания'),
     ('tool', r'пинцет|отв[её]рт|бокорез|лезвие|лопатк|жало|паяльник|мультиметр|кисть|щ[её]тк|зажим|медиатор|струна'),
     ('liq', r'клей|флюс|лак|смазк|паста|очист|припой|сплав|оплётка|оплетка'),
     ('tape', r'скотч|прокладк|термоусад|салфет|плёнк|пленк'),
     ('screw', r'винт|сальник|подшипник|крестовин|манжет|шестер|шнек|нож|решётк|решетк|клапан|насос|петл'),
     ('cool', r'кулер|фильтр'), ('kb', r'клавиатур'), ('cam', r'камер'), ('ram', r'память|флешк|microsd')]
COL = dict(battery='#2e9b5f', glasscam='#3a6ea5', prot='#4b86c8', back='#6b5b95', display='#1f5f8b', flex='#c2802b',
           spk='#b04a5a', sim='#4d7c8a', chip='#2f3e46', conn='#7a6f2b', tool='#5c6b73', liq='#2b8a8a', tape='#a0527c',
           screw='#6d6d6d', cool='#3b7ea1', kb='#444444', cam='#3a3a5c', ram='#2b6e4f', box='#7b8794')
def fam(t):
    t = t.lower()
    if re.search(r'панель ящика|панели|полк', t): return 'box'
    for k, r in R:
        if re.search(r, t): return k
    return 'box'
S = 2
def draw(title, label, fam_override=None, icon_only=False):
    W = 600 * S
    im = Image.new('RGB', (W, W), '#eef3f8'); d = ImageDraw.Draw(im)
    f = fam_override or fam(title); c = COL[f]; cx, cy = 300 * S, 230 * S
    def rr(a, b, w, h, r, fill=c): d.rounded_rectangle([cx + a * S, cy + b * S, cx + (a + w) * S, cy + (b + h) * S], r * S, fill=fill)
    def ci(a, b, r, fill=c): d.ellipse([cx + (a - r) * S, cy + (b - r) * S, cx + (a + r) * S, cy + (b + r) * S], fill=fill)
    def ln(pts, w, fill=c): d.line([(cx + x * S, cy + y * S) for x, y in pts], fill=fill, width=w * S, joint='curve')
    if f == 'battery': rr(-110, -70, 200, 140, 18); rr(90, -30, 22, 60, 6); ln([(-60, 0), (-20, 0)], 12, '#fff'); ln([(30, 0), (70, 0)], 12, '#fff'); ln([(50, -20), (50, 20)], 12, '#fff')
    elif f in ('glasscam', 'cam'):
        for a, b, r in [(-60, -50, 60), (60, -30, 44), (-40, 70, 48)]: ci(a, b, r); ci(a, b, r * .62, '#dfe8f3'); ci(a, b, r * .3, '#142033')
    elif f == 'prot': rr(-85, -130, 170, 260, 26, '#c9dcef'); d.rounded_rectangle([cx - 85 * S, cy - 130 * S, cx + 85 * S, cy + 130 * S], 26 * S, outline=c, width=10 * S); ln([(-50, 60), (30, -90)], 8); ln([(-10, 90), (70, -60)], 8)
    elif f == 'back': rr(-90, -135, 180, 270, 30); rr(-65, -110, 70, 70, 16, '#f0ecf7')
    elif f == 'display': rr(-130, -85, 260, 170, 14); rr(-114, -69, 228, 138, 6, '#bcd7ee')
    elif f == 'flex': ln([(-130, 60), (-80, 40), (-40, -30), (10, -60), (60, -40), (90, 30), (130, 40)], 22); rr(-150, 35, 50, 50, 6, '#e8c46a'); rr(105, 15, 50, 50, 6, '#e8c46a')
    elif f == 'spk': ci(0, 0, 95); ci(0, 0, 55, '#e9eef5'); ci(0, 0, 22)
    elif f == 'sim': d.polygon([(cx + x * S, cy + y * S) for x, y in [(-60, -100), (30, -100), (70, -60), (70, 100), (-60, 100)]], fill=c); rr(-30, -30, 70, 80, 8, '#e8c46a')
    elif f == 'chip':
        rr(-70, -70, 140, 140, 10)
        for i in (-45, -15, 15, 45): ln([(i, -70), (i, -105)], 12); ln([(i, 70), (i, 105)], 12); ln([(-70, i), (-105, i)], 12); ln([(70, i), (105, i)], 12)
        ci(-40, -40, 10, '#8fa0ab')
    elif f == 'conn':
        rr(-100, -50, 200, 100, 16); rr(-70, -22, 140, 44, 8, '#dde6f0')
        for i in range(-55, 56, 22): d.rectangle([cx + i * S, cy - 8 * S, cx + (i + 10) * S, cy + 8 * S], fill='#e8c46a')
    elif f == 'tool': ln([(-90, 100), (70, -90)], 26); ln([(-40, 100), (110, -60)], 16)
    elif f == 'liq': rr(-45, -30, 90, 150, 18); rr(-22, -95, 44, 70, 8); rr(-30, 20, 60, 50, 6, '#fff')
    elif f in ('tape',): ci(0, 0, 100); ci(0, 0, 48, '#e9eef5')
    elif f == 'screw': ci(0, 0, 95); ci(0, 0, 42, '#e9eef5'); ci(0, 0, 18)
    elif f == 'cool':
        import math
        for i in range(5):
            a = i * 2 * math.pi / 5; ci(60 * math.sin(a), -60 * math.cos(a), 45)
        ci(0, 0, 24, '#e9eef5')
    elif f == 'kb':
        for r in range(3):
            for i in range(7): rr(-135 + i * 40, -65 + r * 48, 34, 38, 6)
    elif f == 'ram':
        rr(-130, -50, 260, 100, 8)
        for i in range(4): d.rectangle([cx + (-100 + i * 56) * S, cy - 30 * S, cx + (-60 + i * 56) * S, cy + 10 * S], fill='#14222c')
        for i in range(-120, 120, 14): d.rectangle([cx + i * S, cy + 50 * S, cx + (i + 8) * S, cy + 68 * S], fill='#e8c46a')
    else: rr(-100, -70, 200, 140, 10); d.rectangle([cx - 100 * S, cy - 20 * S, cx + 100 * S, cy - 10 * S], fill='#fff')
    if icon_only: return im.resize((600, 600), Image.LANCZOS)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28 * S)
    s = re.sub(r'\(.*?\)', '', title); s = re.sub(r'\s+', ' ', s).strip()
    lines, l = [], ''
    for w in s.split(' '):
        if d.textlength((l + ' ' + w).strip(), font=F) > 520 * S: lines.append(l); l = w
        else: l = (l + ' ' + w).strip()
    lines.append(l)
    if len(lines) > 3: lines = lines[:3]; lines[2] = lines[2].rsplit(' ', 1)[0] + '…'
    for i, t in enumerate(lines): d.text((300 * S, (430 + i * 38) * S), t, font=F, fill='#1d2b3a', anchor='ma')
    F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18 * S)
    d.text((580 * S, 575 * S), label, font=F2, fill='#7a8794', anchor='rs')
    return im.resize((600, 600), Image.LANCZOS)
E = html.escape
def main():
    s = json.load(open('search.json', encoding='utf-8'))
    miss = {x[0]: x[1] for x in s if not x[4]}
    for slug, title in miss.items():
        im = draw(title, 'Иллюстрация · shop.kandix.by')
        os.makedirs(f'img/{slug}', exist_ok=True); os.makedirs(f'wm/{slug}', exist_ok=True)
        im.save(f'img/{slug}/1.jpg', quality=88); im.save(f'wm/{slug}/1.webp', quality=88)
    names = list(miss)
    nop = '<img class="ph-img" src="/kandix-no-photo.png" width="600" height="600" loading="lazy" alt="Фото пока нет">'
    files = [f for f in glob.glob('**/*.html', recursive=True) if not f.startswith(('tools/', 'node_modules/'))]
    pat = re.compile(r'(href="/p/([^"/]+)\.html">)' + re.escape(nop))
    n = 0
    for f in files:
        t = open(f, encoding='utf-8').read(); o = t
        t = pat.sub(lambda m: m.group(1) + f'<img class="ph-img" src="/img/{m.group(2)}/1.jpg" width="600" height="600" alt="{E(miss[m.group(2)][:90])}" loading="lazy">' if m.group(2) in miss else m.group(0), t)
        if f.startswith('p/') and f[2:-5] in miss:
            slug = f[2:-5]; ti = E(miss[slug])
            t = t.replace('<div class="gal">' + nop + '</div>', f'<div class="gal"><a class="main" href="/wm/{slug}/1.webp"><img class="ph-img" src="/wm/{slug}/1.webp" width="600" height="600" alt="{ti}"></a></div>')
            t = t.replace('<meta property="og:image" content="https://shop.kandix.by/og-kandix.png">', f'<meta property="og:image" content="https://shop.kandix.by/img/{slug}/1.jpg">')
            t = re.sub(r'("seller":\{"@type":"Organization","name":"Kandix"\}\})\}', lambda m: m.group(1) + f',"image":["https://shop.kandix.by/wm/{slug}/1.webp"]}}', t, count=1)
        if t != o: open(f, 'w', encoding='utf-8').write(t); n += 1
    for f in glob.glob('c/**/items.json', recursive=True):
        t = open(f, encoding='utf-8').read()
        try: j = json.loads(t)
        except Exception: continue
        ch = False
        for it in j.get('i', []):
            if it[0] in miss and it[8] == '': it[8] = '1.jpg'; ch = True
        if ch: open(f, 'w', encoding='utf-8').write(json.dumps(j, ensure_ascii=False, separators=(',', ':'))); n += 1
    for x in s:
        if x[0] in miss: x[4] = '1.jpg'
    open('search.json', 'w', encoding='utf-8').write(json.dumps(s, ensure_ascii=False, separators=(',', ':')))
    print('товаров', len(miss), 'файлов изменено', n)
if __name__ == '__main__': main()
