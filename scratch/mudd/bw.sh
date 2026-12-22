#!/bin/bash
# ninja, then --walk
. /tmp/claude-0/s/948675706019/scratchpad/mudd/env.sh
ninja -C build 2>&1 | tail -1; ./build/morningside --walk tests/walks.txt > $O/walk.log 2>&1; echo rc $?; grep -c " ok " $O/walk.log; tail -1 $O/walk.log; date
