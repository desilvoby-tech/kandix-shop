#!/bin/sh
cd "$(dirname "$0")" && nohup python3 fajly.py >>~/bezfoto/log2.txt 2>&1 &
sleep 25; tail -3 ~/bezfoto/log2.txt
