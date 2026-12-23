cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; B=/tmp/claude-0/s/948675706019/scratchpad/butler
python3 tools/cook_world.py /tmp/claude-0/s/948675706019/scratchpad/raw assets/world 2>&1 | grep "^trees\|rror"; sha1sum assets/world/ground.bin assets/world/features.json $B/g_head.bin
python3 $B/cmp.py p10 1764:dusk 1604:dusk 1732:dusk
timeout 900 ./build/morningside --robot $B/robot.csv > $B/robot.txt 2>&1; echo robot exit $?; grep -i "robot\|flood\|stuck\|lost\|trap\|reach" $B/robot.txt | head -20 | cut -c1-300
