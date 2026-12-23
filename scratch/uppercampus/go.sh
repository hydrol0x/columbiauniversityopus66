#!/bin/bash
# go.sh [-r] CMD...: hold one slot, (re)start the renderer when asked or when it is not running, run CMD
U=/tmp/claude-0/s/948675706019/scratchpad/uppercampus; D=$U/srv
if [ "$1" = -r ]; then shift; R=1; fi
if [ -n "$R" ] || ! { [ -f $D/pid ] && kill -0 $(cat $D/pid) 2>/dev/null; }; then WT=$PWD bash $U/srv.sh start; fi
"$@"
