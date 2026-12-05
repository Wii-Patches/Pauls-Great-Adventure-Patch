# Paul's Great Adventure – English Translation Patch

English translation patch for **Chindōchū!! Pōru no Daibōken** (珍道中!!ポールの大冒険, "A Wacky Trip!! Paul's Great Adventure"), a WiiWare platformer released only in Japan.

All of the game's text and graphics are in English. The voice acting is still in Japanese.

## What's translated

- All ~100 gag captions in the six stages, re-lettered in the original caption style (coloured fill, white outline, drop shadow) in FOT-Rodin NTLG
- The opening, the between-stage dialogue and the ending text
- Menus, pause screen, practice stage, gallery (gag names), results, and the save and error messages
- Title logo (all three colour variants), the two disclaimer screens and the save-data banner
- Tutorial signboards in the practice stage, plus the signboards in the Antarctica and Shaolin stages
- Staff credits (names romanised, given name first), Options screen and the Wii Remote warnings
- Wii Menu channel: English name and English logo on the channel banner and icon
- The HOME Menu (it uses the English layout and text that ship with the game), including its controls page, and the wrist-strap screen (also the game's own English version)

## How to apply

Download `Paul_no_Daibouken_EN.xdelta` from the [latest release](../../releases/latest).

You need the clean Japanese WAD:

| | |
|---|---|
| File | `Chindouchuu!! Paul no Daibouken (Japan) (WiiWare).wad` |
| Size | 31,760,768 bytes |
| MD5 | `fb7b2f2ba084e0382b9ae7d7ce73e10d` |
| SHA-1 | `e8a3c9f49c4f31a395abf0fdaf2aa70cd4009b75` |

Apply the patch with any xdelta3 patcher (Delta Patcher, xdelta UI, or the command line):

```
xdelta3 -d -s "Chindouchuu!! Paul no Daibouken (Japan) (WiiWare).wad" Paul_no_Daibouken_EN.xdelta paul_en.wad
```

Install `paul_en.wad` with a WAD manager on a Wii (or vWii), or open it in Dolphin.

The patched WAD is region free, so it installs and runs on Wii (and vWii) consoles of any region. Its TMD is fakesigned, so install it with a WAD manager running on an IOS with signature checks patched out (as with any modified WAD). The title ID (WPDJ) is unchanged.

## Building from source

The `tools/` folder rebuilds the patched WAD and the xdelta from the clean WAD. No game data is included.

You need:

- Python 3 with Pillow and NumPy (`pip install pillow numpy`)
- [Wiimms SZS Tools](https://szs.wiimm.de/) (`wszst`, `wimgt`)
- [Sharpii](https://github.com/TheShadowEevee/Sharpii-NetCore) (`Sharpii` on your `PATH`)
- `xdelta3`
- The FOT-Rodin NTLG Pro (M, DB, B, EB, UB) and FOT-Matisse Pro M fonts. Point `FONT_DIR` at the folder that holds them (default `~/Library/Fonts`).

```
tools/setup.sh "Chindouchuu!! Paul no Daibouken (Japan) (WiiWare).wad"
FONT_DIR=/path/to/fonts tools/make_patch.sh
```

`setup.sh` unpacks the WAD into `work/`; `make_patch.sh` writes `out/paul_en.wad` and `out/Paul_no_Daibouken_EN.xdelta`. Set `PYTHON` to use a specific interpreter (for example a virtualenv).

| File | What it does |
|---|---|
| `tools/spec.py` | All translations: gag captions, script text, DOL strings, credits |
| `tools/build.py` | Re-letters the caption sheets, patches scripts and textures |
| `tools/render.py` | Caption lettering (fill, outline, shadow) |
| `tools/images.py`, `tools/signs.py`, `tools/pixfont.py` | Title logo, disclaimers, signboards, HOME Menu controls page |
| `tools/dol.py` | Patches Shift-JIS strings in the main DOL |
| `tools/channel.py` | Wii Menu channel banner, icon and name |
| `tools/regionfree.py` | Makes the packed WAD region free and fakesigns its TMD |
| `tools/homemenu.py` | Switches the HOME Menu to its English text |
| `tools/lz.py` | Nintendo LZ10/LZ11 (de)compression |
| `tools/dolstr.py` | Lists Shift-JIS strings in a DOL (for finding new text) |

## Notes

- The patch is fairly large (~31 MB) because WAD contents are encrypted, so every changed byte scrambles the whole block around it.
- Puns and Kansai-dialect jokes are adapted into English rather than translated literally.
- No game data is included in this repository; you need your own copy of the game.

Copyright (c) 2026 quatric


---

## Contact

- Discord: https://discord.gg/GDsUqK498S
