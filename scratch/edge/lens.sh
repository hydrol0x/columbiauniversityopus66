S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/mrg; ninja -C build 2>&1 | grep -E "error:|FAILED"
v() { mkdir -p $S/edge/$1; $([ -n "$2" ] && echo env LENS=$2) xvfb-run -a ./build/morningside --shots $S/edge/lens.txt $S/edge/$1 --size 960 540 --frames 16 > /tmp/$1.log 2>&1; }
for a in "$@"; do v ${a%%=*} ${a#*=} & done; wait
