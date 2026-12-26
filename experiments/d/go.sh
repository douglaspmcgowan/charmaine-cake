#!/bin/bash
# go.sh d1.py [frames]: keep going, a bite at a time, until it is finished
cd "$(dirname "$0")/.."; for n in $(seq 40); do ./slot $S/bl/bin/python d/$1 $2 2>&1 | grep -E "DONE|again|Error|File|line" | grep -v CUEW | tee $EXP_WORK/last-$1.txt; grep -q again $EXP_WORK/last-$1.txt || break; done
