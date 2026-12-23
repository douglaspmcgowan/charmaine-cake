#!/bin/bash
# one process at a time; the scripts take the render lock themselves, one short turn per image
cd /tmp/claude-0/s/586347289971/scratchpad/mock-dollhouse && nice /tmp/claude-0/s/586347289971/scratchpad/bl/bin/python -W ignore /home/user/charmaine-cake/mockups/dollhouse/src/"$@" 2>&1 | grep --line-buffered -vE '^Fra|^$|Saved|^[0-9][0-9]:'
