#!/bin/bash
# fin.sh: cook, build, walk test and ES check after a merge
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07; . $S/env.sh; $S/seasons/cook.sh
$SLOT bash -c "./build/morningside --walk tests/walks.txt </dev/null 2>&1 | tail -1; ES=1 xvfb-run -a ./build/morningside --tex 512 --shots $S/seasons/es.txt $S/seasons/xes --size 640 400 --frames 4 </dev/null 2>&1 | grep -iE 'error|undecl|static \+'"; date -u; echo ended
