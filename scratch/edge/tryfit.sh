#!/bin/bash
# tryfit.sh N: build and fit the sky light (overcast) again, then the check views, film pairs and traced comparison side by side
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/mrg; t=$SECONDS
$S/r --r-bake bash $S/edge/refit.sh; echo "fitted after $((SECONDS-t)) s"
($S/r --r-film bash $S/edge/pairs.sh > /tmp/claude-0/s/948675706019/mlog/pairs.log 2>&1; echo "pairs after $((SECONDS-t)) s") &
($S/r --r-light bash $S/edge/g.sh $1 > /tmp/claude-0/s/948675706019/mlog/g.log 2>&1; echo "views after $((SECONDS-t)) s") &
(SPP=12 $S/r --r-bake env SPP=12 bash $S/truth/occ.sh col_earl col_low tour_0900 col_butler tour_1430 2>&1 | grep -v jpg | tail -34; echo "traced after $((SECONDS-t)) s") & wait
