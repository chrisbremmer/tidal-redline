"""Capture genuine race frames with the same controller-only pilot used in QA."""
from PIL import Image
from playtest import Pilot, ROM, TITLE, READY, RACE, CUP_WIN

def run():
    output=ROM.parents[1]/'docs'
    output.mkdir(exist_ok=True)
    pilot=Pilot(ROM)
    images=[]
    stills=[]
    delays=[]
    def grab(delay=67, still=False):
        frame=pilot.game.screen.image.convert("RGB")
        if still: stills.append(frame)
        images.append(frame.resize((480,432),Image.Resampling.NEAREST))
        delays.append(delay)
    try:
        grab(1000, True)
        for course in range(3):
            pilot.press("a")
            pilot.wait(READY)
            pilot.frame((),100)
            pilot.wait(RACE)
            for n in range(3100):
                if pilot.byte("state")!=RACE: break
                pilot.frame(pilot.steer())
                if n in (184,312,435,552,724,899,1150):
                    pilot.game.screen.image.save(ROM.parents[1]/f'build/sh{course}-{n}.png')
                if 124<=n<316 and n%4==0:
                    grab(67,n==208)
            pilot.frame((),90)
            if not pilot.byte('won'): raise AssertionError('Pilot lost race')
        pilot.wait(CUP_WIN)
        grab(1300)
        pilot.game.screen.image.save(ROM.parents[1]/'build/cup.png')
    finally:
        pilot.game.stop(save=False)
    sheet=Image.new("RGB",(328,296),"#131534")
    for i,pic in enumerate(stills):
        sheet.paste(pic,((i%2)*168,(i//2)*152))
    sheet.resize((984,888),Image.Resampling.NEAREST).save(output/"courses.png")
    images[0].save(output/"replay.gif",save_all=True,append_images=images[1:],
                   duration=delays,loop=0,disposal=2)

if __name__=="__main__":
    run()
