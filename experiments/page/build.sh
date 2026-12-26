#!/bin/bash
# build.sh DIR: gather the comparison page and only the clips it shows into DIR
set -e; cd "$(dirname "$0")/.."; d=$1; mkdir -p "$d/page" "$d/out"; cp page/index.html "$d/"; cp page/items.js page/*.webp "$d/page/"; cp -r out/touch "$d/out/"
for n in $(grep -o "file:'[^']*'" page/items.js | cut -d"'" -f2); do cp out/$n.* "$d/out/"; done
