#!/bin/bash
# compiles my changed files and links the quick look; asks for nothing but the compiler
W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b; D=/tmp/claude-0/s/948675706019/scratchpad/blocks/fv; cd $W; mkdir -p $D/o
for f in area_blocks street "$@"; do if [ ! -f $D/o/$f.o ] || [ -n "$(find src/$f.cpp src/blocks.h src/blocks_plans.inl -newer $D/o/$f.o)" ]; then g++ -std=gnu++17 -O1 -march=native -ffast-math -w -DASSET_ROOT="\"$W\"" -Isrc -c src/$f.cpp -o $D/o/$f.o || exit 1; fi; done
[ $D/o/fastview.o -nt $D/fastview.cpp ] || g++ -std=gnu++17 -O2 -march=native -ffast-math -w -DASSET_ROOT="\"$W\"" -Isrc -Ithird_party -c $D/fastview.cpp -o $D/o/fastview.o || exit 1
O=$(ls build/CMakeFiles/morningside.dir/src/*.o build/CMakeFiles/morningside.dir/third_party/*.o build/CMakeFiles/morningside.dir/*/*/*.o 2>/dev/null | sort -u | grep -v "/main.cpp.o\|/street.cpp.o\|/area_blocks.cpp.o"); g++ -o $D/fastview $D/o/*.o $O $(sed -n 's/^  LINK_LIBRARIES = //p' build/build.ninja | head -1) -lpthread -ldl
