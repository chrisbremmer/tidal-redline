"""Cartridge title screen, painted on a 160x144 grid. Reserve the last four rows for the menu."""
from pathlib import Path

from PIL import Image, ImageDraw

# Index labels for the drawing stage. The tile pass picks a four-ink ramp.
D, B, C, W, V, R, O, Y, M, F, T = range(11)
INKS = bytes.fromhex("101431 205795 2ce5ea fff4d9 85286d f65d6d ff4a26 ffd447 b11d43 ff913d 138bbe")
PALETTES = [
    (D,B,C,W), (D,M,O,Y), (D,V,R,F), (D,R,Y,W),
    (D,M,O,W), (D,B,T,C), (D,C,O,W), (D,C,Y,W),
]
FONT = {
    "T": [127,127,28,28,28,28,28],
    "I": [15]*7,
    "D": [126,127,99,99,99,127,126],
    "A": [62,119,99,99,127,99,99],
    "L": [96,96,96,96,96,127,127],
    "R": [126,99,99,127,124,110,103],
    "E": [127,127,96,126,96,127,127],
    "N": [99,115,123,127,111,103,99],
}

canvas = Image.new("L", (160,144), D)
pen = ImageDraw.Draw(canvas)


def bar(x,y,w,h,color):
    pen.rectangle((x,y,x+w-1,y+h-1),fill=color)


def line(color,*p):
    pen.line(p,fill=color)


def poly(color,*p):
    pen.polygon(p,fill=color)


def word(text,y,tracking,sx,high,low,shadow):
    # Project the letterforms through horizontal shear, then shade each scanline.
    widths = [4 if ch=="I" else 7 for ch in text]
    spans = [w*sx-(2 if text=="REDLINE" else 0) for w in widths]
    x0 = int((160-(sum(spans)+tracking*(len(widths)-1)))/2)
    rows = []
    for py in range(18):
        dx = x0+5-((py*3+1)//5)
        row = []
        for ch,w,span in zip(text,widths,spans):
            bits = FONT[ch][(py*7)//18]
            row.extend(dx+i for i in range(span) if bits & (1 << (w-1-(i*w+w//2)//span)))
            dx += span + tracking
        rows.append(row)
    for py,row in enumerate(rows):
        for x in row:
            bar(x-1,y+py+1,2,2,shadow)
    for py,row in enumerate(rows):
        for x in row:
            ink = high if py < 8 else low
            if py==8:
                ink = shadow
            if py==9 or py==17:
                ink = high
            if (x+py*2)%37 < 4 and py!=8:
                ink = high
            if py<8 and (x+py*2)%37 in (6,7,8,9,10):
                ink = low
            if x-1 not in row:
                ink = high
            canvas.putpixel((x,y+py),ink)


def logo():
    for y,w in [(6,24),(10,20),(14,16),(18,12)]:
        bar(0,y,w,2,B)
        bar(w-7,y,7,2,C)
        bar(160-w,y,w,2,B)
        bar(160-w,y,7,2,C)
    word("TIDAL", 3,3,3,W,C,B)
    word("REDLINE",25,3,3,Y,O,M)
    for x,y in [(58,5),(122,14)]:
        bar(x-3,y,7,1,W)
        bar(x,y-3,1,7,W)
    bar(0,47,160,1,O)


def backdrop():
    bar(0,48,160,13,V)
    bar(0,61,160,11,R)
    bar(0,72,160,16,F)
    for x,y,w in [(2,56,58),(17,54,24),(42,55,7),(79,51,18),(131,57,27),
                  (119,59,32),(51,60,21),(77,63,13),(143,63,26)]:
        bar(x,y,w,1,R if y<61 else F)
    pen.ellipse((85,51,126,92),fill=Y)
    for y in (62,66,70,74,78):
        bar(85,y,42,1,R if y<70 else O)
    for x,y in [(69,56),(78,60),(136,56),(141,59)]:
        line(D,(x-2,y-1),(x,y),(x+2,y-1))
    # Away shore.
    poly(V,(0,75),(9,70),(13,71),(17,68),(42,76),(109,86),(135,79),
         (148,78),(154,74),(159,73),(159,87),(0,87))
    for x,y,w in [(0,73,11),(7,77,16),(21,79,12),(128,82,20),(144,78,12),
                  (149,76,6),(157,69,3)]:
        bar(x,y,w,88-y,D)
    # Wind-torn palm fronds.
    for x,y,lean in [(15,57,-10),(1,66,6),(29,70,-3)]:
        poly(D,(x,y),(x-1,y+8),(x+lean-2,87),(x+lean+2,87),(x+1,y+8))
        for s in (-1,1):
            for dx,dy in [(7,-6),(13,-3),(9,2)]:
                tip=x+s*dx
                mid=x+s*dx//2
                poly(D,(x,y),(mid,y+dy),(tip,y+dy+2),(tip+s,y+dy+4),
                     (mid+s,y+dy+2),(mid,y+dy+3),(mid-s,y+dy+2),(x,y+2))
    bar(0,87,160,25,B)
    for x,y,w in [(0,88,45),(80,88,52),(125,90,26),(147,89,13),(130,93,43),
                  (134,95,17),(122,98,16),(145,101,33),(86,105,45),(12,109,66),
                  (117,109,42),(0,99,19),(33,95,52)]:
        bar(x,y,w,1,C)
    for x,y,w in [(102,94,53),(142,98,28),(114,102,19),(135,106,33),
                  (115,110,31),(5,111,65),(65,107,26)]:
        bar(x,y,w,1,D)


def boat():
    # Rear wing, twin fairings and the aerodynamic cockpit.
    poly(D,(32,85),(29,62),(38,62),(58,79),(61,89))
    poly(O,(33,80),(31,64),(37,64),(48,73),(44,79))
    line(W,(32,64),(37,64),(42,68))
    poly(D,(25,66),(31,60),(51,60),(46,65))
    poly(W,(28,64),(32,61),(48,61),(46,62))
    poly(D,(34,80),(47,72),(59,71),(70,61),(88,60),(106,67),(114,70),(121,77),(37,91))
    poly(W,(38,79),(48,73),(60,72),(70,63),(87,61),(105,68),(83,75),(44,80))
    poly(D,(62,72),(71,64),(86,62),(102,68),(97,71))
    poly(B,(67,71),(73,65),(85,63),(99,68),(94,69))
    poly(C,(71,69),(74,65),(85,63),(95,67),(86,66))
    poly(W,(72,68),(75,65),(85,63),(87,64))
    poly(D,(77,64),(80,63),(76,71),(73,71))
    poly(D,(93,65),(109,69),(94,72),(89,70))
    line(C,(95,67),(101,68))
    # Long sloping deck with a hooked prow, keel and racing stripes.
    poly(D,(26,83),(38,78),(98,69),(140,63),(155,63),(146,74),(116,91),
         (100,96),(68,102),(34,101),(28,96))
    poly(W,(29,84),(40,79),(95,71),(141,64),(151,64),(122,72),(48,87))
    poly(O,(34,83),(54,78),(80,75),(67,78),(44,83))
    poly(O,(93,74),(112,69),(139,65),(124,69))
    poly(D,(39,85),(68,78),(96,75),(72,81))
    poly(O,(30,88),(121,71),(151,65),(144,73),(115,86),(79,96),(44,99),(30,96))
    poly(M,(31,92),(80,86),(142,73),(113,86),(67,98),(34,98))
    poly(W,(34,96),(80,90),(130,79),(99,90),(64,97))
    poly(D,(34,98),(86,94),(123,83),(99,94),(67,101),(36,102))
    line(B,(68,99),(97,93),(111,88))
    # Three vents, a thick tail stripe and catamaran sponson.
    for x,y in [(95,80),(104,78),(113,76)]:
        poly(D,(x,y),(x+6,y-1),(x+4,y+1),(x-2,y+2))
    poly(W,(61,83),(67,82),(59,94),(51,96))
    poly(W,(72,81),(75,81),(69,93),(65,93))
    poly(D,(21,89),(33,83),(53,81),(60,89),(38,97),(20,98))
    poly(B,(24,90),(35,85),(52,83),(56,88),(41,92),(27,95))
    poly(C,(23,89),(33,84),(52,82),(54,84),(33,86))
    for x in [30,39]:
        poly(D,(x,88),(x+7,87),(x+6,93),(x-1,94))
        bar(x+1,89,4,2,W)
        bar(x+1,91,3,1,C)


def wake():
    poly(C,(0,72),(30,95),(48,100),(78,102),(112,100),(87,106),(19,112),(0,111))
    poly(W,(0,76),(22,92),(12,82),(35,97),(44,98),(40,95),(52,99),(86,101),
         (126,94),(81,104),(41,104),(1,94))
    poly(B,(0,83),(27,99),(4,91),(36,103),(15,99),(0,98))
    poly(W,(0,96),(34,102),(0,100))
    poly(B,(12,103),(62,107),(25,108))
    poly(W,(37,107),(66,104),(84,106))
    line(W,(73,100),(100,96),(112,92))
    line(C,(91,101),(132,95))
    line(W,(1,107),(23,106))
    for x,y in [(5,74),(17,83),(18,78),(26,87),(9,81),(0,69),(12,89),
                (37,92),(33,94),(61,98),(5,104),(12,105),(105,94),(113,96),
                (126,91),(135,95),(97,98),(109,100),(116,100),(139,102)]:
        bar(x,y,2,1,W)


def compile_tiles():
    # Choose a quartet for the whole tile, preserving outlines and bright spray.
    def rgb(i):
        return INKS[i*3:i*3+3]
    def cost(a,b):
        return sum((x-y)**2 for x,y in zip(rgb(a),rgb(b)))
    distance = {}
    for p,colors in enumerate(PALETTES):
        for i in range(len(INKS)//3):
            distance[p,i] = min((cost(i,c),j) for j,c in enumerate(colors))
    out = Image.new("P",canvas.size,28)
    out.putpalette(b"".join(rgb(c) for group in PALETTES for c in group))
    tiles = set()
    for y in range(0,112,8):
        for x in range(0,160,8):
            block = canvas.crop((x,y,x+8,y+8)).tobytes()
            group = min(range(7),key=lambda p:sum(distance[p,i][0] for i in block))
            data = bytes(4*group+distance[group,i][1] for i in block)
            out.paste(Image.frombytes("P",(8,8),data),(x,y))
            tiles.add(bytes(v%4 for v in data))
    path = Path("build/poster.png")
    path.parent.mkdir(exist_ok=True)
    out.save(path)
    print(path,len(tiles),"unique tiles")


if __name__ == "__main__":
    logo()
    backdrop()
    boat()
    wake()
    compile_tiles()
