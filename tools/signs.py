"""Tutorial signboards in map/back000: each phrase is a run of consecutive 48px tiles
(row-major, 16 per row).  map/back000.txt places them on the signs; only r7c6-7 is shared by two signs.  Erase the Japanese and letter English in the game's own font at 2x."""

from PIL import Image
import pixfont

T = 48
BG = (255, 230, 197, 255)
INK = (0, 0, 0, 255)

# (first tile as (row, col), tile count, text).  '①'/'②' reuse the original button glyphs.
SIGNS = [
    ((5, 7), 6, "Move with"),
    ((6, 2), 4, "the D-Pad"),
    ((6, 10), 7, "① to shoot"),
    ((7, 8), 7, "② to jump"),
    ((5, 13), 5, "Pits are"),
    ((6, 6), 4, "deadly!"),
    # r7c6-7 (うつと) is also reused by the bricks sign, so it is its own word: "shot"
    ((7, 1), 5, "Any enemy"),
    ((7, 6), 2, "shot"),
    ((7, 15), 4, "is beaten!"),
    ((3, 12), 6, "Shoot ? Blocks"),
    ((4, 2), 6, "to get items"),
    ((2, 6), 6, "Blocks will"),
    ((3, 2), 4, "not break"),
    ((2, 12), 5, "Next stage"),
    ((3, 6), 6, "is for real!"),
    ((8, 3), 5, "Grab apples"),
    ((8, 11), 4, "for points"),
    ((8, 8), 3, "Bricks"),
    ((8, 15), 4, "will break!"),  # + r7c6-7 'shot'
]
# 32px-wide source of the circled button glyphs, as (row, x in row)
BUTTONS = {"①": (6, 480), "②": (7, 384)}


def tiles(start, n):
    k = start[0] * 16 + start[1]
    return [((k + i) // 16, (k + i) % 16) for i in range(n)]


def back000(im):
    im = im.copy()
    btn = {ch: im.crop((x, r * T, x + 32, r * T + T)) for ch, (r, x) in BUTTONS.items()}
    for start, n, text in SIGNS:
        ts = tiles(start, n)
        strip = Image.new("RGBA", (n * T, T), BG)
        room = n * T - 4
        parts = text.split(" ", 1) if text[0] in btn else [None, text]
        for spacing in (1, 0):
            m = pixfont.text_mask(parts[1], spacing=spacing, space=4)
            w = 2 * m.width + (40 if parts[0] else 0)
            if w <= room:
                break
        else:
            raise SystemExit(f'sign "{text}" too wide ({w} > {room})')
        x = 4
        if parts[0]:
            strip.paste(btn[parts[0]], (x, 0))
            x += 40
        m = m.resize((m.width * 2, 32), Image.NEAREST)
        strip.paste(Image.new("RGBA", m.size, INK), (x, 16), m)
        for i, (r, c) in enumerate(ts):
            im.paste(strip.crop((i * T, 0, i * T + T, T)), (c * T, r * T))
    return im


ORANGE = (255, 156, 0, 255)
GOLD = (255, 210, 0, 255)


def compose(im, grid):
    """assemble tileset cells (index = row*16+col) into the board as it appears in the level"""
    o = Image.new("RGBA", (len(grid[0]) * T, len(grid) * T))
    for r, row in enumerate(grid):
        for c, k in enumerate(row):
            o.paste(im.crop(((k % 16) * T, (k // 16) * T, (k % 16) * T + T, (k // 16) * T + T)), (c * T, r * T))
    return o


def decompose(im, grid, board):
    for r, row in enumerate(grid):
        for c, k in enumerate(row):
            im.paste(board.crop((c * T, r * T, c * T + T, r * T + T)), ((k % 16) * T, (k // 16) * T))


def wipe(board, box):
    """paint lettering (dark or red) inside box back to the board's orange; wood grain is kept"""
    a = board.load()
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            r, g, b, al = a[x, y]
            if r + g + b < 300 or (r > 200 and g < 80):
                a[x, y] = ORANGE


# polar stage boards, 2 rows x 4 tiles each (cells as placed by map/back013-015.txt)
POLE = [[83, 84, 85, 86], [91, 92, 93, 94]]
BEAR = [[87, 88, 89, 90], [95, 96, 97, 98]]


def back004(im):
    """南極 / [北極 scribbled out]へようこそ  and  白熊 出没 / 注意！"""
    import render
    from PIL import ImageDraw

    im = im.copy()
    blk = "#080808"

    def put(board, text, h, x, y, w, font, fill, center=False, **o):
        p = render.piece(
            text,
            h,
            dict(fill=render.hexc(fill), outline=None, shadow=None),
            dict(font=font, maxw=w, align="l", pad=0, **o),
        )
        board.alpha_composite(p, ((board.width - p.width) // 2 if center else x, y))
        return p.width

    b = compose(im, POLE)
    wipe(b, (10, 2, 186, 94))
    put(b, "Antarctica", 30, 14, 6, 168, "db", blk)
    w = put(b, "Welcome to", 24, 12, 52, 104, "m", blk)
    x0 = 12 + w + 5
    w2 = put(b, "Arctic", 24, x0, 52, 176 - x0, "m", blk)
    d = ImageDraw.Draw(b)  # scribbled out, as on the original sign
    pts = [(x0 - 2 + i * (w2 + 4) / 8, 58 + (i % 2) * 14) for i in range(9)]
    d.line(pts, fill=(8, 8, 8, 255), width=2)
    decompose(im, POLE, b)

    b = compose(im, BEAR)
    wipe(b, (10, 2, 188, 94))
    w = put(b, "POLAR BEARS", 26, 12, 8, 132, "ub", blk, caps=True)
    put(b, "ABOUT", 14, 12 + w + 4, 19, 180 - w - 16, "db", blk, caps=True)
    put(b, "CAUTION!", 30, 0, 54, 150, "ub", "#ef1921", center=True, caps=True)
    decompose(im, BEAR, b)
    return im


def back005(im):
    """Kyoto stage temple gate: 少林寺 -> SHAOLIN"""
    import render

    im = im.copy()
    a = im.load()
    for y in range(246, 283):
        for x in range(300, 421):
            if a[x, y][0] > 128:
                a[x, y] = (0, 0, 0, 255)
    p = render.piece(
        "SHAOLIN", 30, dict(fill=GOLD, outline=None, shadow=None), dict(font="ub", maxw=116, caps=True, pad=0)
    )
    im.alpha_composite(p, (360 - p.width // 2, 250))
    return im


if __name__ == "__main__":
    import os, sys

    W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work")
    for n in ("back000", "back004", "back005"):
        globals()[n](Image.open(os.path.join(W, "png/map", n + ".png")).convert("RGBA")).save(
            os.path.join(sys.argv[1], n + ".png")
        )
