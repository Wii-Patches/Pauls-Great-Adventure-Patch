#!/bin/sh
# Unpack the clean Japanese WAD into work/ (run once before make_patch.sh).
# usage: tools/setup.sh "Chindouchuu!! Paul no Daibouken (Japan) (WiiWare).wad"
set -e
T=$(cd "$(dirname "$0")" && pwd); W=$T/../work; PY=${PYTHON:-python3}
[ -f "$1" ] || { echo "usage: $0 <clean Japanese WAD>"; exit 1; }
SUM=$( (md5 -q "$1" 2>/dev/null || md5sum "$1") | cut -c1-32)
[ "$SUM" = fb7b2f2ba084e0382b9ae7d7ce73e10d ] || echo "warning: WAD MD5 is $SUM, expected fb7b2f2ba084e0382b9ae7d7ce73e10d"
rm -rf "$W"; mkdir -p "$W"
cp "$1" "$W/clean.wad"
Sharpii WAD -u "$W/clean.wad" "$W/wad" >/dev/null
wszst x "$W/wad/00000002.app" -d "$W/orig2" -q -o    # content 2, kept pristine
for d in script image map; do       # LZ-compressed textures -> TPL -> PNG
  src=$W/orig2/$d; [ $d = script ] && src=$W/orig2/script.d/script
  mkdir -p "$W/dec/$d" "$W/png/$d"
  for f in "$src"/*_LZ.bin; do
    n=$(basename "$f" _LZ.bin)
    [ "$(head -c 1 "$f" | od -An -tx1 | tr -d ' ')" = 10 ] || [ "$(head -c 1 "$f" | od -An -tx1 | tr -d ' ')" = 11 ] || continue
    "$PY" -I "$T/lz.py" d "$f" "$W/dec/$d/$n.tpl"
    [ "$(head -c 4 "$W/dec/$d/$n.tpl" | od -An -tx1 | tr -d ' ')" = 0020af30 ] || { rm "$W/dec/$d/$n.tpl"; continue; }
    wimgt decode -q -o "$W/dec/$d/$n.tpl" -d "$W/png/$d/$n.png"
  done
done
echo "work/ is ready; now run tools/make_patch.sh"
