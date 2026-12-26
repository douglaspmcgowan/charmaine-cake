#!/bin/bash
# loop.sh SCRIPT NAME: renders a clip bite by bite until its film exists.
cd "$(dirname "$0")/.."; for i in $(seq 60); do a/run.sh $1 clip | tee -a $1.log | grep -q "$2: DONE" && echo DONE $2 && break; done; tail -3 $1.log; rm -f $1.log
