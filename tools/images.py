"""Whole-image replacements: title logo (3 colour variants) and the two disclaimer screens."""
import os
from PIL import Image, ImageDraw, ImageFont
import pixfont

FD = os.path.join(os.path.expanduser(os.environ.get('FONT_DIR', '~/Library/Fonts')), '')

# red/green/yellow logo box: 7px border at 103..536 x 65..231
BOX = (110, 72, 530, 225)


def title(im):
    col = im.getpixel((105, 100))
    im = im.copy()
    ImageDraw.Draw(im).rectangle((BOX[0], BOX[1], BOX[2] - 1, BOX[3] - 1), fill=(0, 0, 0, 255))
    mid = (BOX[0] + BOX[2]) // 2

    def line(s, y, sx, sy, bold, left=None):
        m = pixfont.text_mask(s, bold=bold)
        m = m.resize((m.width * sx, m.height * sy), Image.NEAREST)
        x = left if left is not None else mid - m.width // 2
        im.paste(Image.new('RGBA', m.size, col), (x, y), m)

    line('A WACKY TRIP!!', 77, 2, 2, 0, left=120)
    line("PAUL'S GREAT", 111, 2, 3, 1)
    line('ADVENTURE', 161, 3, 4, 1)
    return im


def disclaimer(lines, size=27, gap=48):
    def fn(im):
        out = Image.new('RGBA', im.size, (0, 0, 0, 255))
        f = ImageFont.truetype(FD + 'FOT-MatissePro-M.otf', size)
        d = ImageDraw.Draw(out)
        top = 240 - gap * (len(lines) - 1) // 2 - size // 2
        for k, l in enumerate(lines):
            d.text((320, top + k * gap), l, font=f, fill=(255, 255, 255, 255), anchor='mt')
        return out
    return fn


import signs  # noqa: E402
import render  # noqa: E402


def logo(s):
    """English logo in the style of the Japanese one, laid out on a 192x64 grid scaled by s"""
    W, H = round(192 * s), round(64 * s)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    st = dict(fill=render.hexc('#f0b868'), outline=render.hexc('#200000'), shadow=render.hexc('#5a2c10'))
    yl = dict(st, fill=render.hexc('#ffe040'))
    ow, sh = max(1, round(2 * s)), (max(1, round(s)), max(1, round(2 * s)))

    def put(text, h, y, w, style, x=None):
        p = render.piece(text, round(h * s), style,
                         dict(font='ub', maxw=round(w * s), caps=True, ow=ow, sh=sh, pad=0))
        out.alpha_composite(p, ((W - p.width) // 2 if x is None else round(x * s), round(y * s)))
        return p.width

    # rainbow, tilted top line, like the original 珍道中!!: fill weight = yellow render minus black render
    import colorsys
    o = dict(font='ub', maxw=round(108 * s), caps=True, ow=ow, sh=sh, pad=0)
    py = render.piece('A WACKY TRIP!!', round(15 * s), yl, o)
    pb = render.piece('A WACKY TRIP!!', round(15 * s), dict(yl, fill=(0, 0, 0, 255)), o)
    a, b = py.load(), pb.load()
    for y in range(py.height):
        for x in range(py.width):
            k = max(0, a[x, y][1] - b[x, y][1]) / 224
            if k:
                r, g, bl = colorsys.hsv_to_rgb(x / py.width * 0.8, 0.75, 1)
                c = b[x, y]
                b[x, y] = (round(c[0] + k * 255 * r), round(c[1] + k * 255 * g), round(c[2] + k * 255 * bl), c[3])
    pb = pb.rotate(4, resample=Image.BICUBIC, expand=True)
    out.alpha_composite(pb, (round(4 * s), 0))
    put("PAUL'S GREAT", 19, 19, 176, st)
    put('ADVENTURE', 27, 36, 190, st)
    return out


def banner1(im):
    """192x64 save-data logo"""
    return logo(1)


def channel_title(im, s, box):
    """channel banner / icon title texture: same canvas, English logo centred in the old logo's box"""
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    l = logo(s)
    out.alpha_composite(l, ((box[0] + box[2] - l.width) // 2, (box[1] + box[3] - l.height) // 2))
    return out


CG = ['Hold the Wii Remote sideways.',
      ('In-Game Controls', 'Menu Controls'),
      ('Move', 'Select'), ('Jump', 'Confirm'), ('Shoot', 'Cancel'), ('Pause', 'Start Game'),
      ('HOME Menu', 'HOME Menu'),
      '* See the manual for details on how to play.',
      '* Also works with the Classic Controller and',
      '  Nintendo GameCube Controller (see manual).']


def controlGuide(im):
    """554x256 HOME-menu controls page: 6 table rows of 28px, 3 lines of notes"""
    im = im.copy(); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FD + 'FOT-RodinNTLGPro-DB.otf', 17)
    fs = ImageFont.truetype(FD + 'FOT-RodinNTLGPro-M.otf', 16)
    d.rectangle((0, 0, 553, 20), fill=(0, 0, 0, 255))
    d.text((4, 10), CG[0], font=f, fill=(255, 255, 255, 255), anchor='lm')
    tops = [23, 51, 79, 107, 135, 163]
    for k, (y, (l, r)) in enumerate(zip(tops, CG[1:7])):
        for x0, x1, t in ((33, 289, l), (292, 548, r)):
            bg = im.getpixel((x0 + 2, y + 2))
            d.rectangle((x0, y, x1, y + 25), fill=bg)
            d.text((x0 + 8, y + 13), t, font=f, fill=(255, 255, 255, 255), anchor='lm')
    d.rectangle((0, 192, 553, 255), fill=(0, 0, 0, 255))
    for k, t in enumerate(CG[7:]):
        d.text((4, 203 + k * 21), t, font=fs, fill=(255, 255, 255, 255), anchor='lm')
    return im


# whole TPLs at the root of the archive (not LZ-compressed)
RAW = {'controlGuide': controlGuide, 'banner1': banner1}

IMAGES = {
    'map/back000': signs.back000, 'map/back004': signs.back004, 'map/back005': signs.back005,
    'title': title, 'title_01': title, 'title_02': title,
    'title_warning01': disclaimer(['This game is a work of fiction.',
                                   'All characters, groups and events',
                                   'appearing in it are fictitious.']),
    'title_warning02': disclaimer(['This game is a parody.',
                                   'If any characters, groups or events',
                                   'remind you of something,',
                                   'please do not dig any deeper.']),
}

if __name__ == '__main__':
    W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work')
    import sys
    for n, fn in IMAGES.items():
        fn(Image.open(os.path.join(W, 'png/image', n + '.png')).convert('RGBA')).save(os.path.join(sys.argv[1], n + '.png'))


def crack(im):
    """5j_13_1: replace the グギッ sound effect in the speech bubble with CRACK!"""
    from PIL import ImageFilter
    im = im.copy()
    box = (290, 20, 460, 150)
    reg = im.crop(box)
    white = reg.convert('L').point(lambda v: 255 if v > 200 else 0)
    alpha = reg.getchannel('A').point(lambda v: 255 if v > 128 else 0)
    from PIL import ImageChops
    white = ImageChops.multiply(white, alpha)
    inside = white.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.MinFilter(21)).filter(ImageFilter.MinFilter(9))
    reg.paste(Image.new('RGBA', reg.size, (255, 255, 255, 255)), (0, 0), inside)
    f = ImageFont.truetype(FD + 'FOT-RodinNTLGPro-UB.otf', 27)
    t = Image.new('RGBA', (180, 60), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((90, 30), 'CRACK!', font=f, fill=(0, 0, 0, 255), anchor='mm')
    t = t.rotate(14, resample=Image.BICUBIC)
    bb = inside.getbbox()
    reg.alpha_composite(t, ((bb[0] + bb[2]) // 2 - 86, (bb[1] + bb[3]) // 2 - 28))
    im.paste(reg, box[:2])
    return im


PREEDIT = {'5j_13_1': crack}
