cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad1018e41f4bad21f
ninja -C build 2>&1 | grep -E "error|FAILED|Linking"
python3 tools/video_match.py rank /tmp/claude-0/s/948675706019/scratchpad/casa/rk3 944 960 1010 1134 1136 1148
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots /tmp/claude-0/s/948675706019/scratchpad/casa/shots.txt /tmp/claude-0/s/948675706019/scratchpad/casa/o --size 960 540 --frames 3 2>&1 | grep tris
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt 2>&1 | tail -4
