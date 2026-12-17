GBDK_HOME ?= $(HOME)/Library/Application Support/modretro-chromatic/toolchain/.local/gbdk
PYTHON ?= $(HOME)/Library/Application Support/modretro-chromatic/toolchain/.local/pyboy-venv/bin/python
CCGB = "$(GBDK_HOME)/bin/lcc"
ROM = dist/tidal-redline.gbc
SOURCES = $(wildcard src/*.c)
GRAPHICS = build/gfx1.c build/gfx2.c build/gfx3.c build/gfx5.c
all: $(ROM)

build/gfx.h: $(wildcard art/*.py)
	mkdir -p build
	"$(PYTHON)" art/horizons.py
	"$(PYTHON)" art/craft.py
	"$(PYTHON)" art/effects.py
	"$(PYTHON)" art/poster.py
	"$(PYTHON)" art/compile.py

$(ROM): build/gfx.h $(SOURCES) $(wildcard src/*.h)
	mkdir -p dist
	$(CCGB) -Wm-yC -Wm-yo8 -Wl-yt0x1B -Wm-ya1 -Wm-ynTIDALREDLINE -Wl-m -Wl-j -Ibuild -o $(ROM) $(SOURCES) $(GRAPHICS)

.PHONY: all
