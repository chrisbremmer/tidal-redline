"""Panoramic shorelines. Each horizontal band selects one CGB background palette."""
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

WIDTH = 256
HEIGHT = 48


class Vista:
    def __init__(self, colors, bands=(0, 0, 0, 1, 2, 3)):
        self.palette = bytes.fromhex(colors)
        assert len(self.palette) == 48
        self.bands = bands
        self.im = Image.new("L", (WIDTH, HEIGHT))
        self.pen = ImageDraw.Draw(self.im)
        self.rand = Random(20)

    def line(self, coords, color):
        for k in (-WIDTH, 0, WIDTH):
            self.pen.line([(x+k, y) for x, y in coords], fill=color)

    def poly(self, coords, color):
        for k in (-WIDTH, 0, WIDTH):
            self.pen.polygon([(x+k, y) for x, y in coords], fill=color)

    def rect(self, x, y, w, h, color):
        for k in (-WIDTH, 0, WIDTH):
            self.pen.rectangle((x+k, y, x+k+w-1, y+h-1), fill=color)

    def disc(self, x, y, radius, color):
        self.pen.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)

    def spark(self, x, y, color):
        self.rect(x-1, y, 3, 1, color)
        self.rect(x, y-2, 1, 5, color)

    def save(self, number):
        indexed = Image.new("P", self.im.size)
        indexed.putpalette(self.palette)
        indexed.putdata([4*self.bands[i//(8*WIDTH)] + n for i,n in enumerate(self.im.tobytes())])
        tiles = set()
        for y in range(0, HEIGHT, 8):
            for x in range(0, WIDTH, 8):
                values = indexed.crop((x,y,x+8,y+8)).tobytes()
                assert len({v//4 for v in values}) == 1
                tiles.add(bytes(v%4 for v in values))
        assert len(tiles) <= 192
        path = Path(f"build/horizon{number}.png")
        path.parent.mkdir(exist_ok=True)
        indexed.save(path, bits=4)
        print(path, len(tiles), "unique tiles")


def palm(v,x,y,lean,small=False):
    # Angular, broken fronds and a slightly curved trunk.
    length = 8 if small else 12
    v.poly([(x+lean-1,47),(x+lean//2-1,y+9),(x,y),(x+lean//2+1,y+8),(x+lean+2,47)],0)
    for sign in (-1,1):
        for h,w in [(6,length-4),(3,length),(-1,length-2)]:
            if small:
                h //= 2
            tip = x + sign*w
            mid = x+sign*(w*3//5)
            v.poly([(x,y),(x+sign*2,y-h//2-1),(mid,y-h),(tip,y-h+3),
                    (mid+sign,y-h+2),(mid,y-h+3),(mid-sign,y-h+2),
                    (x+sign*2,y-h//2+1),(x,y+1)],0)
        v.line([(x,y),(x+sign*3,y+2),(x+sign*4,y+5)],0)


def sunset():
    v = Vista("""
        39205e a92b75 f55474 fffab0
        271845 f55474 ff9151 fff890
        271845 87396a ffb858 ff7957
        19183b 482e68 3ad9d0 ffad52
    """)
    v.rect(0,8,256,9,1)
    for x,w in ((26,11),(43,4),(86,27),(115,7),(160,20),(222,13)):
        v.rect(x,16,w,1,2)
    v.rect(0,17,256,7,2)
    v.rect(0,24,256,16,2)
    # Windblown banks with two stepped layers, breaking into contrails.
    for x,y in [(30,11),(191,10),(137,15),(222,14),(-8,16)]:
        v.rect(x-10,y+3,30,1,2)
        v.rect(x-3,y+2,17,1,2)
        v.rect(x,y+1,11,1,2)
        v.rect(x+4,y,5,1,2)
        v.rect(x+24,y+3,5,1,2)
    for x,y,w in [(0,20,28),(50,18,9),(103,21,32),(180,21,14),(29,26,19),
                  (12,25,31),(145,27,55),(230,25,40),(132,28,31)]:
        v.rect(x,y,w,1,1)
    v.disc(80,24,14,3)
    for y in (20,24,28,31,34,36):
        v.rect(65,y,31,1,2 if y<24 else 1 if y<32 else 2)
    # Low, distant islets fade into the glare.
    for x,y,w in [(15,33,30),(56,37,14),(94,36,19),(163,32,27),(221,34,56)]:
        v.poly([(x-w,41),(x-w//2,y+3),(x,y),(x+5,y+1),(x+w,41)],1)
    for x,y,w in [(27,32,4),(42,32,3),(112,32,5),(117,33,8),
                  (146,32,10),(171,32,6),(179,34,5),(237,32,12)]:
        v.rect(x,y,w,9,1)
    v.rect(0,40,256,8,1)
    # Segmented towers with distinctive roof lines.
    for x,y,w in [(7,34,9),(18,28,5),(23,36,7),(31,23,7),(33,21,3),(38,32,5),
                  (43,37,8),(52,39,3),(103,39,8),(112,36,8),(120,30,5),
                  (127,21,8),(129,18,4),(136,28,5),(149,34,11),(162,25,6),
                  (169,36,9),(188,39,8),(225,35,6),(233,27,8),(243,33,8)]:
        v.rect(x,y,w,45-y,0)
        if w >= 6:
            v.rect(x+w//2,y-3,1,3,0)
        for yy in range(max(32,y+1),44,2):
            for xx in range(x+1,x+w-1,2):
                if v.rand.random()<.42:
                    v.rect(xx,yy,1,1,2 if yy>=40 else 3)
    for x,y in [(32,27),(32,29),(128,24),(128,26),(128,28),(163,27),(234,30)]:
        v.rect(x,y,4,1,1)
    # A thin causeway disappears into the sun.
    v.rect(0,43,256,5,0)
    for x in range(1,256,5):
        if abs(x-80)>18 and v.rand.randrange(3):
            v.rect(x,43,2,1,3)
    for x in range(4,256,11):
        if abs(x-80)>15:
            v.rect(x,45,v.rand.randint(2,7),1,1)
    for x,y,s,small in [(12,24,-6,False),(20,34,-3,True),(149,28,6,False),
                         (206,29,-5,False),(219,35,3,True),(251,30,-4,True)]:
        palm(v,x,y,s,small)
    for x,y in [(47,20),(53,23),(105,17)]:
        v.line([(x-2,y-1),(x,y),(x+2,y-1)],0)
    v.save(0)


def peak(v,x,y,w):
    # Jagged snow ridges. The summit separates sunlit western shelves
    # from shaded blue couloirs on the eastern face.
    v.poly([(x-w,41),(x-w//2-4,y+13),(x-8,y+7),(x-7,y+7),(x,y),
            (x+3,y+2),(x+8,y+9),(x+11,y+8),(x+w,41)],3)
    v.poly([(x,y+1),(x+3,y+3),(x+8,y+10),(x+11,y+9),(x+w,41),
            (x-3,41),(x+5,y+14),(x,y+8),(x+2,y+8)],0)
    v.poly([(x+4,y+6),(x+7,y+11),(x+10,y+10),(x+19,y+20),
            (x+12,y+16),(x+12,y+18)],1)
    v.poly([(x-2,y+6),(x-13,y+22),(x-12,y+17),(x-w+4,41),
            (x-6,41),(x+2,y+13),(x-4,y+16)],1)
    v.line([(x-5,y+9),(x-10,y+12),(x-16,y+19)],2)
    v.line([(x-3,y+11),(x-7,y+20),(x+1,y+14)],3)
    v.line([(x+9,y+12),(x+18,y+22)],2)
    v.line([(x-1,y+3),(x-3,y+5)],2)


def fjord():
    v = Vista("""
        345ab9 428fe4 63d4f0 f4ffff
        354793 3281cb 71dcf6 f4ffff
        193468 3156a0 4cbbde e1fdff
        102449 145172 269997 a3fff2
    """)
    v.rect(0,8,256,10,1)
    v.rect(0,18,256,22,2)
    for x,y in [(0,17),(62,11),(118,15),(165,20),(213,13),(234,23)]:
        for dx,dy,w in [(1,0,6),(-4,1,14),(-6,2,22),(-16,3,36),(25,3,5),(-10,5,8)]:
            v.rect(x+dx,y+dy,w,1,3)
    for x,y in [(7,21),(72,24),(91,25),(111,23),(187,19),(233,21)]:
        peak(v,x,y,25)
    for x,y,w in [(34,10,42),(56,18,30),(115,14,32),(142,12,38),(218,11,41)]:
        peak(v,x,y,w)
    # Put the long shadowed foothills in front. Keep mist in the passes.
    v.poly([(-10,31),(12,27),(17,29),(24,27),(43,36),(65,41),(-10,42)],1)
    v.poly([(90,42),(115,32),(121,33),(137,28),(163,26),(193,42)],1)
    v.poly([(170,42),(212,29),(232,32),(264,41)],1)
    for x in range(0,256,3):
        ridge = min(abs(x-c) for c in (14,143,220,270))
        y = min(43,35+ridge//6)+v.rand.randrange(2)
        v.poly([(x-3,44),(x,y),(x+3,44)],0)
    v.rect(0,40,256,8,1)
    for x in range(0,256,7):
        v.rect(x,40+v.rand.randint(0,2),v.rand.randint(2,6),1,2)
    for x in (7,16,20,35,39,43,56,114,129,133,146,151,165,177,185,190,207,227,238,243,253):
        # Pine boughs spread in tiers as the trees approach shore.
        h = v.rand.randint(6,13)
        y = 45-h
        v.rect(x,y,1,h,0)
        for k in range(1,4):
            yy = y+(k-1)*(h//4)
            hw = (k*h+7)//10
            v.poly([(x,yy),(x-hw,yy+h//2),(x+hw,yy+h//2)],0)
            if k>1:
                v.line([(x-hw,yy+h//2),(x-hw+1,yy+h//2-2)],2)
    # Angular ice shelves catch the light.
    for x,w,h in [(2,16,5),(39,18,3),(61,10,2),(94,9,2),(128,22,4),
                  (151,17,3),(195,11,2),(216,14,4),(238,20,5)]:
        v.poly([(x-w,47),(x-w+5,47-h),(x+w-3,47-h),(x+w,47)],0)
        v.line([(x-w,47),(x-w+5,47-h),(x+w-3,47-h)],3)
        v.line([(x,47-h+1),(x+w-4,47-h+1)],2)
    for x,y in [(3,31),(15,26),(25,34),(42,32),(124,32),(132,29),(161,26),
                (170,31),(202,33),(218,29),(225,26),(232,33)]:
        v.rect(x,y,1,44-y,0)
        for dy,hw in [(1,1),(4,2),(7,3),(10,4)]:
            v.poly([(x,y+dy),(x-hw,y+dy+4),(x+hw,y+dy+4)],0)
            if dy >= 4:
                v.line([(x-hw,y+dy+4),(x-hw+1,y+dy+3)],2)
    for x,y in [(73,20),(80,17),(87,19)]:
        v.line([(x-2,y-1),(x,y),(x+2,y-1)],0)
    v.save(1)


def moonport():
    v = Vista("""
        121341 362575 50cfee fff6d0
        10143f 4e2788 9446ba ff64a6
        10143f 7438a2 3ae8f6 ff619d
        0a0d30 2b2868 27cfe8 ffe09e
    """)
    for _ in range(48):
        v.rect(v.rand.randrange(256), v.rand.randrange(9,23),1,1,v.rand.choice([1,2,3]))
    for x,y in [(10,13),(61,19),(102,12),(167,15),(220,18)]:
        v.spark(x,y,2)
    v.rect(0,22,256,7,1)
    v.rect(0,29,256,11,2)
    v.rect(0,40,256,8,1)
    v.disc(82,16,6,3)
    v.disc(79,14,5,0)
    for x,y in [(66,23),(111,19),(193,20),(213,21),(4,18),(45,21)]:
        v.rect(x,y,21,1,1)
        v.rect(x+6,y-1,10,1,1)
        v.rect(x+20,y+2,7,1,1)
    # Distant low skyline, glowing rooftops.
    for x in range(0,256,4):
        y=v.rand.randint(27,34)
        v.rect(x,y,4,42-y,1)
        if v.rand.randrange(3):
            v.rect(x+1,y+1,2,1,3)
    for x,y,w in [(0,23,8),(7,27,7),(16,20,7),(25,13,10),(33,26,9),(41,22,7),(49,29,8),
                  (56,33,5),(100,32,6),(104,28,7),(114,19,10),(123,27,9),(130,14,7),
                  (137,21,9),(148,29,9),(158,18,10),(169,25,7),(182,33,6),(197,30,7),
                  (206,23,10),(220,17,10),(233,26,10),(248,30,10)]:
        v.rect(x,y,w,44-y,0)
        if y<=23:
            v.rect(x+1,y-2,w-2,2,0)
            v.rect(x+w//2,y-5,1,3,0)
            v.rect(x+w//2,y-5,1,1,3)
        glow = 2 if (x//5)%2 else 3
        if x%3:
            v.rect(x+1,y+1,w-2,1,glow)
            v.rect(x+1,y+2,1,39-y,glow)
        for yy in range(y+3,43,2):
            for xx in range(x+2,x+w-1,2):
                if v.rand.random() < .53:
                    v.rect(xx,yy,1,1,v.rand.choice([glow,glow,1]))
        if w>=10:
            v.rect(x+w-2,y+3,1,37-y,1)
    # Suspension bridge, inset lamps, two towers and spot reflections.
    v.rect(0,43,256,5,0)
    for x in (66,95,181,200):
        v.rect(x-1,28,3,17,0)
        v.rect(x,28,1,2,3)
        v.rect(x,31,1,10,2)
    for left, right in [(66,95),(181,200)]:
        m=(left+right)//2
        v.line([(left-10,39),(left,30),(left+5,35),(m,37),(right-5,35),(right,30),(right+10,39)],0)
        v.line([(left-10,38),(left,29),(left+5,34),(m,36),(right-5,34),(right,29),(right+10,38)],3)
        v.rect(left-15,40,right-left+30,2,0)
        for x in range(left-14,right+16,3):
            v.rect(x,40,1,1,3)
    for x in range(1,256,5):
        v.rect(x,43,v.rand.randint(1,3),1,v.rand.choice([1,2,3]))
    for x in range(0,256,11):
        v.rect(x,45,v.rand.randint(3,8),1,1)
    v.save(2)


if __name__ == "__main__":
    sunset()
    fjord()
    moonport()
