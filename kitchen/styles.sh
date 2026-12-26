#!/bin/bash
# render the same cake in every style. usage: styles.sh outdir python lockfile width height samples
O=$1 PY=$2 L=$3 W=$4 H=$5 N=$6; mkdir -p $O
go(){ [ -s "$O/$1.png" ] || STYLE=$2 PASS=$3 flock $L $PY -W ignore "$(dirname "$0")/photo.py" "$O/$1.png" $W $H $4 2>&1 | grep -E 'RENDER|Error|error' | sed "s/^/$1 /"; [ -s "$O/$1.png" ] || echo "$1 FAILED: no image"; }
go porcelain porcelain "" $N; go hyper hyper "" $N; go film film "" $N; go clay clay "" $N; go paint_base paint "" $N
go normal paint normal 6; go albedo paint albedo 6; go photo photo "" $N
