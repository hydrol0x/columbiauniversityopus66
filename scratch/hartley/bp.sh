#!/bin/bash
# one slot job: configure, build, relink the scratch previewer, preview the solved frames
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab65d546a586b0b83; S=/tmp/claude-0/s/948675706019/scratchpad/hartley
cmake -S . -B build >/dev/null && ninja -C build 2>&1 | grep "error\|FAILED\|Linking"
g++ -std=c++17 -O2 -Isrc $S/pv.cpp $(ls build/CMakeFiles/morningside.dir/src/*.o | grep -v main.cpp.o) /usr/lib/x86_64-linux-gnu/libglfw.so.3.3 -o $S/pv && $S/pv $S/pv.txt $S/pv_ 1280 720 2>&1 | grep "ha_\|static"
