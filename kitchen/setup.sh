#!/bin/bash
# setup.sh: Blender for Python and the two fonts, in one place every script looks. Safe to run again. Needs about 2 GB.
set -e; R="$(cd "$(dirname "$0")/.." && pwd)"; T="${CAKE_TOOLS:-$HOME/.cake-tools}"; OLD=/tmp/claude-0/s/586347289971/scratchpad; mkdir -p "$T"
[ -x "$T/bl/bin/python" ] || { command -v uv >/dev/null || pip install -q uv; uv venv -q -p 3.13 "$T/bl"; }
"$T/bl/bin/python" -c 'import bpy, scipy, PIL, fontTools' 2>/dev/null || { command -v uv >/dev/null || pip install -q uv; uv pip install -q --python "$T/bl/bin/python" bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 fonttools==4.69.1 brotli zstandard; }
cp --update=none "$R"/web/bake/film-tools/inputs/*.ttf "$T/" || true
[ -e "$OLD" ] || { mkdir -p "$(dirname "$OLD")"; ln -s "$T" "$OLD"; }      # older scripts look here
command -v ffmpeg >/dev/null || { apt-get install -y -q ffmpeg >/dev/null; }; command -v gcc >/dev/null || { apt-get install -y -q gcc >/dev/null; }
mkdir -p "$T/exp-grounds"; cp --update=none "$R"/kitchen/ground/work/*.png "$R"/kitchen/ground/work/*.npz "$T/exp-grounds/" || true
"$T/bl/bin/python" -c 'import bpy; print("ready:", bpy.app.version_string)'; echo "tools in $T"
