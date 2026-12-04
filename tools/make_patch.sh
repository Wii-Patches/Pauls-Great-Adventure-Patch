#!/bin/sh
# Rebuild the patched WAD and an xdelta patch from the clean Japanese WAD.
set -e
T=$(cd "$(dirname "$0")" && pwd); W=$T/../work; O=$T/../out
PY=${PYTHON:-python3}
"$PY" -I "$T/build.py" "$@"
if [ -n "$TEST_OP" ]; then  # debug: play a gag script as the attract-mode opening
  if [ -f "$TEST_OP" ]; then cp "$TEST_OP" "$W/build/x2/script.d/script/script_op.txt"
  else cp "$W/build/x2/script.d/script/$TEST_OP" "$W/build/x2/script.d/script/script_op.txt"; fi
fi
rm -rf "$W/wadbuild"; cp -R "$W/wad" "$W/wadbuild"
cp "$W/build/00000001.app" "$W/wadbuild/00000001.app"
wszst create "$W/build/x2" --u8 -q -o -d "$W/wadbuild/00000002.app"
# Wii Menu channel banner: English name and logo
"$PY" -I "$T/channel.py" "$W/wad/00000000.app" "$W/wadbuild/00000000.app" "$W/build/c0"
# HOME Menu: English layout and text in place of the Japanese
for c in 3 5; do rm -rf "$W/build/c$c"; wszst x -q "$W/wad/0000000$c.app" -d "$W/build/c$c"; done
python3 -I "$T/homemenu.py" "$W/build/c3"
cp "$W/build/c5/HomeButton3/LZ77_homeBtn_nwm_eng.arc" "$W/build/c5/HomeButton3/LZ77_homeBtn_nwm_jpn.arc"
for c in 3 5; do wszst create "$W/build/c$c" --u8 -q -o -d "$W/wadbuild/0000000$c.app"; done
# strap screen: show the English one in place of the Japanese
rm -rf "$W/build/c6"; wszst x -q "$W/wad/00000006.app" -d "$W/build/c6"
cp "$W/build/c6/strapImage_En_LZ.bin" "$W/build/c6/strapImage_jp_LZ.bin"
wszst create "$W/build/c6" --u8 -q -o -d "$W/wadbuild/00000006.app"
mkdir -p "$O"
rm -f "$O/paul_en.wad"
Sharpii WAD -p "$W/wadbuild" "$O/paul_en.wad" >/dev/null
"$PY" -I "$T/regionfree.py" "$O/paul_en.wad"
xdelta3 -e -f -9 -s "$W/clean.wad" "$O/paul_en.wad" "$O/Paul_no_Daibouken_EN.xdelta"
ls -la "$O"
