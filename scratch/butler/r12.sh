cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; B=/tmp/claude-0/s/948675706019/scratchpad/butler
NF=5 python3 $B/cmp.py p12 1764:dusk 154 1604:dusk
echo "a dusk 0 -150 43 -90 5 55" > $B/one.txt; for k in 1 2 3 4 5 6; do xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots $B/one.txt $B/one --size 320 180 --frames 1 >/dev/null 2>$B/one.err; echo load $k exit $?; done
