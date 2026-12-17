"""Draw ASCII with the game's own 16x16 bitmap font (image/font_LZ.bin)."""

import os
from PIL import Image

_W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work")
_font = None


def glyph(ch):
    global _font
    if _font is None:
        _font = Image.open(os.path.join(_W, "png/image/font.png")).convert("RGBA")
    c = ord(ch) - 0x20
    col, row = c % 16, c // 16 + 2
    g = _font.crop((col * 16, row * 16, col * 16 + 16, row * 16 + 16))
    a = g.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    return a


def text_mask(s, spacing=1, space=6, bold=0):
    """1-bit mask of s at 1x, proportional: each glyph trimmed to its ink."""
    parts = []
    for ch in s:
        m = glyph(ch)
        if bold:
            from PIL import ImageChops

            m = ImageChops.lighter(m, ImageChops.offset(m, 1, 0))
        bb = m.getbbox()
        if not bb:
            parts.append(Image.new("L", (space, 16)))
            continue
        parts.append(m.crop((bb[0], 0, bb[2], 16)))
    w = sum(p.width for p in parts) + spacing * (len(parts) - 1)
    out = Image.new("L", (max(1, w), 16))
    x = 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width + spacing
    return out


def draw(img, s, x, y, scale, color, **kw):
    m = text_mask(s, **kw)
    m = m.resize((m.width * scale, m.height * scale), Image.NEAREST)
    img.paste(Image.new("RGBA", m.size, color), (x, y), m)
    return m.size
