#!/bin/bash
# have.sh: write js/have.js, the list of baked files that exist. Run it whenever a file is added to assets/ground, load, make or words.
cd "$(dirname "$0")/.." && python3 - <<'P'
import glob, json, os
j = lambda n: json.load(open(f'assets/words/{n}.json')) if os.path.exists(f'assets/words/{n}.json') else {}
name = lambda p: os.path.splitext(os.path.basename(p))[0]
have = dict(ground=sorted(name(f) for f in glob.glob('assets/ground/*.json')), load=sorted(name(f) for f in glob.glob('assets/load/*.mp4')), make=sorted(name(f) for f in glob.glob('assets/make/*.mp4')) if os.path.exists('assets/make/index.json') else [], words=sorted(set(j('index')) | set(j('alphabet'))))
open('js/have.js', 'w').write('// have.js: written by tools/have.sh. The baked pictures and films that exist, so the page never asks for one that does not.\nexport const HAVE = ' + json.dumps(have) + '\n'); print(have)
P
