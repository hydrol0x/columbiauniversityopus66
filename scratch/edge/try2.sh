S=/tmp/claude-0/s/948675706019/scratchpad; t=$SECONDS; $S/r --r-bake bash $S/edge/refit.sh; echo "fitted after $((SECONDS-t)) s"
echo "tour:900" > $S/edge/pairs.txt; $S/r --r-film bash $S/edge/pairs.sh > /tmp/claude-0/s/948675706019/mlog/pairs.log 2>&1; echo "pair after $((SECONDS-t)) s"
