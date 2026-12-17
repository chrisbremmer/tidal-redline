"""Original 3-ink sprites for Tidal Redline on Game Boy Color.

Each frame sits at the lower-left of its 32 by 16 cell. Coordinates
are measured from the top left of the complete cell, including padding.
"""
from pathlib import Path

from PIL import Image

INK = ".wr#"  # transparent, shell, paint, outline
PALETTE = [0, 0, 0, 255, 247, 206, 248, 48, 67, 11, 23, 60]

# Engine centers (7, 13) and (25, 13)
HERO = """
..............####..............
..##.........#rrrr#.........##..
..#r#.......#wwwwww#.......#r#..
..#wr#.....#wrw###rw#.....#rw#..
..#wr#....#wrw#####rw#....#rw#..
..#wrr#...#wr######rw#...#rrw#..
..#wwrr###wrrr####rrrw###rrww#..
.#wrwwrrr#wwrr##rrrrww#rrrwwrw#.
.#wrrrwwwwwrwwrrrrwwrwwwwwrrrw#.
#wr####rrrwwrrwwwwrrwwrrr####rw#
#r#rrrr###rwrrrrrrrrwr###rrrr#r#
#r#rwwrrrr#r#rrrrrr#r#rrrrwwr#r#
###r######r#w######w#r######r###
..#r#wwww#r##########r#wwww#r#..
...##rrrr##..######..##rrrr##...
....######............######....
"""

# Turning to port lifts the starboard nacelle. Flip for starboard.
# Engine centers (7, 13) and (23, 12)
PORT = """
...........####..........##.....
..........#rrrr#........#r#.....
.........#wwwwww#......#rw#.....
.##.....#wrw###rw#.....#rw#.....
.#r#...#wrw#####rw#...#rrw#.....
.#wr#..#wr######rrw###rrww#.....
.#wrr##wrrr####rrrrrrrwwrrw#....
.#wwrrr#wwrrrrwwwwwwwwwrrrw#....
.#wrwwwwwrwwwwrrrrrrr######rw#..
.#wrr###rwwrrrrrrr###rrrrrr#rw#.
#wr##rrr##rwwrrrr#rrrwwwwrrr#rw#
#r#rrwrrrr#rr####r#r######rr#rr#
###r######r#wr#rr##r#wwww#rr###.
..#r#wwww#r########r#rrrr#r#....
...##rrrr##..#####..######......
....######......................
"""

RIVAL = """
.........######.........
........#wwrrww#........
.......#wrr##rrw#.......
......#wrr####rrw#......
....##wr########rw##....
.###rrr#rrrrrrrr#rrr###.
#wwwwwwwwwwwwwwwwwwwwww#
#rrrrrrrrrrrrrrrrrrrrrr#
.###rrr##########rrr###.
..#wr##rrrr##rrrr##rw#..
.#wr#w#rr######rr#w#rw#.
.#wr#rr##wwwwww##rr#rw#.
#wr#rrr#w#rrrr#w#rrr#rw#
#rrr###rw######wr###rrr#
.###...##########...###.
.........######.........
"""

MIDDLE = """
......####......
.....#wwww#.....
....#wr##rw#....
..##rr####rr##..
#wwwwwwwwwwwwww#
#rrrrrrrrrrrrrr#
.###r######r###.
.#wr#rrrrrr#rw#.
#wr#r#wwww#r#rw#
#rr#r#rrrr#r#rr#
.##.########.##.
......####......
"""

DISTANT = """
...##...
..#rr#..
.######.
#wwwwww#
#rrrrrr#
.r#ww#r.
.######.
"""

CHARGE = """
.......##.......
......#ww#......
.....#wrrw#.....
....#wrr##r#....
...#wrr#ww#r#...
..#wrr#ww#rrr#..
.#wrr#ww####rr#.
#wrr#wwwwww#rrr#
#rrr####ww#rrrw#
.#rrr##ww#rrrw#.
..#rr#ww#rrrw#..
...#r#w#rrrw#...
....#r#rrrw#....
.....#rrrw#.....
......#rr#......
.......##.......
"""


def draw():
    sheet = Image.new("P", (32, 96))
    sheet.putpalette(PALETTE)
    frames = [
        (HERO, 32, 16), (PORT, 32, 16), (RIVAL, 24, 16),
        (MIDDLE, 16, 12), (DISTANT, 8, 7), (CHARGE, 16, 16),
    ]
    for i, (grid, width, height) in enumerate(frames):
        rows = grid.split()
        assert len(rows) == height and all(len(row) == width for row in rows)
        for y, row in enumerate(rows, (i + 1) * 16 - height):
            for x, glyph in enumerate(row):
                sheet.putpixel((x, y), INK.index(glyph))
    return sheet


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "build"
    out.mkdir(exist_ok=True)
    draw().save(out / "craft.png", bits=2, transparency=0)
