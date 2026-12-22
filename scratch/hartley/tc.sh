#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad/hartley
for d in /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab65d546a586b0b83 $S/base; do cd $d; g++ -std=c++17 -O1 -Isrc $S/tc.cpp $(ls build/CMakeFiles/morningside.dir/src/*.o | grep -v main.cpp.o) /usr/lib/x86_64-linux-gnu/libglfw.so.3.3 -o $S/tc && echo "$d" && $S/tc 2>/dev/null; done
