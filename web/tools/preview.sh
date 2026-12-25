#!/bin/bash
# preview.sh DIR: gather everything the private preview page needs into DIR. It holds the site as it is, with a bar for switching options.
set -e; R="$(cd "$(dirname "$0")/../.." && pwd)"; O="$1"; mkdir -p "$O/web/assets" "$O/site/assets/fonts" "$O/site/assets/spin" "$O/experiments/out/touch"
cp "$R/web/tools/preview.html" "$O/index.html"; cp "$R"/web/{index.html,style.css,settings.js,makes.js} "$O/web/"; rm -rf "$O/web/js"; cp -r "$R/web/js" "$O/web/"
for d in cakes ground words load make; do [ -d "$R/web/assets/$d" ] && { rm -rf "$O/web/assets/$d"; cp -r "$R/web/assets/$d" "$O/web/assets/"; }; done
find "$O/web/assets" \( -name '*.md' -o -name '*.png' -o -name '.*' \) -type f -delete
cp "$R/site/assets/fonts/playpen.woff2" "$O/site/assets/fonts/"; cp -r "$R/site/assets/turn" "$O/site/assets/"; cp "$R/site/assets/spin/036.webp" "$O/site/assets/spin/"
sed -i "s/new URLSearchParams(location.search)/new URLSearchParams(window.name[0] === '?' ? window.name : location.search)/" "$O/web/js/main.js"; grep -q 'window.name' "$O/web/js/main.js"
find "$O" -type f | wc -l; du -sh "$O"
