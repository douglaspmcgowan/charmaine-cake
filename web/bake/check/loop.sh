#!/bin/bash
# loop.sh PART: bake everything, a bit at a time
cd "$(dirname "$0")/../../.."; for i in $(seq 200); do o=$(web/bake/words.sh all --part $1); echo "$o"; case "$o" in *DONE*) break;; *LEFT*) ;; *) echo "FAILED OR TIMED OUT"; f=$((f+1)); [ $f -gt 4 ] && break;; esac; done
