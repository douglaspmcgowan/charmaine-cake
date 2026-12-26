#!/bin/bash
# words.sh ARGS...: words.py through the slot, quietly. See the top of words.py.
S=${CAKE_TOOLS:-/tmp/claude-0/s/586347289971/scratchpad}; export CAKE_FONTS=$S EXP_WORK=$S/exp-letters PYTHONDONTWRITEBYTECODE=1; H="$(cd "$(dirname "$0")" && pwd)"
run() { "$H/../../experiments/slot" "$S/bl/bin/python" -W ignore "$H/$1" "${@:2}" 2>&1 </dev/null | grep -v -e Saved -e CUEW -e "Fra:" -e "^$" -e "Time:"; }
run "${SCRIPT:-words.py}" "$@"; [ -n "$SCRIPT" ] || run cuts.py                    # new words are cut into their letters
