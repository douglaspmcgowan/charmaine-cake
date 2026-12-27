#!/bin/bash
# run.sh NAME WxH KIND SCRIPT...: shots of one kind
cd "$(dirname "$0")/.."; S=/tmp/claude-0/s/586347289971/scratchpad/exp-e; n=$1 z=$2 k=$3; shift 3; export DPR=${DPR:-2} NODE_PATH=$(npm root -g); ./slot node e/shoot.js $S/$n-$k $k $z "$@"
