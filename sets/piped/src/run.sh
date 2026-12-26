#!/bin/bash
# everything, one render job at a time; finished pictures are skipped.  usage: run.sh <python with bpy>
cd "$(dirname "$0")"; P="$1"; O="${KITCHEN_OUT:?set KITCHEN_OUT}"
"$P" parts.py; "$P" turntable.py spin
for c in heart gown garden; do [ -f "$O/$c.png" ] || "$P" cakes.py $c .8 8; done
"$P" turntable.py cut      # needs about 6 GB of memory
