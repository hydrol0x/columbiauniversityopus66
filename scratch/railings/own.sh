#!/bin/bash
# own.sh CMD...: run CMD with a private X display that ends with it (morningside xvfb-run film)
if DISPLAY=:1 timeout 5 xdpyinfo >/dev/null 2>&1; then exec "$@"; fi
export RLDISP=$((900+RANDOM%90)) PATH=/tmp/claude-0/s/948675706019/scratchpad/railings/bin:$PATH
Xvfb :$RLDISP -screen 0 1920x1200x24 +extension GLX >/dev/null 2>&1 & X=$!; trap 'kill $X' EXIT; sleep 2; "$@"
