"""Assemble a local Binjgb preview from the exact GBDK cartridge.

Run python3 tools/preview.py after building the ROM. Pass --app-data for
a GB Studio installation outside the ModRetro macOS toolchain. The generated
files stay in build/web, including all upstream player and WebAssembly files.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copytree, ignore_patterns

ROOT = Path(__file__).resolve().parents[1]
APP_DATA = (Path.home() / "Library/Application Support/modretro-chromatic"
            / "toolchain/.local/vendor/gb-studio/appData")
TITLE = "Tidal Redline"
ROM = ROOT / "dist/tidal-redline.gbc"
OUTPUT = ROOT / "build/web"
CONTROLS = {
    "up": ["ArrowUp", "w"], "down": ["ArrowDown", "s"],
    "left": ["ArrowLeft", "a"], "right": ["ArrowRight", "d"],
    "a": ["z", "j", "Alt"], "b": ["x", "k", "Control"],
    "start": ["Enter"], "select": ["Shift"],
}


def export(app_data, rom=ROM, output=OUTPUT):
    template = app_data / "webTemplates/binjgb"
    runtime = app_data / "wasm/binjgb"
    if not (template / "index.html").is_file() or not (runtime / "binjgb.wasm").is_file():
        raise SystemExit("Missing Binjgb. Point --app-data at GB Studio's appData folder.")
    if not rom.is_file():
        raise SystemExit(f"Build {rom.name} before generating the preview.")
    data = rom.read_bytes()
    if len(data) < 32768 or (sum(data[0x134:0x14E]) + 25) & 255:
        raise SystemExit("The cartridge header checksum is invalid.")

    copytree(template, output, dirs_exist_ok=True,
             ignore=ignore_patterns("gbstudio.web-template.json"))
    copytree(runtime, output / "js", dirs_exist_ok=True)
    index = output / "index.html"
    html = index.read_text(encoding="utf-8")
    for token, value in {
        "PROJECT_NAME": TITLE,
        "AUTHOR": "",
        "COLORS_HEAD": "<style>body { background-color: #090e25 }</style>",
        "PROJECT_HEAD": "",
    }.items():
        html = html.replace(f"___{token}___", value)
    index.write_text(html, encoding="utf-8")

    target = output / "rom" / rom.name
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(data)
    config = {
        "version": 1,
        "rom": target.relative_to(output).as_posix(),
        "project": {"name": TITLE, "author": ""},
        "colorCorrection": "none",
        "customControls": CONTROLS,
    }
    (output / "gbstudio.json").write_text(json.dumps(config, indent=2) + "\n",
                                           encoding="utf-8")
    if target.read_bytes() != data:
        raise SystemExit("Preview ROM differs from the cartridge.")
    print(f"{target.name} SHA-256 {sha256(data).hexdigest()}")
    print(f"Serve {output} over local HTTP.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--app-data", type=Path, default=APP_DATA)
    export(parser.parse_args().app_data)
