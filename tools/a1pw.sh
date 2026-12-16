#!/bin/bash
# Обновить пароль SIP (секция [a1-auth]) в Asterisk и перерегистрироваться у A1.
# Пароль вводится скрыто и никуда, кроме конфига Asterisk, не пишется.
set -e
F=$(grep -rl '^\[a1-auth\]' /etc/asterisk/ | head -n1)
if [ -z "$F" ]; then echo "Не нашёл секцию [a1-auth] в /etc/asterisk"; exit 1; fi
echo "Файл: $F"
read -r -s -p "Новый пароль SIP из ВАТС (ввод не виден): " P; echo
[ -n "$P" ] || { echo "Пустой пароль — ничего не меняю"; exit 1; }
cp -p "$F" "$F.bak.$(date +%Y%m%d%H%M%S)"
P="$P" python3 - "$F" <<'PY'
import os, re, sys
f = sys.argv[1]; pw = os.environ["P"]
lines = open(f).read().split("\n"); out = []; sec = None; done = False
for l in lines:
    m = re.match(r"^\[([^\]]+)\]", l)
    if m: sec = m.group(1)
    if sec == "a1-auth" and re.match(r"^\s*password\s*=", l):
        l = "password=" + pw; done = True
    out.append(l)
if not done:
    i = next(k for k, l in enumerate(out) if l.startswith("[a1-auth]"))
    out.insert(i + 1, "password=" + pw)
open(f, "w").write("\n".join(out))
PY
unset P
asterisk -rx 'module reload res_pjsip.so' >/dev/null
sleep 2
asterisk -rx 'pjsip send register a1-reg' >/dev/null || true
sleep 5
asterisk -rx 'pjsip show registrations'
