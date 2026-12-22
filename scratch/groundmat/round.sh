#!/bin/bash
# round.sh NAME LIST "LAYERS" ["SECONDS"]: cook layers, render the list, measure colours, in one turn of the queue
G=/tmp/claude-0/s/948675706019/scratchpad/groundmat; export G
exec /tmp/claude-0/s/948675706019/scratchpad/slot bash -c '[ -n "$3" ] && $G/cook.sh $3 > $G/$1.cook 2>&1; $G/shot.sh $1 $2 1024 960 540 6 > $G/$1.log 2>&1; [ -n "$4" ] && $G/vm.sh colour $4 > $G/$1.colour 2>&1' _ "$1" "$2" "$3" "$4"
