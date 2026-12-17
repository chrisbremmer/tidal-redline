"""Race the GBC cartridge with PyBoy controller inputs and read-only telemetry.

Build the cartridge first. Keep its matching linker .noi file beside it.
The driver chooses buttons using live positions. No emulator memory writes,
save states, wall-clock sleeps or user battery files are involved.
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pyboy import PyBoy

ROM = Path(__file__).resolve().parents[1] / "dist" / "tidal-redline.gbc"
TITLE, GUIDE, READY, RACE, PAUSED, RESULT, CUP_WIN = range(7)


def check(ok, detail):
    if not ok:
        raise AssertionError(detail)


class Pilot:
    def __init__(self, rom, battery=None):
        self.addr = {}
        for line in rom.with_suffix(".noi").read_text().splitlines():
            p = line.split()
            if len(p) == 3 and p[0] == "DEF" and p[1].startswith("_"):
                self.addr[p[1][1:]] = int(p[2], 16)
        self.game = PyBoy(BytesIO(rom.read_bytes()), ram_file=battery,
                          window="null", sound_emulated=False)
        self.game.set_emulation_speed(0)
        self.mem = self.game.memory
        self.held = set()
        self.frame((), 180)
        check(self.byte("state") == TITLE, "missing title")

    def byte(self, name, i=0):
        return self.mem[self.addr[name] + i]

    def signed(self, name, i=0):
        return (self.byte(name, i) + 128) % 256 - 128

    def word(self, name, i=0):
        return self.byte(name, 2*i) + 256*self.byte(name, 2*i + 1)

    def records(self):
        return tuple(self.word("best", i) for i in range(3))

    def frame(self, keys=(), frames=1):
        keys = set(keys)
        for button in self.held - keys:
            self.game.button_release(button)
        for button in keys - self.held:
            self.game.button_press(button)
        self.held = keys
        self.game.tick(frames, True)

    def press(self, key):
        self.frame((), 5)
        self.frame([key], 4)
        self.frame((), 5)

    def wait(self, wanted, limit=360):
        for _ in range(limit):
            if self.byte("state") == wanted:
                return
            self.frame()
        raise AssertionError(f"expected state {wanted}, got {self.byte('state')} "
                             f"after {limit} frames")

    def label(self, row, expected, window=False):
        start = (0x9c00 if window else 0x9800) + 32*row
        alphabet = " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:./-!><+*"
        line = "".join(alphabet[v-192] if 192 <= v <= 237 else "?"
                       for v in self.mem[0, start:start+20])
        check(expected in line, f"expected {expected!r} in {line!r}")

    def training(self):
        self.label(14, "WORLD CUP")
        self.press("b")
        self.wait(GUIDE)
        self.frame((), 30)
        self.label(1, "PILOT SCHOOL")
        self.press("a")
        self.wait(TITLE)
        self.frame((), 30)
        self.press("left")
        self.label(14, "TIME TRIAL")
        self.label(15, "NEON HARBOR")
        self.press("a")
        self.wait(RACE)
        check(self.byte("trial") and self.byte("course") == 2, "wrong trial")
        self.frame((), 30)
        self.label(0, "SOLO")
        self.wait(RESULT, 8000)
        self.frame((), 40)
        self.label(1, "TIME UP", True)
        check(not self.byte("won") and not any(self.records()), "false qualification")
        self.press("a")
        self.wait(RACE)
        check(self.byte("clock_left") and self.byte("course") == 2, "trial retry")
        self.press("start")
        self.wait(PAUSED)
        self.frame((), 20)
        self.label(1, "PAUSED", True)
        self.press("select")
        self.wait(TITLE)
        self.frame((), 30)
        self.press("right")
        self.label(14, "WORLD CUP")
        print("PASS guide, trial selection, time up, retry, pause, quit and title")

    def pause(self):
        self.press("start")
        self.wait(PAUSED)
        freeze = ("distance", "elapsed", "bolt", "rival")
        before = [self.word(k) for k in freeze]
        self.frame(["a", "right"], 45)
        check(before == [self.word(k) for k in freeze], "simulation ran while paused")
        self.press("start")
        self.wait(RACE)
        print("PASS Start paused the simulation for 45 frames, Start resumed")

    def steer(self):
        here = self.word("distance")
        x = self.signed("lane")
        threats = [self.signed("rival_lane", i) for i in range(5)
                   if -60 <= self.word("rival", i) - here <= 400]
        gap = self.word("bolt") - here
        target = self.signed("bolt_lane") if 0 <= gap < 900 else 0
        if threats:
            def cost(y):
                danger = sum(max(0, 29 - abs(r - y)) for r in threats)
                return danger*15 + abs(y - target) + abs(y - x)
            target = min(range(-56, 57, 4), key=cost)
        error = target - x + self.signed("curve") // 8
        keys = ["a", "b"]
        if abs(error) > 2:
            keys.append("right" if error > 0 else "left")
        return keys

    def race(self, course):
        self.wait(RACE)
        check(self.byte("course") == course and not self.byte("trial"), "wrong event")
        hits = boost = pickups = skims = 0
        prior = 0
        last_stun = 0
        maximum = 0
        for frame in range(7500):
            if self.byte("state") != RACE:
                break
            if course == 0 and frame == 125:
                self.pause()
            self.frame(self.steer())
            stun = self.byte("stun")
            hits += bool(stun and not last_stun)
            last_stun = stun
            event = self.byte("message")
            pickups += event == 1 and prior != 1
            skims += event == 2 and prior != 2
            prior = event
            boost += bool(self.byte("turbo"))
            maximum = max(maximum, self.byte("throttle"))
        else:
            raise AssertionError(f"race {course+1} stalled at {self.word('distance')}")
        self.frame((), 50)
        rank = self.byte("rank")
        print(f"Course {course+1}  rank {rank}  {frame} racing frames  "
              f"{self.word('elapsed')} ticks  speed peak {maximum}  "
              f"{boost} boost frames  {hits} impacts  {pickups} pickups  {skims} skims  "
              f"clock {self.byte('clock_left')}  distance {self.word('distance')}")
        check(self.byte("state") in (RESULT, CUP_WIN), "race did not end")
        check(self.byte("won") and 1 <= rank <= 3-course, "failed to qualify")
        self.label(1, "QUALIFIED" if course < 2 else "CUP CHAMPION", True)
        check(boost and maximum and pickups, "no boost, acceleration or pickup observed")


def play(rom):
    print(rom.name, sha256(rom.read_bytes()).hexdigest())
    battery = BytesIO()
    bot = Pilot(rom)
    try:
        bot.training()
        for course in range(3):
            bot.press("a")
            bot.race(course)
        if bot.byte("state") == RESULT:
            bot.press("a")
        bot.wait(CUP_WIN)
        bot.frame((), 60)
        print("PASS all three courses and cup victory")
        records = bot.records()
        bot.press("a")
        bot.wait(TITLE)
        bot.frame((), 30)
        bot.label(14, "WORLD CUP")
    finally:
        bot.game.stop(ram_file=battery)
    battery.seek(0)
    reboot = Pilot(rom, battery)
    try:
        check(reboot.records() == records and all(records), "lost times on cold boot")
        print("PASS records on cold boot", records)
        check(reboot.byte("unlocked"), "Tempest not unlocked")
        reboot.press("left")
        reboot.label(14, "TEMPEST CUP")
        for course in range(3):
            reboot.press("a")
            reboot.race(course)
            check(reboot.byte("tempest"), "not in Tempest")
        reboot.label(6, "STORM MASTER", True)
        check(reboot.records()==records, "mirror lap displaced standard ghost")
        print("PASS unlocked Tempest on cold boot and won all three mirrored races")
        reboot.press("a")
        reboot.wait(TITLE)
        reboot.frame((), 30)
        reboot.press("right")
        reboot.press("right")
        reboot.label(14, "GHOST")
        reboot.press("a")
        reboot.wait(RACE)
        reboot.frame((), 90)
        check(reboot.byte("ghost_active") and reboot.word("ghost_d") > 200,
              "recorded boat failed to leave starting line")
        check(reboot.word("distance") == 0, "ghost moved live boat")
        check(any(reboot.mem[p+3] == 5 and reboot.mem[p+2] in (16,24,32)
                  for p in range(0xfe00,0xfea0,4)), "ghost sprite absent")
        print("PASS saved ghost races independently of stationary player")
    finally:
        reboot.game.stop(save=False)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    play(parser.parse_args().rom)
