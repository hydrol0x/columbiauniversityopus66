cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; B=/tmp/claude-0/s/948675706019/scratchpad/butler
ninja -C build | tail -1; git rev-parse --short HEAD
NF=5 python3 $B/cmp.py final 152 154 1456 1588:dusk 1604:dusk 1732:dusk 1748:dusk 1764:dusk 1780:dusk a2036="dusk -57 -184 41.3 -48 10 55.5"
python3 tools/video_match.py rank $B/rank_after 152 154 1456 1588 1732 1748 1764 1780 | tail -9
./build/morningside --walk tests/walks.txt 2>&1 | grep "walk test\|butler\|FAIL"; echo walk exit ${PIPESTATUS[0]}
