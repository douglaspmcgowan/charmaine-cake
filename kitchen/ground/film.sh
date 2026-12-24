#!/bin/bash
# film.sh FRAMES_DIR GROUND.png NAME [CRF]: put a film together, ending on the finished surface itself. h264, bt709.
set -e; d=$1; n=$(ls "$d"/[0-9][0-9][0-9].png | wc -l); out="$CAKE_ROOT/web/assets/load/$3"; size=$(ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x "$d/000.png")
ffmpeg -y -loglevel error -i "$2" -vf "scale=${size/x/:}:flags=lanczos" -frames:v 1 "$d/$(printf %03d "$n").png.end.png"; t=$(mktemp -d); cp "$d"/[0-9][0-9][0-9].png "$t"; mv "$d/$(printf %03d "$n").png.end.png" "$t/$(printf %03d "$n").png"
ffmpeg -y -loglevel error -framerate 12 -i "$t/%03d.png" -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:v libx264 -crf "${4:-20}" -preset slow -movflags +faststart "$out.mp4"
ffmpeg -y -loglevel error -i "$t/$(printf %03d "$n").png" -quality 90 "$out.webp"; rm -r "$t"; echo "$3 $((n + 1)) frames $(($(stat -c %s "$out.mp4") / 1024)) KB"
