#!/bin/bash
# run.sh SCRIPT ARGS...: one step of experiment A through the slot, quietly.
S=/tmp/claude-0/s/586347289971/scratchpad; export S CAKE_FONTS=$S EXP_WORK=$S/exp-a; cd "$(dirname "$0")/.."
./slot $S/bl/bin/python a/"$@" 2>&1 | grep -v -e Saved -e CUEW -e 'Fra:'
