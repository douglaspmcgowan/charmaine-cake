#!/bin/bash
# until.sh WORDS SCRIPT ARGS...: run a step again and again until it prints WORDS.
d=$(dirname "$0"); w=$1; shift; for i in $(seq 90); do o=$("$d/run.sh" "$@"); echo "$o" | tail -2; [[ $o == *"$w"* ]] && exit 0; [[ $o == *others* ]] && sleep 10; [[ $o == *Error* ]] && { echo "$o" | tail -5; exit 1; }; done; exit 1
