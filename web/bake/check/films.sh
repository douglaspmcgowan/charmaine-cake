#!/bin/bash
cd "$(dirname "$0")/../../.."; for st in "$@"; do for i in $(seq 60); do o=$(SCRIPT=films.py web/bake/words.sh $st); echo "$o"; case "$o" in *DONE*) break;; *"run again"*) ;; *) f=$((f+1)); [ $f -gt 4 ] && break;; esac; done; done
