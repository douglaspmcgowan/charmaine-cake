#!/bin/bash
# run several shots waiting side by side, then show what they said
cd "$(dirname "$0")"; for a in "$@"; do IFS=, read n z k f <<< "$a"; ./run.sh $n $z $k ${f//+/ } & done; wait
