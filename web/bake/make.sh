#!/bin/bash
# make.sh ARGS...: run make.py through a slot until the film is finished. Needs S (scratch, with bl/bin/python), CAKE_FONTS and EXP_WORK, or uses this session's.
cd "$(dirname "$0")"; export S=${S:-/tmp/claude-0/s/586347289971/scratchpad}; export CAKE_FONTS=${CAKE_FONTS:-$PWD/film-tools/inputs} EXP_WORK=${EXP_WORK:-$S/exp-makings}; mkdir -p $EXP_WORK; [ -e $EXP_WORK/fall-5.npz ] || cp film-tools/inputs/fall-5.npz $EXP_WORK/
for n in $(seq 60); do ${SLOT:-../../experiments/slot} $S/bl/bin/python make.py "$@" 2>&1 | grep -v -e Saved -e CUEW -e 'Fra:'; c=${PIPESTATUS[0]}; [ $c = 3 ] || exit $c; done
