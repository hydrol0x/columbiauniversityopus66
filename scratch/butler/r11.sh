. /tmp/claude-0/s/948675706019/scratchpad/env.sh; B=/tmp/claude-0/s/948675706019/scratchpad/butler
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910; echo "a dusk 0 -150 43 -90 5 55" > $B/one.txt; mkdir -p $B/one; xvfb-run -a -s '-screen 0 1280x800x24' $B/bt/morningside --tex 512 --shots $B/one.txt $B/one --size 320 180 --frames 1 2>&1 | grep "FLOOD\|occluder\|free\|fault"
cd $B/base; timeout 900 ./build/morningside --robot $B/robot0.csv > $B/robot0.txt 2>&1; echo base robot exit $?; grep "^robot" $B/robot0.txt
