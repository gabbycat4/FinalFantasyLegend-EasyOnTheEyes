# SawGod: Easy on the Eyes

*The Final Fantasy Legend (WonderSwan Color remake), calm and smooth for sensitive eyes*

This is a fork of [SawGod](https://github.com/projectsawgod/sawgod), the native PC rebuild of the 2002
WonderSwan Color remake of *Makai Toushi SaGa* (The Final Fantasy Legend). It keeps everything SawGod does and
adds a few options for people who get eye strain from blurry-looking pixel art, shaking screens and uneven
scrolling. It was tuned on a 240 Hz monitor, but every change helps at any refresh rate.

**You need your own Japanese WonderSwan Color ROM** of *魔界塔士 Sa・Ga* (Makai Toushi SaGa). No game data is
included in this repository or in the download.

## What's new

All of these change only the picture (or how fast it is made). The game itself plays exactly by its original
rules. Every new feature has an On/Off switch in **Options → Video**, so you can compare.

| Feature | What it does |
|---|---|
| **Smooth Battle Art** (On) | Battle monsters and backgrounds are drawn with an edge-smoothing filter made for pixel art (xBR-style). The original art is full of tiny speckles and staircase edges, which at a large size look blurry and busy. Now the shapes are clean and easy to look at. Menus, portraits and text stay exactly as they were. |
| **Screen Shake** (Off) | The original game shakes the whole screen when someone is hit and during some attacks. With this off, the picture stays still. The game still "shakes" on the inside (same timing, same rules); it is just not drawn. |
| **Smooth Map Pixels** (On) | On the tilted (Mode 7) world map, mountains, towns and bushes no longer shimmer while you walk. Under the tilted camera, each game pixel covers an uneven, changing number of screen pixels, so plain pixel edges jumped back and forth. Now each pixel stays solid and only its very edge is softened by one screen pixel, so edges glide instead of jumping. |
| **Smoother world-map scrolling** | When Graphics is set to **Enhanced** (or WSC), the game no longer draws the hidden Game Boy picture in the background every frame. That made each game frame faster, so at 240 Hz the pictures arrive on time and walking on the world map is more even. (Nothing to switch: it happens automatically.) |

### How the world-map shimmer fix works

On the tilted Mode 7 world map, the ground is pixel art laid on a slanted floor. Near the bottom of the screen a
game pixel might be 3.4 screen pixels wide, a little higher up 3.1, and as you walk these sizes keep changing.
A screen can only show whole pixels, so each game pixel was drawn as either 3 or 4 screen pixels, and which one
kept flipping from frame to frame. On high-contrast art like mountains, every edge jumped back and forth by a
whole screen pixel, at slightly different moments on every row. That restless flicker is the shimmer.

**Smooth Map Pixels** keeps the inside of each game pixel exactly its original solid colour, and blends only the
one screen pixel right on its edge, by exactly how much of that screen pixel the game pixel really covers. When
the art moves a third of a pixel, the edge moves a third of a pixel too, instead of waiting and then jumping. The
picture stays sharp, but the edges glide. It is used only where it helps (the tilted world map's nearby ground
and landmarks like towns); characters are already drawn at whole-pixel sizes and the far-away ground was already
smooth, so they are unchanged.

## Starting settings

A new player of this fork (no settings file yet) starts with the settings it was tested with, so everything below
is already set. Players who already have SawGod settings keep theirs. Nothing here needs a 240 Hz monitor:
Smooth pacing follows whatever refresh rate your monitor has. Everything can be changed in **Options**:

- **Graphics: Enhanced.** Choosing one fixed mode (instead of Swap) locks it, so the swap keys can't change it by
  accident, and turns on the faster frames above. Do the same for **Music** in Options → Audio if you like.
- **Frame Pacing: Smooth** (the default). It draws in-between pictures at your monitor's refresh rate, up to
  240 a second. *Exact* only shows the game's own 75 pictures a second, which looks like stutter on a fast monitor.
- **Screen Mode: Off** gives plain, clean pixels (the IPS and LCD modes add screen-texture lines).
- **Bloom FX, HD Battles and Tilt-Shift: Off** (calmer, plainer picture).
- **Smooth Battle Art: On, Smooth Map Pixels: On, Screen Shake: Off.**
- **Fullscreen: On** (Alt+Enter switches; play fullscreen for the smoothest result).

A FreeSync/G-Sync (VRR) monitor works fine with Smooth.

## Play on Linux

1. Download `SawGod-EasyOnTheEyes-x86_64.AppImage` from the [Releases](../../releases) page.
2. Make it executable: right-click it → Properties → Permissions → *Allow executing file as program*, or in a
   terminal: `chmod +x SawGod-EasyOnTheEyes-x86_64.AppImage`
3. Double-click it. On first run, choose your ROM (`.wsc`, `.zip` or `.7z`); the game checks it and extracts
   what it needs.

Your settings and saves are kept in `~/.local/share/sawgod/sawgod/`. Coming from the official SawGod Linux
download (the `sawgod-linux-x86_64` folder)? Copy its `saves` folder and `sawgod.toml` into that folder to keep
your progress and settings.

### Switching features off

- **Smooth Battle Art, Smooth Map Pixels, Screen Shake:** Options → Video (they also live in `sawgod.toml` as
  `enhanced.smooth_battle_art`, `enhanced.smooth_map_pixels` and `video.screen_shake`).
- **Faster frames:** start the game with `SAWGOD_ALWAYS_DRAW_GB=1` to draw the hidden Game Boy picture every
  frame again, as the original SawGod does.

## Build it yourself

Follow SawGod's [build guide](docs/BUILDING.md). On Arch/CachyOS, first install the tools
(`sudo pacman -S --needed base-devel clang cmake ninja python git fluidsynth`), then:

```sh
git clone --recurse-submodules https://github.com/gabbycat4/sawgod.git SawGodEasyOnTheEyes
cd SawGodEasyOnTheEyes
git checkout easy-on-the-eyes
python3 -m venv tools/.venv
tools/.venv/bin/python -m pip install -r tools/requirements.txt
. tools/.venv/bin/activate
cmake --preset linux-release
cmake --build --preset linux-release
./build/linux-release/sawgod
```

The compiled shaders are included, so you only need the shader tools (`directx-shader-compiler`,
`spirv-cross`) if you change a shader in `assets/shaders/`; see `tools/compile_shaders.py`.

## Credits

All the hard work of rebuilding the game is [SawGod](https://github.com/projectsawgod/sawgod)'s (public domain,
CC0 1.0). This fork's changes are public domain too. They were made with AI assistance (Claude), measured and
tested step by step by a player with sensitive eyes. The notes behind every change are in [`eyes/notes.txt`](eyes/notes.txt).

---

*Below: the original SawGod README.*

# What is SawGod?

**魔界塔士 Sa・Ga / The Final Fantasy Legend**: a static recompilation (partially decompiled for readability) and
native rebuild of the 2002 WonderSwan Color remake of the 1989 Game Boy RPG, for Windows, macOS, Linux and Android.

**[sawgod.ws](https://sawgod.ws)** · **[Download](https://github.com/projectsawgod/sawgod/releases/latest)** ·
[Report a problem](https://github.com/projectsawgod/sawgod/issues)

SawGod needs your own Japanese WonderSwan Color ROM of *魔界塔士 Sa・Ga* (Makai Toushi SaGa). No game data is
included, and none will be provided.

## What it does.

- **Three graphics modes, switchable at any time:** Game Boy and WonderSwan Color use the
  original artwork, while Enhanced adds Mode 7 world maps, point lighting, depth of field and bloom.
- **Three soundtracks:** Game Boy, WonderSwan Color, and new human-arranged versions of the original music.
- **A redesigned interface** with room for longer names and item descriptions, and a new English translation
  written for it. The original Japanese text is also available.
- **Quality of life:** nine save slots and autosave, gamepad remapping, fast-forward, optional boosts and cheats.
- **Moddable:** graphics, game data and text are plain resource files you can easily override.

SawGod is not an emulator wrapper: it is built on a static recompilation of the WonderSwan Color game,
partially decompiled for readability.
The game defaults to Enhanced with some quality-of-life
options.

## Play

Download the package for your system from the
[latest release](https://github.com/projectsawgod/sawgod/releases/latest), unpack it and run it. On first run,
choose your ROM (`.wsc`, `.zip` or `.7z`); SawGod checks it and extracts the game data locally. Each package
includes a README with controls, data locations and platform notes. Android builds **require** a gamepad for now.

## The original game: sawgod-vanilla

**sawgod-vanilla** is a [separate one-time download](https://github.com/projectsawgod/sawgod/releases/tag/vanilla)
that will not be updated: a small SDL3 front end for the original Japanese WSC game, with its own menus,
sound, three save slots and cartridge behavior. Supply the supported `.wsc` ROM
on the command line, place it beside the executable, or select it in the file picker. Raw SRAM saves go
beside the ROM as `<rom name>.sav`. See the package README for controls and the shipped input mapping file.

It runs SawGod's static recompilation (partially decompiled for readability), verified routine by routine
against the original by differential tests and fuzzing.

## Build, mod and contribute

- [Build and test](docs/BUILDING.md)
- [Mods](docs/MODS.md) and [data tables](docs/DATA_TABLES.md)
- [Code map](docs/CODE_MAP.md)
- [Contributing](CONTRIBUTING.md): the one hard rule is no ROM data in the repository.

## License

SawGod's own code is public domain (CC0 1.0, [LICENSE](LICENSE)): use it for anything, no permission or credit needed. Third-party components keep their own terms; see
[LICENSES.md](LICENSES.md), which also credits the projects that helped build SawGod.

SawGod was made with AI assistance (Claude). The English translation and the Enhanced music arrangements were
made by hand.
