#!/bin/bash
# builds the stand-alone sky tool
S=/tmp/claude-0/s/948675706019/scratchpad/sky; R=/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6941bf3fdf92151; cd $S
python3 - <<'P'
s=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6941bf3fdf92151/src/render.cpp').read(); a=s.index('// ---- setup'); s=s[:a].replace('#include <filesystem>','#include <filesystem>'); open('/tmp/claude-0/s/948675706019/scratchpad/sky/head.cpp','w').write(s)
P
F="-std=c++17 -O3 -march=native -ffast-math -I$R/src -I$R/third_party -DASSET_ROOT=\"$R\""
[ stb.o -nt $R/src/stb.cpp ] || g++ $F -O1 -c $R/src/stb.cpp -o stb.o
[ core.o -nt $R/src/core.cpp ] || g++ $F -c $R/src/core.cpp -o core.o
[ head.o -nt $R/src/render.cpp ] || g++ $F -O1 -c head.cpp -o head.o
g++ $F -c $R/src/sky.cpp -o skyc.o && g++ $F -O1 tool.cpp stb.o core.o head.o skyc.o -o tool -lpthread
