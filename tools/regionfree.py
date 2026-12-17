"""Make a packed WAD region free: TMD region (u16 at 0x19c) -> 3 (all regions), then fakesign the TMD
(zero signature, brute-force the unused u16 at 0x1e2 until SHA-1 of the signed part starts with 00).
The ticket is left alone (it keeps Nintendo's signature).  usage: regionfree.py file.wad"""

import sys, struct, hashlib

p = sys.argv[1]
w = bytearray(open(p, "rb").read())
hs, _, _, cs, crl, ts, tm = struct.unpack(">IHHIIII", w[:0x18])
al = lambda x: (x + 63) & ~63
o = al(hs) + al(cs) + al(crl) + al(ts)
t = w[o : o + tm]
assert t[:4] == b"\x00\x01\x00\x01", "not an RSA-2048 TMD"
t[0x19C:0x19E] = b"\x00\x03"
t[4:0x104] = bytes(256)
for k in range(0x10000):
    t[0x1E2:0x1E4] = k.to_bytes(2, "big")
    if hashlib.sha1(t[0x140:]).digest()[0] == 0:
        break
else:
    raise SystemExit("fakesign failed")
w[o : o + tm] = t
open(p, "wb").write(w)
print("region free + fakesigned TMD (pad %04x)" % k)
