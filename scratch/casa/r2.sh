cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad1018e41f4bad21f
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots /tmp/claude-0/s/948675706019/scratchpad/casa/shots.txt /tmp/claude-0/s/948675706019/scratchpad/casa/o --size 960 540 --frames 6 2>&1 | tail -4
python3 tools/video_match.py colour 944 960 1010 1136 | grep -E "LIMESTONE|summary|material"
