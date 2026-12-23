S=/tmp/claude-0/s/948675706019/scratchpad/truth; cd /home/user/columbiauniversityopus66/.claude/worktrees/mrg; KEEP=1 SPP=${SPP:-32} bash $S/suite.sh "$@"
mkdir -p $S/c; mv $S/o/*_cmp.jpg $S/c/; rm -f $S/o/*.lin $S/o/*.truth $S/o/*.msr
