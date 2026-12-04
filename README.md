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

The title ID and region are the same as the original (Japanese), so on real hardware you need a Japanese console or a region-free setup, just as with the original game.

## Notes

- The patch is fairly large (~31 MB) because WAD contents are encrypted, so every changed byte scrambles the whole block around it.
- Puns and Kansai-dialect jokes are adapted into English rather than translated literally.
- No game data is included in this repository; you need your own copy of the game.
