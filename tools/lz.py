"""Nintendo LZ10 / LZ11 (de)compression."""

import sys


def decompress(d):
    t = d[0]
    size = d[1] | d[2] << 8 | d[3] << 16
    p = 4
    if size == 0:
        size = int.from_bytes(d[4:8], "little")
        p = 8
    out = bytearray()
    while len(out) < size:
        flags = d[p]
        p += 1
        for bit in range(8):
            if len(out) >= size:
                break
            if flags & (0x80 >> bit):
                if t == 0x10:
                    b0, b1 = d[p], d[p + 1]
                    p += 2
                    n = (b0 >> 4) + 3
                    disp = ((b0 & 15) << 8 | b1) + 1
                else:
                    b0 = d[p]
                    ind = b0 >> 4
                    if ind == 0:
                        n = ((b0 & 15) << 4 | d[p + 1] >> 4) + 0x11
                        disp = ((d[p + 1] & 15) << 8 | d[p + 2]) + 1
                        p += 3
                    elif ind == 1:
                        n = ((b0 & 15) << 12 | d[p + 1] << 4 | d[p + 2] >> 4) + 0x111
                        disp = ((d[p + 2] & 15) << 8 | d[p + 3]) + 1
                        p += 4
                    else:
                        n = ind + 1
                        disp = ((b0 & 15) << 8 | d[p + 1]) + 1
                        p += 2
                for _ in range(n):
                    out.append(out[-disp])
            else:
                out.append(d[p])
                p += 1
    return bytes(out)


def compress10(src):
    """LZ10 compressor with a hash-chain search (window 4096, len 3..18)."""
    n = len(src)
    out = bytearray([0x10, n & 255, n >> 8 & 255, n >> 16 & 255])
    head = {}
    prev = [-1] * n

    def insert(i):
        if i + 3 <= n:
            k = src[i : i + 3]
            prev[i] = head.get(k, -1)
            head[k] = i

    i = 0
    while i < n:
        fpos = len(out)
        out.append(0)
        flags = 0
        for bit in range(8):
            if i >= n:
                break
            best = 0
            bd = 0
            if i + 3 <= n:
                j = head.get(src[i : i + 3], -1)
                tries = 0
                while j >= 0 and i - j <= 4096 and tries < 256:
                    l = 3
                    mx = min(18, n - i)
                    while l < mx and src[j + l] == src[i + l]:
                        l += 1
                    if l > best:
                        best, bd = l, i - j
                    if best == 18:
                        break
                    j = prev[j]
                    tries += 1
            if best >= 3:
                flags |= 0x80 >> bit
                v = (best - 3) << 12 | (bd - 1)
                out += bytes([v >> 8, v & 255])
                for k in range(best):
                    insert(i + k)
                i += best
            else:
                out.append(src[i])
                insert(i)
                i += 1
        out[fpos] = flags
    while len(out) % 4:
        out.append(0)
    return bytes(out)


if __name__ == "__main__":
    mode, a, b = sys.argv[1:4]
    data = open(a, "rb").read()
    open(b, "wb").write(decompress(data) if mode == "d" else compress10(data))
