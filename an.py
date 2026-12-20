import sys, re, glob, os, email, html
from email import policy
fs = sorted(glob.glob("/mnt/c/Users/*/Downloads/*.eml"), key=os.path.getmtime)
m = email.message_from_binary_file(open(fs[-1], "rb"), policy=policy.default)
b = m.get_body(preferencelist=("plain", "html"))
t = b.get_content()
if b.get_content_type() == "text/html":
    t = re.sub(r"<br\s*/?>|</p>|</div>", "\n", t); t = html.unescape(re.sub(r"<[^>]+>", "", t))
t = t.replace("+", "")
parts = re.split(r"(?m)^=== ", t)
calls = parts[1:]
want = int(sys.argv[1]) if len(sys.argv) > 1 else 0
print("файл", os.path.basename(fs[-1])[:30], "звонков", len(calls))
stat = {"empty": 0, "unheard": 0, "loop": 0}
for i, c in enumerate(calls, 1):
    lines = [l.strip() for l in c.split("\n") if l.strip()]
    head = lines[0]; body = lines[1:]
    if want:
        if i == want: print("\n".join([head] + body))
        continue
    mm = re.match(r"\d{4}-\d\d-\d\d (\d\d:\d\d):\d\d номер (\S+) \| (\d+) с \| итог: (.*)", head)
    tm, num, dur, out = mm.groups() if mm else (head[:5], "", "", head[:30])
    cl = [l[8:].strip() for l in body if l.startswith("Клиент:")]
    bt = [l[4:].strip() for l in body if l.startswith("Бот:")]
    emp = sum(1 for x in cl if not x); unh = sum(1 for x in bt if "не расслышал" in x)
    loop = len(bt) != len(set(bt)) and len(bt) > 2
    stat["empty"] += bool(emp); stat["unheard"] += bool(unh); stat["loop"] += loop
    first = next((x for x in cl if x), "")
    print("%2d %s %s %3ss %-18s e%d u%d %s %s" % (i, tm, num[-3:], dur, out[:18], emp, unh, "L" if loop else " ", first[:42]))
if not want: print(stat)
