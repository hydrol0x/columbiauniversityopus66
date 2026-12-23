set -e
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad1018e41f4bad21f
git show HEAD:src/area_revson.cpp > src/area_revson.cpp; mv src/b_casa.cpp /tmp/claude-0/s/948675706019/scratchpad/casa/b_casa.moved
cmake -S . -B build >/dev/null; ninja -C build | tail -1
python3 tools/video_match.py rank /tmp/claude-0/s/948675706019/scratchpad/casa/rk0 944 960 1010 1134 1136 1148 | tee /tmp/claude-0/s/948675706019/scratchpad/casa/rk0.txt || true
mv /tmp/claude-0/s/948675706019/scratchpad/casa/b_casa.moved src/b_casa.cpp; cp /tmp/claude-0/s/948675706019/scratchpad/casa/area_revson.keep src/area_revson.cpp
cmake -S . -B build >/dev/null; ninja -C build | tail -1
python3 tools/video_match.py rank /tmp/claude-0/s/948675706019/scratchpad/casa/rk1 944 960 1010 1134 1136 1148 | tee /tmp/claude-0/s/948675706019/scratchpad/casa/rk1.txt
