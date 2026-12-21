# shop.kandix.by

Магазин запчастей Kandix (Гомель, ул. Рогачёвская, 13). Статический сайт, GitHub Pages.

## Как собирается
1. `zmarket/shopgen.py` (репозиторий kontakty-obshchie) делает страницы из каталога поставщика: цена = розница поставщика +10%.
2. `python3 tools/upgrade.py [ПАПКА_САЙТА]` из этого репозитория накладывает дизайн, тексты, фильтры, разметку и sitemap.
   **Запускать после каждой пересборки `shopgen.py`**, иначе сайт вернётся к старому виду. Запускать повторно безопасно. Нужен Pillow.

`shopgen.py` очищает папку назначения. Собирайте в отдельную папку, затем скопируйте в неё `img/`, `wm/`, `categories/`, `og-kandix.png`, `kandix-no-photo.png` и `sitemap*.xml` (из них берутся даты).

## Что где менять
- `tools/theme/s.css` — палитра и стили, `tools/theme/search.js` — поиск, фильтры, корзина, избранное. Файлы `s.css` и `search.js` в корне создаются из них.
- `tools/upgrade.py` — шаблоны страниц, названия категорий, описания, подборки на главной.
- `tools/bez-foto.csv` — товары без фото, обновляется при сборке.

## Фото и водяной знак
- `img/<slug>/1.jpg` … `5.jpg` — чистые фото без знака: превью в списках и исходники. `1-big.jpg` — крупный чистый исходник, если есть.
- `wm/<slug>/1.webp` — крупное фото со знаком, показывается в карточке товара. Руками не править.
- `python3 tools/watermark.py` — логотип Kandix и адрес shop.kandix.com. Другой адрес: `--text shop.kandix.by`.
- `python3 tools/watermark.py --brand abisto --out ../abisto-foto` — те же фото с логотипом Абисто и адресом abisto.by.
- Порядок после новых фото: `watermark.py`, затем `upgrade.py`. Готовит фото NOUT-6 (`~/shopimg/shopimg2.py`).

## Метки «Хит» и «Новинка»
`python3 tools/labels.py ПУТЬ/zmitems.jsonl.gz` берёт метки поставщика, затем `upgrade.py`.

## Заказы
Корзина отправляет заказ в CRM: `https://crm.kepler.by/api/public/shop-order` (репозиторий kepler-crm). Если сервер не отвечает, кнопка скрыта и остаются Telegram, Viber и почта.
