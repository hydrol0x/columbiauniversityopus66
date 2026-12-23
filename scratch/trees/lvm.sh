T=/tmp/claude-0/s/948675706019/scratchpad/trees; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03
for q in $T/mainsrc $W; do cd $q; mkdir -p $T/lm; echo $q; xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 256 --shots $T/leaf4.txt $T/lm --size 1280 720 --frames 2 2>&1 | grep instanced; done
