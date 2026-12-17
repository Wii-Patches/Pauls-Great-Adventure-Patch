"""Render English lettering in the style of the game's gag captions (fill + outline + drop shadow)."""

import os
from collections import Counter
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FD = os.path.join(os.path.expanduser(os.environ.get("FONT_DIR", "~/Library/Fonts")), "")
FONTS = {
    "ub": "FOT-RodinNTLGPro-UB.otf",
    "eb": "FOT-RodinNTLGPro-EB.otf",
    "b": "FOT-RodinNTLGPro-B.otf",
    "db": "FOT-RodinNTLGPro-DB.otf",
    "m": "FOT-RodinNTLGPro-M.otf",
    "dot": "FOT-DotGothic16Std-M.otf",
}
SS = 4
REF = "Hgjy"  # metric reference so every piece of a line shares one baseline and size


def hexc(c):
    if c is None:
        return None
    if isinstance(c, tuple):
        return c
    return tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) + (255,)


def detect(region):
    """Peel opaque pixels from the outside in: outer rings give outline/shadow, the core gives the fill."""
    a = region.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    W, H = region.size
    px = region.load()
    layers = []
    mask = a
    for _ in range(12):
        er = mask.filter(ImageFilter.MinFilter(3))
        ring = ImageChops.subtract(mask, er)
        rp = ring.load()
        cols = Counter(px[x, y][:3] for y in range(H) for x in range(W) if rp[x, y])
        if not cols:
            break
        layers.append(cols)
        mask = er
    if not layers:
        return None
    allc = Counter()
    for l in layers:
        allc.update(l)
    sat = [(c, n) for c, n in allc.most_common() if max(c) - min(c) > 90]
    core = Counter()
    for l in layers[3:] or layers[-1:]:
        core.update(l)
    fill = sat[0][0] if sat else core.most_common(1)[0][0]
    outer = Counter()
    for l in layers[:3]:
        outer.update(l)
    tot = sum(outer.values())
    others = [c for c, n in outer.most_common(6) if c != fill and n > 0.08 * tot and not (max(c) - min(c) > 90)]
    shadow = next((c for c in others if sum(c) < 420), None)
    outline = next((c for c in others if c != shadow), None)
    if outline is None and shadow is not None:
        outline, shadow = shadow, None
    return dict(fill=fill + (255,), outline=outline and outline + (255,), shadow=shadow and shadow + (255,))


def style_for(region, o):
    st = detect(region) or dict(fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), shadow=None)
    for k in ("fill", "outline", "shadow"):
        if k in o:
            st[k] = hexc(o[k])
    return st


def piece(text, h, st, o, fixed_w=None):
    font = os.path.join(FD, FONTS[o.get("font", "ub")])
    ow = o.get("ow", max(1, min(5, round(h / 14)))) if st["outline"] else 0
    sh = tuple(o.get("sh", (max(1, ow), max(1, ow)))) if st["shadow"] else (0, 0)
    pad = o.get("pad", 1)
    import re as _re

    segs_by_line = []
    for l in text.split("\n"):
        segs_by_line.append([(t, t.startswith("[")) for t in _re.split(r"(\[[^\]]*\])", l) if t])
    segs_by_line = [[(t.strip("[]") if alt else t, alt) for t, alt in segs] for segs in segs_by_line]
    lines = ["".join(t for t, _ in segs) for segs in segs_by_line]
    ih = (h - 2 * ow - sh[1] - 2 * pad) * SS
    lh = ih / len(lines)
    size = int(lh * 1.6)
    while size > 4:
        f = ImageFont.truetype(font, size)
        bb = f.getbbox(REF if not o.get("caps") else "HQ")
        if bb[3] - bb[1] <= lh * o.get("scale", 1.0):
            break
        size -= 1
    top_off = bb[1]
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    widths = [d.textlength(l, font=f) for l in lines]
    tw = max(widths) + 2 * SS
    maxw = (fixed_w or o.get("maxw", 600)) - 2 * ow - sh[0] - 2 * pad
    sx = min(1.0, maxw * SS / tw) * o.get("sx", 1.0)
    if sx < 0.55:
        print(f'  !! "{text}" squeezed to {sx:.2f}')
    m = Image.new("L", (int(tw) + 2 * SS, int(ih) + 4 * SS))
    m2 = m.copy()
    dr = ImageDraw.Draw(m)
    dr2 = ImageDraw.Draw(m2)
    for k, (segs, l, lw) in enumerate(zip(segs_by_line, lines, widths)):
        x = SS + ((tw - lw) / 2 if o.get("align", "c") == "c" else 0)
        y = k * lh - top_off + (lh - (bb[3] - bb[1])) / 2
        dr.text((x, y), l, font=f, fill=255)
        pre = ""
        for t, alt in segs:
            if alt:
                dr2.text((x + d.textlength(pre, font=f), y), t, font=f, fill=255)
            pre += t
    m = m.resize((max(1, int(m.width * sx)), m.height), Image.LANCZOS)
    m2 = m2.resize(m.size, Image.LANCZOS)
    bx = m.getbbox() or (0, 0, 1, 1)
    m = m.crop((bx[0], 0, bx[2], m.height))
    m2 = m2.crop((bx[0], 0, bx[2], m2.height))
    inner_w = m.width / SS
    Wout = int(fixed_w or (inner_w + 2 * ow + sh[0] + 2 * pad + 0.999))
    Wout += (-Wout) % 2
    C = Image.new("RGBa", (Wout * SS, h * SS), (0, 0, 0, 0))
    full = Image.new("L", C.size)
    alt = Image.new("L", C.size)
    pos = (
        int((Wout * SS - sh[0] * SS - m.width) / 2) if o.get("align", "c") == "c" else (pad + ow) * SS,
        (pad + ow) * SS,
    )
    full.paste(m, pos)
    alt.paste(m2, pos)
    full = full.crop((0, 0) + C.size)
    alt = alt.crop((0, 0) + C.size)
    stroke = full.filter(ImageFilter.MaxFilter(2 * ow * SS + 1)) if ow else full
    C = C.convert("RGBA")
    if st["shadow"] and (sh[0] or sh[1]):
        C.paste(Image.new("RGBA", C.size, st["shadow"]), (0, 0), ImageChops.offset(stroke, sh[0] * SS, sh[1] * SS))
    if ow:
        C.paste(Image.new("RGBA", C.size, st["outline"]), (0, 0), stroke)
    C.paste(Image.new("RGBA", C.size, st["fill"]), (0, 0), full)
    C.paste(Image.new("RGBA", C.size, hexc(o.get("alt", "#4263ff"))), (0, 0), alt)
    C = C.convert("RGBa").resize((Wout, h), Image.BOX).convert("RGBA")
    r, g, b, a = C.split()
    a = a.point(lambda v: 255 if v >= 100 else 0)
    return Image.merge("RGBA", (r, g, b, a))
