#!/bin/sh
cd "$(dirname "$0")"; pkill -f bezfoto.py; pkill -f fajly.py; sleep 2
for i in 0 1 2; do nohup python3 bezfoto.py p$i >>~/bezfoto/log.txt 2>&1 & done
sleep 5; nohup python3 fajly.py >>~/bezfoto/log2.txt 2>&1 &
sleep 40; tail -4 ~/bezfoto/log.txt; tail -1 ~/bezfoto/log2.txt
