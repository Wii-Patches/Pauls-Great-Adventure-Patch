"""List Shift-JIS strings in a DOL: offset, byte length (incl. NUL padding room), text."""

import sys, re

d = open(sys.argv[1], "rb").read()
pat = re.compile(rb"(?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e]){3,}\x00")
for m in pat.finditer(d):
    b = m.group()[:-1]
    if not re.search(rb"[\x81-\x9f\xe0-\xef][\x40-\xfc]", b):
        continue
    try:
        t = b.decode("cp932")
    except UnicodeDecodeError:
        continue
    if not re.search(r"[぀-ヿ一-鿿＀-￯]", t):
        continue
    end = m.end()
    while end < len(d) and d[end] == 0:
        end += 1
    print(f"{m.start():#08x} {end - m.start():4d} {t}")
