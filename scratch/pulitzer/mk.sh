#!/bin/bash
# relink the light dump tool against the current build and write o.bin
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; P=/tmp/claude-0/s/948675706019/scratchpad/pulitzer
O=$(ls build/CMakeFiles/morningside.dir/src/*.o | grep -v "main.cpp.o"); g++ -std=c++17 -O1 -Isrc -Ithird_party $P/dump/dump.cpp $O -o $P/dump/dump $(grep -m1 "LINK_LIBRARIES" build/build.ninja | cut -d= -f2-) && taskset -c 0 nice $P/dump/dump $P/dump/o.bin 1 2>&1 | grep -E "static|floors|${1:-xxxx}"
