#!/bin/sh
# Публикация фото: 1) пересборка страниц shop.kandix.by, 2) фото на abisto.by. Запускает владелец: sh ~/shopimg/bf/vse.sh
set -e; B=$(cd "$(dirname "$0")" && pwd)
cd ~/shopimg/ks && git pull --ff-only
python3 tools/upgrade.py
git reset -q; git add -A -- . ':!/*.py' ':!/tools/__pycache__'; git diff --cached --quiet || git commit -q -m "Фото товаров: пересборка страниц"
git push && echo "МАГАЗИН ГОТОВ: фото появятся через несколько минут"
python3 "$B/abisto_foto.py" ~/shopimg/ks
