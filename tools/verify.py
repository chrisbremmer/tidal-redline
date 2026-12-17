"""Check the actual release image, including the audio reaching both speakers."""
from io import BytesIO
from hashlib import sha256
from pathlib import Path
from pyboy import PyBoy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
rom = (ROOT / "dist/tidal-redline.gbc").read_bytes()
assert len(rom) == 131072
assert rom[0x134:0x140] == b"TIDALREDLINE"
assert rom[0x143] == 0xc0
assert rom[0x147:0x14a] == bytes([0x1b,2,2])
assert not (sum(rom[0x134:0x14e])+25)&255
assert (sum(rom[:0x14e])+sum(rom[0x150:]))&65535 == int.from_bytes(rom[0x14e:0x150],"big")
print("PASS 128 KiB CGB-only, MBC5, 8 KiB SRAM, header and global checksums", sha256(rom).hexdigest())

def sound(game):
    samples=[]
    for _ in range(120):
        game.tick(1,True,True)
        samples.append(game.sound.ndarray.copy())
    signal=np.concatenate(samples)
    assert np.min(signal.std(axis=0)) > 0.5
    return sha256(signal.tobytes()).digest()

tracks=set()
for track in range(3):
    game=PyBoy(BytesIO(rom),window="null",sound_emulated=True)
    try:
        game.set_emulation_speed(0)
        game.tick(180,True,True)
        tracks.add(sound(game))
        for _ in range(track+1):
            game.button('right',delay=3)
            game.tick(16,True,True)
        game.button('a',delay=3)
        game.tick(220,True,True)
        assert game.memory[0xff4d]&128
        tracks.add(sound(game))
    finally:
        game.stop(save=False)
assert len(tracks)==4
print("PASS stereo audio on title and three time trials, double-speed enabled")
