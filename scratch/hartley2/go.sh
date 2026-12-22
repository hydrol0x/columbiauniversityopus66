#!/bin/bash
# go.sh SEC... : relink the previewer and draw the named frames with the poses of p7.json (or PJ)
H=/tmp/claude-0/s/948675706019/scratchpad/hartley2; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a9896617d2dd455f8
g++ -std=c++17 -O2 -Isrc -Ithird_party $H/pv.cpp $(ls build/CMakeFiles/morningside.dir/src/*.o | grep -v main.cpp.o) /usr/lib/x86_64-linux-gnu/libglfw.so.3.3 -o $H/pv || exit 1
python3 - "$@" <<'P'
import json,sys,os
H='/tmp/claude-0/s/948675706019/scratchpad/hartley2/'; p=json.load(open(H+os.environ.get('PJ','p5.json'))); open(H+'pv.txt','w').write('\n'.join(k+' '+' '.join('%.3f'%v for v in (list(p[k])+[0])[:7]) for k in sys.argv[1:])+'\n')
P
nice -n 5 $H/pv $H/pv.txt $H/pv_ 960 540 2>&1 | tail -3
