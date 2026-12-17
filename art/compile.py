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
                    if out<7:
                        ink=3 if out<2 else (2 if d&8 else 1)
                else:
                    ink=(d>>3)&1
                    if d%16==0: ink=2
                    if out>=-2: ink=3
                im.putpixel((x,y),ink)
        for y in range(0,96,8):
            row=[]
            for x in range(0,128,8):
                t=tile(im,x,y)
                row.append(tiles.setdefault(t,len(tiles)))
                outside=128-x>y+16
                edge=abs(128-x-y-12)<=8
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

if __name__=="__main__":
    header=(OUT/"gfx.h").open("w")
    bank(3)
    water()
    if (OUT/"craft.png").exists(): craft()
    if (OUT/"horizon2.png").exists(): skyline()
