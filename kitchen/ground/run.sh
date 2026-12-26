#!/bin/bash
# run.sh SCRIPT ARGS...: one step of the grounds or the films, on its place in the queue, quietly.
S=${S:-/tmp/claude-0/s/586347289971/scratchpad}; export S CAKE_FONTS=$S EXP_WORK=${EXP_WORK:-$S/exp-grounds} CAKE_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
"$CAKE_ROOT/experiments/slot" $S/bl/bin/python "$CAKE_ROOT/kitchen/ground/$1" "${@:2}" 2>&1 | grep -v -e Saved -e CUEW -e 'Fra:'; exit ${PIPESTATUS[0]}
