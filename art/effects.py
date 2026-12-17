"""Pixel grids for Tidal Redline particle, pickup and navigation sprites.

Each horizontal strip contains four 8x16 or two 16x16 sprite frames.
The runtime remaps indices 1..3 to white, accent, and shadow inks.
"""
from pathlib import Path

from PIL import Image

INK = ".wcb"
PALETTE = [0, 0, 0, 255, 255, 255, 8, 238, 247, 20, 37, 78]

WAKE = (
    """
...wwww.
..cwwwwc
..cwwcwb
.cwcwwcb
.cwwbcc.
.wbcwc..
.cwcbb..
.wcb.c..
.c..c...
..b..w..
.w..c...
...b....
c.......
..w.....
....c...
........
""",
    """
...cwwww
...wwwwc
..bwwwwc
..cwwwcb
.ccwwcw.
.wwbcbb.
.cwc.c..
.wccw...
.bc.b...
c..cw...
.w.b....
...c....
.b......
w...w...
...c....
........
""",
    """
..bwwwwb
..cwwwwc
.bwwwwcb
.bwwwccb
.bwwwwc.
bcwwwcb.
bcwwcb..
bwcwc.b.
bcwcbb..
c.wcb...
bcbb....
cb.w....
b.c.....
..b..c..
c.......
...b....
""",
    """
...wwwwb
..bwwwwb
..cwwwwc
..cwwwcb
.bwwwwbb
bcwwcwb.
.cwwwcb.
bcwwcbc.
.cwcbb..
bwccb...
bcbcb...
cb..c...
...b....
.b....b.
....c...
c.......
""",
)

POLE = (
    """
bccb
.bwb
.bcb
bbbb
""",
    """
..bbb
.bbcb
bcccb
bbbwb
..bcb
..bwb
.bbbb
""",
    """
....bbb
..bbbwb
.bccbbb
bcwcbcb
bbbbbbb
....bwb
....bwb
....bcb
....bcb
...bwwb
..bbbbb
""",
    """
....bbb.
...bwccb
..bbbccb
.bccbccb
bcwcbwwb
bwwwbwwb
bcccbccb
bbbbbccb
....bwwb
....bwwb
....bccb
....bccb
....bwwb
...bcccb
..bwwwwb
..bbbbbb
""",
)

CHARGE = (
    """
..b..
.bwb.
bcwcb
.bcb.
..b..
""",
    """
...bb...
..bwwb..
.bccwcb.
bcwwwccb
bccwwwcb
.bcwccb.
..bccb..
...bb...
""",
    """
...bb...
..bwwb..
.bcbwcb.
.bbwbcb.
bcwwwbcb
bcbwwwcb
.bcbwbb.
.bcwbcb.
..bccb..
...bb...
""",
    """
...bb...
..bwwb..
.bcbwcb.
.bbwwbb.
bcbwbbcb
bbwwwbcb
bcbwwwbb
bcbbwbcb
.bbwwbb.
.bcwbcb.
..bccb..
...bb...
""",
)

CRASH = (
    """
................
.......w........
.......cw..w....
....w..wc..c...w
....c.cww.c.....
.w..w.bcwcw...w.
..c.wcbwwcc..c..
w.ccwwbwwcwc.w.c
.wbcwwcwwwcwwcw.
..cwwcwwwwwcww..
.wcwwwwccwwwwcc.
.cwwcwccccwcwwc.
wwwwccbbbbccwwww
.cwcccbcccbccwc.
.bccbbbwwbbbccb.
...bb......bb...
""",
    """
......w.........
...w......c...w.
......c..ww.....
w...c....c...cw.
.c......c...w...
...w...w....b..c
..cwc.wc..c...w.
w.bcc.bc..w..wc.
.c.wcb.cccc.wcb.
.wc.wcwbbwcwcc.w
.cwwwwbccwwwwbc.
.wwccwwwwcccww..
wcbbbbcccbbbbcw.
.c..bb...bb.c...
w..c..bwb....w..
....w......c....
""",
)

ARROW = (
    """
..bbbbbbbbbbbb..
.bwwwwwwwwwwwwb.
bwwccccccccccccb
bwccccccbbbbcccb
bwcccccbbbbccccb
bwccccbbbbcccccb
bwcccbbbbccccccb
bwccbbbbcccccccb
bwccbbbbcccccccb
bwcccbbbbccccccb
bwccccbbbbcccccb
bwcccccbbbbccccb
bwccccccbbbbcccb
bccccccccccccccb
.bccccccccccccb.
..bbbbbbbbbbbb..
""",
    """
..bbbbbbbbbbbb..
.bccccccccccccb.
bcbbbbbbbbbbbbcb
bcbbbbbbccccbbcb
bcbbbbbccccbbbcb
bcbbbbccccbbbbcb
bcbbbccccbbbbbcb
bcbbccccbbbbbbcb
bcbbccccbbbbbbcb
bcbbbccccbbbbbcb
bcbbbbccccbbbbcb
bcbbbbbccccbbbcb
bcbbbbbbccccbbcb
bcbbbbbbbbbbbbcb
.bccccccccccccb.
..bbbbbbbbbbbb..
""",
)

SPARK = (
    """
...c....
..cwc...
...c....
""",
    """
...w....
...w....
..cwc...
.cwwwc..
..cwc...
...w....
...w....
""",
    """
...w....
...w....
w..c..w.
.w.w.w..
..cwc...
wcwwwcw.
..cwc...
.w.w.w..
w..c..w.
...w....
...w....
""",
    """
...w....
...c....
c.....c.
.w...w..
........
........
w.....w.
........
........
.w...w..
c.....c.
...c....
...w....
""",
)


def draw():
    sheet = Image.new("P", (32, 96))
    sheet.putpalette(PALETTE)
    for row, strip in enumerate((WAKE, POLE, CHARGE, CRASH, ARROW, SPARK)):
        stride = 32 // len(strip)
        for index, art in enumerate(strip):
            rows = art.split()
            width, height = len(rows[0]), len(rows)
            assert width <= stride and height <= 16
            assert all(len(line) == width for line in rows)
            left = index * stride + (stride - width) // 2
            top = row * 16 + (16 - height) // (2 if strip is SPARK else 1)
            for y, line in enumerate(rows, top):
                for x, glyph in enumerate(line, left):
                    sheet.putpixel((x, y), INK.index(glyph))
    return sheet


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "build"
    out.mkdir(exist_ok=True)
    draw().save(out / "effects.png", bits=2, transparency=0)
