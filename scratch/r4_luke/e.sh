S=/tmp/claude-0/s/948675706019/scratchpad; L=$S/r4_luke; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/r4-luke
shots(){ mkdir -p $2; $SLOT xvfb-run -a ./build/morningside --shots $1 $2 --size ${3:-1280} ${4:-720} --frames ${5:-8} 2>&1 | tail -3; }
sheet(){ python3 $L/sheet.py "$@"; }
