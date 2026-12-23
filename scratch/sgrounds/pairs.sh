#!/bin/bash
# pairs.sh OUTDIR SEC...   fresh pairs of the solved ones
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae980815f71cc2e63; o=$1; shift
v=$(python3 -c "
import json,sys;n=json.load(open('$S/refvid/tour.poses.json'));n.update(json.load(open('$S/sgrounds/mypose.json')));print(*['tour:'+s for s in sys.argv[1:] if s in n]);print('unsolved',*[s for s in sys.argv[1:] if s not in n],file=sys.stderr)" "$@")
for k in $(seq 1 10 200); do w=$(echo $v | cut -d' ' -f$k-$((k+9))); [ -z "$w" ] && break; [ $k -gt 1 ] && [ $(echo $v | wc -w) -lt $k ] && break; $S/slot python3 $S/sgrounds/film2.py pair $o $w 2>&1 | grep -v proxy | grep -i error | tail -2; done
