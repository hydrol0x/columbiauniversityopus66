cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c; S=/tmp/claude-0/s/948675706019/scratchpad
DUMPPOSTS=$S/posts/$1.txt $S/slot timeout 400 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt > $S/posts/dump.log 2>&1; wc -l $S/posts/$1.txt
