# Tidal Redline

**A 128 KiB arcade racer for Game Boy Color and ModRetro Chromatic.**

[Download the cartridge](https://github.com/chrisbremmer/tidal-redline/raw/main/dist/tidal-redline.gbc) · [Watch a race excerpt](docs/replay.gif) · [Source](src/)

![Title screen and the three coasts captured in PyBoy](docs/courses.png)

## First race

Choose World Cup and hold A through the countdown. Follow the arrow signs into each bend. Hang behind a rival to draft, then pull alongside and skim its hull to earn a burst of charge. Hit a lightning diamond to refill the bar. Spend it by holding B with A once you're up to speed. A collision kills momentum. Stay in the channel.

| Device | Keyboard | Action |
| --- | --- | --- |
| Left / Right | Arrow keys | Choose an event or steer |
| A | Z | Enter, accelerate, advance or retry |
| B | X | Guide on the title, boost during a race, return to title on results |
| Start | Enter | Pause or resume |
| Select while paused | Shift | Quit to title |

**World Cup** has five rivals. Finish in the top three at Sunset Key, top two at Ice Narrows, then win Neon Harbor. You get another shot at any missed qualification. A perfect cup is worth 30 points.

**Time Trial** is one solo race on the coast you select. A normal cup or solo finish can set a course record. Come back and race the cyan ghost of the fastest finish. Your ghost never causes a collision.

**Tempest Cup** unlocks after a World Cup win. From World Cup, press Left to enter. The bends and pickups are mirrored, the weather turns and the field gets faster. Storm runs leave the standard records intact.

## Inside the cartridge

- The game runs directly on GBDK in CGB double-speed mode. A short SM83 interrupt writes the horizontal scroll register between visible lines. Each bend combines steering and curvature tables across the 96-line waterway.
- Eight perspective maps share 222 mirrored tiles. The CGB DMA controller changes the water pattern as the boat travels. The player, five other racers, markers, spray and rain share hardware sprites.
- Six original music cues and eight effects use the two pulse channels, wave channel and noise.
- The save stores the unlock and three sampled runs in 8 KiB of battery-backed RAM. An integrity check protects ghost playback from uninitialized or damaged data.
- The art generators draw the boats, wakes, title, skylines and HUD directly on pixel grids.

## Build

Use GBDK-2020, Make and Python with Pillow. PyBoy 2.7 and NumPy are needed for tests. The defaults point to the ModRetro toolchain on macOS. For other installations pass `GBDK_HOME` and `PYTHON` to Make.

```sh
make GBDK_HOME=/path/to/gbdk PYTHON=python3
python3 tools/verify.py
python3 tools/playtest.py
python3 tools/capture.py
```

The build creates `dist/tidal-redline.gbc` and a matching local linker symbol file. Rebuild before using the controller pilot. It reads race state through those symbols and drives with ordinary buttons, without writing emulator memory. The artwork and replay in this README are emulator captures.

For the optional local preview use the installed GB Studio Binjgb files. The export script copies the compiled cartridge unchanged. It accepts `--app-data` for an alternate GB Studio installation.

```sh
python3 tools/preview.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/web
```

Open http://127.0.0.1:8000/ while the server is running.

## Verification

The emulator pilot qualified on all six races. Tests also covered time-out, retry, pause, quit, the guide, saved records, the Tempest unlock and independent ghost movement after a cold boot. The release check verifies both cartridge checksums and audio output in the title and three course themes.

Physical testing remains open. Check the clarity of the turn markers, steering at boost speed, audio balance, and retention of the ghost and cup unlock after a power cycle. Flashing overwrites the current cartridge and can erase existing saves.
