cd /home/user/columbiauniversityopus66/.claude/worktrees/mrg; rm -f /tmp/claude-0/s/948675706019/scratchpad/full3/*.npz /tmp/claude-0/s/948675706019/scratchpad/full3/scores*; sed -i 's/\[H::[0-9]*\]/[H::6]/' /tmp/claude-0/s/948675706019/scratchpad/full3.py
python3 /tmp/claude-0/s/948675706019/scratchpad/full3.py 0 & python3 /tmp/claude-0/s/948675706019/scratchpad/full3.py 3 & wait
