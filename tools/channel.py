"""Rebuild WAD content 0 (the Wii Menu channel banner): English channel name and English logo on the
banner and icon.  Usage: channel.py <original 00000000.app> <output 00000000.app> <work dir>"""

import hashlib, os, shutil, struct, subprocess, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import images, lz  # noqa: E402

NAME = "Paul's Great Adventure"
LANGS = (0, 1)  # Japanese and English name slots of the IMET header


def run(*a):
    subprocess.run(a, check=True, cwd=os.path.dirname(os.path.abspath(__file__)) + "/../work/build")


def imd5(path_dir, dest):
    """U8-pack a .d dir, LZ77-compress it and wrap it in an IMD5 header; return the uncompressed size"""
    u8 = dest + ".u8"
    run("wszst", "create", path_dir, "--u8", "-q", "-o", "-d", u8)
    raw = open(u8, "rb").read()
    data = b"LZ77" + lz.compress10(raw)
    open(dest, "wb").write(b"IMD5" + struct.pack(">I", len(data)) + b"\0" * 8 + hashlib.md5(data).digest() + data)
    os.remove(u8)
    return len(raw)


def retexture(tpl, fn):
    png = tpl + ".png"
    fmt = open(tpl, "rb").read()[0x18:0x1C].hex()
    run("wimgt", "decode", "-q", "-o", tpl, "-d", png)
    fn(Image.open(png).convert("RGBA")).save(png)
    run("wimgt", "encode", "-q", "-o", "-x", "TPL." + {"0000000e": "CMPR", "00000005": "RGB5A3"}[fmt], png, "-d", tpl)
    os.remove(png)


def main(src, dst, wd):
    d = bytearray(open(src, "rb").read())
    assert d[0x80:0x84] == b"IMET"
    shutil.rmtree(wd, ignore_errors=True)
    os.makedirs(wd)
    open(os.path.join(wd, "meta.u8"), "wb").write(d[0x640:])
    x = os.path.join(wd, "x")
    run("wszst", "x", "-q", "-o", os.path.join(wd, "meta.u8"), "-d", x)
    m = os.path.join(x, "meta")
    btpl = os.path.join(m, "banner.bin.d/arc/timg/banner_title.tpl")
    itpl = os.path.join(m, "icon.bin.d/arc/timg/icon_title.tpl")
    run("wimgt", "decode", "-q", "-o", btpl, "-d", os.path.join(wd, "orig_title.png"))
    retexture(btpl, lambda im: images.channel_title(im, 2.0, (1, 123, 386, 265)))
    retexture(itpl, lambda im: images.channel_title(im, 0.65, (2, 42, 127, 88)))
    sizes = {}
    for n in ("icon", "banner"):
        f = os.path.join(m, n + ".bin")
        sizes[n] = imd5(f + ".d", f)
        shutil.rmtree(f + ".d", ignore_errors=True)  # wszst may already have consumed it
    sizes["sound"] = struct.unpack(">I", d[0x94:0x98])[0]  # sound.bin is stored uncompressed, unchanged
    run("wszst", "create", x, "--u8", "-q", "-o", "-d", os.path.join(wd, "meta_new.u8"))
    hdr = bytearray(d[:0x640])
    hdr[0x8C:0x98] = struct.pack(">3I", sizes["icon"], sizes["banner"], sizes["sound"])
    for lang in LANGS:
        o = 0x9C + lang * 0x54
        hdr[o : o + 0x54] = NAME.encode("utf-16-be").ljust(0x54, b"\0")
    # the original header's MD5 field is all zero, so it is left that way
    open(dst, "wb").write(bytes(hdr) + open(os.path.join(wd, "meta_new.u8"), "rb").read())


if __name__ == "__main__":
    main(*map(os.path.abspath, sys.argv[1:4]))
