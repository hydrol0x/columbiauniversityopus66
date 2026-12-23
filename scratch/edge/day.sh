S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/mrg; run() { n=$1; shift; mkdir -p $S/edge/day/$n; env "$@" xvfb-run -a ./build/morningside --shots $S/edge/day/l.txt $S/edge/day/$n --size 960 540 --frames 16 > $S/edge/day/$n.log 2>&1; }
. $S/edge/day/v.sh
