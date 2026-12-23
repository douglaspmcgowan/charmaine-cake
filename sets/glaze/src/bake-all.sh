#!/bin/sh
# Rebuild every image in assets/. Allow about 25 minutes on 4 CPU cores with software GL.
cd "$(dirname "$0")/.." ; export NODE_PATH=$(npm root -g)
node src/bake.js "$@"
python3 - <<'PY'
import glob, os
from PIL import Image
for f in glob.glob('assets/*-normal.png'):
    Image.open(f).convert('RGB').save(f[:-3] + 'webp', lossless=True, quality=90, method=6); os.remove(f)
PY
python3 src/mousse.py
