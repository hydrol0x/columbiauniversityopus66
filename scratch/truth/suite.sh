# suite.sh NAME...: several viewpoints, three at a time, ranked at once; keeps only the pictures (on the rented machine)
S=/tmp/claude-0/s/948675706019/scratchpad/truth; mkdir -p $S/o; rm -f $S/o/*; printf '%s\n' "$@" | xargs -P 3 -I{} bash $S/run1.sh {} | grep -v tris; python3 $S/rank.py; [ -n "$KEEP" ] || rm -f $S/o/*.lin $S/o/*.truth $S/o/*.msr
