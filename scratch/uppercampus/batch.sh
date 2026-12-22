#!/bin/bash
# batch.sh NAME SEC... : wait for a running cook of this tree, (re)start the renderer, write NAME_1.jpg.. with four frames each, stop the renderer
. /tmp/claude-0/s/948675706019/scratchpad/uppercampus/e.sh; N=$1; shift
cooking() { for p in $(pgrep -f "^python3 tools/cook_world.py"); do [ "$(readlink /proc/$p/cwd)" = "$PWD" ] && return 0; done; return 1; }; while cooking; do sleep 2; done
WT=$PWD bash $U/srv.sh start; k=1; while [ $# -gt 0 ]; do timeout 300 $UM show $U/${N}_$k.jpg ${@:1:4} || break; k=$((k+1)); shift $(( $# < 4 ? $# : 4 )); done; bash $U/srv.sh stop
