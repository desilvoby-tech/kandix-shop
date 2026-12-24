#!/bin/sh
# Запуск из ~/bf: sh go.sh. Работает в фоне, журнал ~/bezfoto/log.txt
cd "$(dirname "$0")" && mkdir -p ~/bezfoto
nohup python3 bezfoto.py "$@" >>~/bezfoto/log.txt 2>&1 &
sleep 20; tail -5 ~/bezfoto/log.txt
