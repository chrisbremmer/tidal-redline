"""Deterministic 2bpp art compiler. The race channel uses mirrored CGB tiles."""
from pathlib import Path
from PIL import Image
import math

OUT=Path("build")
def tile(im,x,y):
    return tuple(sum(((im.getpixel((x+i,y+j))>>p)&1)<<(7-i) for i in range(8))
                 for j in range(8) for p in range(2))

def emit(name,data,word=False):
    ctype="uint16_t" if word else "uint8_t"
    header.write(f"extern const {ctype} {name}[{len(data)}];\n")
    dest.write(f"const {ctype} {name}[] = {{\n")
    for i in range(0,len(data),20):
        dest.write(",".join(map(str,data[i:i+20]))+",\n")
    dest.write("};\n")

def bank(n):
    global dest
    dest=(OUT/f"gfx{n}.c").open("w")
    dest.write(f"#pragma bank {n}\n#include <stdint.h>\n")

def colors(hexes):
    return [sum((int(c[p:p+2],16)>>3) << (p//2*5) for p in (0,2,4)) for c in hexes.split()]

def palette(im,n):
    p=im.getpalette()
    return [sum((p[i*3+j]>>3) << (j*5) for j in range(3)) for i in range(n)]

def background(im):
    tiles={}; ids=[]; attrs=[]
    for y in range(0,im.height,8):
        for x in range(0,im.width,8):
            t=tile(im,x,y)
            ids.append(tiles.setdefault(t,len(tiles)))
            groups={im.getpixel((x+i,y+j))//4 for i in range(8) for j in range(8)}
            assert len(groups)==1,(x,y,groups)
            attrs.append(groups.pop())
    return [v for t in tiles for v in t],ids,attrs

def water():
    tiles={}; maps=[]; attrs=[0]*384
    for phase in range(8):
        im=Image.new("P",(128,96))
        for y in range(96):
            z=y+5
            # Alternating panels, increasingly spaced as they approach the camera.
            d=round(1670/z+phase*2)
            for x in range(128):
                u=127-x
                out=u-z
                if out>=0:
                    ink=1 if (d>>3)&1 else 0
                    if out<5:
                        ink=3 if out<1 else (2 if d&8 else 1)
                else:
                    ink=(d>>3)&1
                    if d%16==0: ink=2
                    if out>=-1: ink=3
                im.putpixel((x,y),ink)
        for y in range(0,96,8):
            row=[]
            for x in range(0,128,8):
                # Only add ripples to flat spans. Reuse a small set of
                # highlights across all distances and eight animation phases.
                if abs(120-x-y)>16:
                    outside=120-x>y
                    if outside or len(im.crop((x,y,x+8,y+8)).getcolors())==1:
                        style=(x//8*5+y//8*7+phase*((y//40)+1))%8
                        if outside:
                            for j in range(8):
                                for i in range(8):
                                    im.putpixel((x+i,y+j), int((j+y-phase+style)%6==2))
                        if style<5:
                            v=(style*3)%7
                            for i in range(1+style%4):
                                im.putpixel((x+2+i,y+v),2)
                            if style==1:
                                im.putpixel((x+3,y+v),3)
                                im.putpixel((x+4,y+v+1),2)
                t=tile(im,x,y)
                row.append(tiles.setdefault(t,len(tiles)))
                outside=128-x>y+16
                edge=abs(128-x-y-12)<=6
                pal=5 if edge else 6 if outside else 4
                attrs[y*4+x//8]=8+pal
                attrs[y*4+31-x//8]=40+pal
            maps+=row+row[::-1]
    print("Channel",len(tiles),"tiles")
    assert len(tiles)<=256
    emit("sea",[v for t in tiles for v in t])
    emit("strips",maps)
    emit("surface",attrs)

def skyline():
    bank(2)
    for n in range(3):
        im=Image.open(OUT/f"horizon{n}.png")
        ts,ids,attr=background(im)
        assert len(ts)<=3072
        emit("sky"+str(n),ts+[0]*(3072-len(ts)))
        emit("sky_ids"+str(n),ids)
        emit("sky_attr"+str(n),attr)
        emit("sky_pal"+str(n),palette(im,16),True)

def craft():
    im=Image.open(OUT/"craft.png")
    emit("boats",[v for y in range(0,96,16) for x in range(0,32,8)
                  for dy in (0,8) for v in tile(im,x,y+dy)])

def font():
    # Five columns per letter, rows as bit masks.
    patterns=[
    [0]*7,
    [14,17,19,21,25,17,14],[4,12,4,4,4,4,14],[14,17,1,2,4,8,31],
    [30,1,1,14,1,1,30],[2,6,10,18,31,2,2],[31,16,16,30,1,1,30],
    [14,16,16,30,17,17,14],[31,1,2,4,4,8,8],[14,17,17,14,17,17,14],
    [14,17,17,15,1,1,14],
    [14,17,17,31,17,17,17],[30,17,17,30,17,17,30],[15,16,16,16,16,16,15],
    [30,17,17,17,17,17,30],[31,16,16,30,16,16,31],[31,16,16,30,16,16,16],
    [15,16,16,19,17,17,15],[17,17,17,31,17,17,17],[14,4,4,4,4,4,14],
    [7,2,2,2,2,18,12],[17,18,20,24,20,18,17],[16,16,16,16,16,16,31],
    [17,27,21,21,17,17,17],[17,25,25,21,19,19,17],[14,17,17,17,17,17,14],
    [30,17,17,30,16,16,16],[14,17,17,17,21,18,13],[30,17,17,30,20,18,17],
    [15,16,16,14,1,1,30],[31,4,4,4,4,4,4],[17,17,17,17,17,17,14],
    [17,17,17,17,17,10,4],[17,17,17,21,21,21,10],[17,17,10,4,10,17,17],
    [17,17,10,4,4,4,4],[31,1,2,4,8,16,31],
    [0,4,4,0,4,4,0],[0,0,0,0,0,6,6],[1,1,2,4,8,16,16],[0,0,0,31,0,0,0],
    [4,4,4,4,4,0,4],[16,24,28,30,28,24,16],[1,3,7,15,7,3,1],[0,4,4,31,4,4,0],
    [6,12,12,31,6,12,8]]
    im=Image.new("P",(512,8))
    for n,rows in enumerate(patterns):
        for y,bits in enumerate(rows):
            for x in range(5):
                if bits&(16>>x):
                    for dx in (1,2):
                        im.putpixel((8*n+x+dx,y),2 if n in (42,43,45) else 3 if y<5 else 1)
    for i in range(9):
        for x in range(8):
            for y in range(1,7):
                im.putpixel(((46+i)*8+x,y), (3 if y==1 else 2 if i==8 else 1) if x<i else int(y==6))
    emit("letters",[v for i in range(55) for v in tile(im,i*8,0)])

def poster():
    bank(5)
    im=Image.open(OUT/'poster.png')
    ts,ids,attrs=background(im)
    print('Poster',len(ts)//16,'tiles')
    assert len(ts)<=448*16
    emit("logo",ts+[0]*(448*16-len(ts)))
    emit("logo_ids",[i if i<192 else i-192 for i in ids])
    emit("logo_attr",[a+(8 if i>=192 else 0) for i,a in zip(ids,attrs)])
    emit("logo_pal",palette(im,32),True)

if __name__=="__main__":
    header=(OUT/"gfx.h").open("w")
    bank(1)
    emit("lateral",[(round(x*(y+5)/72)+48)%256 for x in range(-72,73,2) for y in range(96)])
    emit("turn",[round(-x*((67-y)/67)**2)%256 for x in range(-48,49,2) for y in range(96)])
    emit("depth",[min(95,max(0,round(72*300/(d+300))-5)) for d in range(-80,4096,8)])
    bank(3)
    water()
    craft()
    font()
    fx=Image.open(OUT/"effects.png")
    emit("effects",[v for y in range(0,96,16) for x in range(0,32,8)
                  for dy in (0,8) for v in tile(fx,x,y+dy)])
    # Podium trophy, a piece of confetti and two foam streaks.
    prize=[
      "......111111111111......",
      "..11112222222222221111..",
      ".12..1211222222223...21.",
      ".12..1211221122223...21.",
      ".12..1211211112223...21.",
      "..12.1212221122223..21..",
      "...122212222222233221...",
      ".....3222222222333......",
      ".......322222233........",
      ".........32223..........",
      "..........123...........",
      ".........12223..........",
      "........1222223.........",
      "......111111111111......",
      "......322222222223......",
      ".....33333333333333.....",
    ]
    icons=Image.new("P",(64,16))
    for y,line in enumerate(prize):
        for x,pix in enumerate(line):
            if pix!='.': icons.putpixel((x,y),int(pix))
        if y<4:
            icons.putpixel((25+y//2,y),2)
            icons.putpixel((26+y//2,y),1)
        icons.putpixel((32+7-y//2,y),1 if y>6 else 2)
        icons.putpixel((40+7-y//3,y),1 if y>8 else 2)
        for x in range(8):
            if x==0 or y<8:
                icons.putpixel((48+x,y),1 if x and y<8 and ((x>>1)^(y>>1))&1 else 3)
        if y<6:
            icons.putpixel((56+5-y//2,y),2 if y<4 else 1)
    emit("prizes",[v for x in range(0,64,8) for y in (0,8) for v in tile(icons,x,y)])
    skyline()
    if (OUT/"poster.png").exists(): poster()
