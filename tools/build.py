"""Build the English data for Chindouchuu!! Paul no Daibouken (WPDJ).

work/orig2      pristine extraction of content 2 (never modified)
work/png        decoded original textures
tools/spec.py   translations
-> work/build/x2 (patched tree), then repacked by make_patch.sh
"""

import os, re, sys, shutil, subprocess, json
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import lz, render, spec, dol

T = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(T, "..", "work")
ORIG = os.path.join(W, "orig2")
OUT = os.path.join(W, "build", "x2")
SCR = "script.d/script"
TMP = os.path.join(W, "build", "tmp")
SCREEN_W = 640
log = []

# ---------- script parsing ----------
RECT_RE = re.compile(r"^(\s*)(-?\d+)(\s+)(-?\d+)(\s+)(-?\d+)(\s+)(-?\d+)(.*)$")
DRAW_RE = re.compile(r"^(\s*\$(Draw|DrawScr)\s*)(\d+)(\s*\{\s*)(-?\d+)(\s+)(-?\d+)(\s+)(-?\d+)(\s+)(-?\d+)(.*)$")


def read_script(p):
    return open(p, "rb").read().decode("cp932").split("\r\n")


def write_script(p, lines):
    open(p, "wb").write("\r\n".join(lines).encode("cp932"))


def script_rects(lines):
    """Yield (rect_line_no, index, (x,y,w,h), images_loaded_so_far) for each SetImageRect entry."""
    img = []
    inr = False
    idx = 0
    for n, l in enumerate(lines):
        s = l.strip()
        if s.startswith("//"):
            continue
        m = re.match(r"\$LoadImage\s+(\S+)", s)
        if m:
            img.append(m.group(1).replace("_LZ.bin", ""))
            continue
        if s.startswith("$SetImageRect"):
            inr = True
            idx = 0
            continue
        if inr:
            if s.startswith("}"):
                inr = False
                continue
            m = RECT_RE.match(l)
            if m:
                yield n, idx, tuple(int(m.group(i)) for i in (2, 4, 6, 8)), list(img)
                idx += 1


# ---------- packing ----------
def find_spot(occ, w, h, margin=0):
    """occ: bool array (H,W) of used pixels. Return 4-aligned (x,y) where w x h (+margin) is free."""
    H, Wd = occ.shape
    ww, hh = w + 2 * margin, h + 2 * margin
    if ww > Wd or hh > H:
        return None
    sat = np.pad(occ.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    ys = np.arange(0, H - hh + 1, 4)
    xs = np.arange(0, Wd - ww + 1, 4)
    if not len(ys) or not len(xs):
        return None
    Y, X = np.meshgrid(ys, xs, indexing="ij")
    tot = sat[Y + hh, X + ww] - sat[Y, X + ww] - sat[Y + hh, X] + sat[Y, X]
    free = np.argwhere(tot == 0)
    if not len(free):
        return None
    yi, xi = free[0]
    return int(xs[xi]) + margin, int(ys[yi]) + margin


def place(sheet_img, occ, piece):
    rw, rh = piece.size
    w, h = rw + (-rw) % 4, rh + (-rh) % 4  # whole CMPR blocks, so neighbours never share a block
    while True:
        spot = find_spot(occ, w, h)
        if spot:
            break
        # grow the texture: height first, then width (max 1024)
        H, Wd = occ.shape
        if H + h + 8 <= 1024 and w + 4 <= Wd:
            ns = (Wd, H + h + 8 + (-(H + h + 8)) % 4)
        elif Wd + w + 8 <= 1024:
            nw = Wd + w + 8
            ns = (nw + (-nw) % 4, max(H, h + 8))
        elif H < 1024 and w + 4 > Wd and w + 8 <= 1024:
            ns = (w + 8 + (-(w + 8)) % 4, min(1024, H + h + 8))
        else:
            raise SystemExit(f"no room for {w}x{h} in {Wd}x{H}")
        big = Image.new("RGBA", ns, (255, 0, 255, 0))
        big.paste(sheet_img, (0, 0))
        sheet_img = big
        o2 = np.zeros((ns[1], ns[0]), bool)
        o2[:H, :Wd] = occ
        occ = o2
    x, y = spot
    sheet_img.alpha_composite(piece, (x, y))
    occ[y : y + h, x : x + w] = True
    return sheet_img, occ, (x, y, rw, rh)


# ---------- sheets ----------
def tpl_format(path):
    return open(path, "rb").read()[0x18:0x1C].hex()


FMT = {"0000000e": "CMPR", "00000005": "RGB5A3", "00000004": "RGB565", "00000003": "IA8"}


def encode(png, fmt, dest_lz):
    tpl = os.path.join(TMP, os.path.basename(png) + ".tpl")
    subprocess.run(["wimgt", "encode", "-q", "-o", "-x", "TPL." + FMT[fmt], png, "-d", tpl], check=True)
    open(dest_lz, "wb").write(lz.compress10(open(tpl, "rb").read()))


def do_sheet(name, entries, rect_of, squeeze, final):
    try:
        return _do_sheet(name, entries, rect_of, False, squeeze, final)
    except SystemExit as e:
        if final:
            log.append(f"{name}: {e} -> fitting text inside the original rects")
        return _do_sheet(name, entries, rect_of, True, squeeze, final)


def _do_sheet(name, entries, rect_of, fit, squeeze, final):
    """entries: {index: text | (text, opts)} -> returns {oldrect: newrect}"""
    src = Image.open(os.path.join(W, "png/script", name + ".png")).convert("RGBA")
    pre = getattr(spec, "PREEDIT", {}).get(name)
    if pre:
        src = pre(src)
    img = src.copy()
    a = np.array(img)[:, :, 3] > 0
    items = []
    for i, v in entries.items():
        if isinstance(i, str):
            continue
        text, opts = (v, {}) if isinstance(v, str) else v
        r = i if isinstance(i, tuple) else rect_of[i]
        x, y, w, h = r
        items.append((i, r, text, opts))
    # clear originals of every translated rect
    for i, r, text, opts in items:
        x, y, w, h = r
        if not opts.get("keep"):
            img.paste((255, 0, 255, 0), (x, y, x + w, y + h))
            a[y : y + h, x : x + w] = False
    style_all = entries.get("style", {})
    moves = {}
    for i, r, text, opts in items:
        o = dict(style_all)
        o.update(opts)
        x, y, w, h = r
        st = render.style_for(src.crop((x, y, x + w, y + h)), o)
        if fit:
            o["inplace"] = True
            o["w"] = w
        if (name, r) in squeeze:
            o["sx"] = o.get("sx", 1.0) * squeeze[(name, r)]
        piece = render.piece(text, o.get("h", h), st, o, o.get("w"))
        if o.get("inplace"):
            pw, ph = piece.size
            img.alpha_composite(piece, (x + (w - pw) // 2, y + (h - ph) // 2))
            a[y : y + h, x : x + w] = True
            continue
        img, a, nr = place(img, a, piece)
        moves[r] = nr
    if not final:
        return moves
    os.makedirs(TMP, exist_ok=True)
    outpng = os.path.join(TMP, name + ".png")
    img.save(outpng)
    fmt = tpl_format(os.path.join(W, "dec/script", name + ".tpl"))
    encode(outpng, fmt, os.path.join(OUT, SCR, name + "_LZ.bin"))
    if img.size != src.size:
        log.append(f"{name}: grew {src.size} -> {img.size}")
    return moves


# ---------- script rewriting ----------
def rewrite_script(path, moves_by_sheet, strings, squeeze, final):
    lines = read_script(path)
    changed = False
    idxmap = {}  # rect index -> (oldrect, newrect) for this script
    loaded = [
        re.match(r"\s*\$LoadImage\s+(\S+)", l).group(1).replace("_LZ.bin", "")
        for l in lines
        if re.match(r"\s*\$LoadImage\s+\S+", l)
    ]
    for n, idx, r, imgs in script_rects(lines):
        for s in loaded:
            mv = moves_by_sheet.get(s, {})
            key = r if r in mv else next((k for k in mv if all(abs(a - b) <= 2 for a, b in zip(k, r))), None)
            if key:
                nr = mv[key]
                m = RECT_RE.match(lines[n])
                lines[n] = f"{m.group(1)}{nr[0]}{m.group(3)}{nr[1]}{m.group(5)}{nr[2]}{m.group(7)}{nr[3]}{m.group(9)}"
                idxmap[idx] = (r, nr, s, key)
                changed = True
                break
    # draw commands
    t = 0
    events = []
    clears = []
    for n, l in enumerate(lines):
        s = l.strip()
        if s.startswith("//"):
            continue
        m = re.match(r"\$Wait\s+(\d+)", s)
        if m:
            t += int(m.group(1))
            continue
        if s.startswith("$ClearScr"):
            clears.append(t)
            continue
        m = DRAW_RE.match(l)
        if m and int(m.group(5)) in idxmap:
            events.append(
                dict(
                    n=n,
                    kind=m.group(2),
                    t=t,
                    dur=int(m.group(3)) or 10**6,
                    i=int(m.group(5)),
                    x=int(m.group(9)),
                    y=int(m.group(11)),
                    m=m,
                )
            )
    for e in events:  # $ClearScr ends everything on screen
        nxt = [c for c in clears if c > e["t"]]
        if nxt:
            e["dur"] = min(e["dur"], nxt[0] - e["t"])
    newx = {}
    # group screen-space pieces into lines (same y, overlapping time)
    scr = [e for e in events if e["kind"] == "DrawScr"]
    groups = []
    for e in sorted(scr, key=lambda e: e["t"]):
        for g in groups:
            ow0 = lambda f: idxmap[f["i"]][0][2]
            if (
                g[0]["y"] == e["y"]
                and any(e["t"] < f["t"] + f["dur"] and f["t"] < e["t"] + e["dur"] for f in g)
                and all(f["i"] != e["i"] for f in g)
                and all(e["x"] >= f["x"] + ow0(f) - 4 or e["x"] + ow0(e) <= f["x"] + 4 for f in g)
            ):
                g.append(e)
                break
        else:
            groups.append([e])
    for g in groups:
        g.sort(key=lambda e: e["x"])
        ow = lambda e: idxmap[e["i"]][0][2]
        nw = lambda e: idxmap[e["i"]][1][2]
        x0 = g[0]["x"]
        x1 = g[-1]["x"] + ow(g[-1])
        gaps = [max(0, g[k + 1]["x"] - (g[k]["x"] + ow(g[k]))) for k in range(len(g) - 1)] + [0]
        total = sum(nw(e) for e in g) + sum(gaps)
        centered = abs((x0 + x1) / 2 - SCREEN_W / 2) < 24
        start = SCREEN_W / 2 - total / 2 if centered else x0
        if start + total > SCREEN_W - 6:
            start = SCREEN_W - 6 - total
        if start < 6:
            start = max(-20, (SCREEN_W - total) / 2)
            if final:
                log.append(f"{os.path.basename(path)}: line still too wide ({total}px) idx {[e['i'] for e in g]}")
            f = (SCREEN_W - 14) / total * 0.95
            for e in g:
                k = (idxmap[e["i"]][2], idxmap[e["i"]][3])
                squeeze[k] = min(squeeze.get(k, 1.0), f)
        cx = start
        for e, gp in zip(g, gaps):
            newx[e["n"]] = (int(round(cx)), e["y"])
            cx += nw(e) + gp
    for e in events:
        if e["n"] in newx:
            x, y = newx[e["n"]]
        else:  # object-relative or repeated piece: keep it centred on the old spot
            (o, nr) = idxmap[e["i"]][:2]
            x = e["x"] - (nr[2] - o[2]) // 2
            y = e["y"] - (nr[3] - o[3]) // 2
        m = e["m"]
        l = lines[e["n"]]
        lines[e["n"]] = l[: m.start(9)] + str(x) + m.group(10) + str(y) + m.group(12)
    drop = getattr(spec, "DROP", {}).get(os.path.basename(path), ())
    for k, l in enumerate(lines):
        m = DRAW_RE.match(l)
        if m and m.group(2) == "DrawScr" and int(m.group(5)) in drop:
            lines[k] = "//" + l
            changed = True
    # $DrawString replacements
    right_idx = {idx for n, idx, r, imgs in script_rects(lines) if "文字枠右" in lines[n]}
    box_right = None
    for k, l in enumerate(lines):
        m = DRAW_RE.match(l)
        if m and not l.strip().startswith("//") and int(m.group(5)) in right_idx:
            box_right = int(m.group(9))
        mm = re.match(r"^(\s*\$DrawString\s+\d+\s*\{(?:\s*-?\d+){3}\s+)(.*?)(\s*\}.*)$", l)
        if mm:
            jp = mm.group(2).strip()
            if jp in strings:
                en = strings[jp]
                head = mm.group(1)
                if isinstance(en, tuple):  # (text, new x)
                    en, nx = en
                    head = re.sub(r"(\{\s*-?\d+\s+)(-?\d+)", lambda q: q.group(1) + str(nx), head, count=1)
                lines[k] = head + en.replace(" ", "\u3000") + mm.group(3)
                changed = True  # engine splits on ASCII spaces
                x = int(re.search(r"\{\s*-?\d+\s+(-?\d+)", head).group(1))
                if final and box_right and x + 16 * len(en) > box_right:
                    log.append(f'{os.path.basename(path)}: "{en}" runs to {x + 16 * len(en)} past frame {box_right}')
            elif final:
                log.append(f"{os.path.basename(path)}: untranslated string {jp}")
    if changed and final:
        write_script(path, lines)


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(ORIG, OUT)
    sdir = os.path.join(OUT, SCR)
    scripts = sorted(f for f in os.listdir(sdir) if f.endswith(".txt"))
    # rect index -> coords per sheet, from the first script that defines them
    rect_of = {}
    for f in scripts:
        for n, idx, r, imgs in script_rects(read_script(os.path.join(sdir, f))):
            if imgs:
                rect_of.setdefault(imgs[-1], {}).setdefault(idx, r)
    only = set(sys.argv[1:])
    squeeze = {}
    for final in (False, True):  # pass 1 measures over-wide lines, pass 2 renders them condensed
        moves = {}
        for name, entries in spec.SHEETS.items():
            if only and name not in only:
                continue
            moves[name] = do_sheet(name, entries, entries.get("rects") or rect_of.get(name, {}), squeeze, final)
        for f in scripts:
            rewrite_script(os.path.join(sdir, f), moves, spec.STRINGS, squeeze, final)
    # whole-image replacements (title screens etc.)
    for name, fn in getattr(spec, "IMAGES", {}).items():
        d, base = name.split("/") if "/" in name else ("image", name)
        im = fn(Image.open(os.path.join(W, "png", d, base + ".png")).convert("RGBA"))
        outpng = os.path.join(TMP, "img_" + base + ".png")
        im.save(outpng)
        encode(outpng, tpl_format(os.path.join(W, "dec", d, base + ".tpl")), os.path.join(OUT, d, base + "_LZ.bin"))
    for name, fn in getattr(spec, "RAW", {}).items():  # uncompressed TPLs at the archive root
        src = os.path.join(W, "orig2", name + ".tpl")
        png = os.path.join(TMP, "raw_" + name + ".png")
        subprocess.run(["wimgt", "decode", "-q", "-o", src, "-d", png], check=True)
        fn(Image.open(png).convert("RGBA")).save(png)
        subprocess.run(
            [
                "wimgt",
                "encode",
                "-q",
                "-o",
                "-x",
                "TPL." + FMT[tpl_format(src)],
                png,
                "-d",
                os.path.join(OUT, name + ".tpl"),
            ],
            check=True,
        )
    # main.dol strings
    data, dlog = dol.patch(open(os.path.join(W, "wad", "00000001.app"), "rb").read(), spec.DOL, spec.DOL_WIDE)
    open(os.path.join(W, "build", "00000001.app"), "wb").write(data)
    log.extend(dlog)
    print("\n".join(log))


if __name__ == "__main__":
    main()
